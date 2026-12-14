<!-- DRAFT - NOT SENT. Machine-drafted translation of fr-sill.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Brouillon de prise de contact : SILL - Socle interministériel de logiciels libres
> Brouillon traduit automatiquement, à faire relire par un locuteur natif. / Machine-drafted, needs native review.

| | |
|---|---|
| Statut | brouillon, non envoyé |
| Destinataire | DINUM (Pôle Open Source et Communs Numériques) (organisation) |
| Page de contact publique | https://code.gouv.fr/fr/contact/ |
| Catalogue | https://code.gouv.fr/sill/ |
| Fiche d'audit | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-fr-sill |
| Langue | fr (brouillon traduit automatiquement, à faire relire par un locuteur natif) |
| Date de l'audit | 2026-12-13 |

**Objet :** SILL - Socle interministériel de logiciels libres : quelques changements qui en faciliteraient la réutilisation et la mise à jour

Madame, Monsieur,

Nous sommes le Hermes Center for Transparency and Digital Human Rights (Centre Hermes pour la transparence et les droits humains numériques), une association italienne à but non lucratif. Nous menons *Open Source First* (https://hermescenter.github.io/opensource1st/), un projet de recherche ouvert sur la manière dont les administrations publiques en Europe évaluent et réutilisent les logiciels libres et open source. Dans ce cadre, nous recensons les catalogues et les forges où les organismes publics publient des logiciels destinés à être réutilisés, afin que les administrations, l'EU Open Source Solutions Catalogue et les chercheurs puissent les trouver.

Le 2026-12-13, nous avons lu 672 entrées (catalogue : https://code.gouv.fr/sill/). Nous avons ensuite vérifié, au moyen de requêtes automatisées courtoises (en lecture seule, espacées d'au moins 5 secondes), dans quelle mesure il est facile de copier ce catalogue de manière automatisée et de maintenir cette copie à jour. Voici nos observations :

- Ce qui fonctionne bien : fichier JSON public sill.json (catalogue complet, entrées déréférencées comprises), sans clé.
- Ce qui fonctionne bien : l'ensemble du catalogue se télécharge en un seul fichier JSON.
- 100 % des entrées portent une date de dernière mise à jour ; aucun flux de modifications ni filtre updated-since trouvé.
- JSON propre, avec des données externes de type schema.org et des identifiants Wikidata/Comptoir ; ni publiccode.yml, ni DCAT-AP/ADMS-AP, ni DOAP.
- Licence déclarée pour 100 % des 672 entrées ; 40 % des valeurs déclarées sont des identifiants/expressions SPDX valides (9 utilisent des identifiants SPDX obsolètes) ; 17 des 135 entrées comparables diffèrent de la licence détectée dans le dépôt.

Le score global est de 65/100 sur les 17 de nos 18 critères qui s'appliquent ici. Il ne s'agit pas d'un classement de la valeur de votre travail ni des logiciels que vous publiez : ce score décrit seulement la facilité avec laquelle des machines peuvent réutiliser les données aujourd'hui, et de nombreuses lacunes peuvent être comblées rapidement.

Nos suggestions, par ordre de priorité :

1. **Ajouter un flux de modifications ou un filtre updated-since** (priorité moyenne). Proposez un flux de modifications Atom/RSS ou JSON, ou un filtre `updated_since` sur l'API, et exposez une date de dernière modification pour chaque entrée.
   *Pourquoi :* 100 % des entrées portent une date de dernière mise à jour ; aucun flux de modifications ni filtre updated-since trouvé.
   *Bénéfice :* Les agrégateurs ne récupèrent que ce qui a changé et maintiennent leurs copies à jour avec une fraction des requêtes.
2. **Exposer un format de métadonnées standard** (priorité moyenne). Exposez chaque entrée au format publiccode.yml (et le catalogue en DCAT-AP / ADMS-AP ou schema.org SoftwareSourceCode), en complément de votre propre format.
   *Pourquoi :* JSON propre, avec des données externes de type schema.org et des identifiants Wikidata/Comptoir ; ni publiccode.yml, ni DCAT-AP/ADMS-AP, ni DOAP.
   *Bénéfice :* L'EU OSS Catalogue et les autres catalogues nationaux peuvent moissonner vos entrées sans analyseurs développés sur mesure.
3. **Déclarer les licences sous forme d'identifiants SPDX, cohérents avec le code** (priorité moyenne). Enregistrez chaque licence sous forme d'identifiant ou d'expression SPDX et vérifiez-la par rapport au fichier LICENSE du dépôt.
   *Pourquoi :* Licence déclarée pour 100 % des 672 entrées ; 40 % des valeurs déclarées sont des identifiants/expressions SPDX valides (9 utilisent des identifiants SPDX obsolètes) ; 17 des 135 entrées comparables diffèrent de la licence détectée dans le dépôt.
   *Bénéfice :* Les acheteurs et les réutilisateurs peuvent vérifier automatiquement la compatibilité des licences ; les incohérences sont détectées tôt.
4. **Vérifier les liens vers les dépôts et corriger ceux qui sont morts ou privés** (priorité moyenne). Effectuez une vérification périodique des URL de dépôts ; corrigez les liens déplacés, signalez les projets archivés et supprimez ou signalez les dépôts privés ou disparus.
   *Pourquoi :* 84 % des 672 entrées renvoient à un dépôt ; sur 513 dépôts distincts vérifiés, 84 % sont accessibles publiquement (52 disparus (introuvables ou sans DNS), 30 illisibles en tant que dépôt git par quelque voie que ce soit (URL non git, TLS, délai dépassé ou connexion refusée)) ; 11 archivés ; 43 pas encore vérifiés. 38 renvoient vers une page d'organisation au lieu d'un dépôt.
   *Bénéfice :* Les utilisateurs et les acheteurs publics peuvent toujours examiner le code ; les liens cassés nuisent à la confiance dans le catalogue.
5. **Se fédérer avec l'EU OSS Catalogue** (priorité moyenne). Enregistrez le catalogue (ou son flux publiccode.yml) comme source de l'EU Open Source Solutions Catalogue.
   *Pourquoi :* Ne figure pas parmi les catalogues sources de l'EU OSS Catalogue (facette du 2026-12-12) ; 2 % de ses entrées figurent également dans un catalogue fédéré.
   *Bénéfice :* Vos entrées atteignent les administrations de toute l'UE sans travail supplémentaire.

L'ensemble des éléments probants (dates, sources, la requête que nous avons effectuée et la réponse obtenue) est public : https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-fr-sill. Données : https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Méthode : https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Nous serions heureux de vous aider si cela vous est utile : nous pouvons partager notre code de moissonnage (AGPL-3.0), tester un nouvel export ou un nouveau flux avant sa publication, ou relire un modèle de publiccode.yml. Si un élément de ce message est inexact ou obsolète, faites-le-nous savoir et nous le corrigerons publiquement.

Nous vous remercions de publier ce catalogue : il facilite déjà la découverte de logiciels publics.

Veuillez agréer, Madame, Monsieur, l'expression de nos salutations distinguées.
L'équipe Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Si vous préférez ne plus recevoir de messages de notre part concernant ce projet, répondez « no further contact » (« ne plus me contacter ») : nous en prendrons note et ne vous écrirons plus.*
