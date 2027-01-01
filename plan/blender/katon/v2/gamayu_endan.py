# Katon: Gamayu Endan v2 (Katon rehberi kart 50, palet Y): geniş, ağır ve yapışkan tek yağ nehri.
# Eksen: +Y akış yönü (Godot -Z), +Z yukarı. Nehir parçaları boy 1 (Godot'ta 30 m ile TEK ölçekle büyütülür; kısalırken doku sıkışmaz,
# uç gölgelendiricide kırpılır). Köşe rengi: nehir_alt'ta R = akış boyunca konum (0 kaynak, 1 uç), G = yanal konum, B = ton;
# nehir_ust'te R = dilin kökten ucu (yırtılma), G = akış boyunca konum (tutuşma cephesi), B = ton.
#   yag      : kurbağanın ağzından yere inen kalın, yapışkan yağ akışı (ağız 0,0,0 → iniş 0,1,-1; Godot'ta ölçeklenir)
#   gol      : inişte yayılan yağ gölü (yarıçap 1)
#   nehir_alt: koyu kehribar alt kat (araziye yaslanır; kaynakta dar, uca doğru genişleyen loblu kenar)
#   nehir_ust: akıntı boyunca ince sarı yarıklar + yarıklardan kalkan alev dilleri
#   kol      : engelde yağın iki kola ayrılıp kıvrılması (boy 1)
#   ada0/ada1: etkin bölgede kalan küçük yanma adaları
#   agiz_alev: kullanıcının üflediği, kesişim noktasına giden alev akışı (boy 1)
#   iz dokusu: yanmış yağ lekesi
# Çıkış: godot/data/fx_gamayu_endan.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

ID = "gamayu_endan"
basla(50)


def gen(u):
    """nehrin yarı genişliği (boy 1 biriminde): kaynakta dar, ağır gövde, uçta loblu"""
    return 0.035 + 0.13 * u ** 0.7


# ---------------------------------------------------------------- 1) yağ akışı: kalın, yapışkan (kalınlığı damla damla değişir)
pts = [Vector((0.02 * math.sin(i * 1.1), i / 13, -(i / 13) ** 1.8)) for i in range(14)]
tup(pts, lambda u: (0.07 * (1 + 0.3 * math.sin(u * 17)) * (1 - 0.3 * u) + 0.02, 0.06 * (1 + 0.3 * math.sin(u * 17)) * (1 - 0.3 * u) + 0.02), m=8, ton=0.45, evre=0.2).kur("yag")
o = bpy.data.objects["yag"].data
ca = o.color_attributes["Col"]
for i in range(len(o.vertices)):   # yağ yırtılmasın: R küçük
    r, g, b, a = ca.data[i].color
    ca.data[i].color = (0.05, g, b, a)

# ---------------------------------------------------------------- 2) yağ gölü: loblu, kenarı kalın (yapışkan), ortası parlak yarıklı
gl = Yap()
HN, AN = 4, 28
hk = []
for i in range(HN + 1):
    r = 0.15 + 0.85 * i / HN
    hk.append([gl.nokta(Vector((math.cos(j / AN * math.tau) * r * (1 + 0.15 * math.sin(j * 1.3) * r), math.sin(j / AN * math.tau) * r * (1 + 0.15 * math.sin(j * 1.3) * r),
                               0.03 * (1 - r) + (0.02 if i == HN - 1 else 0.0))), r * 0.25, j / AN, 0.45 - 0.2 * r, (r, j / AN)) for j in range(AN)])
c0 = gl.nokta(Vector((0, 0, 0.035)), 0.0, 0.5, 0.5, (0, 0.5))
for j in range(AN):
    gl.F.append((c0, hk[0][j], hk[0][(j + 1) % AN]))
for i in range(HN):
    for j in range(AN):
        k = (j + 1) % AN
        gl.F.append((hk[i][j], hk[i + 1][j], hk[i + 1][k], hk[i][k]))
gl.kur("gol")

# ---------------------------------------------------------------- 3) nehir alt katı: ızgara (boy 34 sıra × 9 sütun), loblu kenar, hafif kabarık orta
na = Yap()
SN, KN = 34, 9
hk = []
for i in range(SN + 1):
    u = i / SN
    w = gen(u)
    sat = []
    for j in range(KN + 1):
        s = (j / KN - 0.5) * 2
        lob = 1.0 + 0.12 * math.sin(u * 40 + s * 2) * abs(s) ** 3
        x = s * w * lob + 0.012 * math.sin(u * 9)
        z = 0.004 * (1 - s * s) + 0.0015
        sat.append(na.nokta(Vector((x, u, z)), u, j / KN, 0.32 + 0.1 * (1 - abs(s)), (u, j / KN)))
    hk.append(sat)
for i in range(SN):
    for j in range(KN):
        na.F.append((hk[i][j], hk[i][j + 1], hk[i + 1][j + 1], hk[i + 1][j]))
na.kur("nehir_alt")

# ---------------------------------------------------------------- 4) üst kat: akıntı boyunca 5 dalgalı sarı yarık (kısa parçalar) + yarıklardan kalkan diller
nu = Yap()
for c in range(5):
    s0 = (c / 4 - 0.5) * 1.3
    ev = random.random()
    pts = [Vector((s0 * gen(u) * 0.85 + 0.02 * math.sin(u * 23 + ev * 6) * (0.4 + u), u, 0.0075)) for u in [0.02 + q / 39 * 0.97 for q in range(40)]]
    nu.ekle(tup(pts, lambda t: (0.0015, 0.004 + 0.004 * t), m=3, ton=0.95, evre=ev, kapa_bas=False))
