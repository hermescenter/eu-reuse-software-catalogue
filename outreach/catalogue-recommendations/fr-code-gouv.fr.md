<!-- DRAFT - NOT SENT. Machine-drafted translation of fr-code-gouv.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Brouillon de prise de contact : code.gouv.fr - dépôts de code source du secteur public
> Brouillon traduit automatiquement, à faire relire par un locuteur natif. / Machine-drafted, needs native review.

| | |
|---|---|
| Statut | brouillon, non envoyé |
| Destinataire | DINUM (Pôle Open Source et Communs Numériques) (organisation) |
| Page de contact publique | https://code.gouv.fr/fr/contact/ |
| Catalogue | https://code.gouv.fr/sources/ |
| Fiche d'audit | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-fr-code-gouv |
| Langue | fr (brouillon traduit automatiquement, à faire relire par un locuteur natif) |
| Date de l'audit | 2026-12-13 |

**Objet :** code.gouv.fr - dépôts de code source du secteur public : quelques changements qui en faciliteraient la réutilisation et la mise à jour

Madame, Monsieur,

Nous sommes le Hermes Center for Transparency and Digital Human Rights (Centre Hermes pour la transparence et les droits humains numériques), une association italienne à but non lucratif. Nous menons *Open Source First* (https://hermescenter.github.io/opensource1st/), un projet de recherche ouvert sur la manière dont les administrations publiques en Europe évaluent et réutilisent les logiciels libres et open source. Dans ce cadre, nous recensons les catalogues et les forges où les organismes publics publient des logiciels destinés à être réutilisés, afin que les administrations, l'EU Open Source Solutions Catalogue et les chercheurs puissent les trouver.

Le 2026-12-13, nous avons lu 17,851 entrées (catalogue agrégé : https://code.gouv.fr/sources/). Nous avons ensuite vérifié, au moyen de requêtes automatisées courtoises (en lecture seule, espacées d'au moins 5 secondes), dans quelle mesure il est facile de copier ce catalogue agrégé de manière automatisée et de maintenir cette copie à jour. Voici nos observations :

- Ce qui fonctionne bien : export complet de 17,851 dépôts dans un seul fichier JSON.
- Clés JSON compactes propres (fn, o, n, li, l, d, u, p, f?, t?, c?, p?) ; aucun champ publiccode.yml, DOAP ou schema.org.
- Licence déclarée pour 32 % des 17,851 entrées ; 84 % des valeurs déclarées sont des identifiants/expressions SPDX valides (2367 utilisent des identifiants SPDX obsolètes) ; 10 des 2109 entrées comparables diffèrent de la licence détectée dans le dépôt.
- Exports statiques de données ouvertes (repositories.json, organizations/json/all.json), sans API de requête ; certaines clés sont des lettres uniques non documentées, avec des indicateurs tels que 'c?' et 'p?'.

Le score global est de 59/100 sur les 17 de nos 18 critères qui s'appliquent ici. Il ne s'agit pas d'un classement de la valeur de votre travail ni des logiciels que vous publiez : ce score décrit seulement la facilité avec laquelle des machines peuvent réutiliser les données aujourd'hui, et de nombreuses lacunes peuvent être comblées rapidement.

Nos suggestions, par ordre de priorité :

1. **Exposer un format de métadonnées standard** (priorité haute). Exposez chaque entrée au format publiccode.yml (et le catalogue en DCAT-AP / ADMS-AP ou schema.org SoftwareSourceCode), en complément de votre propre format.
   *Pourquoi :* Clés JSON compactes propres (fn, o, n, li, l, d, u, p, f?, t?, c?, p?) ; aucun champ publiccode.yml, DOAP ou schema.org.
   *Bénéfice :* L'EU OSS Catalogue et les autres catalogues nationaux peuvent moissonner vos entrées sans analyseurs développés sur mesure.
2. **Déclarer les licences sous forme d'identifiants SPDX, cohérents avec le code** (priorité haute). Enregistrez chaque licence sous forme d'identifiant ou d'expression SPDX et vérifiez-la par rapport au fichier LICENSE du dépôt.
   *Pourquoi :* Licence déclarée pour 32 % des 17,851 entrées ; 84 % des valeurs déclarées sont des identifiants/expressions SPDX valides (2367 utilisent des identifiants SPDX obsolètes) ; 10 des 2109 entrées comparables diffèrent de la licence détectée dans le dépôt.
   *Bénéfice :* Les acheteurs et les réutilisateurs peuvent vérifier automatiquement la compatibilité des licences ; les incohérences sont détectées tôt.
3. **Permettre l'accès en lecture à l'API sans clé** (priorité moyenne). Conservez les clés d'API pour l'accès en écriture ou les très gros volumes, mais permettez à chacun de lire les données publiques du catalogue sans inscription.
   *Pourquoi :* Exports statiques de données ouvertes (repositories.json, organizations/json/all.json), sans API de requête ; certaines clés sont des lettres uniques non documentées, avec des indicateurs tels que 'c?' et 'p?'.
   *Bénéfice :* Cela lève le principal obstacle à la réutilisation par d'autres administrations et à la fédération, sans aucune perte de contrôle sur les données.
4. **Ajouter un flux de modifications ou un filtre updated-since** (priorité moyenne). Proposez un flux de modifications Atom/RSS ou JSON, ou un filtre `updated_since` sur l'API, et exposez une date de dernière modification pour chaque entrée.
   *Pourquoi :* 100 % des entrées portent une date de dernière mise à jour ; aucun flux de modifications ni filtre updated-since trouvé.
   *Bénéfice :* Les agrégateurs ne récupèrent que ce qui a changé et maintiennent leurs copies à jour avec une fraction des requêtes.
5. **Vérifier les liens vers les dépôts et corriger ceux qui sont morts ou privés** (priorité moyenne). Effectuez une vérification périodique des URL de dépôts ; corrigez les liens déplacés, signalez les projets archivés et supprimez ou signalez les dépôts privés ou disparus.
   *Pourquoi :* 100 % des 17,851 entrées renvoient à un dépôt ; sur 14,264 dépôts distincts vérifiés, 92 % sont accessibles publiquement (934 disparus (introuvables ou sans DNS), 167 illisibles en tant que dépôt git par quelque voie que ce soit (URL non git, TLS, délai dépassé ou connexion refusée), 35 refusés uniquement depuis des adresses IP de centres de données) ; 505 archivés ; 3,583 pas encore vérifiés.
   *Bénéfice :* Les utilisateurs et les acheteurs publics peuvent toujours examiner le code ; les liens cassés nuisent à la confiance dans le catalogue.

L'ensemble des éléments probants (dates, sources, la requête que nous avons effectuée et la réponse obtenue) est public : https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-fr-code-gouv. Données : https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Méthode : https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Nous serions heureux de vous aider si cela vous est utile : nous pouvons partager notre code de moissonnage (AGPL-3.0), tester un nouvel export ou un nouveau flux avant sa publication, ou relire un modèle de publiccode.yml. Si un élément de ce message est inexact ou obsolète, faites-le-nous savoir et nous le corrigerons publiquement.

Nous vous remercions de publier ce catalogue agrégé : il facilite déjà la découverte de logiciels publics.

Veuillez agréer, Madame, Monsieur, l'expression de nos salutations distinguées.
L'équipe Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Si vous préférez ne plus recevoir de messages de notre part concernant ce projet, répondez « no further contact » (« ne plus me contacter ») : nous en prendrons note et ne vous écrirons plus.*
