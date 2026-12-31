# Carrefour Planner — Auchy-les-Mines

## Cadre de travail

- Privilégier un parcours simple pour enregistrer les recettes, planifier les repas et obtenir une liste de courses en quelques clics. Éviter les écrans de validation et les manipulations techniques au quotidien.
- Répondre en français. Préserver le design, les libellés, la navigation et les fonctionnalités existantes sauf demande explicite.
- Obtenir la validation de l’utilisateur avant de modifier le code du site, de créer un commit, de pousser ou de déployer. Respecter le périmètre validé. Un push sur `main` peut déclencher une publication.
- Ne jamais lire, afficher, versionner ou publier `keys`, les fichiers `.env`, les clés privées ou les jetons secrets. Aucun secret dans le HTML public.
- Seuls les 16 scripts Python explicitement autorisés à la racine par `.gitignore` peuvent être proposés pour un commit. Avant toute publication, vérifier les fichiers ajoutés et les données sensibles. Garder `test_site.py`, `web/`, `.simulation-promos/`, les environnements, les journaux et les captures hors de Git. Ne pas ajouter de documentation locale à un commit sans accord.

## Mise à jour de la documentation en local et dans le cloud

- En début de session, vérifier la branche et `git status`. Si le dépôt distant est accessible, récupérer les références avec `git fetch origin`. Sur `main` propre et uniquement en retard, avancer avec `git merge --ff-only origin/main`. Préserver les travaux locaux et la branche de travail du cloud. Signaler toute divergence ou indisponibilité sans forcer la synchronisation.
- Lire [Etat_projet.md](Etat_projet.md) après cette vérification. Respecter exactement ce nom, y compris sur les systèmes sensibles à la casse. Les éventuelles notes de `GEMINI.md` sont historiques. Vérifier les points concernés dans le code actuel.
- Après chaque fonctionnalité, correction ou changement technique terminé, actualiser automatiquement `Etat_projet.md` dans la même session, après les tests et avant tout commit. Indiquer la date, le comportement obtenu, les vérifications réellement effectuées, leurs résultats et les limites ou points à suivre. Corriger les passages périmés et préserver les informations utiles des autres sessions.
- Ne pas créer de nouvelle copie ni ajouter une entrée pour chaque étape intermédiaire, simple consultation ou modification de documentation seule. Distinguer les essais locaux, les simulations et les déploiements vérifiés.
- Inclure `Etat_projet.md` dans le périmètre proposé pour le même commit que les changements documentés. Respecter toute liste de fichiers imposée par l’utilisateur. Si la documentation est exclue, signaler ce qui reste local. La mise à jour automatique du document ne vaut pas autorisation de commit, de push ou de déploiement.
- Après un push autorisé, vérifier que les fichiers publiés correspondent à la révision distante. Ces consignes concernent les sessions Codex qui lisent ce fichier. Une modification faite directement sur GitHub ne déclenche pas de mise à jour automatique.

## Architecture

- Les fichiers publics comprennent notamment `index.html` et `moteur_local.js` à la racine. Le dossier `web/` contient des copies et tests locaux. Ne pas publier ces copies.
- Pour les règles communes, maintenir la cohérence entre `moteur_local.py` et `moteur_local.js`. Le premier sert aussi au traitement du mardi. Son exécution directe réécrit le dictionnaire JavaScript entre les marqueurs. Vérifier le diff après toute régénération autorisée.
- Application monopage sans compilation, HTML et JavaScript natif, Tailwind CSS et Supabase JS v2 via CDN.
- Supabase fournit le catalogue `promos_semaine`, les `recettes` et le `planning_semaine` par créneau et identifiant de recette.
- Préserver la lecture des ingrédients historiques en chaîne et des objets JSON avec `nom`, `quantite` et `promoIndex` (-1 signifie sans promotion). Les ajouts manuels sont dans `localStorage` sous `carrefour_liste`. Les ingrédients masqués restent en mémoire.

## Règles métier

