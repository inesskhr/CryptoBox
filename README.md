# CryptoBox – TP1, TP2, TP3 et TP4

**Binôme 46**

Sakhraoui Nada Inès

## Objectif

CryptoBox est un outil en Python permettant de chiffrer et de déchiffrer un message avec trois méthodes : César, substitution et transposition par colonnes. Les TP1 à TP3 utilisent uniquement la bibliothèque standard de Python. Le TP4 nécessite OpenCV pour traiter les images.

## Utilisation

Il faut avoir Python 3 installé. Depuis le dossier du projet, lancer :

```text
python cryptobox.py
```

Le menu permet de choisir une méthode, de saisir un message et une clé, puis d'afficher le résultat. L'option 3 affiche les 25 possibilités de César.

Les messages sont en lettres A à Z sans espaces ni accents. Le menu convertit les minuscules en majuscules. La clé de substitution doit être une permutation de l'alphabet. Pour la transposition, les colonnes sont triées par ordre alphabétique du mot-clé. En cas de lettres identiques, on conserve leur ordre de gauche à droite. La dernière ligne est complétée par des X ; au déchiffrement, on conserve ces X car ils peuvent aussi appartenir au message original.

## Exemples de test

| Méthode | Message | Clé | Résultat du chiffrement |
| --- | --- | --- | --- |
| César | BONJOUR | 3 | ERQMRXU |
| Substitution | ATTAQUE | QWERTYUIOPASDFGHJKLZXCVBNM | QZZQJXT |
| Transposition | RENDEZVOUSAMIDI | PORTE | ESIEVMRZANOIDUD |

Pour lancer les tests automatiques :

```text
python -m unittest -v
```

## Challenge du binôme 46

Le message intercepté est MDDRHRCRPWUR. L'ordre du chiffrement est : transposition (MANCHE), César (clé inconnue), substitution (FNGIWDCLJBRYSMVOTHAZPXEQKU).

Pour résoudre le challenge, lancer :

```text
python challenge.py
```

Le programme inverse d'abord la substitution, puis teste les 25 clés de César. Pour chaque clé, il inverse aussi la transposition. Il suffit de choisir le résultat lisible ; le programme affiche le message final et le flag composé des huit premières lettres.

## Organisation du projet

- cryptobox.py : fonctions de chiffrement et de déchiffrement, menu principal.

- challenge.py : résolution du challenge avec les fonctions de CryptoBox.

- test_cryptobox.py : tests des trois méthodes et du challenge.

- README.md : présentation et mode d'emploi.

Sur certains ordinateurs, il faut utiliser python3 au lieu de python.

## TP2 : Vigenère et casseur automatique

### Objectif et lancement

On complète CryptoBox avec Vigenère. Les options 1 à 7 du TP1 restent disponibles. Il n'y a rien à installer en plus de Python 3.

```text
python cryptobox.py
```

Nouvelles options :

- 8 : chiffrer avec Vigenère ;

- 9 : déchiffrer avec Vigenère ;

- 10 : retrouver une clé de longueur connue ;

- 11 : essayer les longueurs de 2 à 10.

Pour les longs textes, répondre « o » à la question « Lire un fichier texte ? » et saisir le nom du fichier (par exemple challenge2.txt). Pour les messages courts, répondre « n » puis saisir le texte.

### Partie A : principe du chiffrement

On normalise le message avec normaliser : majuscules et accents retirés grâce à unicodedata (bibliothèque standard de Python). Les lettres sont numérotées de 0 à 25. Pour chaque lettre, on utilise la lettre de la clé à la position j % len(cle).

Chiffrement : C = (M + K) mod 26.   Déchiffrement : M = (C - K) mod 26.

Le compteur j n'avance que sur les lettres A-Z. Les espaces, retours à la ligne, chiffres et signes de ponctuation sont recopiés. La clé doit être non vide et composée uniquement de lettres après normalisation.

| Message | Clé | Chiffrement |
| --- | --- | --- |
| ATTAQUE A L’AUBE | CLE | CEXCBYG L P’CFFG |
| LA CLE, 14H | TP | EP VAX, 14W |

### Partie B : principe du casseur

1. On garde seulement les lettres du texte chiffré.

1. Pour une longueur L, on construit L colonnes : lettres[i::L].

1. Dans chaque colonne, Counter compte les lettres. On récupère la plus fréquente.

