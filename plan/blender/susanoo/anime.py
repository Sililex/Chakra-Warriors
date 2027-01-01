"""Susanoo, animedeki aşamalara bakarak (refs: _tmp/sus/ref/, toplu _tmp/sus/ref_hepsi.jpg).
Parçalar oyun iskeletinin dinlenme pozunda (T, 1.8 m), her parça TEK kemiğe bağlı sert ağ. Nesne adı: "<Kemik>__<parça>" ("" kemik = "Kok").
Rol UV.x'te (skit), oyunda susanoo.gdshader türüne çevrilir (Susanoo.gd _bl_kind).
Kullanım: blender -b --python anime.py -- <kademeler 1,2,...> [--goster] [--cikar]"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from skit import *

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TIERS = [int(x) for x in (ARGS[0] if ARGS and ARGS[0][:1].isdigit() else "1,2").split(",")]
GODOT_OUT = os.path.join(ROOT, "godot", "assets", "susanoo")
os.makedirs(GODOT_OUT, exist_ok=True)


def Y_(a):   # açı (0 ön, + sol taraf) -> birim yatay yön
    return V((sin(a), 0, cos(a)))


# ================================================================== 1. KABURGA
# Anime (Madara / Sasuke ilk Susanoo): kullanıcıyı saran yassı, kalın şerit kaburgalar; iki yanda ayrı sütun, önde açıklık,
# her şerit arkada omurgadan çıkar, yandan dolanıp önde yuvarlak tokmak uçla içe kıvrılır. Arkada iri omurlu omurga.
def kaburga():
    out = []
    p = P("Kok__T1_kaburga", "Hips")
    p.mir = True
    n = 6
    for i in range(n):
        t = i / (n - 1)
        yb = lerp(.42, 1.86, t)                       # arka (omurga) yüksekliği
        R = [.62, .74, .80, .80, .75, .60][i]
        Rz = R * .86
        h = [.11, .125, .13, .13, .125, .10][i]       # şerit yüksekliği
        th = .045
        drop = .2 + .05 * (1 - t)                     # öne doğru iner (animede şerit önde aşağı eğik)
        a0, a1 = math.radians(176), math.radians(34 + 8 * abs(t - .5))
        pts, rad = [], []
        K = 9
        for k in range(K):
            u = k / (K - 1)
            a = lerp(a0, a1, u ** .9)
            y = yb - drop * u * u
            pts.append((sin(a) * R, y, cos(a) * Rz - .05))
            rad.append((th * .5, h * .5 * (1.0 - .12 * u)))
        # uç: içe kıvrılan tokmak
        e = V(pts[-1]); d = (V(pts[-1]) - V(pts[-2])).normalized(); inn = V((-e.x, 0, -e.z * .3)).normalized()
        c1 = e + d * .05 + inn * .03; c2 = c1 + (d * .3 + inn).normalized() * .06
        pts += [tuple(c1), tuple(c2)]
        rad += [(th * .75, h * .62), (th * .35, h * .3)]
        p.tube(pts, rad, KEMIK, 10, 4, up=(0, 1, 0), sq=3.2)
        # şeridin üst kenarında ince açık çizgi (animedeki çift kontur)
        p.tube([(q[0] * 1.004, q[1] + rad[j][1] * .82, q[2] * 1.004) for j, q in enumerate(pts[:K])], [(th * .56, .009)] * K, ACIK, 6, 3, up=(0, 1, 0), sq=3)
    out.append(p)
    # omurga: arkada iri omurlar, aralarında disk
    s = P("Kok__T1_omurga", "Hips")
    nv = 15
    for i in range(nv):
        y = lerp(.30, 2.02, i / (nv - 1)); z = -.66 + .05 * sin(i / (nv - 1) * pi) - .04 * (i / (nv - 1)) ** 3
        r = lerp(.085, .06, i / (nv - 1))
        s.lathe([(r * .7, -.045), (r, -.035), (r * 1.05, 0), (r, .035), (r * .7, .045)], KEMIK, 12, o=(0, y, z))
        s.spike((0, y, z - r * .8), (0, -.35, -1), .11, .035, KEMIK, flat=.5)          # diken çıkıntı
        for sx in (1, -1):
            s.spike((sx * r * .8, y + .01, z - .01), (sx, .1, -.2), .09, .028, KEMIK, flat=.6)   # yan çıkıntı
        if i < nv - 1:
            s.lathe([(r * .55, .045), (r * .6, .09)], ACIK, 10, o=(0, y, z))
    out.append(s)
    return out


# ================================================================== 2. İSKELET
# Anime (Madara ep368, Itachi / Sasuke ilk Susanoo): iri kafatası (derin göz çukuru, yanan göz, burun oyuğu, diş sırası, alt çene),
# boyun omurları, uzun köprücük çubukları, kapalı kaburga + göğüs kemiği, omurga; kolda kalın kemik, ön kolda çift kemik, parmak boğumları.
SKX = Matrix.Translation(V((0, 1.5, -.02))) @ Matrix.Scale(1.38, 4) @ Matrix.Translation(V((0, -1.5, .02)))   # animede kafatası iri
def kafatasi(face=0):
    out = []
    k = P("Head__T2_kafatasi", "Head"); k.xf = SKX
    c = V((0, 1.655, .005))
    # kafatası kubbesi: yukarıda yuvarlak, yüz tarafı düzleşen, şakakta içe çekik kesit
    prof = []
    for i in range(12):
        t = i / 11
        a = lerp(-.55, pi / 2, t)
        prof.append((max(.004, cos(a) * .132), sin(a) * .15 + .03))
    k.lathe(prof, KEMIK, 22, o=c + V((0, 0, -.01)), sx=1.0, sz=1.08, wob=lambda q, n: 1 - .07 * max(0, cos(TAU * q / n)) ** 6)
    # elmacık kemikleri + yüz çerçevesi
    k.mir = True
    k.tube([(.035, 1.62, .118), (.085, 1.612, .108), (.118, 1.6, .06), (.128, 1.585, .0)], [.016, .02, .018, .012], KEMIK, 8, 3)
    k.tube([(.02, 1.69, .13), (.07, 1.70, .122), (.11, 1.68, .09)], [.014, .016, .012], KEMIK, 8, 3)     # kaş kemeri
    k.mir = False
    # göz çukurları: koyu, derin, dışa doğru yükselen badem (animede yuvarlak değil, çatık)
    for sx in (1, -1):
        c0 = V((sx * .052, 1.648, .112))
        k.xf = SKX @ Matrix.Translation(c0) @ Matrix.Rotation(sx * math.radians(16), 4, "Z") @ Matrix.Translation(-c0)
        k.sph(c0, (.046, .027, .03), KOYU, 14, 8)
    k.xf = SKX; k.mir = True
    k.mir = False
    # burun oyuğu (ters kalp)
    k.slab([(0, 1.575), (.024, 1.592), (.02, 1.615), (0, 1.605), (-.02, 1.615), (-.024, 1.592)], .02, KOYU, Matrix.Translation(V((0, 0, .136))))
    # üst çene + dişler
    k.tube([(-.085, 1.56, .07), (-.06, 1.552, .115), (0, 1.548, .132), (.06, 1.552, .115), (.085, 1.56, .07)], [.016, .018, .018, .018, .016], KEMIK, 8, 3)
    for i in range(10):
        a = lerp(-.95, .95, i / 9)
        q = V((sin(a) * .085, 1.535, cos(a) * .075 + .06))
        k.box(q, (.017, .03, .016), KEMIK, Matrix.Rotation(-a, 4, "Y") if False else None)
    out.append(k)
    g = P("Head__T2_goz", "Head"); g.xf = SKX; g.mir = True   # "_goz": oyunda yanan göz malzemesi
    c0 = V((.052, 1.648, .136)); g.xf = SKX @ Matrix.Translation(c0) @ Matrix.Rotation(math.radians(16), 4, "Z") @ Matrix.Translation(-c0)
    g.sph(c0, (.022, .009, .008), GOZ, 10, 6)
    out.append(g)
    j = P("Head__T2_cene", "Head"); j.xf = SKX
    j.tube([(-.11, 1.6, -.01), (-.1, 1.52, .03), (-.07, 1.485, .09), (0, 1.47, .125), (.07, 1.485, .09), (.1, 1.52, .03), (.11, 1.6, -.01)],
           [.016, .02, .022, .024, .022, .02, .016], KEMIK, 9, 3, sq=2.6)
    for i in range(9):
        a = lerp(-.85, .85, i / 8)
        j.box(V((sin(a) * .08, 1.51, cos(a) * .07 + .055)), (.016, .026, .015), KEMIK)
    out.append(j)
    return out


def iskelet(face=0):
    out = kafatasi(face)
    # boyun
    n = P("Neck__T2_boyun", "Neck")
    for i in range(4):
        y = lerp(1.43, 1.53, i / 3)
        n.lathe([(.022, -.012), (.034, -.006), (.034, .006), (.022, .012)], KEMIK, 10, o=(0, y, -.04))
        n.spike((0, y, -.06), (0, -.2, -1), .04, .012, KEMIK, flat=.5)
    out.append(n)
    # omurga + kaburga + göğüs kemiği (UpperChest / Chest / Spine)
    for bone, y0, y1, cnt in (("Spine", .95, 1.13, 3), ("Chest", 1.15, 1.29, 3), ("UpperChest", 1.31, 1.42, 2)):
        s = P(bone + "__T2_omurga", bone)
        for i in range(cnt):
            y = lerp(y0, y1, i / max(1, cnt - 1))
            s.lathe([(.024, -.022), (.034, -.016), (.036, 0), (.034, .016), (.024, .022)], KEMIK, 10, o=(0, y, -.085))
            s.spike((0, y, -.11), (0, -.4, -1), .05, .016, KEMIK, flat=.5)
            for sx in (1, -1): s.spike((sx * .03, y, -.09), (sx, 0, -.25), .04, .012, KEMIK, flat=.6)
        out.append(s)
    r = P("Chest__T2_kaburga", "Chest"); r.mir = True
    for i in range(6):
        t = i / 5
        y = lerp(1.385, 1.07, t); R = [.11, .145, .165, .17, .165, .15][i]; Rz = R * .95
        pts = []
        for kk in range(8):
            u = kk / 7; a = lerp(math.radians(168), math.radians(16 + 10 * t), u)
            pts.append((sin(a) * R, y - .05 * u * u + .02 * sin(u * pi), cos(a) * Rz + .0))
        r.tube(pts, [(.009, .016)] * 7 + [(.007, .012)], KEMIK, 8, 3, up=(0, 1, 0), sq=2.6)
    out.append(r)
    st = P("Chest__T2_gogus", "Chest")
    st.tube([(0, 1.4, .155), (0, 1.3, .175), (0, 1.17, .17), (0, 1.1, .15)], [(.026, .012), (.03, .013), (.026, .012), (.012, .01)], KEMIK, 8, 3, up=(0, 0, 1), sq=3)
    out.append(st)
    # köprücük: boyundan omuza uzun çubuk, uçlarında topuz
    for side, sx in (("Left", 1), ("Right", -1)):
        cl = P(side + "Shoulder__T2_kopruck", side + "Shoulder")
        cl.tube([(sx * .02, 1.41, .07), (sx * .08, 1.425, .05), (sx * .15, 1.41, -.0)], [.014, .016, .02], KEMIK, 8, 3)
        cl.sph((sx * .15, 1.405, -.01), .028, KEMIK, 10, 6)
        sc = P(side + "Shoulder__T2_kurek", side + "Shoulder")   # kürek kemiği (arkada üçgen levha)
        sc.slab([(0, 0), (.09, .02), (.03, -.12)], .012, KEMIK, Matrix.Translation(V((sx * .05, 1.39, -.12))) @ (Matrix.Scale(-1, 4, (1, 0, 0)) if sx < 0 else Matrix.Identity(4)))
        out += [cl, sc]
        # kol kemiği
        ua = P(side + "UpperArm__T2_kol", side + "UpperArm")
        a, b = jp(side + "UpperArm"), jp(side + "LowerArm")
        ua.tube([a + V((sx * .02, 0, 0)), a.lerp(b, .5), b - V((sx * .02, 0, 0))], [(.036, .036), (.025, .025), (.033, .033)], KEMIK, 9, 3)
        ua.sph(a + V((sx * .02, 0, 0)), .048, KEMIK, 10, 6); ua.sph(b - V((sx * .025, 0, 0)), (.038, .044, .044), KEMIK, 10, 6)
        out.append(ua)
        la = P(side + "LowerArm__T2_onkol", side + "LowerArm")
        a, b = jp(side + "LowerArm"), jp(side + "Hand")
        for dz in (.014, -.014):
            la.tube([a + V((sx * .02, 0, dz)), a.lerp(b, .5) + V((0, 0, dz * .6)), b + V((-sx * .015, 0, dz))], [(.018, .018), (.013, .013), (.018, .018)], KEMIK, 8, 3)
        out.append(la)
        h = P(side + "Hand__T2_el", side + "Hand")
        hb = jp(side + "Hand")
        h.box(hb + V((sx * .02, 0, -.03)), (.04, .03, .05), KEMIK)
        for f in FINGERS[1:]:   # tarak kemikleri
            q = jp(side + f + "Proximal"); h.tube([hb + V((sx * .03, 0, (q.z - hb.z) * .5)), q - V((sx * .006, 0, 0))], [.007, .006], KEMIK, 6, 2)
        out.append(h)
        for f in FINGERS:
            segs = ["Metacarpal", "Proximal", "Distal"] if f == "Thumb" else ["Proximal", "Intermediate", "Distal"]
            for i, sg in enumerate(segs):
                bn = side + f + sg
                if bn not in J: continue
                a = jp(bn)
                nx = side + f + segs[i + 1] if i + 1 < len(segs) else None
                b = jp(nx) if nx else a + (a - jp(J[bn][0])).normalized() * .022
                fp = P(bn + "__T2_parmak", bn)
                fp.tube([a, a.lerp(b, .5), b], [.0065, .0045, .006], KEMIK, 6, 2)
                fp.sph(b, .0062, KEMIK, 6, 4)
                out.append(fp)
    return out


# ================================================================== 3. İNSANSI
# Anime (Madara / Shisui / Sasuke yarım Susanoo): kaslı üst gövde, kalın trapez, kubbe omuzda sarmal çizgi, ön kolda plaka,
# pençeli dev el, uzun burunlu maske yüz (tengu), arkaya yatan alev saçı; bel yere gömülü, alt kenar alevlere dağılır.
def dil(p, base, d, L, w, role=ANA, bend=(0, 0, 0), flat=.32):
    """sert kenarlı alev dili: dipte geniş, uçta iğne, uca doğru kıvrılan"""
    p.spike(base, d, L, w, role, bend=bend, flat=flat, seg=6)


TOR = [(.92, .19, .13, .13, 0), (1.0, .20, .15, .13, 0), (1.1, .215, .16, .14, 0), (1.2, .25, .18, .15, 0), (1.3, .30, .205, .16, -.01),
       (1.38, .33, .20, .16, -.02), (1.44, .27, .16, .14, -.03), (1.49, .13, .095, .095, -.035)]
def tor_ring(y, n=24, out=0.0):
    for a_, b_ in zip(TOR, TOR[1:]):
        if y <= b_[0]:
            t = max(0, (y - a_[0]) / (b_[0] - a_[0])); t = t * t * (3 - 2 * t)
            rx, rf, rb, cz = [lerp(a_[i], b_[i], t) for i in (1, 2, 3, 4)]; break
    else:
        rx, rf, rb, cz = TOR[-1][1:]
    pts = []
    for k in range(n):
        a = TAU * k / n; s_, c_ = sin(a), cos(a); m = (abs(s_) ** 2.4 + abs(c_) ** 2.4) ** (-1 / 2.4)
        pts.append(V((s_ * m * (rx + out), y, cz + c_ * m * ((rf if c_ > 0 else rb) + out))))
    return pts


def insansi_govde(T="T3", alev=True):
    out = []
    g = P("Chest__%s_govde" % T, "Chest")
    g.loft([tor_ring(lerp(.9, 1.49, i / 13)) for i in range(14)], ANA)
    g.mir = True
    g.sph((.115, 1.335, .16), (.13, .085, .07), ANA, 14, 8)                       # göğüs kası
    g.tube([(.02, 1.27, .2), (.1, 1.262, .205), (.19, 1.29, .17), (.24, 1.34, .1)], [.008] * 4, ACIK, 5, 3)   # göğüs alt çizgisi
    for i, y in enumerate((1.18, 1.10, 1.02)):                                    # karın dilimleri
        g.tube([(.012, y, .176 - i * .006), (.06, y - .006, .172 - i * .006), (.11, y + .004, .158 - i * .006)], [.007] * 3, ACIK, 5, 3)
    g.tube([(.0, 1.49, -.02), (.11, 1.47, -.03), (.21, 1.43, -.02)], [(.06, .05), (.07, .055), (.05, .04)], ANA, 10, 3)   # trapez
    g.mir = False
    g.tube([(0, 1.43, .175), (0, 1.25, .205), (0, .97, .165)], [.007] * 3, ACIK, 5, 3)  # orta çizgi
    out.append(g)
    if not alev:
        return out + kollar(T)
    # bel alevi: yere gömülü alt kenar dillere dağılır
    f = P("Hips__%s_alev" % T, "Hips")
    for k in range(18):
        a = TAU * k / 18 + .1 * sin(k * 2.3)
        r = tor_ring(1.0)[int(k / 18 * 24) % 24]
        d = (r - V((0, 1.0, 0))); d.y = 0; d = d.normalized()
        L = .16 + .14 * rnd(k, 3)
        yan = V((-d.z, 0, d.x)) * (.5 if k % 2 else -.5)
        dil(f, V((r.x, 1.0 + .03 * rnd(k, 1), r.z)), d * .45 + V((0, 1, 0)), L, .07, ANA, bend=d * .3 + yan, flat=.26)
    out.append(f)
    return out + kollar(T)


def kollar(T="T3"):
    out = []
    for side, sx in (("Left", 1), ("Right", -1)):
        sh = P(side + "Shoulder__%s_omuz" % T, side + "Shoulder")
        c = V((sx * .2, 1.405, -.02))
        sh.sph(c, (.11, .115, .115), ANA, 16, 10)
        pts = []                                                                   # omuz sarmalı
        for k in range(22):
            t = k / 21; an = t * TAU * 1.6; q = .1 * (1 - t * .85)
            pts.append(c + V((sx * (.03 + .08 * (1 - (q / .1) ** 2) ** .5), sin(an) * q * 1.05, cos(an) * q * 1.05)))
        sh.tube(pts, [.006] * 22, ACIK, 5, 2)
        for k in range(4):                                                          # omuzdan yükselen alev
            b0 = c + V((sx * (.02 + .03 * k), .09, -.06 + .04 * k))
            dil(sh, b0, (sx * .25, 1, -.2), .14 + .06 * rnd(k, 7), .035, ANA, bend=(sx * .2, 0, -.15))
        out.append(sh)
        ua = P(side + "UpperArm__%s_kol" % T, side + "UpperArm")
        a, b = jp(side + "UpperArm"), jp(side + "LowerArm")
        ua.tube([a + V((sx * .02, 0, 0)), a.lerp(b, .35) + V((0, .01, .01)), a.lerp(b, .7), b], [(.085, .08), (.092, .086), (.075, .072), (.066, .064)], ANA, 14, 3)
        ua.tube([a.lerp(b, .25) + V((0, .0, .085)), a.lerp(b, .62) + V((0, .0, .078))], [.006, .006], ACIK, 5, 2)
        ua.sph(b, (.07, .066, .066), ANA, 12, 8)
        out.append(ua)
        la = P(side + "LowerArm__%s_onkol" % T, side + "LowerArm")
        a, b = jp(side + "LowerArm"), jp(side + "Hand")
        la.tube([a, a.lerp(b, .3) + V((0, .006, 0)), a.lerp(b, .7), b], [(.07, .066), (.074, .07), (.06, .058), (.046, .044)], ANA, 14, 3)
        out.append(la)
        h = P(side + "Hand__%s_el" % T, side + "Hand")
        hb = jp(side + "Hand")
        h.box(hb + V((sx * .035, 0, -.026)), (.075, .04, .085), ANA)
        out.append(h)
        for fn in FINGERS:
            segs = ["Metacarpal", "Proximal", "Distal"] if fn == "Thumb" else ["Proximal", "Intermediate", "Distal"]
            for i, sg in enumerate(segs):
                bn = side + fn + sg
                if bn not in J: continue
                a = jp(bn)
                nx = side + fn + segs[i + 1] if i + 1 < len(segs) else None
                b = jp(nx) if nx else a + (a - jp(J[bn][0])).normalized() * .024
                fp = P(bn + "__%s_parmak" % T, bn)
                fp.tube([a, b], [.0125, .011], ANA, 8, 2)
                if not nx:                                                          # pençe
                    fp.spike(b - (b - a).normalized() * .004, (b - a).normalized() + V((0, -.35, 0)), .028, .009, KEMIK, flat=.7)
                out.append(fp)
    return out


def tengu_yuz(tier=3):
    out = []
    k = P("Head__T3_bas", "Head")
    c = V((0, 1.645, 0))
    k.lathe([(max(.004, cos(a) * .102), sin(a) * .118) for a in [lerp(-pi / 2, pi / 2, i / 11) for i in range(12)]], ANA, 20, o=c, sz=1.06)
    k.sph((0, 1.625, .055), (.088, .1, .06), ANA, 16, 9)                           # maske yüz
    k.spike((0, 1.632, .112), (0, -.18, 1), .2, .026, ANA, bend=(0, -.25, 0), flat=.85)   # tengu burnu
    k.mir = True
    k.tube([(.012, 1.668, .118), (.05, 1.684, .118), (.092, 1.70, .09)], [.012, .013, .008], ANA, 7, 3)   # çatık kaş
    k.tube([(.075, 1.6, .1), (.098, 1.63, .06), (.104, 1.67, .0)], [.01, .009, .006], ACIK, 5, 3)        # elmacık çizgisi
    k.mir = False
    k.slab([(-.05, 0), (-.03, -.012), (0, -.02), (.03, -.012), (.05, 0), (.03, -.004), (0, -.009), (-.03, -.004)], .02, KOYU,
           Matrix.Translation(V((0, 1.583, .118))))                                # sırıtan ağız
    for i in range(6):
        x = lerp(-.038, .038, i / 5)
        k.spike((x, 1.583 - .002, .124), (0, -1, .1), .012, .004, KEMIK, flat=.6)
    for i in range(7):                                                              # arkaya yatan alev saçı
        x = lerp(-.075, .075, i / 6)
        L = .22 + .1 * (1 - abs(x) / .075)
        dil(k, (x, 1.74 - abs(x) * .4, .02 - abs(x) * .3), (x * 3, .8, -.75), L, .04, ANA, bend=(0, .2, -.4), flat=.38)
    out.append(k)
    g = P("Head__T3_goz", "Head")
    for sx in (1, -1):
        c0 = V((sx * .042, 1.66, .118))
        g.xf = Matrix.Translation(c0) @ Matrix.Rotation(sx * math.radians(18), 4, "Z") @ Matrix.Translation(-c0)
        g.sph(c0, (.024, .009, .01), GOZ, 10, 6)
    out.append(g)
    return out


# ================================================================== çıkış / önizleme
def zirhli(T):
    """Kademe 4 (Zırhlı) / 5 (Mükemmel): ayakta tam beden. Animede: kalın göğüs zırhı (dō) yatay plakalarla, belden dizlere
    plaka etek (kusazuri), uyluk ve incik plakaları, ayakta kalın zırh çizme; Mükemmel'de etek daha uzun, yüksek yaka ve göğüs arması."""
    mk = T == "T5"
    out = insansi_govde(T, alev=False)
    # leğen + kalça
    p = P("Hips__%s_legen" % T, "Hips")
    p.loft([[V((q.x * (1 - .2 * (1 - i / 5)), lerp(.74, .95, i / 5), q.z * (1 - .25 * (1 - i / 5)))) for q in tor_ring(.92)] for i in range(6)], ANA)
    out.append(p)
    # göğüs zırhı: gövdeyi saran yatay plaka şeritleri
    d = P("Chest__%s_do" % T, "Chest")
    ys = [.94, 1.02, 1.1, 1.18, 1.26] + ([1.34] if mk else [])
    for i, y in enumerate(ys):
        d.loft([[q + V((0, -.002, 0)) for q in tor_ring(y, out=.018)], tor_ring(y + .07, out=.026), tor_ring(y + .075, out=.012)], PLAKA if i % 2 == 0 else ANA, cap=False)
        d.loft([tor_ring(y + .066, out=.03), tor_ring(y + .078, out=.03)], ACIK, cap=False)
    if mk:   # yüksek yaka ve göğüste üç tomoe arma
        d.loft([[V((q.x * 1.25, 1.47 + .12 * i, q.z * 1.25 - .02)) for q in tor_ring(1.47)] for i in range(2)], PLAKA, cap=False)
        d.ring((0, 1.31, .235), .05, (.008, .006), ACIK, ax=(0, 0, 1), seg=20, rs=4)
        for k in range(3):
            a = TAU * k / 3; d.sph((sin(a) * .025, 1.31 + cos(a) * .025, .238), (.014, .014, .008), ACIK, 8, 5)
    out.append(d)
    # kusazuri: belden sarkan yedi kavisli plaka, her biri 3-4 sıra
    ks = P("Hips__%s_kusazuri" % T, "Hips")
    n = 7; L = .42 if mk else .32
    for k in range(n):
        a = lerp(-2.6, 2.6, k / (n - 1)) if k != n // 2 else 0
        a = TAU * k / n
        dirv = V((sin(a), 0, cos(a)))
        for j in range(3 + mk):
            y0 = .93 - j * L / (3 + mk) * .85
            def fn(u, v, a=a, y0=y0, j=j):
                aa = a + (u - .5) * .78
                rad = .25 + .11 * (1 - v) * (j + 1) / (3 + mk) + .03 * j
                return V((sin(aa) * rad, y0 - (1 - v) * L / (3 + mk) * 1.15, cos(aa) * rad * .82 + .01))
            ks.plate(fn, 4, 3, .014, PLAKA if j % 2 == 0 else ANA, trim=ACIK, tw=.12)
    out.append(ks)
    for side, sx in (("Left", 1), ("Right", -1)):
        a, b, c, t = jp(side + "UpperLeg"), jp(side + "LowerLeg"), jp(side + "Foot"), jp(side + "Toes")
        ul = P(side + "UpperLeg__%s_uyluk" % T, side + "UpperLeg")
        ul.tube([a + V((sx * .005, .02, 0)), a.lerp(b, .3), a.lerp(b, .7), b], [(.13, .125), (.135, .13), (.105, .1), (.08, .078)], ANA, 14, 3)
        ul.plate(lambda u, v, a=a, b=b: a.lerp(b, .25 + .6 * v) + V((sx * (u - .5) * .17, 0, .095 + .02 * sin(u * pi))), 4, 4, .014, PLAKA, trim=ACIK, tw=.14)   # haidate
        out.append(ul)
        ll = P(side + "LowerLeg__%s_incik" % T, side + "LowerLeg")
        ll.tube([b, b.lerp(c, .3) + V((0, 0, -.012)), b.lerp(c, .8), c], [(.08, .078), (.092, .09), (.062, .06), (.052, .05)], ANA, 14, 3)
        ll.sph(b + V((0, 0, .055)), (.06, .065, .04), PLAKA, 12, 7)                                   # diz kapağı
        ll.plate(lambda u, v, b=b, c=c: b.lerp(c, .1 + .82 * v) + V((sx * (u - .5) * .13, 0, .07 + .03 * sin(u * pi) - .02 * v)), 3, 5, .014, PLAKA, trim=ACIK, tw=.14)   # suneate
        out.append(ll)
        ft = P(side + "Foot__%s_ayak" % T, side + "Foot")
        ft.tube([c + V((0, .01, -.07)), c + V((0, -.04, .02)), t + V((0, -.055, .05))], [(.06, .06), (.065, .05), (.05, .03)], PLAKA, 10, 3)
        for k in (-1, 0, 1):
            ft.spike(t + V((k * .025, -.06, .07)), (k * .2, -.1, 1), .04, .012, KEMIK, flat=.7)
        out.append(ft)
    if mk:   # omuzlardan geriye doğru yükselen büyük alev dilleri (Mükemmel)
        bk = P("UpperChest__T5_alev", "UpperChest")
        for k in range(7):
            x = lerp(-.24, .24, k / 6)
            dil(bk, V((x, 1.42, -.12)), (x * 1.2, 1, -.6), .22 + .1 * (1 - abs(x) / .24), .05, ANA, bend=(x * .5, 0, -.3))
        out.append(bk)
    return out


