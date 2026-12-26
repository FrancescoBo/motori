# 3. Pulizia di un mese (Haiku)

Il mese è indicato nel messaggio di avvio. Lavori solo su `data/fatti/MM.json`, `data/persone.json` e `data/marche.json`. **Non cerchi sul web e non cambi il contenuto dei fatti.**

1. Leggi `SCHEMA.md` ed esegui `python3 tools/check_data.py`.
2. Correggi gli errori di forma: titoli oltre 60 caratteri, id con maiuscole o accenti, valori non ammessi, fatti nel mese sbagliato.
3. Guarda ogni avviso "possibile doppione". Se i due fatti raccontano davvero la stessa cosa, tieni quello con più fonti e metti l'altro a `Scartato`, con in `note` l'id di quello tenuto. Se sono diversi (una gara e un esordio nello stesso giorno), lasciali.
4. In `persone.json` e `marche.json` unisci le voci doppie e aggiorna i rimandi nei fatti.
5. Non toccare mai date, fonti, `cosa` e gli stati diversi dal caso del punto 3. Se vedi qualcosa che ti sembra sbagliato, scrivilo nel rapporto.
6. `check_data.py`, `build_data.py`, commit e push su `main`. Rapporto finale: che cosa hai cambiato, riga per riga.
