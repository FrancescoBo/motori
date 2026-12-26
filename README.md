# Motori, archivio dei fatti

Che cosa è successo oggi nella storia dei motori, con occhio italiano. Archivio di fatti datati e pagina per consultarlo, giorno per giorno.

È una pagina statica (`index.html`) che legge `data/motori-data.js`: nessun server, si pubblica con GitHub Pages.

## Uso

```bash
python3 tools/check_data.py     # controlli; scrive data/qa/report.md
python3 tools/build_data.py     # rigenera data/motori-data.js
```

Dopo ogni modifica in `data/` si eseguono entrambi e si carica anche `data/motori-data.js`.

Per aggiornare la Formula 1 dopo un GP:

```bash
git clone --depth 1 https://github.com/f1db/f1db.git ../f1db
python3 tools/importa_f1db.py ../f1db && python3 tools/genera_spunti.py
python3 tools/check_data.py && python3 tools/build_data.py
```

## Contenuto

| Percorso | Che cos'è |
|---|---|
| `data/fatti/` | Fatti raccolti da fonti, un file per mese |
| `data/spunti/` | Fatti calcolati da dati F1, albo moto e classiche (generati) |
| `data/f1/` | Gran Premi, stagioni e piloti (generati da F1DB) |
| `data/albi/` | Vincitori delle altre competizioni |
| `data/persone.json`, `data/marche.json` | Anagrafiche fuori dalla F1 |
| `data/qa/report.md` | Esito dei controlli e giorni scoperti |
| `tools/` | Importazione, spunti, controlli, generazione |
| `prompts/` | Istruzioni per i modelli, una per compito |
| `SCHEMA.md` | Campi, valori ammessi, regole di verifica |

Il calendario editoriale è un file Excel e **non** sta qui: il repository è pubblico.

## Fonti e licenze

Albo del Motomondiale e delle classiche: in gran parte Wikipedia, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Dati di Formula 1: [F1DB](https://github.com/f1db/f1db), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), con nomi tradotti e testi rielaborati. Bandiere: flag-icons (MIT). Carattere: Roboto Condensed (licenza in `assets/fonts/`).
Progetto non ufficiale, senza legami con le società della Formula 1, la FIA, la FIM o le squadre.
