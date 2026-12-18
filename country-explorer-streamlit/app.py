import streamlit as st

st.set_page_config(
    page_title="Country Explorer", page_icon="🌍", layout="wide"
)

pages = [
    st.Page("views/home.py", title="Explore", icon="🌍", default=True),
    st.Page("views/detail.py", title="Country detail", icon="📍"),
    st.Page("views/compare.py", title="Compare", icon="⚖️"),
    st.Page("views/favorites.py", title="Favorites", icon="❤️"),
    st.Page("views/trade.py", title="World trade", icon="🚢"),
]

st.navigation(pages).run()
