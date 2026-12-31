"""Tests isolés du chemin planifié. Aucun navigateur, service ou secret réel."""
import json
import contextlib
import io
import sys
import unittest
from copy import deepcopy
from datetime import date
from unittest.mock import Mock, patch

import sync_promos as s
import extraction_directe as direct
from verifier_offres import verifier

MARDI = date(2026, 12, 22)


avec_capture = unittest.skipUnless((s.CACHE / "direct.json").is_file(), "Capture locale direct.json absente")


class TestsMardi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fichier = s.CACHE / "direct.json"
        if fichier.is_file():
            cls.capture = json.loads(fichier.read_bytes())

    def setUp(self):
        for garde in (patch.dict(sys.modules, {"google.genai": None}),
                      patch.object(s, "executer", side_effect=AssertionError),
                      patch.object(direct, "sync_playwright", side_effect=AssertionError),
                      patch.object(s, "parametre", side_effect=AssertionError),
                      patch.object(s, "create_client", side_effect=AssertionError)):
            garde.start()
            self.addCleanup(garde.stop)

    @avec_capture
    def test_capture_et_simulation(self):
        with patch.object(direct, "extraire", side_effect=AssertionError):
            s.main(["--dry-run"])
        lignes = s.preparer_mardi(self.capture, MARDI)
        self.assertGreater(len(lignes), 1900)
        self.assertTrue(all(x["date_fin"] == "2026-12-28" for x in lignes))
        self.assertIn("avant remise", lignes[0]["prix_promo"])
        sans = deepcopy(self.capture)
        for c in sans["cartes"]:
            c.pop("montants")
        offres = s.preparer_mardi(sans, MARDI)
        self.assertEqual(offres, [dict(x, prix_promo="Prix non communiqué") for x in lignes])

    def test_page_sans_euro(self):
        c = s.Collecte()
        self.assertFalse(c.ajouter("1 promotion", ["/p/produit"]))
        self.assertTrue(c.ajouter("Aucun produit", []))

    @avec_capture
    def test_inconnu_sans_prix(self):
        def simuler(nom, offre="PROMO : 25%"):
            carte = dict(self.capture["cartes"][0], titre=[nom], montants=[], offres=[offre])
            return s.preparer_mardi(dict(cartes=[carte],pages=1,totaux=[1]), MARDI)
        p = simuler("Kiwano jaune inédit")[0]
        self.assertEqual(p["mot_cle_matching"],"kiwano jaune inédit")
        self.assertEqual(p["rayon"],"Alimentaire à préciser")
        self.assertEqual(p["prix_promo"],"Prix non communiqué")
        for nom in ("Lessive écologique","Coffret de whisky","Bougies de fête","Vin rouge"):
            with self.assertRaises(ValueError):
                simuler(nom)
        for offre in ("", "PROMO : fidélité", "PROMO : cagnottage", "PROMO : remise différée"):
            with self.assertRaises(ValueError):
                simuler("Kiwano jaune inédit",offre)

    @unittest.skipUnless((s.CACHE.parent / "remplacer_promos_semaine.sql").is_file(),
                         "Contrat SQL local absent")
    def test_format_rpc_hors_ligne(self):
        p = dict(libelle_brut="Pomme", mot_cle_matching="pomme", prix_promo="Prix non communiqué",
                 type_remise="PROMO : 25%",rayon="Fruits & Légumes",date_fin="2026-12-28")
        self.assertEqual(json.loads(verifier([p])),{"offres":[p]})
        for lot in ([],{},[None],[{}],[dict(p,rayon=" ")],[dict(p,ean="123")],
                    [dict(p,prix_promo=2)],[dict(p,date_fin="2026-02-30")],
                    [dict(p,libelle_brut="abc\0")],[dict(p,type_remise=None)]):
            with self.assertRaises(ValueError):
                verifier(lot)

    @avec_capture
    def test_navigation_simulee_sans_prix(self):
        carte = {k:self.capture["cartes"][0][k] for k in ("titre","chemin","formats","unites","offres")}
        carte["montants"] = []
        page = Mock()
        page.inner_text.side_effect = ["1 promotion", "Aucun produit", "Aucun produit"]
        page.locator.return_value.evaluate_all.side_effect = [
            [carte], [carte["chemin"]], [], [], [], []]
        with (patch.object(direct,"sync_playwright"),
              patch.object(direct,"ouvrir_drive",return_value=page),
              patch.object(s,"confirmer_drive") as drive):
            capture = direct.extraire()
        self.assertEqual(drive.call_count,3)
        self.assertEqual(s.preparer_mardi(capture,MARDI)[0]["prix_promo"],"Prix non communiqué")

    @avec_capture
    def test_carte(self):
        def preparer(*cartes):
            return s.preparer_mardi(dict(cartes=cartes, pages=1, totaux=[1]), MARDI)
        carte = dict(self.capture["cartes"][0], montants=[], offres=["PROMO : 30%"])
        self.assertEqual(preparer(carte)[0]["prix_promo"], "Prix non communiqué")
        self.assertEqual(len(preparer(carte, dict(carte, montants=["3,00 €"]))), 1)
        for variante in (dict(offres=[]), dict(offres=["PROMO : crédit fidélité"]),
                         dict(titre=["Vin rouge"]),dict(titre=[])):
            with self.assertRaises(ValueError):
                preparer(dict(carte, **variante))
        with self.assertRaises(ValueError):
            preparer(carte,dict(carte, offres=["PROMO : 20%"]))

    @avec_capture
    def test_commande_planifiee_simulee(self):
        db = Mock()
        db.table.return_value.select.return_value.execute.return_value.count = 2000
        db.rpc.side_effect = lambda nom, args: Mock(**{"execute.return_value.data":len(args["offres"])})
        with (patch.object(direct, "extraire", return_value=self.capture) as lire,
              patch.object(s, "parametre", return_value="fictif") as param,
              patch.object(s, "create_client", return_value=db)):
            with contextlib.redirect_stdout(io.StringIO()):
                s.main([])
            lire.assert_called_once_with()
            param.assert_called_once_with("SUPABASE_SECRET_KEY")
            db.rpc.assert_called_once()
            nom, contenu = db.rpc.call_args.args
            self.assertEqual(nom, "remplacer_promos_semaine")
            self.assertGreater(len(contenu["offres"]),1900)
            for x in contenu["offres"]:
                self.assertEqual(set(x), {"libelle_brut","mot_cle_matching","prix_promo",
                                          "type_remise","rayon","date_fin"})
                self.assertTrue(all(x.values()))

    @avec_capture
    def test_blocages(self):
        with patch.object(direct, "extraire",return_value=dict(self.capture,totaux=[1])):
            with self.assertRaisesRegex(ValueError,"Capture"):
                s.main([])
        db = Mock()
        for nombre in (None,2000):
            db.table.return_value.select.return_value.execute.return_value.count = nombre
            with self.assertRaises((ValueError,RuntimeError)):
                s.publier(db,[{}],False,30)
        db.rpc.assert_not_called()
