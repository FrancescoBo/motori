#!/usr/bin/env python3
"""Ricava dai dati F1 i fatti che si possono calcolare e li scrive in data/spunti/MM.json.

Uso:  python3 tools/genera_spunti.py
Sono file GENERATI (origine "Script", stato "Candidato"): non si correggono a mano. Per correggere o promuovere
uno spunto si scrive un fatto con lo stesso id in data/fatti/MM.json, che ha sempre la precedenza.
"""
import collections, datetime as dt, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
leggi = lambda rel: json.load(open(os.path.join(ROOT, rel), encoding='utf-8'))
GP, PER = leggi('data/f1/gp.json'), {p['id']: p for p in leggi('data/f1/persone.json')}
SQ, CIR = {s['id']: s for s in leggi('data/squadre.json')}, {c['id']: c for c in leggi('data/circuiti.json')}
STAG = {a: leggi(f'data/f1/stagioni/{a}.json') for a in sorted({g['anno'] for g in GP})}
ARR = {g['id']: g['arrivo'] for s in STAG.values() for g in s['gare']}
ULTIMO = GP[-1]['anno']
FONTE = {'url': 'https://github.com/f1db/f1db', 'tipo': 'Banca dati', 'nome': 'F1DB'}
NON_PARTITI = {'DNS', 'DNQ', 'DNPQ', 'DNP', 'EX'}
ORD = ['', 'prima', 'seconda', 'terza', 'quarta', 'quinta', 'sesta', 'settima', 'ottava']

nome = lambda i: f"{PER[i]['nome']} {PER[i]['cognome']}"
ita = lambda i: PER[i]['nazione'] == 'it'
itasq = lambda t: SQ[t]['nazione'] == 'it'
ad = lambda s: ('ad ' if s[0] in 'AÀÁ' else 'a ') + s
di = lambda s: 'di ' + s
giorno = lambda s: dt.date.fromisoformat(s)


def elenco(xs):
    xs = list(xs)
    if len(xs) < 2:
        return ''.join(xs)
    return ', '.join(xs[:-1]) + (' ed ' if xs[-1][0] in 'EÈÉ' else ' e ') + xs[-1]


def unici(xs):
    return list(dict.fromkeys(xs))


indy = lambda g: g['id'].endswith('-indianapolis') and g['anno'] <= 1960
vinc = {g['id']: unici(p['pilota'] for p in g['podio'] if p['pos'] == 1) for g in GP}
vsq = {g['id']: unici(p['squadra'] for p in g['podio'] if p['pos'] == 1) for g in GP}

# --- titoli, vittorie, esordi, attivita' ---
titoli = collections.defaultdict(list)
for a, s in STAG.items():
    titoli[s['piloti'][0]['pilota']].append(a)
V, VS, esordio, esordio_sq, ultima_p, ultima_s = (collections.defaultdict(list), collections.defaultdict(list), {}, {}, {}, {})
for g in GP:
    for x in ARR[g['id']]:
        if x['pos'] in NON_PARTITI:
            continue
        ultima_p[x['pilota']] = g['anno']; ultima_s[x['squadra']] = g['anno']
        if indy(g):
            continue
        esordio.setdefault(x['pilota'], g); esordio_sq.setdefault(x['squadra'], g)
    if not indy(g):
        for i in vinc[g['id']]:
            V[i].append(g)
        for t in vsq[g['id']]:
            VS[t].append(g)

fatti = []


def aggiungi(**f):
    f.setdefault('ambito', 'F1')
    f['italiano'] = unici(f.get('italiano', []))
    f['protagonisti'] = unici(f['protagonisti'])
    f.update(fonti=[FONTE], stato='Candidato', origine='Script')
    assert len(f['titolo']) <= 60, f['titolo']
    fatti.append(f)


