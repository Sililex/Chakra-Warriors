# Doton: Daichi Dōkaku v2 (Doton rehberi kart 049): geniş arazi tek kütle gibi yükselir.
# Parçalar: 8 dilimlik orta tabla (birleşince tek kütle; çağıran yakındaysa ona bakan 2 dilim gösterilmez → katmanlı kesit görünür),
# dış kontur çatlağı (önce bu belirir; A = çağırandan iki yana ilerleme sırası), kenardan dökülen 3 taş.
# Eksen: Blender +Z yukarı, +Y ileri (Godot -Z). Çıkış: godot/data/fx_doton_daichi_dokaku.bin
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d49_56_yardim import *

basla(49)
ID = "doton_daichi_dokaku"
NS = 8            # dilim
NA = 12           # dilim başına açı adımı
NR = 7            # üst yüz halka
R0 = 5.7          # üst kenar yarıçapı (oyunda vuruş alanı 7 m, kişi yarıçapıyla)


def kenar(th):
    """üst kontur yarıçapı: kırık, ama tek kütle (açıya bağlı, dilimler arasında sürekli)"""
    return R0 * (1.0 + 0.055 * noise.noise(Vector((math.cos(th) * 1.4, math.sin(th) * 1.4, 0.7)))
                 + 0.022 * noise.noise(Vector((math.cos(th) * 4.0, math.sin(th) * 4.0, 2.1))))


def ust_z(x, y):
    r = math.hypot(x, y) / R0
    return 0.22 - 0.06 * r * r + 0.05 * noise.noise(Vector((x * 0.22, y * 0.22, 3.3)))


# yan profil (z, yarıçap çarpanı, sırt mı): yatay tortu katmanları; her bant ayrı şerit (keskin kat çizgisi)
PROF = [(None, 1.0, 1), (-0.06, 1.0, 0), (-0.14, 1.05, 1), (-0.72, 1.035, 0), (-0.8, 0.99, 1), (-1.3, 1.0, 0),
        (-1.38, 1.045, 1), (-1.92, 1.02, 0), (-2.02, 0.95, 1), (-2.65, 0.8, 0)]
TAB_Z = [-0.14, -0.8, -1.38, -2.02]   # kesitte tabaka sınırları


def r_kanal(z):
    return max(0.0, min(1.0, 0.95 - (-z) * 0.42))


def yan_bozuk(th, z):
    return 1.0 + 0.022 * noise.noise(Vector((math.cos(th) * 3.0, math.sin(th) * 3.0, z * 1.7)))


