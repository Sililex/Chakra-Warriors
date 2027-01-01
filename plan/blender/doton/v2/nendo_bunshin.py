# Nendo Bunshin v2 (Doton rehberi kart 004): içten çatlayan patlayıcı kil klonu (palet K).
# Parçalar: kil_omuz (yanda yerden iki omuz halinde kabaran soluk kil kütlesi), kabuk0-5 (patlamada içten dışa açılan, kırık kenarlı
# kil kabuk dilimleri; kenarları G = 1 -> tetikte sıcak yarık), tas_pul0-2 (ince kil pulları), damla (ayaktan düşen kil damlası).
# Çıkış: godot/data/fx_nendo_bunshin.bin
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d001_yardim import *
from v2_kit import basla, disa_aktar

ID = "nendo_bunshin"
basla(41)
rnd = random.Random(41)

# ---------------------------------------------------------------- 1) iki omuzlu kil kütlesi (yükseklik alanı, kapalı taban)
y = YapA()
NR, NA = 10, 28
hk = []
for i in range(NR + 1):
    u = i / NR
    h = []
    for j in range(NA):
        a = j / NA * math.tau
        x, yy = math.cos(a) * 0.62 * u, math.sin(a) * 0.48 * u
        z = 0.95 * math.exp(-((x - 0.24) ** 2 + yy ** 2) / 0.07) + 0.78 * math.exp(-((x + 0.26) ** 2 + (yy - 0.05) ** 2) / 0.06)
        z = max(z, 0.35 * (1 - u ** 2))
        z *= (1 - u ** 6)
        z += 0.03 * noise.noise(Vector((x * 4, yy * 4, 1.3)))
        sirt = 0.75 if z > 0.6 else 0.35
        h.append(y.nokta(Vector((x, yy, max(0.0, z))), 0.1 if z < 0.08 else 1.0, sirt, 0.0, (u, j / NA), 1.0 - z))
    hk.append(h)
for i in range(NR):
    for j in range(NA):
        k = (j + 1) % NA
        y.F.append((hk[i][j], hk[i + 1][j], hk[i + 1][k], hk[i][k]))
y.kur("kil_omuz")

# ---------------------------------------------------------------- 2) kabuk dilimleri: 1.8 m kil gövde kabuğu (altı dilim), kırık kenarlar
N = 6
for v in range(N):
    y = YapA()
    a0 = v / N * math.tau
    a1 = (v + 1) / N * math.tau
    na, nh = 6, 9
    dis, ic = [], []
    for i in range(nh + 1):
        u = i / nh
        z = 1.8 * u
        rr = (0.36 - 0.06 * u) * (math.sqrt(max(0.0, 1 - ((u - 0.75) / 0.25) ** 2)) if u > 0.75 else 1.0) + 0.02
        hd, hi = [], []
        for j in range(na + 1):
            w = j / na
            # kırık kenar: dilim kenarında açı titrer (komşu dilimle aynı titreşim: aynı tohum)
            tit = lambda aa, uu: 0.12 * noise.noise(Vector((math.cos(aa) * 2, math.sin(aa) * 2, uu * 5)))
            a = a0 + (a1 - a0) * w
            if j == 0:
                a += tit(a0, u)
            if j == na:
                a += tit(a1, u)
            kenar = 1.0 if (j == 0 or j == na or i == nh) else 0.3
            p = Vector((math.cos(a) * rr, math.sin(a) * rr, z))
            hd.append(y.nokta(p, 1.0, kenar, v / N, (w, u), 1.0 - u * 0.5))
            hi.append(y.nokta(p * Vector((0.86, 0.86, 1.0)) + Vector((0, 0, -0.02)), 0.12, kenar, v / N, (w, u), 1.0 - u * 0.5))
        dis.append(hd); ic.append(hi)
    for i in range(nh):
        for j in range(na):
            y.F.append((dis[i][j], dis[i][j + 1], dis[i + 1][j + 1], dis[i + 1][j]))
            y.F.append((ic[i][j], ic[i + 1][j], ic[i + 1][j + 1], ic[i][j + 1]))
    for i in range(nh):   # yan kırık kenarlar
        y.F.append((dis[i][0], dis[i + 1][0], ic[i + 1][0], ic[i][0]))
        y.F.append((dis[i][na], ic[i][na], ic[i + 1][na], dis[i + 1][na]))
    for j in range(na):
        y.F.append((dis[0][j], ic[0][j], ic[0][j + 1], dis[0][j + 1]))
        y.F.append((dis[nh][j], dis[nh][j + 1], ic[nh][j + 1], ic[nh][j]))
    y.kur("kabuk%d" % v)