- Retenir les remises immédiates d’Auchy-les-Mines. Exclure alcool, non-alimentaire, cagnottage et remises différées.
- Couvrir les neuf rayons alimentaires ciblés par la collecte (charcuterie et traiteur, crèmerie, épicerie salée, épicerie sucrée, fruits et légumes, produits régionaux, surgelés, végétal, viandes et poissons).
- Un ingrédient sans promotion, sans prix ou sans EAN reste utilisable sans vérification obligatoire. Conserver son nom et sa quantité dans la liste. Une remise conditionnelle ne garantit pas une économie pour la quantité demandée.
- Normaliser les mots-clés connus au singulier et en minuscules. Pour les produits alimentaires inconnus, conserver un libellé précis après les exclusions. Un prix manquant ne doit pas faire rejeter une offre.
- `trouverPromosPourIngredient` utilise les résultats exacts du moteur. Respecter les variantes, les pluriels et les produits composés. Écarter plats préparés et dérivés apéritifs pour un ingrédient brut. Un résultat vide est valable. La recherche historique sert uniquement si le module est indisponible.

## Automatisation et sécurité des données

- La tâche Windows existante `SyncPromosCarrefourAuchy` exécute le traitement réel le mardi à 7 h 30. Ne pas la doubler, la modifier ou la relancer sans accord. Obtenir une autorisation explicite pour toute synchronisation manuelle ou écriture dans Supabase.
- Sans argument, `sync_promos.py` collecte via Playwright, classe localement sans Gemini, contrôle le volume et appelle la fonction SQL `remplacer_promos_semaine` qui archive et remplace le catalogue en une transaction. Si le résultat est incertain, vérifier la base en lecture seule avant toute nouvelle tentative.
- Ne pas lancer ce script pour tester l’interface. Pour une simulation du traitement sur capture locale, utiliser uniquement `python -B -X utf8 sync_promos.py --dry-run`. L’option `--direct` désigne un diagnostic distinct. `--collecter` implique un accès Carrefour. Le chemin historique `--gemini`, y compris pour les PDF, nécessite une demande explicite et peut consommer du quota.

## Vérification et publication

- Dans le cloud, utiliser Python 3.13 et Node.js. Installer les dépendances dans un environnement isolé avec `python -m pip install -r requirements.txt`. Lancer `python -B -X utf8 -m unittest test_classification_locale test_lentille_saucisse test_direct test_mardi test_sync_promos` et `node --test tests/*.test.js`. Éviter la découverte automatique sur le PC, où `test_site.py` vise un site distant. Distinguer les tests réussis des tests ignorés faute de captures. Aucun accès de production n’est requis pour ces tests.

- Utiliser selon les changements `test_lentille_saucisse.py` pour le moteur et `web/etape37/test_local.py` pour le site avec Supabase simulé. Ces essais utilisent des captures locales. Ne pas les remplacer silencieusement par des accès distants si les données manquent.
- Le test de l’étape 37 est historique. Utiliser aussi `web/controle51.cjs` si disponible. Dans le cloud, vérifier les ressources présentes et utiliser les tests pertinents du dépôt, dont `node --test tests/ingredients.test.js` pour les ingrédients.
- Pour les changements visuels ou fonctionnels, vérifier sur mobile et ordinateur les cinq onglets, filtres, suggestions, import et édition des recettes, planning, liste et copie. Surveiller les erreurs JavaScript. Isoler les écritures de test de la production, même en local.
- Vérifier la cible avant tout test. `test_site.py` pointe actuellement vers Netlify et affiche ses observations sans assertions.
- Le dépôt `origin` est https://github.com/ChDoudou/carrefour-planner.git. GitHub Pages publie https://chdoudou.github.io/carrefour-planner/ depuis `main`. Conserver `index.html` en minuscules à la racine.
- Avant publication autorisée, vérifier `git status`, `git diff HEAD` et les fichiers à inclure. Limiter le commit aux fichiers approuvés. Après un push autorisé vers `origin main`, vérifier le commit distant, le résultat de « pages build and deployment » et le contenu du site public.
