# Organisation des muscles pour l'app : région > loge / sous-région > rang de profondeur > muscle.
# Rang : 1 = plan le plus superficiel de la région, 4 = le plus profond. Le mode « couche profonde » retire les plans un à un.
# Sources : Terminologia Anatomica 2 (TA2), Wikipédia FR « Liste des muscles du corps humain », Kenhub, TeachMeAnatomy,
# StatPearls, IMAIOS ; face : Freilinger et al. 1987 (quatre plans des muscles de la mimique).
# Les clés sont celles de MUS (za_names.py). Une clé peut figurer dans une seconde région comme alias (ALIAS_SECT).

LAYOUT = {
 'face': [
  ('Calvaria', [('fro', 1), ('occ', 1), ('tpa', 1)]),
  ('Paupières et sourcils', [('ooo', 1), ('oop', 1), ('pro', 1), ('cor', 2)]),
  ('Nez', [('nas', 3), ('dsn', 3)]),
  ('Bouche (plans de Freilinger)', [('dao', 1), ('zmi', 1), ('dli', 2), ('ris', 2), ('zma', 2), ('lnl', 2),
                                    ('oor', 3), ('lls', 3), ('buc', 4), ('men', 4), ('lao', 4)]),
 ],
 'jaw': [('Muscles masticateurs', [('tem', 1), ('mas', 1), ('mad', 2), ('ptm', 3), ('pls', 3), ('pli', 3)])],
 'eye': [('Muscles de l\'orbite', [('lps', 1), ('rsu', 2), ('rin', 2), ('rme', 2), ('rla', 2), ('osu', 2), ('oin', 2)])],
 'neck': [
  ('Plan superficiel', [('pla', 1), ('scm', 2)]),
  ('Supra-hyoïdiens', [('dga', 2), ('dgp', 3), ('sth', 3), ('myl', 3), ('gnh', 4)]),
  ('Infra-hyoïdiens', [('shy', 2), ('omo', 2), ('stt', 3), ('thh', 3)]),
  ('Scalènes', [('sca', 3), ('scd', 3), ('scp', 3)]),
  ('Prévertébraux', [('lco', 4), ('lca', 4), ('rca', 4), ('rcl', 4)]),
 ],
 'nape': [
  ('Splénius (plan superficiel des muscles propres, sous le trapèze)', [('spc', 1), ('spk', 1)]),
  ('Érecteurs du rachis', [('lgc', 2), ('lgk', 2), ('icc', 2), ('epc', 2), ('epk', 2)]),
  ('Transversaires épineux et segmentaires', [('ssc', 3), ('mfc', 4), ('isc', 4)]),
  ('Sous-occipitaux', [('rpg', 4), ('rpp', 4), ('obs', 4), ('obi', 4)]),
 ],
 'shoulder': [
  ('Deltoïde', [('dla', 1), ('dlm', 1), ('dlp', 1)]),
  ('Coiffe des rotateurs', [('sus', 2), ('ins', 2), ('tmi', 2), ('ssp', 3)]),
  ('Autres muscles scapulo-huméraux', [('tma', 2)]),
 ],
 'thorax': [
  ('Muscles thoraco-appendiculaires', [('pmc', 1), ('pms', 1), ('pmb', 1), ('sea', 1), ('pmi', 2), ('scl', 2)]),
  ('Intercostaux', [('iex', 2), ('iin', 3), ('iim', 4), ('tth', 4)]),
  ('Diaphragme', [('dia', 4)]),
 ],
 'abs': [
  ('Paroi antérieure', [('rab', 1), ('pyr', 1)]),
  ('Paroi antéro-latérale', [('obe', 1), ('obn', 2), ('tab', 3)]),
  ('Paroi postérieure', [('ql', 4)]),
 ],
 'back': [
  ('Extrinsèques (spino-appendiculaires)', [('trd', 1), ('trt', 1), ('tra', 1), ('ld', 1), ('rhg', 2), ('rhp', 2), ('lsc', 2)]),
  ('Intermédiaires (dentelés postérieurs)', [('dps', 3), ('dpi', 3)]),
  ('Propres : érecteurs du rachis', [('ict', 3), ('icl', 3), ('lgt', 3), ('ept', 3)]),
  ('Propres : transversaires épineux', [('sst', 4), ('mft', 4), ('mfl', 4), ('rot', 4)]),
  ('Propres : segmentaires', [('ist', 4), ('isl', 4), ('itd', 4), ('itv', 4), ('lcb', 4), ('lcl', 4)]),
 ],
 'arm': [
  ('Loge antérieure', [('bbl', 1), ('bbc', 1), ('cbr', 2), ('bra', 2)]),
  ('Loge postérieure', [('tbl', 1), ('tbt', 1), ('tbm', 2)]),
 ],
 'forearm': [
  ('Loge antérieure', [('prh', 1), ('fcr', 1), ('plo', 1), ('fuh', 1), ('fuu', 1), ('pru', 2), ('fsh', 2), ('fsr', 2),
                       ('fdp', 3), ('fpl', 3), ('pq', 4)]),
  ('Loge latérale', [('brr', 1), ('ecl', 1), ('ecb', 2), ('spn', 3)]),
  ('Loge postérieure', [('edi', 1), ('edm', 1), ('euh', 1), ('euu', 1), ('anc', 1), ('apl', 2), ('epb', 2), ('epl', 2), ('ein', 2)]),
 ],
 'hand': [
  ('Éminence thénar', [('apb', 1), ('fbs', 1), ('fbd', 2), ('opo', 2), ('aho', 3), ('aht', 3)]),
  ('Éminence hypothénar', [('adm', 1), ('fdm', 1), ('odm', 2)]),
  ('Loge moyenne', [('lum', 2), ('idm', 3), ('ipm', 3)]),
 ],
 'pelvis': [
  ('Périnée', [('sae', 1)]),
  ('Diaphragme pelvien', [('pan', 2), ('pco', 2), ('ilo', 2), ('coc', 2)]),
 ],
 'hip': [
  ('Région glutéale', [('gx', 1), ('tf', 1), ('gm', 2), ('gn', 3)]),
  ('Pelvi-trochantériens', [('pi', 3), ('ge', 3), ('oi', 3), ('qf', 3), ('oe', 4)]),
  ('Ilio-psoas', [('ps', 2), ('il', 2)]),
 ],
 'thigh': [
  ('Loge antérieure', [('sa', 1), ('rf', 1), ('vl', 1), ('vm', 1), ('vi', 2)]),
  ('Loge médiale (adducteurs)', [('gr', 1), ('pe', 1), ('al', 1), ('ab', 2), ('am', 3), ('amn', 3)]),
  ('Loge postérieure (ischio-jambiers)', [('bf', 1), ('st', 1), ('sm', 2), ('bs', 2)]),
 ],
 'leg': [
  ('Loge antérieure', [('ta', 1), ('ed', 1), ('ft', 1), ('eh', 2)]),
  ('Loge latérale (fibulaires)', [('fl', 1), ('fb', 2)]),
  ('Loge postérieure, plan superficiel', [('ga', 1), ('so', 2), ('pl', 2)]),
  ('Loge postérieure, plan profond', [('po', 3), ('fd', 3), ('fh', 3), ('tp', 4)]),
 ],
 'sole': [
  ('Couche 1', [('p1', 1), ('p3', 1), ('p2', 1)]),
  ('Couche 2', [('p4', 2), ('p12', 2)]),
  ('Couche 3', [('p5', 3), ('p6', 3), ('p7', 3), ('p8', 3), ('p9', 3), ('p10', 3)]),
  ('Couche 4', [('p16', 4), ('p20', 4)]),
 ],
 'dorsum': [('Muscles du dos du pied', [('p11', 1), ('p19', 1)])],
}

