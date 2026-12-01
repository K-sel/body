"""v2 : + tendons/cartilages par sommet, fonction Z-Anatomy, insertions, groupes d'os.
Z-Anatomy (Startup.blend exporté en npz) -> corps.json + corps.b64.txt pour l'app.
Usage: python convert_za.py za_meshes.npz za_patches.json bp3d_zip isa_element_parts.txt outdir
Côté droit + structures médianes seulement ; le côté gauche est recréé en miroir dans l'app.
"""
import sys, os, re, json, struct, base64, zipfile, collections
import numpy as np, pyfqmr
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(__file__))
from za_names import *
from za_layout import LAYOUT, ALIAS_SECT, NAME, ALIAS
# clé -> (section, loge, rang)
LAY = {k: (sec, loge, r) for sec, lg in LAYOUT.items() for loge, ks in lg for k, r in ks}
_mk = {v[0] for v in MUS.values() if v[2] != W}
assert not (_mk - set(LAY)), ('muscles sans rang', sorted(_mk - set(LAY)))
assert not (set(LAY) - _mk), ('rang sans muscle', sorted(set(LAY) - _mk))

npz, patchf, bpzip, bplist, outdir = sys.argv[1:6]
R = float(os.environ.get('RATIO', '0.3'))
d = np.load(npz); meta = json.load(open(npz + '.json'))
names, kinds = meta['names'], meta['kinds']; MATS = meta['mats']

# ---------- 1. alignement sur le repère historique (BodyParts3D) ----------
name2id = {}
for l in open(bplist, encoding='utf-8'):
    t = l.rstrip('\n').split('\t')
    if len(t) >= 3: name2id.setdefault(t[1].lower(), t[2])
z = zipfile.ZipFile(bpzip)
def bp_c(n):
    V = np.array([list(map(float, l.split()[1:4])) for l in z.read(f'isa_BP3D_4.0_obj_99/{name2id[n]}.obj').decode().splitlines() if l.startswith('v ')])
    return V.mean(0)
idx = {n: i for i, n in enumerate(names)}
def zv(n):
    i = idx[n]; return d['V'][d['vo'][i]:d['vo'][i] + d['vn'][i]].astype(np.float64)
PAIRS = [('right femur','Femur.r'),('right tibia','Tibia.r'),('right fibula','Fibula.r'),('right patella','Patella.r'),('right hip bone','Hip bone.r'),
('right calcaneus','Calcaneus.r'),('right talus','Talus.r'),('right first metatarsal bone','First metatarsal bone.r'),('right fifth metatarsal bone','Fifth metatarsal bone.r'),
('sacrum','Sacrum')]
A = np.array([zv(b).mean(0) * 1000 for a, b in PAIRS]); B = np.array([bp_c(a) for a, b in PAIRS])
# Similitude contrainte : rotation autour de l'axe latéral seulement et plan sagittal conservé (x=0 Z-Anatomy -> x=0 app).
# Une similitude libre inclinait légèrement le plan médian ; le miroir gauche (x -> -x) ne rejoignait plus les os médians (bug de la face).
ma, mb = A.mean(0), B.mean(0); Ac, Bc = A - ma, B - mb
H = Bc[:, 1:].T @ Ac[:, 1:]; U2, S2, Vt2 = np.linalg.svd(H); D2 = np.eye(2); D2[1, 1] = np.sign(np.linalg.det(U2 @ Vt2))
R2 = U2 @ D2 @ Vt2; Rot = np.eye(3); Rot[1:, 1:] = R2
sc = ((S2 * np.diag(D2)).sum() + (Ac[:, 0] * Bc[:, 0]).sum()) / (Ac ** 2).sum()
res = np.linalg.norm((sc * (Rot @ Ac.T)).T + mb - B, axis=1)
print('alignement: échelle %.4f, résidu moyen %.1f mm, max %.1f mm' % (sc, res.mean(), res.max()))
ma[0] = 0.0; mb[0] = 0.0
C = np.array([0.0, -75.0, 760.0])
def tf(P):  # Z-Anatomy (m) -> repère de l'app (mm) : x, haut, avant
    p = (sc * (Rot @ (np.asarray(P, dtype=np.float64) * 1000 - ma).T)).T + mb
    return np.stack([p[:, 0], p[:, 2] - C[2], -(p[:, 1] - C[1])], 1)

