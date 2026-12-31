"""Prototype hors ligne. Les références de test ne participent pas au classement."""
from collections import Counter
import json
import re
import unicodedata
from classification_locale import DOSSIER, EP, FR, FL, TR, BP, SU, INDEX, normaliser

SORTIE = DOSSIER / "etape20"
REGLES = {
    EP: {
        "huile d'olive": "huile d'olive|huile vierge d'olive",
        "huile de coco": "huile vierge de coco|huile de coco",
        "huile de sésame": "huile vierge de sésame", "huile de colza": "huile de colza",
        "huile d'arachide": "huile d'arachide", "huile de truffe": "huile de truffe",
        "noix de coco": "noix de coco", "noix de muscade": "noix de muscade",
        "lait de coco": "lait de coco", "crème de coco": "aide culinaire crème de coco",
        "purée de tomates": "purée de tomate|purée de tomates",
        "riz rond": "riz rond", "riz basmati": "riz basmati", "riz cuisiné": "riz poulet|riz à la mexicaine",
        "haricot vert": "haricots verts", "haricot blanc": "haricots blancs|mogette",
        "vinaigre balsamique": "vinaigre balsamique|vinaigne balsamique",
        "vinaigre de riz": "vinaigre de riz", "vinaigre de vin": "vinaigre de vin",
        "sucre vanillé": "sucre vanillé|sucre à la vanille",
        "sucre vanilliné": "sucre vaniliné|sucre vanilliné",
        "sucre gélifiant": "sucre gélifiant", "levure chimique": "levure chimique",
        "levure de boulanger": "levure boulangère|levure sèche active",
        "pâte de pralin": "pâte de pralin", "perles du Japon": "perles du japon",
        "préparation pour dessert": "préparation banana bread|préparation pour gâteaux",
        "colorant alimentaire": "colorant alimentaire", "pépite de caramel": "pépites de caramel",
        "extrait de café": "extrait naturel café", "dessert aux fruits": "préparation abricot|préparation figue",
        "confit d'abricot": "confit abricots", "confit au sauternes": "confit au sauternes",
        "biscuit": "florentin chocolat", "donut": "doonuts", "gâteau": "p'tit savane",
        "ferment lactique": "préparation pour skyr à base de ferment|préparation pour skyr à base de ferments",
        "lait de coco": "lait de coco|aide culinaire bio lait de coco",
        "farine de blé": "farine de blé", "gousse de vanille": "gousse de vanille",
        "chocolat noir dessert": "tablette de chocolat noir dessert",
        "girolle": "girolles", "biscuit moelleux": "tendres cœurs nappes chocolat",
        "boisson à la poire": "boisson poire", "bouquet garni": "bouquet garni",
        "menthe": "menthe ducros", "germe de blé": "germe de blé|sélégerme",
        "morille": "morilles", "aubergine cuisinée": "aubergines à la provençale|riste d'aubergines",
        "lupin": "lupins", "edamame": "légume edamane", "raifort": "raifort",
        "kimchi": "kimchi", "shirataki": "shirataki", "légumes grillés": "mélange de légumes grillés",
        "fruit sec": "mélange rouge le classique fruits secs|mélange noix nobles",
        "bretzel": "snack party mix bretzels", "chips": "snack intense nacho|takis blue heat",
        "kit tacos": "kit taco", "kit bo bun": "kit bo bun", "wrap": "wrap proteiené",
        "assaisonnement": "papillotes poulet", "fixateur pour chantilly": "fixateur pour crème chantilly",
        "chou à garnir": "pâtisseries à garnir choux", "salade méchouia": "salade méchouia",
        "jus de citron vert": "jus de citron vert", "thon en conserve": "thon entier blanc",
    },
    TR: {
        "coquille saint-jacques": "coquilles saint jacques|coquilles st jacques",
        "lardon fumé": "lardons fumés",
        "poulet cuisiné": "poulet sauce|tendre poulet", "petit salé": "petit salé",
        "bouchée apéritive": "mini bouchées|bouchées apéritives|pépites apéro",
        "petit four": "petits fours", "brioche apéritive": "mini brioches apéro",
        "cassolette": "cassolettes", "tartelette salée": "tartelettes avocat",
        "croque pané": "croques baby|croques de pommes de terre",
        "plat préparé": "pasta all", "galette végétale": "crousti pané légumes|crousti pané legumes",
        "tartinable de pois chiche": "préparation aux pois chiches cuits",
        "escargot préparé": "escargots belle grosseur",
    },
    SU: {"beignet d'oignon": "crispy onion rings|prêt à manger pickers onion rings",
         "bouchée au fromage": "nacho cheese triangles"},
    FR: {"alternative végétale au beurre": "alternative 100% végétale au beurre",
         "spécialité à tartiner": "a tartiner végétal", "crème de soja": "aide culinaire soja",
         "île flottante": "desserts ile gourmande", "fondant au chocolat": "coeur fondant chocolat",
         "dessert au chocolat": "dessert royal au chocolat", "macaron": "macarons",
         "emmental râpé": "emmental râpé|fromage râpé emmental",
         "fromage de chèvre": "fromage de chèvre|dés de fromage de chèvre",
         "dés de fromages mélangés": "dés de fromage de chèvre basilic et mimolette",
         "emmental en dés": "dés de fromage emmental", "fromage râpé": "fromage râpé",
         "cheddar râpé": "fromage râpé cheddar", "gruyère râpé": "fromage râpé gruyère",
         "pâte fraîche": "pâtes fraîches|pâtes fraiches", "jus de gingembre": "shot de gingembre"},
    FL: {"pomme de terre": "pomme de terre fraîche|pommes de terre fraîches",
         "citron jaune": "citron jaune"},
    BP: {"saint-jacques": "noix de st jacques|noix de saint jacques"},
}


