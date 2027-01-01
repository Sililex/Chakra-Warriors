"""Susanoo silahları (anime: Madara / Sasuke / Itachi / Shisui Susanoo silahları, chakradan, parlak kenarlı).
El silahları oyunun silah tutuş çerçevesinde (glTF/Godot): tutuş noktası 0, namlu +Z, ağız düzlemi Y-Z, kalınlık X. Boylar oyundaki karşılığına yakın
(weapons_bl/<oyun silahı>.glb ölçüldü). Çıkış godot/assets/weapons_bl/sus_<id>.glb, düğüm "sus_<id>_body".
Yay ve kalkan kemiğe takılır: godot/assets/susanoo/anime_silah_<id>.glb ("LeftHand__345_yay").
Kullanım: blender -b --python anime_silah.py -- [--goster] [--cikar] [--sadece kilic,yay]"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from anime import *

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SADECE = ARGS[ARGS.index("--sadece") + 1].split(",") if "--sadece" in ARGS else None
WB = os.path.join(ROOT, "godot", "assets", "weapons_bl")
BLD = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # levha (u, v, kalınlık) -> (y, z, x)


def tsuka(p, z0, z1, r=.024):
    p.tube([(0, 0, z0), (0, 0, z1)], [r * 1.05, r], ANA, 10, 2)
    n = int((z1 - z0) / .045)
    for i in range(n):
        z = lerp(z0 + .02, z1 - .02, i / max(1, n - 1))
        p.ring((0, 0, z), r * 1.02, (.004, .006), ACIK, ax=(0, 0, 1), seg=12, rs=4)
    p.lathe([(r * 1.3, z0 - .015), (r * 1.35, z0), (r * 1.2, z0 + .02)], ACIK, 12, ax=(0, 0, 1))    # kashira


def tsuba(p, z, ry=.075, rx=.06):
    p.lathe([(.001, -.008), (1, -.008), (1, .008), (.001, .008)], ACIK, 24, o=(0, 0, z), ax=(0, 0, 1), sx=ry, sz=rx)
    p.lathe([(.001, .008), (.6, .008), (.6, .014), (.001, .014)], ANA, 20, o=(0, 0, z), ax=(0, 0, 1), sx=ry * .55, sz=rx * .55)


def agiz(p, outline, th=.016, z_off=0.0):
    """kılıç ağzı: (y, z) dış çizgisi, Y-Z düzleminde levha; kenar şeridi açık renk"""
    p.slab(outline, th, ANA, BLD, edge=ACIK, bev=.4)


def katana_agiz(L, w=.062, curve=.06, z0=.07):
    sp, ed = [], []
    n = 14
    for i in range(n + 1):
        z = lerp(z0, L, i / n); c = curve * ((z - z0) / (L - z0)) ** 2
        sp.append((w * .45 + c, z)); ed.append((-w * .55 + c, z))
    tip = (sp[-1][0] - w * .15, L + w * 1.1)
    return ed + [tip] + sp[::-1]


def kilic(L=1.55, ad="kilic"):
    p = P("sus_%s_body" % ad)
    tsuka(p, -.34 * L / 1.55, .04)
    tsuba(p, .05, .08, .065)
    agiz(p, katana_agiz(L))
    # hamon çizgisi + sırtta alev dilleri (Susanoo kılıcındaki chakra dalgası)
    for xs in (1, -1):
        p.tube([(xs * .0095, -.002 + .06 * (z / L) ** 2, z) for z in [lerp(.12, L - .05, i / 8) for i in range(9)]], [.003] * 9, ACIK, 4, 2)
    for i in range(4):
        z = lerp(.4, L * .85, i / 3); y = .03 + .06 * (z / L) ** 2
        dil(p, (0, y, z), (0, .6, .8), .1 + .03 * (i % 2), .02, ANA, bend=(0, -.2, .3), flat=.25)
    return [p]


def mizrak():
    p = P("sus_mizrak_body")
    p.tube([(0, 0, -.8), (0, 0, 1.25)], [.022, .02], ANA, 10, 2)
    for z in (-.78, .0, .4, 1.2):
        p.ring((0, 0, z), .024, (.006, .012), ACIK, ax=(0, 0, 1), seg=12, rs=5)
    # matkap uç (Susanoo mızrağı: Kaien'deki dönen uç)
    p.lathe([(.05, 0), (.075, .05), (.065, .15), (.045, .3), (.02, .44), (.002, .52)], ANA, 18, o=(0, 0, 1.25), ax=(0, 0, 1))
    pts = []
    for k in range(40):
        t = k / 39; z = 1.27 + .48 * t; r = lerp(.074, .004, t ** 1.2)
        pts.append((cos(t * TAU * 3.2) * r, sin(t * TAU * 3.2) * r, z))
    p.tube(pts, [.006] * 40, ACIK, 4, 1)
    return [p]


def gunbai():
    p = P("sus_gunbai_body")
    tsuka(p, -.2, .45, .026)
    ol = []
    for k in range(40):
        a = lerp(-pi * .9, pi * .9, k / 39)
        ol.append((sin(a) * .5, 1.45 - cos(a) * .82))
    agiz(p, ol, .03)
    for xs in (1, -1):    # yelpaze çizgileri ve ortadaki halka
        p.ring((xs * .017, 1.5, 0), .2, (.008, .004), ACIK, ax=(1, 0, 0), seg=24, rs=4)
        for k in range(5):
            y = lerp(-.36, .36, k / 4)
            p.tube([(xs * .017, y * .3, .75), (xs * .017, y, 1.9 - abs(y) * 1.2)], [.004, .004], ACIK, 4, 1)
    return [p]


def tirpan():
    p = P("sus_tirpan_body")
    p.tube([(0, 0, -.15), (0, 0, 1.95)], [.022, .02], ANA, 10, 2)
    for z in (-.13, .9, 1.9):
        p.ring((0, 0, z), .024, (.006, .012), ACIK, ax=(0, 0, 1), seg=12, rs=5)
    ol = []
    for k in range(16):   # hilal ağız: sapın tepesinden +Y'ye kıvrılan
        t = k / 15; ol.append((t * 1.05, 1.92 + .18 * sin(t * pi * .9) - .12 * t))
    for k in range(16):
        t = 1 - k / 15; ol.append((t * 1.0, 1.92 + .05 * sin(t * pi * .9) - .2 * t - .05 * (1 - t)))
    agiz(p, ol, .016)
    return [p]


def cekic():
    p = P("sus_cekic_body")
    p.tube([(0, 0, -.25), (0, 0, 1.3)], [.032, .028], ANA, 10, 2)
    p.ring((0, 0, -.2), .034, (.008, .02), ACIK, ax=(0, 0, 1), seg=12, rs=5)
    p.lathe([(.16, -.32), (.2, -.28), (.2, .28), (.16, .32)], ANA, 18, o=(0, 0, 1.45), ax=(1, 0, 0))
    for x in (-.24, 0, .24):
        p.ring((x, 0, 1.45), .2, (.012, .02), ACIK, ax=(1, 0, 0), seg=20, rs=5)
    for sx in (1, -1):
        p.lathe([(.16, 0), (.1, .03), (.001, .04)], ACIK, 16, o=(sx * .32, 0, 1.45), ax=(sx, 0, 0))
    return [p]


def kanabo():
    p = P("sus_kanabo_body")
    p.tube([(0, 0, -.3), (0, 0, .2), (0, 0, 1.0), (0, 0, 1.85)], [.03, .04, .085, .1], ANA, 8, 3, sq=3)
    p.lathe([(.1, 0), (.06, .06), (.001, .08)], ANA, 8, o=(0, 0, 1.85), ax=(0, 0, 1))
    for r in range(7):
        for k in range(6):
            a = TAU * k / 6 + (r % 2) * .5; z = .45 + r * .2; rad = lerp(.05, .1, (z - .2) / 1.65)
            p.spike((cos(a) * rad, sin(a) * rad, z), (cos(a), sin(a), .15), .05, .016, KEMIK)
    return [p]


def asa():
    p = P("sus_asa_body")
    p.tube([(0, 0, -.95), (0, 0, 1.3)], [.018, .018], ANA, 8, 2)
    p.ring((0, 0, 1.47), .17, (.012, .012), ACIK, ax=(1, 0, 0), seg=28, rs=6, sz=1.25)   # tepe halkası
    p.spike((0, 0, 1.3), (0, 0, 1), .42, .02, ANA)
    for k in range(6):
        a = lerp(-1.1, 1.1, k / 5); c = V((0, sin(a) * .19, 1.47 + cos(a) * .2 - .05))
        p.ring(c, .045, (.006, .006), ACIK, ax=(1, 0, 0), seg=14, rs=4)
    return [p]


def fuma():
    p = P("sus_fuma_body")
    p.lathe([(.001, -.02), (.09, -.02), (.09, .02), (.001, .02)], ANA, 20, o=(0, 0, .09), ax=(0, 0, 1))
    p.ring((0, 0, .09), .05, (.01, .022), ACIK, ax=(0, 0, 1), seg=16, rs=5)
    for k in range(4):
        a = TAU * k / 4
        ol = [(0, -.07), (.3, -.1), (.6, -.02), (.42, .03), (.08, .07)]
        m = Matrix.Translation(V((0, 0, .09))) @ Matrix.Rotation(a, 4, "Z")
        p.slab(ol, .02, ANA, m, edge=ACIK, bev=.4)
    return [p]


def kubikiri():
    p = P("sus_kubikiri_body")
    tsuka(p, -.5, .0, .024)
    ol = [(.08, .02), (.08, 1.82), (-.05, 1.92), (-.4, 1.92), (-.4, .12), (-.3, .02)]
    agiz(p, ol, .02)
    for xs in (1, -1):
        p.lathe([(.001, -.003), (.085, -.003), (.085, .003), (.001, .003)], KOYU, 20, o=(xs * .011, -.22, 1.62), ax=(1, 0, 0))   # delik
        p.lathe([(.001, -.003), (.07, -.003), (.07, .003), (.001, .003)], KOYU, 16, o=(xs * .011, .08, .2), ax=(1, 0, 0))       # sırt çentiği
    return [p]


def pence():
    p = P("sus_pence_body")
    p.box((.03, .035, 0), (.07, .06, .1), PLAKA)
    for z in (-.035, 0, .035):
        ol = [(.03, .015), (.25, .04), (.48, .09), (.5, .1), (.3, .065), (.04, .05)]
        p.slab(ol, .012, ANA, Matrix.Translation(V((0, 0, z))), edge=ACIK, bev=.4)
    return [p]


def kusanagi():
    p = P("sus_kusanagi_body")
    tsuka(p, -.13, .03, .018)
    tsuba(p, .035, .035, .03)
    agiz(p, [(-.022, .05), (-.022, 1.06), (0, 1.12), (.022, 1.06), (.022, .05)], .012)
    for xs in (1, -1): p.tube([(xs * .007, 0, .08), (xs * .007, 0, 1.0)], [.0025, .0025], ACIK, 4, 1)
    return [p]


def yay():
    """Sasuke'nin Susanoo yayı: dev, uçları alev gibi kıvrık; kiriş. Sol el kemiğine (T pozunda kol yatay, yay kol boyunca)"""
    lh = jp("LeftHand")
    p = P("LeftHand__345_yay", "LeftHand")
    pts, rad = [], []
    for k in range(13):
        a0 = lerp(-1.3, 1.3, k / 12)
        pts.append(lh + V((sin(a0) * .5 + .03, 0, .22 - cos(a0) * .18))); rad.append((.04 - .022 * abs(a0) / 1.3, .046 - .024 * abs(a0) / 1.3))
    p.tube(pts, rad, ANA, 8, 3, up=(0, 1, 0))
    p.tube([q + V((0, .02, .004)) for q in pts], [(.006, .004)] * 13, ACIK, 4, 3, up=(0, 1, 0))
    for e, s in ((pts[0], -1), (pts[-1], 1)):
        dil(p, e, (s * .6, 0, -1), .16, .025, ANA, bend=(s * .3, 0, .2), flat=.3)
    p.tube([pts[0], pts[-1]], [.004, .004], ACIK, 4, 1)                                  # kiriş
    return [p]


