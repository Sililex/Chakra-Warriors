# Doton: Dosekiryū v2 (Doton rehberi kart 036, palet M; kayalar T): kaya yüklü geniş çamur cephesi.
# Parçalar (genişlik / boy oyunda ölçeklenir; Blender +Y = akış yönü):
#   camur_govde0/1 : 2 m'lik çamur dili dilimi (enine kabarık kesit, kenarlar gömülü; yol boyunca zemine oturtulur), ağır lob
#   camur_cephe    : önü yüksek (1.5) arkası alçak (0.55) ön sırt, öne sarkan kalın dudak + taşların arasından öne fışkıran 5 dil
#   kaya0..3       : sırtın taşıdığı iri kayalar (dışbükey kabuk + pah, alt yüzü çamurlu koyu kök)
#   camur_ortu     : sonda yana ayrılan kayaların üstünü kaplayan çamur lobu
#   camur_topak0/1 : yanlara savrulan ağır topaklar
# Çıkış: godot/data/fx_doton_dosekiryu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d33_40_yardim import *

basla(36)
ID = "doton_dosekiryu"
toplam = 0


def kesit(x, lob, ev):
    """enine yükseklik (x -0.5..0.5): ortası dolu, kenar gömülü; lob = ağır kabarıklıklar"""
    t = max(0.0, 1.0 - (2 * x) ** 2)
    return t ** 0.55 * (1.0 + lob * math.sin(x * 9.0 + ev) * t)


# ---------------------------------------------------------------- 1) gövde dilimleri (Y -1.1..1.1, X -0.5..0.5, tepe ~1)
for v in range(3):   # 2 = kuyruk: arka ucu atanın önünde zemine iner
    random.seed(360 + v)
    ev = random.uniform(0, 6)

    def fn(u, w, ev=ev, v=v):
        y = -1.1 + 2.2 * u
        x = -0.55 + 1.1 * w
        z = kesit(x, 0.12, ev + y * 1.3) * (1.0 + 0.1 * math.sin(y * 3.1 + ev) + 0.06 * noise.noise(Vector((x * 4, y * 2, ev))))
        if v == 2:
            k = min(1.0, u / 0.55)
            z *= k * k * (3 - 2 * k)
        z = z - 0.08 if abs(x) > 0.45 else z
        r = max(0.0, min(1.0, (z + 0.05) / 0.3))
        return Vector((x, y, z)), r, 0.0, (w * 3 + u) % 1.0
    y = halka_yuzey(fn, 10, 10, kapali_v=False)
    ob = yap_kur(y, "camur_kuyruk" if v == 2 else "camur_govde%d" % v, A=lambda i, p: 0.25 + 0.75 * max(0.0, min(1.0, p.z)) + 0.05 * noise.noise(p * 3))
    toplam += len(y.F) * 2 * 4

# ---------------------------------------------------------------- 2) ön sırt: arka (Y -1.3) gövdeyle aynı yükseklik, öne doğru kabarır, dudak öne sarkar
random.seed(370)
PROF = [(-1.3, 0.6), (-0.9, 0.75), (-0.45, 1.0), (-0.05, 1.32), (0.25, 1.52), (0.5, 1.5), (0.68, 1.3), (0.74, 1.0),
        (0.66, 0.72), (0.55, 0.5), (0.6, 0.25), (0.62, 0.02), (0.55, -0.1)]


def pp(s):
    k = s * (len(PROF) - 1)
    i = min(int(k), len(PROF) - 2)
    t = k - i
    a, b = PROF[i], PROF[i + 1]
    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t


def fn_c(u, w):
    yy, zz = pp(u)
    x = -0.55 + 1.1 * w
    hx = max(0.0, 1.0 - (2 * x) ** 2) ** 0.45
    on = max(0.0, (u - 0.35) / 0.65)                           # öne doğru dil / lob etkisi
    dil = max(0.0, math.cos(x * 5 * math.pi)) ** 3             # 5 dil: taşların arasından fışkırır
    yy += on * (0.35 * dil - 0.08) + 0.05 * noise.noise(Vector((x * 5, u * 3, 1.3)))
    z = zz * hx + 0.04 * noise.noise(Vector((x * 6, u * 4, 2.7)))
    if hx < 0.05:
        z -= 0.08
    r = max(0.0, min(1.0, (z + 0.05) / 0.35))
    return Vector((x * (1.0 + 0.12 * on), yy, z)), r, 0.0, (w * 5) % 1.0


