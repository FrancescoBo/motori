# 5. Anagrafe: date di nascita e di morte (Haiku)

Scrivi **solo** in `data/anagrafe.json`. Altre sessioni lavorano sugli altri file: non modificarli.

## Chi completare

Tutte le persone di `data/persone.json` e `data/persone/*.json` che non hanno `nascita` né lì, né in `data/anagrafe.json`, né in `data/f1/persone.json`.

**Prima di cercare, guarda chi è:** trova il suo `id` nei `protagonisti` di `data/fatti/*.json` e leggi il fatto. Non sono tutti motociclisti: ci sono piloti d'auto, rallisti, ingegneri, giornalisti. Al primo giro cinque persone giuste sono state scartate come "omonimi" (Santos è proprio il rallista, Migeot l'ingegnere, Vélez il pilota d'auto).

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
- Serve la data completa. Se Wikipedia dà solo l'anno, prova un necrologio, motorsportmemorial.org o racingsportscars.com. Se non trovi niente, **non** inventare: metti l'`id` nell'elenco finale.
- Se due pagine danno date diverse, tieni quella con la fonte migliore e aggiungi `"nota"`.
- `morte`: `null` se la pagina la presenta come persona vivente.
- `luogo`: solo se indicato chiaramente; altrimenti ometti il campo.

## Consegna

Ogni 25 persone: `python3 tools/check_data.py`, poi `git checkout data/qa/report.md`, commit del solo `data/anagrafe.json`, `git pull --rebase` e push su `main`. Non serve `build_data.py`.
Alla fine scrivi in chat: quante persone complete, elenco di quelle mancanti, date discordi, e chi è morto dal 2020 in poi (serve per il tono dei post).