def kalkan():
    """Yata no Kagami (Itachi): yuvarlak kalkan, kalın kenar halkası, iç halka, ortada üç tomoe. Sol ön kola."""
    sc = jp("LeftLowerArm").lerp(jp("LeftHand"), .7) + V((0, .1, 0))
    p = P("LeftLowerArm__345_kalkan", "LeftLowerArm")
    p.lathe([(.001, -.02), (.58, -.02), (.6, 0), (.58, .02), (.001, .03)], ANA, 32, o=sc, ax=(0, 1, 0))
    p.ring(sc + V((0, .02, 0)), .6, (.045, .03), ACIK, ax=(0, 1, 0), seg=40, rs=6)
    p.ring(sc + V((0, .03, 0)), .38, (.015, .01), ACIK, ax=(0, 1, 0), seg=32, rs=5)
    for k in range(8):                                                                    # kenar dişleri
        a = TAU * k / 8; p.spike(sc + V((sin(a) * .62, .02, cos(a) * .62)), (sin(a), 0, cos(a)), .1, .04, ACIK, flat=.5, up=(0, 1, 0))
    for k in range(3):
        a = TAU * k / 3; q = sc + V((sin(a) * .09, .035, cos(a) * .09))
        p.sph(q, (.065, .02, .065), ACIK, 12, 6)
        p.spike(q, (sin(a + 1.7), 0, cos(a + 1.7)), .13, .03, ACIK, bend=(sin(a + 3.2) * .3, 0, cos(a + 3.2) * .3), flat=.4, up=(0, 1, 0))
    # yüzü öne dönsün (kol aşağıdayken ayna önde, animedeki gibi): Y normali -> Z
    p.v = [tuple(sc + V((q[0] - sc.x, -(q[2] - sc.z), q[1] - sc.y))) for q in p.v]
    return [p]


