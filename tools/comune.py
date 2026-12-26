"""Funzioni condivise: lettura dei dati e unione di spunti automatici, fatti raccolti e correzioni."""
import datetime as dt, glob, json, os
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AMBITI = ['F1', 'Moto', 'Rally', 'Endurance', 'Corse storiche', 'America', 'Industria']
TIPI = ['Gara', 'Esordio', 'Nascita', 'Morte', 'Incidente', 'Mercato', 'Tecnica', 'Presentazione', 'Regolamento', 'Record']
ITALIANO = ['Pilota', 'Marca', 'Luogo', 'Persona']
TONI = ['Festa', 'Racconto', 'Curiosità', 'Lutto']
STATI = ['Candidato', 'Verificato', 'Da rivedere', 'Scartato']
ORIGINI = ['Script', 'Sonnet', 'Haiku', 'Opus', 'Francesco']
FONTI = ["Giornale dell'epoca", 'Ufficiale', 'Stampa', 'Libro o enciclopedia', 'Banca dati']


def leggi(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return json.load(f)


def mensili(cartella):
    """File aggiunti mese per mese (data/persone/MM.json, data/marche/MM.json): due sessioni non si pestano i piedi."""
    return [os.path.relpath(p, ROOT) for p in sorted(glob.glob(os.path.join(ROOT, 'data', cartella, '*.json')))]


def persone():
    """Vincitori moto, piloti F1 e anagrafica compilata a mano (che ha la precedenza)."""
    p = {x['id']: x for x in leggi('data/albi/piloti-classiche.json') + leggi('data/albi/piloti-moto.json')}
    for rel in ['data/f1/persone.json', 'data/persone.json'] + mensili('persone'):
        for x in leggi(rel):
            p[x['id']] = {**p.get(x['id'], {}), **x}
    for i, x in leggi('data/anagrafe.json').items():  # nascite e morti completate a parte
        if i in p:
            p[i] = {**{k: v for k, v in x.items() if k in ('nascita', 'morte', 'luogo') and v}, **p[i]}
    return p


def squadre():
    p = {x['id']: x for x in leggi('data/squadre.json')}
    for rel in ['data/marche.json'] + mensili('marche'):
        for x in leggi(rel):
            p[x['id']] = {**p.get(x['id'], {}), **x}
    return p


def fatti():
    """Spunti automatici, sostituiti dai fatti raccolti con lo stesso id e poi corretti da correzioni.json."""
    tutti = {}
    for cart in ('spunti', 'fatti'):
        for p in sorted(glob.glob(os.path.join(ROOT, 'data', cart, '*.json'))):
            with open(p, encoding='utf-8') as f:
                for x in json.load(f):
                    tutti[x['id']] = x
    # uno spunto da un albo sparisce se un fatto raccolto racconta gia' quella gara
    g = lambda d: dt.date.fromisoformat(d).toordinal()
    mano = [f for f in tutti.values() if f['origine'] != 'Script' and f['tipo'] not in ('Nascita', 'Morte')]
    def doppio(f):
        if f['origine'] != 'Script' or f['ambito'] == 'F1': return False
        larg = 0 if '-moto-' in f['id'] else 2  # le classiche durano piu' giorni
        return any(m.get('gara') == f.get('gara') or (m['ambito'] != 'F1' and abs(g(m['data']) - g(f['data'])) <= larg and set(m['protagonisti']) & set(f['protagonisti'])) for m in mano if m['data'][:7] == f['data'][:7])
    tutti = {i: f for i, f in tutti.items() if not doppio(f)}
    for i, c in leggi('data/correzioni.json').items():
        if i in tutti:
            tutti[i] = {**tutti[i], **c}
    return sorted(tutti.values(), key=lambda f: (f['data'][5:], f['data'], f['id']))


def gruppo(url):
    """Fonti indipendenti: tutte le Wikipedia contano come una."""
    h = urlparse(url).netloc.lower().removeprefix('www.')
    if any(k in h for k in ('wikipedia', 'wikiwand', 'wikidata', 'wikimedia')):
        return 'wikipedia'
    p = h.split('.')
    return '.'.join(p[-3:] if len(p) > 2 and p[-2] in ('co', 'com', 'org', 'gov') and len(p[-1]) == 2 else p[-2:])
