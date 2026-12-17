"""One palette for the Streamlit pages and the isolated component documents."""
from pathlib import Path

import streamlit as st

PALETTE = Path(__file__).with_name("vida_palette.css").read_text(encoding="utf-8")


def apply_theme():
    st.markdown("<style>" + PALETTE + """
    :root {
        --ink:var(--vn-ink);
        --muted:var(--vn-muted);
        --line:var(--vn-line);
        --pink:var(--vn-accent);
        --pink-soft:var(--vn-soft);
        --violet:var(--vn-accent);
        --teal:var(--vn-bright);
        --shadow:0 14px 36px var(--vn-shade);
    }
    .stApp {background:var(--vn-page)}
    .brand-title,.screen-title,.question-title {color:var(--vn-ink)!important}
    .brand-subtitle {color:var(--vn-accent)!important}
    .admin-access-copy,.side-card,.quiz-side,.question-card,.ranking-row,[data-testid="stMetric"] {
        background:var(--vn-glass);
        border-color:var(--vn-line);
        box-shadow:0 6px 20px var(--vn-shade);
    }
    .quiz-instruction {background:var(--vn-soft);color:var(--vn-deep);border-color:var(--vn-line)}
    div.stButton > button {
        background:var(--vn-action)!important;
        box-shadow:0 6px 18px var(--vn-glow);
    }
    /* The help tooltip can add a wrapper around the professional access button. */
    .st-key-abrir_panel_admin div.stButton button {
        background:var(--vn-soft)!important;
        color:var(--vn-deep)!important;
        border:1px solid var(--vn-stroke)!important;
        box-shadow:0 5px 14px var(--vn-shade)!important;
    }
    .st-key-abrir_panel_admin div.stButton button :is(p,span) {color:var(--vn-deep)!important}
    .st-key-abrir_panel_admin div.stButton button:hover {background:var(--vn-tint)!important}
    [data-testid="stCaptionContainer"] {opacity:1!important;color:var(--vn-muted)!important}
    div.stButton > button:hover:not(:disabled) {background:var(--vn-hover)!important}
    div.stButton > button:disabled {
        color:var(--vn-muted)!important;background:var(--vn-line)!important;
        box-shadow:none!important;opacity:1;
    }
    div.stButton > button:disabled p {color:var(--vn-muted)!important}
    div[data-baseweb="input"],div[data-baseweb="select"] {
        background:var(--vn-paper)!important;
        border-color:var(--line)!important;
    }
    div[data-baseweb="select"]:hover {border-color:var(--vn-stroke)!important;box-shadow:var(--shadow)!important}
    div[data-baseweb="input"]:focus-within,div[data-baseweb="select"]:focus-within {
        border-color:var(--vn-accent)!important;
        box-shadow:0 0 0 4px var(--vn-glow)!important;
    }
    div[data-testid="stTextInput"] input::placeholder {color:var(--vn-muted)!important}
    .stRadio div[role="radiogroup"] > label {border-color:var(--vn-line)}
    .stRadio div[role="radiogroup"] > label:hover,
    .stRadio div[role="radiogroup"] > label:has(input:checked) {
        background:var(--vn-soft);
        border-color:var(--vn-accent);
        box-shadow:0 0 0 3px var(--vn-glow);
    }
    .success-box {color:var(--vn-good);border-color:var(--vn-good-line);background:var(--vn-good-bg)}
    .error-box {color:var(--vn-alert);border-color:var(--vn-alert-line);background:var(--vn-alert-bg)}
    [data-testid="stExpander"] summary {background:var(--vn-soft)!important;color:var(--ink)!important}
    [data-testid="stExpander"] summary:hover {background:var(--vn-tint)!important}
    [data-testid="stExpander"] summary :is(p,span,svg) {color:var(--ink)!important}
    [data-testid="stExpander"] summary svg {fill:currentColor!important}
    .st-key-professional_panel summary {min-height:48px;border-radius:12px}
    .st-key-professional_panel summary p {font-weight:700!important}
    .st-key-professional_panel [data-testid="stLinkButton"] a {
        min-height:46px!important;border-radius:12px!important;background:var(--vn-soft)!important;
        border:1px solid var(--vn-stroke)!important;color:var(--vn-deep)!important
    }
    .st-key-professional_panel [data-testid="stLinkButton"] a p {color:var(--vn-deep)!important}
    .st-key-professional_panel [data-testid="stLinkButton"] a:hover {background:var(--vn-tint)!important}
    [data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) {
        background:var(--vn-soft)!important;color:var(--vn-deep)!important;
    }
    </style>
    """, unsafe_allow_html=True)
