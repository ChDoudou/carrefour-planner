"""Comparer hors ligne la lecture des cartes et le rapport de l'étape 16."""
import json
import re
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

from qualite_promos import cle, euros, INCERTAIN, montant

DOSSIER = Path(__file__).resolve().parent / ".simulation-promos"


def charger(nom):
    return json.loads((DOSSIER / nom).read_text(encoding="utf-8"))


def ean_valide(code):
    return bool(code and re.fullmatch(r"\d{13}", code) and
                sum(int(n) * (1 if i % 2 == 0 else 3) for i, n in enumerate(code)) % 10 == 0)


def coherence(c):
    if not c["format"] or not c["unites"] or not c["prix_centimes"]:
        return None
    taille = re.fullmatch(r"(?:(\d+)x)?(\d+(?:[.,]\d+)?)(kg|g|l|cl|ml)", cle(c["format"]).replace(" ", ""))
    taux = re.fullmatch(r"(\d+[.,]\d+) € / (KG|L)", c["unites"][0])
    if not taille or not taux or (taux[2] == "KG") != taille[3].endswith("g"):
        return None
    qte = montant(taille[2]) * int(taille[1] or 1) / {"kg":1,"g":1000,"l":1,"cl":100,"ml":1000}[taille[3]]
    ecart = abs(Decimal(c["prix_centimes"])/100 - montant(taux[1])*qte)
    return ecart <= Decimal("0.005")*(1+qte)


def bilan():
    capture = charger("direct.json")
    formats = charger("formats-direct.json")
    anciens = charger("qualite.json")
    chemins = set(json.loads((DOSSIER/"carrefour.cache").read_bytes().split(b"\n",1)[1])["collecte"]["produits"])
    groupes = defaultdict(list)
    for c in capture["cartes"]:
        groupes[c["id"] or c["chemin"]].append(c)
    produits = []
    for cartes in groupes.values():
        c = cartes[0].copy()
        c["pages"] = [x["page"] for x in cartes]
        c["conflit"] = len({(x["prix_centimes"], x["ancien_centimes"]) for x in cartes}) > 1
        c["format"] = c["formats"][0] if len(c["formats"]) == 1 else formats.get(c["id"])
        c["ean_valide"] = ean_valide(c["id"])
        c["coherence_unitaire"] = coherence(c)
        produits.append(c)
    titres = Counter(cle(c["titre"][0]) for c in produits if len(c["titre"]) == 1)
    communs = {cle(c["titre"][0]): c for c in produits if len(c["titre"]) == 1
               and titres[cle(c["titre"][0])] == 1 and c["chemin"] in chemins}
    for ligne in anciens["controles"]:
        c = communs.get(cle(ligne["nom"]))
        if c and c["prix_centimes"] is not None:
            valeur = ligne["retenu"]
            c["comparaison"] = ("incertain" if valeur == INCERTAIN else
                "accord" if valeur.startswith(euros(Decimal(c["prix_centimes"])/100)) else "écart")
    for ligne in anciens["omissions_possibles"]:
        c = communs.get(cle(ligne["nom"]))
        if c:
            c["omission"] = ligne["diagnostic"]
    stats = dict(pages=capture["pages"], annonces=[min(capture["totaux"]),max(capture["totaux"])],
        cartes=len(capture["cartes"]), distincts=len(produits), ean=sum(c["ean_valide"] for c in produits),
        prix=sum(bool(c["prix_centimes"]) for c in produits), conflits=sum(c["conflit"] for c in produits),
        barres=sum(bool(c["ancien_centimes"]) for c in produits),
        formats_cartes=sum(bool(c["formats"]) for c in produits), formats_total=sum(bool(c["format"]) for c in produits),
        offres=sum(bool(c["offres"]) for c in produits), titres_multiples=sum(n>1 for n in titres.values()),
        comparaison=Counter(c["comparaison"] for c in produits if "comparaison" in c),
        coherence=Counter(str(c["coherence_unitaire"]) for c in produits),
        absents_avec_offre=Counter(c["omission"] for c in produits if c["offres"] and "omission" in c))
    (DOSSIER/"bilan-direct.json").write_text(json.dumps(dict(bilan=stats, produits=produits),
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(stats)


if __name__ == "__main__":
    bilan()
