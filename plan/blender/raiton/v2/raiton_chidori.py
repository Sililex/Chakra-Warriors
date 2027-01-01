# Raiton v2 kart 002 · Chidori (raiton_chidori) — avuçta birbiri üstüne binen keskin yıldırım tüyleri.
# Rehber: hazırlık 0-0.20 sn ilk teller yere iner, 0.20-0.45 avuçta yoğunluk artar (parmak araları açık), 0.45-0.55 kalkış;
# koşuda bilekten parmaklara yürüyen çatallar geriye taranır; temasta avuç ekseninde sivri kama öne uzar, yan kollar dışa açılır.
# Parçalar (köken avuç; +Y = koşu yönü):
#   sert_dugum        avuç içindeki sıkışmış beyaz düğüm (kısa, kalın, kesişen kırıklar; küre değil)
#   sert_tuy0..2      hazırlık tüyleri (üç ayrı dizilim: ince lifler sırayla değişir)
#   sert_kol          bilekten avuca yürüyen çatallar (+Y 0..1 = bilek → avuç; oyunda gerçek boya ölçeklenir)
#   sert_yer          avuçtan yere inen ilk teller (+Z 0..0.5 = yer → avuç; oyunda avuç yüksekliğine ölçeklenir)
#   sert_tara0..1     koşuda geriye taranan teller
#   sert_kama         temas kaması + dışa açılan yan kollar
#   sert_sars         çarpılan bedende kısa kırık yaylar (köken ayak, 1.75 m boy)
# Dokular: oluk (elin sürttüğü dağlanmış çizgi), delis (temas yanığı)
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r01_yardim import *
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import basla, disa_aktar
from mathutils import Vector

ID = "raiton_chidori"
basla(202)


def kuresel_yon(rnd, on_agirlik=0.0):
    while True:
        v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        if 0.2 < v.length <= 1.0:
            v.normalize()
            v.y += on_agirlik
            return v.normalized()


# ---------------------------------------------------------------- düğüm: kesişen kısa kalın kırıklar
y = YapA()
rnd = random.Random(11)
for i in range(7):
    d = kuresel_yon(rnd)
    L = rnd.uniform(0.07, 0.1)
    yol = zikzak(-d * L, d * L, kirik=3, sapma=0.25, tohum=i, ara=2)
    y.ekle(prizma(yol, lambda u: 0.024 * (1.0 - 0.5 * abs(u * 2 - 1)), G=1.0, B=rnd.random(), r0=0.0, r1=0.12, A=1.0))
y.kur("sert_dugum")


# ---------------------------------------------------------------- hazırlık tüyleri: 3 dizilim
def tuyler(tohum):
    """üst üste binen kuş tüyü telleri: ana tel kırık kırık kıvrılır (yay), sırtında geriye yatık kısa dikenler (tüy dişleri)"""
    y = YapA()
    rnd = random.Random(tohum)
    for i in range(10):
        d = kuresel_yon(rnd, 0.3)
        if d.z < -0.5:
            d.z = -d.z * 0.5
            d.normalize()
        ana = i < 4
        L = rnd.uniform(0.34, 0.52) if ana else rnd.uniform(0.2, 0.34)
        a, b = dik_cift(d)
        q = rnd.uniform(0, math.tau)
        bük = (a * math.cos(q) + b * math.sin(q)) * L * rnd.uniform(0.25, 0.45)
        # yay biçimli omurga: kırıklar yayın üstünde
        anahtar = [d * 0.03 + d * L * (k / 5) + bük * math.sin(math.pi * k / 5 * 0.8) for k in range(6)]
        yol = []
        for k in range(5):
            yol += zikzak(anahtar[k], anahtar[k + 1], kirik=2, sapma=0.35, tohum=rnd.randint(0, 9999), ara=2)[:-1]
        yol.append(anahtar[-1])
        k = 0.026 if ana else 0.013
        y.ekle(prizma(yol, sivri(k, 0.1, 0.85), G=1.0 if ana else 0.45, B=rnd.random(), r0=0.1, r1=1.0,
                      A=lambda u, ana=ana: (0.5 if ana else 0.25) + 0.5 * (1.0 - u)))
        dallar(y, yol, 3 if ana else 1, L * 0.35, k * 0.45, rnd.randint(0, 9999), G=0.45 if ana else 0.0, u_ara=(0.3, 0.8),
               ac=(22, 42), r_ana=(0.1, 1.0), kirik=2, alt_lif=1 if ana else 0)
    return y


for v in range(3):
    tuyler(300 + v * 17).kur("sert_tuy%d" % v)

