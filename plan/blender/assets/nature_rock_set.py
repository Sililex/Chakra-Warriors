"""Anime kaya seti: 4 kaya (0,5 / 1,1 / 1,9 / 3,2 m). Kaynak: refs/trees/_sheet.jpg (Son Vadi, Ölüm Ormanı kayaları):
büyük düz yüzler, keskin kenar, gri-kahve ton, ÜST (yağmur alan, nemli) yüzlerde yosun. Mantık: her kaya yüksekliğinin
%12'si kadar zemine gömülü (düz taban görünmez), çarpışma = görselin kendisi (-col). Statik (hareketli parça yok)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import _nature as N

NAME = "rock_set"
K.reset()
root = K.root(NAME)
m_rock = K.mat_tex("M_ground_rock", "ground_rock")
m_moss = K.mat_tex("M_moss", "ground_grass", normal=False, tint=(0.66, 0.74, 0.50))
specs = [  # ad, boyut (x,y,z), tohum, konum, dönüş, kesim, alt bölüm
    ("rock_s", (0.55, 0.45, 0.38), 3, (-3.2, 0, 0), 0.4, 6, 1),
    ("rock_m", (1.2, 1.0, 0.8), 8, (-1.8, 0.2, 0), 1.1, 7, 2),
    ("rock_l", (2.0, 1.7, 1.4), 15, (0.4, 0, 0), 2.0, 8, 2),
    ("rock_xl", (3.4, 2.8, 2.4), 21, (3.8, 0.3, 0), 0.7, 9, 2),
]
tris = {}
for nm, sz, sd, loc, rz, cuts, sub in specs:
    o = N.rock_obj(root, nm, sz, sd, loc, rz, m_rock, m_moss, tile=max(sz) * 1.1, cuts=cuts, sub=sub)
    tris[nm] = sum(len(p.vertices) - 2 for p in o.data.polygons)
print("ROCK_TRIS", tris)
K.finish(root, NAME, views=((25, 18), (-140, 22), (10, 65)))
N.closeup(NAME, (3.8, 0.3, 1.0), (2.5, -5.0, 1.8), "close")