# ---------- 2. sélection ----------
sel = []  # (kind, base, side, key, fr, color, white?)
unknown = collections.Counter()
for i, (n, k) in enumerate(zip(names, kinds)):
    if k == 'ins':
        mm = re.match(r'(.+)\.([oe])(\d*)(r?)$', n)
        if not mm: continue
        b0 = mm.group(1); fr0 = NAME.get(MUS[b0][0], MUS[b0][1]) if b0 in MUS else INSX.get(b0)
        if not fr0: unknown['I:' + b0] += 1; continue
        orig = mm.group(2) == 'o'
        sel.append((i, 'ins', n, 'D' if mm.group(4) else '', 'io' if orig else 'ie', ('Origine : ' if orig else 'Terminaison : ') + fr0, 'ins', 0)); continue
    m = re.search(r'\.(r|l)$', n); base = re.sub(r'\.(r|l)$', '', n)
    if m and m.group(1) == 'l': continue
    side = 'D' if m else ''
    if not m:
        cx = zv(n)[:, 0].mean()
        if cx > 0.01: continue
        if cx < -0.01: side = 'D'
    if k == 'muscle':
        if base not in MUS: unknown['M:' + base] += 1; continue
        key, fr, sec, sup = MUS[base]
        if key in LAY: sec = LAY[key][0]; sup = int(LAY[key][2] == 1)
        if key in NAME and not key in ('ga', 'ge'): fr = NAME[key]
        sel.append((i, 'mus' if sec != W else 'white', base, side, key, fr, sec, sup))
    elif k == 'joint':
        if base.startswith('Nucleus pulposus') or base in ('Frenula capsulae', 'Infrapatellar fat pad'): continue
        mm = re.match(r'Intervertebral disc (.+)$', base)
        if mm: sel.append((i, 'disc', base, side, 'Ld', f'Disque intervertébral {mm.group(1)}', 'lig', 0)); continue
        if base not in LIG: unknown['J:' + base] += 1; continue
        fr, g = LIG[base]
        if base in LIGSPECIAL: sel.append((i, 'white', base, side, LIGSPECIAL[base], fr, W, 1)); continue
        sel.append((i, 'cap' if g == 'Lc' else 'lig', base, side, g, fr, 'lig', 0))
    elif k == 'bone':
        if any(x in base for x in BONE_EXCL): continue
        fr = bone_fr(base)
        if not fr: unknown['B:' + base] += 1; continue
        kind = 'tooth' if re.match(r'(Upper|Lower) ', base) else ('cart' if 'artilage' in base else 'bone')
        sel.append((i, kind, base, side, 'o:' + bone_group(base), fr, 'skel', 0))
if unknown: print('ignorés (non traduits):', sorted(unknown))

# ---------- 2b. crâne de Mariano Coretti (optionnel : SKULL=coretti.npz) ----------
COR = None
if os.environ.get('SKULL'):
    import coretti
    COR = coretti.load(os.environ['SKULL'])
    tgt = {}
    for j, n in enumerate(names):
        if kinds[j] != 'bone': continue
        b = re.sub(r'\.(r|l)$', '', n)
        if b not in coretti.REPL or re.match(r'(Upper|Lower) ', b): continue
        V = tf(zv(n))
        if n.endswith('.r'):
            tgt[(b, 'D')] = V; tgt[(b, 'G')] = V * [-1, 1, 1]
        else: tgt[(b, '')] = V
    if ('Maxilla', 'D') in tgt: tgt[('Maxilla', '')] = np.concatenate([tgt.pop(('Maxilla', 'D')), tgt.pop(('Maxilla', 'G'))])
    cf, rep_ = coretti.align(COR, tgt); print(rep_)
    sel = [x for x in sel if not (x[1] in ('bone', 'tooth') and x[2] in coretti.REPL)]
    for cn, (b, sd) in sorted(coretti.ALL.items()):
        if cn not in COR: print('Coretti absent', cn); continue
        kd = 'tooth' if cn in coretti.TEETH else 'bone'
        fr = 'Maxillaires (droit et gauche)' if cn == 'Mascella' else bone_fr(b)
        sel.append((('C', cn), kd, b, sd, 'o:' + bone_group(b), fr, 'skel', 0))
QS = 4  # positions en quarts de millimètre (Int16) ; l'app divise par 10*q

# ---------- 3. couleurs ----------
BONE, CART, TOOTH, WHITE, LIGC, CAPC, DISC = 0xd9cdb2, 0xcfdade, 0xf3efe2, 0xf4f4f0, 0xf6f6f0, 0xe3eaed, 0xd6e4ea
col = {}; pi = collections.defaultdict(int)
for s in sel:
    key, sec = s[4], s[6]
    if key in col: continue
    if s[1] == 'mus':
        col[key] = OLDCOL.get(key) or PALETTE[(pi[sec] * 7 + len(sec)) % len(PALETTE)]; pi[sec] += 1
