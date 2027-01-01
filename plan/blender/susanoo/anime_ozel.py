"""Susanoo özelleştirme parçaları (anime tarzında): 13 yüz, 13 zırh. Seçenek sırası susanoo.gd FACES / ARMORS ile AYNI.
Düğüm adı "<Kemik>__<kademeler>_<parça>": kademeler hangi kademelerde takıldığını söyler ("3", "345", "2"...). "_goz" ile biten: yanan göz.
Çıkış: godot/assets/susanoo/anime_yuz_NN.glb, anime_zirh_NN.glb
Kullanım: blender -b --python anime_ozel.py -- [yuz|zirh|hepsi] [--goster] [--cikar] [--sadece 0,3]"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from anime import *

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NE = ARGS[0] if ARGS and not ARGS[0].startswith("--") else "hepsi"
SADECE = [int(x) for x in ARGS[ARGS.index("--sadece") + 1].split(",")] if "--sadece" in ARGS else None

HC = V((0, 1.645, 0))          # baş merkezi (dinlenme pozu)


# ================================================================== YÜZLER
def bas_kafa(k, rx=.102, ry=.118, rz=1.06):
    k.lathe([(max(.004, cos(a) * rx), sin(a) * ry) for a in [lerp(-pi / 2, pi / 2, i / 11) for i in range(12)]], ANA, 20, o=HC, sz=rz)


def gozler(name, pts, size=(.024, .009, .01), tilt=18):
    g = P(name, "Head")
    for c0 in pts:
        c0 = V(c0); sx = 1 if c0.x >= 0 else -1
        g.xf = Matrix.Translation(c0) @ Matrix.Rotation(sx * math.radians(tilt), 4, "Z") @ Matrix.Translation(-c0)
        g.sph(c0, size, GOZ, 10, 6)
    g.xf = None
    return g


def sac_alev(k, n=7, w=.075, L=.22):
    for i in range(n):
        x = lerp(-w, w, i / max(1, n - 1))
        dil(k, (x, 1.74 - abs(x) * .4, .02 - abs(x) * .3), (x * 3, .8, -.75), L + .1 * (1 - abs(x) / w), .04, ANA, bend=(0, .2, -.4), flat=.38)


def kas(k, y=1.684, z=.118, w=.092):
    k.mir = True
    k.tube([(.012, y, z), (.05, y + .016, z), (w, y + .032, z - .028)], [.012, .013, .008], ANA, 7, 3)
    k.mir = False


def agiz_sirit(k, y=1.583, z=.118, w=.05, dis=6):
    k.slab([(-w, 0), (-w * .6, -.012), (0, -.02), (w * .6, -.012), (w, 0), (w * .6, -.004), (0, -.009), (-w * .6, -.004)], .02, KOYU, Matrix.Translation(V((0, y, z))))
    for i in range(dis):
        x = lerp(-w * .76, w * .76, i / max(1, dis - 1))
        k.spike((x, y - .002, z + .006), (0, -1, .1), .012, .004, KEMIK, flat=.6)


def yuz(face):
    """yüz parçaları: 3-5. kademe kafası + 2. kademe kafatası eki"""
    T = "345"
    k = P("Head__%s_bas" % T, "Head")
    out = [k]
    E = [(.042, 1.66, .118), (-.042, 1.66, .118)]   # varsayılan göz yeri
    if face == 0:      # Tengu: uzun burun, çatık kaş, sırıtma, arkaya yatan alev saçı (Itachi / Madara)
        bas_kafa(k); k.sph((0, 1.625, .055), (.088, .1, .06), ANA, 16, 9)
        k.spike((0, 1.632, .112), (0, -.18, 1), .2, .026, ANA, bend=(0, -.25, 0), flat=.85)
        kas(k); agiz_sirit(k); sac_alev(k)
    elif face == 1:    # Oni Boynuzlu: iki kalın boynuz, geniş dişli ağız (Sasuke)
        bas_kafa(k); k.sph((0, 1.62, .06), (.092, .1, .058), ANA, 16, 9)
        k.mir = True
        k.spike((.07, 1.73, .02), (.55, 1, .05), .24, .042, KEMIK, bend=(.2, .25, -.15))
        k.mir = False
        kas(k); agiz_sirit(k, w=.062, dis=8); sac_alev(k, 5, .05, .16)
    elif face == 2:    # Vizörlü Savaşçı: yüzü örten miğfer, yatay göz yarığı
        bas_kafa(k, .108, .124)
        k.sph((0, 1.63, .05), (.1, .11, .07), PLAKA, 16, 9)
        k.box((0, 1.662, .118), (.15, .026, .02), KOYU)
        k.mir = True; k.slab([(0, 0), (.08, .02), (.1, -.08), (.02, -.11)], .014, PLAKA, Matrix.Translation(V((.0, 1.62, .1)))); k.mir = False
        k.spike((0, 1.76, -.02), (0, .5, -1), .22, .03, ACIK, flat=.25)                       # tepe yelesi
        E = [(.04, 1.663, .13), (-.04, 1.663, .13)]
    elif face == 3:    # Hannya: iki sivri boynuz, kocaman yarım ay ağız, çatık alın
        bas_kafa(k); k.sph((0, 1.62, .06), (.094, .105, .06), ANA, 16, 9)
        k.mir = True
        k.spike((.06, 1.735, .04), (.25, 1, .2), .2, .028, KEMIK, bend=(.1, .1, -.3))
        k.tube([(.01, 1.69, .125), (.05, 1.70, .122), (.09, 1.68, .098)], [.014, .015, .008], ANA, 7, 3)
        k.mir = False
        k.slab([(-.075, .01), (-.05, -.035), (0, -.05), (.05, -.035), (.075, .01), (0, -.01)], .022, KOYU, Matrix.Translation(V((0, 1.6, .115))))
        for i in range(8):
            x = lerp(-.06, .06, i / 7); k.spike((x, 1.6, .126), (0, -1, .05), .02 + .01 * (i in (0, 7)), .006, KEMIK, flat=.6)
    elif face == 4:    # Karasu Tengu: karga gagası, tüy yelesi
        bas_kafa(k)
        k.spike((0, 1.63, .1), (0, -.3, 1), .19, .05, KEMIK, bend=(0, -.3, 0), flat=.75)
        for i in range(9):
            a = lerp(-1.2, 1.2, i / 8); dil(k, (sin(a) * .08, 1.7, cos(a) * .05 - .04), (sin(a) * .5, .4, -1), .2, .04, ANA, bend=(0, -.1, -.3), flat=.3)
        kas(k)
    elif face == 5:    # Kitsune: sivri burun, dik kulaklar, kızıl çizgiler
        bas_kafa(k)
        k.spike((0, 1.625, .1), (0, -.12, 1), .13, .055, ANA, flat=.75)
        k.mir = True
        k.spike((.065, 1.74, -.01), (.3, 1, -.05), .16, .045, ANA, flat=.35)
        k.tube([(.025, 1.64, .135), (.07, 1.67, .1), (.09, 1.7, .05)], [.006, .006, .004], ACIK, 5, 3)
        k.mir = False
        E = [(.04, 1.665, .12), (-.04, 1.665, .12)]
    elif face == 6:    # Dokuro: kafatası yüz
        bas_kafa(k, .108, .122)
        k.mir = True
        for sx in (1,):
            c0 = V((.048, 1.652, .1)); k.xf = Matrix.Translation(c0) @ Matrix.Rotation(math.radians(14), 4, "Z") @ Matrix.Translation(-c0)
            k.sph(c0, (.04, .028, .028), KOYU, 12, 7)
        k.xf = None
        k.mir = False
        k.slab([(0, 1.585), (.02, 1.6), (0, 1.615), (-.02, 1.6)], .02, KOYU, Matrix.Translation(V((0, 0, .12))))
        for i in range(8):
            a = lerp(-.8, .8, i / 7); k.box((sin(a) * .07, 1.56, cos(a) * .07 + .045), (.016, .03, .016), KEMIK)
        E = [(.048, 1.652, .118), (-.048, 1.652, .118)]
    elif face == 7:    # Ryōmen: önde ve arkada iki yüz
        bas_kafa(k)
        for zs in (1, -1):
            k.sph((0, 1.625, .055 * zs), (.088, .1, .06), ANA, 16, 9)
            k.spike((0, 1.63, .11 * zs), (0, -.15, zs), .1, .022, ANA, flat=.8)
        k.mir = True; k.spike((.08, 1.72, 0), (1, .6, 0), .18, .035, KEMIK, bend=(0, .2, 0)); k.mir = False
        agiz_sirit(k)
        E = E + [(.042, 1.66, -.118), (-.042, 1.66, -.118)]
    elif face == 8:    # Kabuto: samuray miğferi, kuwagata (iki tepe boynuzu), menpo
        bas_kafa(k, .11, .12)
        k.lathe([(.14, -.02), (.13, .02), (.11, .06), (.07, .1), (.01, .12)], PLAKA, 20, o=(0, 1.66, -.005))   # çanak
        k.lathe([(.16, -.03), (.15, .0)], PLAKA, 20, o=(0, 1.66, -.01))                                         # siper
        k.mir = True
        k.spike((.03, 1.735, .1), (.45, 1, .15), .24, .02, ACIK, bend=(.2, .1, 0), flat=.3)
        k.mir = False
        k.sph((0, 1.595, .09), (.08, .05, .045), PLAKA, 14, 8)                                                   # menpo
        for i in range(5): k.spike((lerp(-.04, .04, i / 4), 1.58, .13), (0, -1, .05), .014, .005, KEMIK, flat=.6)
        E = [(.04, 1.655, .125), (-.04, 1.655, .125)]
    elif face == 9:    # Ichigan: tek büyük göz
        bas_kafa(k); k.sph((0, 1.62, .058), (.09, .1, .06), ANA, 16, 9)
        k.sph((0, 1.665, .1), (.05, .03, .03), KOYU, 14, 8)
        agiz_sirit(k); sac_alev(k, 5)
        E = [(0, 1.665, .124)]
    elif face == 10:   # Sanmoku: alında dikey üçüncü göz
        bas_kafa(k); k.sph((0, 1.625, .055), (.088, .1, .06), ANA, 16, 9)
        k.spike((0, 1.632, .112), (0, -.18, 1), .12, .022, ANA, flat=.85)
        kas(k, 1.69); agiz_sirit(k); sac_alev(k)
        g3 = P("Head__%s_alin_goz" % T, "Head"); g3.sph((0, 1.715, .118), (.009, .024, .008), GOZ, 10, 6); out.append(g3)
    elif face == 11:   # Shishi: aslan yelesi, basık burun, iri dişler
        bas_kafa(k); k.sph((0, 1.615, .065), (.095, .1, .06), ANA, 16, 9)
        k.sph((0, 1.62, .12), (.035, .025, .025), ANA, 10, 6)
        for i in range(16):
            a = TAU * i / 16; dil(k, (sin(a) * .1, 1.64 + cos(a) * .1, -.02), (sin(a), cos(a), -.5), .14 + .05 * (i % 2), .04, ANA, flat=.3)
        agiz_sirit(k, 1.575, .122, .06, 8)
    elif face == 12:   # Ryū: uzun ejder burnu, geriye boynuzlar, bıyık
        bas_kafa(k)
        k.tube([(0, 1.64, .06), (0, 1.62, .14), (0, 1.6, .2)], [(.07, .05), (.055, .04), (.04, .03)], ANA, 12, 3)
        k.mir = True
        k.spike((.05, 1.73, -.03), (.35, .6, -1), .25, .03, KEMIK, bend=(0, .3, -.1))
        k.tube([(.035, 1.6, .2), (.09, 1.58, .22), (.16, 1.55, .15)], [.008, .006, .003], ACIK, 5, 3)
        k.mir = False
        for i in range(6): k.spike((lerp(-.03, .03, i / 5), 1.585, .19), (0, -1, .1), .014, .005, KEMIK, flat=.6)
        E = [(.045, 1.67, .11), (-.045, 1.67, .11)]
    out.append(gozler("Head__%s_goz" % T, E, (.032, .016, .01) if face == 9 else (.024, .009, .01), 0 if face in (9, 6) else 18))
    # 2. kademe kafatası eki (iskelet): yüzün karakteri kafatasında da görünsün (SKULL_OF: 0 süssüz, 1 boynuz, 2 tepe dikeni)
    sk = {0: 0, 1: 1, 2: 2, 3: 1, 4: 2, 5: 1, 6: 0, 7: 1, 8: 2, 9: 0, 10: 2, 11: 1, 12: 1}[face]
    if sk:
        h = P("Head__2_ek", "Head"); h.xf = SKX
        if sk == 1:
            h.mir = True; h.spike((.1, 1.74, -.01), (.5, 1, -.1), .2, .035, KEMIK, bend=(.25, .1, -.1))
        else:
            for i in range(5): h.spike((lerp(-.05, .05, i / 4), 1.79, -.02), (lerp(-.4, .4, i / 4), 1, -.5), .14, .025, KEMIK)
        out.append(h)
    return out


# ================================================================== ZIRHLAR (3. kademe: üst gövde, kol, omuz, sırt; 4-5 sonra eklenir)
def omuz_c(sx): return V((sx * .2, 1.405, -.02))
def kol(sx, u, bone="LowerArm"):
    s = "Left" if sx > 0 else "Right"
    a = jp(s + bone); b = jp(s + ("Hand" if bone == "LowerArm" else "LowerArm")); return a.lerp(b, u)


def zirh(armor):
    T = "345"; out = []
    def P2(bone, nm, tiers=T): p = P("%s__%s_%s" % (bone, tiers, nm), bone); out.append(p); return p
    for side, sx in (("Left", 1), ("Right", -1)):
        c = omuz_c(sx)
        if armor == 0:     # Samuray: üst üste sode plakaları + kote
            o = P2(side + "Shoulder", "sode")   # omzun üstünde kolu örten, kola doğru inen üç sıra plaka (T pozunda kol yatay)
            for i in range(3):
                x0 = .13 + i * .055
                o.ref = V((sx * (x0 + .05), 1.36, -.02))
                o.plate(lambda u, v, x0=x0: V((sx * (x0 + .1 * u), 1.5 - .03 * u - .07 * (2 * v - 1) ** 2, -.13 + .26 * v)), 4, 6, .012, PLAKA, trim=ACIK, tw=.15)
            o.ref = None
            k = P2(side + "LowerArm", "kote")
            for i in range(3):
                u = .3 + .2 * i; k.ring(kol(sx, u), lerp(.074, .058, u), (.012, .03), PLAKA, ax=(sx, 0, 0), seg=20, rs=6, sq=4)
        elif armor == 1:   # Keşiş: omuzdan inen kesa kumaşı
            o = P2(side + "Shoulder", "kesa")
            o.plate(lambda u, v: c + V((sx * (-.02 + .12 * u), .1 - .3 * v, -.13 + .26 * u)), 4, 6, .012, ANA, trim=ACIK, tw=.12)
        elif armor == 2:   # İblis Dikenleri: omuz ve ön koldan kemik diken
            o = P2(side + "Shoulder", "diken")
            for i in range(4): o.spike(c + V((sx * .05, .07, -.06 + .05 * i)), (sx * .6, 1, -.3 + .2 * i), .16 + .04 * (i % 2), .03, KEMIK, bend=(0, .2, -.2))
            k = P2(side + "LowerArm", "diken")
            for i in range(3): k.spike(kol(sx, .25 + .25 * i) + V((0, .02, -.05)), (0, .3, -1), .1, .022, KEMIK, bend=(-sx * .2, .2, 0))
        elif armor == 3:   # Yamabushi: omuz bağındaki ponpon toplar
            o = P2(side + "Shoulder", "ponpon")
            for i in range(3): o.sph(c + V((sx * .02, .02 - i * .06, .11)), .03, ACIK, 10, 6)
        elif armor == 4:   # Ō-yoroi: iri kutu omuzluk (ōsode), ızgara plaka
            o = P2(side + "Shoulder", "osode")
            o.plate(lambda u, v: c + V((sx * (.11 + .02 * v), .06 - .24 * v, -.14 + .28 * u)), 5, 6, .02, PLAKA, trim=ACIK, tw=.1)
            k = P2(side + "LowerArm", "kote")
            k.tube([kol(sx, .2), kol(sx, .85)], [.078, .062], PLAKA, 12, 2, sq=3.5)
        elif armor == 5:   # Rōnin: ön kol sargısı
            k = P2(side + "LowerArm", "sargi")
            for i in range(6): k.ring(kol(sx, .15 + .13 * i), lerp(.072, .055, i / 5), (.008, .012), ACIK, ax=(sx, .25, 0), seg=18, rs=5)
        elif armor == 6:   # Togari: sivri piramit omuz + dirsek dikeni
            o = P2(side + "Shoulder", "sivri")
            o.spike(c + V((sx * .05, .05, 0)), (sx * .7, .7, 0), .22, .08, PLAKA, flat=1)
            k = P2(side + "LowerArm", "dirsek")
            k.spike(kol(sx, .02) + V((0, 0, -.04)), (sx * .3, 0, -1), .14, .035, PLAKA)
        elif armor == 7:   # Hagoromo: omuzda dönen magatama
            o = P2(side + "Shoulder", "magatama")
            for i in range(3):
                a = TAU * i / 3; q = c + V((sx * .02, sin(a) * .08, cos(a) * .08))
                o.sph(q, .022, ACIK, 8, 5); o.spike(q, (0, cos(a + 1.6), -sin(a + 1.6)), .045, .016, ACIK)
        elif armor == 8:   # Shimenawa: omuz bağı halat
            o = P2(side + "Shoulder", "halat")
            o.rope([c + V((sx * .04, .1, -.1)), c + V((sx * .1, .02, 0)), c + V((sx * .04, -.08, .11))], .022, ANA, ACIK, 8)
        elif armor == 9:   # Ryūrin: omuz ve ön kolda pul sıraları
            o = P2(side + "Shoulder", "pul")
            for r in range(3):
                for i in range(5):
                    a = lerp(-1.2, 1.2, i / 4); q = c + V((sx * (.08 + r * .02), .08 - r * .06, sin(a) * .1))
                    o.slab([(0, .03), (-.025, 0), (0, -.012), (.025, 0)], .01, PLAKA, Matrix.Translation(q) @ Matrix.Rotation(sx * pi / 2, 4, "Y"))
            k = P2(side + "LowerArm", "pul")
            for i in range(4):
                for j in range(4):
                    a = TAU * j / 4 + i * .4; q = kol(sx, .2 + .18 * i) + V((0, sin(a) * .07, cos(a) * .07))
                    k.sph(q, (.02, .016, .016), PLAKA, 8, 5)
        elif armor == 10:  # Gashadokuro: omuzda kafatası, kolda kemik
            o = P2(side + "Shoulder", "kafatasi")
            o.sph(c + V((sx * .08, .08, 0)), (.07, .06, .07), KEMIK, 12, 8)
            o.sph(c + V((sx * .08, .08, .06)), (.02, .016, .01), KOYU, 8, 5); o.sph(c + V((sx * .08, .08, -.06)), (.02, .016, .01), KOYU, 8, 5)
            k = P2(side + "LowerArm", "kemik")
            k.tube([kol(sx, .1) + V((0, .07, 0)), kol(sx, .9) + V((0, .05, 0))], [.018, .014], KEMIK, 8, 2)
        elif armor == 11:  # Raijin: omuzda şimşek dişi
            o = P2(side + "Shoulder", "simsek")
            o.slab([(0, 0), (.06, .08), (.03, .08), (.08, .17), (.0, .07), (.03, .07)], .014, ACIK, Matrix.Translation(c + V((sx * .02, .08, -.02))) @ Matrix.Rotation(sx * pi / 2, 4, "Y"))
        elif armor == 12:  # Kataginu: omuzdan dışa açılan kanatlı yelek
            o = P2(side + "Shoulder", "kataginu")
            o.plate(lambda u, v: c + V((sx * (.0 + .26 * u), .09 + .03 * u - .02 * v, -.13 + .26 * v)), 6, 4, .012, PLAKA, trim=ACIK, tw=.12)
    # gövde (Chest) parçaları
    g = P("Chest__%s_g" % T, "Chest")
    if armor == 0:
        g.ring((0, 1.0, 0), .21, (.018, .03), PLAKA, sq=4, sx=1, sz=.75)                       # obi kuşağı
    elif armor == 1:
        for i in range(22):                                                                     # iri tespih
            a = TAU * i / 22; g.sph((sin(a) * .2, 1.42 - .14 * (1 - cos(a)) * .5 * (cos(a) > -2), cos(a) * .17 + .02), .03, KEMIK, 8, 5)
        g.plate(lambda u, v: V((lerp(.2, -.12, u), lerp(1.42, 1.0, u), .185 + .02 * sin(u * pi))) + V((v * .08, 0, 0)), 8, 2, .01, ANA, trim=ACIK)
    elif armor == 2:
        for i in range(6): g.spike((0, 1.05 + i * .07, -.15), (0, .4, -1), .14, .03, KEMIK, bend=(0, .2, 0))
    elif armor == 3:
        g.mir = True
        g.rope([(.17, 1.44, .05), (.12, 1.3, .18), (.0, 1.2, .2)], .014, ACIK, ANA, 6)
        g.mir = False
    elif armor == 4:
        g.plate(lambda u, v: V((lerp(-.25, .25, u), lerp(1.38, 1.02, v), .2 + .03 * sin(u * pi))), 6, 6, .02, PLAKA, trim=ACIK, tw=.08)
    elif armor == 5:
        g.tube([(0, 1.47, .1), (.15, 1.46, .05), (.12, 1.46, -.12), (-.1, 1.43, -.15), (-.25, 1.35, -.3), (-.45, 1.3, -.45)], [.04, .045, .045, .04, .03, .01], ANA, 10, 4, sq=3)   # yırtık atkı
    elif armor == 6:
        g.spike((0, 1.32, .19), (0, .2, 1), .1, .06, PLAKA, flat=1)
    elif armor == 7:
        g.tube([(.3, 1.2, -.1)] + [(sin(a) * .5, 1.55 + .15 * cos(a), -.25) for a in [lerp(-1.3, 1.3, i / 6) for i in range(7)]] + [(-.3, 1.2, -.1)], [.012] * 9, ACIK, 6, 4)   # hagoromo şalı
    elif armor == 8:
        g.rope([(sin(a) * .225, 1.02, cos(a) * .17) for a in [TAU * i / 12 for i in range(13)]], .028, ANA, ACIK, 14)
        for i in range(4):
            a = lerp(-.6, .6, i / 3); q = V((sin(a) * .23, .99, cos(a) * .175 + .01))
            g.slab([(0, 0), (.03, 0), (.01, -.04), (.04, -.04), (.02, -.09), (-.01, -.05), (.01, -.05)], .006, ACIK, Matrix.Translation(q))
    elif armor == 9:
        for r in range(5):
            for i in range(7):
                a = lerp(-1.0, 1.0, i / 6) + (r % 2) * .14; q = V((sin(a) * .25, 1.05 + r * .075, cos(a) * .19))
                g.slab([(0, .035), (-.03, 0), (0, -.015), (.03, 0)], .01, PLAKA, Matrix.Translation(q) @ Matrix.Rotation(a, 4, "Y"))
    elif armor == 10:
        g.mir = True
        for i in range(5):
            y = 1.36 - i * .07; g.tube([(.01, y, .2), (.12, y - .01, .19), (.21, y - .04, .1)], [.014, .016, .012], KEMIK, 7, 3)
        g.mir = False
    elif armor == 11:
        for i in range(8):                                                                      # sırtta davul halkası
            a = lerp(-1.25, 1.25, i / 7) + pi; q = V((sin(a) * .42, 1.55 + cos(a + pi) * .25 - .05, -.32))
            g.lathe([(.05, -.025), (.06, -.015), (.06, .015), (.05, .025)], PLAKA, 14, o=q, ax=(0, 0, 1))
            g.sph(q + V((0, 0, .028)), (.025, .025, .005), ACIK, 8, 4)
        g.ring((0, 1.55, -.32), .42, .01, ACIK, ax=(0, 0, 1), seg=30, a0=-1.3 + pi / 2, a1=1.3 + pi / 2)
    elif armor == 12:
        g.mir = True
        g.plate(lambda u, v: V((lerp(.02, .2, u), lerp(1.4, 1.02, v), .19 + .02 * u)), 4, 5, .012, PLAKA, trim=ACIK, tw=.12)
        g.mir = False
    if g.f: out.append(g)
    return out


def calis():
    scene(); arm = armature()
    isler = []
    if NE in ("yuz", "hepsi"): isler += [("yuz", i) for i in range(13)]
    if NE in ("zirh", "hepsi"): isler += [("zirh", i) for i in range(13)]
    goster = {"yuz": [], "zirh": []}
    for tur, i in isler:
        if SADECE is not None and i not in SADECE: continue
        parts = (yuz if tur == "yuz" else zirh)(i)
        objs = [p.obj(None, arm) for p in parts]
        print(tur, i, "parça", len(parts), "üçgen", sum(p.tris() for p in parts))
        if "--goster" in ARGS:
            base = [p.obj(None, arm) for p in insansi_govde()]
            if tur == "zirh":
                base += [p.obj(None, arm) for p in yuz(0)]
            pose(arm, {})
            pp = os.path.join(OUT, "render", "ozel_%s_%02d.png" % (tur, i))
            if tur == "yuz": shot(pp, (0, 1.62, .0), .55, 30, 4, (360, 400), (.12, .12, .16))
            else: shot(pp, (0, 1.3, 0), 1.6, 30, 8, (520, 420), (.12, .12, .16))
            goster[tur].append(pp)
            for o in base: bpy.data.objects.remove(o)
        if "--cikar" in ARGS:
            p = export(objs, None, "anime_%s_%02d" % (tur, i))
            import shutil; shutil.copy2(p, os.path.join(GODOT_OUT, "anime_%s_%02d.glb" % (tur, i)))
        for o in objs: bpy.data.objects.remove(o)
    for tur, l in goster.items():
        if l: sheet(l, os.path.join(OUT, "render", "ozel_%s.png" % tur), 7 if tur == "yuz" else 5)


if __name__ == "__main__":
    calis()
