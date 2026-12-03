from pathlib import Path
import tempfile
import unittest

from csv_reader import (
    charger_csv,
    FichierIntrouvableException,
    LigneInvalideException,
    PrixNegatifException,
)


class TestChargementCsv(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.base_path = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def _creer_fichier(self, nom_fichier: str, contenu: str) -> Path:
        chemin = self.base_path / nom_fichier
        chemin.write_text(contenu, encoding="utf-8")
        return chemin

    def test_csv_valide_trois_articles_avec_lignes_vides(self):
        contenu = (
            "\n"
            "1;Clavier mécanique;79.99\n"
            "   \n"
            "2;Souris sans fil;35.5\n"
            "3;Écran 24 pouces;189.00\n"
            "\n"
        )
        fichier = self._creer_fichier("valide.csv", contenu)
        resultat = charger_csv(fichier)

        self.assertEqual(len(resultat), 3)
        self.assertEqual(resultat[0], {"id": "1", "nom": "Clavier mécanique", "prix": 79.99})
        self.assertEqual(resultat[1], {"id": "2", "nom": "Souris sans fil", "prix": 35.5})
        self.assertEqual(resultat[2], {"id": "3", "nom": "Écran 24 pouces", "prix": 189.0})

    def test_fichier_absent(self):
        fichier_inexistant = self.base_path / "introuvable.csv"
        with self.assertRaises(FichierIntrouvableException):
            charger_csv(fichier_inexistant)

    def test_ligne_trois_colonnes_prix_texte_abc(self):
        contenu = "1;Article test;abc\n"
        fichier = self._creer_fichier("prix_texte.csv", contenu)
        with self.assertRaises(LigneInvalideException):
            charger_csv(fichier)

    def test_ligne_colonnes_manquantes_ou_en_trop(self):
        fichier_manque = self._creer_fichier("manque.csv", "1;Article seul\n")
        with self.assertRaises(LigneInvalideException):
            charger_csv(fichier_manque)

        fichier_trop = self._creer_fichier("trop.csv", "1;Article;10.0;extra\n")
        with self.assertRaises(LigneInvalideException):
            charger_csv(fichier_trop)

    def test_ligne_avec_prix_negatif(self):
        contenu = "1;Article discount;-15.00\n"
        fichier = self._creer_fichier("prix_negatif.csv", contenu)
        with self.assertRaises(PrixNegatifException):
            charger_csv(fichier)


if __name__ == "__main__":
    unittest.main()