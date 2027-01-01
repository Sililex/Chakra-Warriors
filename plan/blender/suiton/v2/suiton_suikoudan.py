# Suiton: Suikōdan v2 (Suiton rehberi kart 001): tek avcı — kama burun, yüksek sırt yüzgeci, kesintisiz omurga.
# Parçalar (ayrı kökler): govde (gövde + yüzgeçler, kuyruk yatay S çizer: oyunda tepe gölgelendiricisi), cene (alt çene, menteşe
# başlangıçta), koyu (ağız içi + gözler), iz (yanlardan ve kuyruktan geriye açılan köpük kenarlı dümen suyu), solungac (temas: yana boşalan su),
# tac (temas tacı), islak dokusu (toprakta kısa ıslak leke). Eksen: Blender +Y = önü (Godot -Z), +Z yukarı.
# Çalıştır: blender -b -t 3 --python suiton_suikoudan.py -- --onizle   → godot/data/fx_suiton_suikoudan.bin
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import basla, disa_aktar
from s001_yardim import *
import bpy
from mathutils import Vector, Matrix, noise

basla(11)
BURUN, KOK_Y = 1.75, -1.25          # gövde: burun ucu → kuyruk sapı (Blender Y)
UZ = BURUN - KOK_Y
MENTESE = Vector((0.0, 0.98, -0.20))  # alt çene menteşesi (Blender); Godot: (0, -0.20, -0.98)


def bolum(y):
    return (BURUN - y) / UZ


def kesit(u):
    """gövde kesiti: genişlik, yükseklik, merkez yüksekliği. Önde basık kama burun, ortada en kalın, kuyruk sapında ince."""
    if u < 0.33:
        r = 0.5 * (u / 0.33) ** 0.62
    else:
        r = 0.5 * (1.0 - 0.8 * ((u - 0.33) / 0.67) ** 1.45)
    on = max(0.0, 1.0 - u / 0.26)
    wx = r * (1.0 + 0.3 * on)
    hz = r * (1.08 - 0.5 * on)
    zc = 0.07 * on - 0.03 * max(0.0, 1 - abs(u - 0.45) / 0.3)
    return wx, hz, zc


# ---------------------------------------------------------------- gövde (omurga boyunca kesitler)
halkalar = []
N, M = 26, 16
for i in range(N + 1):
    u = (i / N) ** 1.15
    y = BURUN - u * UZ
    wx, hz, zc = kesit(u)
    hk = []
    for j in range(M):
        a = j / M * math.tau
        ca, sa = math.cos(a), math.sin(a)
        p = 2.4
        x = wx * math.copysign(abs(ca) ** (2 / p), ca)
        z = hz * math.copysign(abs(sa) ** (2 / p), sa)
        if sa < 0:   # karın: düz; ağız bölgesinde alt yüz içeri (çene yuvası)
            z *= 0.88
            if 0.05 < u < 0.27:
                k = math.sin((u - 0.05) / 0.22 * math.pi)
                z *= 1.0 - 0.42 * k * (abs(sa) ** 1.5)
        if sa > 0 and 0.3 < u < 0.62:   # sırt sırtı (yüzgecin altı hafif kabarık)
            z += 0.05 * math.sin((u - 0.3) / 0.32 * math.pi) * sa ** 6
        hk.append(Vector((x, y, z + zc)))
    halkalar.append(hk)
random.seed(3)


def g_kanal(i, j, p):
    u = bolum(p.y)
    g = 0.75 if u < 0.035 else 0.0           # burun ucu kırılır
    return (u, g, 0.3, 0.12 + 0.88 * u)


govde = halkali(halkalar, g_kanal)


def yuzgec(on, arka, uc, kivir=(0, 0, 0), kal=0.06, uc_kopuk=0.7, yan=None, n=8, m=10, ton=0.5):
    def kanal(u, v, p, on=on):
        ub = max(0.0, min(1.0, bolum(p.y)))
        g = uc_kopuk if (u > 0.7 and v < 0.3) else 0.0      # uçta ön kenar köpüğü
        a = 0.12 + 0.88 * ub - 0.85 * (v ** 3) * (u ** 1.5)  # arka kenar ucu kesik / yırtık
        return (ub, g, ton, max(0.0, a))
    return yaprak(on, arka, uc, kal=kal, n=n, m=m, kivir=Vector(kivir), kanal=kanal, yan=yan)


