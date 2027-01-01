# Suiton: Bakusui Shōha v2 (Suiton rehberi kart 031, palet W): ağızdan zemine dökülen ve göl bırakan su baskını.
# Parçalar: akis (ağızdan yere eğilen kalın sel, dar başlar, yerde iki yana ayrılır: catal), dag (düştüğü yerde kabaran yığın),
# cephe (hareketli yüksek ön hat parçası: kıvrılan dudak, köpük yalnız tepede), yuzey (arkada sakinleşen geniş göl, kıyısı köpüklü),
# halka (kıyı halkası), kabarma (gölde kabarıp inen tümsek), islak (toprakta koyulaşan leke dokusu).
# Çıkış: godot/data/fx_suiton_bakusui_shoha.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s3140_yardim import *

basla(31)


def bez(p0, p1, p2, p3, n):
    out = []
    for i in range(n):
        t = i / (n - 1)
        out.append(p0 * (1 - t) ** 3 + p1 * 3 * t * (1 - t) ** 2 + p2 * 3 * t * t * (1 - t) + p3 * t ** 3)
    return out


# ---------------------------------------------------------------- 1) akis: ağız (0,0,0) → yer (0, 3.2, -1.5); dar başlar, yere vardıkça kalınlaşır
yol = bez(Vector((0, 0, 0)), Vector((0, 1.3, 0.08)), Vector((0, 2.7, -0.7)), Vector((0, 3.2, -1.5)), 22)
def k_akis(u, a):
    r = 0.11 + 0.5 * u ** 1.6
    lob = 1.0 + 0.10 * math.sin(a * 5 + u * 9) * (0.3 + u) + 0.06 * noise.noise(Vector((u * 6, math.cos(a), math.sin(a))))
    return (math.cos(a) * r * 1.25 * lob, math.sin(a) * r * 0.85 * lob)
akis = govde(yol, k_akis, m=14, gfn=lambda u, a: 0.75 * sm((u - 0.72) / 0.2) + 0.25 * max(0.0, math.sin(a * 3 + u * 14)) * u,
             afn=lambda u: 1.0 - 0.55 * u, rfn=lambda u: u)
akis.kur("akis")

# ---------------------------------------------------------------- 2) catal: yerde iki yana ayrılan yassı diller (kök 0,0,0)
c = Y2()
for s in (-1, 1):
    pts = bez(Vector((0, -0.2, 0.25)), Vector((s * 0.6, 0.3, 0.2)), Vector((s * 1.6, 1.1, 0.1)), Vector((s * 2.6, 1.6, 0.02)), 14)
    c.ekle(govde(pts, lambda u, a: (math.cos(a) * (0.75 - 0.5 * u), math.sin(a) * (0.3 - 0.22 * u) * (1.0 if math.sin(a) > 0 else 0.25)),
                 m=12, gfn=lambda u, a: 0.85 * sm((u - 0.55) / 0.3) + (0.5 if abs(math.cos(a)) > 0.85 else 0.0),
                 afn=lambda u: 1.0 - 0.7 * u, rfn=lambda u: u))
c.kur("catal")

# ---------------------------------------------------------------- 3) dag: düşüş noktasında kabaran yığın (yarıçap 2.2, boy 1.5) + kısa kırılan dudaklar
def disk(R, H, prof, nr=10, na=36, gfn=None, afn=None, tohum=0.0, lob=0.0, b=0.5):
    y = Y2()
    mer = y.nokta((0, 0, H * prof(0.0, 0.0)), 0.0, gfn(0.0, 0.0) if gfn else 0.0, b, 1.0, (0.0, 0.5))
    hal = []
    for i in range(1, nr + 1):
        u = i / nr
        hk = []
        for j in range(na):
            a = j / na * math.tau
            rr = R * u * (1.0 + lob * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, tohum))) * u)
            z = H * prof(u, a)
            hk.append(y.nokta((math.cos(a) * rr, math.sin(a) * rr, z), u, gfn(u, a) if gfn else 0.0, b, afn(u) if afn else 1.0 - 0.6 * u, (u, j / na)))
        hal.append(hk)
    for j in range(na):
        y.F.append((mer, hal[0][j], hal[0][(j + 1) % na]))
    for i in range(nr - 1):
        for j in range(na):
            y.F.append((hal[i][j], hal[i + 1][j], hal[i + 1][(j + 1) % na], hal[i][(j + 1) % na]))
    return y


dag = disk(2.2, 1.5, lambda u, a: (1 - u * u) ** 1.3 * (1.0 + 0.22 * math.sin(a * 4 + 1.0) * u) + 0.12 * sm(u / 0.4) * noise.noise(Vector((u * 3, math.cos(a) * 2, math.sin(a) * 2))) - 0.1 * u ** 6,
           nr=7, na=24, gfn=lambda u, a: 0.8 if 0.25 < u < 0.5 and math.sin(a * 5) > -0.2 else 0.0, tohum=1.3, lob=0.18)
for k in range(9):   # yığının çevresinde kırılan kısa dudaklar (dışa ve yukarı)
    a = k / 9 * math.tau + random.uniform(-0.2, 0.2)
    p0 = Vector((math.cos(a) * 1.2, math.sin(a) * 1.2, 0.7))
    pts = bez(p0, p0 + Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, 0.5)), p0 + Vector((math.cos(a) * 1.1, math.sin(a) * 1.1, 0.5)),
              p0 + Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, 0.05)), 9)
    w = random.uniform(0.22, 0.32)
    dag.ekle(govde(pts, lambda u, aa, w=w: (math.cos(aa) * w * (1 - 0.8 * u), math.sin(aa) * w * 0.55 * (1 - 0.8 * u)), m=6,
                   gfn=lambda u, aa: 0.9 if u > 0.25 else 0.4, afn=lambda u: 0.8 - 0.5 * u, rfn=lambda u: 0.4 + 0.6 * u))
