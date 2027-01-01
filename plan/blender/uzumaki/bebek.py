"""Mühürlü bez kukla (Shinten Kugutsu Juin): gövde + iki kol ayrı (omuzdan döner). Köken ayak ucu, boy .36, yüzü -Z.
COLOR rgb renk, a: 0 bez, 1 = mühür kâğıdı.   blender -b --python plan/blender/uzumaki/bebek.py -> fx_bl/uzumaki/bebek.glb"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../kukla/kukla.py'), encoding='utf8').read().split("temiz()\nb = nesne('bel'")[0])
CIK = KOK + '/godot/assets/fx_bl/uzumaki'
BEZ, DIP, IP, SAC, KAG = (.62, .47, .33), (.30, .20, .16), (.33, .10, .09), (.16, .10, .10), (.90, .80, .60)
rs = np.random.RandomState(4)


def govde():
    p = P()
    dolu(p, [(.004, .355, ton(BEZ, 1.05)), (.036, .347, ton(BEZ, 1.05)), (.060, .320, BEZ), (.068, .288, BEZ), (.060, .258, ton(BEZ, .85)), (.036, .238, DIP), (.024, .230, DIP), (.030, .222, DIP), (.050, .208, BEZ), (.050, .170, ton(BEZ, .9)), (.036, .142, ton(BEZ, .62)), (.048, .118, BEZ), (.058, .085, ton(BEZ, .88)), (.046, .066, DIP), (.004, .058, DIP)], 16, BEZ, 0., ez=.86)
    tup(p, [(.030 * math.sin(a) * 1.28, .142 + .004 * math.sin(a * 3), -.030 * math.cos(a) * 1.1) for a in np.linspace(0, 6.4, 18)], [.0075] * 18, IP, 0., 6)          # kuşak
    tup(p, [(.004, .142, -.040), (.016, .120, -.052), (.012, .092, -.060)], [.007, .008, .003], IP, 0., 5); tup(p, [(-.004, .142, -.040), (-.020, .126, -.052), (-.026, .104, -.058)], [.007, .008, .003], IP, 0., 5)
    for s in (-1, 1): tup(p, [(s * .024, .080, 0), (s * .030, .045, -.003), (s * .031, .014, -.010), (s * .031, .004, -.024)], [.024, .022, .020, .008], BEZ, 0., 8, DIP)
    for i in range(19):                                                                                    # saç: başa yatan kalın yün teller
        a = .62 + i * .280; b = (math.sin(a), -math.cos(a)); h = rs.uniform(.86, 1.12); tup(p, [(b[0] * .006, .358, b[1] * .006), (b[0] * .042, .350, b[1] * .040), (b[0] * .066, .318, b[1] * .058), (b[0] * .070, .285, b[1] * .062), (b[0] * .064 * h, .250 - .014 * h, b[1] * .058 * h)], [.012, .015, .014, .012, .003], ton(SAC, rs.uniform(.8, 1.35)), 0., 6)
    # yüz: iki dikiş göz yerine mühür kâğıdı, alından göğse iner, hafif kıvrık
    V, C, F = [], [], []; n = 9
    for j in range(n):
        t = j / (n - 1); y = .338 - .115 * t; z = -(.049 + .021 * math.sin(min(1, t * 1.5) * math.pi * .55) - .010 * max(0, t - .7) / .3)
        for x, k in ((-.031, .82), (0, 1.), (.031, .86)): V.append((x * (1 - .05 * t), y, z + .010 * (abs(x) / .031) ** 2)); C.append((*ton(KAG, k), 1.))
    for j in range(n - 1):
        for i in range(2): a = j * 3 + i; F.append((a, a + 3, a + 4, a + 1)); F.append((a, a + 1, a + 4, a + 3))
    p.ek(V, F, C); return p


def kol(s):
    p = P(); tup(p, [(0, 0, 0), (s * .030, -.012, 0), (s * .062, -.030, -.004), (s * .086, -.046, -.008)], [.017, .018, .017, .014], BEZ, 0., 8); tup(p, [(s * .066, -.033, -.004), (s * .072, -.037, -.005)], [.0195, .0195], IP, 0., 8)
    top(p, (s * .094, -.052, -.010), .0165, DIP, 0., 8); return p


temiz(); g = nesne('govde', govde(), aci=60); nesne('kolR', kol(1), (.046, .200, 0), g, 60); nesne('kolL', kol(-1), (-.046, .200, 0), g, 60); yaz('bebek')
