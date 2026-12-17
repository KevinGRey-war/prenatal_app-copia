"""Patient hub: stage education, three activities, reviewed FAQ and progress."""
import html
import random
import sqlite3
import uuid
from pathlib import Path

import streamlit as st
from portal_content import STAGES, LABELS, PERIODS, recognition_cards
from learning_guides import MODULES, guide_cards, warning_cards, warning_catalog
from portal_store import record_event, get_contacts, ACTIVITIES, valid_contact
from portal_progress import stage_progress
from portal_art import illustration
from nia_voice import is_muted, toggle_voice
from learning_metrics import game_accuracy, game_risk, show_game_risk


def icon(kind):
    """Small code-native illustrations, matching the soft outlined game icons."""
    drawings = {
        'learn': '<path d="M35 57c0-9-11-14-11-28a24 24 0 0 1 48 0c0 14-11 19-11 28Z" fill="var(--vn-tint)"/><path d="M37 63h22m-21 7h20m-16 7h12M48 8V2M15 19l-6-4m71 4 7-4M13 41H5m78 0h8"/><path d="m40 34 8 9 9-10m-9 10v15"/>',
        'play': '<path d="M25 28c-8 1-13 12-17 34-3 16 9 22 20 6l8-9h24l8 9c11 16 23 10 20-6-4-22-9-33-17-34-14-5-33-5-46 0Z" fill="var(--vn-wash)"/><path d="M28 35v22m-11-11h22"/><circle cx="66" cy="39" r="5" fill="var(--vn-mark)"/><circle cx="76" cy="50" r="5" fill="var(--vn-bright)"/><path d="M44 34h9"/>',
        'help': '<path d="M17 81c0-22 14-31 31-31s31 9 31 31" fill="var(--vn-tint)"/><ellipse cx="48" cy="34" rx="20" ry="24" fill="#f8d2b6"/><path d="M28 33c-5-27 28-40 41-10l-4 12-6-16c-8 10-18 10-31 14Z" fill="#5d3c54"/><path d="M21 40V30a27 27 0 0 1 54 0v17H64"/><path d="M41 42q7 7 14 0"/><circle cx="40" cy="32" r="1.6"/><circle cx="56" cy="32" r="1.6"/>',
        'calendar': '<rect x="17" y="21" width="63" height="61" rx="12" fill="var(--vn-wash)"/><path d="M17 40h63M33 12v18m30-18v18"/><path d="m31 60 11 10 23-22" stroke="var(--vn-accent)" stroke-width="6"/>',
        'record': '<rect x="22" y="16" width="52" height="68" rx="10" fill="var(--vn-paper)"/><rect x="35" y="9" width="27" height="15" rx="6" fill="var(--vn-tint)"/><path d="M34 39h28M34 51h28M34 63h19"/>',
        'care': '<rect x="14" y="30" width="69" height="51" rx="14" fill="var(--vn-tint)"/><path d="M34 30V19h29v11"/><circle cx="48" cy="55" r="17" fill="var(--vn-wash)"/><path d="M48 45v20M38 55h20" stroke="var(--vn-bright)" stroke-width="6"/>',
        'support': '<circle cx="32" cy="29" r="15" fill="#eac6a7"/><circle cx="65" cy="32" r="14" fill="#f4d5ba"/><path d="M8 80V65c0-23 48-23 48 0v15" fill="var(--vn-mark)"/><path d="M48 80V65c0-20 40-20 40 0v15" fill="var(--vn-tint)"/>',
        'message': '<path d="M13 16h70v49H44L25 80V65H13Z" fill="var(--vn-soft)"/><path d="M25 31h44M25 43h34M25 55h23"/>',
    }
    return '<svg viewBox="0 0 96 96" aria-hidden="true" xmlns="http://www.w3.org/2000/svg"><g stroke="var(--vn-deep)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none">'+drawings.get(kind, drawings['learn'])+'</g></svg>'


def route(phase):
    st.session_state.fase = phase
    st.rerun()