def forme(t):
    t = normaliser(t).replace("œ", "oe")
    return "".join(x for x in unicodedata.normalize("NFD", t) if not unicodedata.combining(x))


def dictionnaire():
    d = dict(INDEX)
    for rayon, regles in REGLES.items():
        for mot, noms in regles.items():
            for nom in noms.split("|"):
                d[normaliser(nom)] = (mot.lower(), rayon)
    return d


MOTS = dictionnaire()
LONGUEUR = max(len(k.split()) for k in MOTS)
EQUIVALENTS = {
    "noix de saint jacques": "saint jacques", "noix de st jacques": "saint jacques",
    "puree de tomate": "puree de tomates", "herbe de provence": "herbes de provence",
    "beurre de cacahuetes": "beurre de cacahuete", "pepites de chocolat": "pepite de chocolat",
    "filet de poulet": "poulet", "filets de poulet": "poulet", "oeufs": "oeuf",
    "pave de saumon": "saumon", "paves de saumon": "saumon",
}
SOUS_TYPES = {
    "lardon": {"lardon fume"}, "citron": {"citron jaune"},
    "riz": {"riz basmati", "riz rond"}, "farine": {"farine de ble"},
    "emmental": {"emmental rape","emmental en des"}, "vanille": {"gousse de vanille"},
    "chocolat": {"chocolat noir dessert"},
    "huile": {"huile d olive","huile de colza","huile de sesame","huile de coco","huile d arachide"},
}


def correspondances(requete, produits):
    """Comparaison des expressions entières, sans remonter aux ingrédients d'un plat."""
    nom = forme(requete)
    if not nom:
        return []
    candidats = {EQUIVALENTS.get(nom, nom)}
    if nom.endswith("s"):
        candidats.add(nom[:-1])
    if nom.endswith(("aux","eux")):
        candidats.add(nom[:-1])
    mots = nom.split()
    if len(mots) == 2 and all(m.endswith("s") for m in mots):
        candidats.add(" ".join(m[:-1] for m in mots))
    for terme in list(candidats):
        candidats.update(SOUS_TYPES.get(terme, set()))
    return [p["ean"] for p in produits if p["mot_cle_matching"] and
            forme(p["mot_cle_matching"]) in candidats]


def enrichir(p):
    """Seconde passe expérimentale après examen des erreurs."""
    if p["statut"] == "exclu":
        return p
    titre = forme(p["libelle"])
    if re.match(r"^(quinoa royal|pois chiches) (tomates|carottes|au cumin)\b", titre):
        return dict(p, mot_cle_matching=p["mot_cle_matching"]+" cuisiné",rayon=EP)
    if titre.startswith("thon entier"):
        return dict(p, mot_cle_matching="thon en conserve",rayon=EP)
    return p


def recherche_precisee(requete, produits):
    """Compléter un mot générique uniquement au début du libellé."""
    ids = set(correspondances(requete, produits))
    demande = forme(requete)
    def radical(m):
        return m[:-1] if len(m)>3 and m.endswith("s") else m
    termes = [radical(m) for m in demande.split()]
    for p in produits:
        if not p["mot_cle_matching"] or not termes:
            continue
        mot = forme(p["mot_cle_matching"])
        if demande == "thon" and mot == "thon en conserve":
            ids.add(p["ean"])
        if len(termes) < 2 or radical(mot) != termes[0]:
            continue
        titre = [radical(m) for m in forme(p["libelle"]).split()]
        if titre[:len(termes)] == termes:
            ids.add(p["ean"])
    return sorted(ids)


def classer(p):
    resultat = {k:p[k] for k in ("ean","statut","libelle")}
    if p["statut"] == "exclu":
        return dict(resultat, mot_cle_matching=None, rayon=None, decision="exclu")
    titre = normaliser(p["libelle"])
    mots = titre.split()
    for n in range(min(LONGUEUR,len(mots)), 0, -1):
        debut = " ".join(mots[:n])
        if debut in MOTS:
            mot, rayon = MOTS[debut]
            if re.search(r"\b(surgelées?|surgelés?|mccain|findus)\b", titre):
                rayon = SU
            elif re.search(r"\b(en conserve|appertisé|déshydratée?|lyophilisé)\b", titre):
                rayon = EP
            return dict(resultat, mot_cle_matching=mot, rayon=rayon, prefixe=debut, decision="proposé")
    return dict(resultat, mot_cle_matching=None, rayon=None, decision="sans règle")


def analyse():
    source = json.loads((DOSSIER/"simulation-directe/resultats.json").read_text(encoding="utf-8"))
    lignes = [classer(p) for p in source["produits"]]
    stats = Counter((p["statut"],p["decision"]) for p in lignes)
    SORTIE.mkdir(exist_ok=True)
    (SORTIE/"classification.json").write_text(json.dumps(lignes,ensure_ascii=False,indent=2),encoding="utf-8")
    print(stats)
    return lignes


if __name__ == "__main__":
    analyse()
