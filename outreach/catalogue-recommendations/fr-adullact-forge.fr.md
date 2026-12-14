<!-- DRAFT - NOT SENT. Machine-drafted translation of fr-adullact-forge.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Brouillon de prise de contact : Forge ADULLACT (gitlab.adullact.net)
> Brouillon traduit automatiquement, à faire relire par un locuteur natif. / Machine-drafted, needs native review.

| | |
|---|---|
| Statut | brouillon, non envoyé |
| Destinataire | ADULLACT (organisation) |
| Page de contact publique | https://adullact.org/contact |
| Catalogue | https://gitlab.adullact.net |
| Fiche d'audit | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-fr-adullact-forge |
| Langue | fr (brouillon traduit automatiquement, à faire relire par un locuteur natif) |
| Date de l'audit | 2026-12-13 |

**Objet :** Forge ADULLACT (gitlab.adullact.net) : quelques changements qui en faciliteraient la réutilisation et la mise à jour

Madame, Monsieur,

Nous sommes le Hermes Center for Transparency and Digital Human Rights (Centre Hermes pour la transparence et les droits humains numériques), une association italienne à but non lucratif. Nous menons *Open Source First* (https://hermescenter.github.io/opensource1st/), un projet de recherche ouvert sur la manière dont les administrations publiques en Europe évaluent et réutilisent les logiciels libres et open source. Dans ce cadre, nous recensons les catalogues et les forges où les organismes publics publient des logiciels destinés à être réutilisés, afin que les administrations, l'EU Open Source Solutions Catalogue et les chercheurs puissent les trouver.

Le 2026-12-13, nous avons lu les 390 projets publics renvoyés par l'API GitLab anonyme (forge de code publique : https://gitlab.adullact.net). Nous avons ensuite vérifié, au moyen de requêtes automatisées courtoises (en lecture seule, espacées d'au moins 5 secondes), dans quelle mesure il est facile de copier cette forge de code publique de manière automatisée et de maintenir cette copie à jour. Voici nos observations :

- Ce qui fonctionne bien : API GitLab v4 anonyme (documentée par le logiciel de forge) ; lue intégralement le 2026-12-13.
- Ce qui fonctionne bien : 100 % des 390 entrées renvoient à un dépôt ; sur 390 dépôts distincts vérifiés, 99 % sont accessibles publiquement (5 disparus (introuvables ou sans DNS)).
- Une licence est détectée par la forge pour 3 % des dépôts (11 sur 390 vérifiés).
- L'interface web sert une page anti-robot (Anubis) aux user-agents de navigateur ; l'API répond à un user-agent de robot simple, que notre moissonneur utilise donc.
- Ne figure pas parmi les catalogues sources de l'EU OSS Catalogue (facette du 2026-12-12) ; 0 % de ses entrées figurent également dans un catalogue fédéré.

Le score global est de 67/100 sur les 15 de nos 18 critères qui s'appliquent ici. Il ne s'agit pas d'un classement de la valeur de votre travail ni des logiciels que vous publiez : ce score décrit seulement la facilité avec laquelle des machines peuvent réutiliser les données aujourd'hui, et de nombreuses lacunes peuvent être comblées rapidement.

Nos suggestions, par ordre de priorité :

1. **Ajouter un fichier LICENSE reconnu à chaque dépôt** (priorité haute). Ajoutez un fichier LICENSE standard (licence SPDX) aux dépôts qui n'en ont pas, afin que la forge le détecte.
   *Pourquoi :* Une licence est détectée par la forge pour 3 % des dépôts (11 sur 390 vérifiés).
   *Bénéfice :* Un code sans licence détectable ne peut pas être réutilisé en toute sécurité par d'autres administrations.
2. **Laisser passer les robots identifiés et courtois** (priorité moyenne). Exemptez les chemins de l'API et des exports du défi anti-robot, ou autorisez les clients qui s'identifient, travaillent en lecture seule et espacent leurs requêtes ; conservez les défis pour les comportements abusifs.
   *Pourquoi :* L'interface web sert une page anti-robot (Anubis) aux user-agents de navigateur ; l'API répond à un user-agent de robot simple, que notre moissonneur utilise donc.
   *Bénéfice :* Les catalogues publics restent réutilisables par les outils d'autres administrations, par les chercheurs et par les services de fédération, qui fonctionnent généralement depuis des adresses IP de centres de données.
3. **Se fédérer avec l'EU OSS Catalogue** (priorité moyenne). Enregistrez le catalogue (ou son flux publiccode.yml) comme source de l'EU Open Source Solutions Catalogue.
   *Pourquoi :* Ne figure pas parmi les catalogues sources de l'EU OSS Catalogue (facette du 2026-12-12) ; 0 % de ses entrées figurent également dans un catalogue fédéré.
   *Bénéfice :* Vos entrées atteignent les administrations de toute l'UE sans travail supplémentaire.
4. **Classer les entrées avec un vocabulaire partagé** (priorité moyenne). Ajoutez les catégories publiccode.yml (ou un autre vocabulaire partagé) à côté de vos propres catégories ou étiquettes.
   *Pourquoi :* 4 % des entrées correspondent à la taxonomie partagée (catégories publiccode.yml ou vocabulaire mis en correspondance) ; 8 % portent une catégorie ou une étiquette quelconque.
   *Bénéfice :* Les entrées deviennent comparables d'un catalogue à l'autre et consultables par fonction dans l'EU OSS Catalogue.
5. **Publier un export complet en masse** (priorité basse). Fournissez un export complet (JSON, CSV ou JSON-LD) à une URL stable, régénéré au moins une fois par jour, idéalement aussi sur le portail national de données ouvertes.
   *Pourquoi :* Aucun export ; la liste complète des projets nécessite l'API paginée.
   *Bénéfice :* Un seul téléchargement remplace des milliers de requêtes : mise en miroir, archivage, analyse et fédération facilités, et charge réduite sur le catalogue.

L'ensemble des éléments probants (dates, sources, la requête que nous avons effectuée et la réponse obtenue) est public : https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-fr-adullact-forge. Données : https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Méthode : https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Nous serions heureux de vous aider si cela vous est utile : nous pouvons partager notre code de moissonnage (AGPL-3.0), tester un nouvel export ou un nouveau flux avant sa publication, ou relire un modèle de publiccode.yml. Si un élément de ce message est inexact ou obsolète, faites-le-nous savoir et nous le corrigerons publiquement.

Nous vous remercions de publier cette forge de code publique : elle facilite déjà la découverte de logiciels publics.

Veuillez agréer, Madame, Monsieur, l'expression de nos salutations distinguées.
L'équipe Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Si vous préférez ne plus recevoir de messages de notre part concernant ce projet, répondez « no further contact » (« ne plus me contacter ») : nous en prendrons note et ne vous écrirons plus.*
