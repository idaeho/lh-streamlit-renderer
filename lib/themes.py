import streamlit as st

_THEMES = {
    "modern":  {"primaryColor": "#3b82f6", "bg": "#ffffff", "text": "#0f172a"},
    "classic": {"primaryColor": "#1e3a8a", "bg": "#f8fafc", "text": "#111827"},
    "dark":    {"primaryColor": "#60a5fa", "bg": "#0b1220", "text": "#e2e8f0"},
}

def apply_theme(style: str):
    t = _THEMES.get(style, _THEMES["modern"])
    st.markdown(
        f"""
        <style>
        .stApp {{ background-color: {t['bg']}; color: {t['text']}; }}
        h1, h2, h3 {{ color: {t['primaryColor']}; }}
        </style>
        """,
        unsafe_allow_html=True,
    )

def get_layout(layout: str):
    """charts 컬렉션을 배치할 컬럼 제너레이터 반환."""
    if layout == "grid-2x2":
        def gen():
            while True:
                cols = st.columns(2)
                for c in cols:
                    yield c
        return gen()
    if layout == "monitor-wide":
        def gen():
            while True:
                cols = st.columns(3)
                for c in cols:
                    yield c
        return gen()
    # report-stack 기본
    def gen():
        while True:
            yield st.container()
    return gen()
