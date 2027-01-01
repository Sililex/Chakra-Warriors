"""Zincirlenebilir elektrik hattı modülleri için ortak ölçüler + parçalar (prop_power_pole_mid / _end / _span).

Hat düzeni (yerel çerçeve: hat +X yönünde ilerler, sol = +Y, Z yukarı):
- 3 enerji teli + 1 telefon teli. Bağlantı noktası boşları "wire_a" (gelen açıklık) / "wire_b" (giden açıklık)
  orta-alt enerji telinin (dış iki tel hizası, Y=0) yüksekliğinde CZ'dedir. Teller bu boşa göre WIRE_OFF ofsetinde.
- Açıklık (prop_power_span) kökü = başlangıçtaki wire_b noktası, +X yönünde L metre uzanır ve öbür direğin wire_a
  noktasında biter. Ara direkte wire_a / wire_b direk ekseninden +-TIE (bağ teli payı) uzakta: L = direk arası - 2*TIE.
- Direk dibi toprağa BURY metre gömülü (görünmez kısım glb'de kalır; oyunda zemin altında).
"""
import math, bpy
from mathutils import Vector as V
import asset_kit as K
import _prop_anim as A

CZ = 7.86            # dış tellerin (ve boşların) yüksekliği
ARM_Z = 7.60         # ara direk traversi (pin izolatör altı)
POLE_TOP = 8.0
BURY = 1.5
TIE = 0.05
# (ad, ofset (ileri, sol, yukarı)) — wire_a / wire_b boşuna göre
WIRE_OFF = [("L", (0.0, 0.75, 0.0)), ("R", (0.0, -0.75, 0.0)), ("C", (0.0, 0.0, 0.36)), ("tel", (0.0, -0.30, -1.86))]
WIRE_R = {"L": 0.011, "R": 0.011, "C": 0.011, "tel": 0.008}


def mats():
    return dict(
        pole=K.mat("M_wood_pole", (0.40, 0.30, 0.22), rough=0.9),
        arm=K.mat("M_wood_dark", (0.36, 0.24, 0.15)),
        ins=K.mat("M_porcelain", (0.92, 0.92, 0.90), rough=0.25),
        wire=K.mat("M_cable_black", (0.06, 0.06, 0.06), rough=0.5),
        steel=K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6),
        guard=K.mat("M_guy_guard", (0.92, 0.76, 0.18), rough=0.6),
        soil=K.mat("M_soil", (0.30, 0.24, 0.18), rough=1.0),
        conc=K.mat("M_concrete", (0.70, 0.68, 0.63)),
    )


def world_off(off, h):
    """Yerel (ileri, sol, yukarı) ofseti hat yönü h (2B birim) için dünyaya çevir."""
    h = V((h[0], h[1], 0)).normalized()
    left = V((-h.y, h.x, 0))
    return h * off[0] + left * off[1] + V((0, 0, off[2]))


def empty(root, name, loc):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'ARROWS'; e.empty_display_size = 0.3
    K._link(e, root)
    e.location = loc
    return e


def pole(root, m, steps=True):
    """Gömülü ahşap direk + toprak tümseği + taş takozlar (direği toprakta sıkıştıran) + basamak civataları."""
    o = A.lathe(root, "pole", [(0.16, -BURY), (0.15, 0.0), (0.12, POLE_TOP), (0.0, POLE_TOP + 0.05)], m["pole"], segs=12)
    o.name = "pole-col"
    A.lathe(root, "mound", [(0.62, -0.05), (0.5, 0.05), (0.26, 0.12), (0.17, 0.14)], m["soil"], segs=12, cap=False)
    for k in range(4):   # sıkıştırma taşları (yarı gömülü)
        a = k * math.pi / 2 + 0.4
        K.box(root, "wedge%d" % k, (math.cos(a) * 0.34, math.sin(a) * 0.34, 0.03), (0.16, 0.12, 0.1), m["conc"], rot=(0, 0, a))
    if steps:
        for k in range(9):
            z = 2.4 + k * 0.45
            s = 1 if k % 2 else -1
            A.pipe(root, "step%d" % k, (0, 0, z), (0.0, s * 0.3, z), 0.012, m["steel"], segs=4)