COLK = {'ins': 0, 'bone': BONE, 'cart': CART, 'tooth': TOOTH, 'white': WHITE, 'lig': LIGC, 'cap': CAPC, 'disc': DISC}

# ---------- 4. maillages (soudure + décimation) ----------
def load(i):
    if isinstance(i, tuple):  # pièce Coretti
        V, F = COR[i[1]]; V = cf(V); M0 = np.full(len(F), -1)
    else:
        V = d['V'][d['vo'][i]:d['vo'][i] + d['vn'][i]].astype(np.float64); F = d['F'][d['fo'][i]:d['fo'][i] + d['fn'][i]].astype(np.int64)
        V = tf(V); M0 = d['M'][d['fo'][i]:d['fo'][i] + d['fn'][i]]
    va = np.round(V, 1); uv, inv = np.unique(va, axis=0, return_inverse=True); F = inv.reshape(-1)[F]
    keep = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F = F[keep]
    V = uv; nt = len(F)
    M = M0[keep]
    return V, F, nt, M

pos = []; ind = []; parts = []; nvt = 0; flags = []
bbmin = np.full(3, 1e9); bbmax = np.full(3, -1e9)
rawc = {}
for (i, kind, base, side, key, fr, sec, sup) in sel:
    V, F, nt, M = load(i)
    mn = [MATS[x] if x >= 0 else '' for x in M]
    flagT = np.zeros(len(F), np.uint8)
    for j, nmat in enumerate(mn):
        if nmat == 'Tendon': flagT[j] = 1
        elif nmat in ('Cartilage', 'Articular capsule'): flagT[j] = 2
    vflag = np.zeros(len(V), np.uint8)
    for c in range(3): np.maximum.at(vflag, F[:, c], flagT)
    fn = None
    if kind == 'mus':
        cnt = collections.Counter(x for x in mn if x not in ('Tendon', '', 'Bursa', 'Fascia', 'Fat'))
        if cnt: fn = FNFR.get(cnt.most_common(1)[0][0])
    V0 = V.copy()
    if nt == 0: continue
    if kind in ('bone','cart','tooth'): rawc[(base, side)] = V
    SKULL = ('Frontal bone','Parietal bone','Temporal bone','Occipital bone','Sphenoid bone','Ethmoid bone','Mandible','Maxilla','Zygomatic bone',
             'Nasal bone','Lacrimal bone','Palatine bone','Vomer','Inferior nasal concha bone','Hyoid bone','Thyroid cartilage','Cricoid cartilage','Atlas (C1)','Axis (C2)')
    if isinstance(i, tuple): r, cap = (1.0, 900) if kind == 'tooth' else (float(os.environ.get('CRATIO', '0.25')), 10**9)  # Coretti : décimé
    elif kind == 'tooth' or base in SKULL: r, cap = 1.0, 10**9          # crâne et dents : pleine résolution
    elif kind in ('bone', 'cart'): r, cap = float(os.environ.get('RBONE', '1.0')), 10**9   # os : pleine résolution Z-Anatomy
    else: r, cap = R, int(os.environ.get('CAP', '4000'))
    target = min(max(80 if kind in ('lig', 'cap', 'disc') else 160, int(nt * r)), cap)
    if nt > target:
        ms = pyfqmr.Simplify(); ms.setMesh(V, F.astype(np.int32))
        ms.simplify_mesh(target_count=target, aggressiveness=7, preserve_border=True, verbose=False)
        v, f, _ = ms.getMesh(); u, inv = np.unique(f.reshape(-1), return_inverse=True); V = v[u]; F = inv.reshape(-1, 3)
        _, nn = cKDTree(V0).query(V); vflag = vflag[nn]
    if len(V) > 65535: raise SystemExit(f'trop de sommets: {base}')
    q = np.round(V * QS).astype(np.int64)
    assert np.abs(q).max() < 32767
    c = col.get(key) if kind == 'mus' else (BCOL[key] if kind in ('bone','cart','tooth') and False else COLK[kind])
    if kind == 'ins': c = 0xd8342c if key == 'io' else 0x2f6fde
    pj = {'k': key, 's': side, 'n': fr, 'c': int(c), 'vo': nvt, 'vc': len(q), 'fo': len(ind) * 3 if False else sum(len(x) for x in ind), 'fc': int(F.size)}
    if fn: pj['f'] = fn
    if vflag.any(): pj['t'] = 1
    if isinstance(i, tuple) and side: pj['nm'] = 1   # Coretti : les deux côtés sont des pièces réelles, pas de miroir
    parts.append(pj); flags.append(vflag)
    pos.append(q.reshape(-1)); ind.append(F.reshape(-1).astype(np.int64)); nvt += len(q)
    bbmin = np.minimum(bbmin, V.min(0)); bbmax = np.maximum(bbmax, V.max(0))
