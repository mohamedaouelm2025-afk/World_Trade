"""Data access for the REST Countries API (https://restcountries.com)."""
from __future__ import annotations

import requests
import streamlit as st

from lib.i18n import fmt_int, t  # noqa: F401  (fmt_int re-exported)

BASE = "https://restcountries.com/v3.1"
TIMEOUT = 20


def _get(url: str, **params):
    resp = requests.get(url, params=params or None, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()


@st.cache_data(ttl=60 * 60 * 24, show_spinner="Loading countries…")
def load_countries() -> list[dict]:
    """All countries, merged from two calls (the API caps `fields` at 10)."""
    core = _get(
        f"{BASE}/all",
        fields="name,cca2,cca3,flags,population,area,region,subregion,capital,latlng",
    )
    extra = _get(f"{BASE}/all", fields="cca3,languages,currencies,translations")
    extra_by_code = {c["cca3"]: c for c in extra}

    out = []
    for c in core:
        e = extra_by_code.get(c["cca3"], {})
        out.append(
            {
                "code": c["cca3"],
                "name": c["name"]["common"],
                "official": c["name"].get("official", ""),
                "name_fr": ((e.get("translations") or {}).get("fra") or {}).get("common", ""),
                "flag": (c.get("flags") or {}).get("png", ""),
                "flag_alt": (c.get("flags") or {}).get("alt") or c["name"]["common"],
                "population": c.get("population") or 0,
                "area": c.get("area") or 0.0,
                "region": c.get("region") or "—",
                "subregion": c.get("subregion") or "—",
                "capital": ", ".join(c.get("capital") or []) or "—",
                "latlng": c.get("latlng") or [],
                "languages": sorted((e.get("languages") or {}).values()),
                "currencies": sorted(
                    f"{v.get('name', '?')} ({v.get('symbol', '')})".replace(" ()", "")
                    for v in (e.get("currencies") or {}).values()
                ),
            }
        )
    return sorted(out, key=lambda x: x["name"])


@st.cache_data(ttl=60 * 60 * 24, show_spinner="Loading country…")
def load_detail(code: str) -> dict | None:
    """Full record for one country (no field cap on /alpha)."""
    data = _get(f"{BASE}/alpha/{code}")
    return data[0] if isinstance(data, list) and data else None


def toggle_favorite(code: str) -> None:
    favs: set = st.session_state.setdefault("favorites", set())
    favs.symmetric_difference_update({code})


def is_favorite(code: str) -> bool:
    return code in st.session_state.get("favorites", set())


def countries_or_stop() -> list[dict]:
    """Load countries or show a friendly error and stop the page."""
    try:
        return load_countries()
    except Exception as exc:  # network / API errors
        st.error(t("api_error"))
        st.caption(t("details_err", exc=exc))
        if st.button(t("retry")):
            load_countries.clear()
            st.rerun()
        st.stop()