1. On suppose que cette lettre correspond au E du français (rang 4). Le décalage vaut (rang_lettre - 4) % 26.

1. On convertit chaque décalage en lettre puis on assemble la clé. On vérifie le résultat avec le déchiffrement de la partie A.

Cette méthode statistique fonctionne si E domine dans chaque colonne. Elle peut se tromper sur un texte trop court ou atypique. La clé n'est pas codée en dur dans le casseur.

### Bonus : longueur inconnue

On applique le même casseur pour toutes les longueurs de 2 à 10, dans l'ordre croissant. Le programme affiche chaque clé candidate avec un extrait du texte déchiffré. On choisit la plus petite longueur qui donne du français lisible, car un multiple de la longueur peut aussi fonctionner. On affiche ensuite le texte complet et la clé. Conformément à la dernière consigne, seule la clé est à saisir sur la plateforme pour le bonus.

### Résolution des trois challenges

```text
python challenge_tp2.py
```

Le script utilise les fonctions générales de vigenere.py. Pour le premier challenge, il utilise la clé donnée. Pour le deuxième, il lit challenge2.txt et applique le casseur avec L = 9. Pour le bonus, il lit bonus_tp2.txt, affiche les neuf essais, puis demande la plus petite longueur lisible. Le script vérifie également le rechiffrement des résultats.

### Tests du TP1 et du TP2

```text
python -m unittest -v
```

Les tests couvrent les deux exemples du sujet, les accents, la ponctuation, les chiffres, les clés invalides, les aller-retour, la division en colonnes et le casseur. Les neuf tests du TP1 restent inchangés.

```text
Ran 18 tests
OK
```

### Fichiers ajoutés pour le TP2

- vigenere.py : chiffrement, déchiffrement et casseur fréquentiel.

- challenge_tp2.py : résolution des trois challenges.

- challenge2.txt : texte chiffré du challenge 2.

- bonus_tp2.txt : texte chiffré du bonus.

- test_vigenere.py : tests automatiques du TP2.

Le fichier cryptobox.py a été complété par les nouvelles options du menu. challenge.py et test_cryptobox.py du TP1 sont conservés.

## TP3 : RSA jouet et empreintes SHA-256

### Lancement

Python 3 suffit, aucune installation de paquet supplémentaire. Depuis le dossier du projet :

```text
python cryptobox.py
```

Les options 1 à 11 des TP précédents sont conservées. L'option 12 ouvre le sous-menu RSA (fabrication de clés, nombres, mots et casse RSA). L'option 13 ouvre le sous-menu SHA-256 (texte, fichier, comparaison et bonus). L'option 0 revient au menu principal ou quitte le programme.

### Partie A : RSA jouet

Le module rsa_jouet.py commence par vérifier que p et q sont premiers et distincts, puis calcule n = p × q et phi = (p − 1) × (q − 1). On choisit un entier e tel que 1 < e < phi. Pour vérifier e, on teste tous les diviseurs de 2 à e : aucun ne doit diviser à la fois e et phi.

La fonction trouver_d essaie les entiers à partir de 1 jusqu'à obtenir (e × d) modulo phi = 1. La clé publique est (n, e), la clé privée est (n, d).

La fonction puissance_mod initialise r à 1, puis répète exactement e fois l'opération r = (r × m) modulo n. Le déchiffrement fait la même opération avec d à la place de e. Aucune bibliothèque RSA ni fonction de puissance modulaire prédéfinie n'est utilisée.

Pour un mot, chaque lettre est convertie en entier avec A = 0, B = 1, ..., Z = 25, puis chiffrée séparément. Le module n doit dépasser 25. Les mots doivent être composés de lettres A-Z (les minuscules sont converties). Les nombres doivent appartenir à l'intervalle de 0 à n − 1.

Pour la casse RSA, on essaie les diviseurs successifs de n à partir de 2. Dès qu'on trouve p, on calcule q = n // p, puis phi et d avec les fonctions précédentes. La recherche s'arrête au-delà de la racine carrée de n, car un facteur non trivial doit être inférieur ou égal à cette valeur.

Ce RSA est uniquement pédagogique : les petits nombres et le chiffrement lettre par lettre ne conviennent pas à la protection de vraies données.

### Exemples RSA

