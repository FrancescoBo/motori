#!/usr/bin/env python3
"""Controlla i dati e scrive data/qa/report.md. Esce con errore se c'e' qualcosa da sistemare.

Uso:  python3 tools/check_data.py
"""
import collections, datetime as dt, glob, json, os, re, sys
from comune import *

err, avv = [], []
P, S = persone(), squadre()
GARE = {g['id'] for g in leggi('data/f1/gp.json')}
for p in glob.glob(os.path.join(ROOT, 'data/albi/motomondiale/*.json')):
    with open(p, encoding='utf-8') as f:
        a = json.load(f)
    n = os.path.relpath(p, ROOT)
    for g in a['gare']:
        GARE.add(g['id'])
        try:
            if dt.date.fromisoformat(g['data']).year != a['anno']:
                err.append(f"{n}: {g['id']} ha una data di un altro anno")
        except ValueError:
            err.append(f"{n}: {g['id']} data non valida")
        for c, w in g.get('classi', {}).items():
            if not re.fullmatch(r'[^()]+ \([a-z]{2}\)', w):
                err.append(f"{n}: {g['id']} classe {c}: scrivere «Nome Cognome (it)», trovato «{w}»")

for p in glob.glob(os.path.join(ROOT, 'data/albi/classiche/*.json')):
    n = os.path.relpath(p, ROOT)
    with open(p, encoding='utf-8') as f:
        a = json.load(f)
    for c in ('competizione', 'ambito', 'fonte', 'edizioni'):
        if c not in a: err.append(f'{n}: manca «{c}»')
    for g in a.get('edizioni', []):
        GARE.add(g.get('id'))
        try: dt.date.fromisoformat(g.get('data') or '')
        except ValueError:
            if not g.get('nota'): err.append(f"{n}: {g.get('id')}: data mancante o non valida, senza nota")
        for w in g.get('vincitori', []):
            if not re.fullmatch(r'[^()]+ \([a-z]{2}\)', w): err.append(f"{n}: {g.get('id')}: scrivere «Nome Cognome (it)», trovato «{w}»")
for i, x in leggi('data/anagrafe.json').items():
    if i not in P: err.append(f'anagrafe.json: «{i}» non è in nessuna anagrafica')
    for k in ('nascita', 'morte'):
        if x.get(k):
            try: dt.date.fromisoformat(x[k])
            except ValueError: err.append(f'anagrafe.json: {i}: {k} non valida')

ALMANACCO = re.compile(r'this-week|day-motor-sport|that-was-the-week|this-day-in-history|automotivehistory\.org')
visti = {}
OBBL = ['id', 'data', 'titolo', 'cosa', 'ambito', 'tipo', 'italiano', 'protagonisti', 'forza', 'tono', 'fonti', 'stato', 'origine']
for p in sorted(glob.glob(os.path.join(ROOT, 'data/fatti/*.json')) + glob.glob(os.path.join(ROOT, 'data/spunti/*.json'))):
    rel, mese = os.path.relpath(p, ROOT), os.path.basename(p)[-7:-5]
    mano = os.sep + 'fatti' + os.sep in p
    with open(p, encoding='utf-8') as f:
        try:
            xs = json.load(f)
        except json.JSONDecodeError as e:
            err.append(f'{rel}: JSON non valido ({e})'); continue
    for f in xs:
        k = f.get('id', '(senza id)')
        e = lambda s: err.append(f'{rel}: {k}: {s}')
        manca = [c for c in OBBL if c not in f]
        if manca:
            e('mancano i campi ' + ', '.join(manca)); continue
        if not re.fullmatch(r'\d{4}-\d\d-\d\d-[a-z0-9-]+', k): e('id non valido (AAAA-MM-GG-parole-chiave, minuscole senza accenti)')
        if not k.startswith(f['data']): e("l'id non comincia con la data")
        try: d = dt.date.fromisoformat(f['data'])
        except ValueError: e('data non valida'); continue
        if f['data'][5:7] != mese: e(f'il fatto è nel file del mese {mese}')
        if d > dt.date.today(): e('data nel futuro')
        if (k, mano) in visti: e('id doppio')
        visti[(k, mano)] = f
        for campo, ammessi in (('ambito', AMBITI), ('tipo', TIPI), ('tono', TONI), ('stato', STATI), ('origine', ORIGINI)):
            if f[campo] not in ammessi: e(f"{campo} «{f[campo]}» non ammesso ({', '.join(ammessi)})")
        for x in f['italiano']:
            if x not in ITALIANO: e(f'italiano «{x}» non ammesso')
        if f['forza'] not in (1, 2, 3): e('forza deve essere 1, 2 o 3')
        if not f['titolo'] or len(f['titolo']) > 60: e(f"titolo di {len(f['titolo'])} caratteri (massimo 60)")
        for x in f['protagonisti']:
            if x not in P and x not in S: e(f'protagonista «{x}» assente da persone.json e marche.json')
        if f.get('gara') and f['gara'] not in GARE: e(f"gara «{f['gara']}» sconosciuta")
        if not f['fonti']: e('nessuna fonte')
        for s in f['fonti']:
            if s.get('tipo') not in FONTI: e(f"tipo di fonte «{s.get('tipo')}» non ammesso")
            if not str(s.get('url', '')).startswith('http'): e('fonte senza indirizzo')
            elif mano and not s.get('letta'): e(f"fonte senza data di lettura: {s['url']}")
        if f['stato'] == 'Verificato':
            g = {gruppo(s['url']) for s in f['fonti'] if s.get('url')}
            if len(g) < 2 and not any(s['tipo'] == "Giornale dell'epoca" for s in f['fonti']):
                e('verificato senza due fonti indipendenti né un giornale dell\'epoca')
        if mano and f['stato'] == 'Candidato' and len(f['fonti']) > 1 and len({gruppo(s['url']) for s in f['fonti'] if s.get('url')}) < 2 and not f.get('note'):
            avv.append(f"{k}: più fonti ma dello stesso sito, valgono come una")
        if mano and f['stato'] == 'Candidato' and f['fonti'] and all(ALMANACCO.search(s.get('url', '')) for s in f['fonti']):
            avv.append(f"{k}: solo pagine-almanacco come fonte, serve una fonte specifica")
        if f['stato'] in ('Da rivedere', 'Scartato') and not f.get('note'): e('serve una nota che spieghi il motivo')
        if f['tipo'] == 'Morte' and f['tono'] != 'Lutto': e('una morte deve avere tono Lutto')
        if mano and re.search(r'\b(ancora oggi|tuttora|nella storia|nessuno ha mai|nessun altro|record assoluto)\b', f['cosa']) and f['stato'] == 'Candidato' and 'primato' not in (f.get('note') or '').lower(): avv.append(f"{k}: contiene un primato, controllare che valga ancora oggi e scriverlo in note")
        if len(f['cosa']) > 700: avv.append(f"{k}: testo lungo ({len(f['cosa'])} caratteri)")

