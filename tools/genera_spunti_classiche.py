#!/usr/bin/env python3
"""Ricava spunti dagli albi delle classiche: scrive data/spunti/classiche-MM.json e data/albi/piloti-classiche.json.

Uso:  python3 tools/genera_spunti_classiche.py
Entrano: prime edizioni, vittorie di piloti o marche italiane, prime vittorie e primati di vittorie.
"""
import collections, glob, json, os, re, unicodedata
from comune import ROOT, leggi

ALIAS = {'carlo-maria-pintacuda': 'carlo-pintacuda', 'ferdinando-minoia': 'fernando-minoia', 'giovanni-battista-guidotti': 'gian-battista-guidotti'}
def slug(s):
    s = unicodedata.normalize('NFD', s.replace('ø', 'o').replace('ł', 'l').replace('ß', 'ss')).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return ALIAS.get(s, s)
NOMI = {'mille-miglia': 'la Mille Miglia', 'targa-florio': 'la Targa Florio', 'le-mans': 'la 24 Ore di Le Mans', 'monte-carlo': 'il Rally di Monte Carlo',
        'sanremo': 'il Rally di Sanremo', 'sebring': 'la 12 Ore di Sebring', 'daytona-24': 'la 24 Ore di Daytona', 'monza-1000': 'la 1000 km di Monza',
        'dakar': 'la Dakar', 'indianapolis': 'la 500 Miglia di Indianapolis'}
