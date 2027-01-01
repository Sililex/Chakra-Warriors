# Doton Kekkai: Dorō Dōmu v2 (Doton rehberi kart 006): içe bakan damarları olan emiş kubbesi (palet S), R = 2.5 m.
# Parçalar: tas_dilim0-1 (sekizde bir kubbe dilimi: yerden tepeye kalın eğik levha, iki kenarında kalkık taş kaburga; +X yönünde),
# damar0-1 (dilimin İÇ yüzünde tabandan tepeye kıvrılan soluk chakra damarı: oyunda kendi parlak bantlı malzemesi),
# tas_kilit (tepede kilitlenen taş), tas_parca0-2 (çöküşte dökülen dilim parçaları). Çıkış: godot/data/fx_doton_kekkai_doro_domu.bin
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d001_yardim import *
from v2_kit import basla, disa_aktar

ID = "doton_kekkai_doro_domu"
basla(61)
R = 2.5
T = 0.34
YAR = math.pi / 8   # dilimin yarı açısı (8 dilim)

# ---------------------------------------------------------------- 1) dilimler
for v in range(2):
    rnd = random.Random(610 + v)
    d = Duz()
    NE, NA = 7, 4
    def nokta(ie, ia, r_ek):
        e = (math.pi / 2 - 0.12) * ie / NE           # tepeye çok yaklaşır, tepede kilit taşı
        a = -YAR + 2 * YAR * ia / NA
        kenar = ia in (0, NA)
        rr = R + r_ek + (0.1 if kenar else 0.0) + (rnd.uniform(-0.03, 0.03) if 0 < ie < NE else 0.0)
        # kırık kenar: kenar sütununda açı hafif titrer
        if kenar and 0 < ie < NE:
            a += rnd.uniform(-0.02, 0.02)
        return Vector((math.cos(a) * math.cos(e) * rr, math.sin(a) * math.cos(e) * rr, math.sin(e) * rr * 1.04 - 0.35 * (ie == 0)))
    dis = [[nokta(ie, ia, 0.0) for ia in range(NA + 1)] for ie in range(NE + 1)]
    ic = [[p * ((R - T) / R) for p in row] for row in dis]
    rf = lambda p: 0.05 if p.z < 0.05 else 1.0
    for ie in range(NE):
        for ia in range(NA):
            kenar = ia in (0, NA - 1)
            g = 0.85 if kenar else (0.6 if ie == NE - 1 else 0.32)
            d.yuz([dis[ie][ia], dis[ie][ia + 1], dis[ie + 1][ia + 1], dis[ie + 1][ia]], g, v / 2, 1.0 - ie / NE * 0.6, rf)
            d.yuz([ic[ie][ia], ic[ie + 1][ia], ic[ie + 1][ia + 1], ic[ie][ia + 1]], 0.25, v / 2, 1.0 - ie / NE * 0.6, lambda p: 0.12)
    for ie in range(NE):   # yan kırık yüzler (komşu dilimle buluşma)
        d.yuz([dis[ie][0], dis[ie + 1][0], ic[ie + 1][0], ic[ie][0]], 0.9, v / 2, 1.0, rf)
        d.yuz([dis[ie][NA], ic[ie][NA], ic[ie + 1][NA], dis[ie + 1][NA]], 0.9, v / 2, 1.0, rf)
    for ia in range(NA):
        d.yuz([dis[NE][ia], dis[NE][ia + 1], ic[NE][ia + 1], ic[NE][ia]], 0.7, v / 2, 0.4, rf)
        d.yuz([dis[0][ia], ic[0][ia], ic[0][ia + 1], dis[0][ia + 1]], 0.3, v / 2, 1.0, lambda p: 0.05)
    d.kur("tas_dilim%d" % v)

# ---------------------------------------------------------------- 2) iç damarlar (dilim iç yüzünde tabandan tepeye kıvrılan şerit)
for v in range(2):
    y = YapA()
    n = 16
    sol, sag = [], []
    for i in range(n):
        u = i / (n - 1)
        e = (math.pi / 2 - 0.2) * u
        a = 0.18 * math.sin(u * 7.0 + v * 2.0) * (1 - u * 0.6)
        rr = R - T - 0.03
        c = Vector((math.cos(a) * math.cos(e) * rr, math.sin(a) * math.cos(e) * rr, math.sin(e) * rr * 1.04))
        yan = Vector((-math.sin(a), math.cos(a), 0))
        w = 0.05 + 0.03 * math.sin(u * 11 + v)
        sol.append(y.nokta(c - yan * w, 1.0, u, 0.0, (u, 0), 1.0 - u))
        sag.append(y.nokta(c + yan * w, 1.0, u, 0.0, (u, 1), 1.0 - u))
    for i in range(n - 1):
        y.F.append((sol[i], sol[i + 1], sag[i + 1], sag[i]))
    ob = y.kur("damar%d" % v)
    ob["sert"] = 1

# ---------------------------------------------------------------- 3) kilit taşı + parçalar
d = Duz()
tas_topak(d, (0, 0, R * 1.04 - 0.22), (0.62, 0.62, 0.42), 650, basik=0.7, rfn=lambda p: 1.0, g=0.5)
d.kur("tas_kilit")
for v in range(3):
    d = Duz()
    tas_topak(d, (0, 0, 0), ([0.3, 0.24, 0.36][v], [0.2, 0.18, 0.26][v], [0.18, 0.15, 0.22][v]), 660 + v, rfn=lambda p: 1.0, g=0.4, a=0.5)
    d.kur("tas_parca%d" % v)

yol = disa_aktar(ID, seviye=0)
print("UCGEN", ucgen_say())

if "--onizle" in sys.argv:
    malzeme_ver({"tas_": "S", "damar": "DAMAR"})
    obs = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
    for o in obs.values():
        o.hide_render = True
    obs["tas_kilit"].hide_render = False
    for i in range(8):
        for ad in ("tas_dilim%d" % (i % 2), "damar%d" % (i % 2)):
            o = bpy.data.objects.new("_%s_%d" % (ad, i), obs[ad].data); bpy.context.scene.collection.objects.link(o)
            o.rotation_euler = (0, 0, i * math.pi / 4)
            if i in (1, 2) and ad.startswith("tas"):
                o.hide_render = True   # iç damarları göstermek için iki dilim açık (yalnız önizleme)
    sahne_ek(True, insan=(0, 0))
    cam = render_ayar(1600, 900)
    isik_kur(False)
    for ad, loc, hd, persp in [("on", (1.0, 9.0, 2.5), (0, 0, 1.3), True), ("yan", (9.0, 0.5, 2.5), (0, 0, 1.3), True),
                                ("omuz", (5.0, 5.0, 3.0), (0, 0, 1.0), True), ("ust", (0, 0, 14), (0, 0, 0), False)]:
        kamera(cam, loc, hd, persp, olcek=7.5, lens=35.0)
        cek("BLENDER_%s_%s" % (ID, ad))
