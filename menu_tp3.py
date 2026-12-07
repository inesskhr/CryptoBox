"""Sous-menus des modules RSA et SHA-256."""
from rsa_jouet import (fabriquer_cles, chiffrer_nombre, dechiffrer_nombre,
                       chiffrer_mot, dechiffrer_mot, casser_rsa)
from empreintes import (sha256_texte, sha256_fichier, comparer_fichiers,
                        chercher_mot_de_passe)


def entier(question):
    return int(input(question))


def menu_rsa():
    print("\nRSA jouet :")
    print("1. Fabriquer les clés")
    print("2. Chiffrer un nombre")
    print("3. Déchiffrer un nombre")
    print("4. Chiffrer un mot")
    print("5. Déchiffrer un mot")
    print("6. Casser RSA (clé publique)")
    print("0. Retour")
    choix = input("Votre choix : ").strip()
    if choix == "0":
        return
    if choix == "1":
        p = entier("p : ")
        q = entier("q : ")
        e = entier("e : ")
        n, phi, d = fabriquer_cles(p, q, e)
        print(f"n = {n}, phi = {phi}, d = {d}")
        print(f"Clé publique : ({n}, {e}) ; privée : ({n}, {d})")
    elif choix in ("2", "3", "4", "5", "6"):
        n = entier("n : ")
        exposant = entier("e : " if choix in ("2", "4", "6") else "d : ")
        if choix == "2":
            print("Résultat :", chiffrer_nombre(entier("Nombre : "), exposant, n))
        elif choix == "3":
            print("Résultat :", dechiffrer_nombre(entier("Nombre chiffré : "), exposant, n))
        elif choix == "4":
            print("Résultat :", *chiffrer_mot(input("Mot : "), exposant, n))
        else:
            if choix == "6":
                p, q, phi, exposant = casser_rsa(n, exposant)
                print(f"p = {p}, q = {q}, phi = {phi}, d = {exposant}")
            nombres = [int(x) for x in input("Nombres séparés par des espaces : ").split()]
            print("Résultat :", dechiffrer_mot(nombres, exposant, n))
    else:
        print("Choix invalide.")


def menu_sha():
    print("\nSHA-256 :")
    print("1. Empreinte d'un texte")
    print("2. Empreinte d'un fichier")
    print("3. Comparer deux fichiers")
    print("4. Bonus : chercher quatre lettres majuscules")
    print("0. Retour")
    choix = input("Votre choix : ").strip()
    if choix == "0":
        return
    if choix == "1":
        print("Empreinte :", sha256_texte(input("Texte exact : ")))
    elif choix == "2":
        print("Empreinte :", sha256_fichier(input("Chemin du fichier : ")))
    elif choix == "3":
        identiques = comparer_fichiers(input("Premier fichier : "), input("Second fichier : "))
        print("Fichiers identiques." if identiques else "Fichiers différents (modifiés).")
    elif choix == "4":
        mot, essais = chercher_mot_de_passe(input("Empreinte : "))
        print("Mot trouvé :" if mot else "Aucun résultat :", mot, "| essais :", essais)
    else:
        print("Choix invalide.")