# ---------------------------------------------------------------- bilekten parmaklara yürüyen çatallar (+Y: 0 bilek, 0.117 avuç, 0.2 parmak ucu; gerçek boy)
y = YapA()
rnd = random.Random(41)
for i in range(5):
    p0 = Vector((rnd.uniform(-0.03, 0.03), 0.0, rnd.uniform(-0.025, 0.025)))
    p1 = Vector((rnd.uniform(-0.055, 0.055), rnd.uniform(0.17, 0.22), rnd.uniform(-0.02, 0.03)))
    yol = zikzak(p0, p1, kirik=4, sapma=0.2, tohum=rnd.randint(0, 999), ara=2)
    y.ekle(prizma(yol, sivri(0.008 if i < 2 else 0.005, 0.3, 1.0), G=0.45 if i < 2 else 0.0, B=rnd.random(), r0=0.0, r1=1.0,
                  A=lambda u: 0.2 + 0.4 * u))
y.kur("sert_kol")

# ---------------------------------------------------------------- yere inen ilk teller (köken yer, avuç +Z 0.5)
y = YapA()
rnd = random.Random(57)
for i in range(5):
    q = i / 5 * math.tau + rnd.uniform(-0.4, 0.4)
    r = rnd.uniform(0.12, 0.28)
    yer_p = Vector((math.cos(q) * r, math.sin(q) * r + 0.08, 0.01))
    ana = i < 2
    yol = zikzak(Vector((0, 0, 0.5)), yer_p, kirik=4, sapma=0.2, tohum=rnd.randint(0, 999), ara=3)
    # yerde kısa sürünme: yüzeye yatık devam
    d = Vector((yer_p.x, yer_p.y, 0)).normalized()
    sur = zikzak(yer_p, yer_p + d * rnd.uniform(0.08, 0.18), kirik=3, sapma=0.3, tohum=rnd.randint(0, 999), ara=2, yan=Vector((0, 0, 1)) .cross(d), duzlem=True)
    yol = yol + sur[1:]
    y.ekle(prizma(yol, sivri(0.02 if ana else 0.011, 0.15, 1.0), G=1.0 if ana else 0.45, B=rnd.random(), r0=0.0, r1=1.0,
                  A=lambda u: 0.3 + 0.6 * (1.0 - u)))
y.kur("sert_yer")


# ---------------------------------------------------------------- koşuda geriye taranan teller (+Y ileri; teller -Y)
def tara(tohum):
    y = YapA()
    rnd = random.Random(tohum)
    for i in range(9):
        q = rnd.uniform(0, math.tau)
        ac = math.radians(rnd.uniform(8, 32))
        d = Vector((math.cos(q) * math.sin(ac), -math.cos(ac), math.sin(q) * math.sin(ac) * 0.8 + 0.08)).normalized()
        ana = i < 3
        L = rnd.uniform(0.75, 1.15) if ana else rnd.uniform(0.35, 0.7)
        yol = zikzak(d * 0.03, d * L, kirik=5 if ana else 3, sapma=0.13, tohum=rnd.randint(0, 9999), ara=3)
        k = 0.026 if ana else 0.013
        y.ekle(prizma(yol, sivri(k, 0.06, 1.0), G=1.0 if ana else 0.45, B=rnd.random(), r0=0.0, r1=1.0,
                      A=lambda u, ana=ana: (0.45 if ana else 0.2) + 0.5 * (1.0 - u)))
        if ana:
            dallar(y, yol, 2, L * 0.35, k * 0.45, rnd.randint(0, 9999), G=0.45, u_ara=(0.25, 0.7), ac=(20, 45), kirik=2, alt_lif=1)
    # öne bakan kısa birkaç tüy (avuç hâlâ yüklü)
    for i in range(4):
        d = kuresel_yon(rnd, 0.9)
        yol = zikzak(d * 0.03, d * rnd.uniform(0.12, 0.2), kirik=2, sapma=0.3, tohum=rnd.randint(0, 9999), ara=2)
        y.ekle(prizma(yol, sivri(0.011, 0.1, 1.0), G=0.0, B=rnd.random(), r0=0.0, r1=0.5, A=0.3))
    return y


for v in range(2):
    tara(500 + v * 23).kur("sert_tara%d" % v)

