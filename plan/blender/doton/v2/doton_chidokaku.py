# Doton: Chidōkaku v2 (Doton rehberi kart 068): ayağın altındaki YEREL zemin pistonu (Daichi Dōkaku'nun geniş alanından ayrı).
# Parçalar: tas_kat0..3 (pistonun üst üste dört toprak katı; üst yüz düz, yan yüzlerde kat kat kayan kesit; r 1.5, toplam 5.5 m;
#           her kat alttakinin içine 0.4 m biner: kayınca ara açılmaz), kirik (taban çevresini ayıran derin kırık halka),
#           tas_levha0..1 (çevrede dışa devrilen zemin plakaları), tas_kenar0..2 (bitişte üst kenardan dökülen taşlar). Palet T.
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from v2_kit import *
from d65_yardim import *
from mathutils import Vector, noise

ID = "doton_chidokaku"
basla(68)

rnd = random.Random(680)
N = 10
taban_r = [1.5 * (0.9 + 0.16 * rnd.random()) for _ in range(N)]
taban_a = [i / N * math.tau + rnd.uniform(-0.12, 0.12) for i in range(N)]
KATLAR = [(0.0, -1.0), (-0.6, -2.3), (-1.9, -3.8), (-3.4, -5.5)]   # (üst, alt) — bindirmeli
for k, (z1, z0) in enumerate(KATLAR):
    s = 1.0 - 0.03 * k + (0.05 if k == 0 else 0.0)            # üst kat (çimenli kapak) hafif taşkın
    don = rnd.uniform(-0.1, 0.1)
    kx, ky = rnd.uniform(-0.07, 0.07), rnd.uniform(-0.07, 0.07)  # katlar yatayda hafif kaymış
    rk = [r * (1.0 + rnd.uniform(-0.07, 0.07)) for r in taban_r]
    alt = [Vector((kx + math.cos(a + don) * r * s * 0.95, ky + math.sin(a + don) * r * s * 0.95, z0)) for a, r in zip(taban_a, rk)]
    ust = [Vector((kx + math.cos(a + don) * r * s, ky + math.sin(a + don) * r * s, z1 + (rnd.uniform(-0.06, 0.06) if k > 0 else 0.0))) for a, r in zip(taban_a, rk)]
    bm = prizma_bm(alt, ust)
    def rf(p, n, ph, k=k, z0=z0, z1=z1):
        h = (p.z - z0) / (z1 - z0)
        r = 1.0 if k == 0 else 0.55 + 0.45 * h            # üst kat dış yüz; alt katlar köke doğru koyulaşır
        if k == 3 and h < 0.35:
            r = 0.1
        g = 0.82 if ph else (0.7 if n.z > 0.72 else (0.64 if h > 0.86 and k > 0 else 0.3))   # kat sınırında açık tortu çizgisi
        return (r, g, k * 0.25, 0.4 + 0.15 * k)
    ob = sert_bm("tas_kat%d" % k, bm, pah=0.07, renk_fn=rf)

# derin kırık halka: içte zemine dalan koyu yarık (r 1.55), dışta kalkık kırık dudak (r 2.2)
y = Yap(); A = []
NX, NY = 36, 6
idx = {}
for i in range(NX):
    for j in range(NY + 1):
        a = i / NX * math.tau; w = j / NY
        lo = 1.0 + 0.06 * math.sin(a * 9 + 0.4) + 0.05 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 0.7)))
        r = (1.5 + 0.75 * w) * lo
        if w < 0.3:
            z = -0.25 + 0.27 * (w / 0.3)
            rr = 0.03
        else:
            t = (w - 0.3) / 0.7
            z = 0.2 * math.sin(t * math.pi) ** 0.8 * (1 + 0.4 * max(0, math.sin(a * 5))) - (0.05 if j == NY else 0)
            rr = 0.15 + 0.85 * min(1, z / 0.15) if z > 0 else 0.1
        g = 0.8 if 0.3 <= w < 0.45 else 0.3
        idx[i, j] = y.nokta(Vector((math.cos(a) * r, math.sin(a) * r, z)), max(0.02, rr), g, 0.3, (i / NX, w)); A.append(0.2 + 0.8 * w)
for i in range(NX):
    for j in range(NY):
        y.F.append((idx[i, j], idx[(i + 1) % NX, j], idx[(i + 1) % NX, j + 1], idx[i, j + 1]))
nesne("kirik", y.V, y.F, y.R, y.G, y.B, y.UV, A=A)

# çevre levhaları (yassı, geniş üst yüz) ve kenar taşları (kısa, iri pahlı)
for k in range(2):
    r2 = random.Random(690 + k)
    alt = []; ust = []
    for i in range(6):
        a = i / 6 * math.tau + r2.uniform(-0.2, 0.2)
        rx = (0.55 + 0.1 * k) * (0.8 + 0.3 * r2.random()); ry = 0.4 * (0.8 + 0.3 * r2.random())
        alt.append(Vector((math.cos(a) * rx, math.sin(a) * ry, -0.5)))
        ust.append(Vector((math.cos(a) * rx * 0.94, math.sin(a) * ry * 0.92, 0.14)))
    def rfl(p, n, ph):
        r = 0.08 + 0.92 * min(1.0, max(0.0, (p.z + 0.5) / 0.64))
        return (r, 0.82 if ph else (0.68 if n.z > 0.72 else 0.3), 0.5, 0.5)
    sert("tas_levha%d" % k, alt + ust, pah=0.04, renk_fn=rfl)
for k in range(3):
    r2 = random.Random(700 + k)
    pts = [Vector((r2.uniform(-1, 1) * 0.32, r2.uniform(-1, 1) * 0.28, r2.uniform(-1, 1) * 0.24)) for _ in range(11)]
    pts += [Vector((0.3, 0.0, 0.18)), Vector((-0.28, 0.05, 0.2)), Vector((0.0, 0.0, -0.25))]
    sert("tas_kenar%d" % k, pts, pah=0.035)

disa_aktar(ID)

if "--onizle" in sys.argv:
    for k, (z1, z0) in enumerate(KATLAR):
        bpy.data.objects["tas_kat%d" % k].location = (0, 0, 4.2 + 0.08 * k)
    for k, (x, y_, a) in enumerate([(2.6, -0.4, -0.5), (-2.4, 0.9, 0.5)]):
        o = bpy.data.objects["tas_levha%d" % k]; o.location = (x, y_, 0.1); o.rotation_euler = (0, a, 0)
    for k in range(3):
        bpy.data.objects["tas_kenar%d" % k].location = (-1.0 + k, -1.9, 0.25)
    onizle_d(ID, "dT", acilar=[("on", (0, -18, 3), (0, 0, 2.2), 9.0), ("yan", (18, 0, 3), (0, 0, 2.2), 9.0),
                               ("omuz", (-7, -11, 7), (0, 0, 1.8), 10.0), ("ust", (0, 0, 18), (0, 0, 0), 8.0)])
