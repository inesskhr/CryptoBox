"""Les trois challenges du TP3, binôme 46."""
from rsa_jouet import dechiffrer_mot, casser_rsa, chiffrer_mot
from empreintes import chercher_mot_de_passe, sha256_texte

CHIFFRE_1 = [3021, 9151, 11374, 121, 11374, 9942, 3021, 1556]
CHIFFRE_2 = [3386, 1020, 1654, 1903, 253, 3335, 3656, 1020]
EMPREINTE = "92636e0e528ddc7f0d830e71e10d2beae7d8c8caf62dd350e9917ad3460d2a3b"


def main():
    mot1 = dechiffrer_mot(CHIFFRE_1, 6299, 12193)
    print("Challenge 1 - RSA :", mot1)

    p, q, phi, d = casser_rsa(4867, 7)
    print(f"Challenge 2 - p={p}, q={q}, phi={phi}, d={d}")
    mot2 = dechiffrer_mot(CHIFFRE_2, d, 4867)
    assert chiffrer_mot(mot2, 7, 4867) == CHIFFRE_2
    print("Challenge 2 - Casse RSA :", mot2)

    mot, essais = chercher_mot_de_passe(EMPREINTE)
    if mot is not None:
        assert sha256_texte(mot) == EMPREINTE
    print("Bonus :", mot, "| essais :", essais)


if __name__ == "__main__":
    main()
