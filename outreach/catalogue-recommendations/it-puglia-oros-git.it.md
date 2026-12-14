<!-- DRAFT - NOT SENT. Machine-drafted translation of it-puglia-oros-git.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Bozza di contatto: Regione Puglia GitLab (oros-git)
> Bozza tradotta automaticamente, da far rivedere a un madrelingua. / Machine-drafted, needs native review.

| | |
|---|---|
| Stato | bozza, non inviata |
| Destinatario | Regione Puglia / InnovaPuglia (organizzazione) |
| Pagina di contatto pubblica | https://www.regione.puglia.it |
| Catalogo | https://oros-git.regione.puglia.it |
| Voce dell'audit | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-it-puglia-oros-git |
| Lingua | it (bozza tradotta automaticamente, da far rivedere a un madrelingua) |
| Data dell'audit | 2026-12-13 |

**Oggetto:** Regione Puglia GitLab (oros-git): alcune modifiche che ne faciliterebbero il riuso e l'aggiornamento

Buongiorno,

siamo il Centro Hermes per la Trasparenza e i Diritti Umani Digitali, un'associazione italiana senza scopo di lucro. Curiamo *Open Source First* (https://hermescenter.github.io/opensource1st/), un progetto di ricerca aperto su come le pubbliche amministrazioni europee valutano e riutilizzano il software open source. Nell'ambito del progetto mappiamo i cataloghi e le forge in cui gli enti pubblici pubblicano software per il riuso, affinché le amministrazioni, l'EU Open Source Solutions Catalogue e i ricercatori possano trovarlo.

In data 2026-12-13 abbiamo letto i 23 progetti pubblici restituiti dall'API GitLab anonima (forge di codice pubblica: https://oros-git.regione.puglia.it). Abbiamo poi verificato, con richieste automatizzate rispettose (in sola lettura, ad almeno 5 secondi di distanza l'una dall'altra), quanto sia agevole copiare automaticamente questa forge di codice pubblica e mantenerne una copia aggiornata. Ecco cosa abbiamo osservato:

- Punto di forza: API GitLab v4 anonima (documentata dal software della forge); letta integralmente il 2026-12-13.
- Punto di forza: il 100 % delle 23 voci rimanda a un repository; dei 23 repository distinti verificati, il 100 % è raggiungibile pubblicamente.
- Il 4 % delle voci è riconducibile alla tassonomia condivisa (categorie publiccode.yml o un vocabolario mappato); lo 0 % reca una categoria o un tag.
- Nessuna limitazione osservata con una richiesta ogni 5 s, ma nessun header di rate limit né limiti dell'istanza documentati.
- Nessun export; per l'elenco completo dei progetti occorre l'API paginata.

Complessivamente ottiene 71/100 sui 14 dei nostri 18 criteri che risultano applicabili. Non si tratta di una valutazione del valore del lavoro svolto o del software pubblicato: descrive soltanto quanto facilmente, oggi, le macchine possano riutilizzare i dati, e molte lacune si possono colmare rapidamente.

I nostri suggerimenti, in ordine di priorità:

1. **Classificare le voci con un vocabolario condiviso** (priorità media). Aggiungere le categorie publiccode.yml (o un altro vocabolario condiviso) accanto alle categorie o ai tag propri.
   *Perché:* Il 4 % delle voci è riconducibile alla tassonomia condivisa (categorie publiccode.yml o un vocabolario mappato); lo 0 % reca una categoria o un tag.
   *Beneficio:* Le voci diventano confrontabili tra cataloghi e ricercabili per funzione nell'EU OSS Catalogue.
2. **Documentare i limiti di frequenza (rate limit)** (priorità bassa). Indicare i limiti nella documentazione dell'API e inviare gli header standard RateLimit / Retry-After.
   *Perché:* Nessuna limitazione osservata con una richiesta ogni 5 s, ma nessun header di rate limit né limiti dell'istanza documentati.
   *Beneficio:* I client possono regolare automaticamente il ritmo delle richieste anziché procedere a tentativi, e nessuno viene bloccato inaspettatamente.
3. **Pubblicare un export completo** (priorità bassa). Rendere disponibile un export completo (JSON, CSV o JSON-LD) a un URL stabile, rigenerato almeno quotidianamente, idealmente anche sul portale nazionale dei dati aperti.
   *Perché:* Nessun export; per l'elenco completo dei progetti occorre l'API paginata.
   *Beneficio:* Un solo download sostituisce migliaia di richieste: mirroring, archiviazione, analisi e federazione più semplici e minor carico sul catalogo.
4. **Federarsi con l'EU OSS Catalogue** (priorità bassa). Registrare il catalogo (o il suo feed publiccode.yml) come fonte dell'EU Open Source Solutions Catalogue.
   *Perché:* Non figura tra i cataloghi sorgente dell'EU OSS Catalogue (facet del 2026-12-12); il 52 % delle sue voci è presente anche in un catalogo federato.
   *Beneficio:* Le voci raggiungono le amministrazioni di tutta l'UE senza lavoro aggiuntivo.
5. **Aggiungere un'organizzazione responsabile in forma strutturata** (priorità bassa). Dotare ogni voce di un campo relativo all'organizzazione che ne cura la manutenzione, con un identificativo (registro nazionale delle organizzazioni, Wikidata o simili).
   *Perché:* Publisher = nome del gruppo di primo livello per il 100 % dei progetti; nessun identificativo dell'organizzazione.
   *Beneficio:* Chi riutilizza il software sa a chi rivolgersi, e i cataloghi possono essere collegati per organizzazione.

Tutte le evidenze (date, fonti, la richiesta effettuata e la risposta ricevuta) sono pubbliche: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-it-puglia-oros-git. Dati: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Metodo: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Saremo lieti di offrire il nostro supporto, se utile: possiamo condividere il nostro codice di raccolta (AGPL-3.0), testare un nuovo export o feed prima della pubblicazione, oppure rivedere un modello di publiccode.yml. Se quanto abbiamo scritto contenesse errori o non fosse aggiornato, saremo grati di una segnalazione: provvederemo a correggerlo pubblicamente.

Grazie per aver pubblicato questa forge di codice pubblica: rende già più facile trovare il software pubblico.

Cordiali saluti,
Il team di Open Source First, Centro Hermes per la Trasparenza e i Diritti Umani Digitali
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Qualora non si desideri ricevere ulteriori messaggi da parte nostra su questo progetto, è sufficiente rispondere "no further contact" (oppure "nessun ulteriore contatto"): ne prenderemo nota e non scriveremo più.*
