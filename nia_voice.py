"""One narration preference for a patient's Streamlit session."""
import streamlit as st


def is_muted():
    return st.session_state.get("nia_muted", False)


def _set_from_switch(key):
    st.session_state.nia_muted = not st.session_state[key]


def voice_switch(key):
    st.toggle("Voz de Nia", value=not is_muted(), key=key,
              help="Activa o silencia las explicaciones en todas las actividades. La música y el micrófono se controlan por separado.",
              on_change=_set_from_switch, args=(key,))


def toggle_voice():
    st.session_state.nia_muted = not is_muted()


def _component_changed(key):
    # Called before Streamlit rerenders, so other activities see the new value.
    value = st.session_state.get(key)
    if isinstance(value, dict) and value.get("action") == "nia_voice" and type(value.get("muted")) is bool:
        st.session_state.nia_muted = value["muted"]


def voice_settings(key):
    return dict(key=key, muted=is_muted(), on_change=lambda: _component_changed(key))