# sırt yüzgeci: yüksek, geriye süpürülmüş, ucu hafif geriye kıvrık
govde.ekle(yuzgec((0, 0.62, 0.42), (0, -0.05, 0.34), (0, -0.42, 1.38), kivir=(0, -0.12, -0.02), kal=0.09, yan=(1, 0, 0), n=9, m=12))
# ikinci sırt (küçük)
govde.ekle(yuzgec((0, -0.72, 0.17), (0, -0.98, 0.13), (0, -1.12, 0.42), kal=0.04, yan=(1, 0, 0), n=5, m=8))
# göğüs yüzgeçleri: aşağı ve geriye
for s in (1, -1):
    govde.ekle(yuzgec((0.36 * s, 0.62, -0.22), (0.30 * s, 0.18, -0.24), (1.15 * s, -0.25, -0.62), kivir=(0.0, -0.1, 0.1), kal=0.07, n=8, m=10))
    govde.ekle(yuzgec((0.16 * s, -0.48, -0.26), (0.12 * s, -0.75, -0.22), (0.34 * s, -0.92, -0.48), kal=0.035, n=5, m=8))   # karın
# anal
govde.ekle(yuzgec((0, -0.86, -0.17), (0, -1.06, -0.13), (0, -1.16, -0.38), kal=0.03, yan=(1, 0, 0), n=5, m=8))
# kuyruk: üst lop uzun (heteroserkal), alt lop kısa; kesintisiz sapa bağlanır
govde.ekle(yuzgec((0, -1.12, 0.10), (0, -1.38, 0.02), (0, -2.15, 1.02), kivir=(0, -0.15, 0.0), kal=0.07, yan=(1, 0, 0), n=9, m=10, uc_kopuk=0.75))
govde.ekle(yuzgec((0, -1.18, -0.06), (0, -1.36, 0.0), (0, -1.82, -0.62), kivir=(0, -0.05, 0), kal=0.06, yan=(1, 0, 0), n=7, m=10, uc_kopuk=0.75))
# üst dişler: çene yuvasının ön kenarında sivri sıra (köpük beyazı)
for k in range(13):
    a = (k / 12 - 0.5) * 2.4
    u = 0.07 + 0.16 * abs(math.sin(a / 2.4 * math.pi / 2)) ** 1.4
    y = BURUN - u * UZ
    wx, hz, zc = kesit(u)
    x = math.sin(a) * wx * 0.78
    z0 = zc - hz * 0.88 * (1 - 0.42 * math.sin((u - 0.05) / 0.22 * math.pi)) + 0.02
    d = Y2()
    b0 = d.n((x - 0.035, y + 0.02, z0), u, 1.0, 0.9, 1.0, (0, 0)); b1 = d.n((x + 0.035, y + 0.02, z0), u, 1.0, 0.9, 1.0, (1, 0))
    b2 = d.n((x, y - 0.03, z0), u, 1.0, 0.9, 1.0, (0.5, 1)); t_ = d.n((x * 0.95, y + 0.01, z0 - 0.11), u, 1.0, 0.9, 1.0, (0.5, 0.5))
    d.F += [(b0, b1, t_), (b1, b2, t_), (b2, b0, t_), (b0, b2, b1)]
    govde.ekle(d)
govde.kur("govde")

# ---------------------------------------------------------------- alt çene (menteşe başlangıçta; kapalıyken yuvaya oturur)
cn = []
for i in range(9):
    u = i / 8                       # 0 menteşe → 1 çene ucu
    y = u * 0.44
    w = 0.33 * (1 - 0.45 * u ** 1.6)
    h = 0.085 * (1 - 0.4 * u)
    hk = []
    for j in range(12):
        a = j / 12 * math.tau
        x = math.cos(a) * w
        z = math.sin(a) * h - 0.03 * u + (0.02 if math.sin(a) > 0 else 0)
        hk.append(Vector((x, y, z)))
    cn.append(hk)
