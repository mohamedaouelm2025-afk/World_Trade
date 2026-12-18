import csv, glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WDI_DIR = os.path.join(ROOT, 'raw', 'wdi')

def load():
    """Load every WDI CSV in raw/wdi into {indicator: {geo: {year: value}}}."""
    D = {}
    for f in sorted(glob.glob(os.path.join(WDI_DIR, '*.csv'))):
        ind = os.path.basename(f)[:-4]
        for g, t, v in list(csv.reader(open(f)))[1:]:
            if v == '': continue
            D.setdefault(ind, {}).setdefault(g, {})[int(t)] = float(v)
    return D