# --- un fatto per ogni Gran Premio ---
visti_gp, piu_giovane = set(), 10 ** 9
for g in GP:
    gid, arr, d = g['id'], ARR[g['id']], giorno(g['data'])
    slug = gid.split('-', 2)[2]
    w, sq = vinc[gid], vsq[gid]
    W, S = elenco(map(nome, w)), elenco(SQ[t]['nome'] for t in sq)
    luogo = CIR[g['circuito']]
    dietro = [p for p in g['podio'] if p['pos'] > 1 and p['pilota'] not in w]
    dietro = unici(p['pilota'] for p in dietro)
    testo = [f"{g['nome']} {g['anno']}, {luogo['luogo']}.",
             f"{'Vincono' if len(w) > 1 else 'Vince'} {W} ({S})" + (f", davanti {ad(elenco(map(nome, dietro)))}." if dietro else '.')]
    M = []  # (peso, titolo, frase)
    prot, it = list(w) + list(sq), []
    if indy(g):
        aggiungi(id=f"{g['data']}-gp-{slug}", data=g['data'], titolo=f"{W} vince la 500 Miglia di Indianapolis"[:60], cosa=' '.join(testo + [
            'In quegli anni la 500 Miglia vale per il Mondiale di Formula 1.']), ambito='America', tipo='Gara', protagonisti=prot, gara=gid, forza=1,
            tono='Racconto', motivi=[])
        continue
    n1 = w[0]
    if g.get('mondiale'):
        c = STAG[g['anno']]['piloti'][0]['pilota']
        k = titoli[c].index(g['anno']) + 1
        volta = f' per la {ORD[k]} volta' if k > 1 else ''
        t = f"{nome(c)} campione del mondo{volta}"
        if PER[c].get('morte', '9999') < g['data']:
            t = f"{nome(c)}, campione alla memoria"
        M.append((100, t, f"Il risultato assegna il Mondiale {g['anno']} {ad(nome(c))}{volta}."))
        prot.insert(0, c)
        if ita(c):
            it.append('Pilota')
    for i in w:
        k = [x['id'] for x in V[i]].index(gid) + 1
        eta = (d - giorno(PER[i]['nascita'])).days
        if k == 1:
            p = 55 + (20 if i in titoli else 0) + (20 if ita(i) else 0) + (10 if 'ferrari' in sq else 0)
            unica = len(V[i]) == 1 and ultima_p[i] < ULTIMO
            M.append((p, f"{'Unica' if unica else 'Prima'} vittoria in F1 per {nome(i)}", f"È la {'sola' if unica else 'prima'} vittoria in Formula 1 di {nome(i)}."))
        elif k in (25, 50, 75, 100):
            M.append((60, f"{nome(i)} arriva a {k} vittorie", f"Per {nome(i)} è la vittoria numero {k} in Formula 1."))
        elif k == len(V[i]) and ultima_p[i] < ULTIMO and k >= 3:
            M.append((50 + (15 if i in titoli else 0) + (10 if ita(i) else 0), f"Ultima vittoria in F1 per {nome(i)}", f"È l'ultima delle {k} vittorie di {nome(i)} in Formula 1."))
        if eta < piu_giovane:
            piu_giovane = eta
            if g['anno'] > 1950:
                M.append((58, f"{nome(i)}, il vincitore più giovane", f"A {eta // 365.25:.0f} anni diventa il più giovane vincitore di un Gran Premio fino a quel momento."))
    for t in sq:
        k = [x['id'] for x in VS[t]].index(gid) + 1
        N = SQ[t]['nome']
        if k == 1:
            unica = len(VS[t]) == 1 and ultima_s[t] < ULTIMO
            M.append((65 if not itasq(t) else 85, f"{'Unica' if unica else 'Prima'} vittoria in F1 per la {N}", f"È la {'sola' if unica else 'prima'} vittoria della {N} in Formula 1."))
        elif k in (50, 100, 150, 200, 250, 300):
            M.append((62, f"La {N} arriva a {k} vittorie", f"Per la {N} è la vittoria numero {k} in Formula 1."))
        elif k == len(VS[t]) and ultima_s[t] < ULTIMO and k >= 3:
            M.append((52 if not itasq(t) else 70, f"Ultima vittoria in F1 per la {N}", f"È l'ultima delle {k} vittorie della {N} in Formula 1."))
    podio_sq = [p['squadra'] for p in g['podio'] if p['pos'] <= 2]
    casa = g['paese'] == 'it'
    if podio_sq[:2] == ['ferrari', 'ferrari'] and len(dietro) and len(w) == 1:
        M.append((75 if casa else 42, f"Doppietta Ferrari {'in casa' if casa else 'con ' + nome(n1)}", 'Due Ferrari ai primi due posti.'))
    if casa and any(ita(i) for i in w):
        M.append((80, f"{nome(n1)} vince in Italia", f"Un pilota italiano vince in casa, {'a' if luogo['luogo'][0] not in 'AEIOU' else 'a'} {luogo['luogo']}."))
    elif casa and 'ferrari' in sq:
        M.append((58, f"La Ferrari vince in casa con {nome(n1)}", 'La Ferrari vince davanti al pubblico italiano.'))
    m = re.fullmatch(r'\+(\d+)\.(\d+)', g.get('distacco') or '')
    if m and len(w) == 1:
        s = float(f'{m[1]}.{m[2]}')
        if s < 1:
            txt = f'{s:.3f}'.replace('.', ',')
            M.append((64 if s < .1 else 46 if s < .5 else 36, f"{nome(n1)} vince in volata", f"Il secondo arriva a soli {txt} secondi."))
    gr = next((x.get('griglia') for x in arr if x['pos'] == '1'), None)
    if str(gr).isdigit() and int(gr) >= 8 and len(w) == 1:
        dal = f"{"dall'" if int(gr) in (8, 11) else 'dalla '}{int(gr)}ª posizione"
        M.append((62 if int(gr) >= 14 else 44, f"{nome(n1)} vince partendo {dal}", f"Il vincitore era partito {dal}."))
    cl = sum(x['pos'].isdigit() for x in arr)
    if cl <= 7:
        M.append((56 if cl <= 4 else 40, f"Solo {cl} auto classificate", f"Si classificano soltanto {cl} auto su {sum(x['pos'] not in NON_PARTITI for x in arr)} partite."))
    if slug not in visti_gp:
        visti_gp.add(slug)
        M.append((38, f"Il primo {g['nome']} del Mondiale", f"È il primo {g['nome']} valido per il Mondiale di Formula 1."))
    if g.get('costruttori') and STAG[g['anno']]['costruttori']:
        c = STAG[g['anno']]['costruttori'][0]['squadra']
        M.append((57 if itasq(c) else 34, f"Titolo costruttori alla {SQ[c]['nome']}", f"Il risultato assegna il titolo costruttori {g['anno']} alla {SQ[c]['nome']}."))
        prot.append(c)
        if itasq(c):
            it.append('Marca')
    if any(ita(i) for i in w):
        it.append('Pilota'); M.append((37, f"{nome(next(i for i in w if ita(i)))} vince il {g['nome']}", ''))
    if any(itasq(t) for t in sq):
        it.append('Marca'); M.append((26, f"La {S} vince il {g['nome']}", ''))
    if casa:
        it.append('Luogo')
    podio_it = [i for i in dietro if ita(i)]
    prot += podio_it  # un italiano solo a podio non basta per l'occhio italiano
    # lutti nello stesso fine settimana
    morti = [x['pilota'] for x in arr if 'Fatal' in (x.get('ritiro') or '')]
    morti += [x['pilota'] for x in arr if PER[x['pilota']].get('morte') and -3 <= (giorno(PER[x['pilota']]['morte']) - d).days <= 10]
    morti = unici(morti)
    M.sort(key=lambda x: -x[0])
    titolo = next((x[1] for x in M if len(x[1]) <= 60), f"{nome(n1)} vince il {g['nome']}")
    if len(titolo) > 60:
        titolo = f"{PER[n1]['cognome']} vince il {g['nome']}"
    if len(titolo) > 60:
        titolo = f"{g['nome']} {g['anno']}"
    p = M[0][0] if M else 0
    f = dict(id=f"{g['data']}-gp-{slug}", data=g['data'], titolo=titolo, cosa=' '.join(testo + [x[2] for x in M if x[2]]), tipo='Gara', italiano=it,
             protagonisti=prot + dietro, gara=gid, forza=3 if p >= 64 else 2 if p >= 42 else 1, tono='Lutto' if morti else 'Racconto', peso=p)
    if morti:
        f['avviso'] = f"Lutto legato a questa gara: {elenco(map(nome, morti))}. Controllare data e circostanze e scegliere il registro adatto."
    aggiungi(**f)

