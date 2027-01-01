"""Elektrik hattı UÇ direği (prop_power_pole_end) + KÖŞE direği (prop_power_pole_corner), zincirlenebilir.
Mantık: hattın bittiği / döndüğü direkte teller tam çekme yükü taşır -> pin değil GERGİ izolatör dizisi (3 disk + kıskaç)
hat yönüne bakar, direği hatta doğru çeken kuvveti TERS yöndeki gergi teli karşılar: tel direk tepesinden eğik iner,
fırdöndüyle gerilir, kazık (ankraj çubuğu) telin doğrultusunda toprağa girer, ucu toprak altında beton blokta.
Gergi telinin insan boyundaki kısmı sarı koruyucuyla örtülü. Direk dibi 1,5 m gömülü, toprak tümseği + taş takoz.
Uç direk: hat +X'e gider (boş wire_b); _in sürümü: hat +X'ten gelip biter (boş wire_a; telefon teli öbür yanda). Teller kıskaçtan geri dönüp kablo başlıklarına (pothead) iner, oradan kablo
koruma borusunda direk boyunca yer altına girer (hat havada kesik kalmaz). Telefon teli uç kutusuna iner, kutudan boru.
Köşe direği: gelen hat +Y'den (boş wire_a), giden hat +X'e (wire_b); iki travers (yarım geçme bindirme), iki gergi teli
(-X ve -Y; _r sürümü gelen -Y'den, sağa dönüş), karşılıklı teller kıskaçlardan sarkık atlama telleriyle birbirine bağlı (akım köşeyi döner).
Orijin = direk dibi zemin. Çarpışma: direk (-col) + gergi korumaları (-colonly).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
import _power_kit as P
from mathutils import Vector as V


def dead_end_set(root, m, d, tag, span_h=None):
    """d: hattın gittiği yön (2B). Travers d'ye dik, gergi dizileri d yönüne. Tel uç noktalarını döndürür (ad -> nokta)
    ve bağlantı boşunun yerini."""
    d = V((d[0], d[1], 0)).normalized()
    sh = d if span_h is None else V((span_h[0], span_h[1], 0)).normalized()   # açıklığın akış yönü (tel adları buna göre)
    left = V((-d.y, d.x, 0))
    arm = K.box(root, "xarm" + tag, (0, 0, 0), (0.1, 1.9, 0.1), m["arm"])
    arm.location = (0, 0, P.CZ); arm.rotation_euler = (0, 0, math.atan2(d.y, d.x))
    for s in (-1, 1):
        A.pipe(root, "xbrace%s%d" % (tag, s), tuple(-d * 0.09 + V((0, 0, P.CZ - 0.62))), tuple(left * s * 0.62 + V((0, 0, P.CZ - 0.05))), 0.02, m["steel"], segs=5)
    ends = {}
    x0 = 0.13
    for nm, off in P.WIRE_OFF:
        if nm == "tel":
            continue
        base = P.world_off((0, off[1], off[2]), (sh.x, sh.y)) + V((0, 0, P.CZ))
        if nm == "C":   # direk tepesi gergi kulağı
            K.box(root, "top_bracket" + tag, tuple(base + d * 0.08), (0.2, 0.08, 0.06), m["steel"], rot=(0, 0, math.atan2(d.y, d.x)))
        A.pipe(root, "bolt_%s%s" % (nm, tag), tuple(base), tuple(base + d * x0), 0.013, m["steel"], segs=5)
        ends[nm] = P.strain_string(root, "str_%s%s" % (nm, tag), tuple(base + d * x0), d, m)
    fwd = (ends["L"] - V((0, 0, P.CZ))).dot(d)
    # telefon teli: direkten çapraz kol, ucunda gergi makarası (telin bittiği yer, ileri ofset 0)
    tp = P.world_off((0, -0.30, -1.86), (sh.x, sh.y)) + d * fwd + V((0, 0, P.CZ))
    A.pipe(root, "tel_arm" + tag, (0, 0, tp.z - 0.05), (tp.x, tp.y, tp.z - 0.05), 0.018, m["steel"], segs=5)
    A.lathe(root, "tel_spool" + tag, [(0.04, -0.05), (0.03, -0.03), (0.028, 0.0), (0.03, 0.03), (0.04, 0.05)], m["ins"], segs=10, center=tuple(tp))
    ends["tel"] = tp
    P.guy(root, m, (-d.x, -d.y), z_top=P.CZ - 0.2, tag=tag)
    return ends, V((0, 0, P.CZ)) + d * fwd


def build(name, mode):
    """mode: 'out' (hat buradan +X'e başlar, wire_b), 'in' (hat +X'ten gelip burada biter, wire_a),
    'corner' (gelen +Y'den, giden +X'e: sola dönüş), 'corner_r' (gelen -Y'den, giden +X'e: sağa dönüş)."""
    K.reset()
    root = K.root(name)
    m = P.mats()
    m_plate = K.mat("M_metal_plate", (0.80, 0.82, 0.80), rough=0.5, metal=0.3)
    P.pole(root, m)
    K.box(root, "plate", (0.0, 0.155, 2.0), (0.14, 0.012, 0.22), m_plate)
    if mode == "in":
        eb, wb = dead_end_set(root, m, (1, 0), "_b", span_h=(-1, 0))
        P.empty(root, "wire_a", tuple(wb))
    else:
        eb, wb = dead_end_set(root, m, (1, 0), "_b")
        P.empty(root, "wire_b", tuple(wb))
    if mode.startswith("corner"):
        # ikinci travers aynı hizada, birinciyle yarım geçme bindirme (gerçek direklerde civatalı çapraz travers)
        sy = 1 if mode == "corner" else -1
        ea, wa = dead_end_set(root, m, (0, sy), "_a", span_h=(0, -sy))
        P.empty(root, "wire_a", tuple(wa))
        # atlama telleri: aynı adlı (gelen açıklığın L'si giden açıklığın L'sine) teller, direkten uzak sarkık eğri
        for nm in ("L", "R", "C", "tel"):
            a = ea[nm]; b = eb[nm]
            mid = (a + b) / 2
            hz = V((mid.x, mid.y, 0))
            hz = (hz.normalized() if hz.length > 1e-3 else V((0.7, 0.7 * sy, 0)).normalized()) * max(0.5, hz.length * 1.15)
            mid = V((hz.x, hz.y, min(a.z, b.z) - (0.15 if nm in ("C", "tel") else 0.32)))
            A.tube(root, "jumper_" + nm, _sag3(a, mid, b), P.WIRE_R[nm] * 0.9, m["wire"], segs=4)
    else:
        # uç: teller kıskaçtan geri döner, pothead'lere, oradan yer altına
        X = -0.16
        A.pipe(root, "riser", (X, 0.0, P.CZ - 0.95), (X, 0.0, -0.3), 0.05, m["steel"], segs=8)
        for z in (1.2, 3.0, 4.8, 6.4):
            K.box(root, "riser_clamp%d" % int(z * 10), (X + 0.04, 0.0, z), (0.14, 0.16, 0.05), m["steel"])
        K.box(root, "pot_bracket", (-0.3, 0, P.CZ - 0.8), (0.08, 1.6, 0.08), m["steel"])
        A.pipe(root, "pot_arm", (0, 0, P.CZ - 0.8), (-0.3, 0, P.CZ - 0.8), 0.03, m["steel"], segs=6)
        for nm in ("L", "C", "R"):
            e = eb[nm]
            y = 0.0 if abs(e.y) < 0.1 else math.copysign(0.65, e.y)
            ph = V((-0.3, y, P.CZ - 0.67))
            K.cyl(root, "pothead_" + nm, tuple(ph), 0.05, 0.18, m["ins"], segs=8)
            for j in range(3):
                K.cyl(root, "pot_skirt_%s%d" % (nm, j), tuple(ph + V((0, 0, -0.06 + j * 0.06))), 0.075, 0.015, m["ins"], segs=8)
            A.tube(root, "pcable_" + nm, [V((X, 0.0, P.CZ - 0.95)), V((-0.3, y * 0.6, P.CZ - 0.95)), ph + V((0, 0, -0.1))], 0.014, m["wire"], segs=4)
            A.tube(root, "pjump_" + nm, _sag3(ph + V((0, 0, 0.09)), V(((ph.x + e.x) / 2, (ph.y + e.y) / 2, max(ph.z, e.z) + 0.35)), e - V((0.04, 0, 0))), 0.008, m["wire"], segs=4)
        tp = eb["tel"]
        sg = 1 if tp.y > 0 else -1
        A.tube(root, "tel_down", [tp, V((0.14, sg * 0.24, tp.z - 0.2)), V((0.14, sg * 0.2, tp.z - 0.6)), V((0.14, sg * 0.2, 3.0))], 0.007, m["wire"], segs=4)
        K.box(root, "tel_box", (0.14, sg * 0.22, 2.8), (0.12, 0.18, 0.3), K.mat("M_trafo_grey", (0.55, 0.58, 0.60), rough=0.5, metal=0.4))
        A.pipe(root, "tel_conduit", (0.14, sg * 0.22, 2.64), (0.14, sg * 0.22, -0.3), 0.02, m["steel"], segs=6)
    K.bevel_all(0.006)
    K.finish(root, name, views=((35, 18), (-120, 14), (20, 55)))


def _sag3(a, mid, b, n=10):
    """a -> mid -> b arası yumuşak eğri (karesel Bezier)."""
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(a * (1 - t) ** 2 + mid * 2 * t * (1 - t) + b * t * t)
    return out


for _n, _m in (("prop_power_pole_end", "out"), ("prop_power_pole_end_in", "in"), ("prop_power_pole_corner", "corner"), ("prop_power_pole_corner_r", "corner_r")):
    build(_n, _m)
