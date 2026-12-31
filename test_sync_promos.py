"""Tests locaux, sans connexion ni clé réelle."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import sync_promos as s
import qualite_promos as q
from sync_promos import recuperer_et_regrouper_pages as collecter


class Erreur(Exception):
    def __init__(self, code):
        self.code = code
        self.response_json = {"error": {"details": [{"retryDelay": "22.5s"}]}}


class TestsQualite(unittest.TestCase):
    def test_nettoyage(self):
        self.assertEqual(s.nettoyer_texte_page("Pomme\n2\n,35\n€"), "Pomme\n2,35\n€")

    def test_prix(self):
        for texte in ("7,98 €/kg", "LE 2ÈME À -50%", "2 achetés = 5€", "3,99 au lieu de 2,63"):
            self.assertIsNone(q.prix_extrait(texte))
        self.assertEqual(q.euros(q.prix_extrait("2,63€ au lieu de 3,99")), "2,63 €")

    def test_soupe(self):
        source = "Soupe\n,63\nau lieu de\n3,99\n5.48 € / L\nAcheter\n48cL\nOuvrir description de la promotion\nPROMO : 34%"
        lignes = [dict(libelle_brut="Soupe", prix_promo=p, date_fin="2030-01-01",
                       type_remise="-34%") for p in ("3,99", "2,63€", "3,63€")]
        offres, rapport = q.analyser(lignes, [source], [3])
        self.assertEqual(len(offres), 1)
        self.assertEqual(offres[0]["prix_promo"], "2,63 €")
        self.assertEqual(rapport["bilan"]["doublons"], 2)
        offres, _ = q.analyser(lignes, [source.replace("5.48", "8.00")], [3])
        self.assertEqual(offres[0]["prix_promo"], q.INCERTAIN)

    def test_formats(self):
        sources = [f"Fromage\n{prix}\n{kg} € / KG\nAcheter\n{taille}g\nOuvrir description de la promotion\nLE 2ÈME À -30%"
                   for prix,kg,taille in [(",85","8.14",350),(",99","7.98",500)]]
        produit = dict(libelle_brut="Fromage", prix_promo="LE 2ÈME À -30%", date_fin="2030-01-01",
                       type_remise="LE 2ÈME À -30%")
        offres, bilan = q.analyser([produit, produit], sources, [1,1])
        self.assertEqual([x["libelle_brut"] for x in offres], ["Fromage — 350g", "Fromage — 500g"])
        self.assertTrue(offres[0]["prix_promo"].startswith("2,85 € hors"))
        self.assertTrue(offres[1]["prix_promo"].startswith("3,99 € hors"))
        self.assertEqual(bilan["bilan"]["variantes_possibles"], 1)

    def test_absence(self):
        offres, bilan = q.analyser([], ["Pomme\n,00\n2.00 € / KG\nAcheter\n1kg"])
        self.assertEqual(offres, [])
        self.assertEqual(bilan["bilan"]["sans_correspondance"], 1)


class TestsSimulation(unittest.TestCase):
    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.client = Mock()
        self.db = Mock()
        self.db.table.return_value.select.return_value.execute.return_value.count = 2
        def simuler(etat, chemin):
            etat.collecte.fin = True
            return ["a", "b"]
        self.collecte = Mock(side_effect=simuler)
        self.sortie = io.StringIO()
        for contexte in (
            patch.object(s, "CACHE", Path(dossier.name)),
            patch.object(s, "parametre", return_value="fictif"),
            patch.object(s, "create_client", return_value=self.db),
            patch.dict("sys.modules", {"google": Mock(genai=Mock(Client=Mock(return_value=self.client))),
                                       "google.genai": Mock()}),
            patch.object(s, "main", side_effect=self.historique),
            patch.object(s, "recuperer_et_regrouper_pages", self.collecte),
            patch.object(s.time, "sleep"),
            contextlib.redirect_stdout(self.sortie),
        ):
            contexte.__enter__()
            self.addCleanup(contexte.__exit__, None, None, None)

    _main = staticmethod(s.main)

    def historique(self, options):
        return self._main(["--gemini", *options])

    def tearDown(self):
        self.db.rpc.assert_not_called()

    def reponse(self, nom):
        item = s.PromoItem(libelle_brut=nom, mot_cle_matching=nom, prix_promo="1 €",
                           type_remise="-10%", rayon="Fruits", date_fin="2030-01-01")
        return Mock(candidates=[Mock(finish_reason="STOP")],
                    text=s.ListePromos(promotions=[item]).model_dump_json())

    def test_interruption_reprise(self):
        appel = self.client.models.generate_content
        appel.side_effect = [self.reponse("a")] + [Erreur(503)] * 5 + [self.reponse("b")]
        with self.assertRaisesRegex(RuntimeError, "503"):
            s.main(["--dry-run"])
        self.assertEqual(s.time.sleep.call_count, 5)  # pause entre lots + quatre relances
        s.main(["--dry-run", "--resume"])
        self.assertIn("Lots réutilisés : 1", self.sortie.getvalue())
        self.assertEqual(appel.call_args.kwargs["contents"][1], "b")
        s.main(["--dry-run", "--resume"])
        self.assertEqual(appel.call_count, 7)
        self.collecte.assert_called_once()

    def test_delais(self):
        rapport = s.RapportSimulation(None)
        erreur = Erreur(429)
        erreur.response = Mock(headers={"Retry-After": "45"})
        s.appel_gemini(Mock(side_effect=[erreur, Erreur(503), 1]), rapport)
        self.assertEqual(rapport.attente, 68)
        self.assertEqual(rapport.erreurs, {"429": 1, "503": 1})
        erreur.response.headers["Retry-After"] = "900"
        with self.assertRaisesRegex(RuntimeError, "900"):
            s.appel_gemini(Mock(side_effect=erreur), rapport)
        with self.assertRaisesRegex(RuntimeError, "400"):
            s.appel_gemini(Mock(side_effect=Erreur(400)), rapport)
        self.assertEqual(s.time.sleep.call_count, 2)

    def test_refus(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            s.main(["--resume"])
        args = ["--dry-run", "--resume"]
        with self.assertRaisesRegex(RuntimeError, "Aucune sauvegarde"):
            s.main(args)
        etat = s.Sauvegarde(creation=0, version="x", pdf=None, collecte=None, sources=["a"])
        fichier = s.CACHE / "carrefour.cache"
        etat.enregistrer(fichier)
        with self.assertRaisesRegex(RuntimeError, "expirée"):
            s.main(args)
        fichier.write_bytes(b"tronque")
        with self.assertRaisesRegex(RuntimeError, "endommagée"):
            s.main(args)

    def test_pdf(self):
        pdf = s.CACHE / "source.pdf"
        pdf.write_bytes(b"1")
        self.db.table.return_value.select.return_value.execute.return_value.count = 1
        self.client.models.generate_content.return_value = self.reponse("test")
        s.main([str(pdf), "--dry-run"])
        s.main([str(pdf), "--dry-run", "--resume"])
        self.client.files.upload.assert_called_once()
        pdf.write_bytes(b"2")
        with self.assertRaisesRegex(RuntimeError, "Aucune sauvegarde"):
            s.main([str(pdf), "--dry-run", "--resume"])

    def test_variations(self):
        c = s.Collecte()
        self.assertFalse(c.ajouter("5 promotions\n€", ["/p/1", "/p/2"]))
        self.assertFalse(c.ajouter("8 promotions\n€", ["/p/3", "/p/4", "/p/5"]))
        with self.assertRaisesRegex(RuntimeError, "Amplitude"):
            c.ajouter("9 promotions\n€", ["/p/6"])
        with self.assertRaisesRegex(RuntimeError, "Amplitude"):
            c.ajouter("4 promotions\n€", ["/p/6"])
        with self.assertRaisesRegex(RuntimeError, "sans nouveau"):
            c.ajouter("5 promotions\n€", ["/p/5"])
        self.assertTrue(c.ajouter("Trouver un magasin", []))

    def test_fin_invalide(self):
        c = s.Collecte()
        c.ajouter("5 promotions\n€", ["/p/1"])
        for texte in ("", "Aucun produit", "Trouver un magasin\n€"):
            with self.assertRaises(RuntimeError):
                c.ajouter(texte, [])
        with self.assertRaisesRegex(RuntimeError, "modifiée"):
            c.ajouter("5 promotions\n€", ["/p/2"], relecture=True)
        self.assertFalse(c.fin)

    def test_reprise_pages(self):
        page = Mock()
        page.locator.return_value.evaluate_all.side_effect = [
            ["/p/a"], ["/p/b"], ["/p/a"], ["/p/b"], [], []]
        page.inner_text.side_effect = ["2 promotions\n€", "6 promotions\n€",
            "2 promotions\n€", "3 promotions\n€", "Trouver un magasin", "Trouver un magasin"]
        self.client.models.generate_content.return_value = self.reponse("pomme")
        self.db.table.return_value.select.return_value.execute.return_value.count = 1
        with patch.object(s, "recuperer_et_regrouper_pages", collecter), patch.object(s, "sync_playwright") as pw:
            navigateur = pw.return_value.__enter__.return_value.chromium.launch.return_value
            navigateur.new_context.return_value.new_page.return_value = page
            with self.assertRaisesRegex(RuntimeError, "Amplitude"):
                s.main(["--dry-run"])
            self.client.models.generate_content.assert_not_called()
            s.main(["--dry-run", "--resume"])
            page.reload.assert_called_once()
            self.assertIn("Pages validées : 2", self.sortie.getvalue())
            self.assertIn("Amplitude : 1/3", self.sortie.getvalue())
            self.assertIn("Fin de catalogue : confirmée", self.sortie.getvalue())
            texte = self.client.models.generate_content.call_args.kwargs["contents"][1]
            self.assertEqual(texte.count("--- PAGE 1 ---"), 1)
            self.assertEqual(texte.count("--- PAGE 2 ---"), 1)


if __name__ == "__main__":
    unittest.main()