def guy(root, m, d, z_top=CZ - 0.35, dist=3.6, tag=""):
    """Gergi teli: direkten d yönüne (2B) eğik iner, gerdirme (fırdöndü) -> kazık (ankraj çubuğu) toprağa eğik girer,
    ucu toprak altında beton ankraj bloğu. Sarı gergi koruyucu teli insan boyunda örter."""
    d = V((d[0], d[1], 0)).normalized()
    top = d * 0.14 + V((0, 0, z_top))
    gp = d * dist + V((0, 0, 0.32))                # kazık ucu (yerden 0,32 m çıkık)
    A.pipe(root, "guy_band" + tag, (0, 0, z_top + 0.04), tuple(top + V((0, 0, 0.04))), 0.02, m["steel"], segs=5)
    tb0 = gp + (top - gp).normalized() * 0.55     # fırdöndü
    A.pipe(root, "guy_wire" + tag, tuple(top), tuple(tb0), 0.009, m["steel"], segs=4)
    tb1 = gp + (top - gp).normalized() * 0.12
    A.pipe(root, "guy_turnbuckle" + tag, tuple(tb0), tuple(tb1), 0.022, m["steel"], segs=6)
    A.pipe(root, "guy_eye" + tag, tuple(tb1), tuple(gp), 0.012, m["steel"], segs=4)
    # kazık: telin doğrultusunda toprağa girer (çekme yönünde), 1,4 m gömülü
    rd = (gp - top).normalized()
    rod_end = gp + rd * 1.6
    A.pipe(root, "guy_rod" + tag, tuple(gp), tuple(rod_end), 0.016, m["steel"], segs=6)
    K.box(root, "guy_anchor" + tag, tuple(rod_end + rd * 0.1), (0.45, 0.45, 0.25), m["conc"])   # toprak altında
    A.lathe(root, "guy_mound" + tag, [(0.32, -0.04), (0.2, 0.05), (0.05, 0.08)], m["soil"], segs=10, center=(gp.x, gp.y, 0), cap=False)
    # koruyucu: telin alt 2 m'si (sarı, yarı silindir yerine tam boru)
    g0 = gp + (top - gp).normalized() * 0.7
    g1 = gp + (top - gp).normalized() * 2.6
    A.pipe(root, "guy_guard" + tag, tuple(g0), tuple(g1), 0.035, m["guard"], segs=8)
    o = K.box(root, "guy_hit" + tag, (0, 0, 0), (0.08, 0.08, (g1 - g0).length), m["guard"])
    o.rotation_euler = (g1 - g0).to_track_quat('Z', 'Y').to_euler(); o.location = (g0 + g1) / 2
    o.name = "guy_hit%s-colonly" % tag
    return gp


def pin_insulator(root, name, base, m):
    """Pin izolatör (ara direk): çelik pim + 2 etekli porselen gövde, tepede tel oluğu. Oluk yüksekliğini döndürür."""
    x, y, z = base
    A.pipe(root, name + "_pin", (x, y, z - 0.02), (x, y, z + 0.08), 0.014, m["steel"], segs=6)
    A.lathe(root, name, [(0.035, 0.06), (0.085, 0.09), (0.06, 0.12), (0.075, 0.15), (0.05, 0.18), (0.045, 0.235), (0.035, 0.26), (0.0, 0.26)],
            m["ins"], segs=12, center=(x, y, z))
    return z + 0.26


def strain_string(root, name, start, h, m, n=3):
    """Gergi (çekme) izolatör dizisi: göz civatası -> n disk -> tel kıskacı, hat yönü h'ye doğru. Uç noktayı döndürür."""
    h = V((h[0], h[1], 0)).normalized()
    s = V(start)
    eye = s + h * 0.07
    A.pipe(root, name + "_eye", tuple(s), tuple(eye), 0.013, m["steel"], segs=4)
    for j in range(n):
        c = eye + h * (0.06 + j * 0.07)
        o = K.cyl(root, "%s_disc%d" % (name, j), (0, 0, 0), 0.062, 0.026, m["ins"], segs=10)
        o.location = c; o.rotation_euler = h.to_track_quat('Z', 'Y').to_euler()
    end = eye + h * (0.06 + n * 0.07)
    A.pipe(root, name + "_link", tuple(eye), tuple(end), 0.008, m["steel"], segs=4)
    cl = K.box(root, name + "_clamp", (0, 0, 0), (0.035, 0.03, 0.11), m["steel"])
    cl.location = end + h * 0.03; cl.rotation_euler = h.to_track_quat('Z', 'Y').to_euler()
    return end + h * 0.08


def tel_bracket(root, name, pt, m, toward):
    """Telefon teli: direkten çıkan kısa kol + makara izolatör; pt = telin oturduğu nokta."""
    p = V(pt)
    t = V((toward[0], toward[1], 0)).normalized()
    A.pipe(root, name + "_arm", (0, 0, p.z - 0.05), tuple(V((p.x, p.y, p.z - 0.05))), 0.018, m["steel"], segs=5)
    A.lathe(root, name + "_spool", [(0.04, -0.05), (0.03, -0.03), (0.028, 0.0), (0.03, 0.03), (0.04, 0.05)], m["ins"], segs=10,
            center=(p.x, p.y, p.z - 0.05 + 0.05 - 0.0))
    return p
