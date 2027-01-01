# Senpō: Fūton Sajin v2 (Fūton rehberi kart 048, palet S + sennin turuncusu): ileri YUVARLANAN sennin kum cephesi.
# cephe : 8 m genişlikte, kendi üzerine öne katlanan opak kum kütlesi (dalga gibi kıvrılır); alt koyu, üst açık; üst dudak parçalı
#         (R yüksek → gölgelendiricide kesik kenarla yırtılır). Ortası öne şişkin, iki ucu incelir.
# damar : katlanmanın altında (kıvrımın içinde) görünen sıcak altın sennin damarları
# parca : kopan iri kum kümesi (savrulur)
# omuz  : hazırlıkta omuzdan aşağı inen ince açık çizgiler (0 → -1)
# Eksen: +Y ileri, +Z yukarı, taban z=0. Çıkış: godot/data/fx_senpo_futon_sajin.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f41_yardim import *

basla(48)
ID = "senpo_futon_sajin"
W = 4.0
NX, NF = 22, 20
FMAX = 1.36 * math.pi


def profil(x, f):
    """x: yanal konum, f: 0 (alt arka) → FMAX (öne kıvrılan dudak)"""
    s = f / FMAX
    e = max(0.0, 1.0 - (abs(x) / (W * 1.05)) ** 2)
    lob = 1.0 + 0.16 * math.sin(x * 1.7 + 0.5) + 0.1 * noise.noise(Vector((x * 0.8, s * 2.0, 0.3)))
    r = 1.35 * (1.0 - 0.38 * s) * lob * (0.35 + 0.65 * math.sqrt(e))
    cy = 0.55 * (1.0 - (x / W) ** 2)          # orta öne şişkin
    cz = r * 1.02
    y = cy - r * math.sin(f)
    z = cz - r * math.cos(f)
    return Vector((x, y, max(0.0, z) if s < 0.05 else z))


y = Yap()
satir = []
for i in range(NX + 1):
    x = -W + 2 * W * i / NX
    sr = []
    for j in range(NF + 1):
        f = FMAX * j / NF
        s = j / NF
        p = profil(x, f)
        R = 0.15 + 0.7 * max(0.0, (s - 0.55) / 0.45) ** 1.2      # üst dudak yırtılır
        sr.append(y.nokta(p, R, 0.3 + 0.1 * math.sin(i), 0.25 + 0.9 * s, (s * 2.0, i / NX * 4)))
    satir.append(sr)
for i in range(NX):
    for j in range(NF):
        y.F.append((satir[i][j], satir[i + 1][j], satir[i + 1][j + 1], satir[i][j + 1]))
kur(y, "cephe")

# ---------------------------------------------------------------- damarlar: kıvrımın içinde, alt yüzde altı dalgalı altın şerit
y = Yap()
for k in range(5):
    f = FMAX * (0.62 + 0.07 * k)
    x0, x1 = -W * 0.8 + k * 0.3, W * 0.75 - k * 0.25
    pts = []
    for i in range(24):
        u = i / 23
        x = x0 + (x1 - x0) * u
        p = profil(x, f)
        mrk = Vector((x, 0.55 * (1.0 - (x / W) ** 2), p.z))
        p = p + (mrk - p) * 0.06 + Vector((0, 0, 0.12 * math.sin(u * 9 + k)))
        pts.append(p)
    serit(y, pts, lambda u: 0.03 + 0.07 * math.sin(u * math.pi) ** 0.8, lambda u, p, t: (0, 0.3, -1), G=lambda u, v: 0.4 + 0.6 * math.sin(u * math.pi), B=k / 5, sirt=0.12, kesit=3, r0=0.1, r1=0.1)
kur(y, "damar")

# ---------------------------------------------------------------- iri kum kümesi (yumuşak, birkaç loblu)
kutle("parca", 0.28, -0.32, 0.3, 0.6, loblar=4, kivrim=5, lob_guc=0.3, kiv_guc=0.08, gurultu=0.1, basik=0.9, m=10, n=7).kur("parca")

# ---------------------------------------------------------------- omuz çizgileri: omuzdan (0) aşağı (-1) inen üç ince çizgi
y = Yap()
for k in range(3):
    x = (k - 1) * 0.18
    pts = [Vector((x + 0.05 * math.sin(i * 0.8 + k), 0.06 * i / 9, -i / 9)) for i in range(10)]
    serit(y, pts, lambda u: 0.03 * (1 - 0.5 * u), lambda u, p, t: (0, 1, 0), G=0.7, B=k / 3, sirt=0.1, kesit=3)
kur(y, "omuz")

disa_aktar(ID)
if "--onizle" in sys.argv:
    onizle2(ID, "fS", yerlesim={"parca": (6, 0, 1), "omuz": (6, -2, 2)}, kip={"cephe": "kutle", "parca": "kutle"}, renkler={"damar": "fN"},
            acilar=[("yan", (12, 0.3, 1.4), (0, 0.3, 1.4), 5.5), ("capraz", (6, 7, 4), (0, 0, 1.2), 10.0), ("on", (0, 12, 1.5), (0, 0, 1.3), 10.0), ("alt", (3, 5, 0.3), (0, 0, 1.6), 8.0)])
