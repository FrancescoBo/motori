# 5. Anagrafe: date di nascita e di morte (Haiku)

Scrivi **solo** in `data/anagrafe.json`. Altre sessioni lavorano sugli altri file: non modificarli.

## Chi completare

1. Tutte le persone di `data/persone.json` senza `nascita`.
2. Tutti i piloti italiani (`"nazione": "it"`) di `data/albi/piloti-moto.json`.
3. Gli stranieri di `data/albi/piloti-moto.json` con almeno 20 vittorie (contale in `data/albi/motomondiale/`).

Salta chi ha già la data in `data/f1/persone.json`.

## Formato

Un oggetto con una riga per persona, chiave = `id`:

```json
{
"pier-paolo-bianchi": {"nascita": "1952-03-11", "morte": null, "luogo": "Rimini", "fonte": "https://en.wikipedia.org/wiki/Pier_Paolo_Bianchi", "letta": "2026-12-26"}
}
```

## Regole

- Apri la pagina della persona (Wikipedia in italiano o in inglese, altrimenti motogp.com o un necrologio). Niente a memoria.
- Controlla che sia la persona giusta: sport, epoca, nazionalità. Gli omonimi sono frequenti.
- Serve la data completa. Se c'è solo l'anno, o non trovi niente, **non** inventare: metti l'`id` nell'elenco finale.
- Se due pagine danno date diverse, tieni quella con la fonte migliore e aggiungi `"nota"`.
- `morte`: `null` se la pagina la presenta come persona vivente.
- `luogo`: solo se indicato chiaramente; altrimenti ometti il campo.

## Consegna

Ogni 25 persone: `python3 tools/check_data.py`, poi `git checkout data/qa/report.md`, commit del solo `data/anagrafe.json`, `git pull --rebase` e push su `main`. Non serve `build_data.py`.
Alla fine scrivi in chat: quante persone complete, elenco di quelle mancanti, date discordi, e chi è morto dal 2020 in poi (serve per il tono dei post).
