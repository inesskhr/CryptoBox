import cv2
import numpy as np
import zipfile
from pathlib import Path
import argparse
import csv

MESSAGE = 'RCGJSFPC CV PW EMCEEAV, ADDQW NC KIEA USYVX. DG ADUI WUR VFCSXC.'
SEUIL = 0.60

def score(trace, empreinte):
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape
    meilleur = -1
    info = None
    for angle in range(-60, 61, 3):
        M = cv2.getRotationMatrix2D((w/2, h/2), angle, 1)
        r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = r[h//4:3*h//4, w//4:3*w//4]
        res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
        _, maximum, _, pos = cv2.minMaxLoc(res)
        if maximum > meilleur:
            meilleur = maximum
            info = (pos, centre.shape, angle)
    return meilleur, info

def dechiffrer(texte, cle):
    resultat = ''
    i = 0
    for c in texte:
        if 'A' <= c <= 'Z':
            resultat += chr((ord(c)-ord(cle[i % len(cle)])) % 26 + 65)
            i += 1
        else:
            resultat += c
    return resultat

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--trace', default='trace.png')
    p.add_argument('--zip', default='empreintes_TP4_equipes.zip')
    p.add_argument('--scale', type=float, default=1.0)
    args = p.parse_args()
    trace = cv2.imread(args.trace, 0)
    if trace is None: raise ValueError('Trace introuvable')
    trace = cv2.resize(trace, None, fx=args.scale, fy=args.scale)
    resultats = []
    with zipfile.ZipFile(args.zip) as z:
        for nom in z.namelist():
            if not nom.lower().endswith('.png'): continue
            e = cv2.imdecode(np.frombuffer(z.read(nom), np.uint8), 0)
            s, info = score(trace, e)
            resultats.append((s, Path(nom).stem, info, e))
    resultats.sort(key=lambda x:x[0], reverse=True)
    lignes = ['| Clé | Score |','|---|---:|']
    for s, cle, _, _ in resultats:
        lignes.append(f'| {cle} | {s:.4f} |')
    Path('scores.md').write_text('\n'.join(lignes), encoding='utf-8')
    with open('scores_enquete.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['cle', 'score'])
        writer.writerows((cle, f'{s:.4f}') for s, cle, _, _ in resultats)
    print('\n'.join(lignes))
    s, cle, info, e = resultats[0]
    if s > SEUIL:
        print(cle, dechiffrer(MESSAGE, cle))
        (x,y),(h,w),angle = info
        image = cv2.cvtColor(e, cv2.COLOR_GRAY2BGR)
        cv2.rectangle(image,(2*x,2*y),(2*(x+w),2*(y+h)),(0,0,255),3)
        cv2.imwrite('empreinte_annotee.png',image)
    else:
        Path('empreinte_annotee.png').unlink(missing_ok=True)
        print('INCONNU')

if __name__ == '__main__': main()