mano = [f for (k, m), f in visti.items() if m]
spunti = [f for (k, m), f in visti.items() if not m]
per_data = collections.defaultdict(list)
for f in spunti:
    per_data[f['data']].append(f)
for i, f in enumerate(mano):
    for g in per_data[f['data']] + [x for x in mano[i + 1:] if x['data'] == f['data']]:
        if g['id'] != f['id'] and (g['origine'] != 'Script' or g['tipo'] == f['tipo'] and g['tipo'] in ('Nascita', 'Morte')) and set(g['protagonisti']) & set(f['protagonisti']):
            avv.append(f"possibile doppione: {f['id']} / {g['id']}")

# equilibrio dei fatti raccolti, mese per mese
equi = []
for m in range(1, 13):
    xs = [f for f in mano if f['data'][5:7] == f'{m:02d}' and f['stato'] != 'Scartato']
    if len(xs) < 15:
        continue
    q = lambda cond: round(100 * sum(map(cond, xs)) / len(xs))
    equi.append(f"{m:02d}: {len(xs)} fatti; F1 {q(lambda f: f['ambito'] == 'F1')}%, moto {q(lambda f: f['ambito'] == 'Moto')}%; "
                f"dal 2010 in poi {q(lambda f: f['data'] >= '2010')}% (obiettivo: massimo 25%); nascite e morti {q(lambda f: f['tipo'] in ('Nascita', 'Morte'))}% (massimo 20%); italiani {q(lambda f: bool(f['italiano']))}%")

T = [f for f in fatti() if f['stato'] != 'Scartato']
forti = {f['data'][5:] for f in T if f['forza'] >= 2}
giorni = [(dt.date(2024, 1, 1) + dt.timedelta(i)).strftime('%m-%d') for i in range(366)]
scop = [g for g in giorni if g not in forti]
c = collections.Counter(f['stato'] for f in T)
righe = ['# Controllo dei dati', '', f'Generato il {dt.date.today().isoformat()} da `tools/check_data.py`.', '',
         f'- Fatti: {len(T)} (raccolti a mano o da modelli: {len(mano)}; automatici: {len(T) - len(mano)})',
         '- Stato: ' + ', '.join(f'{k} {v}' for k, v in c.items()),
         f'- Giorni con un fatto di forza 2 o 3: {len(forti)} su 366', f'- Errori: {len(err)}; avvisi: {len(avv)}', '']
for t, xs in (('Errori', err), ('Avvisi', avv), ('Equilibrio della raccolta', equi), ('Giorni scoperti', [', '.join(f'{int(g[3:])}/{int(g[:2])}' for g in scop)])):
    righe += [f'## {t}', ''] + ([f'- {x}' for x in xs] or ['Nessuno.']) + ['']
os.makedirs(os.path.join(ROOT, 'data/qa'), exist_ok=True)
with open(os.path.join(ROOT, 'data/qa/report.md'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(righe))
print('\n'.join(righe[4:8]))
for x in equi: print('equilibrio', x)
for x in err[:40]: print('ERRORE', x)
for x in avv[:20]: print('avviso', x)
sys.exit(bool(err))
