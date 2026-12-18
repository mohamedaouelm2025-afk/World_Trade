import csv, gzip, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from load_wdi import load
from corridors import SPEC
from events import EVENTS, TOUR

YEARS = list(range(1990, 2026))
D = load()

COUNTRIES = [
 # iso3, name, region, lon, lat, iso numeric
 ("USA","United States","North America",-98,39,"840"),
 ("CAN","Canada","North America",-104,56,"124"),
 ("MEX","Mexico","North America",-102,23.5,"484"),
 ("BRA","Brazil","South America",-50,-11,"076"),
 ("ARG","Argentina","South America",-64,-35,"032"),
 ("CHL","Chile","South America",-71,-32,"152"),
 ("DEU","Germany","Europe",10.4,51,"276"),
 ("FRA","France","Europe",2.4,46.6,"250"),
 ("GBR","United Kingdom","Europe",-1.6,52.6,"826"),
 ("ITA","Italy","Europe",12.6,42.6,"380"),
 ("ESP","Spain","Europe",-3.7,40.0,"724"),
 ("NLD","Netherlands","Europe",5.6,52.3,"528"),
 ("BEL","Belgium","Europe",4.6,50.6,"056"),
 ("CHE","Switzerland","Europe",8.2,46.8,"756"),
 ("POL","Poland","Europe",19.4,52.0,"616"),
 ("SWE","Sweden","Europe",15.5,61.5,"752"),
 ("IRL","Ireland","Europe",-8.0,53.2,"372"),
 ("NOR","Norway","Europe",9.0,61.0,"578"),
 ("TUR","Türkiye","Europe & Central Asia",34.5,39.0,"792"),
 ("RUS","Russia","Europe & Central Asia",58,57,"643"),
 ("UKR","Ukraine","Europe",31.5,49.0,"804"),
 ("CHN","China","East Asia",108,33,"156"),
 ("JPN","Japan","East Asia",138.5,36.5,"392"),
 ("KOR","South Korea","East Asia",127.8,36.4,"410"),
 ("TWN","Taiwan","East Asia",121,23.7,"158"),
 ("IND","India","South Asia",78.5,22,"356"),
 ("BGD","Bangladesh","South Asia",90.3,23.8,"050"),
 ("SGP","Singapore","Southeast Asia",103.8,1.35,"702"),
 ("VNM","Vietnam","Southeast Asia",106.2,16.0,"704"),
 ("THA","Thailand","Southeast Asia",101,15.5,"764"),
 ("MYS","Malaysia","Southeast Asia",102,4.0,"458"),
 ("IDN","Indonesia","Southeast Asia",113,-2.0,"360"),
 ("PHL","Philippines","Southeast Asia",122,12.5,"608"),
 ("SAU","Saudi Arabia","Middle East",45,24,"682"),
 ("ARE","United Arab Emirates","Middle East",54.3,23.8,"784"),
 ("QAT","Qatar","Middle East",51.2,25.3,"634"),
 ("EGY","Egypt","Africa",30,26.5,"818"),
 ("NGA","Nigeria","Africa",8,9.5,"566"),
 ("ZAF","South Africa","Africa",24.5,-29,"710"),
 ("AUS","Australia","Oceania",134,-25,"036"),
]
ISO = [c[0] for c in COUNTRIES]

def series(ind, g, scale=1.0):
    s = D.get(ind, {}).get(g.lower(), {})
    return [ (s[y]*scale if y in s else None) for y in YEARS ]

def fill(arr, mode="hold"):
    """Interpolate interior gaps linearly, hold values at the edges. Returns (filled, flags)."""
    idx = [i for i,v in enumerate(arr) if v is not None]
    if not idx: return arr, [0]*len(arr)
    out = list(arr); flag = [0]*len(arr)
    for i in range(len(arr)):
        if out[i] is not None: continue
        flag[i] = 1
        lo = max([j for j in idx if j < i], default=None)
        hi = min([j for j in idx if j > i], default=None)
        if lo is None: out[i] = arr[hi]
        elif hi is None: out[i] = arr[lo]
        else: out[i] = arr[lo] + (arr[hi]-arr[lo])*(i-lo)/(hi-lo)
    return out, flag

