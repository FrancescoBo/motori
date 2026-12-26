#!/usr/bin/env python3
"""Importa la Formula 1 da F1DB (https://github.com/f1db/f1db, licenza CC BY 4.0).

Uso:
    git clone --depth 1 https://github.com/f1db/f1db.git ../f1db
    python3 tools/importa_f1db.py ../f1db

Scrive data/f1/gp.json, data/f1/stagioni/AAAA.json, data/f1/persone.json, data/squadre.json, data/circuiti.json.
Sono file GENERATI: non si correggono a mano. Le correzioni vanno in data/correzioni.json.
"""
import glob, json, os, sys
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)

GP = {
 '70th-anniversary': 'GP del 70° anniversario', 'abu-dhabi': 'GP di Abu Dhabi', 'argentina': "GP d'Argentina", 'australia': "GP d'Australia",
 'austria': "GP d'Austria", 'azerbaijan': "GP dell'Azerbaigian", 'bahrain': 'GP del Bahrein', 'barcelona-catalunya': 'GP di Barcellona-Catalogna',
 'belgium': 'GP del Belgio', 'brazil': 'GP del Brasile', 'caesars-palace': 'GP di Las Vegas (Caesars Palace)', 'canada': 'GP del Canada',
 'china': 'GP della Cina', 'dallas': 'GP di Dallas', 'detroit': 'GP di Detroit', 'eifel': "GP dell'Eifel", 'emilia-romagna': "GP dell'Emilia-Romagna",
 'europe': "GP d'Europa", 'france': 'GP di Francia', 'germany': 'GP di Germania', 'great-britain': 'GP di Gran Bretagna', 'hungary': "GP d'Ungheria",
 'india': "GP d'India", 'indianapolis': '500 Miglia di Indianapolis', 'italy': "GP d'Italia", 'japan': 'GP del Giappone', 'korea': 'GP di Corea',
 'las-vegas': 'GP di Las Vegas', 'luxembourg': 'GP del Lussemburgo', 'malaysia': 'GP della Malesia', 'mexico': 'GP del Messico', 'miami': 'GP di Miami',
 'monaco': 'GP di Monaco', 'morocco': 'GP del Marocco', 'netherlands': "GP d'Olanda", 'pacific': 'GP del Pacifico', 'pescara': 'GP di Pescara',
 'portugal': 'GP del Portogallo', 'qatar': 'GP del Qatar', 'russia': 'GP di Russia', 'sakhir': 'GP di Sakhir', 'san-marino': 'GP di San Marino',
 'sao-paulo': 'GP di San Paolo', 'saudi-arabia': "GP dell'Arabia Saudita", 'singapore': 'GP di Singapore', 'south-africa': 'GP del Sudafrica',
 'spain': 'GP di Spagna', 'styria': 'GP di Stiria', 'sweden': 'GP di Svezia', 'switzerland': 'GP di Svizzera', 'turkey': 'GP di Turchia',
 'tuscany': 'GP di Toscana', 'united-states-west': 'GP degli Stati Uniti Ovest', 'united-states': 'GP degli Stati Uniti'}


def ld(p):
    with open(p, encoding='utf-8') as f:
        return yaml.load(f, Loader=L)


def salva(rel, obj, righe=False):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        if righe:  # un elemento per riga: file leggibili e differenze piccole su GitHub
            f.write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in obj) + '\n]\n')
        else:
            json.dump(obj, f, ensure_ascii=False, indent=1)
            f.write('\n')


