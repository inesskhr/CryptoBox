"""SHA-256 : texte, fichier, comparaison et bonus pédagogique."""
import hashlib
from itertools import product
from string import ascii_uppercase


def sha256_texte(texte):
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def sha256_fichier(chemin):
    empreinte = hashlib.sha256()
    with open(chemin, "rb") as fichier:
        while True:
            bloc = fichier.read(65536)
            if not bloc:
                break
            empreinte.update(bloc)
    return empreinte.hexdigest()


def comparer_fichiers(chemin1, chemin2):
    return sha256_fichier(chemin1) == sha256_fichier(chemin2)


def chercher_mot_de_passe(empreinte):
    """Challenge local : essayer les 26^4 mots de quatre lettres A-Z."""
    empreinte = empreinte.strip().lower()
    if len(empreinte) != 64 or any(c not in "0123456789abcdef" for c in empreinte):
        raise ValueError("Empreinte SHA-256 hexadécimale de 64 caractères attendue.")
    for essais, lettres in enumerate(product(ascii_uppercase, repeat=4), 1):
        mot = "".join(lettres)
        if sha256_texte(mot) == empreinte:
            return mot, essais
    return None, 26 ** 4