| Calcul | Résultat attendu et obtenu |
| --- | --- |
| p = 5, q = 11, e = 3 | n = 55, phi = 40, d = 27 |
| Chiffrer 9 (n = 55, e = 3) | 14 |
| Déchiffrer 14 (n = 55, d = 27) | 9 |
| Chiffrer BSD (n = 55, e = 3) | 1 2 27 |
| p = 61, q = 53, e = 17 | n = 3233, phi = 3120, d = 2753 |
| Chiffrer 65 (n = 3233, e = 17) | 2790 |

### Partie B : empreintes SHA-256

Le module empreintes.py emploie la bibliothèque standard hashlib, comme demandé dans le sujet.

- Texte : encodage UTF-8 puis calcul SHA-256. On garde exactement les espaces, accents et majuscules/minuscules du texte.

- Fichier : ouverture en mode binaire et lecture par blocs de 65 536 octets. Chaque bloc est transmis à l'objet de calcul de l'empreinte. Cela évite de charger tout le fichier en mémoire.

- Comparaison : on compare les deux empreintes hexadécimales. Une différence indique un contenu différent ; une égalité indique des contenus identiques en pratique. Le nom du fichier n'intervient pas.

- Bonus pédagogique : on parcourt toutes les combinaisons de quatre lettres A-Z dans l'ordre alphabétique (26^4 = 456 976 possibilités) avec itertools.product. Chaque mot est haché et comparé à l'empreinte donnée ; on s'arrête dès qu'il correspond. Aucun nouvel outil externe n'est nécessaire.

### Empreintes des trois textes du professeur

| Texte | SHA-256 |
| --- | --- |
| abc | ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad |
| texte vide | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| BSD | 49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93 |

### Challenges du binôme 46

```text
python challenge_tp3.py
```

Le script utilise les modules génériques. Le premier challenge déchiffre les huit nombres avec la clé privée fournie. Le deuxième factorise n = 4867, retrouve la clé privée et déchiffre le second message. Le bonus recherche le mot de quatre lettres correspondant à l'empreinte fournie. Les réponses ne sont pas codées en dur dans les algorithmes.

### Tests

```text
python -m unittest -v
```

Les tests du TP3 couvrent les exemples imposés, les clés invalides, le chiffrement et le déchiffrement des mots, les empreintes de fichiers vides ou non, la comparaison de fichiers, la recherche exhaustive et les challenges. Les 18 tests précédents sont conservés.

```text
Ran 30 tests
OK
```

### Fichiers du TP3

- rsa_jouet.py : calculs RSA et factorisation.

- empreintes.py : SHA-256 et recherche du bonus.

- menu_tp3.py : interface des nouvelles fonctionnalités.

- challenge_tp3.py : résolution des trois challenges.

- test_tp3.py : tests du TP3.

Les fichiers cryptobox.py et README.md sont actualisés. Tous les autres fichiers des TP1 et TP2 sont conservés.

---

## CryptoBox — TP4 : L’interro a fuité

**Sakhraoui Nada Inès — Team 46**

### Méthode

La trace originale (256 × 256 pixels) est comparée aux 49 empreintes de police. Le protocole fourni est conservé : réduction de moitié, rotations de -60° à +60° par pas de 3°, extraction du centre, corrélation normalisée TM_CCOEFF_NORMED. Seuil strict : score > 0,60.

```bash
pip install opencv-python numpy
python enquete.py
```

Le programme effectue deux analyses : le protocole strict sans modification, puis une analyse exploratoire avec agrandissement de la trace de 15 %, appliqué uniformément aux 49 empreintes. Cette adaptation n’est pas prescrite par l’énoncé. Les fichiers originaux restent inchangés.

### Scores des 49 empreintes

Echelle complémentaire : 1.15

