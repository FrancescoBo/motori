"""Funzioni condivise: lettura dei dati e unione di spunti automatici, fatti raccolti e correzioni."""
import glob, json, os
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


def persone():
    """Piloti F1 + anagrafica compilata a mano (che ha la precedenza)."""
    p = {x['id']: x for x in leggi('data/f1/persone.json')}
    for x in leggi('data/persone.json'):
        p[x['id']] = {**p.get(x['id'], {}), **x}
    return p


def squadre():
    p = {x['id']: x for x in leggi('data/squadre.json')}
    for x in leggi('data/marche.json'):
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
