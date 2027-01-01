# Enton: Kagutsuchi no Tsurugi v2 (Katon rehberi kart 44, palet B): keskin bir yüz, dumanlı (tırtıklı kara alevli) bir sırt taşıyan siyah kılıç.
# Eksen: +Y kılıcın ucu (Godot -Z), kılıç yatay savrulur: kesen yüz -X (Godot -X, savuruş yönü), sırt +X. Boy 1 (Godot'ta L ile ölçeklenir).
# Parçalar: bicak (mat siyah gövde, düz ağız, eğik uç), kenar (ağzın önünde çok ince mor çizgi), sirt (geriye kancalanan tırtıklı kara diller),
# kure (kabzada sıkışan kara alev), parca (sırttan kopan küçük dil), kesik (kesik boyunca kalan kara alev şeridi), diken0/1 (yere saplamada
# fışkıran kara alev dikenleri), kor (yerde kalan kara alev), yanik dokusu. Çıkış: godot/data/fx_enton_kagutsuchi_no_tsurugi.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

ID = "enton_kagutsuchi_no_tsurugi"
basla(44)


def gen(u):
    """bıçak genişliği: kabzada dar boyun, gövde geniş, uçta eğik sivrilme (ağız düz kalır, sırt aşağı iner)"""
    if u < 0.06:
        return 0.05 + 0.5 * u
    if u < 0.82:
        return 0.08 - 0.012 * (u - 0.06) / 0.76
    k = (u - 0.82) / 0.18
    return 0.068 * (1.0 - k ** 1.4) + 0.002


# ---------------------------------------------------------------- 1) bıçak: altıgen mercek kesit; ağız (-X) düz bir çizgi, sırt (+X) hafif dalgalı
b = Yap()
N = 22
hk = []
for i in range(N + 1):
    u = i / N
    y = u
    w = gen(u)
    th = 0.012 * (1.0 - 0.6 * u) + 0.002
    ax = -0.034                                  # ağız çizgisi sabit (düz kesici yüz)
    sx = ax + w * (1.0 + 0.06 * math.sin(u * 31.0))
    pts = [(ax, 0.0), (ax + w * 0.3, th), (ax + w * 0.75, th * 0.9), (sx, 0.0), (ax + w * 0.75, -th * 0.9), (ax + w * 0.3, -th)]
    ton = [0.55, 0.22, 0.12, 0.18, 0.12, 0.22]
    hk.append([b.nokta(Vector((px, y, pz)), u * 0.3, 0.2, t_, (u, j / 6)) for j, ((px, pz), t_) in enumerate(zip(pts, ton))])
for i in range(N):
    for j in range(6):
        b.F.append((hk[i][j], hk[i][(j + 1) % 6], hk[i + 1][(j + 1) % 6], hk[i + 1][j]))
uc = b.nokta(Vector((-0.034, 1.02, 0)), 0.3, 0.2, 0.3, (1, 0.5))
for j in range(6):
    b.F.append((hk[N][j], hk[N][(j + 1) % 6], uc))
kb = b.nokta(Vector((0.0, -0.02, 0)), 0.0, 0.2, 0.2, (0, 0.5))
for j in range(6):
    b.F.append((hk[0][(j + 1) % 6], hk[0][j], kb))
bo = b.kur("bicak")
# keskin yüz: ağız (-X) çizgisi, sırt ve uç yumuşatmada (ortak alt bölüm) yuvarlanmasın → kenar kırışığı
kesk = set()
for i in range(N):
    for j in (0, 3):
        kesk.add(frozenset((hk[i][j], hk[i + 1][j])))
for j in (0, 3):
    kesk.add(frozenset((hk[N][j], uc)))
cr = bo.data.attributes.new("crease_edge", 'FLOAT', 'EDGE')
for e in bo.data.edges:
    cr.data[e.index].value = 1.0 if frozenset(e.vertices) in kesk else 0.0

# ---------------------------------------------------------------- 2) kenar: ağzın hemen önünde, bıçak düzleminde çok ince mor çizgi
k = Yap()
M = 30
ust, alt = [], []
for i in range(M + 1):
    u = 0.05 + 0.97 * i / M
    gx = -0.034 - 0.006
    wd = 0.0035 * (1.0 - 0.5 * u) + 0.001
    ust.append(k.nokta(Vector((gx, u, wd)), 0.0, 0.5, 1.0, (u, 0)))
    alt.append(k.nokta(Vector((gx - 0.004, u, -wd)), 0.0, 0.5, 1.0, (u, 1)))