def interp_anchor(anchors):
    ys = sorted(anchors)
    out = []
    for y in YEARS:
        if y <= ys[0]: out.append(anchors[ys[0]]); continue
        if y >= ys[-1]: out.append(anchors[ys[-1]]); continue
        for a, b in zip(ys, ys[1:]):
            if a <= y <= b:
                out.append(anchors[a] + (anchors[b]-anchors[a])*(y-a)/(b-a)); break
    return out

# ---------------- Taiwan (not covered by the World Bank) ----------------
# Approximate figures from Taiwan's DGBAS and Ministry of Finance, US$ billions.
TWN = dict(
  gdp = {1990:166,1995:279,2000:331,2005:375,2008:416,2009:392,2010:444,2011:484,2014:535,2015:534,2016:543,2018:609,2019:611,2020:673,2021:775,2022:762,2023:756,2024:781,2025:858},
  xg  = {1990:67,1995:112,2000:148,2001:123,2005:198,2008:255,2009:204,2010:275,2011:308,2014:314,2015:285,2016:280,2018:334,2019:329,2020:345,2021:446,2022:479,2023:432,2024:475,2025:641},
  mg  = {1990:55,1995:104,2000:140,2001:107,2005:183,2008:240,2009:174,2010:251,2011:281,2014:274,2015:228,2016:230,2018:285,2019:286,2020:287,2021:381,2022:428,2023:352,2024:394,2025:478},
  xs  = {1990:8,1995:15,2000:20,2005:26,2010:40,2015:41,2018:50,2019:52,2020:41,2021:51,2022:57,2023:55,2024:60,2025:64},
  ms  = {1990:13,1995:24,2000:26,2005:31,2010:37,2015:51,2018:57,2019:58,2020:37,2021:40,2022:50,2023:60,2024:66,2025:70},
)

def wdi_country(iso):
    g = iso.lower()
    rec = {}
    if iso == "TWN":
        gdp = [v*1e9 for v in interp_anchor(TWN['gdp'])]
        xg = [v*1e9 for v in interp_anchor(TWN['xg'])]
        mg = [v*1e9 for v in interp_anchor(TWN['mg'])]
        xs = [v*1e9 for v in interp_anchor(TWN['xs'])]
        ms = [v*1e9 for v in interp_anchor(TWN['ms'])]
        rec.update(gdp=gdp, xg=xg, mg=mg, xs=xs, ms=ms,
                   x=[a+b for a,b in zip(xg,xs)], m=[a+b for a,b in zip(mg,ms)],
                   mx=xg, mm=mg, approx=True)
        comp_x = dict(food=[1.5]*36, fuel=[2.5]*36, ores=[2.0]*36, manuf=[94.0]*36)
        comp_m = dict(food=[5.0]*36, fuel=[15.0]*36, ores=[5.0]*36, manuf=[75.0]*36)
        rec['cx'] = comp_x; rec['cm'] = comp_m
        rec['tech'] = interp_anchor({1990:30,2000:45,2010:55,2020:60,2025:65})
        rec['sx'] = rec['sm'] = None
        rec['ca'] = interp_anchor({1990:6.8,2000:2.5,2010:8.9,2015:13.6,2020:14.2,2022:13.3,2024:14.3,2025:15.0})
        rec['growth'] = [None]*36
        rec['fill'] = {}
        return rec
    gdp,_ = fill(series('ny_gdp_mktp_cd', g))
    rec['gdp'] = gdp
    x,_ = fill(series('ne_exp_gnfs_cd', g)); m,_ = fill(series('ne_imp_gnfs_cd', g))
    xg,_ = fill(series('bx_gsr_mrch_cd', g)); mg,_ = fill(series('bm_gsr_mrch_cd', g))
    xs,_ = fill(series('bx_gsr_nfsv_cd', g)); ms,_ = fill(series('bm_gsr_nfsv_cd', g))
    mx,_ = fill(series('tx_val_mrch_cd_wt', g)); mm,_ = fill(series('tm_val_mrch_cd_wt', g))
    # National-accounts totals missing (rare): fall back to BoP goods+services
    if all(v is None for v in x) and xg[0] is not None:
        x = [a+b if a is not None and b is not None else None for a,b in zip(xg,xs)]
        m = [a+b if a is not None and b is not None else None for a,b in zip(mg,ms)]
    rec.update(x=x, m=m, xg=xg, mg=mg, xs=xs, ms=ms, mx=mx, mm=mm, approx=False)
    fl = {}
    for side, pref in (('cx','tx'),('cm','tm')):
        comp = {}
        f_food,a = fill(series(f'{pref}_val_food_zs_un', g)); f_agri,_ = fill(series(f'{pref}_val_agri_zs_un', g))
        comp['food'] = [ (a or 0)+(b or 0) if a is not None else None for a,b in zip(f_food,f_agri)]
        comp['fuel'],_ = fill(series(f'{pref}_val_fuel_zs_un', g))
        comp['ores'],_ = fill(series(f'{pref}_val_mmtl_zs_un', g))
        comp['manuf'],_ = fill(series(f'{pref}_val_manf_zs_un', g))
        fl[side] = [i for i,v in enumerate(a) if v]
        rec[side] = comp
    t = series('tx_val_tech_mf_zs', g)
    rec['tech'] = t  # only 2007+
    for side, pref in (('sx','bx'),('sm','bm')):
        comp = {}
        for k, code in (('tran','tran'),('trvl','trvl'),('insf','insf'),('ict','cmcp')):
            comp[k],_ = fill(series(f'{pref}_gsr_{code}_zs', g))
        rec[side] = comp if any(v is not None for v in comp['tran']) else None
    rec['ca'],_ = fill(series('bn_cab_xoka_gd_zs', g))
    rec['growth'] = series('ny_gdp_mktp_kd_zg', g)
    rec['fill'] = fl
    return rec

