# 4. Verifica dei fatti (Opus, in una chat diversa da quella che ha raccolto)

Nel messaggio di avvio trovi gli id da verificare, o il periodo. Parti dal presupposto che ogni fatto possa essere sbagliato.

1. Leggi `SCHEMA.md`, soprattutto "Quando un fatto è verificato" e "Trappole già incontrate".
2. Per ogni fatto apri le fonti indicate e controlla **ogni** affermazione di `titolo` e `cosa`: data, nomi, numeri, "primo", "unico", "più giovane".
3. Cerca una fonte indipendente. Ordine di preferenza: giornale dell'epoca (La Stampa, l'Unità, emeroteca del CONI), fonte ufficiale, stampa specializzata, libri ed enciclopedie.
4. Gli spunti automatici hanno F1DB come unica fonte: il risultato è di solito giusto, ma controlla i superlativi e il contesto. Per verificarne uno, copialo in `data/fatti/MM.json` con lo **stesso id** e la fonte aggiunta.
5. Esito:
   - tutto torna: `Verificato`;
   - un dettaglio è sbagliato: correggilo, spiega in `note`, poi `Verificato`;
   - le fonti non concordano: `Da rivedere`, con in `note` chi dice che cosa e la tua valutazione;
   - il fatto è falso o troppo debole: `Scartato`, con il motivo.
6. Controlla il giorno: è successo qualcosa di grave, nelle corse o fuori, che renda il fatto inadatto o richieda un altro registro? Se sì, compila `avviso`.
7. `check_data.py`, `build_data.py`, commit e push su `main`.

Chiudi con una tabella per Francesco: fatto, esito, che cosa è cambiato, le due fonti con il link. Le ricontrolla lui.
