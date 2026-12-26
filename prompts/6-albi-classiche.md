# 6. Albi d'oro delle grandi classiche (Sonnet)

Scrivi **solo** in `data/albi/classiche/` e `data/qa/classiche.md`. Altre sessioni lavorano sugli altri file: non modificarli.

## Competizioni, in ordine di priorità

| File | Competizione | Ambito |
|---|---|---|
| `mille-miglia.json` | Mille Miglia, 1927-1957 | Corse storiche |
| `targa-florio.json` | Targa Florio, 1906-1977 | Corse storiche |
| `le-mans.json` | 24 Ore di Le Mans | Endurance |
| `monte-carlo.json` | Rallye Monte-Carlo | Rally |
| `sanremo.json` | Rallye Sanremo, anni validi per il Mondiale | Rally |
| `sebring.json` | 12 Ore di Sebring | Endurance |
| `daytona-24.json` | 24 Ore di Daytona | Endurance |
| `monza-1000.json` | 1000 km di Monza | Endurance |
| `dakar.json` | Dakar, auto e moto | Rally |
| `indianapolis.json` | 500 Miglia di Indianapolis | America |

## Formato

```json
{"competizione": "Mille Miglia", "ambito": "Corse storiche", "fonte": {"url": "https://...", "letta": "2026-12-26"},
"edizioni": [
{"id": "mille-miglia-1927", "anno": 1927, "data": "1927-03-27", "inizio": "1927-03-26", "vincitori": ["Ferdinando Minoia (it)", "Giuseppe Morandi (it)"], "mezzo": "OM 665 S", "nota": "Prima edizione."}
]}
```

- `data` è il giorno in cui la gara **finisce**; `inizio` solo se diverso.
- Molti elenchi danno solo l'anno: le date vanno cercate nella pagina della singola edizione o del campionato di quell'anno. Se non si trovano: `"data": null` e una `nota`.
- Per la Dakar: `vincitori` = auto; aggiungi `"moto": "Nome Cognome (it)"`.
- `nota` solo per cose che contano: edizione annullata, vittoria a tavolino, gara segnata da una tragedia, primato.

## Controlli

- La data deve cadere nell'anno giusto e, per le gare di un giorno, in un giorno plausibile (di solito domenica): elenca le eccezioni.
- Per ogni competizione controlla **almeno 5 edizioni** su una fonte indipendente da Wikipedia (sito ufficiale, racingsportscars.com, ewrc-results.com, riviste dell'epoca). Scrivi l'esito in `data/qa/classiche.md`.
- `python3 tools/check_data.py` senza errori.

## Consegna

Un commit per competizione: prima `git checkout data/qa/report.md`, poi commit dei tuoi soli file, `git pull --rebase`, push su `main`. Non serve `build_data.py`.
Rapporto finale: edizioni per file, date mancanti, differenze trovate nei controlli.
