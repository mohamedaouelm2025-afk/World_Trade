"""Download annual bilateral goods trade from the IMF (IMTS, formerly DOTS).

Status: written but NOT yet run. api.imf.org was blocked by the build
environment's network policy, so the dimension names and indicator codes
below are unverified. Run `discover` first and adjust `fetch` to match.

Usage:
  python3 fetch_imf.py discover   # print the IMTS dimensions and indicator codes
  python3 fetch_imf.py fetch      # download exports (FOB) and imports (CIF) for the 40 economies

Writes raw/imf/imf_raw/<ISO>.csv (one file per reporter) and
raw/imf/imf_bilateral.json  {"X": {"USA>CHN": {"2024": 143.5, ...}}, "M": {...}}  (US$ bn)
"""
import csv, io, json, os, sys, time, urllib.request, urllib.error

BASE3 = "https://api.imf.org/external/sdmx/3.0"
BASE21 = "https://api.imf.org/external/sdmx/2.1"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", "imf")
ISO = ("USA CAN MEX BRA ARG CHL DEU FRA GBR ITA ESP NLD BEL CHE POL SWE IRL NOR TUR RUS UKR "
       "CHN JPN KOR TWN IND BGD SGP VNM THA MYS IDN PHL SAU ARE QAT EGY NGA ZAF AUS").split()

def get(url, accept):
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "trade-currents-pipeline/1.0"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(2 ** (attempt + 1)); continue
            raise
        except urllib.error.URLError:
            if attempt < 3: time.sleep(2 ** (attempt + 1)); continue
            raise

def discover():
    js = json.loads(get(f"{BASE3}/structure/dataflow/IMF.STA/IMTS/+?references=all&detail=full",
                        "application/vnd.sdmx.structure+json;version=2.0.0"))
    data = js.get("data", js)
    for dsd in data.get("dataStructures", []):
        dims = dsd["dataStructureComponents"]["dimensionList"]["dimensions"]
        print("DIMENSIONS:", [d["id"] for d in dims])
    for cl in data.get("codelists", []):
        codes = cl.get("codes", [])
        if any(c["id"].startswith(("XG", "MG", "TX", "TM")) for c in codes) or "INDICATOR" in cl["id"]:
            print("CODELIST", cl["id"])
            for c in codes[:60]:
                nm = c.get("name") or (c.get("names") or {}).get("en")
                print("  ", c["id"], "|", nm)

def fetch(dim_order=None, ind_x="XG_FOB_USD", ind_m="MG_CIF_USD"):
    os.makedirs(f"{OUT}/imf_raw", exist_ok=True)
    partners = "+".join(ISO)
    res = {"X": {}, "M": {}}
    for rep in ISO:
        path = f"{OUT}/imf_raw/{rep}.csv"
        if not os.path.exists(path):
            key = f"{rep}.{ind_x}+{ind_m}.{partners}.A"
            url = f"{BASE3}/data/dataflow/IMF.STA/IMTS/+/{key}?c[TIME_PERIOD]=ge:1990"
            try:
                txt = get(url, "application/vnd.sdmx.data+csv;version=2.0.0")
            except urllib.error.HTTPError as e:
                print(rep, "HTTP", e.code, "-", e.read()[:200]); continue
            open(path, "w").write(txt)
            time.sleep(0.4)
        rows = list(csv.DictReader(io.StringIO(open(path).read())))
        if not rows: print(rep, "no rows"); continue
        cols = rows[0].keys()
        c_rep = next(c for c in cols if c.upper() in ("COUNTRY", "REF_AREA"))
        c_cp = next(c for c in cols if "COUNTERPART" in c.upper())
        c_ind = next(c for c in cols if c.upper() == "INDICATOR")
        c_t = next(c for c in cols if c.upper() == "TIME_PERIOD")
        c_v = next(c for c in cols if c.upper() == "OBS_VALUE")
        n = 0
        for r in rows:
            if r[c_v] in ("", "NaN"): continue
            cp = r[c_cp]
            if cp not in ISO or cp == r[c_rep]: continue
            v = float(r[c_v])
            # IMTS values are reported in US$ (scale given by UNIT_MULT when present)
            mult = int(r.get("UNIT_MULT") or 0)
            v = v * 10 ** mult / 1e9
            side = "X" if r[c_ind] == ind_x else "M"
            k = f"{r[c_rep]}>{cp}" if side == "X" else f"{cp}>{r[c_rep]}"
            res[side].setdefault(k, {})[r[c_t][:4]] = v
            n += 1
        print(rep, n, "observations")
    json.dump(res, open(f"{OUT}/imf_bilateral.json", "w"))
    print("pairs X", len(res["X"]), "pairs M", len(res["M"]))

if __name__ == "__main__":
    {"discover": discover, "fetch": fetch}[sys.argv[1]]()