def kanat():
    """Mükemmel Susanoo kanatları (Madara / Sasuke): sırttan çıkan iki büyük kanat, her biri katmanlı uzun tüy-kılıç dilleri."""
    out = []
    w = P("UpperChest__5_kanat", "UpperChest")
    for sx in (1, -1):
        root = V((sx * .1, 1.36, -.16))
        bone = [root, root + V((sx * .3, .22, -.14)), root + V((sx * .7, .38, -.2)), root + V((sx * 1.05, .3, -.22))]
        w.tube(bone, [.04, .035, .025, .012], ANA, 10, 3)
        for row, (ln, wd) in enumerate(((.62, .06), (.48, .05), (.34, .045))):
            for k in range(9 - row * 2):
                t = (k + .5) / (9 - row * 2)
                i = min(2, int(t * 3)); f = t * 3 - i; base = bone[i].lerp(bone[i + 1], f) + V((0, -.02 * row, .02 * row))
                dv = V((sx * (.15 + .5 * t), -1, -.2)).normalized()
                dil(w, base, dv, ln * (.6 + .5 * t), wd, ANA if row != 1 else PLAKA, bend=(sx * .25, .1, -.1), flat=.18)
    out.append(w)
    return out


def build(tier, face=0):
    if tier == 1: return kaburga()
    if tier == 2: return iskelet(face)
    if tier == 3: return insansi_govde()
    if tier == 4: return zirhli("T4")
    if tier == 5: return zirhli("T5")
    if tier == 9: return kanat()
    return []


