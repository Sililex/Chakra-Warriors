"""Suna Hastanesi (kubbe + 医 levhası).
Kaynak: refs/suna_hospital/suna_hospital.png + suna_hospital_s.jpg (aynı sahne iki kare): üç kat üst üste tambur, her
kat arasında kalın şişkin yuvarlak silme (en büyüğü kubbe altında), gövdede sıra sıra çerçevesiz koyu yuvarlak delikler
(orta katta iki sıra, altta kabarık kapsül çerçeveli sıra), üst katta önde turuncu-altın çerçeveli beyaz daire içinde
kırmızı 医 ve iki yanında kemer tokası gibi dikdörtgen bağlantı, kubbe basık ve tepesinde iki top; solda daha alçak
kubbeli ek bina (beyaz kare levha + kapsül delik bandı). Renk sıcak turuncu-okr.
Orijin = ana kapı eşiği önü; kapı −Y.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix
import asset_kit as K
import _suna_kit as S

NAME = "suna_hospital_suna"
root, G = S.setup(NAME)
M = S.mats("honey")
W, B = M["wall"], M["band"]
m_gold = K.mat("M_hosp_frame", (0.86, 0.58, 0.28), rough=0.6)
m_white = K.mat("M_sign_white", (0.95, 0.94, 0.92), rough=0.7)
m_red = K.mat("M_hosp_red", (0.72, 0.14, 0.22), rough=0.7)
D = math.radians

R1, R2, R3 = 9.0, 7.6, 7.2
cx, cy = 0.0, R1 + 0.5
Z1, Z2, Z3 = 4.6, 8.8, 11.2
# alt kat
S.drum(G, W, cx, cy, R1, 0, Z1)
S.cushion(G, B, cx, cy, R1, 0.2, h=0.4, out=0.16, arc=4)
for k in range(24):   # kabarık kapsül çerçeveli delik sırası (kapı bölgesi boş)
    a = D(-90 + 360 * k / 24)
    if abs(math.degrees(a) + 90) < 14:
        continue
    S.hole(G, M, S.wframe(cx, cy, R1 + 0.01, a, 2.9), ri=0.2)
S.cushion(G, B, cx, cy, R1, 2.35, h=0.18, out=0.14, a0=D(-76), a1=D(256), arc=4)
S.cushion(G, B, cx, cy, R1, 3.45, h=0.18, out=0.14, a0=D(-76), a1=D(256), arc=4)
S.cushion(G, B, cx, cy, R1, Z1, h=0.9, out=0.65, segs=40, arc=4)
# orta kat: iki sıra delik
S.drum(G, W, cx, cy, R2, Z1, Z2)
for row, z in enumerate((5.9, 7.5)):
    for k in range(24):
        a = D(-90 + 360 * (k + 0.5 * row) / 24)
        S.hole(G, M, S.wframe(cx, cy, R2 + 0.01, a, z), ri=0.22)
S.cushion(G, B, cx, cy, R2, Z2, h=0.8, out=0.6, segs=40, arc=4)
# üst kat: delik sırası + 医 levhası
S.drum(G, W, cx, cy, R3, Z2, Z3)
for k in range(22):
    a = D(-90 + 360 * k / 22)
    if abs(math.degrees(a) + 90) < 20:
        continue
    S.hole(G, M, S.wframe(cx, cy, R3 + 0.01, a, 10.0), ri=0.2)
S.cushion(G, B, cx, cy, R3 + 0.2, Z3, h=1.3, out=0.85, segs=40, arc=4)
zt = S.dome(G, W, cx, cy, R3 + 0.1, Z3 + 0.2, 3.0, squash=0.75)
for s in (-1, 1):
    G.sphere(W, (cx + s * 2.2, cy + 0.6, zt - 0.55 + 0.8), 1.25, segs=20, rings=12)
S.vent(G, M, cx, cy - 1.8, zt - 0.4, r=0.35, h=0.5)
Ms = S.wframe(cx, cy, R3 + 0.18, D(-90), 0)
ER = 1.15
S.olathe(G, m_gold, Ms @ Matrix.Translation((0, 10.0, 0)), [(ER, -0.2), (ER + 0.28, -0.2), (ER + 0.3, 0.12), (ER + 0.22, 0.26), (ER, 0.22)], 32)
S.olathe(G, m_white, Ms @ Matrix.Translation((0, 10.0, 0)), [(0, -0.2), (ER + 0.02, -0.2), (ER + 0.02, 0.1), (0, 0.1)], 32)
S.kanji(G, m_red, Ms @ Matrix.Translation((0, 10.0, 0.08)), S.KANJI_I, ER * 0.72, 0.17, d=0.07)
for s in (-1, 1):   # yanlardaki toka bağlantıları
    S.lbox(G, m_gold, Ms, (s * (ER + 0.75), 10.0, 0.0), (0.95, 0.75, 0.22))
    S.lbox(G, B, Ms, (s * (ER + 0.75), 10.0, 0.1), (0.6, 0.4, 0.06))
# ana kapı
S.arch_door(G, M, S.wframe(cx, cy, R1, D(-90), 0), w=2.0, h=3.0, depth=0.55, t=0.45)
# sol ek bina: kubbeli tambur, beyaz kare levha, kapsül delik bandı, yan kapı
ax, ay, ar, ah = cx - 9.6, cy - 1.0, 4.3, 5.6
S.drum(G, W, ax, ay, ar, 0, ah)
S.cushion(G, B, ax, ay, ar, 0.2, h=0.4, out=0.16, arc=4)
S.cushion(G, B, ax, ay, ar, ah, h=0.6, out=0.4, arc=4)
za = S.dome(G, W, ax, ay, ar - 0.05, ah, 2.8)
S.knob(G, W, ax, ay, za - 0.2, 0.55)
for s in (-1, 0, 1):
    S.capsule_slot(G, M, S.wframe(ax, ay, ar + 0.02, D(-120 + s * 36), 3.2), 2.4, 0.6, 4)
Mw = S.wframe(ax, ay, ar + 0.05, D(-105), 0)   # beyaz kare levha (altın çerçeve)
S.lbox(G, m_gold, Mw, (0, 4.6, 0.04), (1.25, 1.05, 0.12))
S.lbox(G, m_white, Mw, (0, 4.6, 0.12), (1.0, 0.8, 0.1))
S.arch_door(G, M, S.wframe(ax, ay, ar, D(-150), 0), w=1.2, h=2.3)
G.flush()
S.box_uv(root, scale=4.0)
S.report(root)
K.finish(root, NAME, views=((20, 12), (-130, 15), (0, 55)))
