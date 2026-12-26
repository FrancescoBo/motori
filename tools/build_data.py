#!/usr/bin/env python3
"""Unisce i dati in data/motori-data.js, il file letto da index.html.

Uso:  python3 tools/build_data.py      (dopo ogni modifica ai file in data/)
"""
import datetime as dt, json, os
from comune import *

P, S = persone(), squadre()
out = {'meta': {'generato': dt.date.today().isoformat(), 'schema': 1}, 'paesi': leggi('data/paesi.json'),
       'persone': {i: [p['nome'], p['cognome'], p['nazione'], p.get('nascita'), p.get('morte')] for i, p in P.items()},
       'squadre': {i: [s['nome'], s['nazione']] for i, s in S.items()},
       'circuiti': {c['id']: [c['nome'], c['luogo'], c['paese']] for c in leggi('data/circuiti.json')},
       'gp': [[g['id'], g['data'], g['nome'], g['circuito'], g['paese'], [[p['pos'], p['pilota'], p['squadra']] for p in g['podio']], g.get('pole'), int(g.get('mondiale', False))]
              for g in leggi('data/f1/gp.json')],
       'fatti': [{k: v for k, v in f.items() if k != 'peso' and v not in ([], '', None)} | {'peso': f.get('peso', [0, 20, 50, 90][f['forza']])} for f in fatti()],
       'pubblicati': leggi('data/pubblicati.json')}
p = os.path.join(ROOT, 'data', 'motori-data.js')
with open(p, 'w', encoding='utf-8') as f:
    f.write('window.MOTORI = ')
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
    f.write(';\n')
print(f"{os.path.relpath(p, ROOT)}: {len(out['fatti'])} fatti, {len(out['gp'])} GP, {os.path.getsize(p) / 1e6:.1f} MB")
