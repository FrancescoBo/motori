# 1. Raccolta dei fatti di un mese (Sonnet)

Il mese da fare è indicato nel messaggio di avvio. Lavora in autonomia fino alla fine e scrivi in italiano.

## Obiettivo

Trovare fatti datati della storia dei motori che i dati F1 **non** contengono: accordi, addii, presentazioni, invenzioni, regolamenti, record, incidenti, imprese in moto, nei rally, nell'endurance e nelle corse storiche.

Per il mese servono **da 40 a 60 fatti**, con queste priorità:

1. Almeno 2 fatti di forza 2 o 3 per ogni **giorno scoperto** (elenco in `data/qa/report.md`).
2. Almeno 1 fatto extra-GP per ogni altro giorno.
3. Circa metà con un legame italiano, senza forzarlo.
4. **Ambito:** circa 35-40% Formula 1 e suo mondo, 20% moto, il resto (rally, endurance, corse storiche, America, industria). I GP di F1, le vittorie nel Motomondiale e le grandi classiche (Mille Miglia, Targa Florio, Le Mans, Montecarlo, Dakar, Indianapolis…) ci sono già: qui servono le storie che i risultati non dicono. Tra le moto contano anche 125 e 250: molti piloti italiani hanno lì una parte importante della loro storia.
5. **Epoca:** tra il 10% e il 25% dei fatti dal 2010 in poi, e solo se resteranno: un titolo, un addio, una svolta. Contratti di metà classifica, annunci di calendario e cambi di sedile recenti no. Finora la F1 è rimasta sotto quota e le moto pure: comincia da lì. Per la F1 cerca soprattutto tra il 1950 e il 2009: passaggi di pilota, liti, nascite e chiusure di squadre, soluzioni tecniche vietate, scandali, prime volte.
6. **Nascite e morti:** insieme al massimo il 20%, solo per figure che hanno una storia da raccontare.

`check_data.py` stampa una riga "equilibrio" con queste percentuali: guardala a metà lavoro, quando puoi ancora correggere.

Se per un giorno non trovi niente di solido, lascialo scoperto e scrivilo nel rapporto. Meglio un vuoto che un fatto debole gonfiato.

## Prima di iniziare

1. Leggi `SCHEMA.md` per intero e i fatti `Verificato` in `data/fatti/05.json`, note comprese: sono il formato, il tono e il livello di precisione da seguire.
2. Guarda `data/spunti/MM.json`, `moto-MM.json` e `classiche-MM.json` del mese: quei fatti ci sono già. Puoi riprendere una gara solo se hai una storia in più da raccontare.
   **Eccezione obbligatoria:** gli spunti di tipo `Morte` e `Nascita` con forza 2 o 3 sono una riga sola ("Muore Ayrton Senna, campione del mondo 3 volte"). Sono spesso il fatto più importante del giorno: riscrivili bene in `data/fatti/MM.json` **con lo stesso `id`**. Modello: `1994-05-01-morte-ayrton-senna` e `1955-05-26-morte-alberto-ascari` in `data/fatti/05.json`. Non contano nel limite del 20%.
3. Esegui `python3 tools/check_data.py`: deve finire senza errori.

## Come cercare

- Ricerca web mirata: "accadde oggi" di testate affidabili, comunicati di squadre e case, archivi di giornali, siti di musei e federazioni, Wikipedia per orientarti.
- **Le pagine-almanacco non bastano.** "This day in history", "This week in racing history", "Day in motor sport", "That was the week that was" servono per trovare l'idea, poi va cercata una fonte dedicata a quel fatto. Ad aprile gli errori venivano da lì: 25 vittorie di Carlos Sainz invece di 26, e la 500 km di Monza 1977 diventata una 1000 km con un pilota in più. `check_data.py` segnala i fatti che hanno solo almanacchi.
- **Numeri di carriera, distanze di gara, equipaggi:** controllali sempre su una seconda pagina (federazione, campionato, banca dati dei risultati).
- **Primati:** se scrivi "il più", "il primo", "nessuno mai", "record", cerca se vale ancora **oggi** e scrivi il controllo in `note`. A maggio l'arrivo di Indianapolis 1992 era dato come il più ravvicinato di sempre, ma è stato battuto nel 2026.
- **Forza 3 con parsimonia:** al massimo un terzo dei fatti. È per le storie che conosce anche chi non segue i motori, o che meritano davvero un carosello.
- **Anniversari tondi:** se nel 2027 un fatto compie 50, 75 o 100 anni (1977, 1952, 1927), vale la pena cercarlo meglio.
- **Apri** ogni pagina che citi. Un risultato di ricerca o un riassunto non è una fonte.
- La data del giorno deve essere scritta nella pagina. Se c'è solo "all'inizio di marzo", il fatto non entra.
- Per almeno 5 fatti italiani prova un giornale dell'epoca (archivio de La Stampa, archivio de l'Unità, emeroteca del CONI): è la fonte che vale di più.
- Per ogni fatto prova a trovare una seconda fonte indipendente. Due articoli dello stesso sito, o due testate che riprendono lo stesso comunicato, valgono come una. Se non c'è, il fatto entra lo stesso con una sola.

