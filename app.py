import streamlit as st

from lib.i18n import LANGS, t

st.set_page_config(page_title="Country Explorer", page_icon="🌍", layout="wide")

# Language is read before the pages are built so the menu titles follow it.
if "lang" not in st.session_state:
    st.session_state["lang"] = "en"

pages = [
    st.Page("views/home.py", title=t("nav_explore"), icon="🌍", default=True, url_path="explore"),
    st.Page("views/detail.py", title=t("nav_detail"), icon="📍", url_path="country"),
    st.Page("views/compare.py", title=t("nav_compare"), icon="⚖️", url_path="compare"),
    st.Page("views/favorites.py", title=t("nav_favorites"), icon="❤️", url_path="favorites"),
    st.Page("views/trade.py", title=t("nav_trade"), icon="🚢", url_path="trade"),
]

pg = st.navigation(pages)

with st.sidebar:
    st.radio(
        "Language / Langue",
        list(LANGS),
        format_func=LANGS.get,
        key="lang",
        horizontal=True,
    )

pg.run()
