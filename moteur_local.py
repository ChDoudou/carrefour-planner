"""Moteur expérimental autonome, sans dépendance au site ou aux services."""
import json
import re
from pathlib import Path
from classification_locale import FL
from classification_recettes import (MOTS, EQUIVALENTS, SOUS_TYPES, EP, FR, TR, SU,
                                      normaliser, forme)

REGLES = dict(MOTS)
for mot, rayon, titres in [
    ("pâte feuilletée", FR, ["pâtes feuilletées"]),
    ("pâte brisée", FR, ["pâte brisée", "pâtes brisées"]),
    ("pâte à pizza", FR, ["pâte à pizza", "pâtes à pizza"]),
    ("carotte", FL, ["carotte", "carottes"]),
    ("oignon", FL, ["oignon", "oignons"]),
    ("oignon semoule", EP, ["oignons semoule"]),
    ("chips", EP, ["explosions thaï curry croky"]),
    ("barre nutritionnelle", EP, ["complément alimentaire barre"]),
    ("assortiment italien", TR, ["assortiment italienne"]),
    ("pavé au poivre", TR, ["pavé au poivre"]),
    ("curry cuisiné", EP, ["curry thaï lentilles", "curry de lentilles", "curry de poulet",
                          "curry de légumes", "curry de pois chiches"]),
    ("quinoa cuisiné", EP, ["quinoa royal tomates","quinoa royal carottes"]),
    ("pois chiche cuisiné", EP, ["pois chiches au cumin"]),
    ("thon en conserve", EP, ["thon entier"]),
    ("noix de coco râpée", EP, ["noix de coco râpée"]),
    ("sucre vanilliné", EP, ["sucre vanilliné","sucre vaniliné"]),
    ("sauce soja", EP, ["sauce soja"]),
    ("amande effilée", EP, ["amandes effilées", "amandes grillées effilées"]),
    ("beurre demi-sel", FR, ["beurre demi-sel"]),
    ("gruyère râpé", FR, ["gruyère râpé", "fromage râpé gruyère"]),
]:
    for titre in titres:
        REGLES[normaliser(titre)] = (mot, rayon)

PROVISOIRES = {"assortiment italien", "pavé au poivre"}
ALIAS = dict(EQUIVALENTS)
ALIAS.update({"thon": "thon en conserve", "sucre vaniline": "sucre vanilline",
              "fromage rape gruyere": "gruyere rape", "amandes effilees": "amande effilee"})
FAMILLES = {k:sorted(v) for k,v in SOUS_TYPES.items()}
FAMILLES.update({"gruyere":["gruyere rape"], "amande":["amande effilee"],
                 "lait concentre":["lait concentre sucre"],
                 "beurre":["beurre demi sel"], "noix de coco":["noix de coco rapee"]})
MAX = max(len(k.split()) for k in REGLES)


def classer(p):
    libelle = p.get("libelle") or p.get("libelle_brut") or ""
    resultat = dict(p, libelle=libelle, mot_cle_matching=None, rayon=None, decision="sans règle")
    if p.get("statut") == "exclu":
        return dict(resultat, decision="exclu")
    titre = normaliser(libelle)
    mots = titre.split()
    for n in range(min(MAX,len(mots)), 0, -1):
        debut = " ".join(mots[:n])
        if debut not in REGLES:
            continue
        mot, rayon = REGLES[debut]
        lib = forme(titre)
        if mot == "beurre" and re.search(r"\bdemi sel\b", lib):
            mot = "beurre demi-sel"
        if (mot == "lait concentré" and re.search(r"\bsucre\b", lib)
                and not re.search(r"\b(non|sans) sucre\b|\b(chocolat|cacao|vanille|caramel)\b", lib)):
            mot = "lait concentré sucré"
        if re.search(r"\b(surgelées?|surgelés?|mccain|findus)\b", titre):
            rayon = SU
        elif re.search(r"\b(en conserve|appertisé|déshydratée?|lyophilisé)\b", titre):
            rayon = EP
        return dict(resultat, mot_cle_matching=mot, rayon=rayon,
                    decision="à confirmer" if mot in PROVISOIRES else "proposé")
    return resultat


def radical(m):
    return m[:-1] if len(m)>3 and m.endswith("s") else m