def main(src):
    D = os.path.join(src, 'src', 'data')
    paesi = {c['id']: c['alpha2Code'].lower() for c in (ld(p) for p in glob.glob(D + '/countries/*.yml'))}
    circ = {c['id']: c for c in (ld(p) for p in glob.glob(D + '/circuits/*.yml'))}
    cos = {c['id']: c for c in (ld(p) for p in glob.glob(D + '/constructors/*.yml'))}
    pil = {c['id']: c for c in (ld(p) for p in glob.glob(D + '/drivers/*.yml'))}
    gp, usati_p, usati_c, usati_t = [], set(), set(), set()
    for ds in sorted(glob.glob(D + '/seasons/*')):
        anno, gare = int(os.path.basename(ds)), []
        for dr in sorted(glob.glob(ds + '/races/*')):
            fr = dr + '/race-results.yml'
            res = ld(fr) if os.path.exists(fr) else None
            if not res:
                continue
            a = ld(dr + '/race.yml')
            t, luogo = a['grandPrixId'], circ[a['circuitId']]
            gid = f"{anno}-{a['round']:02d}-{t}"
            righe = []
            for x in res:
                usati_p.add(x['driverId']); usati_t.add(x['constructorId'])
                r = {'pos': str(x['position']), 'pilota': x['driverId'], 'squadra': x['constructorId'], 'griglia': x.get('gridPosition'),
                     'giri': x.get('laps'), 'tempo': x.get('time'), 'distacco': x.get('gap'), 'ritiro': x.get('reasonRetired'), 'punti': x.get('points')}
                righe.append({k: v for k, v in r.items() if v not in (None, '')})
            usati_c.add(a['circuitId'])
            fg = dr + '/starting-grid-positions.yml'
            griglia = ld(fg) if os.path.exists(fg) else None
            pole = next((x['driverId'] for x in griglia or [] if str(x['position']) == '1'), None)
            podio = [{'pos': int(x['pos']), 'pilota': x['pilota'], 'squadra': x['squadra']} for x in righe if x['pos'] in ('1', '2', '3')]
            sec = next((x for x in righe if x['pos'] == '2'), {})
            g = {'id': gid, 'data': str(a['date']), 'anno': anno, 'n': a['round'], 'nome': GP[t], 'circuito': a['circuitId'],
                 'paese': paesi[luogo['countryId']], 'podio': podio, 'pole': pole, 'distacco': sec.get('distacco'),
                 'mondiale': bool(a.get('driversChampionshipDecider')), 'costruttori': bool(a.get('constructorsChampionshipDecider'))}
            gp.append({k: v for k, v in g.items() if v not in (None, False)})
            gare.append({'id': gid, 'data': g['data'], 'nome': g['nome'], 'circuito': g['circuito'], 'arrivo': righe})
        if not gare:
            continue
        cl = lambda f, k: [{'pos': x['position'], k: x[k2], 'punti': x['points']} for k2 in (('driverId',) if k == 'pilota' else ('constructorId',))
                           for x in (ld(f) if os.path.exists(f) else [])]
        p = os.path.join(ROOT, 'data/f1/stagioni', f'{anno}.json')
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8') as f:
            f.write('{"anno": %d,\n"piloti": %s,\n"costruttori": %s,\n"gare": [\n' % (anno,
                    json.dumps(cl(ds + '/driver-standings.yml', 'pilota'), ensure_ascii=False),
                    json.dumps(cl(ds + '/constructor-standings.yml', 'squadra'), ensure_ascii=False)))
            f.write(',\n'.join(json.dumps(g, ensure_ascii=False) for g in gare) + '\n]}\n')
    gp.sort(key=lambda g: g['data'])
    salva('data/f1/gp.json', gp, True)
    persone = []
    for i in sorted(usati_p):
        d = pil[i]
        o = {'id': i, 'nome': d['firstName'], 'cognome': d['lastName'], 'nazione': paesi[d['nationalityCountryId']],
             'nascita': str(d['dateOfBirth']) if d.get('dateOfBirth') else None, 'morte': str(d["dateOfDeath"]) if d.get('dateOfDeath') else None,
             'luogo': d.get('placeOfBirth'), 'paese_nascita': paesi[d['countryOfBirthCountryId']] if d.get('countryOfBirthCountryId') else None}
        persone.append({k: v for k, v in o.items() if v})
    salva('data/f1/persone.json', persone, True)
    salva('data/squadre.json', [{'id': i, 'nome': cos[i]['name'], 'nazione': paesi[cos[i]['countryId']]} for i in sorted(usati_t)], True)
    salva('data/circuiti.json', [{'id': i, 'nome': circ[i]['name'], 'luogo': circ[i]['placeName'], 'paese': paesi[circ[i]['countryId']]} for i in sorted(usati_c)], True)
    print(f'{len(gp)} GP ({gp[0]["data"]} - {gp[-1]["data"]}), {len(persone)} piloti, {len(usati_t)} squadre, {len(usati_c)} circuiti')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
