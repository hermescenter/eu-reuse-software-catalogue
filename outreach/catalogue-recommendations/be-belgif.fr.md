<!-- DRAFT - NOT SENT. Machine-drafted translation of be-belgif.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Brouillon de prise de contact : belgif sur GitHub
> Brouillon traduit automatiquement, à faire relire par un locuteur natif. / Machine-drafted, needs native review.

| | |
|---|---|
| Statut | brouillon, non envoyé |
| Destinataire | FPS BOSA (Belgian Interoperability Framework) (organisation) |
| Page de contact publique | https://www.belgif.be |
| Catalogue | https://github.com/belgif |
| Fiche d'audit | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-be-belgif |
| Langue | fr (brouillon traduit automatiquement, à faire relire par un locuteur natif) |
| Date de l'audit | 2026-12-13 |

**Objet :** belgif sur GitHub : quelques changements qui en faciliteraient la réutilisation et la mise à jour

Madame, Monsieur,

Nous sommes le Hermes Center for Transparency and Digital Human Rights (Centre Hermes pour la transparence et les droits humains numériques), une association italienne à but non lucratif. Nous menons *Open Source First* (https://hermescenter.github.io/opensource1st/), un projet de recherche ouvert sur la manière dont les administrations publiques en Europe évaluent et réutilisent les logiciels libres et open source. Dans ce cadre, nous recensons les catalogues et les forges où les organismes publics publient des logiciels destinés à être réutilisés, afin que les administrations, l'EU Open Source Solutions Catalogue et les chercheurs puissent les trouver.

Le 2026-12-13, nous avons lu les 41 dépôts publics de l'organisation via l'API GitHub (organisation GitHub : https://github.com/belgif). Nous avons ensuite vérifié, au moyen de requêtes automatisées courtoises (en lecture seule, espacées d'au moins 5 secondes), ce qui relève de l'organisation elle-même : si les dépôts comportent des métadonnées standard (publiccode.yml), des licences reconnaissables et des liens fonctionnels, et s'ils figurent dans un catalogue fédéré avec l'EU OSS Catalogue. La plateforme GitHub elle-même (API, limites) n'est pas évaluée. Voici nos observations :

- Ce qui fonctionne bien : 100 % des 41 entrées renvoient à un dépôt ; sur 41 dépôts distincts vérifiés, 100 % sont accessibles publiquement ; 1 archivé.
- La recherche de code GitHub n'a trouvé aucun publiccode.yml dans les 41 dépôts.
- Une licence est détectée par la forge pour 63 % des dépôts (26 sur 41 vérifiés).
- Ne figure pas parmi les catalogues sources de l'EU OSS Catalogue (facette du 2026-12-12) ; 0 % de ses entrées figurent également dans un catalogue fédéré.

Le score global est de 43/100 sur les 7 de nos 18 critères qui s'appliquent ici. Il ne s'agit pas d'un classement de la valeur de votre travail ni des logiciels que vous publiez : ce score décrit seulement la facilité avec laquelle des machines peuvent réutiliser les données aujourd'hui, et de nombreuses lacunes peuvent être comblées rapidement.

Nos suggestions, par ordre de priorité :

1. **Ajouter publiccode.yml aux dépôts réutilisables** (priorité haute). Ajoutez un fichier publiccode.yml à chaque dépôt destiné à être réutilisé (description, licence, mainteneur, catégories publiccode.yml, langues).
   *Pourquoi :* La recherche de code GitHub n'a trouvé aucun publiccode.yml dans les 41 dépôts.
   *Bénéfice :* Vos logiciels deviennent automatiquement découvrables dans les catalogues nationaux et dans l'EU OSS Catalogue.
2. **Ajouter un fichier LICENSE reconnu à chaque dépôt** (priorité moyenne). Ajoutez un fichier LICENSE standard (licence SPDX) aux dépôts qui n'en ont pas, afin que la forge le détecte.
   *Pourquoi :* Une licence est détectée par la forge pour 63 % des dépôts (26 sur 41 vérifiés).
   *Bénéfice :* Un code sans licence détectable ne peut pas être réutilisé en toute sécurité par d'autres administrations.
3. **Faire figurer vos dépôts dans un catalogue fédéré** (priorité moyenne). Référencez les dépôts réutilisables dans le catalogue national qui alimente l'EU OSS Catalogue (généralement en ajoutant publiccode.yml).
   *Pourquoi :* Ne figure pas parmi les catalogues sources de l'EU OSS Catalogue (facette du 2026-12-12) ; 0 % de ses entrées figurent également dans un catalogue fédéré.
   *Bénéfice :* Vos logiciels atteignent les administrations de toute l'UE sans travail supplémentaire.
4. **Ajouter un canal de contact ou de retour visible** (priorité basse). Indiquez un lien vers une page de contact, un outil de suivi des tickets ou une adresse fonctionnelle pour les questions et les corrections concernant les données du catalogue.
   *Pourquoi :* Aucune page de contact trouvée (aucun lien de contact sur la page d'accueil) ; solution de repli : https://github.com/belgif.
   *Bénéfice :* Les utilisateurs et les moissonneurs peuvent signaler des erreurs, ce qui garantit l'exactitude du catalogue.

L'ensemble des éléments probants (dates, sources, la requête que nous avons effectuée et la réponse obtenue) est public : https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-be-belgif. Données : https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Méthode : https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Nous serions heureux de vous aider si cela vous est utile : nous pouvons partager notre code de moissonnage (AGPL-3.0), tester un nouvel export ou un nouveau flux avant sa publication, ou relire un modèle de publiccode.yml. Si un élément de ce message est inexact ou obsolète, faites-le-nous savoir et nous le corrigerons publiquement.

Nous vous remercions de publier cette organisation GitHub : elle facilite déjà la découverte de logiciels publics.

Veuillez agréer, Madame, Monsieur, l'expression de nos salutations distinguées.
L'équipe Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Si vous préférez ne plus recevoir de messages de notre part concernant ce projet, répondez « no further contact » (« ne plus me contacter ») : nous en prendrons note et ne vous écrirons plus.*