CASA = ('mille-miglia', 'targa-florio', 'sanremo', 'monza-1000')
PARZIALI = ('sanremo', 'monza-1000')  # l'albo non parte dalla prima edizione: niente primati ne' prime volte
RALLY = ('monte-carlo', 'sanremo', 'dakar')
MARCHE = {'Ferrari': 'ferrari', 'Alfa': 'alfa-romeo', 'Lancia': 'lancia', 'Maserati': 'maserati', 'Fiat': None, 'Itala': None, 'OM': 'om', 'Osella': None, 'Dallara': None, 'Isotta': None, 'Nazzaro': None, 'SCAT': None, 'Scat': None, 'Cisitalia': None}
TECNICA = re.compile(r'Wikipedia|font[ei]|[Dd]ate |albo|sito ufficiale|racingsportscars|eWRC')
note_id = {x['id'] for x in leggi('data/f1/persone.json')} | {x['id'] for x in leggi('data/persone.json')} | {x['id'] for x in leggi('data/albi/piloti-moto.json')}
sq = {x['id'] for x in leggi('data/squadre.json')} | {x['id'] for x in leggi('data/marche.json')}
e = lambda xs: ', '.join(xs[:-1]) + (' ed ' if xs[-1][0] in 'EÈ' else ' e ') + xs[-1] if len(xs) > 1 else xs[0]
fatti, gente = [], {}
for p in sorted(glob.glob(os.path.join(ROOT, 'data/albi/classiche/*.json'))):
    k = os.path.basename(p)[:-5]; a = leggi(os.path.relpath(p, ROOT))
    leggi_w = lambda w: re.fullmatch(r'(.+) \((..)\)', w).groups()
    fonte = {'url': a['fonte']['url'], 'tipo': 'Libro o enciclopedia' if 'wikipedia' in a['fonte']['url'] else 'Ufficiale', 'nome': 'Wikipedia' if 'wikipedia' in a['fonte']['url'] else a['competizione']}
    vinte, mezzi = collections.Counter(), collections.Counter()
    tot = collections.Counter(leggi_w(w)[0] for g in a['edizioni'] for w in g['vincitori'][:1 if k in RALLY else 9])
    for n, g in enumerate(a['edizioni']):
        # nei rally il primo nome e' il pilota; la moto della Dakar e' un vincitore a parte
        prove = [([leggi_w(w) for w in g['vincitori']], g.get('mezzo') or '', '')]
        if g.get('moto'): prove.append(([leggi_w(g['moto'])], '', '-moto'))
        for eq, mezzo, suf in prove:
            for nm, z in eq:
                i = slug(nm)
                if i not in note_id: gente[i] = {'id': i, 'nome': nm.split(' ')[0], 'cognome': ' '.join(nm.split(' ')[1:]) or nm, 'nazione': z}
            if not g.get('data') or not eq: continue
            piloti = eq[:1] if k in RALLY else eq
            marca = mezzo.split(' ')[0].split('-')[0]; itm = marca in MARCHE
            M, gara = [], NOMI[k]
            for nm, z in piloti:
                chiave = nm + suf; vinte[chiave] += 1
                if tot[nm] == max(tot.values()) and vinte[chiave] == tot[nm] and tot[nm] > 2 and not suf and k not in PARZIALI:
                    M.append((58 if z == 'it' else 48, f'{nm}, {tot[nm]} volte re', f'Per {nm} è la vittoria numero {tot[nm]}: nessuno ha fatto meglio.'))
            if itm:
                mezzi[marca] += 1
                if mezzi[marca] == 1 and marca in ('Ferrari', 'Alfa', 'Lancia', 'Maserati') and n and k not in PARZIALI:
                    casa = 'Alfa Romeo' if marca == 'Alfa' else marca
                    M.append((67, f'Prima {casa} a vincere {gara}', f'È la prima vittoria {casa} nella corsa.'))
            ital = [nm for nm, z in piloti if z == 'it']
            if n == 0 and k not in PARZIALI and not suf: M.append((70, f'Si corre {gara}: è la prima volta', 'È la prima edizione.'))
            if ital: M.append((46 if k not in CASA else 40, f'{ital[0]} vince {gara}', ''))
            elif itm: M.append((38, f'{gara[0].upper()}{gara[1:]} a una {"Alfa Romeo" if marca == "Alfa" else marca}', ''))
            nota = g.get('nota') if not suf else None
            if nota and (TECNICA.search(nota) or 'di questa serie' in nota): nota = None
            if nota and not M and not g['nota'].startswith(('Gara di', 'Corsa sui')): M.append((44, f'{piloti[0][0]} vince {gara}', ''))
            if not M: continue
            M.sort(key=lambda m: -m[0]); peso = M[0][0] + (6 if nota else 0) + (4 if ital and itm else 0)
            tit = next((t for _, t, _ in M if len(t) <= 60), a['competizione'])
            chi = e([x[0] for x in eq])
            testo = f"{a['competizione']} {g['anno']}{' moto' if suf else ''}. {'Vincono' if len(eq) > 1 else 'Vince'} {chi}{' su ' + mezzo if mezzo else ''}."
            testo = ' '.join([testo] + list(dict.fromkeys(m[2] for m in M if m[2] and not (nota and 'prima edizione' in nota.lower() and 'prima edizione' in m[2])))) + (' ' + nota if nota else '')
            lutto = bool(nota and re.search(r'tragedia|mort|incident|vittim', nota))
            f = dict(id=f"{g['data']}-{k}{suf}", data=g['data'], titolo=tit, cosa=testo, ambito='Moto' if suf else a['ambito'], tipo='Gara',
                     italiano=(['Pilota'] if ital else []) + (['Marca'] if itm else []) + (['Luogo'] if k in CASA else []),
                     protagonisti=[slug(x[0]) for x in eq] + ([MARCHE[marca]] if itm and MARCHE[marca] in sq else []), gara=g['id'],
                     forza=3 if peso >= 66 else 2 if peso >= 44 else 1, peso=peso, tono='Lutto' if lutto else 'Racconto', fonti=[fonte], stato='Candidato', origine='Script')
            if suf: f['classe'] = 'Dakar'
            if lutto: f['avviso'] = 'Gara segnata da incidenti o lutti. Controllare le circostanze e scegliere il registro adatto.'
            fatti.append(f)
assert len({f['id'] for f in fatti}) == len(fatti)
with open(os.path.join(ROOT, 'data/albi/piloti-classiche.json'), 'w', encoding='utf-8') as fh:
    fh.write('[\n' + ',\n'.join(json.dumps(gente[i], ensure_ascii=False) for i in sorted(gente)) + '\n]\n')
for m in range(1, 13):
    xs = sorted((f for f in fatti if int(f['data'][5:7]) == m), key=lambda f: (f['data'][5:], f['data'], f['id']))
    with open(os.path.join(ROOT, f'data/spunti/classiche-{m:02d}.json'), 'w', encoding='utf-8') as fh:
        fh.write('[\n' + ',\n'.join(json.dumps(f, ensure_ascii=False) for f in xs) + '\n]\n')
c = collections.Counter(f['forza'] for f in fatti)
print(f'{len(fatti)} spunti dalle classiche: forza 3 = {c[3]}, 2 = {c[2]}, 1 = {c[1]}; {len(gente)} persone nuove')
