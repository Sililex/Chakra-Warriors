"""Fūrin (rüzgâr çanı): saçak kirişine kancayla asılı cam çan (kırmızı boyalı bant), içinde dil (zetsu), ipin ucunda
kâğıt şerit (tanzaku). Çan hafif, dil daha çok, şerit en çok sallanır (faz gecikmeli zincir). 2 sn kusursuz döngü.
Kaynak: Japon fūrin (cam çan + tanzaku) — Konoha yaz sahnelerindeki saçak süsleri; renk: açık mavi cam, kırmızı desen, krem kâğıt.
Orijin = kancanın altındaki zemin noktası; kanca 2,35 m'de (saçak kiriş parçası dahil). Çarpışma yok.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A

NAME = "wind_chime"
N = 120
K.reset()
root = K.root(NAME)
m_wood = K.mat("M_wood_dark", (0.36, 0.24, 0.15))
m_glass = K.mat("M_glass", (0.72, 0.88, 0.95), rough=0.08)
bsdf = m_glass.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Alpha"].default_value = 0.6
m_glass.surface_render_method = 'BLENDED'
m_red = K.mat("M_paint_red", (0.80, 0.12, 0.10), rough=0.3)
m_paper = K.mat("M_paper_cream", (0.95, 0.91, 0.80), rough=0.9)
m_string = K.mat("M_string_red", (0.75, 0.15, 0.12))
m_iron = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)

HZ = 2.35
K.box(root, "eave_beam", (0, 0, HZ + 0.1), (0.7, 0.12, 0.14), m_wood)
K.bevel_all(0.01)
A.pipe(root, "hook", (0, 0, HZ + 0.03), (0, 0, HZ - 0.01), 0.004, m_iron, segs=5)

BT = HZ - 0.05      # çan tepesi
BH, BR = 0.075, 0.042
bell = A.lathe(root, "bell", [(BR, BT - BH), (BR * 0.98, BT - BH * 0.7), (BR * 0.85, BT - BH * 0.35), (BR * 0.6, BT - BH * 0.1), (0.0, BT)], m_glass, segs=16, cap=False)
# kalınlık: iç kabuk (ters normaller lathe recalc ile dışa bakar; ikinci kabuk biraz küçük)
inner = A.lathe(root, "bell_in", [(BR - 0.003, BT - BH + 0.001), (BR * 0.98 - 0.003, BT - BH * 0.7), (BR * 0.85 - 0.003, BT - BH * 0.35), (BR * 0.6 - 0.003, BT - BH * 0.1 - 0.002), (0.0, BT - 0.004)], m_glass, segs=16, cap=False)
band = A.lathe(root, "band", [(BR * 1.0 + 0.0015, BT - BH * 0.82), (BR * 0.99 + 0.0015, BT - BH * 0.6)], m_red, segs=16, cap=False)
knob = K.cyl(root, "bell_knob", (0, 0, BT + 0.005), 0.008, 0.012, m_red, segs=8)
s0 = A.pipe(root, "str0", (0, 0, HZ - 0.01), (0, 0, BT), 0.0015, m_string, segs=4)
bell_m = A.merge(root, "bell_m", [bell, inner, band, knob, s0])

# dil: çan tepesinden sarkan ip + cam dil diski
CZ = BT - BH * 0.85
s1 = A.pipe(root, "str1", (0, 0, BT - 0.004), (0, 0, CZ - 0.13), 0.0012, m_string, segs=4)
clap = K.cyl(root, "clapper", (0, 0, CZ), 0.012, 0.022, m_glass, segs=10)
clap_m = A.merge(root, "clapper_m", [s1, clap])
# tanzaku: ipin ucundan sarkan kâğıt şerit (gerçek ince kalınlık)
TZ = CZ - 0.13
strip = A.cloth(root, "tanzaku", 0.065, 0.26, 2, 12, [m_paper, m_red], mat_fn=lambda u, v: 1 if 0.10 < v < 0.14 or 0.86 < v < 0.9 else 0,
                origin=(0, 0, TZ), thick=0.003)

rig = A.Rig(root, NAME)
rig.bone("bell", (0, 0, HZ - 0.01), (0, 0, BT - 0.03))
rig.bone("clap", (0, 0, BT - 0.004), (0, 0, TZ), parent="bell")
tz = rig.chain("tz", (0, 0, TZ), (0, 0, -1), 0.26, 3, parent="clap")
rig.done()
rig.bind_rigid(bell_m, "bell")
rig.bind_rigid(clap_m, "clap")
rig.bind_grid(strip, [tz], lambda p: (0.0, (TZ - p.z) / (0.26 / 3)))

def pose(f, ph):
    out = {"bell": (math.radians(3) * math.sin(ph), 0, math.radians(2) * math.sin(2 * ph + 0.6))}
    # dil: çanın içinde, çan çeperine değecek kadar (iç yarıçap ~0,037 / 0,05 m kol -> ~ 9 derece sınırı)
    out["clap"] = (math.radians(7) * math.sin(ph - 0.7) + math.radians(1.5) * math.sin(3 * ph), 0, math.radians(4) * math.sin(2 * ph - 0.4))
    for i, b in enumerate(tz):
        out[b] = (math.radians(10 + 6 * i) * math.sin(ph - 1.2 - 0.7 * i) + math.radians(4) * math.sin(3 * ph - i),
                  math.radians(18) * math.sin(ph + 0.3 * i),        # şerit kendi ekseninde döner
                  math.radians(4 + 2 * i) * math.sin(2 * ph - 0.9 * i))
    return out

rig.animate(N, pose)
A.finish_anim(root, NAME, rig, N, check_frames=(0, 30, 60, 90, 120), view=(30, 8), zoom=0.22, aim=(0, 0, 2.15))