for k in range(NS):
    random.seed(100 + k)
    y = Yap()
    th0 = k * math.tau / NS
    th1 = (k + 1) * math.tau / NS
    ths = [th0 + (th1 - th0) * j / NA for j in range(NA + 1)]
    bv = k / NS
    # 1) üst yüz: merkezden kenara yelpaze ızgara
    merkez = y.nokta(Vector((0, 0, ust_z(0, 0))), 1.0, 0.3, bv, (0.5, 0.5))
    halka = []
    for i in range(1, NR + 1):
        u = i / NR
        hk = []
        for th in ths:
            rr = kenar(th) * u
            x, yy = math.cos(th) * rr, math.sin(th) * rr
            g = 0.85 if i == NR else 0.3
            hk.append(y.nokta(Vector((x, yy, ust_z(x, yy))), 1.0, g, bv, (x / 12 + 0.5, yy / 12 + 0.5)))
        halka.append(hk)
    for j in range(NA):
        y.F.append((merkez, halka[0][j], halka[0][j + 1]))
    for i in range(NR - 1):
        for j in range(NA):
            y.F.append((halka[i][j], halka[i + 1][j], halka[i + 1][j + 1], halka[i][j + 1]))
    # 2) yan: tortu bantları (her bant kendi köşeleri)
    for b in range(len(PROF) - 1):
        za, sa, ga = PROF[b]
        zb, sb, gb = PROF[b + 1]
        sira = []
        for (z, s, g) in ((za, sa, ga), (zb, sb, gb)):
            hk = []
            for th in ths:
                R = kenar(th)
                zz = ust_z(math.cos(th) * R, math.sin(th) * R) if z is None else z + 0.04 * noise.noise(Vector((math.cos(th) * 2, math.sin(th) * 2, z)))
                rr = R * s * (yan_bozuk(th, zz) if z is not None else 1.0)
                hk.append(y.nokta(Vector((math.cos(th) * rr, math.sin(th) * rr, zz)), r_kanal(zz), 0.85 if g else 0.32, bv, (th / math.tau * 8, zz)))
            sira.append(hk)
        for j in range(NA):
            y.F.append((sira[0][j], sira[1][j], sira[1][j + 1], sira[0][j + 1]))
    # 3) alt kapak
    zb_, sb_, _ = PROF[-1]
    alt_m = y.nokta(Vector((0, 0, zb_)), 0.0, 0.3, bv, (0.5, 0.5))
    alt = [y.nokta(Vector((math.cos(th) * kenar(th) * sb_, math.sin(th) * kenar(th) * sb_, zb_)), 0.0, 0.3, bv, (0, 0)) for th in ths]
    for j in range(NA):
        y.F.append((alt_m, alt[j + 1], alt[j]))
    # 4) iki kesit yüzü: merkezden kenara, tepeden dibe; tabaka sınırlarında ince ışık çizgisi (katmanlı kesit)
    zler = sorted(set([z for z in TAB_Z] + [z + 0.05 for z in TAB_Z] + [z - 0.05 for z in TAB_Z] + [-0.4, -1.05, -1.65, -2.3, -2.65]), reverse=True)
    for yon, th in ((1, th0), (-1, th1)):
        R = kenar(th)
        ust = []
        NRk = 6
        for i in range(NRk + 1):
            rr = R * i / NRk
            ust.append(ust_z(math.cos(th) * rr, math.sin(th) * rr))
        izg = []
        for zi, z in enumerate([None] + zler):
            hk = []
            for i in range(NRk + 1):
                # kenara yakın sütun yan profile uyar
                if z is None:
                    zz = ust[i]
                else:
                    zz = z
                sk = 1.0
                if z is not None:
                    for (pz, ps, _) in PROF[1:]:
                        if pz >= z:
                            sk = ps
                rr = R * sk * i / NRk
                gg = 0.85 if (z is not None and any(abs(z - tz) < 0.01 for tz in TAB_Z)) else 0.3
                if z is None and i == NRk:
                    gg = 0.85
                hk.append(y.nokta(Vector((math.cos(th) * rr, math.sin(th) * rr, zz)), r_kanal(zz) * (0.75 + 0.25 * i / NRk), gg, bv, (i / NRk, zz)))
            izg.append(hk)
        for a in range(len(izg) - 1):
            for i in range(NRk):
                f = (izg[a][i], izg[a][i + 1], izg[a + 1][i + 1], izg[a + 1][i])
                y.F.append(f if yon < 0 else tuple(reversed(f)))
    A = [0.1 + 0.85 * (1.0 - min(1.0, math.hypot(v.x, v.y) / (R0 * 1.06))) * (0.6 + 0.4 * r) for v, r in zip(y.V, y.R)]
    ob = yap_nesne("sert_tabla%d" % k, y, A=A)
    ob["sert"] = 1
    for p in ob.data.polygons:
        p.use_smooth = True

# ---------------------------------------------------------------- dış kontur çatlağı (V oluk) + dışa uzanan uzun dallar
random.seed(7)
y = Yap()
N = 192
RC = 1.06
pts = []
for i in range(N + 1):
    th = i / N * math.tau
    w = 0.1 + 0.16 * (0.5 + 0.5 * noise.noise(Vector((math.cos(th) * 2.5, math.sin(th) * 2.5, 9.1))))
    rr = kenar(th) * RC + 0.07 * noise.noise(Vector((math.cos(th) * 9.0, math.sin(th) * 9.0, 4.4)))
    pts.append((th, rr, w))


