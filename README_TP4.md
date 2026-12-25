## CryptoBox — TP4 : L’interro a fuité

**Sakhraoui Nada Inès — Team 46**

### Méthode
Comparaison des 49 empreintes du fichier de police avec la trace USB en niveaux de gris. Le programme utilise le score OpenCV fourni : réduction de moitié, rotations de -60° à +60° par pas de 3°, extraction du centre et corrélation normalisée TM_CCOEFF_NORMED. Seuil strict : score > 0,60.

La trace disponible est une capture d’écran recadrée (345 × 345 pixels), et non le PNG original. Un facteur de 0,875 a été retenu après essais d’échelle sur CYPRES, identifié indépendamment par le déchiffrement. Tous les suspects sont ensuite comparés à cette même échelle. Les scores sont donc ceux de cette reconstruction, pas ceux de la trace originale. Sans correction, CYPRES obtient 0,2917. Pour une trace originale, utiliser `--scale 1`.

### Exécution

```bash
pip install opencv-python numpy
python enquete.py --zip empreintes_TP4_equipes.zip
```

Placer le ZIP de police fourni par l’enseignant dans le dossier du programme.

### Scores

| Clé | Score |
|---|---:|
| CYPRES | 0.8634 |
| ROMARIN | 0.3953 |
| GLYCINE | 0.3887 |
| BAMBOU | 0.3700 |
| MELEZE | 0.3699 |
| CORIANDRE | 0.3697 |
| BOULEAU | 0.3650 |
| POIVRIER | 0.3614 |
| PIVOINE | 0.3589 |
| BASILIC | 0.3587 |
| MUSCADE | 0.3543 |
| PLATANE | 0.3495 |
| GINGEMBRE | 0.3406 |
| MIMOSA | 0.3400 |
| FRAMBOISE | 0.3391 |
| CERISIER | 0.3368 |
| TILLEUL | 0.3360 |
| AMANDE | 0.3324 |
| LILAS | 0.3317 |
| PEUPLIER | 0.3252 |
| TULIPE | 0.3232 |
| CUMIN | 0.3194 |
| SAFRAN | 0.3189 |
| NOYER | 0.3155 |
| ORCHIDEE | 0.3143 |
| HETRE | 0.3139 |
| FIGUIER | 0.3039 |
| VANILLE | 0.3034 |
| CITRON | 0.2982 |
| ANIS | 0.2961 |
| SEQUOIA | 0.2937 |
| PIMENT | 0.2916 |
| CHENE | 0.2862 |
| MENTHE | 0.2796 |
| NOISETTE | 0.2789 |
| FUSAIN | 0.2716 |
| ERABLE | 0.2716 |
| ACACIA | 0.2662 |
| JASMIN | 0.2661 |
| EBENE | 0.2646 |
| SAPIN | 0.2561 |
| TAMARIN | 0.2540 |
| LAVANDE | 0.2413 |
| ORANGER | 0.2386 |
| MYRTILLE | 0.2368 |
| CANNELLE | 0.2312 |
| COTON | 0.2161 |
| PECHER | 0.2115 |
| OLIVIER | 0.2003 |
### Résultat et piège
CYPRES est le seul candidat au-dessus du seuil (0,8634). ROMARIN est le meilleur autre candidat (0,3953). Les empreintes en boucle peuvent se ressembler visuellement : le piège est compatible avec un faux jumeau, mais son identité intentionnelle n’est pas démontrée. Le faux doigt est écarté par le score de CYPRES et le déchiffrement cohérent.

### Déchiffrement Vigenère
Clé : `CYPRES`. Les espaces et la ponctuation sont conservés sans avancer dans la clé. Pour chaque lettre, P = (C - K) modulo 26.

Message : PERSONNE NE LE CONNAIT, COMME LE VRAI SUJET. LE CODE EST GOYAVE.

**Flag : `BSD{GOYAVE}`**

### Bonus : localisation
Le rectangle rouge indique la zone centrale de la trace retrouvée par corrélation, et non le contour complet du fragment.

![Empreinte CYPRES annotée](empreinte_annotee.png)
