import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent

st.title("🚢 World Trade Currents")


@st.cache_data
def load_trade() -> dict:
    return json.loads((ROOT / "data" / "trade.json").read_text(encoding="utf-8"))


EXPLORER = ROOT / "assets" / "trade" / "index.html"


def show_explorer(height: int = 820) -> None:
    """Embed the bundled (trusted) trade map. Newer Streamlit has st.iframe;
    older versions fall back to components.html."""
    if hasattr(st, "iframe"):
        st.iframe(EXPLORER, height=height)
    else:  # pragma: no cover
        import streamlit.components.v1 as components

        components.html(EXPLORER.read_text(encoding="utf-8"), height=height, scrolling=True)


explorer, analytics = st.tabs(["🗺️ Interactive map", "📈 Data explorer"])

with explorer:
    st.caption(
        "Global trade corridors, IMF/World Bank indicators and historical events. "
        "Needs internet access (it loads D3 and fonts from a CDN)."
    )
    show_explorer()

with analytics:
    data = load_trade()
    years = data["years"]
    names = {c["id"]: c["name"] for c in data["countries"]}
    ids = list(names)

    INDICATORS = {
        "GDP (US$ bn)": "gdp",
        "Exports of goods & services (US$ bn)": "x",
        "Imports of goods & services (US$ bn)": "m",
    }

    st.subheader("Indicators over time", anchor=False)
    c1, c2 = st.columns([3, 2])
    chosen = c1.multiselect(
        "Countries",
        ids,
        default=[i for i in ("USA", "CHN", "DEU", "JPN") if i in names],
        format_func=lambda i: names[i],
        key="trade_countries",
    )
    ind_label = c2.selectbox("Indicator", list(INDICATORS))
    ind_key = INDICATORS[ind_label]

    if chosen:
        frame = pd.DataFrame(
            {
                "Year": years,
                **{names[i]: data["ind"][i][ind_key] for i in chosen},
            }
        ).melt("Year", var_name="Country", value_name=ind_label)
        st.plotly_chart(
            px.line(frame, x="Year", y=ind_label, color="Country"),
            width="stretch",
        )
        if data.get("prelim"):
            st.caption(f"{data['prelim']} figures are preliminary. Taiwan values are approximate.")
    else:
        st.info("Choose at least one country.")

    st.subheader("Top trading partners", anchor=False)
    p1, p2, p3 = st.columns(3)
    focus = p1.selectbox("Country", ids, index=ids.index("USA") if "USA" in ids else 0,
                         format_func=lambda i: names[i], key="partner_country")
    year = p2.select_slider("Year", options=years, value=years[-1])
    direction = p3.radio("Direction", ["Exports to", "Imports from"], horizontal=True)
    yi = years.index(year)

    rows = []
    for f in data["flows"]:
        v = f["v"][yi] if yi < len(f["v"]) else None
        if v is None:
            continue
        if direction == "Exports to" and f["e"] == focus:
            rows.append({"Partner": names.get(f["i"], f["i"]), "US$ bn": v})
        elif direction == "Imports from" and f["i"] == focus:
            rows.append({"Partner": names.get(f["e"], f["e"]), "US$ bn": v})

    if rows:
        top = pd.DataFrame(rows).nlargest(10, "US$ bn").sort_values("US$ bn")
        st.plotly_chart(
            px.bar(top, x="US$ bn", y="Partner", orientation="h"),
            width="stretch",
        )
        st.caption("Bilateral flows are only available for the corridors in the dataset.")
    else:
        st.info(f"No {direction.lower()} data in the dataset for {names[focus]} in {year}.")
