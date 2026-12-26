#!/usr/bin/env python3
"""Ricava spunti dall'albo del Motomondiale: scrive data/spunti/moto-MM.json e data/albi/piloti-moto.json.

Uso:  python3 tools/genera_spunti_moto.py
Occhio italiano: un fatto per ogni giorno di gara con almeno una vittoria italiana, piu' le tappe dei grandi stranieri.
Il Tourist Trophy e' escluso: le pagine di stagione danno un giorno solo, ma le classi corrono in giorni diversi.
"""
import collections, glob, json, os, re, unicodedata
from comune import ROOT, leggi

REGINA = ('500', 'MotoGP')
DOPPI = ('Pier Paolo', 'Pier Francesco', 'Carlo Alberto', 'Juan Manuel', 'José Luis')
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', s.replace('ø', 'o').replace('ł', 'l')).encode('ascii', 'ignore').decode().lower()).strip('-')
stagioni = [leggi(os.path.relpath(p, ROOT)) for p in sorted(glob.glob(os.path.join(ROOT, 'data/albi/motomondiale/*.json')))]
FONTE = {s['anno']: {'url': s['fonte']['url'] if isinstance(s['fonte'], dict) else s['fonte'][0]['url'], 'tipo': 'Libro o enciclopedia', 'nome': 'Wikipedia'} for s in stagioni}
eventi = []  # (data, gara, {classe: (nome, naz)})
for s in stagioni:
    for g in s['gare']:
        per_data = collections.defaultdict(dict)
        for c, w in g['classi'].items():
            n, z = re.fullmatch(r'(.+) \((..)\)', w).groups()
            per_data[g.get('date', {}).get(c, g['data'])][c] = (n, z)
        for d, cl in per_data.items():
            eventi.append((d, g, cl))
eventi.sort(key=lambda e: e[0])
ORDINE = ['MotoGP', '500', '350', '250', 'Moto2', '125', 'Moto3', '80', '50']
tot = collections.Counter(n for _, _, cl in eventi for n, _ in cl.values())
naz = {n: z for _, _, cl in eventi for n, z in cl.values()}

# Anagrafica dei vincitori
note = {x['id'] for x in leggi('data/f1/persone.json')}
pil = []
for n, z in sorted(naz.items(), key=lambda x: slug(x[0])):
    d = next((k for k in DOPPI if n.startswith(k + ' ')), n.split(' ')[0])
    pil.append({'id': slug(n), 'nome': d, 'cognome': n[len(d) + 1:], 'nazione': z})
with open(os.path.join(ROOT, 'data/albi/piloti-moto.json'), 'w', encoding='utf-8') as f:
    f.write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in pil) + '\n]\n')

nome_cl = lambda c: 'in ' + c if c.startswith('Moto') else f'nella {c}'
e = lambda xs: ', '.join(xs[:-1]) + (' ed ' if xs[-1][0] in 'EÈ' else ' e ') + xs[-1] if len(xs) > 1 else xs[0]
# lutti noti nello stesso fine settimana: elenco parziale, la verifica resta obbligatoria
LUTTI = {'1973-05-20': 'Renzo Pasolini e Jarno Saarinen', '1989-05-28': 'Iván Palazzese', '2003-04-06': 'Daijiro Kato', '2010-09-05': 'Shoya Tomizawa',
         '2011-10-23': 'Marco Simoncelli', '2016-06-05': 'Luis Salom', '2021-05-30': 'Jason Dupasquier'}