EL = {"kilic": lambda: kilic(), "cift_kilic": lambda: kilic(1.0, "cift_kilic"), "mizrak": mizrak, "gunbai": gunbai, "tirpan": tirpan,
      "cekic": cekic, "kanabo": kanabo, "asa": asa, "fuma": fuma, "kubikiri": kubikiri, "pence": pence, "kusanagi": kusanagi}
KEM = {"yay": yay, "kalkan": kalkan}


def calis():
    scene()
    goster = []
    for ad, fn in list(EL.items()) + list(KEM.items()):
        if SADECE and ad not in SADECE: continue
        parts = fn(); objs = [q.obj() for q in parts]
        print(ad, "üçgen", sum(q.tris() for q in parts))
        if "--goster" in ARGS:
            pp = os.path.join(OUT, "render", "silah_%s.png" % ad)
            if ad in KEM: shot(pp, tuple(jp("LeftHand") * .5 + jp("LeftLowerArm") * .5), 1.6, 20, 50, (400, 400), (.12, .12, .16))
            else: shot(pp, (0, .1 if ad != "pence" else .05, .75 if ad not in ("fuma", "pence") else .1), 2.6 if ad not in ("fuma", "pence") else 1.3, 90, 6, (400, 400), (.12, .12, .16))
            goster.append(pp)
        if "--cikar" in ARGS:
            import shutil
            if ad in EL:
                p = export(objs, None, "sus_" + ad); shutil.copy2(p, os.path.join(WB, "sus_%s.glb" % ad))
            else:
                p = export(objs, None, "anime_silah_" + ad); shutil.copy2(p, os.path.join(GODOT_OUT, "anime_silah_%s.glb" % ad))
        for o in objs: bpy.data.objects.remove(o)
    if goster: sheet(goster, os.path.join(OUT, "render", "silah.png"), 7)


if __name__ == "__main__":
    calis()
