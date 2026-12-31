"""Tests hors ligne du moteur autonome, sans modifier les références de l'étape 21."""
import json
import subprocess
import unittest
from pathlib import Path
from moteur_local import classer, rechercher

BASE = Path(__file__).resolve().parent
CACHE = BASE / ".simulation-promos"


def lire(nom):
    return json.loads((CACHE / nom).read_bytes())


def comparer(test, articles, termes):
    sortie = json.loads(subprocess.check_output(
        ["node", "tester_moteur.cjs"], cwd=BASE,
        input=json.dumps(dict(produits=articles, requetes=termes)).encode()))
    classes = [classer(p) for p in articles]
    for q in termes:
        test.assertEqual(sortie["recherches"][q], list(rechercher(q, classes)), q)
    return sortie["recherches"]


class Correspondances(unittest.TestCase):
    def test_rouleaux_et_saucisses(self):
        articles = [dict(ean=str(i), libelle_brut=t) for i, t in enumerate([
            "Pâte feuilletée pure beurre", "Pâtes feuilletées bio", "Pâte brisée",
            "Pâtes à pizza", "Pâtes spaghetti", "Saucisse sèche pur porc",
            "Saucisses de Montbéliard", "Saucisses séchées", "Saucisse apéro"])]
        attendus = {"rouleau pâte feuilletée": ["0", "1"], "rouleaux de pâtes feuilletées": ["0", "1"],
                    "rouleau de pâte brisée": ["2"], "rouleau de pâte à pizza": ["3"],
                    "rouleau de pate feuilletee pure beurre": ["0"],
                    "pâtes": ["4"], "saucisses sèches": ["5"], "saucisse": ["6"],
                    "saucisse séchée": ["7"], "saucisse apéro": ["8"]}
        resultats = comparer(self, articles, list(attendus))
        for terme, codes in attendus.items():
            self.assertEqual(resultats[terme][0], codes, terme)

    @unittest.skipUnless((CACHE / "etape34/20261224-194746/apres.json").is_file(),
                         "Capture locale du catalogue de l’étape 34 absente")
    def test_recette(self):
        # Le banc de comparaison utilise le champ ean comme identifiant opaque.
        produits = [dict(p, ean=p["id"]) for p in lire("etape34/20261224-194746/apres.json")]
        noms = {p["id"]:p["libelle_brut"] for p in produits}
        self.assertEqual(len(noms),1973)
        recette = {"saucisse":"4","carotte":"2","oignon":"1","lentille":"250 g"}
        termes = list(recette)+[q+"s" for q in recette]+["oignon semoule","lentilles vertes"]
        resultats = comparer(self, produits, termes)
        for ordre in (produits[::-1], sorted(produits,key=lambda p:p["rayon"])):
            self.assertEqual(comparer(self,ordre,termes),resultats)
        attendus = {"saucisse":["Montbéliard","Morteau","Frankfurt"],"carotte":[],
                    "oignon":["Roscoff","Cévennes"],
                    "lentille":["SABAROT","PAYSANS","VIVIEN","SAMIA","JARDIN BIO"]}
        for q, marques in attendus.items():
            codes, alternatives = resultats[q]
            self.assertFalse(alternatives)
            self.assertEqual(resultats[q],resultats[q+"s"])
            self.assertEqual(len(codes),len(marques))
            for code, marque in zip(codes,marques):
                self.assertIn(marque,noms[code])
            print(recette[q],q,noms[codes[0]] if codes else "hors promotion")
        self.assertEqual(resultats["lentilles vertes"][0],resultats["lentille"][0][:3])
        self.assertIn("Semoule",noms[resultats["oignon semoule"][0][0]])

    def test_temoin(self):
        articles = [dict(ean=str(i),libelle_brut=t) for i,t in enumerate([
            "Saucisses cocktail","Saucisses aux lentilles","Lentilles en conserve",
            "Oignons frits","Carottes râpées","Lentilles aux petits légumes",
            "Saucisses et pommes de terre","Saucisses de Toulouse à cuire",
            "Carottes fraîches","Lentilles vertes Bio — 446 mL"])]
        r = comparer(self,articles,["saucisse","carotte","lentille","oignon"])
        for q, codes in {"saucisse":["7"],"carotte":["8"],"lentille":[],"oignon":[]}.items():
            self.assertEqual(r[q][0],codes)

    @unittest.skipUnless((CACHE / "etape21/resultats.json").is_file(),
                         "Références locales de l’étape 21 absentes")
    def test_reference(self):
        ref = lire("etape21/resultats.json")
        produits = lire("simulation-directe/resultats.json")["produits"]
        termes = sorted(set(ref["attendus"]) | {p["mot_cle_matching"] for p in ref["produits"]
                                               if p["mot_cle_matching"]})
        r = comparer(self,produits,termes)
        for q in ref["attendus"]:
            for cle, valeurs in zip(("exacts","alternatives"),r[q]):
                self.assertCountEqual(valeurs,ref[cle][q],q)
        print(len(termes),"requêtes comparées,",len(ref["attendus"]),"références contrôlées")


if __name__ == "__main__":
    unittest.main()
