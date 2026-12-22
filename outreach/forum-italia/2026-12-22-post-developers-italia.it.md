<!-- BOZZA - NON PUBBLICATA (#12). Per Fabio. Categoria: "Software Open Source per la PA e riuso" https://forum.italia.it/c/software-open-source-per-la-pa/49 . Regole del forum: https://forum.italia.it/guidelines (niente promozione, una sola categoria, niente cross-post). Numeri al 21/12/2026. -->
# Post per Forum Italia (bozza)

**Titolo:** Il riuso del software pubblico in Europa: un indice aperto di 54 cataloghi (e cosa ne esce per l'Italia)

Ciao a tutte e tutti,

vorremmo condividere un lavoro aperto e chiedere il vostro parere, soprattutto a chi pubblica software su Developers Italia o lo riusa.

**EU Reuse Software Catalogue** (<https://eureuse.eu>) è un indice aperto e riproducibile del software open source che le pubbliche amministrazioni europee pubblicano e riusano. Ha letto **54 cataloghi e forge pubbliche nei 27 Stati membri**, tra cui il catalogo di Developers Italia, e li ha messi in relazione:

- **42.958 software:** lo stesso software pubblicato in più cataloghi è riconosciuto come uno, e sono distinti mirror e fork;
- **1.900 enti pubblici**, tra cui società in-house e consorzi IT (49 in Italia, censiti a partire dalla rilevazione MEF delle partecipazioni pubbliche);
- **417 casi documentati di riuso tra amministrazioni**, ciascuno con la frase e la pagina che lo provano.

Tutto è fatto da script e agenti AI con regole pubbliche. Ogni dato ha la sua fonte e la data, e ogni risposta di un modello linguistico è verificata nel codice sulla pagina da cui viene.

**Cosa emerge per l'Italia**

- Il catalogo di Developers Italia è tra i pochi che alimentano davvero il catalogo europeo EU OSS: il **96%** delle sue voci ci arriva. In tutta Europa questo succede solo per **8 fonti su 54**: nel catalogo europeo finisce il **3%** del software che abbiamo censito.
- Il merito è di `publiccode.yml`: è lo standard nato qui che oggi decide chi entra nel catalogo europeo.
- Nella nostra valutazione di quanto ogni catalogo sia leggibile e riusabile dalle macchine, Developers Italia ha **75/100**, tra i migliori in Europa (la mediana è 50). Le cose che mancano:
  - un export completo in blocco;
  - un modo per scaricare solo le voci cambiate;
  - licenze dichiarate in modo coerente con il codice.
- Ci sono voci ancora elencate per software che non è più attivo, e versioni indietro rispetto a quelle pubblicate altrove. È un problema comune a tutti i cataloghi, non solo a quello italiano.

**Su cosa ci serve il vostro aiuto**

1. **Cosa manca?** Cataloghi regionali, forge di enti, società in-house o consorzi che non abbiamo trovato. La pagina per l'Italia è <https://eureuse.eu/en/reuse/it/>.
2. **Riuso:** se la vostra amministrazione riusa un software di un'altra, la pagina pubblica che lo dice ci basta per documentarlo.
3. **`publiccode.yml` in più lingue:** stiamo preparando, per ogni software, una descrizione funzionale nelle 24 lingue UE da proporre ai progetti stessi, sempre come proposta e mai inviata senza accordo. Vi sembra utile? Quali campi vi servirebbero davvero?
4. **Federazione:** stiamo scrivendo un "profilo minimo di federazione" per collegare tutti i cataloghi. Il vostro parere su cosa sia realistico chiedere a un catalogo regionale ci è prezioso.

I dati sono sotto CC BY 4.0 e il codice sotto AGPL-3.0. Si può contribuire anche con il proprio agente AI, seguendo regole pubblicate: <https://eureuse.eu/en/contribute/>. Correzioni e critiche sono benvenute, qui o su GitHub: <https://github.com/hermescenter/eu-reuse-software-catalogue/issues>.

Grazie!
