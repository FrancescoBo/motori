# Schema dei dati

File JSON in UTF-8, testi in italiano. Gli identificativi sono minuscoli, senza accenti, con i trattini (`gilles-villeneuve`).

## Come si combinano i file

1. `data/spunti/MM.json` e `data/spunti/moto-MM.json` e `classiche-MM.json`: fatti **calcolati** dai dati F1, dall'albo del Motomondiale e da quelli delle classiche (`tools/genera_spunti*.py`). Non si correggono a mano.
2. `data/fatti/MM.json`: fatti **raccolti** leggendo fonti. Se un fatto ha lo stesso `id` di uno spunto, lo sostituisce: è così che si corregge o si verifica uno spunto.
3. `data/correzioni.json`: `{ "id": { "campo": valore } }`, per ritocchi veloci (per esempio la forza).

`tools/build_data.py` unisce tutto in `data/motori-data.js`, letto dalla pagina.

## Il fatto

| Campo | Obbligatorio | Valori |
|---|---|---|
| `id` | sì | `AAAA-MM-GG-parole-chiave`; non cambia mai |
| `data` | sì | `AAAA-MM-GG`, data **locale** del luogo in cui il fatto avviene |
| `titolo` | sì | massimo 60 caratteri |
| `cosa` | sì | da 2 a 4 frasi neutre, scritte con parole nostre, mai copiate dalla fonte |
| `ambito` | sì | `F1`, `Moto`, `Rally`, `Endurance`, `Corse storiche`, `America`, `Industria` |
| `classe` | no | solo per le moto: `125`, `250`, `350`, `500`, `MotoGP`, `Moto2`, `Moto3`, `50`, `80` |
| `tipo` | sì | `Gara`, `Esordio`, `Nascita`, `Morte`, `Incidente`, `Mercato`, `Tecnica`, `Presentazione`, `Regolamento`, `Record` |
| `italiano` | sì | lista, anche vuota: `Pilota`, `Marca`, `Luogo`, `Persona` |
| `protagonisti` | sì | lista di id presenti in `persone.json`, `f1/persone.json`, `squadre.json` o `marche.json` |
| `gara` | no | id del GP (`data/f1/gp.json`) o della gara in `data/albi/` |
| `forza` | sì | `3` da carosello, `2` da post breve, `1` di riserva |
| `tono` | sì | `Festa`, `Racconto`, `Curiosità`, `Lutto` |
| `avviso` | no | cosa sapere prima di scriverne (per esempio un lutto nello stesso fine settimana) |
| `fonti` | sì | lista di `{ "url", "tipo", "nome", "letta" }` |
| `stato` | sì | `Candidato`, `Verificato`, `Da rivedere`, `Scartato` |
| `origine` | sì | `Script`, `Sonnet`, `Haiku`, `Opus`, `Francesco` |
| `note` | se `Da rivedere` o `Scartato` | dubbi e differenze tra le fonti |

Tipi di fonte: `Giornale dell'epoca`, `Ufficiale`, `Stampa`, `Libro o enciclopedia`, `Banca dati`.

### La forza

- **3**: una storia che interessa anche chi non segue quello sport: un titolo, una prima volta, una svolta, un'impresa.
- **2**: un fatto chiaro che si racconta in una sola immagine.
- **1**: vero ma debole; serve solo se manca altro.

Un fatto non vale di più perché è italiano: l'occhio italiano sta nel campo `italiano`.

### Quando un fatto è verificato

- Due fonti **indipendenti**, oppure un giornale dell'epoca.
- Tutte le edizioni di Wikipedia, e i siti che la copiano, contano come **una** fonte.
- Due articoli che riprendono lo stesso comunicato valgono come una fonte sola, anche se `check_data.py` non può accorgersene.
- Lo stato `Verificato` lo assegna solo chi fa la verifica (`prompts/4-verifica.md`), non chi raccoglie.

### Trappole già incontrate

- **Pagine-almanacco** ("questo giorno nella storia"). Utili per le idee, spesso imprecise nei numeri: non bastano mai da sole.
- **Primati.** Un record vero ieri può essere caduto: controllare che valga ancora il giorno del post.
- **Fuso orario.** La vendita della Honda F1: Autosport la data al 5 marzo 2009, il comunicato Honda al 6. Vale la data del luogo del fatto o del comunicato.
- **Annuncio, firma, notizia sui giornali.** Sono spesso tre giorni diversi: scrivere quale si usa.
- **Nazionalità.** Lo script guarda quella sportiva: Mario Andretti risulta statunitense, la Benetton italiana. I casi dubbi si decidono a mano.
- **Lutti.** Lo script segnala solo i piloti in gara. Pubblico, commissari e meccanici vanno controllati (per esempio Monza 1961 e Montjuïc 1975).
- **Tourist Trophy.** Le classi corrono in giorni diversi e l'albo ne riporta uno: lo script lo esclude.
- **Leggende.** Se un episodio è famoso ma discusso (i fari spenti di Nuvolari), va raccontato come leggenda.
- **Vittorie condivise.** Negli anni '50 due piloti potevano dividersi l'auto e la vittoria.

## Anagrafiche

- `data/persone.json`, compilata a mano: `{ "id", "nome", "cognome", "nazione", "nascita", "morte", "luogo" }`. Obbligatori i primi quattro; `nazione` è il codice a due lettere (`it`). Prima di aggiungere una persona, cercarla in `data/f1/persone.json`.
- `data/marche.json`, compilata a mano, per marche e squadre fuori dalla F1: `{ "id", "nome", "nazione" }`.
- Se serve una nazione nuova: aggiungerla a `data/paesi.json` e mettere la bandiera in `assets/flags/`.

## Albi d'oro (`data/albi/<competizione>/AAAA.json`)

Esempio: `data/albi/motomondiale/1954.json`. Per ogni gara: `id`, `data`, `nome`, `circuito`, `paese`, `classi` (`{ "125": "Guido Sala (it)" }`), `nota`.
Se le classi corrono in giorni diversi: `"date": { "125": "AAAA-MM-GG" }`. Se la pagina non dà i giorni, si scrive in `nota`.

Le classiche con una sola gara l'anno stanno in `data/albi/classiche/<competizione>.json`: formato in `prompts/6-albi-classiche.md`.

`data/albi/piloti-moto.json` e `piloti-classiche.json` sono generati dagli albi. Le persone e le marche aggiunte da giugno in poi stanno in `data/persone/MM.json` e `data/marche/MM.json`.

Gli albi di Sanremo e della 1000 km di Monza sono parziali (non partono dalla prima edizione): non ricavarne "prime volte" o primati. Montecarlo non ha le date di 18 edizioni. Date di nascita e di morte dei piloti moto, e di chi manca in `persone.json`, vanno in `data/anagrafe.json` (formato in `prompts/5-anagrafe.md`).

## Formula 1 (generati da F1DB)

- `data/f1/gp.json`: un GP per riga, con podio, pole, distacco del secondo; `mondiale` e `costruttori` segnano le gare che decidono i titoli.
- `data/f1/stagioni/AAAA.json`: classifiche e ordini d'arrivo completi.
- `data/f1/persone.json`, `data/squadre.json`, `data/circuiti.json`.

## Pubblicati (`data/pubblicati.json`)

`{ "id": "<id del fatto>", "uscita": "AAAA-MM-GG", "dove": ["Instagram", "Facebook"] }`. Si aggiunge **dopo** l'uscita: il repository è pubblico, quindi i post futuri non vanno scritti qui.