def begin_activity(path, activity):
    stage = st.session_state.trimestre
    event = dict(id=uuid.uuid4().hex, participant=st.session_state.setdefault('participant_id', uuid.uuid4().hex),
                 name=st.session_state.user, stage=stage, activity=activity, status='started')
    st.session_state['portal_active_'+activity] = event
    try:
        event = record_event(path, event)
    except sqlite3.Error:
        st.session_state.portal_save_warning = True
    st.session_state.setdefault('portal_events', {})[event['id']] = event
    st.session_state['portal_active_'+activity] = event
    return event


def finish_activity(path, activity, rows=None, score=None):
    event = st.session_state.get('portal_active_'+activity)
    if not event or event['stage'] != st.session_state.trimestre:
        event = begin_activity(path, activity)
    item = dict(event, status='completed', answers=rows or [], score=score)
    if score is not None:
        item['risk'] = game_risk(score)
        item['correct'] = sum(r['correct'] for r in rows)
        item['errors'] = len(rows) - item['correct']
        item['total'] = len(rows)
        item['metric'] = 'percentage-70-90-v1'
    try:
        item = record_event(path, item)
        st.session_state.portal_save_warning = False
    except sqlite3.Error:
        st.session_state.portal_save_warning = True
    st.session_state.setdefault('portal_events', {})[item['id']] = item
    return item


def start_test(path, bank, prepare, pool):
    from survey_feedback import reset_attempt
    reset_attempt()
    stage = st.session_state.trimestre
    same_game = st.session_state.get('game_completed') and st.session_state.get('completed_game_stage') == stage
    st.session_state.update(test_completed=False, game_completed=bool(same_game))
    for key in ('journey_test_score', 'tutor_attempt'):
        st.session_state.pop(key, None)
    if not same_game:
        for key in ('nutrition_session', 'journey_game_score', 'game_review'):
            st.session_state.pop(key, None)
    st.session_state.examen = prepare(pool(bank[stage], stage), 10)
    st.session_state.test_stage = stage
    begin_activity(path, 'test')
    route('test')


def start_game(path):
    for key in ('nutrition_session', 'game_review', 'journey_game_score', 'tutor_attempt'):
        st.session_state.pop(key, None)
    st.session_state.game_completed = False
    begin_activity(path, 'game')
    route('juego')


def back(label='← Volver al menú'):
    if st.button(label, key='portal_back'):
        route('etapa')


def heading(title, copy):
    st.markdown(f'<p class="portal-kicker">VIDA NUEVA · CUIDADO MATERNO INFANTIL</p><h1>{html.escape(title)}</h1><p class="portal-sub">{html.escape(copy)}</p>', unsafe_allow_html=True)


def render_portal(path, bank, prepare, pool):
    st.markdown('<style>'+Path(__file__).with_name('portal.css').read_text(encoding='utf-8')+'</style>', unsafe_allow_html=True)
    with st.container(key='patient_portal'):
        phase = st.session_state.fase
        if phase == 'etapa':
            with st.container(key='patient_dashboard'):
                show_dashboard(path)
        elif phase == 'puntos_clave':
            show_lessons(path)
        elif phase == 'actividades':
            show_games(path, bank, prepare, pool)
        elif phase == 'senales':
            show_signals(path)
        elif phase == 'asesoria':
            with st.container(key='nia_consultation'):
                show_advice(path)
        elif phase == 'progreso':
            show_progress()
            contact_panel(path)


