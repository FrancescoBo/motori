# 1. Raccolta dei fatti di un mese (Sonnet)

Il mese da fare è indicato nel messaggio di avvio. Lavora in autonomia fino alla fine e scrivi in italiano.

## Obiettivo

Trovare fatti datati della storia dei motori che i dati F1 **non** contengono: accordi, addii, presentazioni, invenzioni, regolamenti, record, incidenti, imprese in moto, nei rally, nell'endurance e nelle corse storiche.

Per il mese servono **da 40 a 60 fatti**, con queste priorità:

1. Almeno 2 fatti di forza 2 o 3 per ogni **giorno scoperto** (elenco in `data/qa/report.md`).
2. Almeno 1 fatto extra-GP per ogni altro giorno.
3. Circa metà con un legame italiano, senza forzarlo.
4. Indicativamente 60% Formula 1 e suo mondo, 15% moto, 25% il resto. Tra le moto contano anche 125 e 250: molti piloti italiani hanno lì una parte importante della loro storia.

Se per un giorno non trovi niente di solido, lascialo scoperto e scrivilo nel rapporto. Meglio un vuoto che un fatto debole gonfiato.

## Prima di iniziare

1. Leggi `SCHEMA.md` per intero e i due fatti di esempio in `data/fatti/03.json`: sono il formato e il tono da seguire.
2. Guarda `data/spunti/MM.json` del mese: quei fatti ci sono già, non rifarli.
3. Esegui `python3 tools/check_data.py`: deve finire senza errori.

## Come cercare

- Ricerca web mirata: "accadde oggi" di testate affidabili, comunicati di squadre e case, archivi di giornali, siti di musei e federazioni, Wikipedia per orientarti.
- **Apri** ogni pagina che citi. Un risultato di ricerca o un riassunto non è una fonte.
- La data del giorno deve essere scritta nella pagina. Se c'è solo "all'inizio di marzo", il fatto non entra.
- Per ogni fatto prova a trovare una seconda fonte indipendente. Se non c'è, il fatto entra lo stesso con una sola.

## Regole che non si discutono

- **Niente dalla memoria.** Se una cosa la sai ma non trovi la pagina che la dice, non la scrivi.
- **Niente frasi copiate** o tradotte parola per parola: leggi, poi racconta con parole tue.
- `stato` è sempre `Candidato`, oppure `Da rivedere` se le fonti non concordano (in `note` scrivi chi dice che cosa). Mai `Verificato`: lo decide un'altra sessione.
- `origine` è `Sonnet`. Ogni fonte ha `letta` con la data di oggi.
- Non modificare mai `data/spunti/`, `data/f1/`, `data/squadre.json` e `data/circuiti.json`.
- Non aggiustare un dato per far passare un controllo: se non torna, `Da rivedere` con una nota.
- Persone vive: solo fatti pubblici legati alle corse. Niente vita privata, voci o processi.
- Incidenti e morti: tono `Lutto`, solo l'essenziale, nessun dettaglio cruento.

## Consegna

1. Scrivi i fatti in `data/fatti/MM.json`, uno per riga, in ordine di giorno, **senza togliere quelli già presenti**. Aggiungi le persone e le marche che mancano.
2. Ogni 15 fatti circa: `python3 tools/check_data.py`, `python3 tools/build_data.py`, commit (`Fatti di marzo: giorni 1-10`) e push su `main`.
3. Alla fine scrivi in chat un rapporto breve: quanti fatti, quanti per ambito, giorni rimasti scoperti, fatti `Da rivedere`, siti che non si aprivano, e i 5 fatti più belli con una riga sul perché.
