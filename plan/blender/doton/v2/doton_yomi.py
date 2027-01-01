# Doton: Yomi Numa v2 (Doton rehberi kart 003): geniş, ağır kabarcıklı bataklık (6 m yarıçap).
# Parçalar: camur_disk (merkeze doğru sarmal loblu, ortası çökük ağır çamur yüzeyi; A: kenardan içe kurur), kol0-2 (merkeze kıvrılan
# kalın çamur dilleri), kabarcik (yavaş kabaran ağır kabarcık), patlak (delinip çöken kabarcığın halkası), topak0-2 (kenar dudağı),
# zar (adımda topuğun arkasından uzayan kalın çamur zarı), kenar (hazırlıkta koyulaşan kuru sınır halkası),
# tas_levha_ust0-1 / tas_levha_alt0-1 (kenardan kopup merkeze kayan çimli toprak levhası: üst çim yüzü, alt koyu toprak gövde).
# Çıkış: godot/data/fx_doton_yomi.bin
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d001_yardim import *
from v2_kit import basla, disa_aktar

ID = "doton_yomi"
basla(31)
rnd = random.Random(31)
RAD = 6.0


def spiral(r, a, kol=4, sik=1.6):
    """merkeze kıvrılan sarmal lob (0..1)"""
    return 0.5 + 0.5 * math.sin(a * kol - math.log(max(r, 0.15) / RAD + 0.05) * sik * 3.0)


# ---------------------------------------------------------------- 1) çamur diski
y = YapA()
NR, NA = 14, 56
hk = []
merkez = y.nokta(Vector((0, 0, 0.03)), 0.05, 0.0, 0.0, (0.5, 0.5), 1.0)
for i in range(1, NR + 1):
    u = i / NR
    r = RAD * u ** 0.85
    h = []
    for j in range(NA):
        a = j / NA * math.tau
        s = spiral(r, a)
        z = 0.06 + 0.16 * s * min(1.0, u * 2.5) * (1.0 - 0.5 * u) + 0.05 * u
        if u > 0.88:
            z = z * (1.0 - (u - 0.88) / 0.12) + 0.01   # kenar zemine iner (zeminin altına girmez)
        z += noise.noise(Vector((math.cos(a) * r * 0.6, math.sin(a) * r * 0.6, 3.1))) * 0.03
        rr = 0.08 if (s < 0.16 or u < 0.12) else 1.0     # sarmal oluk ve merkez çukuru koyu
        aa = max(0.0, min(1.0, 1.0 - u * 0.92 + noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, u * 3))) * 0.12))
        h.append(y.nokta(Vector((math.cos(a) * r, math.sin(a) * r, z)), rr, 0.4, (a / math.tau), (u, j / NA), aa))
    hk.append(h)
for j in range(NA):
    y.F.append((merkez, hk[0][j], hk[0][(j + 1) % NA]))
for i in range(NR - 1):
    for j in range(NA):
        k = (j + 1) % NA
        y.F.append((hk[i][j], hk[i + 1][j], hk[i + 1][k], hk[i][k]))
y.kur("camur_disk")


# ---------------------------------------------------------------- 2) sarmal çamur dilleri (dönen, merkeze batan)
def dil(ad, boy, kal, evre):
    y = YapA()
    n, m = 12, 8
    hk = []
    for i in range(n):
        u = i / (n - 1)
        # yerel: kök (u=0) dışta +X, uç merkeze doğru kıvrılır
        a = -u * 1.2
        rr = boy * (1 - u * 0.75)
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, 0))
        t = Vector((-math.sin(a), math.cos(a), 0))
        nrm = Vector((math.cos(a), math.sin(a), 0))
        w = kal * (0.5 + 0.5 * math.sin(u * math.pi)) * (1 - 0.4 * u)
        h = []
        for j in range(m):
            th = j / m * math.tau
            p = c + nrm * math.cos(th) * w + Vector((0, 0, 0.12 + max(-0.1, math.sin(th)) * w * 0.7))
            h.append(y.nokta(p, 0.15 if math.sin(th) < 0.1 else 1.0, 0.5, evre, (u, j / m), 1.0 - u * 0.5))
        hk.append(h)
    for i in range(n - 1):
        for j in range(m):
            k = (j + 1) % m
            y.F.append((hk[i][j], hk[i][k], hk[i + 1][k], hk[i + 1][j]))
    return y.kur(ad)


