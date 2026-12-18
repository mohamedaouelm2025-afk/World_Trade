import streamlit as st

from lib.countries import countries_or_stop, fmt_int, toggle_favorite

st.title("❤️ Favorites")
countries = countries_or_stop()
favs = st.session_state.get("favorites", set())
rows = [c for c in countries if c["code"] in favs]

if not rows:
    st.info("No favorites yet. Tap 🤍 on a country in Explore.")
    st.stop()

st.caption(
    "Favorites live in this browser session only — they reset when you refresh or close the tab."
)
for c in rows:
    with st.container(border=True):
        a, b, d, e = st.columns([1, 4, 1.3, 1.3], vertical_alignment="center")
        if c["flag"]:
            a.image(c["flag"], width=70)
        b.markdown(f"**{c['name']}**  \n{c['region']} · {c['capital']} · pop. {fmt_int(c['population'])}")
        if d.button("Details", key=f"fd_{c['code']}", width="stretch"):
            st.session_state["selected_country"] = c["code"]
            st.switch_page("views/detail.py")
        if e.button("Remove", key=f"fr_{c['code']}", width="stretch"):
            toggle_favorite(c["code"])
            st.rerun()
