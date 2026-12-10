"""Professional-only participation overview and contact configuration."""
import os
import pandas as pd
import streamlit as st
from portal_store import read_events, flush_pending, get_contacts, save_contacts, ACTIVITIES
from portal_content import LABELS
from admin_learning import local_date
from portal_progress import latest_completed, reinforcement_rows


def safe_cell(value):
    return "'"+value if isinstance(value, str) and value.startswith(('=', '+', '-', '@', '\t', '\r')) else value


def show_portal_admin(path):
    # Do not rely solely on where this function is imported.
    if not st.session_state.get('admin_autenticado'):
        return
    st.subheader('Participaciones · Aprender, practicar y reforzar')
    overview, config = st.tabs(['Seguimiento de actividades', 'Contacto y almacenamiento'])
    with overview:
        remote_ok = True
        try:
            rows = read_events(path, remote=True)
        except Exception:
            remote_ok = False
            rows = read_events(path)
            st.warning('No se pudo consultar el historial remoto. Esta vista muestra solo los registros locales; no representa todo el historial.')
        if rows:
            c1, c2, c3 = st.columns(3)
            query = c1.text_input('Nombre o código de participante', key='portal_admin_search').strip().casefold()
            stage = c2.selectbox('Etapa', ['Todas']+list(LABELS), format_func=lambda s: LABELS.get(s, s), key='portal_admin_stage')
            activity = c3.selectbox('Actividad', ['Todas']+list(ACTIVITIES), format_func=lambda s: ACTIVITIES.get(s, s), key='portal_admin_activity')
            selected = [r for r in rows if (not query or query in r['name'].casefold() or query in r['participant'])
                        and (stage == 'Todas' or r['stage'] == stage) and (activity == 'Todas' or r['activity'] == activity)]
            done = [r for r in selected if r['status'] == 'completed']
            c1, c2, c3 = st.columns(3)
            c1.metric('Participantes', len({r['participant'] for r in selected}))
            c2.metric('Actividades terminadas', len(done))
            c3.metric('Iniciadas sin terminar', len(selected)-len(done))
            latest = [r for r in latest_completed(selected) if r['activity'] != 'learn']
            st.markdown('#### Qué reforzar en la próxima orientación')
            st.caption('Último intento completado de cada actividad, por paciente y etapa. Las repeticiones anteriores permanecen en el historial. No se suman porcentajes de actividades diferentes.')
            if latest:
                summary = [dict(Participante=r['name'], Código=r['participant'], Etapa=LABELS[r['stage']],
                                Actividad=ACTIVITIES[r['activity']], Aciertos=r.get('correct'),
                                Respuestas=r.get('total'), Errores=r.get('errors'), Porcentaje=r.get('score'),
                                Nivel=r.get('risk', 'No evaluado'), Final=local_date(r['finished_at'])) for r in latest]
                st.dataframe(summary, hide_index=True, use_container_width=True)
                missed = reinforcement_rows(selected)
                needs = [dict(Participante=r['name'], Código=r['participant'], Etapa=LABELS[r['stage']],
                              Actividad=ACTIVITIES[r['activity']], **{'Situación por reforzar': r['question'],
                              'Respuesta elegida': r['selected'], 'Respuesta adecuada': r['answer'],
                              'Fundamento': r['feedback'], 'Ejemplo para orientar': r['example']}) for r in missed]
                if needs:
                    st.dataframe(needs, hide_index=True, use_container_width=True)
                    st.download_button('DESCARGAR PLAN DE REFUERZO (.CSV)',
                                       pd.DataFrame(needs).map(safe_cell).to_csv(index=False).encode('utf-8-sig'),
                                       file_name='refuerzo_prenatal.csv', mime='text/csv')
                else:
                    st.success('Los últimos intentos completados no tienen errores registrados. Puedes reforzar las señales de alarma y resolver dudas.')
            else:
                st.info('Completar una guía no genera un nivel de riesgo. El resumen aparecerá cuando se termine una actividad evaluada.')
            st.markdown('#### Historial de participaciones')
            records = [dict(Participante=r['name'], Código=r['participant'][:10], Etapa=LABELS[r['stage']],
                            Actividad=ACTIVITIES[r['activity']], Fecha=local_date(r['started_at']),
                            Estado='Completada' if r['status'] == 'completed' else 'Iniciada',
                            Aciertos=r.get('correct'), Errores=r.get('errors'), Porcentaje=r.get('score'),
                            Nivel=r.get('risk', 'No evaluado')) for r in selected]
            st.dataframe(records, hide_index=True, use_container_width=True)
            if selected:
                lookup = {r['id']: r for r in selected}
                key = st.selectbox('Revisar una participación', list(lookup), key='portal_admin_detail',
                    format_func=lambda k: f"{lookup[k]['name']} · {ACTIVITIES[lookup[k]['activity']]} · {local_date(lookup[k]['started_at'])} · {k[:6]}")
                item = lookup[key]
                details = [dict(Tema=a.get('topic', item['stage']), Situación=a['question'],
                                Elección=a['selected'], Resultado='Acierto' if a['correct'] else 'Por reforzar',
                                Respuesta=a['answer'], Explicación=a['feedback'], Ejemplo=a.get('example', '')) for a in item.get('answers', [])]
                only_errors = st.checkbox('Mostrar solo lo que necesita refuerzo', value=True, key='portal_only_errors')
                visible = [r for r in details if not only_errors or r['Resultado'] == 'Por reforzar']
                if visible:
                    st.dataframe(visible, hide_index=True, use_container_width=True)
                else:
                    st.info('No hay respuestas por reforzar en esta vista. Una guía leída no se califica como un test.')
                export_rows = []
                for r in selected:
                    base = dict(ID=r['id'], Participante=r['name'], Código=r['participant'], Etapa=LABELS[r['stage']],
                                Actividad=ACTIVITIES[r['activity']], Inicio=local_date(r['started_at']),
                                Final=local_date(r['finished_at']) if r.get('finished_at') else '', Estado=r['status'],
                                Aciertos=r.get('correct'), Errores=r.get('errors'), Porcentaje=r.get('score'), Nivel=r.get('risk', 'No evaluado'))
                    for a in r.get('answers') or [{}]:
                        export_rows.append(base | {'Pregunta': a.get('question', ''), 'Elegida': a.get('selected', ''),
                            'Respuesta adecuada': a.get('answer', ''), 'Correcta': a.get('correct', ''), 'Explicación': a.get('feedback', ''), 'Ejemplo': a.get('example', '')})
                frame = pd.DataFrame(export_rows).map(safe_cell)
                st.download_button('EXPORTAR PARTICIPACIONES Y RESPUESTAS (.CSV)', frame.to_csv(index=False).encode('utf-8-sig'),
                                   file_name='participaciones_prenatal.csv', mime='text/csv')
            st.caption('Cada ingreso de paciente tiene un código de sesión: personas con el mismo nombre no se mezclan en este seguimiento. Un nuevo ingreso genera otro código. El ranking histórico conserva su identificación anterior por nombre.')
        else:
            st.info('Aquí se registrarán las nuevas participaciones en Puntos clave y las tres actividades.')
        st.caption('Métrica conservada: aciertos ÷ respuestas realizadas × 100. Menos de 70 %: alto; 70 % a menos de 90 %: leve; 90–100 %: sin riesgo educativo. En el test de 10 preguntas equivale a 0–6, 7–8 y 9–10 aciertos. Las guías no tienen puntaje. Ningún resultado diagnostica riesgo clínico.')
    with config:
        contacts = get_contacts(path)
        st.write('**Contactos profesionales para pacientes**')
        with st.form('professional_contact'):
            edited = st.data_editor(pd.DataFrame(contacts), num_rows='dynamic', hide_index=True,
                                   column_config={'name': 'Profesional o centro', 'url': 'Enlace de WhatsApp o contacto'},
                                   key='professional_contacts_editor', use_container_width=True)
            if st.form_submit_button('GUARDAR CONTACTOS'):
                try:
                    save_contacts(path, edited.fillna('').to_dict('records'))
                    st.success('Contactos guardados. Ya aparecen en Asesoría.')
                except ValueError as e:
                    st.error(str(e))
        st.caption('Los tres contactos iniciales se conservan con la aplicación. Los cambios del formulario se guardan localmente; para conservar cambios al recrearse el servidor, utiliza PROFESSIONAL_CONTACTS_JSON en los secretos del despliegue.')
        cloud = bool(os.getenv('SUPABASE_URL') and os.getenv('SUPABASE_SERVICE_ROLE_KEY'))
        if cloud:
            st.info('Almacenamiento remoto configurado. Los resultados se guardan localmente y se sincronizan con Supabase; los fallos quedan pendientes de reintento.')
            if st.button('REINTENTAR SINCRONIZACIÓN'):
                if flush_pending(path):
                    st.success('No quedan participaciones locales pendientes de sincronizar.')
                else:
                    st.error('No se completó la sincronización. Revisa la conexión, la tabla y los secretos del servidor.')
        else:
            st.warning('Registro local de pruebas: los datos pueden perderse al recrearse el servidor. Para evidenciar las participaciones de forma duradera, activa Supabase antes de la revisión o exporta los registros.')
            st.write('Aplica migrations/portal_participations.sql en tu proyecto Supabase y configura SUPABASE_URL y SUPABASE_SERVICE_ROLE_KEY como secretos del servidor. Nunca compartas esa clave con pacientes ni la subas a GitHub.')