for v in range(3):
    dil("kol%d" % v, [3.2, 2.6, 3.6][v], [0.42, 0.36, 0.48][v], v / 3.0)


# ---------------------------------------------------------------- 3) kabarcık ve patlak
def kubbe(ad, R, H, delik=0.0, m=16, n=6):
    y = YapA()
    hk = []
    for i in range(n + 1):
        u = i / n
        th = u * math.pi * 0.5
        r = R * math.cos(th)
        if delik > 0 and r < delik:
            break
        z = H * math.sin(th)
        h = [y.nokta(Vector((math.cos(j / m * math.tau) * r, math.sin(j / m * math.tau) * r, z)), 1.0 if u > 0.05 else 0.1, 0.6 if u > 0.6 else 0.3, 0.0,
                     (u, j / m), 1.0 - u * 0.6) for j in range(m)]
        hk.append(h)
    for i in range(len(hk) - 1):
        for j in range(m):
            k = (j + 1) % m
            y.F.append((hk[i][j], hk[i][k], hk[i + 1][k], hk[i + 1][j]))
    if delik > 0:
        # içe dönen dudak: delikten aşağı koyu boğaz
        son = hk[-1]
        alt = [y.nokta(Vector((y.V[ix].x * 0.6, y.V[ix].y * 0.6, -0.05)), 0.05, 0.2, 0.0, (1, j / m), 0.2) for j, ix in enumerate(son)]
        for j in range(m):
            k = (j + 1) % m
            y.F.append((son[j], son[k], alt[k], alt[j]))
    else:
        tp = y.nokta(Vector((0, 0, H)), 1.0, 0.7, 0.0, (1, 0.5), 0.4)
        for j in range(m):
            y.F.append((hk[-1][j], hk[-1][(j + 1) % m], tp))
    return y.kur(ad)


kubbe("kabarcik", 0.5, 0.42)
kubbe("patlak", 0.62, 0.16, delik=0.3)

# ---------------------------------------------------------------- 4) kenar dudağı topakları
for v in range(3):
    y = YapA()
    m, n = 10, 5
    sx, sy, sz = [(0.42, 0.3, 0.26), (0.34, 0.26, 0.2), (0.5, 0.34, 0.3)][v]
    hk = []
    for i in range(1, n):
        th = math.pi * 0.5 * i / n
        h = []
        for j in range(m):
            a = j / m * math.tau
            kab = 1 + 0.15 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, v * 3 + i * 0.5)))
            p = Vector((math.cos(a) * sx * math.cos(th) * kab, math.sin(a) * sy * math.cos(th) * kab, sz * math.sin(th) - 0.08))
            h.append(y.nokta(p, 0.1 if i == 1 else 1.0, 0.6 if i >= 3 else 0.3, 0.0, (i / n, j / m), 1.0 - i / n * 0.5))
        hk.append(h)
    for i in range(len(hk) - 1):
        for j in range(m):
            k = (j + 1) % m
            y.F.append((hk[i][j], hk[i][k], hk[i + 1][k], hk[i + 1][j]))
    tp = y.nokta(Vector((0, 0, sz - 0.08)), 1.0, 0.7, 0.0, (1, 0.5), 0.5)
    for j in range(m):
        y.F.append((hk[-1][j], hk[-1][(j + 1) % m], tp))
    y.kur("topak%d" % v)