fatti, vinte, vinte_cl, regina = [], collections.Counter(), collections.Counter(), collections.Counter()
for d, g, cl in eventi:
    M, tt = [], 'Tourist' in g['nome']
    for c in ORDINE:
        if c not in cl: continue
        n, z = cl[c]; it = z == 'it'
        vinte[n] += 1; vinte_cl[(n, c)] += 1
        if c in REGINA: regina[n] += 1
        k = vinte[n]
        if c in REGINA and regina[n] == 1 and (it or tot[n] >= 30):
            M.append((66 if it else 50, f'Prima vittoria {nome_cl(c)} per {n}', f'È la prima vittoria di {n} nella classe regina.', n))
        elif k == 1 and (it or tot[n] >= 40):
            M.append(((68 if tot[n] >= 20 else 48 if tot[n] >= 5 else 36) if it else 46, f'Prima vittoria mondiale per {n}', f"È la prima vittoria di {n} nel Motomondiale{f', in tutto saranno {tot[n]}' if tot[n] > 1 else ', e resterà la sola'}.", n))
        elif k in (50, 100) :
            M.append((66 if it else 52, f'{n} arriva a {k} vittorie', f'Per {n} è la vittoria numero {k} nel Motomondiale.', n))
        elif k == tot[n] and k >= 15 and g['id'][:4] < '2024':
            M.append((58 if it else 44, f"L'ultima vittoria di {n}", f"È l'ultima delle {k} vittorie di {n} nel Motomondiale.", n))
    ital = [(c, cl[c][0]) for c in ORDINE if c in cl and cl[c][1] == 'it']
    casa = g['paese'] == 'it' or 'San Marino' in g['nome']
    if len(ital) == len(cl) and len(cl) >= 3:
        M.append((67 if casa else 60, f"En plein italiano al {g['nome']}" if len(g['nome']) < 35 else 'En plein italiano', f"Vincono piloti italiani in tutte le {len(cl)} classi in programma.", None))
    if ital and casa:
        M.append((46 if any(c in REGINA for c, _ in ital) else 30, f"{ital[0][1]} vince in casa", 'Vittoria italiana davanti al pubblico di casa.' if len(ital) == 1 else 'Vittorie italiane davanti al pubblico di casa.', None))
    if tt or not (ital or M):
        continue
    righe = [f"{g['nome']} {g['id'][:4]}, {g['circuito']}."]
    if ital:
        per_n = collections.OrderedDict()
        for c, n in ital: per_n.setdefault(n, []).append(c)
        righe.append(('Vincono ' if len(per_n) > 1 else 'Vince ') + e([f"{n} {nome_cl(cs[0])}" + (f" e {nome_cl(cs[1])}" if len(cs) > 1 else '') for n, cs in per_n.items()]) + '.')
    altri = [n for *_, n in M if n and n not in [x[1] for x in ital]]
    if altri:
        c0 = {cl[c][0]: c for c in cl}
        righe.append('Vince ' + e([f'{n} {nome_cl(c0[n])}' for n in dict.fromkeys(altri)]) + '.')
    if ital: M.append((22, f"{ital[0][1]} vince il {g['nome']}", '', None))
    M.sort(key=lambda x: -x[0]); p = M[0][0]
    tit = next((m[1] for m in M if len(m[1]) <= 60), f"{ital[0][1] if ital else altri[0]} vince"[:60])
    principale = next((m[3] for m in M if m[3]), None) or (ital[0][1] if ital else altri[0])
    chi = list(dict.fromkeys([principale] + [n for _, n in ital] + altri))
    f = dict(id=f"{d}-moto-{slug(g['nome'])}", data=d, titolo=tit, cosa=' '.join(righe + list(dict.fromkeys(m[2] for m in M if m[2]))), ambito='Moto',
             classe=next(c for c in ORDINE if c in cl and cl[c][0] == principale), tipo='Gara', italiano=(['Pilota'] if ital else []) + (['Luogo'] if casa else []),
             protagonisti=[slug(n) for n in chi], gara=g['id'], forza=3 if p >= 66 else 2 if p >= 44 else 1, peso=p, tono='Racconto',
             fonti=[FONTE[int(g['id'][:4])]], stato='Candidato', origine='Script')
    if d in LUTTI:
        f['tono'] = 'Lutto'
        f['avviso'] = f"Lutto legato a questa gara: {LUTTI[d]}. Controllare data e circostanze e scegliere il registro adatto."
    fatti.append(f)
assert len({f['id'] for f in fatti}) == len(fatti)
for m in range(1, 13):
    xs = sorted((f for f in fatti if int(f['data'][5:7]) == m), key=lambda f: (f['data'][5:], f['data']))
    with open(os.path.join(ROOT, f'data/spunti/moto-{m:02d}.json'), 'w', encoding='utf-8') as fh:
        fh.write('[\n' + ',\n'.join(json.dumps(f, ensure_ascii=False) for f in xs) + '\n]\n')
c = collections.Counter(f['forza'] for f in fatti)
print(f'{len(fatti)} spunti moto: forza 3 = {c[3]}, 2 = {c[2]}, 1 = {c[1]}; {len(pil)} vincitori in anagrafica')
