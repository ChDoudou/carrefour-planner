# Carrefour Planner — État du projet

Reconstitution provisoire à partir du dépôt au commit `2c30c98`. Les priorités ci-dessous sont proposées. À comparer avec le fichier original du PC avant de fusionner les deux listes.

## Accueil

Après connexion, l’accueil affiche les repas du jour et du lendemain selon le planning hebdomadaire, les courses restantes et jusqu’à trois offres se terminant aujourd’hui ou dans les deux jours suivants. Une offre ouvre la recherche correspondante. Le dimanche, le lendemain correspond au lundi du planning actif. Le retour des courses hors connexion et le partage Keep restent prioritaires.

## Planning — historique local et variété

Dans Planning, ouvrir « Historique des semaines », choisir une date dans la semaine à conserver et sélectionner « Archiver cette semaine » avant de générer le menu suivant. Le lundi identifie la semaine. Un remplacement nécessite confirmation. Les archives restent dans le stockage de ce navigateur, séparées par compte, sans synchronisation familiale. Effacer les données du site les supprime.

La génération et le remplacement de plats privilégient les recettes absentes des deux dernières semaines archivées, puis celles de la semaine la moins récente. Les promotions départagent les recettes de même priorité si cette option est active. La préférence de variété est désactivable sur cet appareil.

## Mode courses — changements locaux

- **Quantités.** Les recettes du planning additionnent les unités compatibles. Le regroupement couvre aussi les gousses, tranches, sachets, boîtes et paquets de même unité. Les articles libres restent du texte.
- **Parcours du magasin.** Les flèches dans les réglages classent les rayons de la liste. L’ordre reste sur l’appareil, y compris hors connexion.
- **Annuler.** La dernière action sur la liste peut être annulée avant rechargement. Les changements sur les autres articles sont conservés.
- **Écran allumé.** L’option utilise Screen Wake Lock pendant les courses. Sa disponibilité dépend du navigateur et des réglages d’énergie.

Tests Chromium sur données fictives à 375 px de large, avec et sans réseau. Vérifications réussies pour 200 g + 300 g et 200 g + 0,3 kg, la séparation des volumes et masses, le classement des rayons, l’annulation de coches et la restauration après fin des courses hors connexion. Activation et libération de l’écran testées avec une simulation.

À vérifier sur téléphone réel après déploiement, notamment la veille et la synchronisation familiale après annulation.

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

## Vérifications effectuées dans Chromium

- La page d’accueil affiche le bouton Google. Tailwind et le client Supabase se chargent. Le service de configuration Supabase répond et indique que Google est activé. Aucune connexion à un compte réel n’a été effectuée.
- Après chargement en ligne puis coupure simulée du réseau, le navigateur ouvre la page « Mode courses ». Sans liste préparée, elle invite à se reconnecter.
- Sur la page de secours ouverte directement avec une liste fictive, l’ajout de « Lait » et sa coche persistent après rechargement. Après confirmation de « Terminer les courses », l’article reste absent au rechargement suivant.

## Vérifications complémentaires proposées

1. [ ] **Tester la reprise sur deux téléphones.** Avec deux comptes de test autorisés, ouvrir la même liste. Sur A en mode avion, ajouter « Lait », cocher un article et rouvrir l’application. Sur B en ligne, ajouter « Pain ». Reconnecter A et vérifier sur les deux appareils que les deux ajouts et la coche sont conservés sans doublon.
2. [ ] **Vérifier la fin des courses et les changements de compte.** Terminer hors ligne, reconnecter et contrôler que le planning et le placard restent intacts. Vérifier qu’un autre compte ne récupère pas les changements en attente du premier.
3. [ ] **Tester le partage Android.** Depuis Keep, partager une liste à cocher avec doublons et articles déjà cochés, puis vérifier le bilan des ajouts et des lignes ignorées. Rouvrir l’application et vérifier que le partage ne s’importe pas une seconde fois.
4. [ ] **Vérifier le parcours recette → planning → courses.** Importer une URL, corriger un ingrédient, enregistrer, verrouiller le repas et régénérer la semaine. Contrôler le créneau et la liste obtenue.
5. [ ] **Fiabiliser le catalogue.** Dans `index.html`, les deux requêtes couvrent au maximum 2 501 promotions. Seule l’erreur de la première est contrôlée avant assemblage. Simuler un échec de la seconde et prévoir un avertissement si le catalogue est incomplet.

## Repères pour reprendre le développement

Depuis la racine du dépôt, lancer `python3 -m http.server 8000 --bind 127.0.0.1`. Aucun build requis.

- `index.html` contient l’interface et la synchronisation. Les appels Supabase à vérifier sont `acces_familial`, `synchroniser_famille` et `import-recette`. Leur implémentation serveur est absente du dépôt.
- `moteur_local.js` assure la recherche locale des promotions.
- `manifest.webmanifest` déclare le partage Android. `partage-sw.js` gère sa réception et la page de secours.
- `courses-hors-ligne.html` relit la copie locale et les modifications en attente. Le mode hors ligne couvre les courses uniquement.

## Choix des repas

Le sélecteur recherche les noms et ingrédients dans toutes les recettes. Il présente 30 résultats à la fois, triés par part en promotion ou par nom. « Récentes » reprend les deux dernières semaines archivées, même si la préférence de variété est désactivée. Les favoris sont locaux au compte et au navigateur. Un choix manuel verrouille le repas. La préférence pour les favoris utilise ceux du compte sur l’appareil qui lance la génération.

## Variété des menus

Dans Planning → Réglages, six options activées par défaut permettent de limiter chaque viande ou féculent à deux repas, de viser un plat de poisson et un plat végétarien, de favoriser légèrement les favoris et d’espacer les plats similaires. La génération et le remplacement automatique prennent en compte les repas déjà retenus. Les restes sont ignorés. Les objectifs de variété peuvent primer sur l’historique et les promotions.

Ces objectifs sont souples. Le classement utilise des mots-clés dans le titre et les ingrédients. Il peut se tromper, notamment pour les fiches incomplètes ou les produits composés. Les favoris et l’historique ne sont pas synchronisés entre appareils.

## Reconnaissance des ingrédients

Le générateur et les cartes de recettes utilisent `ingredients.js`. Les correspondances portent sur le libellé complet normalisé. Les suggestions du moteur des promotions restent indicatives. Un ingrédient inconnu ou une fiche vide exclut la recette de l’objectif végétarien. Un bouillon de poulet exclut aussi cet objectif sans compter comme une portion de poulet.

Dans Recettes, « Modifier les catégories » permet de corriger un ingrédient pour toutes les fiches du compte sur ce navigateur. « Auto » retire la correction. « Confirmer la recette » valide la fiche courante lorsque toutes les lignes ont une catégorie. Une modification du titre, des noms d’ingrédients ou des catégories impose une nouvelle validation. Ces indications ne certifient ni la composition ni les allergènes.

Test du dictionnaire et des statuts avec `node --test tests/ingredients.test.js`.

## Apparence

Le bouton en forme de cercle mi-plein ouvre le choix du thème sur la connexion, les cinq onglets et la page de secours. Le mode automatique suit les changements du système. Le choix clair ou sombre est propre au navigateur sur cet appareil. Les ressources partagées `theme.css` et `theme.js` font partie du cache hors connexion.
