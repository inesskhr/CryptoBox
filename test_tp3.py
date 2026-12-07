"""Tests des exemples du professeur et des cas limites du TP3."""
import tempfile
import unittest
from pathlib import Path
from rsa_jouet import (fabriquer_cles, puissance_mod, chiffrer_nombre,
                       dechiffrer_nombre, chiffrer_mot, dechiffrer_mot,
                       casser_rsa, verifier_e, factoriser)
from empreintes import (sha256_texte, sha256_fichier, comparer_fichiers,
                        chercher_mot_de_passe)
from challenge_tp3 import CHIFFRE_1, CHIFFRE_2, EMPREINTE


class TestTP3(unittest.TestCase):
    def test_petites_cles(self):
        self.assertEqual(fabriquer_cles(5, 11, 3), (55, 40, 27))

    def test_nombres(self):
        self.assertEqual(chiffrer_nombre(9, 3, 55), 14)
        self.assertEqual(dechiffrer_nombre(14, 27, 55), 9)

    def test_mots(self):
        self.assertEqual(chiffrer_mot("BSD", 3, 55), [1, 2, 27])
        self.assertEqual(dechiffrer_mot([1, 2, 27], 27, 55), "BSD")
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        self.assertEqual(dechiffrer_mot(chiffrer_mot(alphabet, 3, 55), 27, 55), alphabet)

    def test_grandes_cles(self):
        self.assertEqual(fabriquer_cles(61, 53, 17), (3233, 3120, 2753))
        self.assertEqual(chiffrer_nombre(65, 17, 3233), 2790)
        self.assertEqual(dechiffrer_nombre(2790, 2753, 3233), 65)

    def test_puissance(self):
        self.assertEqual(puissance_mod(5, 0, 55), 1)
        self.assertEqual(puissance_mod(9, 3, 55), 14)
        self.assertEqual(puissance_mod(0, 3, 55), 0)

    def test_cles_invalides(self):
        self.assertFalse(verifier_e(10, 40))
        for p, q, e in [(5, 11, 10), (4, 11, 3), (5, 5, 3)]:
            with self.assertRaises(ValueError):
                fabriquer_cles(p, q, e)
        with self.assertRaises(ValueError):
            factoriser(17)

    def test_mots_invalides(self):
        for m, n in [("A B", 55), ("ABC", 25)]:
            with self.assertRaises(ValueError):
                chiffrer_mot(m, 3, n)
        with self.assertRaises(ValueError):
            dechiffrer_nombre(55, 27, 55)

    def test_casse(self):
        self.assertEqual(casser_rsa(55, 3), (5, 11, 40, 27))
        self.assertEqual(casser_rsa(4867, 7), (31, 157, 4680, 3343))

    def test_hash_exemples(self):
        exemples = {
            "abc": "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
            "": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
            "BSD": "49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93",
        }
        for texte, attendu in exemples.items():
            self.assertEqual(sha256_texte(texte), attendu)

    def test_hash_fichiers(self):
        with tempfile.TemporaryDirectory() as dossier:
            a = Path(dossier) / "a.txt"
            b = Path(dossier) / "b.txt"
            a.write_bytes(b"abc")
            b.write_bytes(b"abc")
            self.assertEqual(sha256_fichier(a), sha256_texte("abc"))
            self.assertTrue(comparer_fichiers(a, b))
            b.write_bytes(b"abcd")
            self.assertFalse(comparer_fichiers(a, b))
            a.write_bytes(b"")
            self.assertEqual(sha256_fichier(a), sha256_texte(""))

    def test_recherche(self):
        self.assertEqual(chercher_mot_de_passe(sha256_texte("AAAA")), ("AAAA", 1))
        self.assertEqual(chercher_mot_de_passe(sha256_texte("ZZZZ")), ("ZZZZ", 456976))
        self.assertEqual(chercher_mot_de_passe(sha256_texte("1234")), (None, 456976))
        with self.assertRaises(ValueError):
            chercher_mot_de_passe("abc")

    def test_challenges(self):
        # Les réponses ne sont pas nécessaires au fonctionnement des algorithmes.
        mot1 = dechiffrer_mot(CHIFFRE_1, 6299, 12193)
        self.assertEqual(len(mot1), 8)
        self.assertEqual(chiffrer_mot(mot1, 19, 12193), CHIFFRE_1)
        _, _, _, d = casser_rsa(4867, 7)
        mot2 = dechiffrer_mot(CHIFFRE_2, d, 4867)
        self.assertEqual(len(mot2), 8)
        self.assertEqual(chiffrer_mot(mot2, 7, 4867), CHIFFRE_2)
        mot, _ = chercher_mot_de_passe(EMPREINTE)
        self.assertEqual(len(mot), 4)
        self.assertEqual(sha256_texte(mot), EMPREINTE)


if __name__ == "__main__":
    unittest.main()