# ---------------------------------------------------------------- 3) kil pulları ve damla
for v in range(3):
    d = Duz()
    s = [0.09, 0.12, 0.07][v]
    poly = [Vector((math.cos(a) * s * rnd.uniform(0.7, 1.1), math.sin(a) * s * rnd.uniform(0.6, 1.0))) for a in [k / 5 * math.tau for k in range(5)]]
    prizma(d, poly, 0.0, 0.025, pah=0.008, rfn=lambda p: 1.0, g_ana=0.6, g_pah=0.9, alt_kapak=True)
    d.kur("tas_pul%d" % v)
y = YapA()
m, n = 8, 6
hk = []
for i in range(1, n):
    th = math.pi * i / n
    rr = math.sin(th) * (0.06 + 0.03 * (i / n))
    z = 0.09 * math.cos(th) * (1.3 if i < n / 2 else 1.0)
    hk.append([y.nokta(Vector((math.cos(j / m * math.tau) * rr, math.sin(j / m * math.tau) * rr, z)), 1.0, 0.6, 0.0, (i / n, j / m), 1.0) for j in range(m)])
tp = y.nokta(Vector((0, 0, 0.16)), 1.0, 0.8, 0.0, (0, 0), 1.0)
bt = y.nokta(Vector((0, 0, -0.09)), 1.0, 0.3, 0.0, (1, 0), 1.0)
for j in range(m):
    k = (j + 1) % m
    y.F.append((tp, hk[0][j], hk[0][k]))
    for i in range(len(hk) - 1):
        y.F.append((hk[i][j], hk[i + 1][j], hk[i + 1][k], hk[i][k]))
    y.F.append((bt, hk[-1][k], hk[-1][j]))
y.kur("damla")

yol = disa_aktar(ID, seviye=1)
print("UCGEN", ucgen_say())

if "--onizle" in sys.argv:
    malzeme_ver({"kil": "K", "kabuk": "K", "tas_pul": "K", "damla": "K"})
    obs = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
    obs["kil_omuz"].location = (-1.6, 0, 0)
    for v in range(N):   # kabuk: açılmakta olan an
        o = obs["kabuk%d" % v]
        a = (v + 0.5) / N * math.tau
        o.rotation_euler = (math.sin(a) * -0.5, math.cos(a) * 0.5, 0)
        o.location = (math.cos(a) * 0.25 + 1.2, math.sin(a) * 0.25, 0.05)
    for v in range(3):
        obs["tas_pul%d" % v].location = (2.6 + v * 0.3, 0.6, 0.3 + v * 0.2)
    obs["damla"].location = (-1.6, -0.9, 0.3)
    sahne_ek(True, insan=(-0.3, 0))
    cam = render_ayar(1600, 900)
    isik_kur(False)
    for ad, loc, hd, persp in [("on", (0.5, 7.0, 1.6), (0.3, 0, 0.9), True), ("yan", (7.0, 0.3, 1.6), (0.3, 0, 0.9), True),
                                ("omuz", (0.3, -5.5, 2.0), (0.3, 0, 0.8), True), ("ust", (0.3, 0, 12), (0.3, 0, 0), False)]:
        kamera(cam, loc, hd, persp, olcek=6.0, lens=35.0)
        cek("BLENDER_%s_%s" % (ID, ad))