for i in range(M):
    k.F.append((ust[i], ust[i + 1], alt[i + 1], alt[i]))
k.kur("kenar")

# ---------------------------------------------------------------- 3) sırt: sırttan çıkıp geriye (kabzaya doğru) kancalanan tırtıklı kara diller
s = Yap()
u0 = 0.05
while u0 < 0.9:
    w = gen(u0)
    p0 = Vector((-0.034 + w * 0.9, u0, random.uniform(-0.006, 0.006)))
    yuk = random.choice((-1, 1)) * random.uniform(0.05, 0.7)       # dişler düzensiz üste / alta kalkar
    yon = Vector((1.0, random.uniform(0.1, 0.6), yuk)).normalized()
    boy = random.choice((0.05, 0.08, 0.12, 0.19)) * random.uniform(0.8, 1.2) * (1.2 - 0.7 * u0)
    kiv = random.uniform(1.4, 3.0)
    pts = []
    for q in range(7):
        t = q / 6
        d = (yon * (1 - t) + Vector((0.15, -1.0, -yuk * 0.6)) * (t * kiv)).normalized()   # ters kanca: uç geriye ve içe döner
        pts.append(p0 if q == 0 else pts[-1] + d * boy / 6)
    kal = random.uniform(0.016, 0.03) * (1.1 - 0.5 * u0) * (1.2 if boy > 0.11 else 0.9)
    s.ekle(tup(pts, lambda t, kal=kal: (kal * (1 - t) ** 0.8 + 0.002, kal * 0.5 * (1 - t) ** 0.8 + 0.001), m=4, bas=1.0, ton=random.uniform(0.22, 0.42), evre=random.random()))
    if boy > 0.11 and random.random() < 0.6:   # uzun dişin ortasından ikinci, ince kanca (çatal)
        o = pts[3]
        y2 = egri(o, (pts[4] - pts[3]).normalized() + Vector((0, 0, -yuk)), boy * 0.45, 1.5, n=6, evre=random.random())
        s.ekle(tup(y2, lambda t, kal=kal: (kal * 0.55 * (1 - t) + 0.0015, kal * 0.3 * (1 - t) + 0.001), m=5, bas=1.0, ton=0.25, kapa_bas=False))
    u0 += random.uniform(0.025, 0.085)
s.kur("sirt")

# ---------------------------------------------------------------- 4) küre: kabzada sıkışan kara alev (birim yarıçap, Godot'ta ölçeklenir)
kutle("kure", 1.0, -1.1, 0.95, 0.3, loblar=5, kivrim=7, lob_guc=0.3, kiv_guc=0.08, gurultu=0.14, basik=0.7, evre=0.4, m=16, n=12).kur("kure")

# ---------------------------------------------------------------- 5) sırttan kopan küçük kara dil (yukarı)
yol = egri(Vector((0, 0, 0)), Vector((0.2, 0.1, 1.0)).normalized(), 0.35, 0.6, n=7, dalga=0.4, evre=0.3)
tup(yol, lambda t: (0.07 * (1 - t) ** 0.8 + 0.004, 0.035 * (1 - t) ** 0.8 + 0.003), m=6, bas=1.0, ton=0.3).kur("parca")

# ---------------------------------------------------------------- 6) kesik: boy 1 (+Y) şerit boyunca dik, tırtıklı kara diller + alçak taban (havadaki kesik izi)
random.seed(4401)
ks = Yap()
taban = [Vector((0.02 * math.sin(i * 1.7), i / 10, 0.0)) for i in range(11)]
ks.ekle(tup(taban, lambda t: (0.05, 0.03), m=5, bas=1.0, ton=0.3, kapa_bas=True))
for i in range(9):
    u0 = 0.05 + 0.9 * i / 8 + random.uniform(-0.03, 0.03)
    p0 = Vector((random.uniform(-0.02, 0.02), u0, 0.01))
    yuk = Vector((random.uniform(-0.25, 0.25), -0.35, 1.0)).normalized()
    boy = random.uniform(0.22, 0.42)
    pts = []
    for q in range(7):
        t = q / 6
        d = (yuk * (1 - t) + Vector((0, -0.8, 0.2)) * t * 1.4).normalized()
        pts.append(p0 if q == 0 else pts[-1] + d * boy / 6)
    kal = random.uniform(0.04, 0.06)
    ks.ekle(tup(pts, lambda t, kal=kal: (kal * (1 - t) ** 0.8 + 0.003, kal * 0.45 * (1 - t) + 0.002), m=4, bas=1.0, ton=random.uniform(0.2, 0.35), evre=random.random()))