cene = halkali(cn, lambda i, j, p: (0.05, 0.75 if (i == 8) else 0.0, 0.4, 0.1 + 0.05 * i / 8))
for k in range(9):   # alt dişler
    a = (k / 8 - 0.5) * 2.2
    x = math.sin(a) * 0.2
    y = 0.4 - 0.3 * abs(k / 8 - 0.5) ** 1.3
    d = Y2()
    b0 = d.n((x - 0.03, y, 0.06), 0.05, 1.0, 0.9, 1.0, (0, 0)); b1 = d.n((x + 0.03, y, 0.06), 0.05, 1.0, 0.9, 1.0, (1, 0))
    b2 = d.n((x, y - 0.04, 0.06), 0.05, 1.0, 0.9, 1.0, (0.5, 1)); t_ = d.n((x, y, 0.16), 0.05, 1.0, 0.9, 1.0, (0.5, 0.5))
    d.F += [(b0, b1, t_), (b1, b2, t_), (b2, b0, t_), (b0, b2, b1)]
    cene.ekle(d)
cene.kur("cene")

# ---------------------------------------------------------------- koyu: ağız içi (çene açılınca görünen) + gözler
ko = Y2()
ag = []
for i in range(7):
    u = i / 6
    y = MENTESE.y + 0.02 + u * 0.55
    w = 0.27 * (1 - 0.5 * u ** 1.5)
    hk = [Vector((math.cos(j / 10 * math.tau) * w, y, MENTESE.z + 0.06 + math.sin(j / 10 * math.tau) * 0.07)) for j in range(10)]
    ag.append(hk)
ko.ekle(halkali(ag, lambda i, j, p: (0.05, 0.0, 0.2, 0.1)))
for s in (1, -1):
    gp = []
    for i in range(5):
        u = i / 4
        hk = [Vector((s * (0.255 + 0.03 * math.sin(u * math.pi)), 1.32 - 0.12 * u, 0.13 + math.sin(j / 8 * math.tau) * 0.035 * math.sin(u * math.pi) + 0.0 * j))
              for j in range(8)]
        gp.append([Vector((h.x + s * 0.02 * math.cos(j / 8 * math.tau) * math.sin(u * math.pi), h.y, h.z)) for j, h in enumerate(hk)])
    ko.ekle(halkali(gp, lambda i, j, p: (0.05, 0.0, 0.2, 0.1)))
ko.kur("koyu")

# ---------------------------------------------------------------- iz: kuyruğun bıraktığı tek köpük hilali (oyunda dünyada kalır, gerçek yolu izler;
# gövdeye bağlı uzun şerit kuyruğu sallanıp virajı keserdi). Merkez kuyrukta, iki kol geriye ve yana açılır; kolların ucu önce çözülür.
iz = Y2()
for s_ in (1, -1):
    yol = cr([(0.0, 0.0, 0.0), (0.32 * s_, -0.35, -0.03), (0.62 * s_, -0.85, -0.08), (0.82 * s_, -1.35, -0.14)], 9)
    iz.ekle(serit_tup(yol, lambda u: (0.2 * (1 - u) ** 0.7 + 0.04, 0.07 * (1 - u) + 0.02), m=8,
                      kanal=lambda u, j, p: (u, 0.85 if (j in (0, 1, 7)) else 0.15, 0.6, 0.95 - 0.85 * u)))
iz.kur("iz")

# ---------------------------------------------------------------- solungaç boşalması (sağ taraf; sol için X aynası Godot'ta)
yol = cr([(0, 0, 0), (0.35, -0.05, 0.02), (0.75, -0.25, -0.12), (1.05, -0.55, -0.45)], 10)
serit_tup(yol, lambda u: (0.13 * (1 - u) ** 0.5 + 0.03, 0.09 * (1 - u) ** 0.5 + 0.02), m=9,
          kanal=lambda u, j, p: (u, 0.8 if u > 0.75 else 0.1, 0.5, 1.0 - 0.75 * u)).kur("solungac")

