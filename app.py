import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Country Explorer — World Trade",
    page_icon="🌍",
    layout="wide",
)

st.title("🌍 Country Explorer — World Trade")

DATA_PATH = Path("combined-project/public/data/trade.json")

if not DATA_PATH.exists():
    # Fallback to the trade subfolder copy if needed
    DATA_PATH = Path("combined-project/public/trade/data/data.json")

if not DATA_PATH.exists():
    st.error("Could not find `trade.json` or `data.json` in `combined-project/public/`.")
    st.stop()


@st.cache_data
def load_trade_data(path: Path) -> pd.DataFrame:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return pd.json_normalize(raw)
    if isinstance(raw, dict):
        # Handle {"countries": [...]} or {"data": [...]} wrappers
        for key in ("countries", "data", "items", "records"):
            if key in raw and isinstance(raw[key], list):
                return pd.json_normalize(raw[key])
        # Handle dict keyed by country name/code: {"USA": {...}, "FRA": {...}}
        if all(isinstance(v, dict) for v in raw.values()):
            rows = [{"country_key": k, **v} for k, v in raw.items()]
            return pd.json_normalize(rows)
        return pd.json_normalize(raw)
    return pd.DataFrame()


df = load_trade_data(DATA_PATH)

if df.empty:
    st.warning("Loaded JSON is empty or has an unexpected format.")
    st.stop()

# Sidebar controls
st.sidebar.header("Map Settings")

# Auto-detect country column
str_cols = [c for c in df.columns if df[c].dtype == "object"]
num_cols = [c for c in df.select_dtypes(include="number").columns]

default_loc = next(
    (c for c in str_cols if any(k in c.lower() for k in ("iso", "code", "country", "name"))),
    str_cols[0] if str_cols else None,
)

if not default_loc or not num_cols:
    st.info("Could not auto-detect country and numeric trade columns. Here is a preview of your data:")
    st.dataframe(df.head(50), use_container_width=True)
    st.stop()

loc_col = st.sidebar.selectbox("Country / ISO Column", str_cols, index=str_cols.index(default_loc))
metric_col = st.sidebar.selectbox("Metric to Display", num_cols)

location_mode = st.sidebar.radio(
    "Location Format",
    ["country names", "ISO-3"],
    index=1 if any(k in loc_col.lower() for k in ("iso", "code")) else 0,
)

projection = st.sidebar.selectbox(
    "Map Projection",
    ["natural earth", "orthographic", "mercator", "equirectangular"],
    index=0,
)

color_scale = st.sidebar.selectbox(
    "Color Theme",
    ["Viridis", "Plasma", "Turbo", "Blues", "YlGnBu", "Teal"],
    index=0,
)

# Build high-quality interactive choropleth map
fig = px.choropleth(
    df,
    locations=loc_col,
    locationmode=location_mode,
    color=metric_col,
    hover_name=loc_col,
    color_continuous_scale=color_scale,
    projection=projection,
    title=f"{metric_col} by Country",
)

fig.update_layout(
    margin=dict(l=0, r=0, t=45, b=0),
    height=650,
    geo=dict(
        showframe=False,
        showcoastlines=True,
        coastlinecolor="#cbd5e1",
        showocean=True,
        oceancolor="#0f172a",
        showland=True,
        landcolor="#1e293b",
        bgcolor="rgba(0,0,0,0)",
    ),
)

st.plotly_chart(fig, use_container_width=True)

with st.expander("View Underlying Data Table"):
    st.dataframe(df, use_container_width=True)