def a_sira(th):
    d = abs(((th + math.pi) % math.tau) - math.pi)   # 0 açısından (çağıran yönü) iki yana uzaklık
    return 1.0 - d / math.pi


def oluk(yol, gen):
    """yol: [(x, y)] → yere serili düz çatlak şeridi: iki kahve dudak + koyu orta çizgi (arazi örtüsü yere oturtur)"""
    s = len(y.V)
    for i, (px, py) in enumerate(yol):
        if i == 0:
            dx, dy = yol[1][0] - px, yol[1][1] - py
        else:
            dx, dy = px - yol[i - 1][0], py - yol[i - 1][1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        w = gen[i]
        a = a_sira(math.atan2(py, px))
        for (o, z, r, g) in ((0.5, 0.02, 0.55, 0.3), (0.0, 0.035, 0.0, 0.2), (-0.5, 0.02, 0.55, 0.3)):
            y.V.append(Vector((px + nx * w * o, py + ny * w * o, z))); y.R.append(r); y.G.append(g); y.B.append(0.2); y.UV.append((i * 0.1, o + 0.5))
        CA.extend([a, a, a])
    for i in range(len(yol) - 1):
        a0, b0, c0 = s + i * 3, s + i * 3 + 1, s + i * 3 + 2
        a1, b1, c1 = a0 + 3, b0 + 3, c0 + 3
        y.F.append((b0, b1, a1, a0))
        y.F.append((c0, c1, b1, b0))


CA = []
oluk([(math.cos(th) * rr, math.sin(th) * rr) for th, rr, w in pts], [w for th, rr, w in pts])
for d in range(11):   # uzun dallar
    th = d / 11 * math.tau + random.uniform(-0.15, 0.15)
    r0 = kenar(th) * RC
    boy = random.uniform(0.9, 2.0)
    yol = []
    gen = []
    for i in range(8):
        u = i / 7
        a = th + 0.06 * math.sin(u * 7 + d) + random.uniform(-0.02, 0.02)
        yol.append((math.cos(a) * (r0 + boy * u), math.sin(a) * (r0 + boy * u)))
        gen.append(0.16 * (1 - u) + 0.02)
    oluk(yol, gen)
ob = yap_nesne("sert_catlak", y, A=CA)
ob["sert"] = 1

# ---------------------------------------------------------------- kenardan dökülen taşlar (3 çeşit, geniş pahlı yüzler)
for i, (b, kes, t) in enumerate([((0.75, 0.6, 0.5), 6, 11), ((0.55, 0.5, 0.42), 5, 12), ((0.95, 0.7, 0.55), 7, 13)]):
    bm = kaya_bm(b, kesik=kes, pah=0.045, tohum=t, alt_duz=False)
    kaya_nesne("kaya%d" % i, bm)

disa_aktar(ID)
if "--onizle" in sys.argv:
    for k in (0, 1):
        o = bpy.data.objects["sert_tabla%d" % k]
        o.hide_render = True
    for o in bpy.data.objects:
        if o.name.startswith("sert_tabla"):
            o.location.z += 1.6
    bpy.data.objects["kaya0"].location = (7.5, 1.0, 0.3)
    bpy.data.objects["kaya1"].location = (7.8, -1.5, 0.25)
    bpy.data.objects["kaya2"].location = (-7.6, 0.5, 0.3)
    onizle_d(ID, "T", acilar=[("on", (0, -20, 5), (0, 0, 0.5), 16.0), ("yan", (20, 4, 4), (0, 0, 0.5), 16.0),
                              ("omuz", (9, 9, 3.2), (0, 0, 1.0), -24), ("ust", (0, 0, 30), (0, 0, 0), 17.0)])
