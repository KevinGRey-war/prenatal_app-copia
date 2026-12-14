"""Colour layer shared by the welcome screen, questionnaire and patient hub."""
import streamlit as st


def apply_theme():
    st.markdown("""
    <style>
    :root {
        --ink:#2c284f;
        --muted:#615c78;
        --accent:#5740ab;
        --action:linear-gradient(115deg,#5141a6,#7644a5);
        --soft:#f0ebff;
        --line:#ded9f0;
        /* Legacy palette names used by the original questionnaire. */
        --pink:var(--accent);
        --pink-soft:var(--soft);
    }
    div.stButton > button {
        background:var(--action)!important;
        box-shadow:0 8px 22px #5033a634;
    }
    div.stButton > button:hover {box-shadow:0 10px 26px #5033a645}
    div[data-baseweb="input"],div[data-baseweb="select"] {
        background:linear-gradient(#fff,#fbfaff)!important;
        border-color:var(--line)!important;
    }
    div[data-baseweb="select"]:hover {border-color:#b8a6e8!important;box-shadow:0 8px 24px #5033a619!important}
    div[data-baseweb="input"]:focus-within,div[data-baseweb="select"]:focus-within {
        border-color:var(--accent)!important;
        box-shadow:0 0 0 4px #5c40ae20,0 8px 24px #5033a619!important;
    }
    div[data-testid="stTextInput"] input::placeholder {color:#756e87!important}
    .stRadio div[role="radiogroup"] > label:hover,
    .stRadio div[role="radiogroup"] > label:has(input:checked) {
        background:var(--soft);
        box-shadow:0 0 0 3px #5c40ae20;
    }
    [data-testid="stExpander"] summary {background:#edeaff!important;color:var(--ink)!important}
    [data-testid="stExpander"] summary:hover {background:#dfdafa!important}
    [data-testid="stExpander"] summary :is(p,span,svg) {color:var(--ink)!important}
    [data-testid="stExpander"] summary svg {fill:currentColor!important}
    </style>
    """, unsafe_allow_html=True)
