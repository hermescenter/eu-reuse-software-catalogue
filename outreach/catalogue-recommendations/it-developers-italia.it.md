<!-- DRAFT - NOT SENT. Machine-drafted translation of it-developers-italia.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Bozza di contatto: Developers Italia - Catalogo del software open source
> Bozza tradotta automaticamente, da far rivedere a un madrelingua. / Machine-drafted, needs native review.

| | |
|---|---|
| Stato | bozza, non inviata |
| Destinatario | AgID / Dipartimento per la trasformazione digitale (organizzazione) |
| Pagina di contatto pubblica | https://developers.italia.it/it |
| Catalogo | https://catalogo-software.developers.italia.it/ |
| Voce dell'audit | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-it-developers-italia |
| Lingua | it (bozza tradotta automaticamente, da far rivedere a un madrelingua) |
| Data dell'audit | 2026-12-13 |

**Oggetto:** Developers Italia - Catalogo del software open source: alcune modifiche che ne faciliterebbero il riuso e l'aggiornamento

Buongiorno,

siamo il Centro Hermes per la Trasparenza e i Diritti Umani Digitali, un'associazione italiana senza scopo di lucro. Curiamo *Open Source First* (https://hermescenter.github.io/opensource1st/), un progetto di ricerca aperto su come le pubbliche amministrazioni europee valutano e riutilizzano il software open source. Nell'ambito del progetto mappiamo i cataloghi e le forge in cui gli enti pubblici pubblicano software per il riuso, affinché le amministrazioni, l'EU Open Source Solutions Catalogue e i ricercatori possano trovarlo.

In data 2026-12-13 abbiamo letto 648 voci (catalogo: https://catalogo-software.developers.italia.it/). Abbiamo poi verificato, con richieste automatizzate rispettose (in sola lettura, ad almeno 5 secondi di distanza l'una dall'altra), quanto sia agevole copiare automaticamente questo catalogo e mantenerne una copia aggiornata. Ecco cosa abbiamo osservato:

- Punto di forza: API REST pubblica (api.developers.italia.it/v1: software, publishers), senza chiave; letta integralmente il 2026-12-13 (648 record con ?all=true).
- Punto di forza: publiccode.yml è obbligatorio e l'API restituisce il publiccode.yml originale di ogni voce.
- Non è stato trovato un export in un unico file; per l'elenco completo occorre la paginazione keyset (pagine da 100).
- Il 100 % delle voci riporta una data di ultimo aggiornamento; non è stato trovato un feed delle modifiche né un filtro updated-since.
- Licenza dichiarata per il 98 % delle 648 voci; il 100 % dei valori dichiarati sono identificatori/espressioni SPDX validi (14 usano id SPDX deprecati); 52 delle 393 voci confrontabili differiscono dalla licenza rilevata nel repository.

Complessivamente ottiene 75/100 sui 18 dei nostri 18 criteri che risultano applicabili. Non si tratta di una valutazione del valore del lavoro svolto o del software pubblicato: descrive soltanto quanto facilmente, oggi, le macchine possano riutilizzare i dati, e molte lacune si possono colmare rapidamente.

I nostri suggerimenti, in ordine di priorità:

1. **Pubblicare un export completo** (priorità media). Rendere disponibile un export completo (JSON, CSV o JSON-LD) a un URL stabile, rigenerato almeno quotidianamente, idealmente anche sul portale nazionale dei dati aperti.
   *Perché:* Non è stato trovato un export in un unico file; per l'elenco completo occorre la paginazione keyset (pagine da 100).
   *Beneficio:* Un solo download sostituisce migliaia di richieste: mirroring, archiviazione, analisi e federazione più semplici e minor carico sul catalogo.
2. **Aggiungere un feed delle modifiche o un filtro updated-since** (priorità media). Offrire un feed delle modifiche Atom/RSS o JSON, oppure un filtro `updated_since` nell'API, ed esporre una data di ultima modifica per ogni voce.
   *Perché:* Il 100 % delle voci riporta una data di ultimo aggiornamento; non è stato trovato un feed delle modifiche né un filtro updated-since.
   *Beneficio:* Gli aggregatori scaricano solo ciò che è cambiato, mantenendo le copie aggiornate con una frazione delle richieste.
3. **Dichiarare le licenze come identificatori SPDX, coerenti con il codice** (priorità media). Registrare ogni licenza come identificatore o espressione SPDX e verificarla rispetto al file LICENSE presente nel repository.
   *Perché:* Licenza dichiarata per il 98 % delle 648 voci; il 100 % dei valori dichiarati sono identificatori/espressioni SPDX validi (14 usano id SPDX deprecati); 52 delle 393 voci confrontabili differiscono dalla licenza rilevata nel repository.
   *Beneficio:* Acquirenti e riutilizzatori possono verificare automaticamente la compatibilità delle licenze; le incongruenze emergono per tempo.
4. **Documentare i limiti di frequenza (rate limit)** (priorità bassa). Indicare i limiti nella documentazione dell'API e inviare gli header standard RateLimit / Retry-After.
   *Perché:* Nessuna limitazione osservata con una richiesta ogni 2 s; non sono stati rilevati header di rate limit né limiti documentati.
   *Beneficio:* I client possono regolare automaticamente il ritmo delle richieste anziché procedere a tentativi, e nessuno viene bloccato inaspettatamente.
5. **Indicare una licenza aperta per i metadati del catalogo** (priorità bassa). Pubblicare una licenza aperta esplicita (ad es. CC0, CC BY 4.0 o la licenza aperta nazionale) per i metadati del catalogo.
   *Perché:* La nostra scheda del catalogo (consultata il 2026-12-10) riporta 'API data open; per project'; il testo della licenza dei metadati non è stato verificato.
   *Beneficio:* Altri soggetti possono legittimamente copiare, federare e ripubblicare i dati del catalogo.

Tutte le evidenze (date, fonti, la richiesta effettuata e la risposta ricevuta) sono pubbliche: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-it-developers-italia. Dati: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Metodo: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Saremo lieti di offrire il nostro supporto, se utile: possiamo condividere il nostro codice di raccolta (EUPL-1.2), testare un nuovo export o feed prima della pubblicazione, oppure rivedere un modello di publiccode.yml. Se quanto abbiamo scritto contenesse errori o non fosse aggiornato, saremo grati di una segnalazione: provvederemo a correggerlo pubblicamente.

Grazie per aver pubblicato questo catalogo: rende già più facile trovare il software pubblico.

Cordiali saluti,
Il team di Open Source First, Centro Hermes per la Trasparenza e i Diritti Umani Digitali
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Qualora non si desideri ricevere ulteriori messaggi da parte nostra su questo progetto, è sufficiente rispondere "no further contact" (oppure "nessun ulteriore contatto"): ne prenderemo nota e non scriveremo più.*