# Appliqué seulement lors de la recherche. Le catalogue du mardi reste intact.
FILTRES_NATURE = {
    "riz": (r"\b(micro ondes?|cuisine\w*|fac?on|sauce|cantonais|au lait|precu\w*|2 *(min|mn))\b",
            [r"\b(basmati|long|thai|complet)\b"]),
    "saucisse": (r"\b(cocktails?|aperiti\w*|aperos?|seches?|sechees?|mini|cuisine\w*|plats?|lentilles?|haricots?|"
                 r"pommes? de terre\w*|choucroute|rougail|cassoulet|sauce|puree|riz)\b",
                 [r"\b(montbeliard|toulouse)\b", r"\b(morteau|a cuire|fumees?)\b"]),
    "lentille": (r"\b(aux|avec|cuit\w*|cuisine\w*|plats?|conserve|legumes?|sauce|curry|"
                 r"salade|soupe|lardons?|precuit\w*)\b|\b\d+ *(ml|cl|l)\b",
                 [r"\bvertes?\b", r"\b(blondes?|corail|brunes?|seches?)\b"]),
    "oignon": (r"\b(semoule|poudre|granule\w*|frit\w*|seche\w*|deshydrate\w*|confit\w*|"
               r"caramelise\w*|sauce|vinaigre|soupe)\b", []),
    "carotte": (r"\b(rapee?s?|cuit\w*|cuisine\w*|jus|puree|soupe|salade|rondelles?|"
                r"vinaigrette|sauce|aux|avec)\b", []),
}


def priorite(p, filtre):
    exclure, preferer = filtre
    titre = forme(p["libelle"] + " " + (p.get("conditionnement") or p.get("format") or ""))
    if re.search(exclure, titre):
        return None
    rang = next((i for i, motif in enumerate(preferer) if re.search(motif, titre)), len(preferer))
    return rang, titre, str(p.get("ean") or p.get("id") or "")


def rechercher(requete, catalogue):
    nom = forme(requete)
    # Ne retirer le conditionnement que pour des pâtes à dérouler identifiées.
    nom = re.sub(r"^(?:rouleaux? (?:de )?)?pates? (feuilletee|brisee)s?(?= |$)", r"pate \1", nom)
    nom = re.sub(r"^(?:rouleaux? (?:de )?)?pates? a pizza(?= |$)", "pate a pizza", nom)
    exacts, alternatives = [], []
    if not nom:
        return exacts, alternatives
    candidats = {ALIAS.get(nom,nom)}
    if nom.endswith(("s","aux","eux")):
        candidats.add(nom[:-1])
    termes = [radical(m) for m in nom.split()]
    filtre = FILTRES_NATURE.get(termes[0]) if not set(termes[1:]) & {
        "cocktail", "semoule", "poudre", "conserve", "cuite", "rapee", "frit", "frite"
    } else None
    if termes[0] == "saucisse" and len(termes) > 1 and termes[1] in {"seche", "sechee", "apero"}:
        filtre = None
    if termes[0] == "riz" and len(termes) > 1:
        filtre = None
    tries = []
    if len(termes)==2 and all(m.endswith("s") for m in nom.split()):
        candidats.add(" ".join(termes))
    for k in list(candidats):
        candidats.update(FAMILLES.get(k, []))
    for p in catalogue:
        if p["decision"] != "proposé" or p.get("statut","retenu") != "retenu":
            continue
        mot = forme(p["mot_cle_matching"])
        if nom == "sucre vanille" and mot == "sucre vanilline":
            alternatives.append(p["ean"])
            continue
        correspond = mot in candidats
        if not correspond and len(termes)>1 and (radical(mot)==termes[0] or
                (mot.startswith("pate ") and nom.startswith(mot + " "))):
            titre = [radical(m) for m in forme(p["libelle"]).split()]
            correspond = titre[:len(termes)]==termes or (nom=="beurre doux" and "doux" in titre
                                               and not {"sel","sale","demi"}.intersection(titre))
        if correspond:
            if filtre:
                rang = priorite(p, filtre)
                if rang is not None:
                    tries.append((rang, p["ean"]))
            else:
                exacts.append(p["ean"])
    if filtre:
        exacts = [code for _,code in sorted(tries)]
    return exacts, alternatives


def exporter():
    """Actualiser les données embarquées sans recopier manuellement les règles."""
    chemin = Path(__file__).with_suffix(".js")
    source = chemin.read_text(encoding="utf-8")
    debut, reste = source.split("// Début du dictionnaire généré")
    _, fin = reste.split("// Fin du dictionnaire généré")
    donnees = dict(regles=REGLES, familles=FAMILLES, alias=ALIAS, provisoires=sorted(PROVISOIRES), max=MAX)
    donnees["nature"] = FILTRES_NATURE
    bloc = json.dumps(donnees, ensure_ascii=False, sort_keys=True, indent=2)
    chemin.write_text(debut+"// Début du dictionnaire généré\nconst donnees = "+bloc+
                       ";\n// Fin du dictionnaire généré"+fin,encoding="utf-8")


if __name__ == "__main__":
    exporter()
