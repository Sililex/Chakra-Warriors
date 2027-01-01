# Raiton kart 011 · Kiri Ikazuchi (palet F): koyu sisin içinden aralıklı düşen şimşekler.
# Sis = opak, kapalı bulut lobları (yarı saydam katman YOK; çözülme alfa kesmeyle). Lob tabanı düz (yere oturur), üstü 2-3 kabarık tepe.
# Şimşek: gökten (sis tepesinin üstünden) hedefin ayağına inen kırık omurga + kısa çatallar; R = 0 tepede (kök), 1 yerde.
# "cak": sis içinde kısa yatay çıtırtı (vuruşsuz ara olay). Çıkış: godot/data/fx_kiri_ikazuchi.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r1120_yardim import *

basla(11)
rnd = random.Random(11)


def lob(ad, puflar, tohum, O=(0.0, 0.0, 0.35)):
    """Bulut lobu: üst üste binen yuvarlak kabarıklar (karnabahar silueti), düz taban. Merkezden ışınla her yönde en uzak
    kabarık yüzeyi (yumuşak birleşim). R = yükseklik (0 taban, 1 tepe), G = üst kabarık (açık), B = faz, A = çözülme sırası."""
    O = Vector(O)
    def mesafe(d):
        ts = []
        for c, r in puflar:
            oc = O - Vector(c)
            b_ = oc.dot(d)
            q = b_ * b_ - (oc.dot(oc) - r * r)
            if q > 0:
                ts.append(-b_ + math.sqrt(q))
        if not ts:
            return 0.3
        k = 14.0   # yumuşak en büyük: kabarıklar arası oluk yuvarlak kalır
        return math.log(sum(math.exp(k * t) for t in ts)) / k

    def fn(u, v):
        a = u * math.tau
        th = v * math.pi * 0.62          # 0 tepe .. tabanın biraz altı (sonra düzlenir)
        d = Vector((math.cos(a) * math.sin(th), math.sin(a) * math.sin(th), math.cos(th)))
        t = mesafe(d) * (1.0 + 0.035 * noise.noise(d * 3.0 + Vector((tohum, 0, 0))))
        p = O + d * t
        if p.z < 0.0:
            p.z = 0.0
        return p
    zmax = max(Vector(c).z + r for c, r in puflar)

    def renk(u, v, p):
        h = min(1.0, max(0.0, p.z / zmax))
        g = 0.75 if h > 0.6 else 0.3
        a = 0.35 + 0.6 * (0.5 + 0.5 * noise.noise(Vector((p.x * 0.9, p.y * 0.9, tohum + 3.0))))
        return (h, g, (tohum * 0.37) % 1.0, a)
    return DO.izgara_yuzey(ad, 22, 12, fn, renk)


# ---------------------------------------------------------------- 1) sis lobları (3 biçim; oyunda alana dağıtılır, döndürülür)
lob("sis0", [((-0.6, 0.0, 0.5), 0.95), ((0.5, 0.1, 0.6), 1.0), ((0.0, -0.2, 1.2), 0.8), ((1.2, -0.1, 0.3), 0.6), ((-0.7, 0.3, 1.25), 0.5), ((0.75, -0.3, 1.3), 0.5), ((-1.35, -0.1, 0.25), 0.5)], 0.3)
lob("sis1", [((-1.1, 0.0, 0.4), 0.8), ((-0.2, 0.15, 0.7), 1.0), ((0.8, -0.1, 0.5), 0.85), ((0.3, 0.0, 1.35), 0.65), ((-0.6, -0.2, 1.15), 0.55), ((1.3, 0.2, 0.9), 0.45), ((-0.1, 0.4, 1.6), 0.4)], 1.7)
lob("sis2", [((0.0, 0.0, 0.6), 0.9), ((0.1, 0.1, 1.45), 0.75), ((-0.6, 0.2, 0.3), 0.6), ((0.6, -0.25, 0.35), 0.55), ((-0.45, -0.2, 1.1), 0.5), ((0.55, 0.3, 1.0), 0.5), ((0.0, -0.1, 2.05), 0.4)], 2.9)


# ---------------------------------------------------------------- 2) iniş kanalı: 10 m tepe → yer (iki biçim)
def inis(ad, tohum):
    r = random.Random(tohum)
    y = YapA()
    ust = Vector((r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), 10.0))
    ana = kirik_yol(ust, Vector((0, 0, 0)), derin=5, sapma=0.1, rnd=r)
    kanal(y, ana, lambda u: 0.085 + 0.03 * u, g=1.0, b=0.1, r0=0.0, r1=1.0, sivri=0.0)
    # yan çatallar: tepeye yakın uzun, aşağıda kısa (sis içinden açılır)
    dallar(y, ana, 7, 2.4, 0.03, r, g=0.0, b0=0.3, aci=40.0, u_ar=(0.08, 0.7),
           egim=lambda d: (d + Vector((0, 0, -0.6))).normalized())
    # yere değdiği yerde 4 kısa toprak kökü (eğimi izler, yere yatık)
    for k in range(4):
        a = k * math.tau / 4 + r.uniform(-0.4, 0.4)
        q = kirik_yol(Vector((0, 0, 0.05)), Vector((math.cos(a), math.sin(a), 0.0)) * r.uniform(0.7, 1.2) + Vector((0, 0, 0.03)),
                      derin=3, sapma=0.25, rnd=r, duz=(1, 1, 0.1))
        kanal(y, q, 0.035, g=0.4, b=0.6, r0=0.92, r1=1.0, sivri=0.5)
    y.kur(ad)


inis("inis0", 3)
inis("inis1", 8)

# ---------------------------------------------------------------- 3) sis içi çıtırtı (yatay, 1.8 m, ana + 3 lif)
y = YapA()
ana = kirik_yol(Vector((-0.9, 0, 0)), Vector((0.9, 0, 0.25)), derin=4, sapma=0.2, rnd=rnd)
kanal(y, ana, 0.04, g=1.0, b=0.2, sivri=0.3)
dallar(y, ana, 3, 0.7, 0.018, rnd, g=0.0, b0=0.5, aci=55.0)
y.kur("cak")

disa_aktar("kiri_ikazuchi")
if "--onizle" in sys.argv:
    for k, (x, yy, r) in enumerate([(-4, 1, 0), (-1.5, 2.5, 40), (1.6, 1.2, 160), (4, 2, 250), (-3, -2, 90), (3.2, -1.6, 300), (0.4, -1.0, 200)]):
        kopya("sis%d" % (k % 3), (x, yy, 0), (0, 0, r))
    bpy.data.objects["inis0"].location = (0.2, 0.0, 0)
    bpy.data.objects["inis1"].location = (7.5, 0.0, 0)
    bpy.data.objects["cak"].location = (-2.0, -3.0, 1.3)
    for ad in ("sis0", "sis1", "sis2"):
        bpy.data.objects[ad].location = (-9 + ["sis0", "sis1", "sis2"].index(ad) * 0.01, 6 + ["sis0", "sis1", "sis2"].index(ad) * 4, 0)
    onizle_r("kiri_ikazuchi", "F", kati={"sis": ["8497BF", "4A5378", "303856"]},
             acilar=[("yan", (0, -22, 4), (0, 0, 3), 16.0), ("ust", (0, 0, 30), (0, 0, 0), 22.0), ("capraz", (-12, -12, 9), (0, 0, 2), 15.0)])