# ---------------------------------------------------------------- temas kaması
y = YapA()
rnd = random.Random(77)
kama = zikzak(Vector((0, 0, 0)), Vector((0, 1.45, 0.02)), kirik=5, sapma=0.035, tohum=7, ara=3)
y.ekle(prizma(kama, lambda u: 0.075 * (1.0 - u) ** 0.9 + 0.005, G=1.0, B=0.2, r0=0.0, r1=1.0, uc=0.12, A=lambda u: 0.6 + 0.4 * (1 - u)))
for i in range(6):
    q = i / 6 * math.tau + rnd.uniform(-0.3, 0.3)
    ac = math.radians(rnd.uniform(38, 68))
    d = Vector((math.cos(q) * math.sin(ac), math.cos(ac), math.sin(q) * math.sin(ac))).normalized()
    u0 = rnd.uniform(0.05, 0.3)
    p0 = kama[int(u0 * (len(kama) - 1))]
    L = rnd.uniform(0.55, 0.95)
    yol = zikzak(p0, p0 + d * L, kirik=4, sapma=0.16, tohum=rnd.randint(0, 999), ara=3)
    y.ekle(prizma(yol, sivri(0.03, 0.08, 1.0), G=0.45, B=rnd.random(), r0=u0, r1=min(1.0, u0 + 0.55), A=lambda u: 0.2 + 0.5 * (1 - u)))
    dallar(y, yol, 1, L * 0.4, 0.012, rnd.randint(0, 999), G=0.0, u_ara=(0.35, 0.7), ac=(25, 50), r_ana=(u0, u0 + 0.55), kirik=2)
y.kur("sert_kama")

# ---------------------------------------------------------------- çarpılan beden: kısa kırık yaylar (köken ayak)
y = YapA()
rnd = random.Random(91)
for i in range(6):
    q = rnd.uniform(0, math.tau)
    z = rnd.uniform(0.35, 1.55)
    p0 = Vector((math.cos(q) * 0.24, math.sin(q) * 0.24, z))
    q2 = q + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.3)
    p1 = Vector((math.cos(q2) * 0.3, math.sin(q2) * 0.3, z + rnd.uniform(-0.3, 0.3)))
    yol = zikzak(p0, p1, kirik=3, sapma=0.35, tohum=rnd.randint(0, 999), ara=3)
    y.ekle(prizma(yol, sivri(0.02, 0.2, 1.0), G=0.45 if i < 3 else 0.0, B=rnd.random(), r0=0.0, r1=1.0, A=lambda u: 0.3 + 0.5 * (1 - u)))
y.kur("sert_sars")

# ---------------------------------------------------------------- dokular
oluk = lichtenberg(128, [(0.5, 0.02, 0.5, 0.98, 2), (0.5, 0.5, 0.62, 0.6, 1), (0.5, 0.3, 0.4, 0.38, 1)], 5, kalin=4.0, damar_oran=0.3)
kollar = []
rr = random.Random(3)
for i in range(7):
    q = i / 7 * math.tau + rr.uniform(-0.3, 0.3)
    L = rr.uniform(0.32, 0.46)
    kollar.append((0.5, 0.5, 0.5 + math.cos(q) * L, 0.5 + math.sin(q) * L, 2))
delis = lichtenberg(192, kollar, 9, kalin=4.5)

disa_aktar(ID, dokular={"oluk": oluk, "delis": delis}, seviye=0)
print("UCGEN", ucgen_say())