def show_dashboard(path):
    with st.container(horizontal=True, key='nia_menu_header', vertical_alignment='center'):
        st.markdown('<div class="portal-top">'+illustration('play', STAGES.index(st.session_state.trimestre))+'<div><p class="portal-kicker">VIDA NUEVA · CUIDADO MATERNO INFANTIL</p><h1>Aprende. Cuídate. Decide.</h1></div></div>', unsafe_allow_html=True)
        st.button('Activar voz de Nia' if is_muted() else 'Silenciar a Nia', key='nia_menu_sound',
                  icon=':material/volume_off:' if is_muted() else ':material/volume_up:',
                  on_click=toggle_voice, width='content')
    st.markdown(f'<p class="portal-sub">Hola, {html.escape(st.session_state.user)}. Elige tu etapa y cómo quieres aprender.</p>', unsafe_allow_html=True)
    selected = st.selectbox('Tu etapa de cuidado', STAGES,
                            index=STAGES.index(st.session_state.trimestre), format_func=lambda s: LABELS[s], key='portal_stage',
                            on_change=lambda: st.session_state.update(trimestre=st.session_state.portal_stage))
    st.session_state.trimestre = selected
    progress = stage_progress(st.session_state.get('portal_events', {}).values(), selected, st.session_state.get('participant_id'))
    finished = sum(bool(progress[a]['result']) for a in ('test', 'game', 'signals'))
    guide = 'Guía recorrida' if progress['learn']['result'] else 'Guía disponible'
    st.markdown(f'<div class="portal-progress-strip"><span>{icon("calendar")} {html.escape(PERIODS[STAGES.index(selected)])}</span><span>{guide}</span><span>{finished}/3 actividades</span></div>', unsafe_allow_html=True)
    cols = st.columns(3)
    for col, kind, title, desc, button, target in zip(cols,
            ['learn', 'play', 'help'], ['Puntos clave', '¿Quieres jugar?', '¿Necesitas asesoría?'],
            ['Cuidados y señales de alarma en 5 módulos a tu ritmo.', 'Practica cómo actuar ante una situación de tu etapa.', 'Pregunta a Nia o escribe a un profesional por WhatsApp.'],
            ['EXPLORAR MI ETAPA', 'JUGAR AHORA', 'CONSULTAR CON NIA'],
            ['puntos_clave', 'juego', 'asesoria']):
        with col:
            with st.container(key=f'portal_module_{kind}'):
                st.markdown(f'<div class="portal-tile {kind}"><div class="portal-tile-heading"><div class="portal-artwork">{illustration(kind, STAGES.index(selected))}</div><h2>{title}</h2></div><p>{desc}</p></div>', unsafe_allow_html=True)
                if st.button(button, use_container_width=True):
                    if target == 'juego':
                        start_game(path)
                    if target == 'puntos_clave':
                        begin_activity(path, 'learn')
                        st.session_state.lesson_index = 0
                        st.session_state.lesson_seen = set()
                        st.session_state.guide_visit = uuid.uuid4().hex
                        st.session_state.pop('guide_section', None)
                    route(target)
            if kind == 'play' and st.button('Ver test y otras actividades', key='portal_other_activities', type='tertiary', use_container_width=True):
                route('actividades')
            if kind == 'help' and st.button('Contactar a un profesional', key='portal_professionals',
                                            icon=':material/chat:', width='stretch'):
                show_nia_contacts(path)
    with st.container(key='portal_dashboard_footer'):
        motion, progress_button, exit_button = st.columns([1.1, 1.8, .65], vertical_alignment='center')
        with motion:
            animated = st.toggle('Animaciones del menú', value=st.session_state.get('portal_animations_enabled', True), key='portal_menu_motion',
                                 on_change=lambda: st.session_state.update(portal_animations_enabled=st.session_state.portal_menu_motion))
        if not animated:
            st.markdown('<style>.st-key-patient_portal .portal-painted,.st-key-patient_portal .portal-spark{animation:none!important}</style>', unsafe_allow_html=True)
        if progress_button.button('MI PROGRESO Y RESULTADOS', use_container_width=True):
            route('progreso')
        if exit_button.button('SALIR', key='portal_exit', use_container_width=True):
            for key in list(st.session_state):
                if key not in ('admin_autenticado',):
                    del st.session_state[key]
            route('login')
    st.caption('Ante una señal de alarma real, busca atención inmediata.')


def show_lessons(path):
    back()
    stage = st.session_state.trimestre
    event = st.session_state.get('portal_active_learn')
    if not event or event['stage'] != stage:
        begin_activity(path, 'learn')
        st.session_state.lesson_index = 0
        st.session_state.lesson_seen = set()
        new_guide_visit()
    heading('Puntos clave para cuidarte', LABELS[stage]+' · Nia te acompaña, una explicación a la vez')
    # Tabs keep both panels mounted and would play two narrations at once.
    section = st.segmented_control('¿Qué quieres aprender?', ['Guía de mi etapa', 'Señales de alarma'],
                                   default='Guía de mi etapa', required=True, key='guide_section',
                                   on_change=new_guide_visit, label_visibility='collapsed')
    if section == 'Guía de mi etapa':
        show_lesson_card(path, stage)
    else:
        show_warning_guide(stage)