IND = {iso: wdi_country(iso) for iso in ISO}

# Russia did not exist as a reporting state before 1992; blank out 1990-91.
for k in ('gdp','x','m','xg','mg','xs','ms','mx','mm','ca'):
    for i,y in enumerate(YEARS):
        if y < 1992 and IND['RUS'][k] is not None: IND['RUS'][k][i] = None
        if y < 1992 and IND['UKR'][k] is not None: IND['UKR'][k][i] = None

def exp_total(iso):
    r = IND[iso]
    return r['mx'] if r['mx'][0] is not None or any(r['mx']) else r['xg']

# ---------------- corridors ----------------
flows = {}
for line in SPEC.strip().splitlines():
    line = line.strip()
    if not line or line.startswith('#'): continue
    pair, *pts = line.split()
    e, i = pair.split('>')
    if e not in ISO or i not in ISO: continue
    anchors = {int(p.split(':')[0]): float(p.split(':')[1]) for p in pts}
    shares = interp_anchor(anchors)
    tot = exp_total(e)
    vals = []
    for yi, y in enumerate(YEARS):
        T = tot[yi]
        if T is None or (e in ('RUS','UKR') and y < 1992) or (i in ('RUS','UKR') and y < 1992):
            vals.append(None); continue
        vals.append(T*shares[yi]/100/1e9)
    flows[(e,i)] = dict(v=vals, src='curated')

# ---------------- BACI values for Vietnam and Bangladesh ----------------
baci = {}; baci_tot = {}
with gzip.open(os.path.join(ROOT, 'raw', 'baci', 'merchandise_partner_annual_2000_2024.csv.gz'),'rt') as fh:
    for r in csv.DictReader(fh):
        rep = r['iso3']
        if rep not in ('VNM','BGD'): continue
        y = int(r['year']); v = float(r['value_thousand_usd'] or 0)/1e6
        baci_tot[(rep, r['trade_flow'], y)] = baci_tot.get((rep, r['trade_flow'], y), 0) + v
        p = r['partner_iso3']
        if p in ISO and p != rep:
            key = (rep, p) if r['trade_flow']=='export' else (p, rep)
            baci.setdefault(key, {})[y] = v
