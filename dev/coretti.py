"""Crâne de Mariano Coretti (« decomposable virtual skull in 54 anatomically correct elements », CC BY 3.0,
« Created by Mariano Coretti. ») : 22 os et 32 dents séparés, remplace le crâne et les dents Z-Anatomy.
Recalage : similitude (échelle + rotation + translation) sur les centroïdes des os homologues, puis ICP
(similitude, 30 itérations, 90 % des paires les plus proches) sur la surface du crâne Z-Anatomy.
Les deux côtés sont gardés tels quels (pas de miroir) : drapeau nm=1 dans corps.json.
"""
import numpy as np
from scipy.spatial import cKDTree

# nom Coretti -> (base Z-Anatomy, côté) ; DX = droit du sujet, SX = gauche
BONES = {
 'Frontale': ('Frontal bone', ''), 'Occipitale': ('Occipital bone', ''), 'Sfenoide': ('Sphenoid bone', ''),
 'Etmoide': ('Ethmoid bone', ''), 'Vomere': ('Vomer', ''), 'Mandibola': ('Mandible', ''), 'Mascella': ('Maxilla', ''),
}
for it, za in [('Parietale', 'Parietal bone'), ('Temporale', 'Temporal bone'), ('Zigomatico', 'Zygomatic bone'),
               ('Nasale', 'Nasal bone'), ('Lacrimale', 'Lacrimal bone'), ('Palatino', 'Palatine bone'),
               ('Cornetto_inf', 'Inferior nasal concha bone')]:
    BONES[it + '_DX'] = (za, 'D'); BONES[it + '_SX'] = (za, 'G')
# dents, numérotation FDI : quadrant 1 haut droit, 2 haut gauche, 3 bas gauche, 4 bas droit
TOOTH = {1: 'medial incisor', 2: 'lateral incisor', 3: 'canine', 4: 'first premolar', 5: 'second premolar',
         6: 'first molar tooth', 7: 'second molar tooth', 8: 'third molar tooth'}
TEETH = {f'{q}.{n}': (('Upper ' if q in (1, 2) else 'Lower ') + TOOTH[n], 'D' if q in (1, 4) else 'G')
         for q in (1, 2, 3, 4) for n in range(1, 9)}
ALL = {**BONES, **TEETH}
# os Z-Anatomy remplacés
REPL = {b for b, s in BONES.values()} | {b for b, s in TEETH.values()}


def load(path):
    z = np.load(path)
    names = sorted({k.split('|')[0] for k in z.files})
    return {n: (z[n + '|V'].astype(np.float64), z[n + '|F'].astype(np.int64)) for n in names}


def umeyama(A, B):
    """Similitude s,R,t telle que s R A + t ~ B (rotation propre)."""
    ma, mb = A.mean(0), B.mean(0); Ac, Bc = A - ma, B - mb
    U, S, Vt = np.linalg.svd(Bc.T @ Ac); D = np.eye(3); D[2, 2] = np.sign(np.linalg.det(U @ Vt))
    R = U @ D @ Vt; s = (S * np.diag(D)).sum() / (Ac ** 2).sum()
    return s, R, mb - s * R @ ma


def align(cor, target):
    """cor : {nom: (V, F)} ; target : {(base, côté): V (repère app, mm)}. Retourne f(V) et un rapport."""
    A, B = [], []
    for n, (base, side) in BONES.items():
        if n in cor and (base, side) in target: A.append(cor[n][0].mean(0)); B.append(target[(base, side)].mean(0))
    A, B = np.array(A), np.array(B)
    s, R, t = umeyama(A, B)
    res0 = np.linalg.norm((s * (R @ A.T)).T + t - B, axis=1)
    src = np.concatenate([cor[n][0] for n in BONES if n in cor])
    src = src[np.random.default_rng(0).choice(len(src), min(len(src), 60000), replace=False)]
    tgt = np.concatenate(list(target.values())); tree = cKDTree(tgt)
    for _ in range(30):
        P = (s * (R @ src.T)).T + t
        d, j = tree.query(P); keep = d <= np.quantile(d, 0.9)
        s2, R2, t2 = umeyama(P[keep], tgt[j[keep]])
        s, R, t = s2 * s, R2 @ R, s2 * (R2 @ t) + t2
    P = (s * (R @ src.T)).T + t; d, _ = tree.query(P)
    f = lambda V: (s * (R @ np.asarray(V, dtype=np.float64).T)).T + t
    rep = 'crâne Coretti : échelle %.4f, centroïdes résidu moyen %.1f mm (max %.1f) ; surface médiane %.1f mm, 90e centile %.1f mm' % (
        s, res0.mean(), res0.max(), np.median(d), np.quantile(d, 0.9))
    return f, rep