def new_guide_visit():
    st.session_state.guide_visit = uuid.uuid4().hex


def guide_context(section, stage, index=0):
    visit = st.session_state.setdefault('guide_visit', uuid.uuid4().hex)
    return f'guide-{section}-{stage}-{index}-{visit}'


def show_lesson_card(path, stage):
    from prenatal_tutor import show_tutor
    index = st.session_state.get('lesson_index', 0)
    seen = st.session_state.setdefault('lesson_seen', set())
    modules = MODULES[stage]
    count = len(modules)
    module = modules[index]
    title, sub, source = module['title'], module['sub'], module['source']
    items = []
    for i, lesson in enumerate(modules):
        state = 'current' if i == index else ('done' if i in seen else '')
        marker = '✓' if i in seen and i != index else str(i+1)
        current = ' aria-current="step"' if i == index else ''
        items.append(f'<li class="{state}"{current} aria-label="Módulo {i+1}: {html.escape(lesson["title"])}"><span>{marker}</span><div><small>MÓDULO {i+1}</small>{html.escape(lesson["title"])}</div></li>')
    st.markdown(f'<ol class="guide-path" style="--module-count:{count}" aria-label="Tu recorrido de aprendizaje">'+''.join(items)+'</ol>', unsafe_allow_html=True)
    mode = 'Lectura' if is_muted() else 'Voz automática'
    st.markdown(f'<div class="guide-module-heading"><div><span class="eyebrow">MÓDULO {index+1} DE {count} · {html.escape(sub)}</span><h2>{html.escape(title)}</h2></div><span class="guide-voice-label">{mode} · 3 pasos</span></div>', unsafe_allow_html=True)
    ready = show_tutor(guide_cards(stage, index), guide_context('lesson', stage, index), guided=True)
    if ready:
        seen.add(index)
    st.caption(f'{len(seen)} de {count} módulos completados · [Fuente de este módulo]({source})')
    left, right = st.columns(2)
    if left.button('← ANTERIOR', disabled=index == 0, use_container_width=True):
        st.session_state.lesson_index -= 1
        new_guide_visit()
        st.rerun()
    if index < count - 1:
        if right.button('SIGUIENTE MÓDULO →', disabled=not ready, use_container_width=True) and ready:
            st.session_state.lesson_index += 1
            new_guide_visit()
            st.rerun()
    else:
        if right.button('LISTA PARA PRACTICAR', disabled=not ready or len(seen) != count, use_container_width=True):
            if ready and len(seen) == count:
                finish_activity(path, 'learn')
                route('actividades')
        contact_panel(path)
    if not ready:
        st.caption('Repasa los tres pasos para continuar. Puedes consultar las señales de alarma o volver al menú en cualquier momento.')
    st.caption('Las señales de alarma no son exclusivas de una etapa. La guía es educativa y no sustituye tu atención.')


def show_warning_guide(stage):
    from prenatal_tutor import show_tutor
    catalog = warning_catalog(stage)
    topic = st.selectbox('Elige una situación para aprender qué hacer', list(catalog),
                         format_func=lambda key: catalog[key]['title'],
                         key='warning_topic_'+stage, on_change=new_guide_visit)
    guide = catalog[topic]
    st.markdown(f'<div class="guide-alert"><span>{icon("care")}</span><div><h2>{html.escape(guide["title"])}</h2><p>{html.escape(guide["signal"])}</p><strong>{html.escape(guide["action"])}</strong><p>No esperes a terminar esta guía, el test o el juego.</p></div></div>', unsafe_allow_html=True)
    show_tutor(warning_cards(stage, topic), guide_context('warning-'+topic, stage), guided=True)
    st.caption('Puedes cambiar de situación en cualquier momento. Estas son señales importantes, no una lista de todas las posibles complicaciones. Pueden aparecer durante el embarazo y en el año después del parto.')
    st.markdown(f'[Consultar la fuente de esta señal]({guide["source"]})')
    st.caption('El riesgo educativo de tus resultados mide aprendizaje. Un buen puntaje no descarta una complicación ni sustituye una valoración médica.')