for (e,i), byyear in baci.items():
    rep = 'VNM' if 'VNM' in (e,i) else 'BGD'
    if 'VNM' in (e,i) and 'BGD' in (e,i): rep = e
    vals = []
    for yi, y in enumerate(YEARS):
        if 2000 <= y <= 2024:
            v = byyear.get(y)
            if v is not None and e == rep:
                wt = exp_total(rep)[yi]
                bt = baci_tot.get((rep,'export',y))
                if wt and bt: v = v * (wt/1e9) / bt
            vals.append(v)
        else:
            vals.append(None)
    # 1990-1999: scale the 2000 value back with the exporter's (or importer's) totals
    i2000 = YEARS.index(2000)
    base = vals[i2000]
    if base is not None:
        if e == rep: ref = exp_total(rep)
        else: ref = IND[rep]['mm']
        for yi, y in enumerate(YEARS):
            if y < 2000 and ref[yi] and ref[i2000]:
                vals[yi] = base * ref[yi]/ref[i2000]
        if (e,i) == ('VNM','USA'):
            emb = {1990:0,1991:0,1992:0,1993:0,1994:0.05,1995:0.2,1996:0.3,1997:0.4,1998:0.55,1999:0.6}
            for y,v in emb.items(): vals[YEARS.index(y)] = v
    # 2025: grow 2024 by the exporter's total growth (with known adjustments)
    i24, i25 = YEARS.index(2024), YEARS.index(2025)
    if vals[i24] is not None:
        tot = exp_total(e)
        g = (tot[i25]/tot[i24]) if tot[i25] and tot[i24] else 1.0
        if (e,i) == ('VNM','USA'): g = 1.25
        if (e,i) == ('CHN','VNM'): g = 1.18
        vals[i25] = vals[i24]*g
    flows[(e,i)] = dict(v=vals, src='baci')

# drop tiny corridors (max < $0.5bn)
flows = {k:f for k,f in flows.items() if max([x for x in f['v'] if x is not None] or [0]) >= 0.5}

# share sanity check: corridor sum per exporter vs total
warn = []
for e in ISO:
    tot = exp_total(e)
    for yi,y in enumerate(YEARS):
        s = sum((f['v'][yi] or 0) for (a,b),f in flows.items() if a==e)
        if tot[yi] and s*1e9 > 0.97*tot[yi]: warn.append((e,y,round(s*1e9/tot[yi]*100)))
if warn: print('WARN corridor sum >97%:', warn[:20])

def rnd(v, sig=4):
    if v is None: return None
    if v == 0: return 0
    return float(f"{v:.{sig}g}")

def pack(arr, scale=1.0, sig=4):
    if arr is None: return None
    return [rnd(v/scale, sig) if v is not None else None for v in arr]

out = dict(
  years=YEARS, prelim=2025,
  countries=[dict(id=c[0], name=c[1], region=c[2], lon=c[3], lat=c[4], n=c[5], approx=(c[0]=='TWN')) for c in COUNTRIES],
  ind={}, world={}, flows=[], events=EVENTS, tour=TOUR,
)
for iso in ISO:
    r = IND[iso]
    o = dict(
      gdp=pack(r['gdp'],1e9), x=pack(r['x'],1e9), m=pack(r['m'],1e9),
      xg=pack(r['xg'],1e9), mg=pack(r['mg'],1e9), xs=pack(r['xs'],1e9), ms=pack(r['ms'],1e9),
      mx=pack(r['mx'],1e9), mm=pack(r['mm'],1e9),
      cx={k:pack(v,1,3) for k,v in r['cx'].items()}, cm={k:pack(v,1,3) for k,v in r['cm'].items()},
      tech=pack(r['tech'],1,3),
      sx=({k:pack(v,1,3) for k,v in r['sx'].items()} if r['sx'] else None),
      sm=({k:pack(v,1,3) for k,v in r['sm'].items()} if r['sm'] else None),
      ca=pack(r['ca'],1,3), gr=pack(r['growth'],1,3), approx=r['approx'],
    )
    out['ind'][iso] = o

def gseries(ind):
    rows = [l.strip().split(',') for l in open(os.path.join(ROOT, 'raw', 'wdi', f'global_{ind}.csv'))][1:]
    d = {int(a[1]): float(a[2]) for a in rows if a[0]=='world'}
    return [rnd(d.get(y)/1e9) if d.get(y) else None for y in YEARS]
out['world'] = dict(gdp=gseries('ny_gdp_mktp_cd'), x=gseries('ne_exp_gnfs_cd'),
                    mx=gseries('tx_val_mrch_cd_wt'), xs=gseries('bx_gsr_nfsv_cd'))
for (e,i), f in sorted(flows.items()):
    out['flows'].append(dict(e=e, i=i, s=f['src'], v=[rnd(v,3) if v is not None else None for v in f['v']]))

json.dump(out, open(os.path.join(ROOT, 'data', 'data.json'),'w'), separators=(',',':'), ensure_ascii=False)
print('flows', len(out['flows']), 'bytes', len(json.dumps(out, separators=(',',':'))))
