# Carrefour Planner — Auchy-les-Mines

Chaque mardi, récupérer les remises immédiates du Drive Carrefour d’Auchy-les-Mines. L’utilisateur veut enregistrer ses recettes, choisir ses repas et obtenir en quelques clics une liste qui privilégie les promotions pertinentes. Les prix sont informatifs. Un ingrédient ordinaire doit rester dans la liste même sans offre.

Document commun au PC et à GitHub, mis à jour le 1er janvier 2027. Les essais locaux ne certifient pas le déploiement sur [GitHub Pages](https://chdoudou.github.io/carrefour-planner/).

## Étape 57 — Catalogue fictif et parcours Chromium, 1er janvier 2027

Le workflow ajoute une troisième tâche pour Chromium et prépare 2 006 cartes fictives dans un dossier temporaire pour les tests Python. Le générateur de `test_direct.py` ne remplace aucune capture du PC. Les simulations de collecte, de reprise et de publication du mardi utilisent des services simulés. Les deux tests sur archives historiques et la vérification du contrat SQL nécessitent toujours les fichiers locaux.

Les quatre scénarios de `tests/interface.cjs` couvrent les cinq onglets à 360 et 1 440 px, le chargement partiel du catalogue et deux navigateurs partageant un état familial simulé. Le mobile ajoute du lait hors ligne pendant que le second appareil ajoute du pain. Après une erreur serveur et un rechargement, les deux appareils doivent retrouver les deux articles sans doublon. Le navigateur intercepte les requêtes. La préparation sur GitHub télécharge Playwright, Chromium et Tailwind 3.4.17, dont le test vérifie l’empreinte.

Avant publication, les 30 tests Node, les quatre scénarios Chromium et les 30 tests Python avec captures ont réussi sous Windows. Dans une copie sans données privées, le bloc Python du workflow a réussi 27 tests et en a ignoré trois. La syntaxe YAML a été vérifiée. Le premier passage de cette version sur Ubuntu reste à confirmer. Ces essais ne couvrent ni la synchronisation Supabase réelle ni le démarrage hors ligne via le service worker.

## Étape 56 — Tests automatiques, 1er janvier 2027

Le workflow [Tests Python et JavaScript](.github/workflows/tests.yml) est prévu pour les push, les pull requests et les lancements manuels. Deux tâches indépendantes utilisent les machines Ubuntu standard de GitHub, avec Node.js 24 et Python 3.13 dans un environnement virtuel. Le résumé Python indique les tests ignorés et leur motif. Les services sont simulés. Aucun secret de production, navigateur ou lancement de la tâche Windows n’est nécessaire. Un échec est visible dans Actions et ne bloque pas à lui seul GitHub Pages.

Avant publication, le YAML a été analysé localement et les 30 tests JavaScript ont réussi sous Node.js 26. Dans une copie Windows sans captures ni contrat SQL, le bloc Python du workflow a réussi 20 tests et en a signalé 10 comme ignorés. Une erreur volontaire dans la copie a renvoyé le code 1. Une installation neuve des dépendances avait également réussi sur un clone Windows du commit `cecd818`. Les deux tâches ont réussi lors de la [première exécution sur Ubuntu](https://github.com/ChDoudou/carrefour-planner/actions/runs/53058406617).

## Étape 55 — Préparation des scripts Python pour GitHub, 31 décembre 2026

La liste d’exceptions de `.gitignore` autorise 16 scripts Python à la racine. Le moteur et ses règles, la collecte, la synchronisation, les contrôles et les tests peuvent ainsi être sauvegardés ensemble. Le fichier `tester_moteur.cjs` sert à comparer les résultats Python et JavaScript. Le traitement réel du mardi reste sur le PC. Récupérer le dépôt ne recrée ni la tâche Windows ni ses paramètres privés.

Vérifications avant publication avec Python 3.13.14 et Node.js sur le PC. Les 16 scripts compilent. Les 30 tests Python et les 30 tests Node ont réussi. Une copie temporaire des sources sans captures ni contrat SQL a exécuté 20 tests Python avec succès et en a ignoré 10 explicitement. Cet essai utilisait les bibliothèques installées sur le PC. Il reste à vérifier une installation neuve dans le cloud. Les contrôles statiques des fichiers proposés n’ont pas détecté de secret en clair.

## Étape 54 — Pâtes à dérouler et saucisses, 31 décembre 2026

La recherche de promotions reconnaît « rouleau » et « rouleaux de » devant les pâtes feuilletées, brisées et à pizza. Elle conserve les précisions comme « pure beurre » et distingue ces pâtes des pâtes alimentaires. Une recherche de saucisse ordinaire exclut les versions sèches, séchées et apéro. Une demande explicite comme « saucisses sèches » peut toujours trouver le produit. Ces règles concernent les promotions, sans réécriture des recettes ni modification des catégories alimentaires du planning.

Les règles sont alignées dans `moteur_local.js` et dans le moteur Python local utilisé le mardi. Avant publication, les 30 tests Node et les quatre tests Python ont réussi, dont la comparaison de 457 requêtes et le contrôle de 129 références historiques. Avec Supabase simulé, les 38 contrôles Chromium ont réussi à 360 et 1 440 px. Un essai complémentaire sur ces deux formats a confirmé la présence de la pâte feuilletée et de la Montbéliard dans le brouillon et les courses, sans saucisse sèche. La collecte réelle n’a pas été relancée.

## Étape 53 — Choix d’un produit dans une recette, 31 décembre 2026

Dans le brouillon, « Garder ce produit » mémorise la première offre. La flèche de changement mémorise aussi le produit choisi. Enregistrer la recette conserve le champ facultatif `promoLibelle` dans les ingrédients JSON. Modifier la quantité conserve ce choix. Renommer l’ingrédient ou sélectionner « Retour au choix automatique » le réinitialise.

Le moteur recherche le libellé complet parmi les offres compatibles, en ignorant les écarts de casse et d’espacement. Le prix et la remise viennent du catalogue courant. Si le produit disparaît, la recette le signale et les courses gardent le nom et la quantité sans promotion. Le choix reste mémorisé pour un éventuel retour. Sans EAN en base, deux produits de libellé identique restent indiscernables et un libellé modifié peut empêcher la reconnaissance.

Avant publication, les 18 tests Node ont réussi, dont cinq dans `tests/choix-promo.test.js`. Les 38 contrôles Chromium sur 360 et 1 440 px ont réussi avec Supabase simulé. Sur les deux formats, après enregistrement simulé et retrait de la Morteau, les quatre saucisses restent dans la liste sans substitution par la Montbéliard. Le retour au mode automatique fonctionne. La persistance entre appareils reste à vérifier.

## Étape 52 — Chargement du catalogue, 31 décembre 2026

L’audit SQL a reproduit 234 identifiants en double entre les deux anciennes pages triées par rayon. Avec un tri par rayon puis par identifiant, trois lectures ont restitué les 2 006 identifiants distincts. Ces mesures concernent les requêtes SQL de l’audit.

Dans `index.html`, le site demande désormais jusqu’à 1 000 offres par page, sans limite globale fixe. Il avance du nombre de lignes reçues et vérifie le total annoncé par Supabase à chaque page. En cas d’erreur, de doublon ou de total incohérent, les offres reçues restent consultables sans doublon. Une alerte commune aux cinq onglets propose de recharger la page. Deux versions successives du catalogue de même taille peuvent encore se mélanger si le remplacement intervient entre deux lectures.

Tests locaux sur Supabase simulé avant publication. Les 12 scénarios de `tests/catalogue.test.js` et le test des ingrédients ont réussi avec `node --test tests/*.test.js`. Les 38 contrôles Chromium de `web/controle51.cjs` ont réussi à 360 et 1 440 px avec 1 973 offres. Une panne simulée de la deuxième page a laissé 1 000 offres accessibles, avec l’alerte dans les cinq onglets, les recettes et le planning disponibles sur les deux formats. Le nombre d’offres distinctes chargé par le site connecté reste à confirmer après publication.

## Contrôle GitHub de la documentation — 31 décembre 2026

Codex suit `AGENTS.md` pour actualiser ce document après les changements fonctionnels. À chaque push ou pull request, le workflow [Suivi de la documentation](.github/workflows/etat-projet.yml) compare les fichiers du site et `Etat_projet.md` sur l’ensemble des changements. Il exclut les tests et le dossier `.github`. Un oubli produit un avertissement dans GitHub Actions et son résumé, sans bloquer la publication. Le contrôle ne réécrit aucun fichier et ne juge pas la pertinence du texte.

Sept essais locaux du script sur l’historique Git ont réussi avant publication. Les simulations de push et de pull request ont signalé un changement du site sans documentation et accepté les changements accompagnés. Les trois autres cas couvraient le document seul, les consignes seules et la création d’une branche au niveau de `main`.

## Synchronisation des promotions

Le 31 décembre 2026, la tâche Windows `SyncPromosCarrefourAuchy` a démarré à 6 h 18 et renvoyé le code 0. Le remplacement a été enregistré à 6 h 23, heure de Paris. Supabase contenait 2 006 offres sous sept libellés de rayon, avec une fin de cycle estimée au 4 janvier 2027. Ce contrôle ne confirme pas le passage du 29 décembre.

1. Le Planificateur Windows lance `sync_promos.py` depuis `D:\carrefour-planner` le mardi à 7 h 30, heure de Paris. Python 3.13.14 du Microsoft Store est désigné par son chemin complet avec `-B -X utf8`. L’ancien appel par le simple nom `python` a échoué avec le code `0x80070002`.
2. À la dernière vérification, la tâche était activée en mode réel. Elle nécessite une session ouverte et une alimentation secteur, ne réveille pas le PC et prévoit un rattrapage si le démarrage a été manqué. Le lancement par le Planificateur a été testé en simulation. La première synchronisation réelle a été effectuée séparément.
3. `extraction_directe.py` lit les cartes et vérifie le Drive. `sync_promos.py` regroupe par EAN, applique les exclusions et utilise `moteur_local.py`. La tolérance de collecte est de trois produits. Une baisse supérieure à 30 % par rapport au catalogue en base bloque le remplacement.
4. La fonction SQL `remplacer_promos_semaine` archive et remplace le catalogue en une transaction. Elle reçoit six champs texte, dont une date ISO. L’EAN sert au dédoublonnage local. Un prix incertain devient « Prix non communiqué ». La fin de cycle au lundi reste indicative.

La collecte cible les remises immédiates des neuf rayons alimentaires d’Auchy-les-Mines. Elle exclut l’alcool, le non-alimentaire, le cagnottage et les remises différées. Un prix manquant ne suffit pas à exclure une offre. Le catalogue est indépendant des déploiements GitHub Pages.

Ne pas doubler, modifier ou relancer la tâche sans accord explicite. Toute synchronisation manuelle ou écriture Supabase nécessite une autorisation. En cas de doute, vérifier la base en lecture seule avant une nouvelle tentative.

## Application et données familiales

Les cinq onglets sont Accueil, Promos, Recettes, Planning et Liste. Sur mobile, la navigation se trouve en bas et le formulaire de création de recette est replié par défaut.

- Supabase synchronise les recettes, le planning, les restes, les cadenas, les réglages, les articles libres, le placard, les promotions ajoutées et le panier. Le navigateur conserve une copie locale et les changements en attente. « Déjà en stock » reste temporaire.
- Les liens et durées des recettes importées sont transmis dans l’état familial sous `source:<id>`. Les anciennes données locales `carrefour_source_<id>` sont relues au démarrage.
- Les archives, favoris et corrections de catégories restent propres au compte sur ce navigateur. L’apparence et l’ordre des rayons restent sur l’appareil.

## Accueil

Après connexion, l’accueil affiche les repas du jour et du lendemain selon le planning hebdomadaire, les courses restantes et jusqu’à trois offres se terminant aujourd’hui ou dans les deux jours suivants. Une offre ouvre la recherche correspondante. Le dimanche, le lendemain correspond au lundi du planning actif. Le retour des courses hors connexion et le partage Keep restent prioritaires.

## Promotions et recettes

- **Catalogue** — Un compteur indique le nombre d’offres affichées sur le total filtré. « Afficher plus » ajoute jusqu’à 200 résultats. Changer de filtre réinitialise la limite.
- **Recherche et suggestions** — La recherche normalise les accents, les séparateurs et certains pluriels. Les suggestions combinent les ingrédients des recettes et les mots-clés du catalogue, avec le nombre d’offres ou « Hors promo ».
- **Recettes** — La saisie et l’import reconnaissent une quantité en début de ligne. On peut modifier un ingrédient sur place. Changer son nom réinitialise le choix de promotion.
- **Riz** — Pour « riz » seul, le moteur privilégie le riz nature et écarte notamment le riz cantonais et le riz au lait. Ce filtre ne s’applique pas aux demandes composées.
- **Remises** — La mention « sous condition » signale certaines offres liées au nombre d’articles achetés.
- Sans `promoLibelle`, les anciens ingrédients texte et les indices zéro restent automatiques. Un ancien indice positif seul est signalé comme « Ancien choix à vérifier » et reste sans promotion. L’indice -1 ignore les promotions. Le moteur n’optimise ni le coût du panier ni le nombre de paquets.
- Dans **Recettes**, les plats sont classés par pourcentage décroissant d’ingrédients associés à une promotion. À pourcentage égal, le plat qui compte le plus d’ingrédients en promotion arrive en premier. Le score « 3/4 en promo · 75 % » décrit la part des ingrédients concernés. Il ne garantit aucune économie.
- Le menu « Ajouter au planning » propose les créneaux libres. Les ingrédients en texte et les objets avec `nom`, `quantite` et `promoIndex` restent acceptés. La valeur -1 indique une absence de promotion. Un ingrédient sans offre, prix ou EAN garde son nom et sa quantité.
- Dans Recettes, ouvrir « Créer une recette », coller un lien HTTPS de Marmiton, Cuisine AZ, 750g ou Journal des Femmes et choisir « Importer la recette ». Le brouillon reste modifiable et les promotions sont recherchées avec le moteur du site. L’import préserve la saisie en cours. Le collage manuel reste disponible en cas d’échec.
- La fonction Supabase `import-recette` renvoie un brouillon sans écriture en base. L’enregistrement de la recette déclenche la sauvegarde.

## Reconnaissance des ingrédients

Le générateur et les cartes de recettes utilisent `ingredients.js`. Les correspondances portent sur le libellé complet normalisé. Les suggestions du moteur des promotions restent indicatives. Un ingrédient inconnu ou une fiche vide exclut la recette de l’objectif végétarien. Un bouillon de poulet exclut aussi cet objectif sans compter comme une portion de poulet.

Dans Recettes, « Modifier les catégories » permet de corriger un ingrédient pour toutes les fiches du compte sur ce navigateur. « Auto » retire la correction. « Confirmer la recette » valide la fiche courante lorsque toutes les lignes ont une catégorie. Une modification du titre, des noms d’ingrédients ou des catégories impose une nouvelle validation. Ces indications ne certifient ni la composition ni les allergènes.

Test du dictionnaire et des statuts avec `node --test tests/ingredients.test.js`.

## Planning familial

- **Générer ma semaine** — Sur une semaine vide, le site propose neuf plats à cuisiner (les cinq soirs de semaine et les deux repas du samedi et du dimanche) et cinq midis « Restes ». Les déjeuners de semaine déjà associés à une recette sont conservés.
- **Restes** — Ce choix est disponible sur les 14 créneaux. Il affiche uniquement « Restes », sans nom de plat, et n’ajoute aucun ingrédient aux courses. Les réglages permettent de désactiver les restes automatiques pour le lundi midi ou pour tous les midis de semaine.
- Le cadenas protège un créneau lors de la génération. La flèche remplace un plat déverrouillé. Réinitialiser la semaine efface le planning et les cadenas.

## Choix des repas

Le sélecteur recherche les noms et ingrédients dans toutes les recettes. Il présente 30 résultats à la fois, triés par part en promotion ou par nom. « Récentes » reprend les deux dernières semaines archivées, même si la préférence de variété est désactivée. Les favoris sont locaux au compte et au navigateur. Un choix manuel verrouille le repas. La préférence pour les favoris utilise ceux du compte sur l’appareil qui lance la génération.

## Planning — historique local et variété

Dans Planning, ouvrir « Historique des semaines », choisir une date dans la semaine à conserver et sélectionner « Archiver cette semaine » avant de générer le menu suivant. Le lundi identifie la semaine. Un remplacement nécessite confirmation. Les archives restent dans le stockage de ce navigateur, séparées par compte, sans synchronisation familiale. Effacer les données du site les supprime.

La génération et le remplacement de plats privilégient les recettes absentes des deux dernières semaines archivées, puis celles de la semaine la moins récente. À objectifs de variété comparables, les promotions départagent les recettes de même priorité si cette option est active. La préférence liée à l’historique est désactivable sur cet appareil.

## Variété des menus

Dans Planning → Réglages, six options activées par défaut permettent de limiter chaque viande ou féculent à deux repas, de viser un plat de poisson et un plat végétarien, de favoriser légèrement les favoris et d’espacer les plats similaires. La génération et le remplacement automatique prennent en compte les repas déjà retenus. Les restes sont ignorés. Les objectifs de variété peuvent primer sur l’historique et les promotions.

Les six réglages sont partagés en famille. Les favoris et l’historique utilisés lors de la génération dépendent du compte et du navigateur. Les catégories estimées peuvent être erronées, notamment pour les produits composés.

## Liste et placard

- **Mon placard permanent** — Dans Liste, saisir un ingrédient ou choisir « Au placard » sur une ligne issue du planning. Les ingrédients de même nom normalisé sont exclus des courses des repas et de la copie Keep, y compris les semaines suivantes. Les promotions et articles libres ajoutés à la main restent sur la liste.
- **À racheter** — Retire le produit du placard et rétablit les quantités prévues par les repas. Si aucun repas actif ne le demande, le site l’ajoute aux articles libres en évitant les doublons. « Retirer » supprime simplement la règle du placard, sans créer d’article libre.
- **Articles libres** — Saisir directement un article dans Liste, même sans recette ni promotion. Chaque article compte dans le total et conserve son texte sur une ligne dans la copie Keep. Le bouton « Retirer » permet de le supprimer.
- **Quantités** — La liste reconnaît les décimales et fractions simples, convertit les masses et les volumes compatibles et gère les pièces.
- **Liste de courses** — Les quantités compatibles sont additionnées pour un même ingrédient des repas si la promotion et le statut en stock concordent. Les quantités non reconnues restent séparées.

## Mode courses

- **Quantités.** Les recettes du planning additionnent les unités compatibles. Le regroupement couvre aussi les gousses, tranches, sachets, boîtes et paquets de même unité. Les articles libres restent du texte.
- **Parcours du magasin.** Les flèches dans les réglages classent les rayons de la liste. L’ordre reste sur l’appareil, y compris hors connexion.
- **Annuler.** La dernière action sur la liste peut être annulée avant rechargement. Les changements sur les autres articles sont conservés.
- **Écran allumé.** L’option utilise Screen Wake Lock pendant les courses. Sa disponibilité dépend du navigateur et des réglages d’énergie.

Tests Chromium sur données fictives à 375 px de large, avec et sans réseau. Vérifications réussies pour 200 g + 300 g et 200 g + 0,3 kg, la séparation des volumes et masses, le classement des rayons, l’annulation de coches et la restauration après fin des courses hors connexion. Activation et libération de l’écran testées avec une simulation.

À vérifier sur téléphone réel après déploiement, notamment la veille et la synchronisation familiale après annulation.

## Courses hors connexion

- Sur chaque téléphone, ouvrir l’application en ligne et attendre « Synchronisé ». Le service worker `partage-sw.js` met en cache la vue autonome `courses-hors-ligne.html`. La liste du compte familial est enregistrée dans `localStorage` sous `carrefour_courses_v1`.
- Sans réseau, la liste reste accessible par rayon avec les quantités, les promotions enregistrées et la progression. On peut cocher, décocher, ajouter un article libre et terminer les courses, même après fermeture et réouverture. Les offres peuvent avoir expiré. L’import de recettes par URL nécessite une connexion.
- Les modifications restent dans `carrefour_attente` jusqu’à leur envoi au retour du réseau. Les changements sur des articles différents se cumulent. Pour un même article, la dernière modification reçue par le serveur prévaut.
- Si la session expire, les changements en attente sont réservés au même compte lors de la reconnexion. Une déconnexion volontaire efface les données locales après confirmation si des modifications restent à envoyer.

## Partage Android et copie vers Keep

- **Validé sur téléphone par l’utilisateur.** Depuis Keep, choisir Envoyer, puis Carrefour Planner. Le partage a fonctionné, les articles non cochés ont été importés et les articles cochés ignorés.
- L’utilisateur déclenche chaque envoi. Le site ajoute les articles libres sans remplacer la liste familiale, vérifie les doublons et propose des promotions. Aucun accès direct au compte Keep. La copie du site vers Keep reste disponible.
- **Copie vers Google Keep** — Une ligne par article à acheter, dans l’ordre des rayons, sans titre, ligne vide ni case `- [ ]`. La quantité demandée vient en premier lorsqu’elle est renseignée. Les produits en promotion gardent leur marque lorsqu’elle figure dans le libellé et portent le symbole 🏷️. Les prix et conditions de remise restent visibles sur le site, dont l’affichage est inchangé.

Si le presse-papiers échoue, le site propose une copie manuelle du même texte.

## Apparence

Le bouton en forme de cercle mi-plein ouvre le choix du thème sur la connexion, les cinq onglets et la page de secours. Le mode automatique suit les changements du système. Le choix clair ou sombre est propre au navigateur sur cet appareil. Les ressources partagées `theme.css` et `theme.js` font partie du cache hors connexion.

## Contrôle des nouvelles interfaces du 31 décembre

Chromium avec Playwright, mobile tactile émulé de 360 × 820 px et ordinateur de 1 440 × 820 px. Les 19 contrôles par format ont réussi sans exception JavaScript détectée. Les captures des cinq onglets ne montrent aucun débordement horizontal. Le test Node des ingrédients a également réussi.

- **Navigation et apparence** — ouverture des cinq onglets, passage au thème sombre et suivi des changements clair/sombre du système.
- **Promotions** — sélection d’un rayon, retour à tous les rayons et recherche de Montbéliard.
- **Recettes** — favori et filtre, ouverture des catégories, changement de promotion en édition puis annulation, suggestion et collage de deux lignes. Une URL non autorisée est refusée. Une URL Marmiton avec réponse simulée ouvre un brouillon que l’on peut effacer.
- **Planning** — recherche par ingrédient, choix du plat, archivage et génération avec répétition autorisée. Le planning obtenu contient 14 créneaux. Le jeu d’essai à une recette ne permet pas de juger la diversité des menus.
- **Courses** — déplacement d’un rayon et réinitialisation, copie dans un presse-papiers simulé, ajout d’un article libre puis annulation.

Le script local `web/controle51.cjs` reprend la capture de 1 973 promotions de l’étape 37. Ses dates sont anciennes. Les offres proches de leur échéance restent à tester avec des dates adaptées. Supabase et l’import sont simulés, sans écriture distante. Ce contrôle ne couvre pas Google, la synchronisation réelle entre appareils, la veille sur téléphone ni le cache hors connexion après la mise à jour.

## Vérifications antérieures dans Chromium

- La page d’accueil affiche le bouton Google. Tailwind et le client Supabase se chargent. Le service de configuration Supabase répond et indique que Google est activé. Aucune connexion à un compte réel n’a été effectuée.
- Après chargement en ligne puis coupure simulée du réseau, le navigateur ouvre la page « Mode courses ». Sans liste préparée, elle invite à se reconnecter.
- Sur la page de secours ouverte directement avec une liste fictive, l’ajout de « Lait » et sa coche persistent après rechargement. Après confirmation de « Terminer les courses », l’article reste absent au rechargement suivant.

## Vérifications complémentaires proposées

1. [ ] **Tester la reprise sur deux téléphones.** Avec deux comptes de test autorisés, ouvrir la même liste. Sur A en mode avion, ajouter « Lait », cocher un article et rouvrir l’application. Sur B en ligne, ajouter « Pain ». Reconnecter A et vérifier sur les deux appareils que les deux ajouts et la coche sont conservés sans doublon.
2. [ ] **Vérifier la fin des courses et les changements de compte.** Terminer hors ligne, reconnecter et contrôler que le planning et le placard restent intacts. Vérifier qu’un autre compte ne récupère pas les changements en attente du premier.
3. [ ] **Retester le partage Android avec doublons.** Depuis Keep, partager une liste à cocher avec doublons et articles déjà cochés, puis vérifier le bilan des ajouts et des lignes ignorées. Rouvrir l’application et vérifier que le partage ne s’importe pas une seconde fois.
4. [ ] **Vérifier le parcours recette → planning → courses.** Importer une URL, corriger un ingrédient, enregistrer, verrouiller le repas et régénérer la semaine. Contrôler le créneau et la liste obtenue.
5. [x] **Catalogue vérifié après publication de l’étape 52.** La fonction publiée au commit `3e384bf` a chargé 2 006 identifiants distincts pour 2 006 offres en base.
6. [ ] Vérifier le collage vers Keep, la veille sur téléphone, la diversité des menus avec plusieurs recettes et la sélection des offres proches de leur échéance.

## Fonctionnalités présentes dans le code

| Domaine | Fonctionnalités | Repère Git |
| --- | --- | --- |
| Promotions | Recherche par produit, filtre par rayon et classement des recettes selon la part d’ingrédients en promotion | `e918c77` |
| Recettes | Import par URL dans un brouillon modifiable | `3a3110c` |
| Planning | Génération de la semaine, verrouillage des repas et gestion des restes | `41e4d39` |
| Courses | Placard permanent, articles libres, panier partagé et fin des courses | `e5e1f65`, `e961342` |
| Famille | Connexion Google, contrôle d’accès et synchronisation via Supabase | `82b341b`, `747bf78` |
| Android | Installation de l’application et réception de listes partagées depuis Google Keep | `28d86f3` |
| Hors connexion | Copie locale de la liste et mise en attente des changements | `2c30c98` |
| Courses | Parcours en magasin et annulation | `197d221` |
| Historique | Archivage des semaines | `1b84c47` |
| Accueil | Menus, courses et échéances | `21afd8b` |
| Planning | Recherche et six préférences | `b9e5915` |
| Ingrédients | Catégories et corrections | `3024dc3` |
| Apparence | Navigation et thèmes | `bf649f1` |

Le [déploiement de l’étape 49](https://github.com/ChDoudou/carrefour-planner/actions/runs/52061950050) a été vérifié sur GitHub Pages au commit `2c30c98`. Les essais à quatre onglets concernent les versions antérieures à l’ajout de l’accueil.

## Repères pour reprendre le développement

Depuis la racine du dépôt, lancer `python3 -m http.server 8000 --bind 127.0.0.1`. Aucun build requis.

- `index.html` contient l’interface et la synchronisation. Les appels Supabase à vérifier sont `acces_familial`, `synchroniser_famille` et `import-recette`. Leur implémentation serveur est absente du dépôt.
- `moteur_local.js` assure la recherche locale des promotions.
- `manifest.webmanifest` déclare le partage Android. `partage-sw.js` gère sa réception et la page de secours.
- `courses-hors-ligne.html` relit la copie locale et les modifications en attente. Le mode hors ligne couvre les courses uniquement.

### Tests Python sur un nouveau poste ou dans le cloud

Utiliser Python 3.13 et Node.js. Dans un environnement virtuel dédié et activé, lancer depuis la racine du dépôt les commandes suivantes. Aucun navigateur, compte familial ou accès de production n’est nécessaire pour ces tests.

```sh
python -m pip install -r requirements.txt
python -B -X utf8 -m unittest -v test_classification_locale test_lentille_saucisse test_direct test_mardi test_sync_promos
node --test tests/*.test.js
```

Le chemin historique Gemini est simulé en test. Sa dépendance facultative est exclue de l’installation courante. Les tests qui nécessitent les captures privées ou `remplacer_promos_semaine.sql` indiquent leur absence. Les analyses historiques de classification utilisant `verifier_matching.cjs` et les simulations sur capture restent locales.

### Ressources réservées au PC

Consulter `AGENTS.md` dans les deux environnements. Les captures, prototypes de `web/`, journaux, paramètres privés et fichiers de travail locaux restent hors Git. Éviter la découverte automatique des tests sur le PC, car `test_site.py` vise Netlify. Isoler les écritures de test de la production.

- Garder les règles de `moteur_local.py` et `moteur_local.js` cohérentes. Exécuter directement le premier régénère une partie du second. Comparer les moteurs avec `python -B -X utf8 test_lentille_saucisse.py`.
- Tester les services simulés avec `python -B -X utf8 -m unittest test_mardi test_direct test_sync_promos`. Pour simuler la collecte sur capture uniquement, utiliser `python -B -X utf8 sync_promos.py --dry-run`. Sans argument, le traitement est réel.
- Le test historique `web/etape37/test_local.py` utilise la capture du 24 décembre et attend encore les anciennes cases de copie. Le contrôle des cinq onglets utilise `web/controle51.cjs` avec Playwright et les ressources locales. Les 1 973 offres de test ne représentent pas le catalogue courant.