if "--onizle" in sys.argv:
    import bpy
    # oyundaki hazırlık pozu (sağ el önde yere yakın, sol el çaprazdan sağ bileği tutar); avuç (0.15, 0.7, 0.42)
    AV = Vector((0.15, 0.72, 0.42))
    E = {"kalca": (0, 0.05, 0.72), "boyun": (0, 0.28, 1.26), "bas": (0, 0.36, 1.42), "omuz_R": (0.2, 0.25, 1.2), "dirsek_R": (0.24, 0.5, 0.82),
         "el_R": (0.16, 0.66, 0.46), "omuz_L": (-0.2, 0.25, 1.2), "dirsek_L": (-0.12, 0.42, 0.8), "el_L": (0.1, 0.6, 0.5),
         "diz_R": (0.16, 0.42, 0.45), "ayak_R": (0.16, 0.28, 0.02), "diz_L": (-0.16, -0.05, 0.38), "ayak_L": (-0.16, -0.42, 0.02)}
    obs = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
    boya({"sert_": "E"})
    zemin()
    insan(E)
    cam = render_ayar(1280, 720)
    yerlestir = {}

    def koy(ad, gorunur, loc=None, rot=None, olc=None):
        o = obs[ad]
        o.hide_render = not gorunur
        if loc is not None:
            o.location = loc
        if rot is not None:
            o.rotation_euler = rot
        if olc is not None:
            o.scale = olc

    import mathutils
    bilek = Vector((0.2, 0.56, 0.52))
    kol_boy = (AV - bilek).length
    kol_rot = (AV - bilek).to_track_quat('Y', 'Z').to_euler()

    def durum(t, kosu_x=0.0):
        """oyundaki zaman çizelgesi (sn): 0-0.2 yer telleri, 0.2-0.45 avuç yoğunlaşır, 0.45-0.55 kalkış, 0.55+ koşu (taranma), temas 0.68"""
        ileri = Vector((0, kosu_x, 0))
        for ad in obs:
            obs[ad].hide_render = True
        guc = min(1.0, max(0.15, (t - 0.05) / 0.4))
        if t < 0.55:
            koy("sert_dugum", True, AV + ileri, olc=Vector((1, 1, 1)) * (0.5 + 0.5 * guc))
            deger(obs["sert_dugum"], yuru=2.0, sonum=0.0)
            v = "sert_tuy%d" % (int(t * 12) % 3)
            koy(v, t > 0.12, AV + ileri, olc=Vector((1, 1, 1)) * (0.45 + 0.55 * guc))
            deger(obs[v], yuru=min(2.0, (t - 0.12) / 0.2), sonum=0.0)
            koy("sert_yer", t < 0.5, Vector((AV.x, AV.y, 0)) + ileri, olc=Vector((1, 1, AV.z / 0.5)))
            deger(obs["sert_yer"], yuru=min(2.0, t / 0.18), sonum=max(0.0, (t - 0.38) / 0.12))
            koy("sert_kol", t > 0.2, bilek + ileri, kol_rot, Vector((1, 1, 1)) * kol_boy / 0.117)
            deger(obs["sert_kol"], yuru=min(2.0, (t - 0.2) / 0.2), sonum=0.0)
        else:
            v = "sert_tara%d" % (int(t * 12) % 2)
            koy("sert_dugum", t < 0.7, AV + ileri)
            koy(v, t < 0.7, AV + ileri)
            deger(obs[v], yuru=min(2.0, (t - 0.55) / 0.06), sonum=0.0)
            if t >= 0.68:
                koy("sert_kama", True, AV + ileri)
                deger(obs["sert_kama"], yuru=min(2.0, (t - 0.68) / 0.05), sonum=max(0.0, (t - 0.78) / 0.12))

    # sabit açılar: ön, yan, oyuncu omzu, üst (gündüz + gece)
    acilar = [("on", (0.3, 4.2, 0.9), (0.1, 0.6, 0.6), 35), ("yan", (3.6, 0.6, 0.8), (0.1, 0.55, 0.62), 35),
              ("omuz", (0.9, -2.6, 1.85), (0.1, 1.2, 0.5), 30), ("ust", (0.15, 0.6, 4.6), (0.15, 0.6, 0.0), 35)]
    for gece in (False, True):
        isik_kur(gece, el_isik=AV + Vector((0, 0.05, 0.05)))
        durum(0.42)
        for ad, loc, hedef, lens in acilar:
            kamera(cam, loc, hedef, lens=lens)
            cek("BLENDER_%s_%s_%s" % (ID, ad, "gece" if gece else "gunduz"))
        # koşu + temas
        durum(0.62)
        kamera(cam, (3.6, 0.6, 0.8), (0.1, 0.4, 0.62), lens=30)
        cek("BLENDER_%s_kosu_yan_%s" % (ID, "gece" if gece else "gunduz"))
        durum(0.71)
        kamera(cam, (3.4, 1.4, 0.9), (0.1, 1.2, 0.5), lens=30)
        cek("BLENDER_%s_kama_yan_%s" % (ID, "gece" if gece else "gunduz"))

    # hareket şeridi: 60 kare/sn örnek; normal hız (0-0.8 sn içinden 12 kare) ve %25 hız (0.40-0.60 sn arası, 1/240 sn adımlar)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 480, 400
    for gece in (False, True):
        isik_kur(gece, el_isik=AV + Vector((0, 0.05, 0.05)))
        for yavas in (False, True):
            dosyalar = []
            if yavas:
                kareler = [0.42 + i / 240.0 for i in range(0, 48, 4)]   # %25: 60 kare/sn oynatımda her kare gerçek 1/240 sn
            else:
                kareler = [i / 60.0 for i in range(0, 48, 4)]           # normal: 60 kare/sn'nin her 4. karesi (0-0.8 sn)
            for k, t in enumerate(kareler):
                durum(t)
                kamera(cam, (3.2, 0.7, 0.85), (0.1, 0.75, 0.55), lens=32)
                sc.render.filepath = os.path.join(klasor(), "_k_%s_%d.png" % (ID, k))
                bpy.ops.render.render(write_still=True)
                dosyalar.append(sc.render.filepath)
            serit("BLENDER_%s_kareler_%s_%s" % (ID, "yuzde25" if yavas else "normal", "gece" if gece else "gunduz"), dosyalar, sutun=6)
    print("ONIZLEME tamam")