def show_games(path, bank, prepare, pool):
    back()
    heading('Aprende jugando', LABELS[st.session_state.trimestre]+' · Elige tu actividad')
    descriptions = [
        ('learn', '1 · Test educativo', 'Aprende con 10 preguntas. Nia te explica cada respuesta y repasa contigo los errores.', 'COMENZAR TEST'),
        ('play', '2 · Cuidar una vida', 'Acompaña a mamá: elige o arrastra decisiones ante una situación de tu etapa.', 'PRACTICAR DECISIONES'),
        ('care', '3 · Reconoce la señal', 'Clasifica 8 escenas: ¿requiere ayuda inmediata o representa un cuidado cotidiano?', 'RECONOCER SEÑALES')]
    progress = stage_progress(st.session_state.get('portal_events', {}).values(), st.session_state.trimestre, st.session_state.get('participant_id'))
    for i, (drawing, title, desc, label) in enumerate(descriptions):
        with st.container(border=True):
            left, right = st.columns([1, 5])
            left.markdown(icon(drawing), unsafe_allow_html=True)
            with right:
                st.subheader(title)
                st.write(desc)
                result = progress[('test', 'game', 'signals')[i]]['result']
                if result:
                    st.caption('✓ Ya la completaste en esta etapa. Puedes practicar de nuevo.')
                if st.button(label, use_container_width=True):
                    if i == 0:
                        start_test(path, bank, prepare, pool)
                    elif i == 1:
                        start_game(path)
                    else:
                        begin_activity(path, 'signals')
                        cards = recognition_cards(st.session_state.trimestre)
                        random.shuffle(cards)
                        st.session_state.signal_round = dict(cards=cards, answers=[], index=0, checked=False)
                        st.session_state.pop('tutor_attempt', None)
                        route('senales')
    st.caption('Puedes comenzar por cualquiera. El test enseña; las otras actividades te ayudan a aplicar lo aprendido.')


def show_signals(path):
    from prenatal_tutor import show_tutor
    state = st.session_state.get('signal_round')
    if not state:
        route('actividades')
    heading('Reconoce la señal', LABELS[st.session_state.trimestre]+' · Observa, decide y aprende')
    if state['index'] == len(state['cards']):
        rows = state['answers']
        score = game_accuracy(sum(r['correct'] for r in rows), len(rows))
        finish_activity(path, 'signals', rows, score)
        wrong = [r for r in rows if not r['correct']]
        cards = [dict(title='Nia · Repasemos juntas', text='Soy Nia, tu asistente de inteligencia artificial. Vamos a reforzar las decisiones que te hicieron dudar. Este resultado describe aprendizaje, no tu estado de salud.')]
        cards += [dict(title=r['topic'], text=r['feedback'], details=dict(question=r['question'], choice=r['selected'], answer=r['answer'], reason=r['feedback'], example='')) for r in wrong]
        if not wrong:
            cards.append(dict(title='¡Muy bien!', text='Reconociste todas las escenas. Sigue consultando tus dudas y buscando ayuda ante señales de alarma.'))
        ready = show_tutor(cards, 'signals-final', overlay=True)
        show_game_risk(score)
        st.caption('Se conserva la métrica: menos de 70 % alto; 70 % a menos de 90 % leve; 90–100 % sin riesgo educativo.')
        if ready:
            contact_panel(path)
        if st.button('VOLVER A MIS ACTIVIDADES', disabled=not ready, use_container_width=True):
            route('actividades')
        return
    row = state['cards'][state['index']]
    st.progress((state['index']+1)/len(state['cards']), text=f"Escena {state['index']+1} de {len(state['cards'])}")
    st.markdown(f'<div class="signal-scene">{icon("message")}<h2>{html.escape(row["situation"])}</h2></div>', unsafe_allow_html=True)
    st.caption('Clasifica lo que describe esta escena. No estás haciendo un diagnóstico.')
    if not state['checked']:
        left, right = st.columns(2)
        choice = None
        if left.button('PEDIR AYUDA AHORA', use_container_width=True):
            choice = 'Pedir ayuda ahora'
        if right.button('CUIDADO COTIDIANO', use_container_width=True):
            choice = 'Cuidado cotidiano'
        if choice:
            correct = choice == row['answer']
            state['answers'].append(dict(question=row['situation'], selected=choice, answer=row['answer'], correct=correct,
                                         feedback=row['reason'], topic=row['topic'], source=row['source']))
            state['checked'] = True
            st.rerun()
    else:
        answer = state['answers'][-1]
        title = '¡Bien identificado!' if answer['correct'] else 'Vamos a aclararlo juntas'
        st.success(title) if answer['correct'] else st.warning(title)
        st.write(row['reason'])
        st.markdown(f'[Fuente educativa]({row["source"]})')
        show_tutor([dict(title=title, text=title+'. '+row['reason'], textShown=True)], f"signal-{state['index']}", compact=True)
        if st.button('CONTINUAR', use_container_width=True):
            state['index'] += 1
            state['checked'] = False
            st.rerun()


