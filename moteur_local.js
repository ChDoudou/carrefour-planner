// Prototype indépendant. Aucun accès au réseau, au DOM ou au stockage.
// const moteur = MoteurLocal.preparer(produits);
// const { exacts, alternatives } = moteur.rechercher("sucre vanillé");
(function (racine) {
"use strict";
// Début du dictionnaire généré
const donnees = {
  "alias": {
    "amandes effilees": "amande effilee",
    "beurre de cacahuetes": "beurre de cacahuete",
    "filet de poulet": "poulet",
    "filets de poulet": "poulet",
    "fromage rape gruyere": "gruyere rape",
    "herbe de provence": "herbes de provence",
    "noix de saint jacques": "saint jacques",
    "noix de st jacques": "saint jacques",
    "oeufs": "oeuf",
    "pave de saumon": "saumon",
    "paves de saumon": "saumon",
    "pepites de chocolat": "pepite de chocolat",
    "puree de tomate": "puree de tomates",
    "sucre vaniline": "sucre vanilline",
    "thon": "thon en conserve"
  },
  "familles": {
    "amande": [
      "amande effilee"
    ],
    "beurre": [
      "beurre demi sel"
    ],
    "chocolat": [
      "chocolat noir dessert"
    ],
    "citron": [
      "citron jaune"
    ],
    "emmental": [
      "emmental en des",
      "emmental rape"
    ],
    "farine": [
      "farine de ble"
    ],
    "gruyere": [
      "gruyere rape"
    ],
    "huile": [
      "huile d arachide",
      "huile d olive",
      "huile de coco",
      "huile de colza",
      "huile de sesame"
    ],
    "lait concentre": [
      "lait concentre sucre"
    ],
    "lardon": [
      "lardon fume"
    ],
    "noix de coco": [
      "noix de coco rapee"
    ],
    "riz": [
      "riz basmati",
      "riz rond"
    ],
    "vanille": [
      "gousse de vanille"
    ]
  },
  "max": 8,
  "nature": {
    "riz": [
      "\\b(micro ondes?|cuisine\\w*|fac?on|sauce|cantonais|au lait|precu\\w*|2 *(min|mn))\\b",
      ["\\b(basmati|long|thai|complet)\\b"]
    ],
    "carotte": [
      "\\b(rapee?s?|cuit\\w*|cuisine\\w*|jus|puree|soupe|salade|rondelles?|vinaigrette|sauce|aux|avec)\\b",
      []
    ],
    "lentille": [
      "\\b(aux|avec|cuit\\w*|cuisine\\w*|plats?|conserve|legumes?|sauce|curry|salade|soupe|lardons?|precuit\\w*)\\b|\\b\\d+ *(ml|cl|l)\\b",
      [
        "\\bvertes?\\b",
        "\\b(blondes?|corail|brunes?|seches?)\\b"
      ]
    ],
    "oignon": [
      "\\b(semoule|poudre|granule\\w*|frit\\w*|seche\\w*|deshydrate\\w*|confit\\w*|caramelise\\w*|sauce|vinaigre|soupe)\\b",
      []
    ],
    "saucisse": [
      "\\b(cocktails?|aperiti\\w*|aperos?|seches?|sechees?|mini|cuisine\\w*|plats?|lentilles?|haricots?|pommes? de terre\\w*|choucroute|rougail|cassoulet|sauce|puree|riz)\\b",
      [
        "\\b(montbeliard|toulouse)\\b",
        "\\b(morteau|a cuire|fumees?)\\b"
      ]
    ]
  },
  "provisoires": [
    "assortiment italien",
    "pavé au poivre"
  ],
  "regles": {
    "a tartiner végétal": [
      "spécialité à tartiner",
      "Frais / Crèmerie"
    ],
    "abondance": [
      "abondance",
      "Frais / Crèmerie"
    ],
    "abondances": [
      "abondance",
      "Frais / Crèmerie"
    ],
    "accras": [
      "accras",
      "Charcuterie / Traiteur"
    ],
    "agar agar": [
      "agar-agar",
      "Épicerie"
    ],
    "agar agars": [
      "agar-agar",
      "Épicerie"
    ],
    "aide culinaire bio lait de coco": [
      "lait de coco",
      "Épicerie"
    ],
    "aide culinaire crème de coco": [
      "crème de coco",
      "Épicerie"
    ],
    "aide culinaire soja": [
      "crème de soja",
      "Frais / Crèmerie"
    ],
    "aiguillettes de canard": [
      "canard",
      "Boucherie / Poisson"
    ],
    "aiguillettes de poulet": [
      "poulet",
      "Boucherie / Poisson"
    ],
    "ail": [
      "ail",
      "Épicerie"
    ],
    "ail des ours": [
      "ail des ours",
      "Épicerie"
    ],
    "ail frais": [
      "ail",
      "Fruits & Légumes"
    ],
    "ail violet": [
      "ail",
      "Fruits & Légumes"
    ],
    "alternative 100 végétale au beurre": [
      "alternative végétale au beurre",
      "Frais / Crèmerie"
    ],
    "amande": [
      "amande",
      "Épicerie"
    ],
    "amandes": [
      "amande",
      "Épicerie"
    ],
    "amandes effilées": [
      "amande effilée",
      "Épicerie"
    ],
    "amandes grillées effilées": [
      "amande effilée",
      "Épicerie"
    ],
    "anis": [
      "anis",
      "Épicerie"
    ],
    "arôme": [
      "arôme",
      "Épicerie"
    ],
    "arômes": [
      "arôme",
      "Épicerie"
    ],
    "assaisonnement": [
      "assaisonnement",
      "Épicerie"
    ],
    "assaisonnements": [
      "assaisonnement",
      "Épicerie"
    ],
    "assiette de charcuterie": [
      "charcuterie",
      "Charcuterie / Traiteur"
    ],
    "assortiment de biscuits": [
      "biscuit",
      "Épicerie"
    ],
    "assortiment de charcuterie": [
      "charcuterie",
      "Charcuterie / Traiteur"
    ],
    "assortiment de chocolats": [
      "chocolat",
      "Épicerie"
    ],
    "assortiment de sauces": [
      "sauce",
      "Épicerie"
    ],
    "assortiment italienne": [
      "assortiment italien",
      "Charcuterie / Traiteur"
    ],
    "assortiments de chocolats": [
      "chocolat",
      "Épicerie"
    ],
    "aubergines à la provençale": [
      "aubergine cuisinée",
      "Épicerie"
    ],
    "avocat": [
      "avocat",
      "Fruits & Légumes"
    ],
    "avocats": [
      "avocat",
      "Fruits & Légumes"
    ],
    "baby carottes": [
      "carotte",
      "Fruits & Légumes"
    ],
    "badiane": [
      "badiane",
      "Épicerie"
    ],
    "badianes": [
      "badiane",
      "Épicerie"
    ],
    "baies roses": [
      "baie rose",
      "Épicerie"
    ],
    "barre chocolatée": [
      "barre chocolatée",
      "Épicerie"
    ],
    "barre céréales": [
      "barre de céréales",
      "Épicerie"
    ],
    "barre de céreales": [
      "barre de céréales",
      "Épicerie"
    ],
    "barre de céréales": [
      "barre de céréales",
      "Épicerie"
    ],
    "barre encas": [
      "barre énergétique",
      "Épicerie"
    ],
    "barre energétiques": [
      "barre énergétique",
      "Épicerie"
    ],
    "barre protéinée": [
      "barre protéinée",
      "Épicerie"
    ],
    "barre repas": [
      "barre énergétique",
      "Épicerie"
    ],
    "barre énergétique": [
      "barre énergétique",
      "Épicerie"
    ],
    "barres chocolatées": [
      "barre chocolatée",
      "Épicerie"
    ],
    "barres céréales": [
      "barre de céréales",
      "Épicerie"
    ],
    "barres de céréales": [
      "barre de céréales",
      "Épicerie"
    ],
    "basilic": [
      "basilic",
      "Épicerie"
    ],
    "basilic frais": [
      "basilic",
      "Fruits & Légumes"
    ],
    "beaufort": [
      "beaufort",
      "Frais / Crèmerie"
    ],
    "beauforts": [
      "beaufort",
      "Frais / Crèmerie"
    ],
    "beurre": [
      "beurre",
      "Frais / Crèmerie"
    ],
    "beurre de cacahuète": [
      "beurre de cacahuète",
      "Épicerie"
    ],
    "beurre de cacahuètes": [
      "beurre de cacahuète",
      "Épicerie"
    ],
    "beurre demi sel": [
      "beurre demi-sel",
      "Frais / Crèmerie"
    ],
    "beurres": [
      "beurre",
      "Frais / Crèmerie"
    ],
    "bigarreaux confits": [
      "fruit confit",
      "Épicerie"
    ],
    "bigarreaux rouges confits": [
      "fruit confit",
      "Épicerie"
    ],
    "biscotte": [
      "biscotte",
      "Épicerie"
    ],
    "biscottes": [
      "biscotte",
      "Épicerie"
    ],
    "biscuit": [
      "biscuit",
      "Épicerie"
    ],
    "biscuit apéritif": [
      "biscuit apéritif",
      "Épicerie"
    ],
    "biscuit sablé": [
      "biscuit sablé",
      "Épicerie"
    ],
    "biscuits": [
      "biscuit",
      "Épicerie"
    ],
    "bisque de homard": [
      "soupe de poisson",
      "Épicerie"
    ],
    "bleu d auvergne": [
      "bleu d'auvergne",
      "Frais / Crèmerie"
    ],
    "blini": [
      "blini",
      "Charcuterie / Traiteur"
    ],
    "blinis": [
      "blini",
      "Charcuterie / Traiteur"
    ],
    "bloc de foie gras": [
      "foie gras",
      "Charcuterie / Traiteur"
    ],
    "blocs de foie gras": [
      "foie gras",
      "Charcuterie / Traiteur"
    ],
    "blé": [
      "blé",
      "Épicerie"
    ],
    "blés": [
      "blé",
      "Épicerie"
    ],
    "boisson poire": [
      "boisson à la poire",
      "Épicerie"
    ],
    "bonbon": [
      "bonbon",
      "Épicerie"
    ],
    "bonbons": [
      "bonbon",
      "Épicerie"
    ],
    "bouchées apéritives": [
      "bouchée apéritive",
      "Charcuterie / Traiteur"
    ],
    "bouchées de chocolat": [
      "chocolat",
      "Épicerie"
    ],
    "bouchées feuilletés": [
      "feuilleté",
      "Surgelés"
    ],
    "boudin": [
      "boudin",
      "Charcuterie / Traiteur"
    ],
    "boudins": [
      "boudin",
      "Charcuterie / Traiteur"
    ],
    "bouillon": [
      "bouillon",
      "Épicerie"
    ],
    "bouillons": [
      "bouillon",
      "Épicerie"
    ],
    "boulgour": [
      "boulgour",
      "Épicerie"
    ],
    "boulgours": [
      "boulgour",
      "Épicerie"
    ],
    "bouquet garni": [
      "bouquet garni",
      "Épicerie"
    ],
    "brie": [
      "brie",
      "Frais / Crèmerie"
    ],
    "bries": [
      "brie",
      "Frais / Crèmerie"
    ],
    "brownie": [
      "brownie",
      "Épicerie"
    ],
    "brownies": [
      "brownie",
      "Épicerie"
    ],
    "bêtises de cambrai": [
      "bonbon",
      "Épicerie"
    ],
    "bêtises de cambral": [
      "bonbon",
      "Épicerie"
    ],
    "bûche glacée": [
      "bûche glacée",
      "Surgelés"
    ],
    "cacahuète": [
      "cacahuète",
      "Épicerie"
    ],
    "cacahuètes": [
      "cacahuète",
      "Épicerie"
    ],
    "café": [
      "café",
      "Épicerie"
    ],
    "cafés": [
      "café",
      "Épicerie"
    ],
    "cake": [
      "cake",
      "Épicerie"
    ],
    "cakes": [
      "cake",
      "Épicerie"
    ],
    "camembert": [
      "camembert",
      "Frais / Crèmerie"
    ],
    "camemberts": [
      "camembert",
      "Frais / Crèmerie"
    ],
    "cancoillotte": [
      "cancoillotte",
      "Frais / Crèmerie"
    ],
    "cancoillottes": [
      "cancoillotte",
      "Frais / Crèmerie"
    ],
    "cannelle": [
      "cannelle",
      "Épicerie"
    ],
    "cannelles": [
      "cannelle",
      "Épicerie"
    ],
    "cantal": [
      "cantal",
      "Frais / Crèmerie"
    ],
    "cantals": [
      "cantal",
      "Frais / Crèmerie"
    ],
    "caramel": [
      "caramel",
      "Épicerie"
    ],
    "caramels": [
      "caramel",
      "Épicerie"
    ],
    "cardamome": [
      "cardamome",
      "Épicerie"
    ],
    "cardamomes": [
      "cardamome",
      "Épicerie"
    ],
    "carotte": [
      "carotte",
      "Fruits & Légumes"
    ],
    "carottes": [
      "carotte",
      "Fruits & Légumes"
    ],
    "carrés de chocolat": [
      "chocolat",
      "Épicerie"
    ],
    "cassolettes": [
      "cassolette",
      "Charcuterie / Traiteur"
    ],
    "cassoulet": [
      "cassoulet",
      "Épicerie"
    ],
    "cassoulets": [
      "cassoulet",
      "Épicerie"
    ],
    "cerfeuil": [
      "cerfeuil",
      "Épicerie"
    ],
    "cerfeuils": [
      "cerfeuil",
      "Épicerie"
    ],
    "cerneaux de noix": [
      "noix",
      "Épicerie"
    ],
    "chabichou": [
      "chabichou",
      "Frais / Crèmerie"
    ],
    "chabichous": [
      "chabichou",
      "Frais / Crèmerie"
    ],
    "champignons émincés": [
      "champignon",
      "Épicerie"
    ],
    "chapelure": [
      "chapelure",
      "Épicerie"
    ],
    "chapelures": [
      "chapelure",
      "Épicerie"
    ],
    "chewing gum": [
      "chewing-gum",
      "Épicerie"
    ],
    "chewing gums": [
      "chewing-gum",
      "Épicerie"
    ],
    "chicorée": [
      "chicorée",
      "Épicerie"
    ],
    "chicorées": [
      "chicorée",
      "Épicerie"
    ],
    "chips": [
      "chips",
      "Épicerie"
    ],
    "chocolat": [
      "chocolat",
      "Épicerie"
    ],
    "chocolats": [
      "chocolat",
      "Épicerie"
    ],
    "chou fleur": [
      "chou-fleur",
      "Fruits & Légumes"
    ],
    "chou fleurs": [
      "chou-fleur",
      "Fruits & Légumes"
    ],
    "choux fleurs": [
      "chou-fleur",
      "Fruits & Légumes"
    ],
    "châtaigne": [
      "châtaigne",
      "Épicerie"
    ],
    "châtaignes": [
      "châtaigne",
      "Épicerie"
    ],
    "ciboulette": [
      "ciboulette",
      "Épicerie"
    ],
    "ciboulettes": [
      "ciboulette",
      "Épicerie"
    ],
    "citron": [
      "citron",
      "Fruits & Légumes"
    ],
    "citron jaune": [
      "citron jaune",
      "Fruits & Légumes"
    ],
    "citrons": [
      "citron",
      "Fruits & Légumes"
    ],
    "coeur fondant chocolat": [
      "fondant au chocolat",
      "Frais / Crèmerie"
    ],
    "colin": [
      "colin",
      "Boucherie / Poisson"
    ],
    "colins": [
      "colin",
      "Boucherie / Poisson"
    ],
    "colorant alimentaire": [
      "colorant alimentaire",
      "Épicerie"
    ],
    "complément alimentaire barre": [
      "barre nutritionnelle",
      "Épicerie"
    ],
    "compote": [
      "compote",
      "Épicerie"
    ],
    "compotes": [
      "compote",
      "Épicerie"
    ],
    "comté": [
      "comté",
      "Frais / Crèmerie"
    ],
    "comtés": [
      "comté",
      "Frais / Crèmerie"
    ],
    "condiment": [
      "condiment",
      "Épicerie"
    ],
    "condiments": [
      "condiment",
      "Épicerie"
    ],
    "confiserie": [
      "confiserie",
      "Épicerie"
    ],
    "confiseries": [
      "confiserie",
      "Épicerie"
    ],
    "confit abricots": [
      "confit d'abricot",
      "Épicerie"
    ],
    "confit au sauternes": [
      "confit au sauternes",
      "Épicerie"
    ],
    "confit de canard": [
      "confit de canard",
      "Charcuterie / Traiteur"
    ],
    "confiture": [
      "confiture",
      "Épicerie"
    ],
    "confitures": [
      "confiture",
      "Épicerie"
    ],
    "cookie": [
      "cookie",
      "Épicerie"
    ],
    "cookies": [
      "cookie",
      "Épicerie"
    ],
    "coquilles saint jacques": [
      "coquille saint-jacques",
      "Charcuterie / Traiteur"
    ],
    "coquilles st jacques": [
      "coquille saint-jacques",
      "Charcuterie / Traiteur"
    ],
    "coriandre": [
      "coriandre",
      "Épicerie"
    ],
    "coriandres": [
      "coriandre",
      "Épicerie"
    ],
    "cornichon": [
      "cornichon",
      "Épicerie"
    ],
    "cornichons": [
      "cornichon",
      "Épicerie"
    ],
    "coulis": [
      "coulis",
      "Épicerie"
    ],
    "coulommiers": [
      "coulommiers",
      "Frais / Crèmerie"
    ],
    "couscous": [
      "couscous",
      "Épicerie"
    ],
    "crackers": [
      "cracker",
      "Épicerie"
    ],
    "crevette": [
      "crevette",
      "Boucherie / Poisson"
    ],
    "crevettes": [
      "crevette",
      "Boucherie / Poisson"
    ],
    "crispy onion rings": [
      "beignet d'oignon",
      "Surgelés"
    ],
    "croque monsieur": [
      "croque-monsieur",
      "Charcuterie / Traiteur"
    ],
    "croque monsieurs": [
      "croque-monsieur",
      "Charcuterie / Traiteur"
    ],
    "croques baby": [
      "croque pané",
      "Charcuterie / Traiteur"
    ],
    "croques de pommes de terre": [
      "croque pané",
      "Charcuterie / Traiteur"
    ],
    "crousti pané legumes": [
      "galette végétale",
      "Charcuterie / Traiteur"
    ],
    "crousti pané légumes": [
      "galette végétale",
      "Charcuterie / Traiteur"
    ],
    "croûton": [
      "croûton",
      "Épicerie"
    ],
    "croûtons": [
      "croûton",
      "Épicerie"
    ],
    "crème de coco": [
      "crème de coco",
      "Épicerie"
    ],
    "crème de marrons": [
      "crème de marrons",
      "Épicerie"
    ],
    "crème de vinaigre": [
      "crème de vinaigre",
      "Épicerie"
    ],
    "crème dessert": [
      "crème dessert",
      "Frais / Crèmerie"
    ],
    "crème entière": [
      "crème",
      "Frais / Crèmerie"
    ],
    "crème fleurette": [
      "crème",
      "Frais / Crèmerie"
    ],
    "crème fluide": [
      "crème liquide",
      "Frais / Crèmerie"
    ],
    "crème fouettée": [
      "crème fouettée",
      "Frais / Crèmerie"
    ],
    "crème fraiche": [
      "crème fraîche",
      "Frais / Crèmerie"
    ],
    "crème fraîche": [
      "crème fraîche",
      "Frais / Crèmerie"
    ],
    "crème liquide": [
      "crème",
      "Frais / Crèmerie"
    ],
    "crème légère": [
      "crème",
      "Frais / Crèmerie"
    ],
    "crème épaisse": [
      "crème",
      "Frais / Crèmerie"
    ],
    "crêpe": [
      "crêpe",
      "Épicerie"
    ],
    "crêpes": [
      "crêpe",
      "Épicerie"
    ],
    "cumin": [
      "cumin",
      "Épicerie"
    ],
    "cumins": [
      "cumin",
      "Épicerie"
    ],
    "curcuma": [
      "curcuma",
      "Épicerie"
    ],
    "curcumas": [
      "curcuma",
      "Épicerie"
    ],
    "curry": [
      "curry",
      "Épicerie"
    ],
    "curry de lentilles": [
      "curry cuisiné",
      "Épicerie"
    ],
    "curry de légumes": [
      "curry cuisiné",
      "Épicerie"
    ],
    "curry de pois chiches": [
      "curry cuisiné",
      "Épicerie"
    ],
    "curry de poulet": [
      "curry cuisiné",
      "Épicerie"
    ],
    "curry thaï lentilles": [
      "curry cuisiné",
      "Épicerie"
    ],
    "currys": [
      "curry",
      "Épicerie"
    ],
    "céreales": [
      "céréales",
      "Épicerie"
    ],
    "céréales": [
      "céréales",
      "Épicerie"
    ],
    "cœur de filet de truite": [
      "truite",
      "Boucherie / Poisson"
    ],
    "datte": [
      "datte",
      "Épicerie"
    ],
    "dattes": [
      "datte",
      "Épicerie"
    ],
    "dessert cheesecake": [
      "dessert pâtissier",
      "Frais / Crèmerie"
    ],
    "dessert croustillant": [
      "dessert pâtissier",
      "Frais / Crèmerie"
    ],
    "dessert fromage blanc": [
      "fromage blanc",
      "Frais / Crèmerie"
    ],
    "dessert fruitier": [
      "dessert",
      "Frais / Crèmerie"
    ],
    "dessert glacé": [
      "dessert glacé",
      "Surgelés"
    ],
    "dessert gâteau": [
      "dessert",
      "Frais / Crèmerie"
    ],
    "dessert lacté": [
      "dessert",
      "Frais / Crèmerie"
    ],
    "dessert mousse": [
      "mousse",
      "Frais / Crèmerie"
    ],
    "dessert pâtissier": [
      "dessert pâtissier",
      "Frais / Crèmerie"
    ],
    "dessert royal au chocolat": [
      "dessert au chocolat",
      "Frais / Crèmerie"
    ],
    "dessert tartelettes": [
      "dessert pâtissier",
      "Frais / Crèmerie"
    ],
    "dessert tiramisu": [
      "dessert pâtissier",
      "Frais / Crèmerie"
    ],
    "dessert végétal": [
      "dessert",
      "Frais / Crèmerie"
    ],
    "desserts ile gourmande": [
      "île flottante",
      "Frais / Crèmerie"
    ],
    "desserts mousse": [
      "mousse",
      "Frais / Crèmerie"
    ],
    "desserts tarte": [
      "dessert pâtissier",
      "Frais / Crèmerie"
    ],
    "doonuts": [
      "donut",
      "Épicerie"
    ],
    "double concentré de tomate": [
      "concentré de tomate",
      "Épicerie"
    ],
    "double concentré de tomates": [
      "concentré de tomate",
      "Épicerie"
    ],
    "décors pour pâtisserie": [
      "décor pâtissier",
      "Épicerie"
    ],
    "dés de fromage": [
      "fromage",
      "Frais / Crèmerie"
    ],
    "dés de fromage de chèvre": [
      "fromage de chèvre",
      "Frais / Crèmerie"
    ],
    "dés de fromage de chèvre basilic et mimolette": [
      "dés de fromages mélangés",
      "Frais / Crèmerie"
    ],
    "dés de fromage emmental": [
      "emmental en dés",
      "Frais / Crèmerie"
    ],
    "echalotes": [
      "échalote",
      "Fruits & Légumes"
    ],
    "edulcorant": [
      "édulcorant",
      "Épicerie"
    ],
    "emincés de poulet rôti": [
      "poulet rôti",
      "Charcuterie / Traiteur"
    ],
    "emmental": [
      "emmental",
      "Frais / Crèmerie"
    ],
    "emmental râpé": [
      "emmental râpé",
      "Frais / Crèmerie"
    ],
    "emmentals": [
      "emmental",
      "Frais / Crèmerie"
    ],
    "epoisses": [
      "époisses",
      "Frais / Crèmerie"
    ],
    "escargots belle grosseur": [
      "escargot préparé",
      "Charcuterie / Traiteur"
    ],
    "escargots de bourgogne": [
      "escargot",
      "Charcuterie / Traiteur"
    ],
    "escargots de chocolat": [
      "chocolat",
      "Épicerie"
    ],
    "escargots préparés": [
      "escargot",
      "Charcuterie / Traiteur"
    ],
    "estragon": [
      "estragon",
      "Épicerie"
    ],
    "estragons": [
      "estragon",
      "Épicerie"
    ],
    "explosions thaï curry croky": [
      "chips",
      "Épicerie"
    ],
    "extrait naturel café": [
      "extrait de café",
      "Épicerie"
    ],
    "extrait vanille": [
      "vanille",
      "Épicerie"
    ],
    "farine": [
      "farine",
      "Épicerie"
    ],
    "farine de blé": [
      "farine de blé",
      "Épicerie"
    ],
    "farines": [
      "farine",
      "Épicerie"
    ],
    "fenouil": [
      "fenouil",
      "Épicerie"
    ],
    "fenouils": [
      "fenouil",
      "Épicerie"
    ],
    "ferment lactiques": [
      "ferment lactique",
      "Épicerie"
    ],
    "filet de cabillaud": [
      "cabillaud",
      "Boucherie / Poisson"
    ],
    "filet de colin": [
      "colin",
      "Boucherie / Poisson"
    ],
    "filet de limande": [
      "limande",
      "Boucherie / Poisson"
    ],
    "filet de poulet": [
      "poulet",
      "Boucherie / Poisson"
    ],
    "filet de saumon fumé": [
      "saumon fumé",
      "Charcuterie / Traiteur"
    ],
    "filets de colin": [
      "colin",
      "Boucherie / Poisson"
    ],
    "filets de limande": [
      "limande",
      "Boucherie / Poisson"
    ],
    "filets de poulet": [
      "poulet",
      "Boucherie / Poisson"
    ],
    "fixateur pour crème chantilly": [
      "fixateur pour chantilly",
      "Épicerie"
    ],
    "flammekueche": [
      "flammekueche",
      "Charcuterie / Traiteur"
    ],
    "flammekueches": [
      "flammekueche",
      "Charcuterie / Traiteur"
    ],
    "flan": [
      "flan",
      "Frais / Crèmerie"
    ],
    "flans": [
      "flan",
      "Frais / Crèmerie"
    ],
    "fleur de sel": [
      "fleur de sel",
      "Épicerie"
    ],
    "flocon": [
      "flocon",
      "Épicerie"
    ],
    "flocons": [
      "flocon",
      "Épicerie"
    ],
    "florentin chocolat": [
      "biscuit",
      "Épicerie"
    ],
    "foie gras": [
      "foie gras",
      "Charcuterie / Traiteur"
    ],
    "foies de volaille": [
      "foie de volaille",
      "Boucherie / Poisson"
    ],
    "fondue": [
      "fondue",
      "Frais / Crèmerie"
    ],
    "fondues": [
      "fondue",
      "Frais / Crèmerie"
    ],
    "fourme": [
      "fourme",
      "Frais / Crèmerie"
    ],
    "fourmes": [
      "fourme",
      "Frais / Crèmerie"
    ],
    "framboises enrobées": [
      "framboise enrobée",
      "Surgelés"
    ],
    "frites": [
      "frites",
      "Surgelés"
    ],
    "fromage": [
      "fromage",
      "Frais / Crèmerie"
    ],
    "fromage blanc": [
      "fromage blanc",
      "Frais / Crèmerie"
    ],
    "fromage de chèvre": [
      "fromage de chèvre",
      "Frais / Crèmerie"
    ],
    "fromage frais": [
      "fromage frais",
      "Frais / Crèmerie"
    ],
    "fromage râpé": [
      "fromage râpé",
      "Frais / Crèmerie"
    ],
    "fromage râpé cheddar": [
      "cheddar râpé",
      "Frais / Crèmerie"
    ],
    "fromage râpé emmental": [
      "emmental râpé",
      "Frais / Crèmerie"
    ],
    "fromage râpé gruyère": [
      "gruyère râpé",
      "Frais / Crèmerie"
    ],
    "fromages": [
      "fromage",
      "Frais / Crèmerie"
    ],
    "fruit de la passion": [
      "fruit de la passion",
      "Fruits & Légumes"
    ],
    "fruits au sirop": [
      "fruit au sirop",
      "Épicerie"
    ],
    "fruits confits": [
      "fruit confit",
      "Épicerie"
    ],
    "fruits sec": [
      "fruit sec",
      "Épicerie"
    ],
    "fruits secs": [
      "fruit sec",
      "Épicerie"
    ],
    "fuet": [
      "fuet",
      "Charcuterie / Traiteur"
    ],
    "fuets": [
      "fuet",
      "Charcuterie / Traiteur"
    ],
    "fumet": [
      "fumet",
      "Épicerie"
    ],
    "fumets": [
      "fumet",
      "Épicerie"
    ],
    "fusilli": [
      "pâtes",
      "Épicerie"
    ],
    "féta": [
      "féta",
      "Frais / Crèmerie"
    ],
    "fétas": [
      "féta",
      "Frais / Crèmerie"
    ],
    "galette": [
      "galette",
      "Épicerie"
    ],
    "galettes": [
      "galette",
      "Épicerie"
    ],
    "gambas": [
      "gambas",
      "Boucherie / Poisson"
    ],
    "gaufre": [
      "gaufre",
      "Épicerie"
    ],
    "gaufres": [
      "gaufre",
      "Épicerie"
    ],
    "gaufrette": [
      "gaufrette",
      "Épicerie"
    ],
    "gaufrettes": [
      "gaufrette",
      "Épicerie"
    ],
    "gelée": [
      "gelée",
      "Épicerie"
    ],
    "gelées": [
      "gelée",
      "Épicerie"
    ],
    "germe de blé": [
      "germe de blé",
      "Épicerie"
    ],
    "gingembre": [
      "gingembre",
      "Épicerie"
    ],
    "gingembres": [
      "gingembre",
      "Épicerie"
    ],
    "girolles": [
      "girolle",
      "Épicerie"
    ],
    "glace": [
      "glace",
      "Surgelés"
    ],
    "glaces": [
      "glace",
      "Surgelés"
    ],
    "gouda": [
      "gouda",
      "Frais / Crèmerie"
    ],
    "goudas": [
      "gouda",
      "Frais / Crèmerie"
    ],
    "gousse de vanille": [
      "gousse de vanille",
      "Épicerie"
    ],
    "granola": [
      "granola",
      "Épicerie"
    ],
    "granolas": [
      "granola",
      "Épicerie"
    ],
    "gratin": [
      "gratin",
      "Charcuterie / Traiteur"
    ],
    "gressin": [
      "gressin",
      "Épicerie"
    ],
    "gressins": [
      "gressin",
      "Épicerie"
    ],
    "gros sel": [
      "sel",
      "Épicerie"
    ],
    "gruyère": [
      "gruyère",
      "Frais / Crèmerie"
    ],
    "gruyère râpé": [
      "gruyère râpé",
      "Frais / Crèmerie"
    ],
    "gruyères": [
      "gruyère",
      "Frais / Crèmerie"
    ],
    "guacamole": [
      "guacamole",
      "Charcuterie / Traiteur"
    ],
    "guacamoles": [
      "guacamole",
      "Charcuterie / Traiteur"
    ],
    "gâteau": [
      "gâteau",
      "Épicerie"
    ],
    "gâteaux": [
      "gâteau",
      "Épicerie"
    ],
    "gélatine": [
      "gélatine",
      "Épicerie"
    ],
    "gélatines": [
      "gélatine",
      "Épicerie"
    ],
    "gésier": [
      "gésier",
      "Charcuterie / Traiteur"
    ],
    "gésiers": [
      "gésier",
      "Charcuterie / Traiteur"
    ],
    "haricot": [
      "haricot",
      "Épicerie"
    ],
    "haricots": [
      "haricot",
      "Épicerie"
    ],
    "haricots blancs": [
      "haricot blanc",
      "Épicerie"
    ],
    "haricots verts": [
      "haricot vert",
      "Épicerie"
    ],
    "herbes de provence": [
      "herbes de provence",
      "Épicerie"
    ],
    "houmous": [
      "houmous",
      "Charcuterie / Traiteur"
    ],
    "huile": [
      "huile",
      "Épicerie"
    ],
    "huile d arachide": [
      "huile d'arachide",
      "Épicerie"
    ],
    "huile d olive": [
      "huile d'olive",
      "Épicerie"
    ],
    "huile de coco": [
      "huile de coco",
      "Épicerie"
    ],
    "huile de colza": [
      "huile de colza",
      "Épicerie"
    ],
    "huile de truffe": [
      "huile de truffe",
      "Épicerie"
    ],
    "huile vierge d olive": [
      "huile d'olive",
      "Épicerie"
    ],
    "huile vierge de coco": [
      "huile de coco",
      "Épicerie"
    ],
    "huile vierge de sésame": [
      "huile de sésame",
      "Épicerie"
    ],
    "huiles": [
      "huile",
      "Épicerie"
    ],
    "infusion": [
      "infusion",
      "Épicerie"
    ],
    "infusions": [
      "infusion",
      "Épicerie"
    ],
    "jambon": [
      "jambon",
      "Charcuterie / Traiteur"
    ],
    "jambon cru": [
      "jambon cru",
      "Charcuterie / Traiteur"
    ],
    "jambon cuit": [
      "jambon cuit",
      "Charcuterie / Traiteur"
    ],
    "jambons": [
      "jambon",
      "Charcuterie / Traiteur"
    ],
    "jus": [
      "jus",
      "Épicerie"
    ],
    "jus de citron vert": [
      "jus de citron vert",
      "Épicerie"
    ],
    "kaki": [
      "kaki",
      "Fruits & Légumes"
    ],
    "kakis": [
      "kaki",
      "Fruits & Légumes"
    ],
    "ketchup": [
      "ketchup",
      "Épicerie"
    ],
    "ketchups": [
      "ketchup",
      "Épicerie"
    ],
    "kimchi": [
      "kimchi",
      "Épicerie"
    ],
    "kit bo bun": [
      "kit bo bun",
      "Épicerie"
    ],
    "kit taco": [
      "kit tacos",
      "Épicerie"
    ],
    "kiwi": [
      "kiwi",
      "Fruits & Légumes"
    ],
    "kiwis": [
      "kiwi",
      "Fruits & Légumes"
    ],
    "ktipiti": [
      "ktipiti",
      "Charcuterie / Traiteur"
    ],
    "lait": [
      "lait",
      "Frais / Crèmerie"
    ],
    "lait concentré": [
      "lait concentré",
      "Épicerie"
    ],
    "lait de coco": [
      "lait de coco",
      "Épicerie"
    ],
    "laits": [
      "lait",
      "Frais / Crèmerie"
    ],
    "langoustine": [
      "langoustine",
      "Boucherie / Poisson"
    ],
    "langoustines": [
      "langoustine",
      "Boucherie / Poisson"
    ],
    "langres": [
      "langres",
      "Frais / Crèmerie"
    ],
    "lardons": [
      "lardons",
      "Charcuterie / Traiteur"
    ],
    "lardons fumés": [
      "lardon fumé",
      "Charcuterie / Traiteur"
    ],
    "laurier": [
      "laurier",
      "Épicerie"
    ],
    "lauriers": [
      "laurier",
      "Épicerie"
    ],
    "lentille": [
      "lentille",
      "Épicerie"
    ],
    "lentilles": [
      "lentille",
      "Épicerie"
    ],
    "levure": [
      "levure",
      "Épicerie"
    ],
    "levure boulangère": [
      "levure de boulanger",
      "Épicerie"
    ],
    "levure chimique": [
      "levure chimique",
      "Épicerie"
    ],
    "levure de boulanger": [
      "levure",
      "Épicerie"
    ],
    "levure sèche active": [
      "levure de boulanger",
      "Épicerie"
    ],
    "levures": [
      "levure",
      "Épicerie"
    ],
    "lieu noir": [
      "lieu noir",
      "Boucherie / Poisson"
    ],
    "lieu pané": [
      "poisson pané",
      "Surgelés"
    ],
    "lime": [
      "lime",
      "Fruits & Légumes"
    ],
    "limes": [
      "lime",
      "Fruits & Légumes"
    ],
    "liégeois": [
      "liégeois",
      "Frais / Crèmerie"
    ],
    "lupins": [
      "lupin",
      "Épicerie"
    ],
    "légume edamane": [
      "edamame",
      "Épicerie"
    ],
    "légumes pour couscous": [
      "légumes pour couscous",
      "Épicerie"
    ],
    "macaroni": [
      "macaroni",
      "Épicerie"
    ],
    "macaronis": [
      "macaroni",
      "Épicerie"
    ],
    "macarons": [
      "macaron",
      "Frais / Crèmerie"
    ],
    "magret": [
      "magret",
      "Charcuterie / Traiteur"
    ],
    "magret de canard fumé": [
      "magret",
      "Charcuterie / Traiteur"
    ],
    "magrets": [
      "magret",
      "Charcuterie / Traiteur"
    ],
    "margarine": [
      "margarine",
      "Frais / Crèmerie"
    ],
    "margarines": [
      "margarine",
      "Frais / Crèmerie"
    ],
    "marmelade": [
      "marmelade",
      "Épicerie"
    ],
    "marmelades": [
      "marmelade",
      "Épicerie"
    ],
    "mascarpone": [
      "mascarpone",
      "Frais / Crèmerie"
    ],
    "mascarpones": [
      "mascarpone",
      "Frais / Crèmerie"
    ],
    "mayonnaise": [
      "mayonnaise",
      "Épicerie"
    ],
    "mayonnaises": [
      "mayonnaise",
      "Épicerie"
    ],
    "maïs": [
      "maïs",
      "Épicerie"
    ],
    "menthe ducros": [
      "menthe",
      "Épicerie"
    ],
    "miel": [
      "miel",
      "Épicerie"
    ],
    "miels": [
      "miel",
      "Épicerie"
    ],
    "mini blinis": [
      "blini",
      "Charcuterie / Traiteur"
    ],
    "mini bouchées": [
      "bouchée apéritive",
      "Charcuterie / Traiteur"
    ],
    "mini brioches apéro": [
      "brioche apéritive",
      "Charcuterie / Traiteur"
    ],
    "mini chorizo": [
      "chorizo",
      "Charcuterie / Traiteur"
    ],
    "mini crackers": [
      "cracker",
      "Épicerie"
    ],
    "mini feuilletés": [
      "feuilleté",
      "Surgelés"
    ],
    "mini gratins": [
      "gratin",
      "Charcuterie / Traiteur"
    ],
    "mini pizzas": [
      "pizza",
      "Charcuterie / Traiteur"
    ],
    "mini pâté en croûte": [
      "pâté en croûte",
      "Charcuterie / Traiteur"
    ],
    "mini saucissons": [
      "saucisson",
      "Charcuterie / Traiteur"
    ],
    "mogette": [
      "haricot blanc",
      "Épicerie"
    ],
    "morbier": [
      "morbier",
      "Frais / Crèmerie"
    ],
    "morbiers": [
      "morbier",
      "Frais / Crèmerie"
    ],
    "morilles": [
      "morille",
      "Épicerie"
    ],
    "mortadelle": [
      "mortadelle",
      "Charcuterie / Traiteur"
    ],
    "mortadelles": [
      "mortadelle",
      "Charcuterie / Traiteur"
    ],
    "moulage chocolat": [
      "chocolat",
      "Épicerie"
    ],
    "moulage en chocolat": [
      "chocolat",
      "Épicerie"
    ],
    "moule": [
      "moule",
      "Boucherie / Poisson"
    ],
    "moules": [
      "moule",
      "Boucherie / Poisson"
    ],
    "mousse au chocolat": [
      "mousse",
      "Frais / Crèmerie"
    ],
    "mousse de canard": [
      "mousse de canard",
      "Charcuterie / Traiteur"
    ],
    "mousse liégeoise": [
      "mousse",
      "Frais / Crèmerie"
    ],
    "mousse sur lit": [
      "mousse",
      "Frais / Crèmerie"
    ],
    "mousse à la crème": [
      "mousse",
      "Frais / Crèmerie"
    ],
    "moutarde": [
      "moutarde",
      "Épicerie"
    ],
    "moutardes": [
      "moutarde",
      "Épicerie"
    ],
    "mozzarella": [
      "mozzarella",
      "Frais / Crèmerie"
    ],
    "mozzarellas": [
      "mozzarella",
      "Frais / Crèmerie"
    ],
    "muesli": [
      "muesli",
      "Épicerie"
    ],
    "mueslis": [
      "muesli",
      "Épicerie"
    ],
    "mélange céréales": [
      "céréales",
      "Épicerie"
    ],
    "mélange d epices": [
      "mélange d'épices",
      "Épicerie"
    ],
    "mélange d épices": [
      "mélange d'épices",
      "Épicerie"
    ],
    "mélange de 5 baies": [
      "poivre",
      "Épicerie"
    ],
    "mélange de baies": [
      "mélange de baies",
      "Épicerie"
    ],
    "mélange de céréales": [
      "céréales",
      "Épicerie"
    ],
    "mélange de légumes grillés": [
      "légumes grillés",
      "Épicerie"
    ],
    "mélange fruits secs": [
      "fruit sec",
      "Épicerie"
    ],
    "mélange noix nobles": [
      "fruit sec",
      "Épicerie"
    ],
    "mélange pour": [
      "mélange d'épices",
      "Épicerie"
    ],
    "mélange rouge le classique fruits secs": [
      "fruit sec",
      "Épicerie"
    ],
    "mélange épices": [
      "mélange d'épices",
      "Épicerie"
    ],
    "nacho cheese triangles": [
      "bouchée au fromage",
      "Surgelés"
    ],
    "nappage": [
      "nappage",
      "Épicerie"
    ],
    "nappages": [
      "nappage",
      "Épicerie"
    ],
    "nectar": [
      "nectar",
      "Épicerie"
    ],
    "nectars": [
      "nectar",
      "Épicerie"
    ],
    "neufchâtel": [
      "neufchâtel",
      "Frais / Crèmerie"
    ],
    "neufchâtels": [
      "neufchâtel",
      "Frais / Crèmerie"
    ],
    "nids de pomme de terre": [
      "pomme de terre préparée",
      "Surgelés"
    ],
    "noisette": [
      "noisette",
      "Épicerie"
    ],
    "noisettes": [
      "noisette",
      "Épicerie"
    ],
    "noix": [
      "noix",
      "Épicerie"
    ],
    "noix de coco": [
      "noix de coco",
      "Épicerie"
    ],
    "noix de coco râpée": [
      "noix de coco râpée",
      "Épicerie"
    ],
    "noix de muscade": [
      "noix de muscade",
      "Épicerie"
    ],
    "noix de saint jacques": [
      "saint-jacques",
      "Boucherie / Poisson"
    ],
    "noix de st jacques": [
      "saint-jacques",
      "Boucherie / Poisson"
    ],
    "nouille": [
      "nouille",
      "Épicerie"
    ],
    "nouilles": [
      "nouille",
      "Épicerie"
    ],
    "nuggets de poisson": [
      "poisson pané",
      "Surgelés"
    ],
    "oignon": [
      "oignon",
      "Fruits & Légumes"
    ],
    "oignon doux": [
      "oignon",
      "Fruits & Légumes"
    ],
    "oignon semoule": [
      "oignon semoule",
      "Épicerie"
    ],
    "oignons": [
      "oignon",
      "Fruits & Légumes"
    ],
    "oignons de roscoff": [
      "oignon",
      "Fruits & Légumes"
    ],
    "oignons doux": [
      "oignon",
      "Fruits & Légumes"
    ],
    "oignons jaunes": [
      "oignon",
      "Fruits & Légumes"
    ],
    "oignons semoule": [
      "oignon semoule",
      "Épicerie"
    ],
    "olive": [
      "olive",
      "Épicerie"
    ],
    "olives": [
      "olive",
      "Épicerie"
    ],
    "orge": [
      "orge",
      "Épicerie"
    ],
    "orges": [
      "orge",
      "Épicerie"
    ],
    "origan": [
      "origan",
      "Épicerie"
    ],
    "origans": [
      "origan",
      "Épicerie"
    ],
    "ossau iraty": [
      "ossau-iraty",
      "Frais / Crèmerie"
    ],
    "ossau iratys": [
      "ossau-iraty",
      "Frais / Crèmerie"
    ],
    "p tit savane": [
      "gâteau",
      "Épicerie"
    ],
    "paella": [
      "paella",
      "Charcuterie / Traiteur"
    ],
    "paellas": [
      "paella",
      "Charcuterie / Traiteur"
    ],
    "pain": [
      "pain",
      "Épicerie"
    ],
    "pains": [
      "pain",
      "Épicerie"
    ],
    "palets de chocolat": [
      "chocolat",
      "Épicerie"
    ],
    "papillotes poulet": [
      "assaisonnement",
      "Épicerie"
    ],
    "paprika": [
      "paprika",
      "Épicerie"
    ],
    "paprikas": [
      "paprika",
      "Épicerie"
    ],
    "parmesan": [
      "parmesan",
      "Frais / Crèmerie"
    ],
    "parmesans": [
      "parmesan",
      "Frais / Crèmerie"
    ],
    "parmigiano": [
      "parmesan",
      "Frais / Crèmerie"
    ],
    "pasta all": [
      "plat préparé",
      "Charcuterie / Traiteur"
    ],
    "pavé au poivre": [
      "pavé au poivre",
      "Charcuterie / Traiteur"
    ],
    "pavés de saumon": [
      "saumon",
      "Boucherie / Poisson"
    ],
    "perles du japon": [
      "perles du japon",
      "Épicerie"
    ],
    "persil": [
      "persil",
      "Épicerie"
    ],
    "persil frais": [
      "persil",
      "Fruits & Légumes"
    ],
    "persil frisé": [
      "persil",
      "Fruits & Légumes"
    ],
    "persillade": [
      "persillade",
      "Épicerie"
    ],
    "persillades": [
      "persillade",
      "Épicerie"
    ],
    "petit salé": [
      "petit salé",
      "Charcuterie / Traiteur"
    ],
    "petites quiches": [
      "quiche",
      "Charcuterie / Traiteur"
    ],
    "petits fours": [
      "petit four",
      "Charcuterie / Traiteur"
    ],
    "petits pois": [
      "petit pois",
      "Épicerie"
    ],
    "pignon": [
      "pignon",
      "Épicerie"
    ],
    "pignons": [
      "pignon",
      "Épicerie"
    ],
    "piment": [
      "piment",
      "Épicerie"
    ],
    "piments": [
      "piment",
      "Épicerie"
    ],
    "pistache": [
      "pistache",
      "Épicerie"
    ],
    "pistaches": [
      "pistache",
      "Épicerie"
    ],
    "pizza": [
      "pizza",
      "Charcuterie / Traiteur"
    ],
    "pizzas": [
      "pizza",
      "Charcuterie / Traiteur"
    ],
    "plat cuisiné": [
      "plat préparé",
      "Charcuterie / Traiteur"
    ],
    "plat familial": [
      "plat préparé",
      "Charcuterie / Traiteur"
    ],
    "plat individuel": [
      "plat préparé",
      "Charcuterie / Traiteur"
    ],
    "plat préparé": [
      "plat préparé",
      "Charcuterie / Traiteur"
    ],
    "plateau apero crudités": [
      "crudités",
      "Fruits & Légumes"
    ],
    "plats cuisinés": [
      "plat préparé",
      "Charcuterie / Traiteur"
    ],
    "pois chiche": [
      "pois chiche",
      "Épicerie"
    ],
    "pois chiches": [
      "pois chiche",
      "Épicerie"
    ],
    "pois chiches au cumin": [
      "pois chiche cuisiné",
      "Épicerie"
    ],
    "poivre": [
      "poivre",
      "Épicerie"
    ],
    "poivres": [
      "poivre",
      "Épicerie"
    ],
    "poivrons grillés": [
      "poivron grillé",
      "Épicerie"
    ],
    "polenta": [
      "polenta",
      "Épicerie"
    ],
    "polentas": [
      "polenta",
      "Épicerie"
    ],
    "pomme de terre fraîche": [
      "pomme de terre",
      "Fruits & Légumes"
    ],
    "pommes dauphine": [
      "pomme dauphine",
      "Surgelés"
    ],
    "pommes de terre dauphine": [
      "pomme dauphine",
      "Surgelés"
    ],
    "pommes de terre etoiles": [
      "pomme de terre préparée",
      "Surgelés"
    ],
    "pommes de terre façon rôtissoire": [
      "pomme de terre rôtie",
      "Surgelés"
    ],
    "pommes de terre fraîches": [
      "pomme de terre",
      "Fruits & Légumes"
    ],
    "pommes de terre rissolées": [
      "pomme de terre rissolée",
      "Surgelés"
    ],
    "pommes duchesse": [
      "pomme duchesse",
      "Surgelés"
    ],
    "pommes noisette": [
      "pomme noisette",
      "Surgelés"
    ],
    "pommes noisettes": [
      "pomme noisette",
      "Surgelés"
    ],
    "pommes rissolées": [
      "pommes rissolées",
      "Surgelés"
    ],
    "pont l evêque": [
      "pont-l'évêque",
      "Frais / Crèmerie"
    ],
    "pont l évêque": [
      "pont-l'évêque",
      "Frais / Crèmerie"
    ],
    "pont l évêques": [
      "pont-l'évêque",
      "Frais / Crèmerie"
    ],
    "poudre à lever": [
      "levure chimique",
      "Épicerie"
    ],
    "poulet": [
      "poulet",
      "Boucherie / Poisson"
    ],
    "poulet sauce": [
      "poulet cuisiné",
      "Charcuterie / Traiteur"
    ],
    "poulets": [
      "poulet",
      "Boucherie / Poisson"
    ],
    "pruneau": [
      "pruneau",
      "Épicerie"
    ],
    "pruneaux": [
      "pruneau",
      "Épicerie"
    ],
    "préfou": [
      "préfou",
      "Charcuterie / Traiteur"
    ],
    "préfous": [
      "préfou",
      "Charcuterie / Traiteur"
    ],
    "préparation abricot": [
      "dessert aux fruits",
      "Épicerie"
    ],
    "préparation aux pois chiches cuits": [
      "tartinable de pois chiche",
      "Charcuterie / Traiteur"
    ],
    "préparation banana bread": [
      "préparation pour dessert",
      "Épicerie"
    ],
    "préparation brownie": [
      "préparation pour dessert",
      "Épicerie"
    ],
    "préparation cake": [
      "préparation pour dessert",
      "Épicerie"
    ],
    "préparation cannelés": [
      "préparation pour dessert",
      "Épicerie"
    ],
    "préparation cookies": [
      "préparation pour dessert",
      "Épicerie"
    ],
    "préparation crème": [
      "préparation pour dessert",
      "Épicerie"
    ],
    "préparation crêpes": [
      "préparation pour dessert",
      "Épicerie"
    ],
    "préparation figue": [
      "dessert aux fruits",
      "Épicerie"
    ],
    "préparation flan": [
      "préparation pour dessert",
      "Épicerie"
    ],
    "préparation fondant": [
      "préparation pour dessert",
      "Épicerie"
    ],
    "préparation gâteau": [
      "préparation pour dessert",
      "Épicerie"
    ],
    "préparation mousse": [
      "préparation pour dessert",
      "Épicerie"
    ],
    "préparation muffins": [
      "préparation pour dessert",
      "Épicerie"
    ],
    "préparation pour crème": [
      "préparation pour dessert",
      "Épicerie"
    ],
    "préparation pour crêpes": [
      "préparation pour dessert",
      "Épicerie"
    ],
    "préparation pour gâteau": [
      "préparation pour dessert",
      "Épicerie"
    ],
    "préparation pour gâteaux": [
      "préparation pour dessert",
      "Épicerie"
    ],
    "préparation pour skyr à base de ferment": [
      "ferment lactique",
      "Épicerie"
    ],
    "préparation pour skyr à base de ferments": [
      "ferment lactique",
      "Épicerie"
    ],
    "préparation pudding": [
      "préparation pour dessert",
      "Épicerie"
    ],
    "prêt à manger pickers onion rings": [
      "beignet d'oignon",
      "Surgelés"
    ],
    "pulpe de tomate": [
      "pulpe de tomate",
      "Épicerie"
    ],
    "purée": [
      "purée",
      "Épicerie"
    ],
    "purée de tomate": [
      "purée de tomates",
      "Épicerie"
    ],
    "purée de tomates": [
      "purée de tomates",
      "Épicerie"
    ],
    "purée fraîche": [
      "purée",
      "Charcuterie / Traiteur"
    ],
    "purées": [
      "purée",
      "Épicerie"
    ],
    "pâte d amandes": [
      "pâte d'amande",
      "Épicerie"
    ],
    "pâte de curry": [
      "pâte de curry",
      "Épicerie"
    ],
    "pâte de fruits": [
      "pâte de fruits",
      "Épicerie"
    ],
    "pâte brisée": [
      "pâte brisée",
      "Frais / Crèmerie"
    ],
    "pâte de pralin": [
      "pâte de pralin",
      "Épicerie"
    ],
    "pâte feuilletée": [
      "pâte feuilletée",
      "Frais / Crèmerie"
    ],
    "pâte miso": [
      "miso",
      "Épicerie"
    ],
    "pâte à pizza": [
      "pâte à pizza",
      "Frais / Crèmerie"
    ],
    "pâte à sucre": [
      "pâte à sucre",
      "Épicerie"
    ],
    "pâte à tartiner": [
      "pâte à tartiner",
      "Épicerie"
    ],
    "pâtes": [
      "pâtes",
      "Épicerie"
    ],
    "pâtes brisées": [
      "pâte brisée",
      "Frais / Crèmerie"
    ],
    "pâtes feuilletées": [
      "pâte feuilletée",
      "Frais / Crèmerie"
    ],
    "pâtes fraiches": [
      "pâte fraîche",
      "Frais / Crèmerie"
    ],
    "pâtes fraîches": [
      "pâte fraîche",
      "Frais / Crèmerie"
    ],
    "pâtes à pizza": [
      "pâte à pizza",
      "Frais / Crèmerie"
    ],
    "pâtisseries à garnir choux": [
      "chou à garnir",
      "Épicerie"
    ],
    "pâté": [
      "pâté",
      "Charcuterie / Traiteur"
    ],
    "pâtés": [
      "pâté",
      "Charcuterie / Traiteur"
    ],
    "pépites apéro": [
      "bouchée apéritive",
      "Charcuterie / Traiteur"
    ],
    "pépites chocolat": [
      "pépite de chocolat",
      "Épicerie"
    ],
    "pépites de caramel": [
      "pépite de caramel",
      "Épicerie"
    ],
    "pépites de chocolat": [
      "pépite de chocolat",
      "Épicerie"
    ],
    "quart maroilles": [
      "maroilles",
      "Frais / Crèmerie"
    ],
    "quenelle": [
      "quenelle",
      "Charcuterie / Traiteur"
    ],
    "quenelles": [
      "quenelle",
      "Charcuterie / Traiteur"
    ],
    "queues de crevettes": [
      "crevette",
      "Boucherie / Poisson"
    ],
    "queues de gambas": [
      "gambas",
      "Boucherie / Poisson"
    ],
    "quiche": [
      "quiche",
      "Charcuterie / Traiteur"
    ],
    "quiches": [
      "quiche",
      "Charcuterie / Traiteur"
    ],
    "quinoa": [
      "quinoa",
      "Épicerie"
    ],
    "quinoa rouge": [
      "quinoa rouge",
      "Épicerie"
    ],
    "quinoa royal carottes": [
      "quinoa cuisiné",
      "Épicerie"
    ],
    "quinoa royal tomates": [
      "quinoa cuisiné",
      "Épicerie"
    ],
    "quinoas": [
      "quinoa",
      "Épicerie"
    ],
    "raifort": [
      "raifort",
      "Épicerie"
    ],
    "raisin sec": [
      "raisin sec",
      "Épicerie"
    ],
    "raisins blonds": [
      "raisin sec",
      "Épicerie"
    ],
    "raisins secs": [
      "raisin sec",
      "Épicerie"
    ],
    "ramen": [
      "ramen",
      "Épicerie"
    ],
    "ramens": [
      "ramen",
      "Épicerie"
    ],
    "ratatouille": [
      "ratatouille",
      "Épicerie"
    ],
    "ratatouilles": [
      "ratatouille",
      "Épicerie"
    ],
    "ravioli": [
      "ravioli",
      "Épicerie"
    ],
    "raviolis": [
      "ravioli",
      "Épicerie"
    ],
    "reblochon": [
      "reblochon",
      "Frais / Crèmerie"
    ],
    "reblochons": [
      "reblochon",
      "Frais / Crèmerie"
    ],
    "rillettes": [
      "rillettes",
      "Charcuterie / Traiteur"
    ],
    "riste d aubergines": [
      "aubergine cuisinée",
      "Épicerie"
    ],
    "riz": [
      "riz",
      "Épicerie"
    ],
    "riz au lait": [
      "riz au lait",
      "Frais / Crèmerie"
    ],
    "riz basmati": [
      "riz basmati",
      "Épicerie"
    ],
    "riz poulet": [
      "riz cuisiné",
      "Épicerie"
    ],
    "riz rond": [
      "riz rond",
      "Épicerie"
    ],
    "riz à la mexicaine": [
      "riz cuisiné",
      "Épicerie"
    ],
    "rizs": [
      "riz",
      "Épicerie"
    ],
    "rocamadour": [
      "rocamadour",
      "Frais / Crèmerie"
    ],
    "rocamadours": [
      "rocamadour",
      "Frais / Crèmerie"
    ],
    "romarin": [
      "romarin",
      "Épicerie"
    ],
    "romarins": [
      "romarin",
      "Épicerie"
    ],
    "rosette": [
      "rosette",
      "Charcuterie / Traiteur"
    ],
    "rosettes": [
      "rosette",
      "Charcuterie / Traiteur"
    ],
    "rösti": [
      "rösti",
      "Surgelés"
    ],
    "röstis": [
      "rösti",
      "Surgelés"
    ],
    "sablé": [
      "sablé",
      "Épicerie"
    ],
    "sablés": [
      "sablé",
      "Épicerie"
    ],
    "safran": [
      "safran",
      "Épicerie"
    ],
    "safrans": [
      "safran",
      "Épicerie"
    ],
    "saindoux": [
      "saindoux",
      "Charcuterie / Traiteur"
    ],
    "saint nectaire": [
      "saint-nectaire",
      "Frais / Crèmerie"
    ],
    "saint nectaires": [
      "saint-nectaire",
      "Frais / Crèmerie"
    ],
    "salade méchouia": [
      "salade méchouia",
      "Épicerie"
    ],
    "salade mélangée": [
      "salade",
      "Fruits & Légumes"
    ],
    "salami": [
      "salami",
      "Charcuterie / Traiteur"
    ],
    "salamis": [
      "salami",
      "Charcuterie / Traiteur"
    ],
    "sandwich": [
      "sandwich",
      "Charcuterie / Traiteur"
    ],
    "sandwichs": [
      "sandwich",
      "Charcuterie / Traiteur"
    ],
    "sauce": [
      "sauce",
      "Épicerie"
    ],
    "sauce aux tomates": [
      "sauce tomate",
      "Épicerie"
    ],
    "sauce barbecue": [
      "sauce barbecue",
      "Épicerie"
    ],
    "sauce pesto": [
      "sauce pesto",
      "Épicerie"
    ],
    "sauce soja": [
      "sauce soja",
      "Épicerie"
    ],
    "sauce tomate": [
      "sauce tomate",
      "Épicerie"
    ],
    "sauce tomates": [
      "sauce tomate",
      "Épicerie"
    ],
    "sauces": [
      "sauce",
      "Épicerie"
    ],
    "saucisse": [
      "saucisse",
      "Charcuterie / Traiteur"
    ],
    "saucisses": [
      "saucisse",
      "Charcuterie / Traiteur"
    ],
    "saucisson": [
      "saucisson",
      "Charcuterie / Traiteur"
    ],
    "saucissons": [
      "saucisson",
      "Charcuterie / Traiteur"
    ],
    "sauge": [
      "sauge",
      "Épicerie"
    ],
    "sauges": [
      "sauge",
      "Épicerie"
    ],
    "saumon": [
      "saumon",
      "Boucherie / Poisson"
    ],
    "saumon fumé": [
      "saumon fumé",
      "Charcuterie / Traiteur"
    ],
    "saumon fumé sauvage": [
      "saumon fumé",
      "Charcuterie / Traiteur"
    ],
    "saumons": [
      "saumon",
      "Boucherie / Poisson"
    ],
    "sel": [
      "sel",
      "Épicerie"
    ],
    "sels": [
      "sel",
      "Épicerie"
    ],
    "semoule": [
      "semoule",
      "Épicerie"
    ],
    "semoule au lait": [
      "semoule au lait",
      "Frais / Crèmerie"
    ],
    "semoules": [
      "semoule",
      "Épicerie"
    ],
    "shirataki": [
      "shirataki",
      "Épicerie"
    ],
    "shot de gingembre": [
      "jus de gingembre",
      "Frais / Crèmerie"
    ],
    "sirop": [
      "sirop",
      "Épicerie"
    ],
    "sirops": [
      "sirop",
      "Épicerie"
    ],
    "skyr": [
      "skyr",
      "Frais / Crèmerie"
    ],
    "skyrs": [
      "skyr",
      "Frais / Crèmerie"
    ],
    "snack intense nacho": [
      "chips",
      "Épicerie"
    ],
    "snack party mix bretzels": [
      "bretzel",
      "Épicerie"
    ],
    "sorbet": [
      "sorbet",
      "Surgelés"
    ],
    "sorbets": [
      "sorbet",
      "Surgelés"
    ],
    "soubressade": [
      "soubressade",
      "Charcuterie / Traiteur"
    ],
    "soubressades": [
      "soubressade",
      "Charcuterie / Traiteur"
    ],
    "soupe": [
      "soupe",
      "Épicerie"
    ],
    "soupes": [
      "soupe",
      "Épicerie"
    ],
    "spaghetti": [
      "spaghetti",
      "Épicerie"
    ],
    "spaghettis": [
      "spaghetti",
      "Épicerie"
    ],
    "spéculoos": [
      "spéculoos",
      "Épicerie"
    ],
    "sucre": [
      "sucre",
      "Épicerie"
    ],
    "sucre gélifiant": [
      "sucre gélifiant",
      "Épicerie"
    ],
    "sucre vaniliné": [
      "sucre vanilliné",
      "Épicerie"
    ],
    "sucre vanilliné": [
      "sucre vanilliné",
      "Épicerie"
    ],
    "sucre vanillé": [
      "sucre vanillé",
      "Épicerie"
    ],
    "sucre à la vanille": [
      "sucre vanillé",
      "Épicerie"
    ],
    "sucres": [
      "sucre",
      "Épicerie"
    ],
    "sélégerme": [
      "germe de blé",
      "Épicerie"
    ],
    "tablette chocolat": [
      "chocolat",
      "Épicerie"
    ],
    "tablette de chocolat": [
      "chocolat",
      "Épicerie"
    ],
    "tablette de chocolat noir dessert": [
      "chocolat noir dessert",
      "Épicerie"
    ],
    "tablettes de chocolat": [
      "chocolat",
      "Épicerie"
    ],
    "taboulé": [
      "taboulé",
      "Charcuterie / Traiteur"
    ],
    "taboulés": [
      "taboulé",
      "Charcuterie / Traiteur"
    ],
    "tagliatelle": [
      "tagliatelle",
      "Épicerie"
    ],
    "tagliatelles": [
      "pâtes",
      "Épicerie"
    ],
    "takis blue heat": [
      "chips",
      "Épicerie"
    ],
    "tapenade": [
      "tapenade",
      "Épicerie"
    ],
    "tapenades": [
      "tapenade",
      "Épicerie"
    ],
    "tapioca": [
      "tapioca",
      "Épicerie"
    ],
    "tapiocas": [
      "tapioca",
      "Épicerie"
    ],
    "tarama": [
      "tarama",
      "Charcuterie / Traiteur"
    ],
    "taramas": [
      "tarama",
      "Charcuterie / Traiteur"
    ],
    "tartelettes avocat": [
      "tartelette salée",
      "Charcuterie / Traiteur"
    ],
    "tartes flambées": [
      "tarte flambée",
      "Charcuterie / Traiteur"
    ],
    "tartinable": [
      "tartinable",
      "Charcuterie / Traiteur"
    ],
    "tartinables": [
      "tartinable",
      "Charcuterie / Traiteur"
    ],
    "tartine": [
      "tartine",
      "Épicerie"
    ],
    "tartines": [
      "tartine",
      "Épicerie"
    ],
    "tendre poulet": [
      "poulet cuisiné",
      "Charcuterie / Traiteur"
    ],
    "tendres cœurs nappes chocolat": [
      "biscuit moelleux",
      "Épicerie"
    ],
    "terrine": [
      "terrine",
      "Charcuterie / Traiteur"
    ],
    "terrines": [
      "terrine",
      "Charcuterie / Traiteur"
    ],
    "thon": [
      "thon",
      "Boucherie / Poisson"
    ],
    "thon au naturel": [
      "thon",
      "Épicerie"
    ],
    "thon entier": [
      "thon en conserve",
      "Épicerie"
    ],
    "thon entier blanc": [
      "thon en conserve",
      "Épicerie"
    ],
    "thon à l huile": [
      "thon",
      "Épicerie"
    ],
    "thons": [
      "thon",
      "Boucherie / Poisson"
    ],
    "thym": [
      "thym",
      "Épicerie"
    ],
    "thyms": [
      "thym",
      "Épicerie"
    ],
    "thé": [
      "thé",
      "Épicerie"
    ],
    "thés": [
      "thé",
      "Épicerie"
    ],
    "toasts fins": [
      "toast",
      "Épicerie"
    ],
    "tofu": [
      "tofu",
      "Frais / Crèmerie"
    ],
    "tofus": [
      "tofu",
      "Frais / Crèmerie"
    ],
    "tomate séchée": [
      "tomate séchée",
      "Épicerie"
    ],
    "tomates pelées": [
      "tomate pelée",
      "Épicerie"
    ],
    "tomates pulpe": [
      "pulpe de tomate",
      "Épicerie"
    ],
    "tomates séchées": [
      "tomate séchée",
      "Épicerie"
    ],
    "tomme": [
      "tomme",
      "Frais / Crèmerie"
    ],
    "tommes": [
      "tomme",
      "Frais / Crèmerie"
    ],
    "trio de fruits de mer": [
      "fruits de mer",
      "Boucherie / Poisson"
    ],
    "truffes au chocolat": [
      "chocolat",
      "Épicerie"
    ],
    "truite": [
      "truite",
      "Boucherie / Poisson"
    ],
    "truite fumée": [
      "truite fumée",
      "Charcuterie / Traiteur"
    ],
    "truites": [
      "truite",
      "Boucherie / Poisson"
    ],
    "tzatziki": [
      "tzatziki",
      "Charcuterie / Traiteur"
    ],
    "tzatzikis": [
      "tzatziki",
      "Charcuterie / Traiteur"
    ],
    "vermicelle": [
      "vermicelle",
      "Épicerie"
    ],
    "vermicelles": [
      "vermicelle",
      "Épicerie"
    ],
    "viande de boeuf": [
      "bœuf",
      "Boucherie / Poisson"
    ],
    "vinaigne balsamique": [
      "vinaigre balsamique",
      "Épicerie"
    ],
    "vinaigre": [
      "vinaigre",
      "Épicerie"
    ],
    "vinaigre balsamique": [
      "vinaigre balsamique",
      "Épicerie"
    ],
    "vinaigre de riz": [
      "vinaigre de riz",
      "Épicerie"
    ],
    "vinaigre de vin": [
      "vinaigre de vin",
      "Épicerie"
    ],
    "vinaigres": [
      "vinaigre",
      "Épicerie"
    ],
    "vinaigrette": [
      "vinaigrette",
      "Épicerie"
    ],
    "vinaigrettes": [
      "vinaigrette",
      "Épicerie"
    ],
    "wrap proteiené": [
      "wrap",
      "Épicerie"
    ],
    "yaourt": [
      "yaourt",
      "Frais / Crèmerie"
    ],
    "yaourts": [
      "yaourt",
      "Frais / Crèmerie"
    ],
    "échalote": [
      "échalote",
      "Fruits & Légumes"
    ],
    "échalotes": [
      "échalote",
      "Fruits & Légumes"
    ],
    "écrasé de pommes de terre": [
      "purée",
      "Charcuterie / Traiteur"
    ],
    "édulcorant": [
      "édulcorant",
      "Épicerie"
    ],
    "édulcorants": [
      "édulcorant",
      "Épicerie"
    ],
    "émincés de saumon fumé": [
      "saumon fumé",
      "Charcuterie / Traiteur"
    ],
    "épaississant": [
      "épaississant",
      "Épicerie"
    ],
    "épaississants": [
      "épaississant",
      "Épicerie"
    ],
    "épice": [
      "épice",
      "Épicerie"
    ],
    "épices": [
      "épice",
      "Épicerie"
    ],
    "époisses": [
      "époisses",
      "Frais / Crèmerie"
    ]
  }
};
// Fin du dictionnaire généré

const regles = new Map(Object.entries(donnees.regles));
const normaliser = s => String(s ?? "").normalize("NFKC").toLowerCase()
    .replace(/[^\p{L}\p{N}_]+/gu, " ").trim();
const forme = s => normaliser(s).replaceAll("œ", "oe").normalize("NFD").replace(/\p{M}/gu, "");
const radical = s => s.length > 3 && s.endsWith("s") ? s.slice(0, -1) : s;
const obtenir = (obj, cle, defaut) => Object.hasOwn(obj, cle) ? obj[cle] : defaut;

function classer(p) {
    const libelle = p.libelle || p.libelle_brut || "";
    const ligne = {...p, libelle, mot_cle_matching:null, rayon:null, decision:"sans règle"};
    if (p.statut === "exclu") return {...ligne, decision:"exclu"};
    const titre = normaliser(libelle);
    const mots = titre.split(" ");
    for (let n = Math.min(donnees.max, mots.length); n > 0; n--) {
        const regle = regles.get(mots.slice(0,n).join(" "));
        if (!regle) continue;
        let [mot,rayon] = regle;
        const lib = forme(titre);
        if (mot === "beurre" && /\bdemi sel\b/.test(lib)) mot = "beurre demi-sel";
        if (mot === "lait concentré" && /\bsucre\b/.test(lib) &&
            !/\b(non|sans) sucre\b|\b(chocolat|cacao|vanille|caramel)\b/.test(lib)) mot = "lait concentré sucré";
        if (/(^| )(surgelées?|surgelés?|mccain|findus)( |$)/u.test(titre)) rayon = "Surgelés";
        else if (/(^| )(en conserve|appertisé|déshydratée?|lyophilisé)( |$)/u.test(titre)) rayon = "Épicerie";
        return {...ligne, mot_cle_matching:mot, rayon,
            decision:donnees.provisoires.includes(mot) ? "à confirmer" : "proposé"};
    }
    return ligne;
}

const filtresNature = new Map(Object.entries(donnees.nature).map(([nom,[exclure,preferences]]) =>
    [nom, {exclure:new RegExp(exclure), preferences:preferences.map(m => new RegExp(m))}]));

function preparer(produits) {
    const catalogue = produits.map(classer);
    const index = catalogue.filter(p => p.decision === "proposé" && (p.statut ?? "retenu") === "retenu")
        .map(p => ({p, mot:forme(p.mot_cle_matching), titre:forme(p.libelle).split(" ").map(radical)}));
    function rechercher(requete) {
        // Ne retirer le conditionnement que pour des pâtes à dérouler identifiées.
        const nom = forme(requete)
            .replace(/^(?:rouleaux? (?:de )?)?pates? (feuilletee|brisee)s?(?= |$)/, "pate $1")
            .replace(/^(?:rouleaux? (?:de )?)?pates? a pizza(?= |$)/, "pate a pizza");
        const exacts = [], alternatives = [];
        if (!nom) return {exacts, alternatives};
        const candidats = new Set([obtenir(donnees.alias,nom,nom)]);
        if (/(s|aux|eux)$/.test(nom)) candidats.add(nom.slice(0,-1));
        const mots = nom.split(" ");
        const termes = mots.map(radical);
        if (mots.length === 2 && mots.every(m => m.endsWith("s"))) candidats.add(termes.join(" "));
        for (const k of [...candidats]) {
            for (const v of obtenir(donnees.familles,k,[])) candidats.add(v);
        }
        for (const {p,mot,titre} of index) {
            if (candidats.has(mot)) exacts.push(p);
            else if (nom === "sucre vanille" && mot === "sucre vanilline") alternatives.push(p);
            else if (termes.length > 1 && (radical(mot) === termes[0] ||
                     (mot.startsWith("pate ") && nom.startsWith(mot + " ")))) {
                if (termes.every((m,i) => titre[i] === m) ||
                    (nom === "beurre doux" && titre.includes("doux") &&
                     !titre.some(m => ["sel","sale","demi"].includes(m)))) exacts.push(p);
            }
        }
        const filtre = termes[0] === "riz" && termes.length > 1 ? null : filtresNature.get(termes[0]);
        if (!filtre || (termes[0] === "saucisse" && ["seche","sechee","apero"].includes(termes[1])) ||
            termes.slice(1).some(t =>
            ["cocktail","semoule","poudre","conserve","cuite","rapee","frit","frite"].includes(t)))
            return {exacts, alternatives};
        const notes = [];
        for (const p of exacts) {
            const titre = forme(p.libelle + " " + (p.conditionnement || p.format || ""));
            if (filtre.exclure.test(titre)) continue;
            const i = filtre.preferences.findIndex(r => r.test(titre));
            notes.push({p, rang:i < 0 ? filtre.preferences.length : i, titre, id:String(p.ean || p.id || "")});
        }
        const comparer = (a,b) => a < b ? -1 : a > b ? 1 : 0;
        notes.sort((a,b) => a.rang-b.rang || comparer(a.titre,b.titre) || comparer(a.id,b.id));
        return {exacts:notes.map(n => n.p), alternatives};
    }
    return {catalogue, rechercher};
}
const api = Object.freeze({classer, preparer});
if (typeof module !== "undefined" && module.exports) module.exports = api;
else racine.MoteurLocal = api;
})(globalThis);
