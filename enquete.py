"""TP4 : comparaison des images d'empreintes fournies pour le jeu BSD."""
import argparse
import csv
import re
from dataclasses import dataclass
from pathlib import Path

from vigenere import lettres_seules, normaliser, vigenere_dechiffrer, vigenere_chiffrer

SEUIL = 0.60
RACINE = Path(__file__).resolve().parent
MESSAGE = ("RCGJSFPC CV PW EMCEEAV, ADDQW NC KIEA USYVX.\n"
           "DG ADUI WUR VFCSXC.")
DEBUT = "<!-- ENQUETE_RESULTATS_DEBUT -->"
FIN = "<!-- ENQUETE_RESULTATS_FIN -->"


@dataclass
class Match:
    team: int
    cle: str
    fichier: Path
    score: float
    angle: int
    rectangle: tuple


def charger_image(chemin):
    import cv2
    image = cv2.imread(str(chemin), 0)
    if image is None:
        raise ValueError(f"Image illisible : {chemin}")
    return image


def meilleur_score(trace, empreinte):
    """Algorithme du sujet, avec position et angle du meilleur résultat."""
    import cv2
    if trace.ndim != 2 or empreinte.ndim != 2:
        raise ValueError("Images en niveaux de gris attendues.")
    if min(trace.shape) < 8 or min(empreinte.shape) < 4:
        raise ValueError("Image trop petite.")
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape
    meilleur = -1.0
    meilleur_angle = 0
    rectangle = None
    for angle in range(-60, 61, 3):
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
        r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = r[h // 4:3 * h // 4, w // 4:3 * w // 4]
        ch, cw = centre.shape
        if ch > e.shape[0] or cw > e.shape[1]:
            raise ValueError("Le centre de la trace est plus grand que le suspect.")
        if centre.std() < 1e-8 or e.std() < 1e-8:
            raise ValueError("Image ou centre sans contraste.")
        res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
        _, maximum, _, (x, y) = cv2.minMaxLoc(res)
        if maximum > meilleur or rectangle is None:
            meilleur = float(maximum)
            meilleur_angle = angle
            # Correspondance dans l'image originale avant réduction à 50 %.
            rectangle = (2 * x, 2 * y, 2 * (x + cw), 2 * (y + ch))
    return meilleur, meilleur_angle, rectangle


def score(trace, empreinte):
    return meilleur_score(trace, empreinte)[0]


def comparer_suspects(trace, dossier):
    """Lire chaque fichier teamNUMERO_CLE.png (ou jpg/jpeg/bmp/tif/webp)."""
    trace_image = charger_image(trace)
    dossier = Path(dossier)
    if not dossier.is_dir():
        raise ValueError(f"Dossier de suspects absent : {dossier}")
    resultats, erreurs = [], []
    for fichier in sorted(dossier.iterdir()):
        if fichier.suffix.lower() not in (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"):
            continue
        # Le dossier racine contient aussi la trace et d'éventuelles illustrations.
        if fichier.resolve() == Path(trace).resolve() or fichier.name.lower() in ("trace_team46.png", "coupable_annote.png"):
            continue
        m = re.fullmatch(r"team[_-]?(\d+)[_-]([A-Za-z]+)", fichier.stem, re.I)
        if not m:
            erreurs.append(f"{fichier.name} : nom attendu teamNUMERO_CLE.png")
            continue
        try:
            valeur, angle, rect = meilleur_score(trace_image, charger_image(fichier))
            resultats.append(Match(int(m[1]), m[2].upper(), fichier,
                                   valeur, angle, rect))
        except (ValueError, OSError) as erreur:
            erreurs.append(f"{fichier.name} : {erreur}")
    resultats.sort(key=lambda x: (-x.score, x.team, x.fichier.name))
    return resultats, erreurs


def conclure(resultats, erreurs, originaux, complet):
    """Ne jamais conclure INCONNU à partir d'un carnet incomplet."""
    au_dessus = [r for r in resultats if r.score > SEUIL]
    if erreurs or not resultats or not originaux:
        return "PROVISOIRE", None
    if len(au_dessus) == 1:
        return "SUSPECT", au_dessus[0]
    if len(au_dessus) > 1:
        return "AMBIGU", None
    if complet:
        return "INCONNU", None
    return "INCOMPLET", None


def extraire_code(texte):
    m = re.search(r"\bLE\s+CODE\s+EST\s+([A-Z]+)\s*[.!?]?\s*$", texte)
    if not m:
        raise ValueError("Le texte ne se termine pas par LE CODE EST ...")
    return m[1]


def cles_par_suffixe(message):
    """Indice cryptanalytique distinct du score : essayer les périodes 1 à 9.

    Le suffixe annoncé dans l'énoncé est LE CODE EST, suivi d'un code.
    Les espaces ne consomment pas la clé. Une période compatible n'est
    pas une preuve de correspondance d'empreinte ni une preuve de langue.
    """
    message = normaliser(message)
    motif = re.search(r"\b([A-Z]{2})\s+([A-Z]{4})\s+([A-Z]{3})\s+[A-Z]+[.!?]?\s*$", message)
    if motif is None:
        return []
    debut = len(lettres_seules(message[:motif.start()]))
    segment = "".join(motif.group(i) for i in (1, 2, 3))
    decalages = [(ord(c) - ord(m)) % 26 for c, m in zip(segment, "LECODEEST")]
    candidats = []
    for longueur in range(1, len(decalages) + 1):
        cases = [None] * longueur
        for i, decalage in enumerate(decalages):
            j = (debut + i) % longueur
            if cases[j] not in (None, decalage):
                break
            cases[j] = decalage
        else:
            if all(x is not None for x in cases):
                cle = "".join(chr(65 + x) for x in cases)
                candidats.append((cle, vigenere_dechiffrer(message, cle)))
    return candidats


def annoter(match, destination):
    """Tracer la zone réellement utilisée par matchTemplate."""
    import cv2
    image = cv2.imread(str(match.fichier))
    if image is None:
        raise ValueError("Image à annoter illisible.")
    x1, y1, x2, y2 = match.rectangle
    h, w = image.shape[:2]
    cv2.rectangle(image, (x1, y1), (min(x2 - 1, w - 1), min(y2 - 1, h - 1)),
                  (0, 0, 255), max(2, w // 150))
    # Bande blanche hors de l'image : ne masque pas les crêtes.
    image = cv2.copyMakeBorder(image, 0, 50, 0, 0, cv2.BORDER_CONSTANT, value=(255,255,255))
    cv2.putText(image, f"Team {match.team} | {match.cle}", (5, h + 19),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.putText(image, f"Score {match.score:.4f} | angle {match.angle} deg",
                (5, h + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1, cv2.LINE_AA)
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(destination), image):
        raise OSError(f"Impossible d'enregistrer {destination}")


def bilan_markdown(resultats, erreurs, statut, gagnant, originaux, complet,
                   message, annotation=None):
    lignes = [
        f"Seuil du sujet : score strictement supérieur à **{SEUIL:.2f}**.",
        f"Images annoncées originales et à l'échelle : {'oui' if originaux else 'non (captures recadrées ou qualité non confirmée)'}.",
        f"Carnet annoncé complet : {'oui' if complet else 'non'}.",
        "",
        "| Team | Clé | Score | Angle | Dépasse 0,60 ? |",
        "| --- | --- | ---: | ---: | --- |",
    ]
    for r in resultats:
        lignes.append(f"| {r.team} | {r.cle} | {r.score:.6f} | {r.angle}° | {'Oui' if r.score > SEUIL else 'Non'} |")
    if erreurs:
        lignes.extend(["", "**Images non évaluées :**"] + ["- " + e for e in erreurs])
    lignes.extend(["", f"**Statut : {statut}.**"])
    if gagnant:
        clair = vigenere_dechiffrer(message, gagnant.cle)
        try:
            code = extraire_code(clair)
        except ValueError:
            lignes.append("La clé du suspect ne donne pas la structure attendue. Vérification nécessaire ; aucun flag validé.")
        else:
            assert vigenere_chiffrer(clair, gagnant.cle) == normaliser(message)
            lignes.extend([f"Team retenue : {gagnant.team}. Clé : `{gagnant.cle}`.",
                           f"Message déchiffré : {clair.replace(chr(10), ' ')}",
                           f"**Code : `{code}`.**"])
            if annotation:
                lignes.extend(["", f"![Zone de correspondance du centre de la trace]({annotation})"])
            if len(resultats) > 1:
                second = resultats[1]
                lignes.append(f"Deuxième score : team {second.team}, {second.score:.6f}. "
                              "Il reste inférieur au seuil ; une ressemblance ne suffit pas à identifier le coupable.")
    elif statut == "INCONNU":
        lignes.append("Aucun score ne dépasse le seuil avec le carnet complet et les images originales : faux doigt. Réponse : `INCONNU`.")
    elif statut == "AMBIGU":
        lignes.append("Plusieurs scores dépassent le seuil : vérifier les données et les éventuels doublons avant de conclure.")
    else:
        lignes.append("Impossible de trancher entre vrai coupable, faux jumeau et faux doigt. "
                      "Ne pas envoyer INCONNU sur la seule base du carnet partiel.")
    return "\n".join(lignes)


def actualiser_readme(chemin, bilan):
    chemin = Path(chemin)
    contenu = chemin.read_text(encoding="utf-8")
    bloc = DEBUT + "\n\n" + bilan + "\n\n" + FIN
    if DEBUT in contenu and FIN in contenu:
        avant, reste = contenu.split(DEBUT, 1)
        _, apres = reste.split(FIN, 1)
        contenu = avant + bloc + apres
    else:
        contenu = contenu.rstrip() + "\n\n" + bloc + "\n"
    chemin.write_text(contenu, encoding="utf-8")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--trace", type=Path, default=RACINE / "trace_team46.png")
    p.add_argument("--suspects", type=Path, default=RACINE)
    p.add_argument("--message", type=Path, help="Fichier UTF-8 du message, sinon celui de la team 46")
    p.add_argument("--originaux", action="store_true", help="Confirme que les images sont originales, à la même échelle")
    p.add_argument("--complet", action="store_true", help="Confirme que le carnet contient toute la promo")
    p.add_argument("--readme", action="store_true", help="Actualiser le bloc de résultats du README")
    args = p.parse_args(argv)
    message = args.message.read_text(encoding="utf-8") if args.message else MESSAGE
    resultats, erreurs = comparer_suspects(args.trace, args.suspects)
    statut, gagnant = conclure(resultats, erreurs, args.originaux, args.complet)
    destination = RACINE / "scores_enquete.csv"
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["team", "cle", "fichier", "score", "angle", "depasse_seuil"])
        for r in resultats:
            w.writerow([r.team, r.cle, r.fichier.name, f"{r.score:.9f}", r.angle, r.score > SEUIL])
    annotation = None
    if gagnant:
        try:
            extraire_code(vigenere_dechiffrer(message, gagnant.cle))
        except ValueError:
            pass
        else:
            annoter(gagnant, RACINE / "coupable_annote.png")
            annotation = "coupable_annote.png"
    bilan = bilan_markdown(resultats, erreurs, statut, gagnant, args.originaux,
                            args.complet, message, annotation)
    print(bilan)
    if statut not in ("SUSPECT", "INCONNU"):
        candidats = cles_par_suffixe(message)
        if candidats:
            print("\nIndice indépendant (ne valide pas le flag) :")
            for cle, clair in candidats:
                print(f"  {cle} : {clair.replace(chr(10), ' ')}")
    if args.readme:
        actualiser_readme(RACINE / "README.md", bilan)


if __name__ == "__main__":
    main()
