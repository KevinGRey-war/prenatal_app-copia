import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch, MagicMock

from portal_content import STAGES, LESSONS, recognition_cards, faq_response
from learning_guides import MODULES, warning_catalog
from portal_store import record_event, read_events, flush_pending, valid_contact, save_contact, get_contact, get_contacts, save_contacts


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = str(Path(self.temp.name)/'attempts.sqlite3')
        self.cloud = patch('portal_store.cloud_client', return_value=None)
        self.cloud.start()
        self.addCleanup(self.cloud.stop)
        self.event = dict(id='attempt-1', participant='patient-1', name='Ana', stage=STAGES[0], activity='signals', status='started')

    def test_completion_idempotence_and_same_name_separation(self):
        started = record_event(self.path, self.event)
        done = record_event(self.path, dict(self.event, status='completed', score=75))
        record_event(self.path, self.event)  # A rerun cannot downgrade completion.
        record_event(self.path, dict(self.event, id='attempt-2', participant='patient-2'))
        rows = read_events(self.path)
        self.assertEqual(len(rows), 2)
        saved = next(r for r in rows if r['id'] == self.event['id'])
        self.assertEqual(saved['score'], 75)
        self.assertEqual(saved['started_at'], started['started_at'])
        self.assertEqual(saved['finished_at'], done['finished_at'])
        with self.assertRaises(ValueError):
            record_event(self.path, dict(self.event, participant='another'))

    def test_remote_failure_preserves_outbox_and_retry_is_idempotent(self):
        record_event(self.path, self.event)
        client = MagicMock()
        client.table.return_value.upsert.return_value.execute.side_effect = RuntimeError('offline')
        with patch('portal_store.cloud_client', return_value=client):
            self.assertFalse(flush_pending(self.path))
            self.assertEqual(len(read_events(self.path)), 1)
            client.table.return_value.upsert.return_value.execute.side_effect = None
            self.assertTrue(flush_pending(self.path))
            calls = client.table.return_value.upsert.call_count
            self.assertTrue(flush_pending(self.path))
            self.assertEqual(client.table.return_value.upsert.call_count, calls)
        from contextlib import closing
        with closing(sqlite3.connect(self.path)) as con:
            self.assertEqual(con.execute('SELECT synced FROM portal_events').fetchone()[0], 1)

    def test_contact_validation_and_round_trip(self):
        for url in ['javascript:alert(1)', 'data:text/html,x', 'http://unsafe', 'https://user:pass@example.com', 'mailto:a@b.com?body=x']:
            self.assertFalse(valid_contact(url))
        for url in ['https://wa.me/593999999999', 'mailto:consulta@example.org', 'tel:+593999999999']:
            self.assertTrue(valid_contact(url))
        save_contact(self.path, 'Centro de salud', 'https://example.org/contacto')
        self.assertEqual(get_contact(self.path)['name'], 'Centro de salud')

    def test_requested_whatsapp_contacts_and_multiple_edits(self):
        contacts = get_contacts(self.path)
        self.assertEqual([c['url'] for c in contacts], ['https://wa.me/593968661695', 'https://wa.me/593959097285', 'https://wa.me/593983071509'])
        save_contacts(self.path, contacts[:2])
        self.assertEqual(get_contacts(self.path), contacts[:2])


class ContentTests(unittest.TestCase):
    def test_each_stage_has_lessons_and_eight_distinct_scenes(self):
        for stage in STAGES:
            self.assertEqual(len(LESSONS[stage]), 3)
            rows = recognition_cards(stage)
            self.assertEqual(len(rows), 8)
            self.assertEqual(len({r['situation'] for r in rows}), 8)
            self.assertEqual(sum(r['urgent'] for r in rows), 4)
            self.assertTrue(all(r['source'].startswith('https://') and r['reason'] for r in rows))

    def test_faq_symptoms_take_priority_and_unknown_does_not_invent_answer(self):
        self.assertTrue(faq_response('Quiero hablar de lactancia, tengo fiebre')['urgent'])
        self.assertIn('agarre', faq_response('ayuda con lactancia')['text'])
        self.assertIn('No tengo una respuesta revisada', faq_response('cuéntame el horóscopo')['text'])

    def test_standalone_recap_does_not_invent_quiz_results(self):
        from final_review import review_cards
        from gestation_game import game_stages
        actions = [dict(stage=STAGES[0], **a) for a in game_stages(STAGES[0])[0]['foods'][:5]]
        cards = review_cards([], actions, standalone=True)
        self.assertNotIn('Tu nivel en el test', str(cards))
        self.assertIn('sin riesgo educativo', cards[-1]['text'])


