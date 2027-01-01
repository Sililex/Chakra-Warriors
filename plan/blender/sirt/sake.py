"""Sake kabağı (tür: sake). ÖZGÜN: belde kırmızı örme ipten kemer; sağ arkada iki boğumlu, düz su kabağı (oyuncu rengi) ip filesi ve etiketiyle sallanır, tıpası lake; yanında kendi ipiyle küçük kırmızı sakazuki kâsesi ve püskül."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("sake")
for c in "mf":
    g = E.belk[c]; ol = E.gv[c].olc
    K2 = Kemer(E, c, 0.0135, 0.0030, "kordon", 0.041, 0.09, 3, 0.0058, tokali=False, n=34)
    K = Kemer(E, c, 0.0135, 0.0030, "kordon", 0.055, 0.09, 3, 0.0058, tokali=False, n=34)
    # önde yassı kelebek düğüm + iki uç
    M = K.yer(math.pi - 0.30, -0.007, 0.0); kd = (K.cy, K.cg)
    donel(g, [(0.0, -0.0135), (0.9, -0.010), (1.0, 0.0), (0.9, 0.010), (0.0, 0.0135)], 8, "kordon", M @ Matrix.Translation(V(0, 0, -0.008)), sx=0.0135, sy=0.0105, tt=2)
    for sx in (-1, 1):
        for q in (0, 1):
            boru(g, catmull([M @ V(sx * 0.006, 0.002, -0.009), M @ V(sx * (0.032 - q * 0.004), 0.016 - q * 0.007, -0.0125), M @ V(sx * (0.042 - q * 0.006), -0.002, -0.012), M @ V(sx * 0.024, -0.009 + q * 0.004, -0.010), M @ V(sx * 0.006, -0.002, -0.009)], 2), 0.0036, "kordon", 4, uc0=False, uc1=False, boy=0.09)
    K.birak()
    for sx, b in ((-1, 0.150), (1, 0.120)): puskul_as(E, c, M @ V(sx * 0.007, -0.010, -0.012), b, 0.0085, "kordon", "puskul", "pirinc", 0.0032, *kd, bel=True)
    # kabak
    A = K.yer(-0.92, -0.026, 0.20); cy, cg = K.cy, K.cg; K.birak(); s = Ag("k"); s.cy, s.cg = cy, cg
    B = A @ Matrix.Translation(V(0, -0.118, -0.058)) @ Matrix.Rotation(0.12, 4, 'Z'); eg = lambda i, a, r, y: (r * (1 + 0.018 * math.sin(a * 2 + 0.6)), y)
    donel(s, [(0.0, -0.066), (0.0220, -0.065), (0.0400, -0.054), (0.0515, -0.030), (0.0530, -0.008), (0.0460, 0.014), (0.0310, 0.031), (0.0245, 0.041), (0.0270, 0.052), (0.0325, 0.066), (0.0310, 0.082), (0.0220, 0.095), (0.0135, 0.103), (0.0115, 0.112)], 15, "su_kabagi", B, rf=eg, tt=2)
    donel(s, [(0.0118, 0.108), (0.0150, 0.111), (0.0150, 0.117), (0.0105, 0.121), (0.0125, 0.130), (0.0, 0.133)], 9, "lake", B, uc0=True, keskin=(1, 2))
    for q in range(3):                                               # boyundaki ip sarımı
        boru(s, [B @ V(math.sin(t) * 0.0275, 0.036 + q * 0.0058, math.cos(t) * 0.0275) for t in [2 * math.pi * j / 10 for j in range(10)]], 0.0034, "kordon", 4, kapali=True, boy=0.09)
    for q in range(4):                                               # alt karnı saran dört ip, dipte düğüm
        t = math.pi / 4 + q * math.pi / 2; boru(s, [B @ V(math.sin(t) * r, y, math.cos(t) * r) for r, y in ((0.0285, 0.036), (0.0400, 0.025), (0.0545, 0.002), (0.0550, -0.022), (0.0450, -0.052), (0.0220, -0.0675), (0.0, -0.0690))], 0.0028, "kordon", 4, uc0=False, uc1=False, boy=0.09)
    donel(s, [(0.0, -0.078), (0.0075, -0.073), (0.0075, -0.066), (0.0, -0.062)], 7, "kordon", B)
    # karın etiketi: mühür kâğıdı
    A_ = []
    for i in range(4):
        y = 0.010 - 0.0165 * i; r = float(np.interp(-y, [-0.014, 0.008, 0.030, 0.054], [0.0460, 0.0530, 0.0515, 0.0400])) + 0.0024
        A_.append([[s.vert(B @ V(math.sin(math.pi + t) * r2, y, math.cos(math.pi + t) * r2)) for t in (-0.34, -0.11, 0.11, 0.34)] for r2 in (r, r - 0.0018)])
    for i in range(3):
        for j in range(3):
            for k, tr in ((0, 0), (1, 1)):
                q = [A_[i][k][j], A_[i][k][j + 1], A_[i + 1][k][j + 1], A_[i + 1][k][j]]; w = [(i / 3, j / 3), (i / 3, (j + 1) / 3), ((i + 1) / 3, (j + 1) / 3), ((i + 1) / 3, j / 3)]; s.face(q[::-1] if tr else q, w[::-1] if tr else w, "etiket")
    ken = [(0, j) for j in range(4)] + [(i, 3) for i in range(1, 4)] + [(3, j) for j in (2, 1, 0)] + [(2, 0), (1, 0)]
    for (i, j), (i2, j2) in zip(ken, ken[1:] + ken[:1]): s.face([A_[i][0][j], A_[i][1][j], A_[i2][1][j2], A_[i2][0][j2]], [(0.02, 0.02)] * 4, "etiket")
    for sx in (-1, 1): ip(s, [A @ V(sx * 0.010, 0.010, -0.002), A @ V(sx * 0.012, -0.022, -0.030), B @ V(sx * 0.022, 0.046, 0.016)], 0.0034, "kordon", 4, 0.09, n_per=3)
    E.sarkan(s, [A @ V(0, 0.010, -0.002), A @ V(0, -0.024, -0.034), B @ V(0, 0.040, 0), B @ V(0, -0.066, 0)], c, bel=True)
    for a in (-0.84, -1.00): K2.halkala(a, 0.010, 0.004, "deri", pay=0.0012)
    # sakazuki kâsesi: iki delikten ipli, küçük püsküllü
    A = K.yer(-0.30, -0.026, 0.13); cy, cg = K.cy, K.cg; K.birak(); s = Ag("s"); s.cy, s.cg = cy, cg; B = A @ Matrix.Translation(V(0, -0.062, -0.010)) @ Matrix.Rotation(-math.pi / 2 - 0.10, 4, 'X')
    donel(s, [(0.0, 0.0), (0.0115, 0.0), (0.0115, 0.0040), (0.0210, 0.0075), (0.0290, 0.0150), (0.0300, 0.0162), (0.0280, 0.0162), (0.0195, 0.0100), (0.0, 0.0072)][::-1], 14, "lake", B, keskin=(6, 7), tt=2)
    donel(s, [(0.0, 0.0084), (0.0090, 0.0086), (0.0098, 0.0080)], 10, "pirinc", B)
    ip(s, [A @ V(0, 0.010, -0.002), A @ V(0.001, -0.014, -0.016), A @ V(0.0, -0.036, -0.0245)], 0.0028, "kordon", 4, 0.09, n_per=2)
    E.sarkan(s, [A @ V(0, 0.010, -0.002), A @ V(0, -0.034, -0.018), A @ V(0, -0.094, -0.018)], c, bel=True); K2.halkala(-0.30, 0.009, 0.004, "deri", pay=0.0012)
E.cikar()
