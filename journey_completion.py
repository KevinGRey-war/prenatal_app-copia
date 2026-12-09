"""Guided game review before the combined ranking."""
import streamlit as st
from prenatal_tutor import show_tutor
from final_review import review_cards
from learning_metrics import game_accuracy, show_game_risk


def show_game_review():
    rows = st.session_state.get('game_review')
    stage = st.session_state.get('trimestre')
    answers = st.session_state.get('answers', []) if st.session_state.get('test_stage', stage) == stage else []
    st.subheader('Repaso final · Test y juego' if len(answers) == 10 else 'Repaso final · Cuidar una vida')
    cards = review_cards(answers, rows, standalone=not answers)
    if not cards:
        st.error('No se recuperaron las decisiones del juego. No podemos preparar el repaso todavía.')
        return False
    ready = show_tutor(cards, 'combined-final', compact=False, overlay=True)
    if ready:
        show_game_risk(game_accuracy(sum(row['good'] for row in rows), len(rows)))
    return ready
