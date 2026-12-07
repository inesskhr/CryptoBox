"""RSA pédagogique : calculs élémentaires, sans bibliothèque RSA."""
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def est_premier(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def verifier_e(e, phi):
    if not 1 < e < phi:
        return False
    # On essaie tous les diviseurs demandés dans le sujet.
    for i in range(2, e + 1):
        if e % i == 0 and phi % i == 0:
            return False
    return True


def trouver_d(e, phi):
    if not verifier_e(e, phi):
        raise ValueError("e doit être premier avec phi et compris entre 2 et phi-1.")
    for d in range(1, phi):
        if (e * d) % phi == 1:
            return d
    raise ValueError("Aucun inverse trouvé.")


def fabriquer_cles(p, q, e):
    if p == q or not est_premier(p) or not est_premier(q):
        raise ValueError("p et q doivent être deux nombres premiers distincts.")
    n = p * q
    phi = (p - 1) * (q - 1)
    d = trouver_d(e, phi)
    return n, phi, d


def puissance_mod(m, e, n):
    if e < 0 or n <= 1:
        raise ValueError("Exposant négatif ou module invalide.")
    r = 1
    for _ in range(e):
        r = (r * m) % n
    return r


def chiffrer_nombre(m, e, n):
    if not 0 <= m < n or e <= 0:
        raise ValueError("Nombre ou exposant invalide.")
    return puissance_mod(m, e, n)


def dechiffrer_nombre(c, d, n):
    return chiffrer_nombre(c, d, n)


def chiffrer_mot(mot, e, n):
    mot = mot.upper()
    if n <= 25 or any(c not in ALPHABET for c in mot):
        raise ValueError("n > 25 et lettres A-Z uniquement.")
    return [chiffrer_nombre(ALPHABET.index(c), e, n) for c in mot]


def dechiffrer_mot(nombres, d, n):
    if n <= 25:
        raise ValueError("n doit être supérieur à 25.")
    resultat = ""
    for c in nombres:
        m = dechiffrer_nombre(c, d, n)
        if not 0 <= m <= 25:
            raise ValueError("La valeur déchiffrée ne correspond pas à une lettre.")
        resultat += ALPHABET[m]
    return resultat


def factoriser(n):
    # Chercher le premier diviseur non trivial de n.
    for p in range(2, n):
        if p * p > n:
            break
        if n % p == 0:
            q = n // p
            if p != q and est_premier(p) and est_premier(q):
                return p, q
            raise ValueError("n n'est pas le produit de deux premiers distincts.")
    raise ValueError("Aucune factorisation RSA trouvée.")


def casser_rsa(n, e):
    p, q = factoriser(n)
    _, phi, d = fabriquer_cles(p, q, e)
    return p, q, phi, d