# --- esordi ---
for i, g in esordio.items():
    if not (i in titoli or V.get(i) and ita(i)):
        continue
    t = next(x['squadra'] for x in ARR[g['id']] if x['pilota'] == i)
    extra = " Vincerà " + (f"{len(titoli[i])} titoli mondiali." if len(titoli[i]) > 1 else "un titolo mondiale.") if i in titoli else " Vincerà " + (f"{len(V[i])} Gran Premi." if len(V[i]) > 1 else "un Gran Premio.")
    aggiungi(id=f"{g['data']}-esordio-{i}", data=g['data'], titolo=f"Esordio in F1 per {nome(i)}",
             cosa=f"Al {g['nome']} {g['anno']} {nome(i)} corre la sua prima gara del Mondiale di Formula 1, con la {SQ[t]['nome']}.{extra}", tipo='Esordio',
             italiano=(['Pilota'] if ita(i) else []) + (['Marca'] if itasq(t) else []), protagonisti=[i, t], gara=g['id'],
             forza=3 if len(titoli.get(i, [])) >= 3 or ita(i) and i in titoli else 2, tono='Racconto', peso=60 if i in titoli else 45)
for t, g in esordio_sq.items():
    if t not in VS:
        continue
    aggiungi(id=f"{g['data']}-esordio-{t}", data=g['data'], titolo=f"La prima gara della {SQ[t]['nome']} in F1",
             cosa=f"La {SQ[t]['nome']} corre per la prima volta nel Mondiale di Formula 1, al {g['nome']} {g['anno']}. Vincerà {str(len(VS[t])) + ' gare' if len(VS[t]) > 1 else 'una gara'}.",
             tipo='Esordio', italiano=['Marca'] if itasq(t) else [], protagonisti=[t], gara=g['id'], forza=3 if t == 'ferrari' else 2, tono='Racconto', peso=48)