# ---------------------------------------------------------------- temas tacı: taban halkası + dışa / yukarı kıvrılan 11 dil (eksen +Z)
random.seed(21)
tc = Y2()
for k in range(11):
    a = k / 11 * math.tau + random.uniform(-0.15, 0.15)
    boy = random.uniform(0.8, 1.35)
    d = Vector((math.cos(a), math.sin(a), 0))
    yan = Vector((-math.sin(a), math.cos(a), 0))
    on = d * 0.55 + yan * 0.16
    ar = d * 0.55 - yan * 0.16
    uc = d * (0.95 + 0.25 * boy) + Vector((0, 0, boy))
    tc.ekle(yaprak(on, ar, uc, kal=0.07, n=6, m=6, kivir=d * 0.35 - Vector((0, 0, 0.12)),
                   kanal=lambda u, v, p: (u, 0.85 if u > 0.72 else 0.1 * u, 0.5, 1.0 - 0.8 * u)))
cem = [[Vector((math.cos(i / 18 * math.tau) * (0.62 + 0.11 * math.cos(j / 8 * math.tau)), math.sin(i / 18 * math.tau) * (0.62 + 0.11 * math.cos(j / 8 * math.tau)),
                0.1 + 0.11 * math.sin(j / 8 * math.tau))) for j in range(8)] for i in range(19)]
tc.ekle(halkali(cem, lambda i, j, p: (0.1, 0.65 if j in (1, 2) else 0.0, 0.4, 0.95), kapa_on=False, kapa_arka=False))
tc.kur("tac")

# ---------------------------------------------------------------- ıslak leke dokusu (toprakta koyulaşan kısa leke; kenar kesik, 3 ton)
S = 128
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        sinir = 0.7 + 0.15 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 4.2))) + 0.06 * math.sin(a * 6)
        n2 = noise.noise(Vector((x * 6, z * 6, 2.3)))
        i = (yy * S + xx) * 4
        if r < sinir + 0.05 * n2:
            k = r / sinir
            px[i:i + 4] = [0.05, 0.075, 0.1, 0.62 if k < 0.6 + 0.15 * n2 else 0.42]
        elif r < sinir + 0.14 and n2 > 0.15:
            px[i:i + 4] = [0.06, 0.08, 0.1, 0.35]
disa_aktar("suiton_suikoudan", {"islak": (S, px)})