# Clés affichées aussi dans une autre région (même muscle, même interrupteur).
ALIAS_SECT = {'shoulder': [('Rattachés au dos (rhomboïdes, élévateur de la scapula)', ['rhg', 'rhp', 'lsc'])]}

# Noms : TA2 en français, ancien nom courant entre parenthèses quand il aide.
NAME = {
 'fro': 'Occipito-frontal, ventre frontal', 'occ': 'Occipito-frontal, ventre occipital',
 'lnl': "Élévateur de la lèvre supérieure et de l'aile du nez", 'lls': 'Élévateur de la lèvre supérieure',
 'lao': "Élévateur de l'angle de la bouche", 'lps': 'Élévateur de la paupière supérieure',
 'gx': 'Grand glutéal (grand fessier)', 'gm': 'Moyen glutéal (moyen fessier)', 'gn': 'Petit glutéal (petit fessier)',
 'pan': 'Pubo-anal (pubo-rectal)', 'coc': 'Coccygien (ischio-coccygien)',
 'pco': "Pubo-coccygien (élévateur de l'anus)", 'ilo': "Ilio-coccygien (élévateur de l'anus)",
 'amn': 'Grand adducteur, partie supérieure (petit adducteur)', 'sa': 'Sartorius (couturier)',
 'p2': 'Abducteur du petit orteil', 'p9': 'Court fléchisseur du petit orteil', 'p10': 'Opposant du petit orteil',
 'fl': 'Long fibulaire (long péronier)', 'fb': 'Court fibulaire (court péronier)', 'ft': 'Troisième fibulaire (péronier antérieur)',
}

