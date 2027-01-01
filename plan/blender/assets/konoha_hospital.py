"""Konoha Hastanesi.
Kaynak: refs/konoha/Konoha_Hospital.png (+ _sheet.jpg sağ üst): açık leylak sıva cephe, bölmeleri ayıran dikey
plasterler, her katta pencere altında turuncu bant, yeşilimsi camlar (orta katta kemerli), alçak eğimli mavi-yeşil
metal çatı, ortada giriş sundurması (mavi-yeşil saçak, üstünde yeşil levha + kırmızı daire 医), cam kapı + basamaklar;
çatının arkasında solda turuncu konik kule (tepede top, ip halkaları), açık mavi kubbe, sağda turuncu başlıklı iki
yuvarlak pencereli kule, su tankları; sağda geri çekilmiş yan kanat.
Plan: üç kanat (ön ana kanat + arkaya iki yan kanat), giriş sundurması + basamak + yanda rampa.
Orijin = giriş basamağının önü zemin; giriş -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import big_kit as BK
from mathutils import Vector

NAME = "konoha_hospital"
K.reset()
root = K.root(NAME)
G = BK.Geo(root)
m_wall = K.mat("M_plaster_lilac", (0.92, 0.86, 0.92))
m_pil = K.mat("M_plaster_lilac_dark", (0.76, 0.68, 0.82))
m_band = K.mat("M_trim_orange", (0.97, 0.67, 0.26))
m_roof = K.mat("M_roof_metal_teal", (0.30, 0.60, 0.68), rough=0.6, metal=0.2)
m_roof_r = K.mat("M_roof_metal_teal_seam", (0.22, 0.46, 0.55), rough=0.6, metal=0.2)
m_glass = K.mat("M_glass_green", (0.45, 0.74, 0.66), rough=0.3)
m_frame = K.mat("M_trim_white", (0.95, 0.95, 0.95))
m_sign = K.mat("M_paint_green", (0.24, 0.62, 0.30))
m_signr = K.mat("M_paint_red_orange", (0.88, 0.34, 0.20))
m_ink = K.mat("M_ink", (0.15, 0.10, 0.10))
m_step = K.mat("M_concrete", (0.74, 0.76, 0.80))
m_otile = K.mat("M_roof_tile_orange", (0.97, 0.63, 0.20))
m_orib = K.mat("M_roof_tile_orange_rib", (0.82, 0.46, 0.14))
m_dome = K.mat("M_dome_paleblue", (0.70, 0.86, 0.92))
m_domer = K.mat("M_dome_paleblue_rib", (0.55, 0.72, 0.82))
m_metal = K.mat("M_metal_pipe", (0.72, 0.73, 0.76), rough=0.5, metal=0.3)
m_vine = K.mat("M_vine", (0.42, 0.36, 0.55))

FH = 3.6
def wing(x0, x1, y0, y1, floors, front='-Y', bays_face=('-Y',), roof_axis='X', arch_floor=1):
    h = floors * FH + 0.6
    G.box(m_wall, ((x0 + x1) / 2, (y0 + y1) / 2, h / 2), (x1 - x0, y1 - y0, h), col=True)
    G.box(m_pil, ((x0 + x1) / 2, (y0 + y1) / 2, 0.35), (x1 - x0 + 0.2, y1 - y0 + 0.2, 0.7))   # kaide
    for face in bays_face:
        if face in ('-Y', '+Y'):
            L0, L1 = x0, x1; fy = y0 if face == '-Y' else y1; s = -1 if face == '-Y' else 1
        else:
            L0, L1 = y0, y1; fy = x0 if face == '-X' else x1; s = -1 if face == '-X' else 1
        nb = max(1, int(round((L1 - L0) / 3.4)))
        bw = (L1 - L0) / nb
        def P(u, z, d=0.0):
            if face in ('-Y', '+Y'):
                return (u, fy + s * d, z)
            return (fy + s * d, u, z)
        def S(a, b, c):
            return (a, b, c) if face in ('-Y', '+Y') else (b, a, c)
        for k in range(nb + 1):
            u = L0 + k * bw
            G.box(m_pil, P(u, h / 2, 0.15), S(0.5, 0.3, h))
        for k in range(nb):
            u = L0 + (k + 0.5) * bw
            if face == '-Y' and abs(u) < 4.0 and y0 < 2:
                continue
            for fl in range(floors):
                z = fl * FH + 1.85
                G.box(m_band, P(u, fl * FH + 1.0, 0.22), S(bw - 0.5, 0.44, 0.28))      # pencere altı turuncu bant
                G.flat_window(m_glass, m_frame, P(u, z), 1.0, 1.15, face, frame=0.09, sill=False, mull=1)
                if fl == arch_floor:
                    G.cyl(m_frame, P(u, z + 0.58, 0.05), 0.58, 0.12, segs=12, axis='Y' if face in ('-Y', '+Y') else 'X')
                    G.cyl(m_glass, P(u, z + 0.58, 0.09), 0.48, 0.1, segs=12, axis='Y' if face in ('-Y', '+Y') else 'X')
        # pencere bölmelerinin üstünde iki küçük yuvarlak delik (kaynakta üst kat)
        for k in range(0, nb, 3):
            u = L0 + (k + 0.5) * bw
            for du in (-0.3, 0.3):
                G.cyl(m_ink, P(u + du, floors * FH + 0.15, 0.02), 0.1, 0.06, segs=8, axis='Y' if face in ('-Y', '+Y') else 'X')
    G.roof(m_roof, m_roof_r, (x0 + x1) / 2, (y0 + y1) / 2, h, x1 - x0, y1 - y0, 1.7, ov=0.9, kind='hip', axis=roof_axis,
           rib=0.7, rib_w=0.07, rib_h=0.06, thick=0.3, ridge_m=m_roof_r)
    return h

# ön ana kanat + iki yan kanat (arkaya)
hM = wing(-16.0, 16.0, 1.5, 13.0, 3, bays_face=('-Y', '+Y'))
hL = wing(-24.0, -15.0, 6.0, 31.0, 3, bays_face=('-X', '+X'), roof_axis='Y', arch_floor=-1)
hR = wing(15.0, 24.0, 8.0, 31.0, 3, bays_face=('+X', '-X'), roof_axis='Y', arch_floor=-1)
for x0, x1 in ((-24.0, -16.0), (16.0, 24.0)):     # yan kanatların ön yüzü
    for fl in range(3):
        G.flat_window(m_glass, m_frame, ((x0 + x1) / 2, 6.0 if x0 < 0 else 8.0, fl * FH + 1.85), 1.0, 1.15, '-Y', frame=0.09, mull=1)
        G.box(m_band, ((x0 + x1) / 2, (6.0 if x0 < 0 else 8.0) - 0.22, fl * FH + 1.0), (3.0, 0.44, 0.28))

# ------------------------------------------------------------------ giriş: sundurma, levha, cam kapı, basamak, rampa
YF = 1.5
G.box(m_wall, (0, YF - 0.6, hM / 2), (8.0, 1.2, hM), col=True)               # öne çıkan giriş kütlesi
G.box(m_glass, (0, YF - 1.22, 1.55), (3.4, 0.1, 3.0))                         # cam çift kapı
for dx in (-1.75, 0.0, 1.75):
    G.box(m_frame, (dx, YF - 1.27, 1.55), (0.12, 0.12, 3.1))
G.box(m_frame, (0, YF - 1.27, 3.1), (3.6, 0.14, 0.14))
G.box(m_glass, (0, YF - 1.22, 7.2), (5.5, 0.1, 5.0))                          # kapı üstü cam yüz (kaynakta yeşil camlı bölüm)
for dx in (-1.85, 0, 1.85):
    G.box(m_frame, (dx, YF - 1.27, 7.2), (0.1, 0.1, 5.0))
G.box(m_sign, (0, YF - 1.3, 4.0), (5.2, 0.2, 0.75))                           # kapı üstü yazı levhası
for k in range(5):
    G.box(m_ink, (-1.6 + k * 0.8, YF - 1.42, 4.0), (0.45, 0.05, 0.45))
for dx in (-3.2, 3.2):                                                         # sundurma direkleri
    G.box(m_pil, (dx, YF - 3.7, 2.4), (0.45, 0.45, 4.8), col=True)
G.roof(m_roof, m_roof_r, 0, YF - 2.6, 4.9, 7.2, 3.2, 0.9, ov=0.5, kind='hip', rib=0.6, rib_w=0.07, rib_h=0.06, ridge_m=m_roof_r)
# yeşil levha + kırmızı 医 dairesi (sundurma üstünde)
G.box(m_sign, (0, YF - 2.4, 6.75), (7.0, 0.35, 1.5), col=True)
G.box(m_band, (0, YF - 2.4, 6.0), (7.2, 0.45, 0.15))
G.box(m_band, (0, YF - 2.4, 7.5), (7.2, 0.45, 0.15))
G.cyl(m_band, (0, YF - 2.65, 7.0), 1.35, 0.3, segs=28, axis='Y', col=True)
G.cyl(m_signr, (0, YF - 2.8, 7.0), 1.15, 0.12, segs=28, axis='Y')
for p0, p1, w in [((-0.6, 0.6), (0.6, 0.6), 0.1), ((-0.6, 0.6), (-0.6, -0.6), 0.1), ((-0.6, -0.6), (0.65, -0.6), 0.1),
                  ((-0.35, 0.3), (0.35, 0.3), 0.08), ((-0.4, 0.0), (0.45, 0.0), 0.08), ((0.0, 0.45), (-0.35, -0.4), 0.08), ((0.0, 0.0), (0.4, -0.4), 0.08)]:
    G.stroke(m_ink, (0, YF - 2.87, 7.0), (1, 0, 0), (0, 0, 1), (0, -1, 0), p0, p1, w, 0.04)
# basamaklar: sahanlık (0,45) + iki basamak; altında rampa çarpışması
G.box(m_step, (0, -0.3, 0.225), (5.6, 1.2, 0.45), col=True)
G.box(m_step, (0, -1.1, 0.15), (5.6, 0.4, 0.30))
G.box(m_step, (0, -1.5, 0.075), (5.6, 0.4, 0.15))
K.ramp_col(root, "steps_ramp", -2.8, 2.8, -1.7, -0.9, 0.0, 0.45)
# sedye rampası: solda, cepheye paralel (1:12)
G.yprism(m_step, [(-2.8, 0.0), (-2.8, 0.45), (-8.2, 0.0)], -0.9, 0.3, col=True)
for k in range(5):
    x = -8.2 + 5.4 * k / 4
    z = 0.45 * k / 4
    G.cyl(m_metal, (x, -0.85, z + 0.5), 0.03, 1.0, segs=6)
G.tube(m_metal, [(-8.2, -0.85, 1.0), (-2.8, -0.85, 1.45)], 0.04, segs=6)

# ------------------------------------------------------------------ çatı kuleleri
ZR = hM
# turuncu konik kule (solda): tambur + kiremit koni + ip halkaları + top
TX, TY = -13.0, 9.5
G.lathe(m_wall, TX, TY, [(0, ZR - 0.5), (2.6, ZR - 0.5), (2.6, ZR + 2.2), (0, ZR + 2.2)], segs=28, col=True)
G.lathe(m_otile, TX, TY, [(0, ZR + 2.0), (3.4, ZR + 2.0), (3.3, ZR + 2.4), (0.7, ZR + 6.2), (0, ZR + 6.3)], segs=36, col=True)
G.skirt_ribs(m_orib, TX, TY, 0.8, ZR + 6.1, 3.3, ZR + 2.4, 44, w=0.12, h=0.06)
for t in (0.3, 0.6):
    r = 3.3 + (0.7 - 3.3) * t; z = ZR + 2.4 + 3.8 * t
    ring = [(TX + (r + 0.1) * math.cos(2 * math.pi * k / 36), TY + (r + 0.1) * math.sin(2 * math.pi * k / 36), z + 0.12 * math.sin(4 * math.pi * k / 36)) for k in range(37)]
    G.tube(m_orib, ring, 0.14, segs=6)
G.sphere(m_band, (TX, TY, ZR + 7.0), 0.9, segs=16, rings=10, col=True)
# kubbe
DX, DY = -4.5, 10.0
G.lathe(m_dome, DX, DY, [(0, ZR - 0.5), (5.6, ZR - 0.5), (5.6, ZR + 1.3), (0, ZR + 1.3)], segs=48, col=True)
dprof = [(0, ZR + 1.2)] + [(5.3 * math.cos(math.radians(a)), ZR + 1.2 + 3.4 * math.sin(math.radians(a))) for a in range(0, 91, 10)]
G.lathe(m_dome, DX, DY, dprof, segs=48, col=True)
for i in range(24):
    a = 2 * math.pi * i / 24
    pts = [(DX + (5.33 * math.cos(math.radians(e))) * math.cos(a), DY + (5.33 * math.cos(math.radians(e))) * math.sin(a), ZR + 1.2 + 3.43 * math.sin(math.radians(e))) for e in range(0, 85, 12)]
    G.tube(m_domer, pts, 0.07, segs=4, cap=False)
for i in range(20):
    a = 2 * math.pi * i / 20
    G.curved_window(m_domer, None, DX, DY, 5.6, a, ZR + 0.6, 0.5, 0.6)
# iki yuvarlak kule (sağda), pencereli, turuncu başlık
for (cx, cy, r, h, rows) in ((5.0, 9.0, 2.3, 3.8, 1), (10.5, 7.2, 2.6, 5.4, 2)):
    G.lathe(m_wall, cx, cy, [(0, ZR - 0.5), (r, ZR - 0.5), (r, ZR + h), (0, ZR + h)], segs=28, col=True)
    for rr in range(rows):
        for i in range(10):
            G.curved_window(m_glass, m_pil, cx, cy, r, 2 * math.pi * i / 10, ZR + 1.5 + rr * 2.0, 0.5, 0.9, sill=False)
    G.ring_band(m_pil, cx, cy, r, ZR + h - 0.4, ZR + h, depth=0.15, segs=28)
    G.lathe(m_otile, cx, cy, [(0, ZR + h), (r + 0.7, ZR + h), (r + 0.7, ZR + h + 0.2), (r * 0.55, ZR + h + 1.1), (0, ZR + h + 1.1)], segs=32, col=True)
    G.skirt_ribs(m_orib, cx, cy, r * 0.6, ZR + h + 1.05, r + 0.7, ZR + h + 0.2, 36, w=0.12, h=0.06)
    G.cyl(m_frame, (cx, cy, ZR + h + 1.5), r * 0.45, 0.8, segs=20, col=True)
    G.cyl(m_frame, (cx, cy, ZR + h + 2.0), r * 0.5, 0.15, segs=20)
# su tankları (yan kanat çatısı)
for (x, y) in ((19.5, 18.0), (19.5, 24.0)):
    G.cyl(m_frame, (x, y, 13.0), 1.6, 2.6, segs=20, col=True)
    G.ring_band(m_metal, x, y, 1.6, 12.5, 12.65, depth=0.06, segs=20)
# çatıda sürünen sarmaşık / borular (kaynakta mor kıvrımlar)
for k, (x0, x1) in enumerate(((-15.0, -2.0), (2.0, 14.0))):
    pts = [(x0 + (x1 - x0) * t / 10, 1.0 + 0.4 * math.sin(t * 1.7 + k), hM + 0.05 + 0.25 * t / 10 + 0.1 * math.sin(t)) for t in range(11)]
    G.tube(m_vine, pts, 0.1, segs=5)
for x in (-11.6, 8.6):
    G.tube(m_vine, [(x, 1.25, hM), (x + 0.2, 1.22, hM - 3.0), (x - 0.15, 1.22, hM - 6.0), (x + 0.1, 1.22, 0.3)], 0.08, segs=5)

G.flush()
BK.bevel_big(root, 0.03)
BK.eval_tris(root)
K.finish(root, NAME)