for i in range(44):
    u0 = random.uniform(0.03, 0.98)
    c = random.randint(0, 4)
    s0 = (c / 4 - 0.5) * 1.3
    p0 = Vector((s0 * gen(u0) * 0.85 + random.uniform(-0.01, 0.01), u0, 0.006))
    boy = random.uniform(0.03, 0.065) * (0.6 + 0.6 * u0)
    yol = egri(p0, Vector((random.uniform(-0.2, 0.2), 0.35, 1.0)).normalized(), boy, 0.8, n=6, dalga=0.4, evre=random.random())
    kal = boy * 0.28
    nu.ekle(tup(yol, lambda t, kal=kal: (kal * (1 - t) ** 0.8 + 0.0008, kal * 0.7 * (1 - t) ** 0.8 + 0.0008), m=5, ton=random.uniform(0.5, 0.75), evre=u0))
nu.kur("nehir_ust")

# ---------------------------------------------------------------- 5) engelde iki kol: yağ ikiye ayrılıp yanlara kıvrılır (boy 1, kök 0)
kl = Yap()
for s in (-1, 1):
    pts = []
    for i in range(10):
        u = i / 9
        a = u * 1.6
        pts.append(Vector((s * 0.55 * math.sin(a) * (0.6 + 0.4 * u), 0.35 * math.sin(a * 0.9) - 0.25 * u ** 2, 0.03 * (1 - u))))
    kl.ekle(tup(pts, lambda u: (0.04 * (1 - u) + 0.005, 0.2 * (1 - u) ** 0.7 + 0.02), m=6, ton=0.35, evre=0.5, kapa_bas=True))
kl.kur("kol")

# ---------------------------------------------------------------- 6) yanma adaları: yağ lekesi + kalkan diller
for vv in range(2):
    random.seed(5030 + vv)
    ad = Yap()
    for q in range(3 + vv):
        a = q / (3 + vv) * math.tau + random.uniform(-0.4, 0.4)
        p0 = Vector((math.cos(a) * 0.2, math.sin(a) * 0.2, 0))
        yol = egri(p0, Vector((math.cos(a) * 0.35, math.sin(a) * 0.35, 1.0)).normalized(), random.uniform(0.5, 0.95), 0.0, n=7, dalga=0.5, evre=random.random())
        ad.ekle(tup(yol, lambda u: (0.14 * (1 - u) ** 0.8 + 0.005, 0.1 * (1 - u) ** 0.8 + 0.005), m=6, ton=random.uniform(0.5, 0.7)))
    lek = [Vector((math.cos(j / 14 * math.tau) * 0.42 * (1 + 0.2 * math.sin(j * 2.3)), math.sin(j / 14 * math.tau) * 0.42 * (1 + 0.2 * math.sin(j * 2.3)), 0.02)) for j in range(16)]
    ad.ekle(tup(lek, lambda u: (0.02, 0.12), m=4, ton=0.3))
    ad.kur("ada%d" % vv)

# ---------------------------------------------------------------- 7) kullanıcının alev akışı: ağızdan kesişim noktasına (boy 1), uca doğru genişler
yol = [Vector((0.02 * math.sin(i * 0.8), i / 11, 0.015 * math.cos(i))) for i in range(12)]
aa = tup(yol, lambda u: (0.04 + 0.12 * u, 0.035 + 0.1 * u), m=8, ton=0.85, evre=0.3, dondur=2.0)
for k in range(5):
    p0 = yol[3 + k]
    y2 = egri(p0, Vector((random.uniform(-0.4, 0.4), 0.6, random.uniform(0.2, 0.6))).normalized(), random.uniform(0.15, 0.3), 1.5, n=6, evre=random.random())
    aa.ekle(tup(y2, lambda u: (0.04 * (1 - u) + 0.004, 0.03 * (1 - u) + 0.004), m=5, ton=0.6, kapa_bas=False))
aa.kur("agiz_alev")

# ---------------------------------------------------------------- iz: yanmış yağ lekesi (koyu, kenarda kehribar halka)
S = 256
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        sinir = 0.72 + 0.17 * noise.noise(Vector((math.cos(a) * 1.9, math.sin(a) * 1.9, 6.6))) + 0.07 * math.sin(a * 5)
        n2 = noise.noise(Vector((x * 4, z * 4, 1.1)))
        i = (yy * S + xx) * 4
        if r < sinir:
            kk = r / sinir
            if kk > 0.88:
                px[i:i + 4] = [0.33, 0.17, 0.07, 0.75]          # kenarda kalan kehribar yağ halkası
            else:
                ton = 0.05 if n2 > -0.1 else 0.09
                px[i:i + 4] = [ton * 1.2, ton * 0.85, ton * 0.6, 0.9]
disa_aktar(ID, {"iz": (S, px)})
if "--onizle" in sys.argv:
    for ad in ("nehir_alt", "nehir_ust"):
        bpy.data.objects[ad].scale = (8, 8, 8)
    bpy.data.objects["gol"].location = (-3.0, 1.5, 0)
    onizle(ID, "Y", yerlesim={"yag": (-3.0, 4.0, 1.0), "kol": (3.0, 2.0, 0), "ada0": (3.0, 5.0, 0), "ada1": (4.0, 6.0, 0), "agiz_alev": (-4.5, 6.0, 0.5)},
           renkler={"nehir_ust": "F", "ada0": "F", "ada1": "F", "agiz_alev": "F"},
           acilar=[("ust", (0, 4, 14), (0, 4, 0), 10.0), ("capraz", (-6, -3, 4), (0, 3, 0), 10.0)])