ks.kur("kesik")

# ---------------------------------------------------------------- 7) diken: yerden fışkıran kara alev dikeni (boy 1, +Z), gövdeden geriye kancalı yan dişler
for v in range(2):
    random.seed(4410 + v)
    dk = Yap()
    pts = [Vector((0.06 * math.sin(i * 0.9 + v) * i / 10, 0.04 * math.cos(i * 1.3) * i / 10, i / 10)) for i in range(11)]
    dk.ekle(tup(pts, lambda t: (0.11 * (1 - t) ** 1.1 + 0.004, 0.08 * (1 - t) ** 1.1 + 0.003), m=6, bas=1.0, ton=0.32, evre=0.2 + v * 0.4))
    for q in range(3 + v):
        o = pts[2 + q * 2]
        a = random.uniform(0, math.tau)
        yan = Vector((math.cos(a), math.sin(a), 0.5)).normalized()
        y2 = []
        bo = random.uniform(0.16, 0.26)
        for r in range(6):
            t = r / 5
            d = (yan * (1 - t) + Vector((0, 0, -1.0)) * t * 1.3).normalized()   # kanca aşağı döner
            y2.append(o if r == 0 else y2[-1] + d * bo / 5)
        dk.ekle(tup(y2, lambda t: (0.035 * (1 - t) + 0.002, 0.025 * (1 - t) + 0.002), m=5, bas=1.0, ton=0.25, kapa_bas=False))
    dk.kur("diken%d" % v)

# ---------------------------------------------------------------- 8) kor: yerde kalan küçük kara alev öbeği (boy ~0.6)
random.seed(4420)
kr = Yap()
for q in range(4):
    a = q / 4 * math.tau + random.uniform(-0.3, 0.3)
    p0 = Vector((math.cos(a) * 0.08, math.sin(a) * 0.08, 0))
    yol = egri(p0, Vector((math.cos(a) * 0.3, math.sin(a) * 0.3, 1.0)).normalized(), random.uniform(0.35, 0.6), 0.0, n=7, dalga=0.5, evre=random.random())
    kr.ekle(tup(yol, lambda t: (0.07 * (1 - t) ** 0.8 + 0.003, 0.05 * (1 - t) ** 0.8 + 0.003), m=6, bas=1.0, ton=0.3))
kr.kur("kor")

# ---------------------------------------------------------------- yanık dokusu: kara-mor kavruk leke, kenarı kesik
S = 256
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        sinir = 0.7 + 0.18 * noise.noise(Vector((math.cos(a) * 1.8, math.sin(a) * 1.8, 2.3))) + 0.08 * math.sin(a * 9)
        n2 = noise.noise(Vector((x * 6, z * 6, 0.7)))
        i = (yy * S + xx) * 4
        if r < sinir + 0.05 * n2:
            kk = r / sinir
            ton = 0.02 if kk < 0.6 + 0.15 * n2 else 0.07
            px[i:i + 4] = [ton * 1.1, ton * 0.7, ton * 1.4, 0.95 if kk < 0.85 else 0.75]
        elif r < sinir + 0.14 and n2 > 0.15:
            px[i:i + 4] = [0.1, 0.06, 0.13, 0.5]
disa_aktar(ID, {"yanik": (S, px)})
if "--onizle" in sys.argv:
    for ob in bpy.context.scene.objects:   # bıçak takımını önizlemede 3 kat büyüt (yanyana okunsun)
        if ob.name in ("bicak", "kenar", "sirt"):
            ob.scale = (3, 3, 3)
    bpy.data.objects["kure"].scale = (0.35, 0.35, 0.35)
    onizle(ID, "B", yerlesim={"kure": (-1.0, 1.0, 0), "parca": (-1.5, 2.5, 0), "kesik": (2.0, 0, 0), "diken0": (3.5, 0.5, 0), "diken1": (4.5, 0.5, 0), "kor": (3.5, 2.2, 0)},
           acilar=[("ust", (1.5, 1.5, 12), (1.5, 1.5, 0), 7.0), ("capraz", (-3, -3, 2.5), (1.5, 1.5, 0.3), 6.0)])
