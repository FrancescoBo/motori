# 2. Albo d'oro del Motomondiale (Sonnet)

Obiettivo: un file per stagione in `data/albi/motomondiale/`, dal 1949 a oggi, con i vincitori di **tutte le classi**. La stessa tabella le contiene tutte, quindi raccoglierle insieme non costa di più.

## Fonte

Le pagine di stagione di Wikipedia in inglese: `https://en.wikipedia.org/wiki/AAAA_Grand_Prix_motorcycle_racing_season` (dal 2002 in poi il titolo può essere `AAAA_MotoGP_World_Championship`, con pagine separate per Moto2 e Moto3). Serve la tabella dei Gran Premi con data, circuito e vincitori per classe. Se WebFetch dà una tabella incompleta, usa Claude in Chrome e leggi la tabella dalla pagina.

## Per ogni stagione

1. Segui il formato di `data/albi/motomondiale/1954.json` (già fatto, serve da esempio). Leggi la sezione "Albi d'oro" di `SCHEMA.md`.
2. Classi ammesse: `50`, `80`, `125`, `250`, `350`, `500`, `MotoGP`, `Moto2`, `Moto3`. Sidecar, Formula 750 e MotoE no.
3. Vincitore scritto `Nome Cognome (it)`, con il codice della nazione a due lettere e **sempre la stessa grafia** per la stessa persona.
4. Classe non disputata: si omette. Gara annullata o esclusa dal Mondiale: si scrive in `nota`.
5. Classi corse in giorni diversi (Tourist Trophy, Assen il sabato): usa `date` se i giorni sono indicati, altrimenti spiegalo in `nota`.

## Controlli

- Dopo ogni decennio conta le vittorie per pilota e confrontale con una classifica pubblica dei plurivincitori. Alla fine i totali di Agostini, Nieto, Hailwood, Rossi e Biaggi devono coincidere: se non coincidono, cerca la gara mancante, non correggere il totale.
- Differenze che restano: in `data/qa/motomondiale.md`.
- `python3 tools/check_data.py` senza errori, poi commit, `git pull --rebase` e push su `main` a ogni decennio.
- Lavora **solo** in `data/albi/motomondiale/` e `data/qa/motomondiale.md`: un'altra sessione sta scrivendo i fatti. Non serve lanciare `build_data.py`. Non mettere nel commit `data/qa/report.md`: riportalo indietro con `git checkout data/qa/report.md`.

Alla fine scrivi un rapporto breve: stagioni fatte, dubbi, totale dei piloti italiani vincitori per classe.