| Clé | Score strict | Score complémentaire |
|---|---:|---:|
| CYPRES | 0.2863 | 0.8526 |
| PLATANE | 0.3581 | 0.4048 |
| GLYCINE | 0.2573 | 0.4031 |
| CORIANDRE | 0.3780 | 0.3975 |
| MELEZE | 0.2775 | 0.3911 |
| HETRE | 0.3490 | 0.3899 |
| BASILIC | 0.2953 | 0.3848 |
| NOYER | 0.4085 | 0.3769 |
| ROMARIN | 0.2820 | 0.3758 |
| BAMBOU | 0.2729 | 0.3754 |
| MUSCADE | 0.3481 | 0.3723 |
| CERISIER | 0.3732 | 0.3697 |
| BOULEAU | 0.2378 | 0.3668 |
| FRAMBOISE | 0.3271 | 0.3667 |
| TILLEUL | 0.3088 | 0.3606 |
| MIMOSA | 0.3066 | 0.3602 |
| POIVRIER | 0.4335 | 0.3593 |
| TULIPE | 0.2760 | 0.3500 |
| AMANDE | 0.4144 | 0.3470 |
| PIVOINE | 0.2561 | 0.3424 |
| SAFRAN | 0.3578 | 0.3412 |
| PEUPLIER | 0.2495 | 0.3398 |
| GINGEMBRE | 0.2694 | 0.3315 |
| MENTHE | 0.4239 | 0.3307 |
| CHENE | 0.4213 | 0.3285 |
| VANILLE | 0.3559 | 0.3247 |
| SEQUOIA | 0.4690 | 0.3192 |
| PIMENT | 0.3681 | 0.3187 |
| FIGUIER | 0.4660 | 0.3180 |
| JASMIN | 0.3831 | 0.3161 |
| TAMARIN | 0.3488 | 0.3159 |
| CUMIN | 0.2955 | 0.3158 |
| ANIS | 0.3528 | 0.3129 |
| NOISETTE | 0.3185 | 0.3115 |
| LILAS | 0.2688 | 0.3092 |
| SAPIN | 0.3730 | 0.3079 |
| ACACIA | 0.3304 | 0.3032 |
| FUSAIN | 0.3428 | 0.2996 |
| CITRON | 0.2422 | 0.2950 |
| ORCHIDEE | 0.3181 | 0.2945 |
| EBENE | 0.4062 | 0.2938 |
| ERABLE | 0.3983 | 0.2833 |
| MYRTILLE | 0.3301 | 0.2676 |
| ORANGER | 0.3674 | 0.2663 |
| CANNELLE | 0.3542 | 0.2645 |
| PECHER | 0.3187 | 0.2543 |
| LAVANDE | 0.3638 | 0.2539 |
| OLIVIER | 0.3138 | 0.2395 |
| COTON | 0.3532 | 0.2323 |

### Résultat et interprétation des pièges

Le protocole strict donne INCONNU : SEQUOIA atteint 0,4690, sous le seuil. CYPRES atteint 0,2863. Ce résultat seul est compatible avec un faux doigt, mais ne permet pas de confirmer ce piège.

Une recherche exploratoire d’échelle donne pour CYPRES : 0,6544 à 1,10 ; 0,8526 à 1,15 ; 0,8346 à 1,18 ; 0,7832 à 1,20. À 1,15, CYPRES est seul au-dessus du seuil ; le deuxième score (PLATANE) est 0,4048. Le facteur 1,15 est choisi après ces essais, et non fixé a priori. Le faux jumeau est une empreinte ressemblante dont le score reste inférieur au seuil ; aucun faux jumeau particulier n’est établi ici. L’analyse complémentaire suggère un décalage d’échelle plutôt qu’un faux doigt, sans établir l’origine de ce décalage.

### Déchiffrement Vigenère

Message : `RCGJSFPC CV PW EMCEEAV, ADDQW NC KIEA USYVX. DG ADUI WUR VFCSXC.`

Clé CYPRES : **PERSONNE NE LE CONNAIT, COMME LE VRAI SUJET. LE CODE EST GOYAVE.**

Code issu de l’analyse complémentaire : **GOYAVE** (`BSD{GOYAVE}`). Résultat strict : **INCONNU**. La cohérence du déchiffrement renforce l’identification complémentaire, dont la conformité au barème reste à l’appréciation de l’enseignant.

### Bonus : localisation de la trace

![CYPRES — zone centrale correspondante, analyse complémentaire](empreinte_annotee.png)

Le rectangle rouge indique la zone centrale utilisée par la corrélation sur l’empreinte originale CYPRES : x=72, y=210, largeur=148, hauteur=148 pixels, origine en haut à gauche. Angle de rotation de la trace : +42° selon OpenCV. Score : 0,8526, facteur 1,15. Il s’agit de la zone centrale comparée, pas du contour intégral de la trace.

### Tests

```bash
python -m pytest -q
```