def save_nia_response(question, response):
    history = st.session_state.setdefault('portal_chat', [])
    history.extend([dict(role='user', text=question),
                    dict(role='assistant', text=response['text'], source=response.get('source'))])
    del history[:-12]
    st.session_state.nia_response = dict(response)
    st.session_state.nia_response_id = uuid.uuid4().hex


def show_professional_contacts(path):
    st.caption('Ante una urgencia, acude a emergencias sin esperar una respuesta por WhatsApp.')
    # A directory configuration issue should never prevent access to results.
    try:
        entries = get_contacts(path)
    except (sqlite3.Error, OSError, ValueError):
        entries = []
    contacts = []
    for entry in entries if isinstance(entries, list) else []:
        if not isinstance(entry, dict) or not isinstance(entry.get('name'), str) or not entry['name'].strip():
            continue
        url = entry.get('url')
        try:
            if isinstance(url, str) and valid_contact(url):
                contacts.append(entry)
        except ValueError:
            continue
    if contacts:
        st.write('Elige con quién hablar. Tú decides qué escribir y cuándo enviarlo. Tu conversación con Nia queda aquí.')
    for info in contacts:
        label = ('WhatsApp · ' if info['url'].startswith('https://wa.me/') else 'Contactar · ') + info['name']
        st.link_button(label, info['url'], width='stretch')
    if not contacts:
        st.info('Utiliza el teléfono o canal que te entregaron en tus controles. Aún no hay un contacto configurado aquí.')


def contact_panel(path, *, expanded=False):
    # Opening the panel is local to the page. It must not resubmit an activity.
    with st.container(key='professional_panel'):
        with st.expander('Contactar a un profesional', icon=':material/chat:', expanded=expanded):
            show_professional_contacts(path)


@st.dialog('Nia te explica', width='medium', on_dismiss='rerun')
def show_nia_answer(path, response, context):
    from nia_knowledge import narration_card
    from prenatal_tutor import show_tutor
    with st.container(key='nia_answer'):
        if response.get('urgent'):
            st.error('Busca atención inmediata si esto te ocurre ahora. No esperes la voz ni un mensaje de WhatsApp.')
        show_tutor([narration_card(response)], context, advice=True)
        contact_panel(path, expanded=bool(response.get('refer')))
        if st.button('Hacer otra pregunta', key='nia_again', width='stretch'):
            st.rerun()


@st.dialog('Contactar a un profesional', width='medium')
def show_nia_contacts(path):
    with st.container(key='nia_contacts'):
        show_professional_contacts(path)