# ---------------------------------------------------------------- 5) topuk zarı: arkaya (-Y) uzayan, ortası incelen kalın çamur zarı
y = YapA()
n, m = 10, 8
hk = []
for i in range(n):
    u = i / (n - 1)
    w = 0.16 * (1 - u) + 0.05 + 0.06 * math.sin(u * math.pi) * (u > 0.7)
    t = 0.05 * (1 - 0.6 * math.sin(u * math.pi))
    c = Vector((0, -u * 1.0, 0.12 * math.sin(u * math.pi) + 0.18 * (1 - u)))
    h = [y.nokta(c + Vector((math.cos(j / m * math.tau) * w, 0, math.sin(j / m * math.tau) * t)), 0.15 if math.sin(j / m * math.tau) < 0 else 1.0,
                 0.5, 0.0, (u, j / m), 1.0 - u) for j in range(m)]
    hk.append(h)
for i in range(n - 1):
    for j in range(m):
        k = (j + 1) % m
        y.F.append((hk[i][j], hk[i + 1][j], hk[i + 1][k], hk[i][k]))
y.kur("zar")

# ---------------------------------------------------------------- 6) kuru sınır halkası (hazırlık): r 5.3 -> 6.5, kırık iç ve dış kenar
y = YapA()
NA2 = 64
ic, dis = [], []
for j in range(NA2):
    a = j / NA2 * math.tau
    ri = 5.3 + 0.25 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 1.0)))
    ro = 6.4 + 0.3 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 5.0)))
    ic.append(y.nokta(Vector((math.cos(a) * ri, math.sin(a) * ri, 0.02)), 1.0, 0.3, 0.0, (0, j / NA2), 0.3))
    dis.append(y.nokta(Vector((math.cos(a) * ro, math.sin(a) * ro, 0.02)), 1.0, 0.3, 0.0, (1, j / NA2), 0.8))
for j in range(NA2):
    k = (j + 1) % NA2
    y.F.append((ic[j], dis[j], dis[k], ic[k]))
ob = y.kur("kenar")
ob["sert"] = 1   # düz halka: bölme gerekmez

# ---------------------------------------------------------------- 7) çimli levha: kalın, kenarı kırık toprak levhası (merkeze kayıp eğilir)
for v in range(2):
    rnd2 = random.Random(700 + v)
    W, D = [1.2, 0.95][v], [0.85, 0.75][v]
    poly = [Vector((-W / 2, -D / 2)), Vector((W / 2, -D / 2)), Vector((W / 2 + 0.05, D / 2)), Vector((-W / 2 + 0.08, D / 2 + 0.06))]
    jag = []
    for i in range(4):
        p, q = poly[i], poly[(i + 1) % 4]
        for k in range(3):
            t = k / 3
            jag.append(p.lerp(q, t) + Vector((rnd2.uniform(-0.05, 0.05), rnd2.uniform(-0.05, 0.05))) * (k > 0))
    ust = Duz()
    prizma(ust, jag, 0.18, 0.28, pah=0.04, rfn=lambda p: 1.0, g_ana=0.4, g_pah=0.8, ust_g=0.45)
    ust.kur("tas_levha_ust%d" % v)
    alt = Duz()
    prizma(alt, [p * 0.97 for p in jag], -0.22, 0.18, pah=0.0, rfn=lambda p: 0.05 if p.z < 0.05 else 0.6, g_ana=0.35, alt_kapak=True)
    alt.kur("tas_levha_alt%d" % v)

yol = disa_aktar(ID, seviye=1)
print("UCGEN", ucgen_say())