y = halka_yuzey(fn_c, 20, 18, kapali_v=False)
yap_kur(y, "camur_cephe", A=lambda i, p: 0.3 + 0.7 * max(0.0, min(1.0, p.z / 1.4)))
toplam += len(y.F) * 2 * 4

# ---------------------------------------------------------------- 3) kayalar (0.55-0.85 m), alt yüz çamurlu kök
for v in range(4):
    random.seed(380 + v)
    rr = [0.42, 0.34, 0.38, 0.3][v]
    pts = tas_noktalari(rr * random.uniform(0.9, 1.2), rr, rr * random.uniform(0.7, 0.95), n=10, puruz=0.22)
    zmin = min(p.z for p in pts)
    toplam += ucgen_say(kaya("kaya%d" % v, pts, pah=0.025, kok_z=zmin + rr * 0.35, kok_bant=0.1, evre=v * 0.2))

# ---------------------------------------------------------------- 4) örtü lobu (1.3 x 1.0 x 0.55) ve 5) topaklar
random.seed(390)


def fn_o(u, w):
    a = w * math.tau
    rr = math.sin(u * math.pi * 0.5)
    z = math.cos(u * math.pi * 0.5) * 0.55 * (1 + 0.1 * math.sin(a * 3))
    k = 1.0 + 0.12 * math.sin(a * 4 + 1.0) + 0.05 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, u)))
    p = Vector((math.cos(a) * 0.65 * rr * k, math.sin(a) * 0.5 * rr * k, z - (0.06 if u > 0.95 else 0.0)))
    return p, max(0.0, min(1.0, z / 0.25)), 0.0, w


y = halka_yuzey(fn_o, 8, 16)
yap_kur(y, "camur_ortu", A=lambda i, p: 0.2 + 0.8 * min(1.0, p.z / 0.55))
toplam += len(y.F) * 2 * 4
for v in range(2):
    random.seed(395 + v)

    def fn_t(u, w, v=v):
        a = w * math.tau
        b = u * math.pi
        k = 1.0 + 0.2 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, math.cos(b) * 1.5 + v * 3)))
        return Vector((math.cos(a) * math.sin(b) * 0.14 * k, math.sin(a) * math.sin(b) * 0.11 * k, -math.cos(b) * 0.09 * k)), 0.3 + 0.7 * u, 0.0, v * 0.5
    y = halka_yuzey(fn_t, 6, 8)
    yap_kur(y, "camur_topak%d" % v)
    toplam += len(y.F) * 2 * 4

print("TOPLAM UCGEN (yaklasik)", toplam)
disa_aktar(ID)
if "--onizle" in sys.argv:
    # gövde dilimleri yan yana dizilip ölçeklenir (oyundaki gibi): genişlik 4.8, boy 1.0
    for ob in list(bpy.context.scene.objects):
        if ob.type == 'MESH' and ob.name.startswith("camur_govde"):
            pass
    gv = bpy.data.objects["camur_govde0"]
    gv.scale = (4.8, 1.0, 1.0); gv.location = (0, -3.2, 0)
    gv2 = bpy.data.objects["camur_govde1"]
    gv2.scale = (4.6, 1.0, 0.95); gv2.location = (0, -1.2, 0)
    ky = bpy.data.objects["camur_kuyruk"]
    ky.scale = (3.0, 1.0, 0.6); ky.location = (0, -5.3, 0)
    cp = bpy.data.objects["camur_cephe"]
    cp.scale = (5.2, 1.0, 1.0); cp.location = (0, 1.0, 0)
    yer = {"kaya0": (-1.5, 1.4, 1.2), "kaya1": (-0.4, 1.6, 1.35), "kaya2": (0.7, 1.4, 1.3), "kaya3": (1.7, 1.3, 1.0),
           "camur_ortu": (4.2, 0, 0), "camur_topak0": (4.0, 1.5, 0.1), "camur_topak1": (4.4, 1.6, 0.1)}
    onizle_isikli(ID, "M", yer, [("on", (0, 9, 1.6), (0, 0, 0.8), 8.0), ("yan", (9, 0, 1.6), (0, -0.5, 0.8), 9.0),
                                 ("ust", (0, -0.5, 10), (0, -0.5, 0), 9.0), ("omuz", (2.0, -8, 3.2), (0, 0, 0.8), -30)],
                  renkler={"kaya0": "T", "kaya1": "T", "kaya2": "T", "kaya3": "T"},
                  camurlar=("camur_govde0", "camur_govde1", "camur_kuyruk", "camur_cephe", "camur_ortu", "camur_topak0", "camur_topak1"))
