"""Tests de simulation sur la capture locale, sans réseau."""
import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import simulation_directe as direct
import sync_promos as sync


def creer_capture_fictive(dossier):
    """Jeu hors ligne pour la CI, sans écrasement des captures locales."""
    from extraction_directe import normaliser
    dossier.mkdir()
    titres = ["Saucisses de Toulouse", "Pâte feuilletée", "Lentilles vertes",
              "Beurre doux", "Oignons jaunes", "Carottes fraîches", "Riz basmati"]
    cartes = []
    for i in range(2006):
        prefixe = f"020{i:09d}"
        somme = sum(int(c) * (1 if j % 2 == 0 else 3) for j, c in enumerate(prefixe))
        code = prefixe + str(-somme % 10)
        carte = dict(chemin=f"/p/essai-{code}", titre=[f"{titres[i % len(titres)]} Test {i}"],
                     formats=["250g"], unites=["8.00 € / KG"], montants=["2,00 €"],
                     offres=["2 achetés = 3€"])
        cartes.append(normaliser(carte, 1 + i // 30))
    pages = cartes[-1]["page"]
    capture = dict(cartes=cartes, pages=pages, totaux=[len(cartes)] * pages)
    (dossier / "direct.json").write_text(json.dumps(capture), encoding="utf-8")
    (dossier / "formats-direct.json").write_text(json.dumps({cartes[0]["id"]: "250g"}), encoding="utf-8")


class TestsDirect(unittest.TestCase):
    def test_interdictions(self):
        for options in (["--direct"], ["--collecter"], ["--direct", "--dry-run", "catalogue.pdf"],
                        ["--dry-run", "--direct", "--collecter", "--resume"]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                sync.main(options)

    def test_reprise_partielle(self):
        if not (sync.CACHE / "direct.json").is_file():
            self.skipTest("Capture direct.json absente")
        with tempfile.TemporaryDirectory() as dossier, contextlib.redirect_stdout(io.StringIO()):
            cache = Path(dossier)
            for fichier in ("direct.json", "formats-direct.json"):
                shutil.copyfile(sync.CACHE / fichier, cache / fichier)
            sortie = cache / "simulation-directe"
            original = direct.examiner
            compteur = 0

            def interrompre(cartes, formats):
                nonlocal compteur
                compteur += 1
                if compteur == 1001:
                    raise InterruptedError
                return original(cartes, formats)

            def lire(nom):
                return json.loads((sortie / nom).read_text(encoding="utf-8"))

            with (patch.object(sync, "CACHE", cache),
                  patch.object(sync, "parametre", side_effect=AssertionError),
                  patch.object(sync, "create_client", side_effect=AssertionError),
                  patch.object(sync, "executer", side_effect=AssertionError),
                  patch("extraction_directe.sync_playwright", side_effect=AssertionError)):
                options = ["--dry-run", "--direct"]
                with patch.object(direct, "examiner", side_effect=interrompre), self.assertRaises(InterruptedError):
                    sync.main(options)
                self.assertEqual(len(lire("progression.json")["produits"]), 1000)
                with patch.object(direct, "examiner", wraps=original) as examiner:
                    sync.main(options + ["--resume"])
                    reprise = lire("resultats.json")
                    self.assertEqual(examiner.call_count, len(reprise["produits"])-1000)
                sync.main(options)
                self.assertEqual(reprise, lire("resultats.json"))
                produits = reprise["produits"]
                self.assertEqual(len(produits), len({p["ean"] for p in produits}))
                self.assertTrue(all(not p["alertes"] and not p["exclusion"]
                                    for p in produits if p["statut"] == "retenu"))
                (cache / "formats-direct.json").write_text("{}", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "modifiés"):
                    sync.main(options + ["--resume"])

    def test_filtres(self):
        base = dict(id="3560071178345", page=1, chemin="/p/test", formats=["350g"],
                    unites=["8.14 € / KG"], offres=["2 achetés = 5,5€"], montants=["2,85 €"],
                    prix_centimes=285, ancien_centimes=None)
        for titre, statut in (("Bière blonde", "exclu"), ("Bougies d'anniversaire", "exclu"),
                              ("Vinaigre de vin rouge", "retenu"), ("Glace au rhum", "retenu")):
            carte = dict(base, titre=[titre])
            self.assertEqual(direct.examiner([carte], {})["statut"], statut)
        conflit = direct.examiner([carte, dict(carte, prix_centimes=289)], {})
        self.assertEqual(conflit["statut"], "à vérifier")
        self.assertTrue(conflit["conditionnelle"])