class PortalFlowTests(unittest.TestCase):
    def setUp(self):
        from streamlit.testing.v1 import AppTest
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = str(Path(self.temp.name)/'flow.sqlite3')
        env = patch.dict(os.environ, {'RANKING_DB_PATH': self.path, 'SUPABASE_URL': '', 'SUPABASE_SERVICE_ROLE_KEY': ''})
        env.start()
        self.addCleanup(env.stop)
        self.tutor = patch('prenatal_tutor.show_tutor', return_value=True).start()
        self.addCleanup(patch.stopall)
        self.app = AppTest.from_file(str(Path('app.py').resolve())).run()
        self.app.text_input[0].set_value('Paciente de prueba')
        self.click('ENTRAR COMO PACIENTE')

    def click(self, label):
        next(b for b in self.app.button if b.label == label).click().run()
        self.assertFalse(self.app.exception)

    def rebind_after_navigation(self):
        # AppTest can retain a removed stage selector across a nested rerun.
        from streamlit.testing.v1 import AppTest
        saved = self.app.session_state.filtered_state
        self.app = AppTest.from_file(str(Path('app.py').resolve()))
        for key, value in saved.items():
            self.app.session_state[key] = value
        self.app.run()
        self.assertFalse(self.app.exception)

    def test_missing_directory_does_not_block_progress(self):
        with patch.dict(os.environ, {'PROFESSIONAL_CONTACTS_JSON': 'invalid'}):
            self.click('MI PROGRESO Y RESULTADOS')
            self.assertEqual(self.app.session_state['fase'], 'progreso')
            self.assertTrue(any('Utiliza el teléfono' in info.value for info in self.app.info))
            self.assertFalse(self.app.get('link_button'))

    def test_direct_professional_contact_does_not_start_nia_or_an_activity(self):
        self.click('Contactar a un profesional')
        self.assertEqual(self.app.session_state['fase'], 'etapa')
        self.assertEqual(len(self.app.get('link_button')), 3)
        self.assertFalse(self.tutor.called)
        self.assertFalse(self.app.session_state.filtered_state.get('portal_chat'))
        self.assertEqual(read_events(self.path), [])

    def test_nia_selected_question_is_narrated_once_without_creating_activity_results(self):
        event = dict(action='ask', nonce='q1', id='agarre', question='agar')
        with patch('prenatal_tutor.consultation_input', return_value=event):
            self.click('CONSULTAR CON NIA')
            self.assertTrue(self.tutor.call_args.kwargs['advice'])
            self.assertEqual(self.app.session_state['nia_response']['id'], 'agarre')
            self.assertEqual(self.tutor.call_args.args[0][0]['title'], '¿Qué favorece un buen agarre?')
            self.assertEqual(len(self.app.get('link_button')), 3)
            self.tutor.reset_mock()
            self.rebind_after_navigation()
            self.tutor.assert_not_called()
            self.assertEqual(len(self.app.session_state['portal_chat']), 2)
            self.assertEqual(read_events(self.path), [])

    def test_nia_voice_reuses_search_component_once_then_returns_silently(self):
        event = dict(action='ask', nonce='voice1', voice=True, question='¿Qué es el calostro?')
        with patch('prenatal_tutor.consultation_input', return_value=event) as widget:
            self.click('CONSULTAR CON NIA')
            response = self.app.session_state['nia_response']
            self.assertEqual(widget.call_args.kwargs['reply'], response)
            self.assertFalse(response.get('refer'))
            self.tutor.assert_not_called()
            self.rebind_after_navigation()
            self.assertEqual(len(self.app.session_state['portal_chat']), 2)
            widget.return_value = dict(action='again', nonce='new')
            self.app.run()
            self.assertIsNone(widget.call_args.kwargs['reply'])
            widget.return_value = dict(action='ask', nonce='voice2', voice=True, question='cuéntame el horóscopo')
            self.app.run()
            self.assertTrue(widget.call_args.kwargs['reply']['refer'])
            self.assertEqual(len(self.app.get('link_button')), 3)
            self.assertEqual(len(self.app.session_state['portal_chat']), 4)
            self.assertEqual(read_events(self.path), [])

    def test_nia_unknown_question_offers_contacts_without_waiting_for_voice(self):
        self.tutor.return_value = False
        event = dict(action='ask', nonce='q1', question='cuéntame el horóscopo')
        with patch('prenatal_tutor.consultation_input', return_value=event) as widget:
            self.click('CONSULTAR CON NIA')
            self.assertTrue(self.app.session_state['nia_response']['refer'])
            self.assertEqual(len(self.app.get('link_button')), 3)
            self.assertEqual(read_events(self.path), [])
            self.tutor.reset_mock()
            widget.return_value = dict(action='contacts', nonce='contacts')
            self.rebind_after_navigation()
            self.assertFalse(self.app.exception)
            self.assertEqual(len(self.app.get('link_button')), 3)
            self.tutor.assert_not_called()
            widget.return_value = dict(action='menu', nonce='back')
            self.app.run()
            self.assertEqual(self.app.session_state['fase'], 'etapa')

    def test_logout_initializes_login_and_allows_another_patient(self):
        self.app.session_state['participant_id'] = 'previous-patient'
        self.app.session_state['portal_chat'] = [{'role': 'user', 'text': 'Previous conversation'}]
        self.app.session_state['nia_response'] = {'text': 'Previous answer'}
        self.app.session_state['nia_response_id'] = 'previous-answer'
        self.app.session_state['admin_autenticado'] = True
        self.app.selectbox[0].select('Posparto').run()
        self.click('SALIR')
        self.assertEqual(self.app.session_state['fase'], 'login')
        self.assertEqual(self.app.session_state['user'], '')
        self.assertEqual(self.app.session_state['trimestre'], STAGES[0])
        self.assertEqual(self.app.session_state['examen'], [])
        self.assertFalse(self.app.session_state['test_completed'])
        self.assertTrue(self.app.session_state['admin_autenticado'])
        for key in ('participant_id', 'portal_chat', 'nia_response', 'nia_response_id'):
            with self.assertRaises(KeyError):
                self.app.session_state[key]
        self.rebind_after_navigation()
        self.app.text_input[0].set_value('Otra paciente')
        self.click('ENTRAR COMO PACIENTE')
        self.assertEqual(self.app.session_state['user'], 'Otra paciente')
        self.click('Ver test y otras actividades')
        self.click('COMENZAR TEST')
        self.assertEqual(self.app.session_state['idx'], 0)
        self.assertEqual(len(self.app.session_state['examen']), 10)

    def test_partial_session_recovers_and_keeps_existing_values(self):
        from streamlit.testing.v1 import AppTest
        for phase in ('login', 'etapa'):
            app = AppTest.from_file(str(Path('app.py').resolve()))
            app.session_state['fase'] = phase
            app.run()
            self.assertFalse(app.exception)
            self.assertEqual(app.session_state['fase'], 'login')
            self.assertEqual(app.session_state['user'], '')
        app = AppTest.from_file(str(Path('app.py').resolve()))
        for key, value in dict(fase='etapa', user='Ana', trimestre='Posparto', pts=70).items():
            app.session_state[key] = value
        app.run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state['user'], 'Ana')
        self.assertEqual(app.session_state['trimestre'], 'Posparto')
        self.assertEqual(app.session_state['pts'], 70)

    def test_guides_track_completion_without_inventing_score(self):
        self.app.selectbox[0].select('Posparto').run()
        self.click('EXPLORAR MI ETAPA')
        self.assertEqual(self.app.session_state['trimestre'], 'Posparto')
        self.click('SIGUIENTE MÓDULO →')
        self.assertTrue(any('Lactancia' in m.value for m in self.app.markdown))
        for _ in range(len(MODULES['Posparto']) - 2):
            self.click('SIGUIENTE MÓDULO →')
        self.click('LISTA PARA PRACTICAR')
        rows = read_events(self.path)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['status'], 'completed')
        self.assertIsNone(rows[0]['score'])
        self.assertNotIn('risk', rows[0])
        self.assertEqual(self.app.session_state['fase'], 'actividades')

    def test_warning_guide_tracks_the_selected_stage_without_assigning_a_score(self):
        self.tutor.return_value = False
        self.app.selectbox[0].select('Posparto').run()
        self.click('EXPLORAR MI ETAPA')
        self.assertEqual(len(self.app.tabs), 0)
        self.tutor.reset_mock()
        self.app.button_group[0].set_value('Señales de alarma').run()
        self.assertFalse(self.app.exception)
        # Only the selected panel is mounted: no overlapping narration.
        self.assertEqual(self.tutor.call_count, 1)
        self.assertTrue(self.tutor.call_args.kwargs['guided'])
        self.assertIn('guide-warning-stage-Posparto', self.tutor.call_args.args[1])
        self.assertEqual(self.app.session_state['lesson_seen'], set())
        content = ' '.join(m.value for m in self.app.markdown)
        self.assertIn('Sangrado después del nacimiento', content)
        self.assertIn('una toalla higiénica en una hora', content)
        self.assertIn('No esperes a terminar', content)
        events = read_events(self.path)
        self.assertEqual(events[0]['stage'], 'Posparto')
        self.assertEqual(events[0]['status'], 'started')
        self.assertNotIn('score', events[0])

    def test_additional_warning_can_be_opened_without_completing_the_lesson(self):
        self.tutor.return_value = False
        self.click('EXPLORAR MI ETAPA')
        self.app.button_group[0].set_value('Señales de alarma').run()
        before = self.tutor.call_args.args[1]
        self.tutor.reset_mock()
        next(w for w in self.app.selectbox if w.label == 'Elige una situación para aprender qué hacer').select('fever').run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.tutor.call_count, 1)
        self.assertNotEqual(before, self.tutor.call_args.args[1])
        self.assertIn('38 °C', ' '.join(m.value for m in self.app.markdown))
        self.assertIn('Busca atención médica inmediata', ' '.join(m.value for m in self.app.markdown))
        self.assertEqual(self.app.session_state['lesson_seen'], set())
        self.assertEqual(read_events(self.path)[0]['status'], 'started')

    def test_all_stages_include_extra_modules_and_appropriate_warnings(self):
        for stage in STAGES:
            self.assertGreater(len(MODULES[stage]), len(LESSONS[stage]))
            for module in MODULES[stage]:
                self.assertTrue(all(module.get(k) for k in ('reason', 'practice', 'example', 'source')))
            catalog = warning_catalog(stage)
            self.assertIn('fever', catalog)
            self.assertIn('emotional', catalog)
        self.assertNotIn('fluid', warning_catalog('Posparto'))
        postpartum = ' '.join(g['example'] for g in warning_catalog('Posparto').values())
        self.assertNotIn('Estoy embarazada', postpartum)

    def test_guided_module_requires_voice_end_and_reentry_has_fresh_context(self):
        self.tutor.return_value = False
        self.click('EXPLORAR MI ETAPA')
        self.assertEqual(self.app.session_state['lesson_seen'], set())
        next_button = next(b for b in self.app.button if b.label == 'SIGUIENTE MÓDULO →')
        self.assertTrue(next_button.disabled)
        self.assertEqual(read_events(self.path)[0]['status'], 'started')
        context = self.tutor.call_args.args[1]
        self.tutor.return_value = True
        self.app.run()
        self.assertEqual(self.app.session_state['lesson_seen'], {0})
        self.assertFalse(next(b for b in self.app.button if b.label == 'SIGUIENTE MÓDULO →').disabled)
        self.tutor.return_value = False
        self.click('SIGUIENTE MÓDULO →')
        # A module still needs all its cards, even when read manually.
        self.assertEqual(self.app.session_state['lesson_index'], 0)
        self.tutor.return_value = True
        self.app.run()
        self.click('SIGUIENTE MÓDULO →')
        self.click('← ANTERIOR')
        self.assertNotEqual(context, self.tutor.call_args.args[1])
        self.click('← Volver al menú')
        self.assertEqual(read_events(self.path)[0]['status'], 'started')
        self.click('EXPLORAR MI ETAPA')
        self.assertNotEqual(context, self.tutor.call_args.args[1])

    def test_nia_voice_setting_survives_navigation(self):
        self.click('Silenciar a Nia')
        self.assertTrue(self.app.session_state['nia_muted'])
        self.click('EXPLORAR MI ETAPA')
        self.assertTrue(self.app.session_state['nia_muted'])
        self.click('← Volver al menú')
        self.click('Activar voz de Nia')
        self.assertFalse(self.app.session_state['nia_muted'])

    def test_menu_motion_preference_survives_visiting_another_screen(self):
        self.app.toggle[0].set_value(False).run()
        self.assertFalse(self.app.session_state['portal_animations_enabled'])
        self.click('EXPLORAR MI ETAPA')
        self.click('← Volver al menú')
        self.assertFalse(self.app.toggle[0].value)

    def test_progress_page_keeps_stage_selection_and_patient_results_separate(self):
        # Seed the session's records as the actual completion handler does.
        event = dict(id='record-1', participant='patient', name='Paciente de prueba', stage=STAGES[0],
                     activity='signals', status='completed', score=87.5, risk='Riesgo educativo leve',
                     answers=[], started_at='2026-12-09T12:00:00+00:00', finished_at='2026-12-09T12:05:00+00:00')
        self.app.session_state['participant_id'] = 'patient'
        self.app.session_state['portal_events'] = {'record-1': event}
        self.click('MI PROGRESO Y RESULTADOS')
        self.assertFalse(self.app.exception)
        self.assertIn('Riesgo educativo leve', ' '.join(m.value for m in self.app.markdown))
        self.app.selectbox[0].select('Posparto').run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.app.session_state['trimestre'], STAGES[0])
        displayed = [m.value for m in self.app.markdown if '<div class="portal-progress-row">' in m.value]
        self.assertEqual(len(displayed), 4)
        self.assertTrue(all('Aún no iniciada' in m for m in displayed))

    def test_professional_summary_includes_real_errors_and_examples(self):
        from streamlit.testing.v1 import AppTest
        record_event(self.path, dict(id='review-record', participant='patient-review', name='Ana', stage='Posparto',
                                    activity='signals', status='completed', score=87.5, correct=7, errors=1, total=8,
                                    risk='Riesgo educativo leve', answers=[dict(question='Situación real de prueba',
                                    selected='Esperar', answer='Pedir ayuda', correct=False, feedback='Fundamento', example='Cómo pedir ayuda')]))
        page = AppTest.from_string('from portal_admin import show_portal_admin\nshow_portal_admin('+repr(self.path)+')')
        page.session_state['admin_autenticado'] = True
        page.run()
        self.assertFalse(page.exception)
        summary = page.dataframe[0].value
        self.assertEqual(summary.iloc[0]['Porcentaje'], 87.5)
        self.assertEqual(summary.iloc[0]['Nivel'], 'Riesgo educativo leve')
        detail = page.dataframe[1].value
        self.assertEqual(detail.iloc[0]['Situación por reforzar'], 'Situación real de prueba')
        self.assertEqual(detail.iloc[0]['Ejemplo para orientar'], 'Cómo pedir ayuda')

    def test_signals_can_advance_during_narration_and_offer_contacts_at_end(self):
        self.click('Ver test y otras actividades')
        self.click('RECONOCER SEÑALES')
        for i in range(8):
            state = self.app.session_state['signal_round']
            row = state['cards'][i]
            correct = row['urgent']
            if i == 0:
                correct = not correct
            self.tutor.return_value = False
            self.click('PEDIR AYUDA AHORA' if correct else 'CUIDADO COTIDIANO')
            self.assertFalse(next(b for b in self.app.button if b.label == 'CONTINUAR').disabled)
            self.assertTrue(any(row['reason'] in m.value for m in self.app.markdown))
            self.click('CONTINUAR')
        rows = read_events(self.path)
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual((row['correct'], row['errors'], row['score']), (7, 1, 87.5))
        self.assertEqual(row['risk'], 'Riesgo educativo leve')
        self.assertEqual(len(self.tutor.call_args.args[0]), 2)  # intro + actual error only
        self.tutor.return_value = False
        self.app.run()
        self.assertTrue(next(b for b in self.app.button if b.label == 'VOLVER A MIS ACTIVIDADES').disabled)
        self.tutor.return_value = True
        self.app.run()
        self.assertEqual(len(self.app.get('link_button')), 3)
        self.click('VOLVER A MIS ACTIVIDADES')
        self.assertEqual(len(read_events(self.path)), 1)

    def test_game_without_test_records_selected_stage_and_does_not_unlock_ranking(self):
        from gestation_game import game_stages
        self.app.selectbox[0].select('Segundo trimestre').run()
        self.click('JUGAR AHORA')
        self.assertEqual(self.app.session_state['fase'], 'juego')
        self.assertEqual(self.app.session_state['portal_active_game']['stage'], 'Segundo trimestre')
        history = [dict(stage=0, index=i) for i, a in enumerate(game_stages('Segundo trimestre')[0]['foods']) if a['good']]
        with patch('gestation_game.components.declare_component', return_value=lambda **kw: {'history': history}), patch('journey_completion.show_tutor', return_value=True):
            self.app.run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.app.session_state['fase'], 'repaso_juego')
        self.assertFalse(any(b.label == 'VER RANKING' for b in self.app.button))
        records = read_events(self.path)
        self.assertEqual(len(records), 1)
        self.assertEqual((records[0]['activity'], records[0]['score'], records[0]['stage']), ('game', 100, 'Segundo trimestre'))

    def test_professional_report_is_protected_and_shows_new_activities(self):
        from streamlit.testing.v1 import AppTest
        script = 'from portal_admin import show_portal_admin\nshow_portal_admin('+repr(self.path)+')'
        page = AppTest.from_string(script).run()
        self.assertEqual(len(page.tabs), 0)
        page.session_state['admin_autenticado'] = True
        page.run()
        self.assertFalse(page.exception)
        self.assertTrue(any('Seguimiento de actividades' == t.label for t in page.tabs))

    def test_starting_quiz_preserves_completed_game_only_for_same_stage(self):
        self.app.session_state['game_completed'] = True
        self.app.session_state['completed_game_stage'] = STAGES[0]
        self.app.session_state['journey_game_score'] = 83.33
        self.click('Ver test y otras actividades')
        self.click('COMENZAR TEST')
        self.assertTrue(self.app.session_state['game_completed'])
        self.assertEqual(self.app.session_state['journey_game_score'], 83.33)
        # A different stage must not inherit this completion.
        self.app.session_state['fase'] = 'etapa'
        self.app.run()
        self.app.selectbox[0].select(STAGES[1]).run()
        self.click('Ver test y otras actividades')
        self.click('COMENZAR TEST')
        self.assertFalse(self.app.session_state['game_completed'])
