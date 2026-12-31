import unittest
from classification_locale import proposer, classer, EP, FR, BP, TR, FL, SU


class Classification(unittest.TestCase):
    def test_titres(self):
        exemples = [
            ("Noix de Saint-Jacques", "saint-jacques", BP),
            ("Noix sèches", "noix", EP),
            ("Beurre de cacahuètes", "beurre de cacahuète", EP),
            ("Beurre doux", "beurre", FR),
            ("BLOC DE FOIE GRAS DE CANARD", "foie gras", TR),
            ("Baby carottes", "carotte", FL),
            ("Soupe carotte curry coco", "soupe", EP),
            ("Bûche glacée chocolat", "bûche glacée", SU),
            ("Filets de poulet", "poulet", BP),
            ("Sauce tomates cuisinées", "sauce tomate", EP),
            ("Glace au rhum", "glace", SU),
            ("Vinaigre de vin rouge", "vinaigre", EP),
            ("Pâté au poivre", "pâté", TR),
            ("Pâtes au blé complet", "pâtes", EP),
            ("Pâte à tartiner", "pâte à tartiner", EP),
            ("Produit inconnu au saumon", None, None),
        ]
        for titre, mot, rayon in exemples:
            with self.subTest(titre=titre):
                self.assertEqual(proposer(titre)[:2], (mot, rayon))

    def test_exclusion(self):
        ligne = classer(dict(ean="test", libelle="Jus", statut="exclu"), {})
        self.assertIsNone(ligne["mot_cle_matching"])

    def test_independance_historique(self):
        p = dict(ean="test", libelle="Soupe carotte", statut="à vérifier")
        ligne = classer(p, {"soupe carotte": {("carotte", FL)}})
        self.assertEqual(ligne["mot_cle_matching"], "soupe")
        self.assertFalse(ligne["accord_mot"])
        self.assertEqual(ligne["statut"], "à vérifier")