# ================================================================ önizleme (rehberin ilk set düzeni)
if "--onizle" in sys.argv:
    sc = bpy.context.scene
    ob = {o.name: o for o in sc.objects}
    taban = {k: [v.co.copy() for v in ob[k].data.vertices] for k in ("govde", "iz", "solungac", "tac", "cene", "koyu")}
    H = Vector((0, 0, 1.45))
    for k in ("govde", "koyu"):
        ob[k].location = H
    ob["iz"].location = H + Vector((0, -1.6, 0.05))
    ob["cene"].location = H + MENTESE
    sol = ob["solungac"].copy(); sol.data = ob["solungac"].data.copy(); sc.collection.objects.link(sol); sol.name = "solungac_sol"
    taban["solungac_sol"] = taban["solungac"]
    ob["solungac_sol"] = sol

    def salla(t_yuz, gen, buk, katla=0.0):
        """oyundaki gölgelendiricinin aynısı: baş sabit, kuyruk yatay S (faz geriye yürür) + viraj bükümü + temas katlanması"""
        for k in ("govde",):
            me = ob[k].data
            for v, b in zip(me.vertices, taban[k]):
                s = max((-b.y) - (-0.75), 0.0)      # Godot z = -y; z0 = -0.75
                w = s / 2.8
                dx = gen * w * w * math.sin(t_yuz - s * 2.0) + buk * s * s + katla * w ** 3 * 1.2
                dz = katla * w * w * 0.5
                v.co = Vector((b.x + dx, b.y, b.z + dz))
            me.update()

    def poz(t):
        sonum_hepsi(0.0)
        ob["tac"].location = (9.0, 3.0, 0.0)
        ob["tac"].scale = (1.6, 1.6, 1.6)
        ob["solungac"].location = H + Vector((0.42, 0.42, -0.02)); ob["solungac_sol"].location = H + Vector((-0.42, 0.42, -0.02))
        ob["solungac_sol"].scale = (-1, 1, 1)
        ob["cene"].rotation_euler = (math.radians(-28), 0, 0)
        for k in ("govde", "iz", "koyu", "cene"):
            ob[k].hide_render = False
        if t is None:
            salla(0.8, 0.22, 0.0)
            return
        ob["tac"].hide_render = True
        if t < 0.8:   # yüzüş: kuyruk S (oyundaki faz hızı 9 rad/sn), 0.35 sn'den sonra sola dönüş bükümü
            ob["solungac"].hide_render = ob["solungac_sol"].hide_render = True
            buk = 0.0 if t < 0.35 else -0.09 * min(1.0, (t - 0.35) / 0.2)
            salla(t * 9.0, 0.22, buk)
            ob["cene"].rotation_euler = (math.radians(-28 + 6 * math.sin(t * 7)), 0, 0)
        else:         # temas (t=1.0 an): çene kapanır, solungaçtan su, kuyruk katlanır, burundan çözülür; taç ön yüzde
            tt = t - 1.0
            u = max(0.0, min(1.0, tt / 0.06))
            ob["cene"].rotation_euler = (math.radians(-28 * (1 - u)), 0, 0)
            salla(9.0, 0.22 * (1 - u), 0.0, katla=0.6 * max(0.0, min(1.0, (tt - 0.04) / 0.12)))
            ob["solungac"].hide_render = ob["solungac_sol"].hide_render = tt < 0.0
            js = max(0.05, min(1.0, (tt + 0.01) / 0.08))
            ob["solungac"].scale = (js, js, js); ob["solungac_sol"].scale = (-js, js, js)
            so = max(0.0, (tt - 0.05) / 0.4)
            for k in ("govde", "koyu", "cene", "iz"):
                sonum_ayarla(ob[k], min(1.0, so))
            sonum_ayarla(ob["solungac"], max(0.0, (tt - 0.15) / 0.3)); sonum_ayarla(ob["solungac_sol"], max(0.0, (tt - 0.15) / 0.3))
            ob["tac"].hide_render = tt < 0.0
            ob["tac"].location = H + Vector((0, 1.9, -0.2))
            ob["tac"].rotation_euler = (math.radians(-90), 0, 0)
            ts = 0.25 + 0.95 * min(1.0, max(0.0, (tt - 0.0) / 0.16)) ** 0.6
            ob["tac"].scale = (ts * 1.3, ts * 1.3, ts * 1.3)
            sonum_ayarla(ob["tac"], max(0.0, (tt - 0.22) / 0.48))

    def sonum_hepsi(v):
        for o in sc.objects:
            if o.type == 'MESH' and o.data.materials:
                sonum_ayarla(o, v)

    renk = {"govde": "D", "cene": "D", "koyu": "Dk", "iz": "D", "solungac": "D", "solungac_sol": "D", "tac": "D"}
    acilar = [("on", (0.6, 8.0, 1.9), (0, 0, 1.35), 40, None), ("yan", (8.5, 0.2, 1.8), (0, -0.4, 1.4), 40, None),
              ("omuz", (0.75, -9.0, 2.15), (0, 1.5, 1.35), 35, None), ("tepe", (0, -0.6, 14), (0, -0.6, 0), None, 8.5)]

    def poz2(t):
        poz(t)

    onizle_tam("suiton_suikoudan", renk, acilar, poz=poz2,
               seridler=[("yuzus", 0.0, ((7.5, -1.5, 5.5), (0, -0.6, 1.3), 40, None)),
                         ("temas", 0.98, ((6.5, 3.5, 2.6), (0, 0.6, 1.3), 40, None))],
               olcek=[(0, -6.5, 0), (0, 5.2, 0)])
