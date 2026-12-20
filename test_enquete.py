"""Tests du TP4, indépendants des empreintes des autres groupes."""
import tempfile
import csv
import contextlib
import io
from unittest.mock import patch
import unittest
from pathlib import Path
import cv2
import numpy as np

from enquete import (Match, score, meilleur_score, comparer_suspects, conclure,
                     extraire_code, annoter, actualiser_readme, bilan_markdown,
                     MESSAGE, DEBUT, FIN, cles_par_suffixe, main)
from vigenere import vigenere_chiffrer, vigenere_dechiffrer


class TestEnquete(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(46)
        self.trace = rng.integers(0, 256, (160, 160), dtype=np.uint8)
        self.empreinte = rng.integers(0, 256, (300, 240), dtype=np.uint8)
        self.empreinte[100:180, 70:150] = self.trace[40:120, 40:120]

    def test_score_exact(self):
        s, angle, rect = meilleur_score(self.trace, self.empreinte)
        self.assertGreater(s, 0.99)
        self.assertEqual(angle, 0)
        self.assertEqual(rect, (70, 100, 150, 180))
        self.assertEqual(s, score(self.trace, self.empreinte))

    def test_autre_image(self):
        autre = np.random.default_rng(7).integers(0, 256, (300, 240), dtype=np.uint8)
        self.assertLess(score(self.trace, autre), 0.60)

    def test_seuil_strict(self):
        r = Match(1, "CLE", Path("x.png"), 0.60, 0, (0, 0, 2, 2))
        self.assertEqual(conclure([r], [], True, True)[0], "INCONNU")
        self.assertEqual(conclure([r], [], True, False)[0], "INCOMPLET")
        r.score = 0.600001
        self.assertEqual(conclure([r], [], True, False)[0], "SUSPECT")
        self.assertEqual(conclure([r], [], False, True)[0], "PROVISOIRE")
        self.assertEqual(conclure([r], ["image manquante"], True, True)[0], "PROVISOIRE")
        self.assertEqual(conclure([r, r], [], True, True)[0], "AMBIGU")

    def test_chargement_annotation(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            cv2.imwrite(str(p / "trace_team46.png"), self.trace)
            cv2.imwrite(str(p / "team99_CLE.png"), self.empreinte)
            r, erreurs = comparer_suspects(p / "trace_team46.png", p)
            self.assertEqual(erreurs, [])
            self.assertEqual(len(r), 1)
            self.assertEqual((r[0].team, r[0].cle), (99, "CLE"))
            annoter(r[0], p / "coupable_annote.png")
            self.assertTrue((p / "coupable_annote.png").is_file())

    def test_vigenere(self):
        clair = vigenere_dechiffrer(MESSAGE, "CYPRES")
        self.assertEqual(clair, "PERSONNE NE LE CONNAIT, COMME LE VRAI SUJET.\nLE CODE EST GOYAVE.")
        self.assertEqual(vigenere_chiffrer(clair, "CYPRES"), MESSAGE)
        self.assertEqual(extraire_code(clair), "GOYAVE")
        with self.assertRaises(ValueError):
            extraire_code("CE TEXTE EST INCOMPLET")

    def test_readme(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "README.md"
            p.write_text("# CryptoBox\n", encoding="utf-8")
            actualiser_readme(p, "Premier résultat")
            actualiser_readme(p, "Deuxième résultat")
            texte = p.read_text(encoding="utf-8")
            self.assertTrue(texte.startswith("# CryptoBox"))
            self.assertEqual(texte.count(DEBUT), 1)
            self.assertEqual(texte.count(FIN), 1)
            self.assertNotIn("Premier résultat", texte)
            self.assertIn("Deuxième résultat", texte)

    def test_suffixe_independant(self):
        candidats = cles_par_suffixe(MESSAGE)
        self.assertEqual([cle for cle, _ in candidats], ["CYPRES", "CYPRESCYS"])
        self.assertEqual(extraire_code(candidats[0][1]), "GOYAVE")
        self.assertEqual(cles_par_suffixe("ABC"), [])

    def test_comparaison_avec_reference_professeur(self):
        # Reproduction indépendante du code exact fourni dans l'énoncé.
        def reference(trace, empreinte):
            t = cv2.resize(trace, None, fx=0.5, fy=0.5)
            e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
            h, w = t.shape
            meilleur = -1
            for angle in range(-60, 61, 3):
                M = cv2.getRotationMatrix2D((w/2, h/2), angle, 1)
                r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
                centre = r[h//4:3*h//4, w//4:3*w//4]
                res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
                meilleur = max(meilleur, res.max())
            return float(meilleur)

        racine = Path(__file__).resolve().parent
        t = cv2.imread(str(racine / "trace_team46.png"), 0)
        fichiers = sorted(racine.glob("team*_*.png"))
        self.assertGreaterEqual(len(fichiers), 5)
        for fichier in fichiers:
            with self.subTest(fichier=fichier.name):
                e = cv2.imread(str(fichier), 0)
                self.assertAlmostEqual(score(t, e), reference(t, e), places=7)

    def test_trace_nom_personnalise(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            cv2.imwrite(str(p / "trace_originale.png"), self.trace)
            cv2.imwrite(str(p / "team99_CLE.png"), self.empreinte)
            resultats, erreurs = comparer_suspects(p / "trace_originale.png", p)
            self.assertEqual(len(resultats), 1)
            self.assertEqual(erreurs, [])

    def test_procedure_complete_simulee(self):
        # Jeu artificiel de test uniquement, jamais intégré aux vraies données.
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            trace = p / "trace_originale.png"
            cv2.imwrite(str(trace), self.trace)
            cv2.imwrite(str(p / "team99_CYPRES.png"), self.empreinte)
            autre = np.random.default_rng(7).integers(0, 256, (300, 240), dtype=np.uint8)
            cv2.imwrite(str(p / "team98_AUTRE.png"), autre)
            (p / "README.md").write_text("# Test\n", encoding="utf-8")
            with patch("enquete.RACINE", p), contextlib.redirect_stdout(io.StringIO()):
                main(["--trace", str(trace), "--suspects", str(p), "--originaux", "--complet", "--readme"])
            texte = (p / "README.md").read_text(encoding="utf-8")
            self.assertIn("Code : `GOYAVE`", texte)
            self.assertIn("![" , texte)
            self.assertTrue((p / "coupable_annote.png").is_file())
            with (p / "scores_enquete.csv").open(newline="", encoding="utf-8") as f:
                lignes = list(csv.DictReader(f))
            self.assertEqual(len(lignes), 2)
            self.assertEqual(lignes[0]["cle"], "CYPRES")

    def test_procedure_faux_doigt_simulee(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            trace = p / "trace_originale.png"
            cv2.imwrite(str(trace), self.trace)
            autre = np.random.default_rng(7).integers(0, 256, (300, 240), dtype=np.uint8)
            cv2.imwrite(str(p / "team98_AUTRE.png"), autre)
            (p / "README.md").write_text("# Test\n", encoding="utf-8")
            with patch("enquete.RACINE", p), contextlib.redirect_stdout(io.StringIO()):
                main(["--trace", str(trace), "--suspects", str(p), "--originaux", "--complet", "--readme"])
            texte = (p / "README.md").read_text(encoding="utf-8")
            self.assertIn("Réponse : `INCONNU`", texte)
            self.assertFalse((p / "coupable_annote.png").exists())

    def test_images_invalides(self):
        with self.assertRaises(ValueError):
            meilleur_score(np.zeros((2, 2), dtype=np.uint8), self.empreinte)
        with self.assertRaises(ValueError):
            meilleur_score(np.zeros((160, 160), dtype=np.uint8), self.empreinte)


if __name__ == "__main__":
    unittest.main()