# Anciens noms et noms usuels, pour la recherche seulement.
ALIAS = {
 'gx': 'fessier', 'gm': 'fessier', 'gn': 'fessier', 'sa': 'couturier', 'fl': 'péronier latéral', 'fb': 'péronier latéral',
 'ft': 'péronier', 'ta': 'jambier antérieur', 'tp': 'jambier postérieur', 'ga': 'jumeaux triceps sural mollet',
 'so': 'triceps sural mollet', 'rab': 'grand droit abdos', 'obe': 'grand oblique', 'obn': 'petit oblique',
 'sea': 'grand dentelé', 'brr': 'long supinateur', 'spn': 'court supinateur', 'ecl': 'premier radial',
 'ecb': 'deuxième radial', 'euh': 'cubital postérieur', 'euu': 'cubital postérieur', 'fuh': 'cubital antérieur',
 'fuu': 'cubital antérieur', 'fcr': 'grand palmaire', 'plo': 'petit palmaire', 'ps': 'psoas ilio-psoas', 'il': 'ilio-psoas',
 'tf': 'TFL', 'ssp': 'sous-scapulaire coiffe', 'sus': 'sus-épineux coiffe', 'ins': 'sous-épineux coiffe', 'tmi': 'coiffe',
 'scm': 'SCM', 'rf': 'quadriceps', 'vl': 'quadriceps', 'vm': 'quadriceps', 'vi': 'quadriceps crural',
 'bf': 'ischio-jambiers', 'bs': 'ischio-jambiers', 'st': 'ischio-jambiers', 'sm': 'ischio-jambiers',
 'al': 'adducteurs moyen adducteur', 'ab': 'adducteurs petit adducteur', 'am': 'adducteurs', 'amn': 'adducteurs', 'pe': 'adducteurs',
 'gr': 'droit interne adducteurs', 'lsc': 'angulaire de l\'omoplate', 'rhg': 'rhomboïde', 'rhp': 'rhomboïde',
 'ld': 'latissimus dorsi', 'trd': 'trapèze', 'trt': 'trapèze', 'tra': 'trapèze', 'pan': 'releveur de l\'anus',
 'pco': 'releveur de l\'anus', 'ilo': 'releveur de l\'anus', 'lnl': 'releveur', 'lls': 'releveur', 'lao': 'canin releveur',
 'lps': 'releveur de la paupière', 'pla': 'peaucier du cou', 'pi': 'pyramidal du bassin', 'oi': 'obturateur',
 'oe': 'obturateur', 'ge': 'jumeaux pelvi-trochantériens', 'qf': 'carré crural', 'p1': 'plante', 'p3': 'plante',
 'po': 'poplité', 'p4': 'chair carrée accessoire', 'ql': 'carré des lombes', 'buc': 'joue', 'dao': 'triangulaire des lèvres',
 'dli': 'carré du menton', 'men': 'houppe du menton', 'nas': 'transverse du nez', 'pro': 'pyramidal du nez',
 'cbr': 'coraco-brachial', 'bra': 'brachial antérieur', 'anc': 'anconé', 'ict': 'sacro-lombaire', 'icl': 'sacro-lombaire',
 'lgt': 'long dorsal', 'mft': 'transversaire épineux', 'mfl': 'transversaire épineux', 'p20': 'interosseux',
}
