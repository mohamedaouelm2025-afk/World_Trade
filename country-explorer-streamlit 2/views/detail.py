import pandas as pd
import streamlit as st

from lib.countries import (
    countries_or_stop,
    fmt_int,
    is_favorite,
    load_detail,
    toggle_favorite,
)

countries = countries_or_stop()
by_code = {c["code"]: c for c in countries}
codes = [c["code"] for c in countries]

selected = st.session_state.get("selected_country")
default_idx = codes.index(selected) if selected in by_code else 0
code = st.selectbox(
    "Country",
    codes,
    index=default_idx,
    format_func=lambda x: by_code[x]["name"],
)
st.session_state["selected_country"] = code

try:
    d = load_detail(code)
except Exception as exc:
    st.error("Couldn't load that country right now.")
    st.caption(f"Details: {exc}")
    st.stop()
if not d:
    st.warning("No data found for that country.")
    st.stop()

name = d["name"]["common"]
left, right = st.columns([1, 2], gap="large")

with left:
    flag = (d.get("flags") or {}).get("png")
    if flag:
        st.image(flag, width="stretch")
    fav = is_favorite(code)
    if st.button("❤️ Remove from favorites" if fav else "🤍 Add to favorites"):
        toggle_favorite(code)
        st.rerun()
    gm = (d.get("maps") or {}).get("googleMaps")
    if gm:
        st.link_button("Open in Google Maps ↗", gm)

with right:
    st.title(name, anchor=False)
    st.caption(d["name"].get("official", ""))
    m1, m2, m3 = st.columns(3)
    m1.metric("Population", fmt_int(d.get("population", 0)))
    m2.metric("Area (km²)", fmt_int(d.get("area", 0)))
    m3.metric("Capital", ", ".join(d.get("capital") or []) or "—")

    langs = ", ".join(sorted((d.get("languages") or {}).values())) or "—"
    curs = ", ".join(
        f"{v.get('name')} ({v.get('symbol', '')})".replace(" ()", "")
        for v in (d.get("currencies") or {}).values()
    ) or "—"
    st.write(f"**Region:** {d.get('region', '—')} · {d.get('subregion', '—')}")
    st.write(f"**Languages:** {langs}")
    st.write(f"**Currencies:** {curs}")
    st.write(f"**Timezones:** {', '.join(d.get('timezones') or []) or '—'}")
    st.write(f"**Independent:** {'Yes' if d.get('independent') else 'No'} · "
             f"**UN member:** {'Yes' if d.get('unMember') else 'No'}")

latlng = d.get("latlng") or []
if len(latlng) == 2:
    st.subheader("Location", anchor=False)
    st.map(pd.DataFrame({"lat": [latlng[0]], "lon": [latlng[1]]}), zoom=3, size=40000)

borders = d.get("borders") or []
if borders:
    st.subheader("Bordering countries", anchor=False)
    cols = st.columns(min(len(borders), 6))
    for i, b in enumerate(borders):
        if b not in by_code:
            continue
        with cols[i % len(cols)]:
            if st.button(by_code[b]["name"], key=f"b_{b}", width="stretch"):
                st.session_state["selected_country"] = b
                st.rerun()