pos = np.concatenate(pos); ind = np.concatenate(ind)
print('pièces', len(parts), 'sommets', nvt, 'triangles', len(ind) // 3)

# ---------- 5. repères osseux ----------
P = json.load(open(patchf))
lmD = []
def cm(p): return [round(float(x) / 10, 1) for x in p]
for en, fr in LMK:
    k = en + '.j'
    if k not in P: print('repère absent', en); continue
    p = tf(np.array([P[k][0]]))[0]
    if p[0] > 15: continue
    lmD.append([fr, cm(p)])
def bvert(base, side='D'):
    if (base, side) not in rawc and (base, '') in rawc:  # os médian chez Coretti (maxillaires soudés) : moitié droite
        V = rawc[(base, '')]; return V[V[:, 0] < 0]
    return rawc[(base, side)]
def mid(base): return rawc[(base, '')]
pa = bvert('Patella'); lmD.append(['Rotule', cm(pa.mean(0))])
tib = bvert('Tibia'); tmax = tib[:, 1].max(); tt = tib[(tib[:, 1] > tmax - 80) & (tib[:, 1] < tmax - 40)]; lmD.append(['Tubérosité tibiale', cm(tt[tt[:, 2].argmax()])])
m5 = bvert('Fifth metatarsal bone'); lmD.append(['Base du 5e métatarsien', cm(m5[m5[:, 0].argmin()])])
for v, nm in [('Vertebra C7', 'Épineuse de C7 (vertèbre proéminente)'), ('Vertebra T12', 'Épineuse de T12'), ('Vertebra L4', 'Épineuse de L4'), ('Vertebra T4', 'Épineuse de T4')]:
    V = mid(v); lmD.append([nm, cm(V[V[:, 2].argmin()])])
man = mid('Manubrium of sternum'); lmD.append(['Incisure jugulaire (creux du sternum)', cm(man[man[:, 1].argmax()])])
lmD.append(['Processus xiphoïde', cm(mid('Xiphoid process').mean(0))])
md = mid('Mandible'); rr = md[md[:, 0] < -30]
lmD.append(['Condyle mandibulaire (ATM)', cm(rr[rr[:, 1].argmax()])])
low = rr[rr[:, 1] < np.percentile(rr[:, 1], 25)]; lmD.append(['Angle de la mandibule', cm(low[low[:, 2].argmin()])])
for b, nm in [('Scaphoid bone', 'Scaphoïde (tabatière anatomique)'), ('Pisiform bone', 'Pisiforme'), ('Trapezium bone', 'Trapèze (base du pouce)'), ('Zygomatic bone', 'Os zygomatique (pommette)')]:
    lmD.append([nm, cm(bvert(b).mean(0))])
for b, nm in [('Twelfth rib', 'Pointe de la 12e côte'), ('Eleventh rib', 'Pointe de la 11e côte')]:
    V = bvert(b); lmD.append([nm, cm(V[V[:, 2].argmax()])])
lm = {'D': lmD, 'G': [[n, [-c[0] if abs(c[0]) > 1 else c[0], c[1], c[2]]] for n, c in lmD]}

# ---------- 6. régions (centres de vues, côté droit) ----------
def ctr(V): return cm(V.mean(0))
def cat(*bs): return np.concatenate([bvert(b) for b in bs])
reg = {
 'hip': ctr(bvert('Hip bone')), 'knee': ctr(pa), 'thigh': ctr(bvert('Femur')), 'leg': ctr(tib), 'ankle': ctr(bvert('Talus')),
 'heel': [c for n, c in lmD if n.startswith('Tubérosité du calcanéus')][0], 'foot': ctr(bvert('Third metatarsal bone')),
 'head': ctr(np.concatenate([mid('Frontal bone'), mid('Occipital bone'), mid('Mandible')])), 'face': ctr(np.concatenate([bvert('Maxilla'), bvert('Zygomatic bone'), bvert('Nasal bone')])),
 'jaw': ctr(rr), 'neck': ctr(mid('Vertebra C4')), 'shoulder': ctr(cat('Scapula', 'Clavicle')), 'humhead': [c for n, c in lmD if n.startswith("Tête de l'humérus")][0],
 'arm': ctr(bvert('Humerus')), 'elbow': ctr(np.concatenate([bvert('Humerus')[bvert('Humerus')[:, 1] < np.percentile(bvert('Humerus')[:, 1], 12)], bvert('Ulna')[bvert('Ulna')[:, 1] > np.percentile(bvert('Ulna')[:, 1], 85)]])),
 'forearm': ctr(cat('Radius', 'Ulna')), 'wrist': ctr(cat('Scaphoid bone', 'Lunate bone', 'Triquetrum bone', 'Capitate bone', 'Hamate bone', 'Trapezium bone')),
 'hand': ctr(cat('Second metacarpal bone', 'Third metacarpal bone', 'Fourth metacarpal bone')), 'thumb': ctr(cat('First metacarpal bone', 'Proximal phalanx of first finger of hand')),
 'chest': ctr(mid('Body of sternum')), 'ribs': ctr(cat('Seventh rib', 'Eighth rib')), 'abs': ctr(np.concatenate([mid('Vertebra L3')])),
 'scapula': ctr(bvert('Scapula')), 'upperback': ctr(mid('Vertebra T5')), 'lowerback': ctr(mid('Vertebra L3')), 'sacrum': ctr(mid('Sacrum')),
}
# centre de la ceinture abdominale : devant de L3 -> paroi abdominale
reg['abs'][2] += 9
bb = {'min': cm(np.minimum(bbmin, bbmin * [-1, 1, 1])), 'max': cm(np.maximum(bbmax, bbmax * [-1, 1, 1]))}
bb['min'][0] = -bb['max'][0] if abs(bb['min'][0]) < abs(bb['max'][0]) else bb['min'][0]

# ---------- 7. sections, libellés ----------
seen = set(); sect = collections.OrderedDict((s, []) for s, _ in SECTIONS)
lab = {}; superf = set(); off = ['Lc', 'apo', 'apl2', 'io', 'ie']
LABEL = {'ga': 'Gastrocnémien', 'ge': 'Jumeaux (supérieur et inférieur)'}
for (i, kind, base, side, key, fr, sec, sup) in sel:
    if key in seen: continue
    seen.add(key)
    if kind in ('lig', 'cap', 'disc'): sect['lig'].append(key); lab[key] = LIGKEYS[key]
    elif kind in ('bone', 'cart', 'tooth'): sect['skel'].append(key); lab[key] = BGL[key[2:]][0]
    elif kind == 'ins': sect['ins'].append(key); lab[key] = 'Origines musculaires' if key == 'io' else 'Terminaisons musculaires'
    else: sect[sec].append(key); lab[key] = LABEL.get(key, fr)
    if sup: superf.add(key)
for sec, lg in LAYOUT.items():
    have = [k for k in sect[sec]]
    sect[sec] = [k for loge, ks in lg for k, r in ks if k in have]
for sec, lg in ALIAS_SECT.items():
    for loge, ks in lg: sect[sec] += [k for k in ks if k in seen]
for k in ['Lt','Lv','Ld','Ls','Le','Lw','Lh','Lk','La','Lc']:
    pass
sect['skel'].sort(key=lambda k: list(BGL).index(k[2:]))
sect['lig'].sort(key=lambda k: ['Lt','Lv','Ld','Ls','Le','Lw','Lh','Lk','La','Lc'].index(k))
sectl = [[dict(SECTIONS)[s], ks] for s, ks in sect.items() if ks]
os.makedirs(outdir, exist_ok=True)
binb = struct.pack(f'<{len(pos)}h', *pos.tolist()) + struct.pack(f'<{len(ind)}H', *ind.tolist()) + np.concatenate(flags).astype(np.uint8).tobytes()
import gzip  # données compressées (gzip), décompressées dans le navigateur (DecompressionStream)
open(os.path.join(outdir, 'corps.b64.txt'), 'w').write(base64.b64encode(gzip.compress(binb, 9, mtime=0)).decode())
json.dump({'v': 2, 'q': QS, 'nf': int(len(ind)), 'bgc': {k: [BGL[k][0], BGL[k][1]] for k in BGL}, 'parts': parts, 'nv': int(nvt), 'lm': lm, 'reg': reg, 'bb': bb, 'sect': sectl, 'lab': lab, 'superf': sorted(superf), 'off': off,
           'lay': {k: [LAY[k][1], LAY[k][2]] for k in seen if k in LAY},
           'lal': {sec: [[loge, ks] for loge, ks in lg] for sec, lg in ALIAS_SECT.items()},
           'al': {k: v for k, v in ALIAS.items() if k in seen}},
          open(os.path.join(outdir, 'corps.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('bin %.2f Mo, b64 %.2f Mo' % (len(binb) / 1e6, os.path.getsize(os.path.join(outdir, 'corps.b64.txt')) / 1e6))
print('bb', bb); print('reg', {k: v for k, v in reg.items()})