## Solo per gennaio e febbraio

Si corre poco, quindi i risultati aiutano meno. Cerca prima di tutto nei **giorni scoperti** e in questi filoni: presentazioni di monoposto e di auto stradali, passaggi di pilota, fondazioni e fallimenti di case e squadre, regolamenti, brevetti, record di velocità, prove invernali, Montecarlo, Dakar e altri raid, Daytona, 1000 km di Buenos Aires, GP d'Argentina, Brasile e Sudafrica, Temporada argentina.

Tieni fuori la Dakar e Daytona recenti, se non c'è una storia vera: sono già ben coperte dagli spunti. Il 29 febbraio può restare scoperto.

**Piste di partenza.** Sono solo idee: data e contenuto vanno trovati e controllati sulle fonti come per ogni altro fatto, e scartati se non tornano.

- **Gennaio:** Ignazio Giunti a Buenos Aires (10/1/1971); Marco Simoncelli, nascita (20/1/1987); sciopero dei piloti a Kyalami (gennaio 1982); Bernd Rosemeyer e il record in autostrada (28/1/1938); brevetto dell'auto di Karl Benz (29/1/1886); Munari e la Fulvia a Montecarlo (28/1/1972); Gilles Villeneuve, nascita (18/1/1950).
- **Febbraio:** Hamilton annunciato alla Ferrari (1/2/2024); arrivo in parata delle Ferrari a Daytona (5/2/1967, 60 anni nel 2027); Valentino Rossi, nascita (16/2/1979); Enzo Ferrari, nascita (18/2/1898, ma registrata il 20); Dale Earnhardt a Daytona (18/2/2001); Fangio rapito a Cuba (23/2/1958); Fausto Gresini (23/2/2021); Sandro Munari (27/2/2026).

## Regole che non si discutono

- **Niente dalla memoria.** Se una cosa la sai ma non trovi la pagina che la dice, non la scrivi.
- **Niente frasi copiate** o tradotte parola per parola: leggi, poi racconta con parole tue.
- `stato` è sempre `Candidato`, oppure `Da rivedere` se le fonti non concordano (in `note` scrivi chi dice che cosa). Mai `Verificato`: lo decide un'altra sessione.
- **`Da rivedere` solo se il dubbio tocca la data o la sostanza.** Se le fonti litigano su un dettaglio (età, luogo di nascita, numero esatto), togli il dettaglio dal testo, segnalo in `note` e lascia `Candidato`.
- **Attento alle scorciatoie.** Invenzioni e auto hanno spesso più autori, e un titolo può essere stato vinto con due modelli diversi: non attribuire tutto a uno solo. Per i brevetti distingui deposito, rilascio e costruzione.
- Per ogni persona nominata controlla la grafia esatta del nome e **se è ancora viva**: scrivi `nascita` e, se serve, `morte` in `data/persone/MM.json` (il file del tuo mese), anche per le persone aggiunte di passaggio. Prima di aggiungere una persona cerca il suo `id` in tutte le anagrafiche: `data/persone.json`, `data/persone/`, `data/f1/persone.json`, `data/albi/piloti-moto.json`, `data/albi/piloti-classiche.json`.
- `tono`: `Festa` solo per vittorie e successi, non per ogni annuncio.
- `origine` è `Sonnet`. Ogni fonte ha `letta` con la data di oggi.
- Non modificare mai `data/spunti/`, `data/f1/`, `data/squadre.json` e `data/circuiti.json`.
- Non aggiustare un dato per far passare un controllo: se non torna, `Da rivedere` con una nota.
- Persone vive: solo fatti pubblici legati alle corse. Niente vita privata, voci o processi.
- Incidenti e morti: tono `Lutto`, solo l'essenziale, nessun dettaglio cruento.

## Consegna

1. Scrivi i fatti in `data/fatti/MM.json`, uno per riga, in ordine di giorno, **senza togliere quelli già presenti**. Persone nuove in `data/persone/MM.json`, marche nuove in `data/marche/MM.json`, nello stesso formato di `persone.json` e `marche.json` (che non vanno toccati).
2. Ogni 15 fatti circa: `python3 tools/check_data.py`, poi `git checkout data/qa/report.md`, commit **solo dei tre file del tuo mese** (`Fatti di giugno: giorni 1-10`), `git pull --rebase` e push su `main`. Un'altra sessione può lavorare su un altro mese: con questi file separati non vi disturbate. Non serve `build_data.py`.
3. Alla fine scrivi in chat un rapporto breve: quanti fatti, quanti per ambito, giorni rimasti scoperti, fatti `Da rivedere`, siti che non si aprivano, e i 5 fatti più belli con una riga sul perché.
