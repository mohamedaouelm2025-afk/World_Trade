# 🌍 Country Explorer (Streamlit)

A Streamlit port of the *Country Explorer + World Trade* React project.

| Page | What it does |
|---|---|
| **Explore** | Search, filter (region / language / currency), sort and paginate every country |
| **Country detail** | Facts, location map, Google Maps link, clickable bordering countries |
| **Compare** | Population, area and density charts for up to 8 countries |
| **Favorites** | Countries you've hearted (kept for the current browser session) |
| **World trade** | The original D3 trade-corridor map, plus native charts for GDP/exports/imports and top trading partners |

Country data comes live from the [REST Countries API](https://restcountries.com). Trade data is bundled in `data/trade.json`.

## What's new

- **English / Français** switch in the sidebar. Menus, labels, charts, country names (from the API's French translations), regions and number formatting all follow it. Search ignores accents (`etats` finds *États-Unis*).
- **Neutral grey theme** for the app (`.streamlit/config.toml`, light and dark), the Plotly charts (`lib/theme.py`) and the trade map's palette.
- **Trade map flows on demand.** The map starts clean. Click a country (or a corridor) to draw its flows. A **Flows** switch on the map chooses: *Selected* (default, only the clicked country), *Main* (the 24 largest corridors) or *All*.

Not translated: the text inside the D3 trade map itself (events, guided tour, notes) and language names in the filters, which come from the API in English.

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy (GitHub → Streamlit Community Cloud)

1. Create a new GitHub repo and push this folder:
   ```bash
   git init && git add . && git commit -m "Country Explorer Streamlit app"
   git branch -M main
   git remote add origin https://github.com/<you>/<repo>.git
   git push -u origin main
   ```
2. Go to <https://share.streamlit.io>, sign in with GitHub, click **Create app**.
3. Choose your repo, branch `main`, and main file path `app.py`, then **Deploy**.

Every `git push` to `main` redeploys automatically.

## Differences from the React version

- **Favorites** are stored in the Streamlit session, not MongoDB, and there is **no login**. The Express/Mongo backend can't run on Streamlit Cloud. To persist favorites across visits, add a hosted database and `st.login()` / secrets (`.streamlit/secrets.toml`, never committed).
- The **Live Timer** page was not ported.
- The trade map needs internet access in the browser (it loads D3, TopoJSON and Google Fonts from CDNs).

## Project layout

```
app.py              navigation entry point
views/              one file per page
lib/countries.py    API access, caching, favorites helpers
lib/i18n.py         English/French strings and helpers
lib/theme.py        neutral chart colours
assets/trade/       bundled trade-map HTML (D3)
data/trade.json     trade dataset
```
