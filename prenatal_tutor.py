"""Sequential feedback with narrated and self-paced reading modes."""
import base64
import hashlib
import json
import uuid
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from voice_feedback import clip_path
from prenatal_theme import PALETTE
from nia_voice import voice_settings


def _spoken_card(card):
    item = dict(card)
    path = clip_path(item['text'])
    if path.is_file():
        item['audio'] = base64.b64encode(path.read_bytes()).decode('ascii')
    return item


def _tutor_component():
    return components.declare_component('prenatal_tutor', path=str(Path(__file__).parent / 'prenatal_tutor'))


def consultation_input(stage_index, stage_label, *, reply=None):
    from nia_knowledge import INTRO, narration_card, suggestion_data
    # The same keyed iframe keeps the audio context activated by the mic tap.
    if reply:
        return _tutor_component()(
            cards=[_spoken_card(narration_card(reply))],
            token='nia-voice-' + st.session_state.nia_response_id,
            voiceReply=dict(question=st.session_state.portal_chat[-2]['text'],
                            urgent=bool(reply.get('urgent'))),
            palette=PALETTE, advice=True, **voice_settings('nia_search'), default=None,
        )
    featured = [
        ['primer-control', 'ecografia', 'nauseas'],
        ['diabetes', 'preeclampsia', 'ejercicio'],
        ['movimientos', 'dormir', 'contracciones'],
        ['plan-parto', 'acompanante', 'liquido'],
        ['controles-posparto', 'lactancia', 'dormir-seguro'],
    ][stage_index]
    return _tutor_component()(
        cards=[_spoken_card(INTRO)], token='nia-home-v4-' + str(stage_index),
        discovery=dict(suggestion_data(), featured=featured, stage=stage_label),
        palette=PALETTE, advice=True, **voice_settings('nia_search'), default=None,
    )


def show_tutor(cards, context, compact=False, overlay=False, guided=False, advice=False):
    if not cards:
        return False
    attempt = st.session_state.setdefault('tutor_attempt', uuid.uuid4().hex)
    token = hashlib.sha256((attempt + context + json.dumps(cards, ensure_ascii=False)).encode()).hexdigest()
    completed_key = 'review_finished_' + token
    if overlay and st.session_state.get(completed_key):
        if st.session_state[completed_key] == 'skipped':
            st.caption('Omitiste el repaso. Tu resultado se mantiene.')
        else:
            st.success('Repaso terminado. Ya puedes continuar.')
        return True
    payload = [_spoken_card(card) for card in cards]
    component = _tutor_component()
    settings = voice_settings('tutor_' + token)
    if overlay:
        st.markdown('''<style>
        .st-key-animated_review_overlay {position:fixed!important;inset:0;z-index:999990;
        background:var(--vn-overlay);backdrop-filter:blur(7px);overflow:auto;
        padding:clamp(12px,4vh,40px) max(12px,calc((100vw - 1050px)/2));}
        .st-key-animated_review_overlay iframe {border-radius:28px;box-shadow:0 24px 80px var(--vn-overlay);}
        </style>''', unsafe_allow_html=True)
        with st.container(key='animated_review_overlay'):
            result = component(palette=PALETTE, cards=payload, token=token, compact=False, overlay=True, **settings, default=None)
    else:
        result = component(palette=PALETTE, cards=payload, token=token, compact=compact, guided=guided, advice=advice, **settings, default=None)
    current = isinstance(result, dict) and result.get('token') == token
    skipped = overlay and current and result.get('action') == 'skip_review'
    ready = current and result.get('completed') == len(cards)
    if overlay and (ready or skipped):
        st.session_state[completed_key] = 'skipped' if skipped else True
        st.rerun()
    return ready


def introduction():
    return {'title': 'Nia · Tu asistente de IA', 'text': 'Hola, soy Nia, tu asistente de inteligencia artificial de la aplicación prenatal. Te acompañaré a repasar lo aprendido, paso a paso. Soy una guía educativa y no sustituyo al personal de salud.'}
