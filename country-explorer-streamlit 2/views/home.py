import math

import streamlit as st

from lib.countries import countries_or_stop, fmt_int, is_favorite, toggle_favorite

PER_PAGE = 12
COLS = 4

st.title("🌍 Country Explorer")
st.caption("Browse, search and filter every country. Data: REST Countries API.")

countries = countries_or_stop()

all_regions = sorted({c["region"] for c in countries if c["region"] != "—"})
all_languages = sorted({l for c in countries for l in c["languages"]})
all_currencies = sorted({cur for c in countries for cur in c["currencies"]})

# ---- Filters -------------------------------------------------------------
f1, f2, f3, f4, f5 = st.columns([3, 2, 2, 2, 2])
query = f1.text_input("Search", placeholder="Name, capital or code…")
region = f2.selectbox("Region", ["All"] + all_regions)
language = f3.selectbox("Language", ["All"] + all_languages)
currency = f4.selectbox("Currency", ["All"] + all_currencies)
sort_by = f5.selectbox(
    "Sort by",
    ["Name (A–Z)", "Name (Z–A)", "Population ↓", "Population ↑", "Area ↓", "Area ↑"],
)
only_favs = st.toggle("Favorites only")

q = query.strip().lower()
rows = [
    c
    for c in countries
    if (not q or q in c["name"].lower() or q in c["capital"].lower() or q == c["code"].lower())
    and (region == "All" or c["region"] == region)
    and (language == "All" or language in c["languages"])
    and (currency == "All" or currency in c["currencies"])
    and (not only_favs or is_favorite(c["code"]))
]

key, reverse = {
    "Name (A–Z)": ("name", False),
    "Name (Z–A)": ("name", True),
    "Population ↓": ("population", True),
    "Population ↑": ("population", False),
    "Area ↓": ("area", True),
    "Area ↑": ("area", False),
}[sort_by]
rows.sort(key=lambda c: c[key], reverse=reverse)

# ---- Pagination ----------------------------------------------------------
pages = max(1, math.ceil(len(rows) / PER_PAGE))
filter_sig = (q, region, language, currency, sort_by, only_favs)
if st.session_state.get("_home_sig") != filter_sig:
    st.session_state["_home_sig"] = filter_sig
    st.session_state["home_page"] = 1
page = min(st.session_state.get("home_page", 1), pages)

st.write(f"**{len(rows)}** countries")
if not rows:
    st.info("No countries match those filters.")
    st.stop()

start = (page - 1) * PER_PAGE
visible = rows[start : start + PER_PAGE]

for i in range(0, len(visible), COLS):
    cols = st.columns(COLS)
    for col, c in zip(cols, visible[i : i + COLS]):
        with col, st.container(border=True):
            if c["flag"]:
                st.image(c["flag"], width="stretch")
            st.subheader(c["name"], anchor=False)
            st.caption(f"{c['region']} · {c['capital']}")
            st.write(f"Population: {fmt_int(c['population'])}")
            b1, b2 = st.columns(2)
            if b1.button("Details", key=f"d_{c['code']}", width="stretch"):
                st.session_state["selected_country"] = c["code"]
                st.switch_page("views/detail.py")
            fav = is_favorite(c["code"])
            if b2.button(
                "❤️" if fav else "🤍",
                key=f"f_{c['code']}",
                width="stretch",
                help="Remove from favorites" if fav else "Add to favorites",
            ):
                toggle_favorite(c["code"])
                st.rerun()

if pages > 1:
    p1, p2, p3 = st.columns([1, 2, 1])
    if p1.button("← Previous", disabled=page <= 1):
        st.session_state["home_page"] = page - 1
        st.rerun()
    p2.markdown(
        f"<div style='text-align:center;padding-top:0.4rem'>Page {page} of {pages}</div>",
        unsafe_allow_html=True,
    )
    if p3.button("Next →", disabled=page >= pages):
        st.session_state["home_page"] = page + 1
        st.rerun()
