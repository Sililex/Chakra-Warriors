"""Kâğıt fener (aka chōchin): ahşap direk + kol, kolun ucundan iple sarkan kırmızı fener; hafif sallanır (4 sn döngü).
Kaynak: refs/konoha_kat/shop_Ichiraku_Ramen.png (dükkân önü sarkık kâğıt fener: kaburgalı şişkin gövde, siyah üst/alt
kapak), refs/konoha_kat/_sheet.jpg. Kırmızı = Konoha sokak fenerleri. İç ışık yalnız emissive kâğıt.
Orijin = direğin dibi. Çarpışma: direk (-col); fener / ip yok.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A

NAME = "paper_lantern"
N = 240
K.reset()
root = K.root(NAME)
m_wood = K.mat("M_wood_dark", (0.36, 0.24, 0.15))
m_paper = K.mat("M_paper_red_glow", (0.78, 0.07, 0.05), rough=0.7, emit=(0.62, 0.10, 0.04))
m_cap = K.mat("M_lacquer_black", (0.08, 0.07, 0.07), rough=0.4)
m_rope = K.mat("M_rope", (0.55, 0.45, 0.32))
m_stone = K.mat("M_stone", (0.52, 0.49, 0.45))

H = 2.7
K.box(root, "base", (0, 0, 0.06), (0.32, 0.32, 0.12), m_stone, col=True)
K.box(root, "post", (0, 0, H / 2 + 0.06), (0.11, 0.11, H), m_wood, col=True)
K.box(root, "post_cap", (0, 0, H + 0.1), (0.15, 0.15, 0.04), m_wood)
ARM = 0.62
K.box(root, "arm", (ARM / 2, 0, H - 0.05), (ARM + 0.12, 0.08, 0.08), m_wood)
A.pipe(root, "brace", (0.0, 0, H - 0.45), (0.38, 0, H - 0.08), 0.022, m_wood, segs=6)
K.box(root, "arm_end", (ARM + 0.02, 0, H - 0.05), (0.05, 0.1, 0.12), m_wood)
K.bevel_all(0.01)

hx, hz = ARM - 0.04, H - 0.09    # ipin bağlandığı nokta (kol altı)
CORD = 0.22
LH, LR = 0.52, 0.19
lant = A.chochin(root, "lant", (hx, 0, hz - CORD), LH, LR, m_paper, m_cap, ribs=10, segs=18)
cord = A.pipe(root, "cord", (hx, 0, hz), (hx, 0, hz - CORD - 0.01), 0.005, m_rope, segs=5)
hook = A.pipe(root, "hook", (hx, 0, hz + 0.04), (hx, 0, hz - 0.005), 0.007, m_cap, segs=5)
lant_mesh = A.merge(root, "lantern", lant + [cord])

rig = A.Rig(root, NAME)
rig.bone("swing", (hx, 0, hz), (hx, 0, hz - 0.3))
rig.done()
rig.bind_rigid(lant_mesh, "swing")

def pose(f, ph):
    rx = math.radians(4.0) * math.sin(ph) + math.radians(1.5) * math.sin(3 * ph + 0.7)
    rz = math.radians(2.5) * math.sin(2 * ph + 1.1)
    ry = math.radians(6.0) * math.sin(ph + 0.4)    # ip üstünde hafif burulma
    return {"swing": (rx, ry, rz)}

rig.animate(N, pose)
A.finish_anim(root, NAME, rig, N, check_frames=(0, 60, 120, 180, 240), view=(70, 8))
