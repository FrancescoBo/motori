# 7. Arricchire i fatti scelti (Sonnet)

L'elenco degli `id` è nel messaggio di avvio. Sono spunti automatici ("Vince X davanti a Y") che servono come post: vanno trasformati in racconti brevi e controllati.

Per ognuno:

1. Trova lo spunto in `data/spunti/` e leggi che cosa dice già.
2. Cerca **la storia dietro al risultato**: perché quel giorno conta, che cosa successe, un dettaglio che chi non segue le corse ricorderà. Il messaggio di avvio può dare una traccia: è un'idea, **non una fonte**, e va scartata se non torna.
3. Servono almeno **due fonti indipendenti**, aperte e lette. Le pagine-almanacco non contano.
4. Scrivi il fatto in `data/fatti/MM.json` **con lo stesso `id`**: titolo fino a 60 caratteri, `cosa` di 2-4 frasi, `origine` `Sonnet`, `stato` `Candidato`, `forza` 2 o 3, `tono`, `italiano`, `protagonisti` (per primo il vero protagonista), `gara` uguale a quella dello spunto.
5. In `note` scrivi i dettagli utili che non stanno nel testo (tempi, distacchi, frasi riferite) e i primati controllati a oggi.

Valgono tutte le regole di `SCHEMA.md` e la sezione "Regole che non si discutono" di `prompts/1-fatti-extra-gp.md`. Non togliere e non modificare gli altri fatti del mese.

Alla fine: `python3 tools/check_data.py` senza errori, `git checkout data/qa/report.md`, commit dei soli file di `data/fatti/`, `data/persone/` e `data/marche/`, `git pull --rebase`, push su `main`. Rapporto: un rigo per fatto, con le tracce che non tornavano.