# --- nascite e morti di chi ha vinto, e degli italiani saliti sul podio ---
podi = {p['pilota'] for g in GP for p in g['podio']}
for i, p in PER.items():
    if not (V.get(i) or i in titoli or ita(i) and i in podi):
        continue
    nt, nv = len(titoli.get(i, [])), len(V.get(i, []))
    chi = (f"campione del mondo {'nel ' + str(titoli[i][0]) if nt == 1 else f'{nt} volte'}" if nt else (f"{nv} vittorie in Formula 1" if nv > 1 else "una vittoria in Formula 1") if nv else 'a podio in Formula 1')
    if nt and nv:
        chi += f" e {nv} vittorie"
    fz = 3 if nt >= 3 or nt and ita(i) else 2 if nt or nv and ita(i) else 1
    for k, tp, verbo in (('nascita', 'Nascita', 'Nasce'), ('morte', 'Morte', 'Muore')):
        if not p.get(k):
            continue
        dove = f" a {p['luogo']}" if k == 'nascita' and p.get('luogo') else ''
        aggiungi(id=f"{p[k]}-{k}-{i}", data=p[k], titolo=f"{verbo} {nome(i)}", cosa=f"{verbo}{dove} {nome(i)}, {chi}.", tipo=tp, italiano=['Pilota'] if ita(i) else [],
                 protagonisti=[i], forza=fz, tono='Lutto' if k == 'morte' else 'Racconto', peso=[0, 10, 40, 55][fz])

assert len({f['id'] for f in fatti}) == len(fatti), 'id doppi'
ordine = ['id', 'data', 'titolo', 'cosa', 'ambito', 'tipo', 'italiano', 'protagonisti', 'gara', 'forza', 'peso', 'tono', 'avviso', 'fonti', 'stato', 'origine']
os.makedirs(os.path.join(ROOT, 'data/spunti'), exist_ok=True)
for m in range(1, 13):
    xs = sorted((f for f in fatti if int(f['data'][5:7]) == m), key=lambda f: (f['data'][5:], f['data'], f['id']))
    with open(os.path.join(ROOT, f'data/spunti/{m:02d}.json'), 'w', encoding='utf-8') as fh:
        fh.write('[\n' + ',\n'.join(json.dumps({k: f[k] for k in ordine if k in f}, ensure_ascii=False) for f in xs) + '\n]\n')
c = collections.Counter(f['forza'] for f in fatti)
print(f"{len(fatti)} spunti: forza 3 = {c[3]}, 2 = {c[2]}, 1 = {c[1]}; con avviso lutto {sum('avviso' in f for f in fatti)}")
