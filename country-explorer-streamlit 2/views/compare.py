import pandas as pd
import plotly.express as px
import streamlit as st

from lib.countries import countries_or_stop, fmt_int

st.title("⚖️ Compare countries")
countries = countries_or_stop()
by_name = {c["name"]: c for c in countries}

POPULAR = ["United States", "China", "India", "Brazil", "Germany", "Japan"]
st.caption("Pick up to 8 countries.")
q1, q2 = st.columns([4, 1])
if q2.button("Popular picks", width="stretch"):
    st.session_state["cmp_pick"] = [p for p in POPULAR if p in by_name]
    st.rerun()

picked = q1.multiselect(
    "Countries",
    list(by_name),
    key="cmp_pick",
    max_selections=8,
    label_visibility="collapsed",
    placeholder="Choose countries…",
)

if len(picked) < 2:
    st.info("Select at least two countries to compare.")
    st.stop()

df = pd.DataFrame([by_name[n] for n in picked])
df["density"] = (df["population"] / df["area"].where(df["area"] > 0)).round(1)

c1, c2 = st.columns(2)
c1.plotly_chart(
    px.bar(df, x="name", y="population", title="Population", labels={"name": "", "population": ""}),
    width="stretch",
)
c2.plotly_chart(
    px.bar(df, x="name", y="area", title="Area (km²)", labels={"name": "", "area": ""}),
    width="stretch",
)
st.plotly_chart(
    px.bar(df, x="name", y="density", title="Population density (people / km²)",
           labels={"name": "", "density": ""}),
    width="stretch",
)

table = df[["name", "region", "capital", "population", "area", "density"]].rename(
    columns={"name": "Country", "region": "Region", "capital": "Capital",
             "population": "Population", "area": "Area (km²)", "density": "Density"}
)
st.dataframe(table, hide_index=True, width="stretch")