def show_advice(path):
    from prenatal_tutor import consultation_input
    from nia_knowledge import BY_ID, faq_response
    stage = st.session_state.trimestre
    reply = st.session_state.get('nia_response') if st.session_state.get('nia_voice_open') else None
    event = consultation_input(STAGES.index(stage), LABELS[stage], reply=reply)
    # A component value can survive reruns. One tap must create only one turn.
    if isinstance(event, dict) and event.get('nonce') and event['nonce'] != st.session_state.get('nia_last_event'):
        st.session_state.nia_last_event = event['nonce']
        action = event.get('action')
        if action == 'menu':
            st.session_state.pop('nia_voice_open', None)
            route('etapa')
        elif action == 'again':
            st.session_state.pop('nia_voice_open', None)
            st.rerun()
        elif action == 'contacts':
            show_nia_contacts(path)
        elif action == 'ask':
            query = event.get('question')
            query = query[:500].strip() if isinstance(query, str) else ''
            chosen = event.get('id')
            selected = BY_ID.get(chosen) if isinstance(chosen, str) else None
            if query or selected:
                response = faq_response(query, selected['id'] if selected else None)
                question = selected['title'] if selected and response.get('id') else query
                save_nia_response(question, response)
                if event.get('voice') is True:
                    st.session_state.nia_voice_open = True
                    st.rerun()
                show_nia_answer(path, response, 'nia-advice-' + st.session_state.nia_response_id)
    if reply:
        contact_panel(path, expanded=bool(reply.get('refer')))
    history = st.session_state.get('portal_chat', [])
    if history:
        with st.expander('Mis consultas de esta sesión'):
            for i in range(len(history) - 2, -1, -2):
                # A patient's message is plain text, never Markdown or a remote image.
                with st.chat_message('user'):
                    st.text(history[i]['text'])
                answer = history[i+1]
                with st.chat_message('assistant'):
                    st.write(answer['text'])
                    if answer.get('source'):
                        st.markdown(f'[Consultar fuente]({answer["source"]})')
    st.caption('Tus consultas se borran al cerrar sesión. Nia ofrece orientación educativa y no realiza diagnósticos.')


def show_progress():
    back()
    heading('Tu aprendizaje, paso a paso', 'Cada actividad suma una oportunidad para cuidarte')
    events = [e for e in st.session_state.get('portal_events', {}).values() if e['participant'] == st.session_state.get('participant_id')]
    complete = [r for r in events if r['status'] == 'completed']
    selected = st.selectbox('Consultar una etapa', STAGES, index=STAGES.index(st.session_state.trimestre), format_func=lambda s: LABELS[s], key='progress_stage')
    progress = stage_progress(events, selected, st.session_state.get('participant_id'))
    count = sum(bool(progress[a]['result']) for a in ('test', 'game', 'signals'))
    st.progress(count/3, text=f'{count} de 3 actividades completadas en {LABELS[selected].lower()}')
    for activity in ('learn', 'test', 'game', 'signals'):
        item = progress[activity]
        result = item['result']
        state = ('Guía recorrida' if activity == 'learn' else result.get('risk', 'Completada')) if result else ('Iniciada · pendiente de terminar' if item['started'] else 'Aún no iniciada')
        st.markdown(f'<div class="portal-progress-row"><span>{icon("calendar" if result else "record")}<strong>{ACTIVITIES[activity]}</strong></span><span>{html.escape(state)}</span></div>', unsafe_allow_html=True)
    st.caption('Se muestra el último resultado completado de cada actividad. Repetir una actividad no cuenta como completar una diferente.')
    if not complete:
        st.info('Empieza por Puntos clave o elige una actividad. Aquí aparecerán tus avances.')
    if complete:
        from admin_learning import local_date
        with st.expander('Mis participaciones de esta sesión'):
            for event in sorted(complete, key=lambda e: e.get('finished_at', e.get('started_at', '')), reverse=True):
                st.write(f"**{ACTIVITIES[event['activity']]} · {LABELS[event['stage']]}**")
                st.caption(local_date(event['finished_at'])+' · '+event.get('risk', 'Guía recorrida'))
    if st.session_state.get('portal_save_warning'):
        st.warning('Hay un resultado pendiente de guardar. El resumen sigue disponible en esta sesión.')
    st.caption('Las categorías expresan aprendizaje, no riesgo clínico. El profesional puede consultar los aciertos y los temas por reforzar.')
    if (st.session_state.get('test_completed') and st.session_state.get('game_completed')
            and st.session_state.get('test_stage') == selected == st.session_state.trimestre
            and st.session_state.get('completed_game_stage') == selected):
        if st.button('VER RANKING CONJUNTO', use_container_width=True):
            route('ranking')
