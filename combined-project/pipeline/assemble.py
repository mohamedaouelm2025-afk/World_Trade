"""Inline data, map shapes and icons into the page template.

Writes:
  index.html             standalone page (open in a browser or serve with GitHub Pages)
  build/artifact.html    body-only fragment for publishing as a claude.ai artifact
"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)

t = open(P('pipeline', 'template.html')).read()
data = open(P('data', 'data.json')).read()
topo = open(P('raw', 'npm', 'world-atlas', 'package', 'countries-110m.json')).read()
icons = open(P('pipeline', 'icons.json')).read()
for k, v in (('__DATA__', data), ('__TOPO__', topo), ('__ICONS__', icons)):
    assert k in t, k
    t = t.replace(k, v.replace('</', '<\\/'))

os.makedirs(P('build'), exist_ok=True)
open(P('build', 'artifact.html'), 'w').write(t)

head, body = t.split('<div class="wrap">', 1)
reset = ('<style>:root{color-scheme:light;padding-top:env(safe-area-inset-top,0px);'
         'padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0;font-size:14px;'
         'font-family:system-ui,-apple-system,"Segoe UI",sans-serif}img{max-width:100%}'
         '[hidden]{display:none!important}</style>')
page = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        + reset + '\n' + head.strip() + '\n</head>\n<body>\n<div class="wrap">' + body + '\n</body>\n</html>\n')
open(P('index.html'), 'w').write(page)
print('index.html', len(page), 'bytes; build/artifact.html', len(t), 'bytes')
