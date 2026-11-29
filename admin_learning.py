"""Learning details rendered only behind the existing administrator login."""
from datetime import datetime, timezone, timedelta
import sqlite3

import pandas as pd
import streamlit as st

from feedback_examples import test_risk
from learning_attempts import read_attempts
from learning_metrics import game_risk, show_game_metric
from learning_score import ranking


def local_date(value):
    return datetime.fromisoformat(value).astimezone(timezone(timedelta(hours=-5))).strftime('%d/%m/%Y %H:%M')


def test_score_risk(score):
    # SQLite stores percentages as REAL; the quiz classifier expects an integer count.
    return test_risk(int(score / 10)) if score % 10 == 0 else 'Sin categoría: puntaje histórico no comparable'


def show_learning_admin(path):
    st.subheader('Seguimiento educativo · Test y juego')
    st.caption('Consulta los resultados de aprendizaje. Los niveles no representan riesgo clínico. Fechas de Ecuador continental.')
    try:
        attempts = read_attempts(path)
        best = ranking(path)
    except sqlite3.Error:
        st.error('No se pudo consultar el seguimiento. Actualiza los registros para reintentar.')
        return
    journeys_tab, ranking_tab = st.tabs(['Detalle de los recorridos', 'Ranking conjunto'])
    with journeys_tab:
        if not attempts:
            st.info('El detalle de respuestas se guardará en los nuevos recorridos. Los resultados anteriores conservan sus puntajes, pero no tienen respuestas individuales registradas.')
        else:
            c1, c2, c3 = st.columns([1.3, 1, 1])
            search = c1.text_input('Buscar participante', key='learning_search')
            stage = c2.selectbox('Etapa de cuidado', ['Todas'] + sorted({a['stage'] for a in attempts}), key='learning_stage')
            level = c3.selectbox('Riesgo educativo del juego', ['Todos', 'Riesgo educativo alto', 'Riesgo educativo leve', 'Sin riesgo educativo', 'Por evaluar'], key='learning_risk')
            selected = [a for a in attempts if search.casefold().strip() in a['name'].casefold()
                        and (stage == 'Todas' or stage == a['stage']) and (level == 'Todos' or level == a['game_risk'])]
            c1, c2, c3 = st.columns(3)
            c1.metric('Recorridos', len(selected))
            c2.metric('Juegos completados', sum(a['game_score'] is not None for a in selected))
            c3.metric('Juegos con riesgo educativo alto', sum(a['game_risk'] == 'Riesgo educativo alto' for a in selected))
            if not selected:
                st.info('No hay recorridos que coincidan con estos filtros.')
            else:
                records = [{'Participante': a['name'], 'Etapa': a['stage'], 'Fecha del test': local_date(a['test_finished_at']),
                            'Estado': 'Completado' if a['game_score'] is not None else 'Juego pendiente',
                            'Test: aciertos': a['test_correct'], 'Test: errores': a['test_errors'],
                            'Test %': a['test_score'], 'Riesgo test': a['test_risk'],
                            'Juego: aciertos': a['game_correct'] if a['game_total'] else None,
                            'Juego: errores': a['game_errors'] if a['game_total'] else None,
                            'Juego %': a['game_score'], 'Riesgo juego': a['game_risk'], 'Total /100': a['combined']} for a in selected]
                st.dataframe(records, hide_index=True, use_container_width=True)
                lookup = {a['attempt_id']: a for a in selected}
                attempt_id = st.selectbox('Abrir un recorrido', list(lookup), key='learning_detail',
                    format_func=lambda key: f"{lookup[key]['name']} · {lookup[key]['stage']} · {local_date(lookup[key]['test_finished_at'])} · {key[:6]}")
                entry = lookup[attempt_id]
                st.caption('Fecha del juego: ' + (local_date(entry['game_finished_at']) if entry['game_finished_at'] else 'Pendiente'))
                view = st.radio('Respuestas que deseas revisar', ['Por reforzar', 'Todas las respuestas', 'Aciertos'], horizontal=True, key='learning_answers')
                details = []
                for i, row in enumerate(entry['answers'], 1):
                    details.append({'Actividad': 'Test', 'Orden': i, 'Pregunta o situación': row['question'],
                        'Elección': row['selected'], 'Resultado': 'Acierto' if row['correct'] else 'Por reforzar',
                        'Respuesta o acción adecuada': row['answer'], 'Fundamento': row['feedback'], 'Ejemplo práctico': row.get('example', '')})
                for i, row in enumerate(entry['actions'], 1):
                    details.append({'Actividad': 'Juego', 'Orden': i, 'Pregunta o situación': row['situation'],
                        'Elección': row['name'], 'Resultado': 'Acierto' if row['good'] else 'Por reforzar',
                        'Respuesta o acción adecuada': row['name'] if row['good'] else row['recommended_action'],
                        'Fundamento': row['why'] or row['explanation'], 'Ejemplo práctico': row['practice']})
                visible = [r for r in details if view == 'Todas las respuestas' or r['Resultado'] == ('Acierto' if view == 'Aciertos' else 'Por reforzar')]
                if visible:
                    st.dataframe(visible, hide_index=True, use_container_width=True)
                else:
                    st.success('No hay respuestas en esta categoría para este recorrido.')
                # Neutralize spreadsheet formulas in free text before export.
                export_rows = [dict(Participante=entry['name'], Etapa=entry['stage'],
                    Fecha=local_date(entry['test_finished_at']), **{'Riesgo test': entry['test_risk'],
                    'Riesgo juego': entry['game_risk']}, **row) for row in details]
                frame = pd.DataFrame(export_rows).map(lambda x: "'" + x if isinstance(x, str) and x.startswith(('=', '+', '-', '@', '\t', '\r')) else x)
                st.download_button('DESCARGAR DETALLE DEL RECORRIDO (.CSV)', frame.to_csv(index=False).encode('utf-8-sig'),
                                   file_name='detalle_recorrido.csv', mime='text/csv', key='learning_download')
    with ranking_tab:
        completed = [r for r in best if r['complete']]
        st.caption('Mejor resultado de cada actividad. Puede proceder de distintos recorridos; el detalle anterior conserva cada intento por separado.')
        if completed:
            st.dataframe([{'Participante': r['nombre'], 'Test %': r['test'], 'Riesgo test': test_score_risk(r['test']),
                'Juego %': r['game'], 'Riesgo juego': game_risk(r['game']), 'Total /100': r['puntos']} for r in completed],
                hide_index=True, use_container_width=True)
        else:
            st.info('Todavía no hay participantes con ambas actividades completadas.')
        show_game_metric()
        st.caption('Test: 0–6 aciertos = riesgo educativo alto; 7–8 = leve; 9–10 = sin riesgo educativo. '
                   'Puntaje conjunto = (porcentaje del test + porcentaje del juego) ÷ 2.')
