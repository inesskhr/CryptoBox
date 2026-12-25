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

def comparer(trace, empreintes, scale):
    t = cv2.resize(trace, None, fx=scale, fy=scale)
    return sorted([( *score(t, e), cle, e) for cle,e in empreintes], key=lambda r:r[0], reverse=True)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--trace', default='trace.png')
    p.add_argument('--zip', default='empreintes_TP4_equipes.zip')
    p.add_argument('--scale', type=float, default=1.15, help='Echelle de l’analyse complémentaire')
    args = p.parse_args()
    trace = cv2.imread(args.trace, 0)
    if trace is None: raise ValueError('Trace introuvable')
    with zipfile.ZipFile(args.zip) as z:
        empreintes = [(Path(n).stem, cv2.imdecode(np.frombuffer(z.read(n), np.uint8), 0)) for n in z.namelist() if n.lower().endswith('.png')]
    strict = comparer(trace, empreintes, 1.0)
    extra = comparer(trace, empreintes, args.scale)
    base = {cle:s for s,_,cle,_ in strict}
    lignes = ['| Clé | Score strict | Score complémentaire |','|---|---:|---:|']
    for s,_,cle,_ in extra:
        lignes.append(f'| {cle} | {base[cle]:.4f} | {s:.4f} |')
    Path('scores.md').write_text(f'Echelle complémentaire : {args.scale}\n\n'+'\n'.join(lignes)+'\n', encoding='utf-8')
    with open('scores_enquete.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['cle','score_strict','score_complementaire'])
        writer.writerows((cle, f'{base[cle]:.4f}', f'{s:.4f}') for s,_,cle,_ in extra)
    print('\n'.join(lignes))
    print('Protocole strict :', strict[0][2] if strict[0][0] > SEUIL else 'INCONNU')
    s,info,cle,e = extra[0]
    if s > SEUIL:
        print('Analyse complémentaire :',cle, dechiffrer(MESSAGE, cle))
        (x,y),(h,w),angle = info
        image = cv2.cvtColor(e, cv2.COLOR_GRAY2BGR)
        cv2.rectangle(image,(2*x,2*y),(2*(x+w)-1,2*(y+h)-1),(0,0,255),3)
        cv2.imwrite('empreinte_annotee.png',image)
        print(f'Zone centrale : x={2*x}, y={2*y}, largeur={2*w}, hauteur={2*h}, angle={angle}')
    else:
        Path('empreinte_annotee.png').unlink(missing_ok=True)
        print('Analyse complémentaire : INCONNU')

if __name__ == '__main__': main()