def run():
    scene(); arm = armature()
    for t in TIERS:
        parts = build(t)
        objs = [p.obj(None, arm) for p in parts]
        print("KADEME", t, "parça", len(parts), "üçgen", sum(p.tris() for p in parts))
        if "--goster" in ARGS:
            pose(arm, {})
            sz = 2.6 if t == 1 else 2.2
            tgt = (0, 1.1, 0) if t == 1 else (0, 1.2, 0)
            if t >= 3: sz, tgt = 1.6, (0, 1.3, 0)
            if t >= 4: sz, tgt = 2.4, (0, 1.0, 0)
            paths = []
            for yw in (0, 35, 90, 180):
                pp = os.path.join(OUT, "render", "anime_t%d_%d.png" % (t, yw)); shot(pp, tgt, sz, yw, 6, (520, 620), (.12, .12, .16)); paths.append(pp)
            sheet(paths, os.path.join(OUT, "render", "anime_t%d.png" % t), 4)
        if "--cikar" in ARGS:
            ad = "anime_kanat" if t == 9 else "anime_t%d" % t
            p = export(objs, None, ad)
            import shutil; shutil.copy2(p, os.path.join(GODOT_OUT, ad + ".glb"))
        for o in objs: bpy.data.objects.remove(o)


if __name__ == "__main__":
    run()