dag.kur("dag")

# ---------------------------------------------------------------- 4) cephe: ön hat parçası (en 4 m: X; ileri +Y; boy 2.4 m), kıvrılan dudak
PROF = [(-2.8, 0.0), (-1.8, 0.22), (-0.9, 0.58), (-0.25, 0.9), (0.25, 1.0), (0.62, 0.88), (0.82, 0.64), (0.66, 0.46), (0.42, 0.44),
        (0.40, 0.25), (0.55, 0.0)]
def prof_nokta(t):
    P = [Vector((0, y, z)) for y, z in PROF]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    seg = len(P) - 3
    s = t * seg
    k = min(int(s), seg - 1)
    q = s - k
    p0, p1, p2, p3 = P[k], P[k + 1], P[k + 2], P[k + 3]
    return 0.5 * ((2 * p1) + (-p0 + p2) * q + (2 * p0 - 5 * p1 + 4 * p2 - p3) * q * q + (-p0 + 3 * p1 - 3 * p2 + p3) * q ** 3)


for v_ in range(2):
    ev = v_ * 3.7
    def f_cephe(u, v, ev=ev):
        x = (v * 2 - 1) * 2.0
        uc = 1.0 - abs(v * 2 - 1) ** 2.6
        h = 2.4 * (0.22 + 0.78 * uc ** 0.7) * (1.0 + 0.16 * noise.noise(Vector((x * 0.6, ev, 0.0))))
        kivr = 1.0 + 0.35 * noise.noise(Vector((x * 0.8, ev + 2.0, 1.0)))
        p = prof_nokta(u)
        y = p.y * (kivr if p.y > 0 else 1.0)
        z = p.z * h
        if u > 0.93:
            z = min(z, 0.0) if p.z < 0.02 else z
        y += 0.15 * math.sin(x * 1.7 + ev)
        if u < 0.45:   # sırt boyunca akış oluğu (ışıkta bant kırar)
            z += 0.07 * math.sin(x * 4.2 + ev + noise.noise(Vector((x, u * 3, ev))) * 2) * sm(u / 0.2) * (1 - sm((u - 0.3) / 0.15))
        g = 0.0
        if 0.42 < u < 0.78:
            g = 0.85
        elif 0.78 <= u < 0.9:
            g = 0.45
        elif u >= 0.9:
            g = 0.7
        elif u > 0.3:
            g = 0.3
        return (Vector((x, y, z)), 0.2 + 0.8 * sm((u - 0.3) / 0.4), g, 1.0 - 0.6 * abs(v * 2 - 1) - 0.25 * sm((u - 0.45) / 0.3))
    izgara(f_cephe, 24, 12, b=0.3 + 0.4 * v_).kur("cephe%d" % v_)

# ---------------------------------------------------------------- 5) yuzey: sakin göl (yarıçap 1, Godot'ta ölçeklenir), ortası temiz, kıyı dudağı köpüklü
yz = disk(1.0, 1.0, lambda u, a: 0.03 * noise.noise(Vector((math.cos(a) * u * 4, math.sin(a) * u * 4, 0.5))) + 0.10 * sm((u - 0.8) / 0.12) - 0.22 * sm((u - 0.95) / 0.05),
          nr=10, na=40, gfn=lambda u, a: 0.75 if 0.86 < u < 0.97 and math.sin(a * 9 + u * 20) > -0.5 else (0.35 if u >= 0.97 else 0.0),
          afn=lambda u: 1.0 - 0.75 * u ** 1.5, tohum=4.2, lob=0.09, b=0.2)
yz.kur("yuzey")

# ---------------------------------------------------------------- 6) halka: kıyıya koşan alçak halka (yarıçap 1)
def f_halka(u, v):
    a = v * math.tau
    r = 0.9 + 0.2 * u
    z = 0.09 * math.sin(u * math.pi) * (1.0 + 0.3 * math.sin(a * 7))
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, 0.7 if 0.35 < u < 0.65 and math.sin(a * 11) > -0.3 else 0.1, 1.0 - 0.5 * u)
izgara(f_halka, 4, 56, kapali_v=True, b=0.6).kur("halka")

# ---------------------------------------------------------------- 7) kabarma: gölde kabarıp köpürerek inen tümsek (yarıçap 1.5)
kb = disk(1.5, 0.9, lambda u, a: (1 - u * u) ** 1.6 + 0.08 * sm(u / 0.4) * noise.noise(Vector((u * 4, math.cos(a) * 2, math.sin(a) * 2))),
          nr=6, na=24, gfn=lambda u, a: 0.8 if 0.3 < u < 0.55 and math.sin(a * 6) > -0.4 else 0.0, tohum=2.0, lob=0.12, b=0.7)
kb.kur("kabarma")

# ---------------------------------------------------------------- 8) ıslak leke dokusu
disa_aktar("suiton_bakusui_shoha", {"islak": islak_doku(192, 3.1)})
if "--onizle" in sys.argv:
    onizle_su("suiton_bakusui_shoha", "W",
              yerlesim={"akis": (0, 0, 1.6), "catal": (0, 3.2, 0.1), "dag": (6, 2, 0), "cephe0": (12, 0, 0), "cephe1": (16.5, 0, 0),
                        "yuzey": (24, 0, 0), "halka": (24, 0, 0.05), "kabarma": (6, -3, 0)},
              acilar=[("yan", (30, 1, 2), (0, 1, 1), 14.0), ("on", (14, 14, 3), (14, 0, 1), 14.0), ("capraz", (-6, -10, 9), (8, 1, 0), 22.0), ("ust", (10, -1, 30), (10, 0, 0), 34.0)])
