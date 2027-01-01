"""B-A2 dev boru modülleri (çap 3 m, perçinli levha ekleri) — üç glb: ame_giant_pipe_straight / _elbow / _outlet.
Kaynak: refs/ame/Amegakure.png + Pain_s_Tower.png (kalın, kelepçeli, pas lekeli yeşilimsi gri borular; kulelerden çıkıp
aşağı kıvrılır), Hidden_Doorway_Technique.png (beton duvara giren borular). Plan §7 B-A2 "kulelerden göle".
Mantık: düz modül iki ucunda bağlantı flanşı (komşu modüle / kule bileziğine cıvatalanır), ortada göl dibinden beton ayak +
çelik beşik taşır; dirsek modülü gölden (temel bileziği) dik yükselip yataya döner, ucunda flanş; ağız modülü kule duvarına
beton bilezikle girer, dışarı çıkıp iki dirsekle göle iner ve açık ağızdan göle su döker. Boru sırtı yürünür (-col).
Hareket: düz/dirsek: levha ekinden sızan damla göle düşer (sıçrama halkası); ağız: dökülen su perdesi + köpük çizgileri +
çarpma halkaları. Orijin: düz = boru ortası altında göl yüzü (z=0), dirsek = dik bacak ekseni göl yüzünde, ağız = duvar yüzü."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _ame_kit as AK
from mathutils import Vector

R = 1.5
ZP = 8.0          # boru ekseni (K1)


def seams_along(root, p, pts, rnd, every=3.0, skip_ends=1.0):
    """Düz parçalar boyunca perçinli levha ekleri + pas lekeleri."""
    objs, rust = [], []
    P = [Vector(q) for q in pts]
    for a, b in zip(P[:-1], P[1:]):
        L = (b - a).length; d = (b - a).normalized()
        n = int((L - 2 * skip_ends) / every)
        for k in range(n + 1):
            if n <= 0:
                break
            c = a + d * (skip_ends + (L - 2 * skip_ends) * k / max(n, 1))
            AK.rivet_ring(root, "sm%d" % len(objs), c, d, R, p, objs, n=16)
        if L > 2:
            rust.append(((a + b) / 2, R, d))
    if rust:
        AK.rust_spots(root, "rs", rust, p, rnd, objs, n=10 * len(rust))
    return objs


def flat(o):
    for pl in o.data.polygons:
        pl.use_smooth = False
    return o


def flange(root, p, c, ax, objs, name):
    c = Vector(c); ax = Vector(ax).normalized()
    objs.append(PH.pipe(root, name, c - ax * 0.15, c + ax * 0.15, R + 0.22, p["iron"], segs=24))
    AK.rivet_ring(root, name + "_b", c, ax, R + 0.2, p, objs, n=12, mat=p["iron"])


def saddle(root, p, x, zc, name, objs, bed=-3.0, conc=True):
    """Beton ayak (göl dibinden) + çelik beşik (iki yan levha borunun alt yarısını sarar)."""
    top = zc - R * 0.55
    if conc:
        K.box(root, name + "_pier", (x, 0, (bed + top - 0.3) / 2), (1.8, 2.6, top - 0.3 - bed), p["conc"], col=True)
        objs.append(K.box(root, name + "_wet", (x, 0, 0.3), (1.84, 2.64, 1.0), p["wet"]))
    prof = [(-R - 0.3, top - 0.35), (R + 0.3, top - 0.35)]
    for k in range(0, 13):
        a = math.radians(-20 + 220 * k / 12) if False else math.pi * (1.0 - k / 12)   # sağdan sola alt yarım çember
        y = (R + 0.02) * math.cos(a); z = zc - (R + 0.02) * math.sin(a)
        prof.append((y, z))
    prof = [(-R - 0.3, top - 0.35), (R + 0.3, top - 0.35), (R + 0.3, zc)] + [((R + 0.02) * math.cos(math.pi * k / 12), zc - (R + 0.02) * math.sin(math.pi * k / 12)) for k in range(13)] + [(-R - 0.3, zc)]
    for s in (-0.45, 0.45):
        objs.append(K.side_prism(root, "%s_pl%d" % (name, int(s * 10)), prof, x + s - 0.04, x + s + 0.04, p["steel"]))
    objs.append(K.box(root, name + "_base", (x, 0, top - 0.45), (1.3, 3.6, 0.2), p["steel"]))
    objs.append(PH.pipe(root, name + "_strap", (x, 0, zc), (x + 0.12, 0, zc), R + 0.05, p["iron"], segs=24))


def santiye(root, p, objs, xe=6.0, uzak_uc=False):
    """2026-12-29 kullanıcı: "hiçbir yere bağlanmayan boruların çevresine merdiven, sanki çalışma varmış gibi". Hat uzatılıyor: boş ucu saran
    boru iskele + kalas döşeme, açık çelik merdiven, altta takozda bekleyen yeni halka, takım sandığı, branda, fener."""
    PO, PL, x0, x1, Y, ZD, ZT = p["tin"], p["plank"], xe - 1.9, xe + 1.5, 2.45, 6.1, 9.6
    lam = K.mat("M_ame_is_lambasi", (1.0, 0.78, 0.42), emit=(1.0, 0.62, 0.25)); tur = K.mat("M_ame_is_turuncu", (0.72, 0.36, 0.14), rough=0.8)
    pp = lambda n, a, b, r=0.055, m=PO: objs.append(PH.pipe(root, n, a, b, r, m, segs=6))
    X = (x0, x1)
    for i, x in enumerate(X):
        for s in (-1, 1):
            K.box(root, "isk_ayak%d%d" % (i, s), (x, s * Y, ZT / 2 - 0.4), (0.12, 0.12, ZT + 0.8), PO, col=True)
            objs.append(K.box(root, "isk_pabuc%d%d" % (i, s), (x, s * Y, 0.05), (0.6, 0.6, 0.12), PL))
        for z in (3.45, ZD - 0.12, ZD + 0.55, ZD + 1.1): 
            if i or z < ZD: pp("isk_en%d_%d" % (i, int(z * 10)), (x, -Y - 0.2, z), (x, Y + 0.2, z))
        pp("isk_ust%d" % i, (x, -Y - 0.2, ZT - 0.1), (x, Y + 0.2, ZT - 0.1))
    for s in (-1, 1):
        for z in (3.45, ZD - 0.12, ZT - 0.1): pp("isk_boy%d_%d" % (s, int(z * 10)), (x0 - 0.25, s * Y, z), (x1 + 0.25, s * Y, z))
        for z in (ZD + 0.55, ZD + 1.1): pp("isk_kork%d_%d" % (s, int(z * 10)), (x0 if s > 0 else x0 + 1.15, s * Y, z), (x1, s * Y, z), 0.04)
        pp("isk_cap%da" % s, (x0, s * (Y + 0.08), 0.3), (x1, s * (Y + 0.08), 3.45), 0.04); pp("isk_cap%db" % s, (x1, s * (Y + 0.08), 3.45), (x0, s * (Y + 0.08), ZD - 0.12), 0.04)
    pp("isk_cap_on", (x1 + 0.08, -Y, 3.45), (x1 + 0.08, Y, ZD - 0.12), 0.04)
    rnd = random.Random(7); n = 15                                                                       # kalas döşeme: uçları kaçık
    for k in range(n):
        y = -Y + 0.17 + (2 * Y - 0.34) * k / (n - 1); a, b = rnd.uniform(0, 0.25), rnd.uniform(0, 0.25)
        objs.append(K.box(root, "kalas%d" % k, ((x0 - a + x1 + b) / 2, y, ZD + rnd.uniform(-0.012, 0.012)), (x1 - x0 + a + b, 0.3, 0.07), PL, rot=(0, 0, rnd.uniform(-0.01, 0.01))))
    K.box(root, "doseme-colonly", ((x0 + x1) / 2, 0, ZD - 0.03), (x1 - x0, 2 * Y, 0.12), PL)
    # açık çelik merdiven: borunun yanından döşemeye
    ya, yb, xa, xb = -Y - 1.05, -Y - 0.12, x0 + 0.9 - 6.0, x0 + 0.9; N = 24; ym = (ya + yb) / 2
    for i, y in enumerate((ya, yb)):
        objs.append(PH.beam(root, "mer_kiris%d" % i, (xa, y, 0.0), (xb, y, ZD), 0.07, 0.26, p["steel"]))
        for k in range(5): t = k / 4; pp("mer_dikme%d%d" % (i, k), (xa + (xb - xa) * t, y, ZD * t), (xa + (xb - xa) * t, y, ZD * t + 1.0), 0.03)
        pp("mer_el%d" % i, (xa, y, 1.0), (xb, y, ZD + 1.0), 0.035)
    for k in range(1, N): t = k / N; objs.append(K.box(root, "basamak%d" % k, (xa + (xb - xa) * t, ym, ZD * t), (0.27, yb - ya, 0.045), p["grate"]))
    objs.append(K.box(root, "sahanlik", (xb + 0.45, ym, ZD), (0.95, yb - ya, 0.07), p["grate"])); K.box(root, "sahanlik2-colonly", (xb + 0.45, ym, ZD - 0.03), (0.95, yb - ya + 0.2, 0.12), PL)
    o = PH.beam(root, "merdiven_c", (xa - 0.1, ym, -0.1), (xb, ym, ZD), yb - ya, 0.08, PL); o.name = "merdiven-colonly"
    for y in (ya, yb): pp("mer_ayak%d" % int(y * 100), (xa + 4.0, y, -0.4), (xa + 4.0, y, ZD * 4.0 / 6.0 - 0.1), 0.05)
    pp("sah_kork", (xb + 0.9, ya, ZD), (xb + 0.9, ya, ZD + 1.0), 0.03); pp("sah_kork2", (xb, ya, ZD + 1.0), (xb + 0.9, ya, ZD + 1.0), 0.035); pp("sah_kork3", (xb + 0.9, ya, ZD + 1.0), (xb + 0.9, yb, ZD + 1.0), 0.035)
    # boru ağzı açık: içi karanlık (kör kapak sökülmüş)
    objs.append(flat(K.cyl(root, "agiz", (xe + 0.012, 0, ZP), R - 0.14, 0.02, p["win_dark"], segs=24, axis='X')))
    # iskelenin altında takoz üstünde takılacak yeni halka
    cx, zc = (x0 + x1) / 2, R + 0.38
    lp = A.lathe(root, "yeni_halka", [(R - 0.12, 0.0), (R + 0.04, 0.0), (R + 0.04, 1.7), (R - 0.12, 1.7), (R - 0.12, 0.0)], p["apipe"], segs=24, cap=False, smooth=False); lp.rotation_euler = (0, math.pi / 2, 0); lp.location = (cx - 0.85, 0, zc); objs.append(lp)
    for q in (-0.75, 0.75): objs.append(PH.pipe(root, "halka_fl%d" % int(q * 10), (cx + q - 0.09, 0, zc), (cx + q + 0.09, 0, zc), R + 0.12, p["iron"], segs=24)) if False else objs.append(_bilezik(root, cx + q, zc, p))
    for q in (-0.55, 0.55):
        objs.append(K.box(root, "takoz%d" % int(q * 10), (cx + q, 0, 0.14), (0.28, 2.9, 0.3), PL))
        for s in (-1, 1): objs.append(K.box(root, "kama%d%d" % (int(q * 10), s), (cx + q, s * 0.95, 0.46), (0.26, 0.42, 0.4), PL, rot=(s * 0.5, 0, 0)))
    K.box(root, "halka-colonly", (cx, 0, zc), (1.7, 2.2, 2 * R), PL)
    # döşemenin üstü: takım sandığı, cıvata kovası, korkulukta branda, asılı fenerler
    objs.append(K.box(root, "sandik", (xe + 0.85, 1.75, ZD + 0.24), (0.42, 0.8, 0.36), tur)); objs.append(K.box(root, "sandik_k", (xe + 0.85, 1.75, ZD + 0.45), (0.46, 0.84, 0.07), p["iron"]))
    objs.append(K.cyl(root, "kova", (xe + 0.9, -1.7, ZD + 0.22), 0.17, 0.36, p["tin"], segs=10, r2=0.21))
    objs.append(K.box(root, "branda", ((x0 + x1) / 2 + 0.3, Y + 0.05, ZD + 0.62), (1.7, 0.05, 1.0), p["tarp"], rot=(0.05, 0, 0.0))); objs.append(K.box(root, "branda2", ((x0 + x1) / 2 + 0.3, Y - 0.1, ZD + 1.13), (1.7, 0.32, 0.05), p["tarp"]))
    for x, y in ((x1, -Y), (x0, Y)):
        pp("fener_ip%d" % int(x * 10), (x + 0.12, y, ZT - 0.1), (x + 0.12, y, ZT - 0.75), 0.015); objs.append(K.box(root, "fener%d" % int(x * 10), (x + 0.12, y, ZT - 0.95), (0.2, 0.2, 0.32), lam)); objs.append(K.box(root, "fener_k%d" % int(x * 10), (x + 0.12, y, ZT - 0.75), (0.28, 0.28, 0.07), p["iron"]))
    if uzak_uc:   # düz borunun öbür ucu: brandayla sarılı ağız + boruya dayalı açık merdiven
        objs.append(flat(K.cyl(root, "ort", (-xe + 0.02, 0, ZP), R + 0.3, 0.75, p["tarp"], segs=14, axis='X', r2=R + 0.2))); objs.append(PH.pipe(root, "ort_ip", (-xe + 0.12, 0, ZP), (-xe + 0.2, 0, ZP), R + 0.33, tur, segs=14))
        a0, a1 = Vector((-xe + 1.4, R + 2.6, 0)), Vector((-xe + 1.4, R + 0.12, ZP + 1.1))
        for q in (-0.3, 0.3): objs.append(PH.beam(root, "el_mer%d" % int(q * 10), a0 + Vector((q, 0, 0)), a1 + Vector((q, 0, 0)), 0.07, 0.1, PL))
        for k in range(1, 22): c = a0.lerp(a1, k / 22); pp("el_bas%d" % k, c + Vector((-0.3, 0, 0)), c + Vector((0.3, 0, 0)), 0.028, PL)


def _bilezik(root, x, zc, p):
    o = A.lathe(root, "halka_b%d" % int(x * 100), [(R + 0.02, 0.0), (R + 0.17, 0.0), (R + 0.17, 0.16), (R + 0.02, 0.16), (R + 0.02, 0.0)], p["iron"], segs=24, cap=False, smooth=False)
    o.rotation_euler = (0, math.pi / 2, 0); o.location = (x - 0.08, 0, zc); return o


def build(variant):
    NAME = "ame_giant_pipe_" + variant
    K.reset()
    root = K.root(NAME)
    p = AK.pal()
    an = KK.Anim(root, NAME)
    rnd = random.Random(len(variant) * 13)
    objs = []
    if variant == "straight":
        pts = [(-6.0, 0, ZP), (6.0, 0, ZP)]
        o = A.tube(root, "pipe", [Vector(q) for q in pts], R, p["apipe"], segs=24)
        o.name = "pipe-col"
        objs += seams_along(root, p, pts, rnd, every=3.0, skip_ends=1.5)
        for s in (-1, 1):
            flange(root, p, (s * 5.85, 0, ZP), (1, 0, 0), objs, "fl%d" % s)
            if s < 0: objs.append(flat(K.cyl(root, "blind%d" % s, (s * 6.02, 0, ZP), R + 0.18, 0.04, p["iron"], segs=24, axis='X')))   # taşıma kapağı (montajda sökülür)
        saddle(root, p, 0.0, ZP, "sad", objs)
        santiye(root, p, objs, 6.0, True)
        # sızan ek: alt tarafta x=3 ekinden damla göle
        objs.append(K.box(root, "leak", (3.0, 0, ZP - R + 0.02), (0.25, 0.5, 0.06), p["wet"]))
        KK.Drips(an, p).add((3.0, 0.0, ZP - R - 0.03), 0.0, n=2, k=1, phase=0.1, r=0.04)
        AK.lake_ctx(NAME, half=14)
        aim = (3.0, 0, 4.0)
    elif variant == "elbow":
        pts = [(0, 0, -1.0), (0, 0, ZP), (6.0, 0, ZP)]
        o, path = AK.elbow(root, "pipe", pts, R, p, mat=p["apipe"], bend=R * 2.0, flanges=False, segs=24, n=10)
        o.name = "pipe-col"
        objs += seams_along(root, p, [(0, 0, -1.0), (0, 0, ZP - 3.0)], rnd, every=3.0, skip_ends=1.6)
        objs += seams_along(root, p, [(3.0, 0, ZP), (6.0, 0, ZP)], rnd, every=1.4, skip_ends=0.8)
        flange(root, p, (5.85, 0, ZP), (1, 0, 0), objs, "fl")
        santiye(root, p, objs, 6.0)
        # temel bileziği (göl dibine oturan beton yaka) + dirseği tutan çapraz payanda
        K.cyl(root, "collar", (0, 0, -1.2), R + 0.6, 3.6, p["conc"], segs=24, col=True)
        objs.append(K.cyl(root, "collar_wet", (0, 0, 0.3), R + 0.63, 1.0, p["wet"], segs=24, cap=False))
        objs.append(PH.beam(root, "strut", (R + 0.5, 0, 0.6), (4.2, 0, ZP - R - 0.05), 0.3, 0.3, p["steel"]))
        objs.append(PH.pipe(root, "strut_band", (4.1, 0, ZP), (4.3, 0, ZP), R + 0.05, p["iron"], segs=24))
        objs.append(K.box(root, "strut_foot", (R + 0.5, 0, 0.6), (0.6, 0.6, 0.6), p["iron"]))
        KK.Drips(an, p).add((0.0, -R - 0.03, 4.0), 0.0, n=2, k=1, phase=0.3, r=0.035)
        objs.append(K.box(root, "leak", (0, -R - 0.01, 4.4), (0.4, 0.04, 0.8), p["wet"]))
        AK.lake_ctx(NAME, half=14)
        aim = (2.0, 0, 3.5)
    else:   # outlet
        ZT, ZL, XM = 10.0, 4.5, 10.0
        pts = [(0.0, 0, ZT), (5.0, 0, ZT), (5.0, 0, ZL), (XM - 0.5, 0, ZL)]
        o, path = AK.elbow(root, "pipe", pts, R, p, mat=p["apipe"], bend=R * 1.9, flanges=False, segs=24, n=10)
        o.name = "pipe-col"
        objs += seams_along(root, p, [(0.8, 0, ZT), (2.0, 0, ZT)], rnd, every=1.0, skip_ends=0.1)
        objs += seams_along(root, p, [(8.0, 0, ZL), (9.0, 0, ZL)], rnd, every=1.0, skip_ends=0.1)
        # kule duvar bileziği (arka yüzü x=0 düzlemi: kule cephesine oturur)
        K.box(root, "wall_collar", (0.45, 0, ZT), (0.9, 4.6, 4.6), p["conc_dk"], col=True)
        for s in (-1, 1):
            for t in (-1, 1):
                objs.append(PH.pipe(root, "anchor%d%d" % (s, t), (0.88, s * 1.9, ZT + t * 1.9), (1.0, s * 1.9, ZT + t * 1.9), 0.1, p["iron"], segs=6))
        flange(root, p, (1.05, 0, ZT), (1, 0, 0), objs, "flw")
        # açık ağız: kalın dudak halkası + içte karanlık
        lip = A.lathe(root, "mouth_lip", [(R - 0.12, 0.0), (R + 0.16, 0.0), (R + 0.16, 0.55), (R - 0.12, 0.55), (R - 0.12, 0.0)], p["iron"], segs=24, cap=False, smooth=False)
        lip.rotation_euler = (0, math.pi / 2, 0); lip.location = (XM - 0.55, 0, ZL)
        objs.append(K.cyl(root, "mouth_dark", (XM - 0.45, 0, ZL), R - 0.1, 0.04, p["win_dark"], segs=24, axis='X'))
        objs.append(K.box(root, "mouth_moss", (XM - 0.2, 0, ZL - R + 0.06), (0.6, 1.6, 0.1), p["moss"]))
        objs.append(lip)
        # su: borunun alt yarısından taşan perde (yatay 2,4 m/sn) -> göl
        mouth = Vector((XM, 0, ZL - R * 0.55))
        apts = AK.arc_pts(mouth, (1, 0), 2.4, 0.0, n=10)
        K.box(root, "mouth_water", (XM - 0.6, 0, ZL - R * 0.62), (1.2, 2.2, 0.35), p["water"])
        AK.pour(an, root, "pour", apts, 1.9, 0.3, p, side=(0, 1, 0), nb=4, per_lane=4, k=4, wob=0.6,
                lanes=[(-0.7, 1.0), (-0.25, 1.2), (0.2, 0.9), (0.65, 1.1)], slen=0.45, swid=0.06)
        imp = apts[-1]
        AK.splash(an, root, "spl", (imp.x, -0.5, 0.01), p, n=3, k=2, r=0.7)
        AK.splash(an, root, "spr", (imp.x + 0.3, 0.55, 0.01), p, n=3, k=3, r=0.55)
        # ayak + beşik alt yatay parçada; dik iniş kule cephesine kelepçeli kolla
        saddle(root, p, 7.5, ZL, "sad", objs)
        objs.append(PH.beam(root, "arm", (0.0, 0, 7.0), (5.0 - R - 0.02, 0, 7.0), 0.25, 0.25, p["steel"]))
        objs.append(PH.pipe(root, "arm_band", (5.0, 0, 6.9), (5.0, 0, 7.1), R + 0.05, p["iron"], segs=24))
        objs.append(K.box(root, "arm_plate", (0.05, 0, 7.0), (0.1, 0.8, 0.8), p["iron"]))
        # bağlam: kule cephesi dilimi (glb dışı)
        c = PH.ctx_root(NAME)
        K.box(c, "_ctx_wall", (-1.5, 0, 6.0), (3.0, 14.0, 22.0), p["conc"])
        AK.lake_ctx(NAME, half=16, cx=6.0)
        aim = (8.5, 0, 3.0)
    KK.merge(root, "details", objs)
    an.build()
    if variant == "outlet":     # arka açı kule duvarının arkasında kalmasın
        _orig = K.finish
        def _f(r, n, video=True, views=((35, 22), (75, 16), (10, 62)), res=(1280, 720)):
            return _orig(r, n, video=video, views=views, res=res)
        K.finish = _f
    KK.finish(root, NAME, an, check_frames=(0, 60, 120, 180), view=(30, 14), zoom=0.55, aim=aim)
    if variant == "outlet":
        K.finish = _orig


_args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for v in ([a for a in _args if not a.startswith("--")] or ["straight", "elbow", "outlet"]):
    build(v)