if "--onizle" in sys.argv:
    ISLAK = ["8C6747", "5E4130", "2E221E"]
    malzeme_ver({"camur": ISLAK, "kol": ISLAK, "kabarcik": ISLAK, "patlak": ISLAK, "topak": "M", "zar": ISLAK, "kenar": ["7A5A45", "5A4033", "3A2A22"],
                 "tas_levha_ust": "CIM", "tas_levha_alt": "T"})
    kaynak = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
    for o in kaynak.values():
        o.hide_render = True
    disk = kaynak["camur_disk"]; disk.hide_render = False
    sahne_ek(True, insan=(0, -9.0))
    dusman = sahne_ek(False, insan=(1.5, 1.0))

    def kopya(ad, ad2):
        o = bpy.data.objects.new(ad2, kaynak[ad].data)
        bpy.context.scene.collection.objects.link(o)
        return o
    kollar = [kopya("kol%d" % (i % 3), "_kol%d" % i) for i in range(5)]
    levhalar = []
    for i in range(9):
        a = math.tau * i / 9 + rnd.uniform(-0.3, 0.3)
        levhalar.append((a, kopya("tas_levha_ust%d" % (i % 2), "_lu%d" % i), kopya("tas_levha_alt%d" % (i % 2), "_la%d" % i), rnd.uniform(4.6, 5.6), rnd.uniform(0.6, 2.2)))
    topaklar = []
    for i in range(14):
        a = math.tau * i / 14 + rnd.uniform(-0.3, 0.3)
        o = kopya("topak%d" % (i % 3), "_tp%d" % i)
        o.location = (math.cos(a) * 6.0, math.sin(a) * 6.0, 0)
        topaklar.append(o)
    kab = [(kopya("kabarcik", "_kb%d" % i), kopya("patlak", "_pt%d" % i), Vector((math.cos(i * 2.3) * (0.6 + i * 0.6), math.sin(i * 2.3) * (0.6 + i * 0.6), 0))) for i in range(4)]
    zar = kopya("zar", "_zar"); zar.location = (1.5, 0.8, 0.0)

    def kur_t(t):
        g = min(1.0, t / 0.7); g = 1 - (1 - g) ** 3
        disk.scale = (max(0.01, g), max(0.01, g), 1)
        for i, o in enumerate(kollar):
            a0 = i / 5 * math.tau + t * 0.35
            o.location = (0, 0, 0.02)
            o.rotation_euler = (0, 0, a0)
            o.scale = (g, g, 1)
        for a, lu, la, r0, dl in levhalar:
            u = max(0.0, min(1.0, (t - dl) / (5.8 - dl)))
            u = u * u
            rr = r0 - 1.7 * u
            for o in (lu, la):
                o.location = (math.cos(a) * rr, math.sin(a) * rr, -0.12 - 0.75 * u)
                o.rotation_euler = (0.0, -(0.25 + 0.65 * u), a + math.pi)
        for i, (kb, pt, p) in enumerate(kab):
            t0 = 0.6 + i * 0.6
            x = (t - t0) % 2.4
            kb.location = p; pt.location = p
            if x < 0.7:
                kb.scale = (1, 1, max(0.05, x / 0.7)); kb.hide_render = False; pt.hide_render = True
            else:
                kb.hide_render = True; pt.hide_render = x > 1.3
        zar.scale = (1, 0.3 + min(1.0, (t % 0.6) / 0.4) * 0.9, 1)
    kur_t(3.0)
    cam = render_ayar(1600, 900)
    acilar = [
        ("on", (4.0, 14.0, 4.0), (0, 0, 0), True),
        ("yan", (15.0, 0.5, 3.2), (0, 0, 0), True),
        ("omuz", (0.8, -12.5, 2.4), (0, 0, 0), True),
        ("ust", (0, 0, 30), (0, 0, 0), False),
    ]
    for gece in (False, True):
        isik_kur(gece)
        for ad, loc, hd, persp in acilar:
            kamera(cam, loc, hd, persp, olcek=15.0, lens=30.0)
            cek("BLENDER_%s_%s_%s" % (ID, ad, "gece" if gece else "gunduz"))
    isik_kur(False)
    yakin = lambda: kamera(cam, (6.5, -8.0, 4.5), (0, 0, 0), True, lens=30.0)
    kareler(ID, kur_t, 2.0, yakin, yavas=False, n=8)
    kareler(ID, kur_t, 2.0, yakin, yavas=True, n=16, sutun=8)
