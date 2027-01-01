"""Konoha "Aranıyor" panosu (5 x 3 x 4 m): taş ayaklı iki ahşap dikme, aralarında çerçeveli tahta pano, üstte yağmur
saçaklı küçük beşik çatı (kiremit sıralı). Panoda üst üste binmiş kâğıt ilanlar (ince 3B levhalar, yazı yok; bazıları
kırmızı kenarlı "aranıyor" kâğıdı biçiminde, çivi başlı). Üst kenarından çivili birkaç gevşek ilan rüzgârda kıpırdar
(4 sn döngü). Önde alçak taş zemin.
Kaynak: refs/konoha/_sheet (Ichiraku sokağı: duvara asılı kâğıt ilanlar, saçak), refs/konoha_kat/Yamanaka_s_flower_shop
(sağdaki duvar ilanı + kiremit saçak).
Orijin = ön kenar ortası zemin, giriş -Y.
"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _konoha_house_kit as H

NAME = "konoha_bounty_board"
K.reset()
root = K.root(NAME)
p = H.P()
paper_y = K.mat("M_paper_old", (0.90, 0.84, 0.66))
red = p["cloth_red"]
rnd = random.Random(11)

K.box(root, "slab", (0, 0, 0.05), (5.0, 3.0, 0.1), p["stone"], col=True)
PX = 2.1
for s in (-1, 1):
    K.box(root, "foot%d" % s, (s * PX, 0, 0.25), (0.45, 0.45, 0.3), p["stone_dk"], col=True)
    K.box(root, "post%d" % s, (s * PX, 0, 2.05), (0.2, 0.2, 3.3), p["wood"], col=True)
    H.beam(root, "brace%d" % s, (s * PX, 0.0, 2.95), (s * (PX - 0.55), 0.0, 3.56), 0.1, 0.1, p["wood_dk"])
# pano: tahta kalaslar + çerçeve
BZ0, BZ1 = 0.85, 2.95
K.box(root, "board", (0, 0, (BZ0 + BZ1) / 2), (2 * PX - 0.2, 0.08, BZ1 - BZ0), p["wood"], col=True)
for i in range(7):
    K.box(root, "plank%d" % i, (0, -0.045, BZ0 + 0.15 + i * (BZ1 - BZ0 - 0.3) / 6), (2 * PX - 0.25, 0.01, 0.02), p["wood_dk"])
for nm, c, sz in (("frT", (0, -0.03, BZ1 + 0.05), (2 * PX - 0.1, 0.14, 0.12)), ("frB", (0, -0.03, BZ0 - 0.05), (2 * PX - 0.1, 0.14, 0.12))):
    K.box(root, nm, c, sz, p["wood_dk"])
K.box(root, "tray", (0, -0.15, BZ0 - 0.08), (2 * PX - 0.3, 0.25, 0.04), p["wood_dk"])
# çatı (yağmur saçağı)
H.gable_roof(root, "roof", -2.5, 2.5, -0.95, 0.95, 3.15, 0.75, kind="orange", pal=p, axis='X', spacing=0.26, thick=0.1)
K.box(root, "ridgeBeam", (0, 0, 3.62), (2 * PX + 0.4, 0.16, 0.16), p["wood_dk"])
# ilanlar: katmanlı, hafif dönük
y = -0.05
for i in range(26):
    w = rnd.uniform(0.32, 0.6); h = rnd.uniform(0.42, 0.7)
    x = rnd.uniform(-PX + 0.2 + w / 2, PX - 0.2 - w / 2)
    z = rnd.uniform(BZ0 + 0.1 + h / 2, BZ1 - 0.1 - h / 2)
    y -= 0.0025
    rot = (0, rnd.uniform(-0.08, 0.08), 0)
    wanted = i % 4 == 0
    K.box(root, "note%d" % i, (x, y, z), (w, 0.004, h), paper_y if i % 3 else p["paper"], rot=rot)
    if wanted:
        # kırmızı kenar (aranıyor kâğıdı) + resim yeri çerçevesi
        K.box(root, "noteR%d" % i, (x, y - 0.003, z + h / 2 - 0.05), (w * 0.9, 0.003, 0.05), red, rot=rot)
        K.box(root, "noteR2_%d" % i, (x, y - 0.003, z - h / 2 + 0.05), (w * 0.9, 0.003, 0.05), red, rot=rot)
        K.box(root, "notePic%d" % i, (x, y - 0.003, z + 0.03), (w * 0.55, 0.003, h * 0.4), p["stone"], rot=rot)
    K.cyl(root, "pin%d" % i, (x, y - 0.01, z + h / 2 - 0.04), 0.015, 0.02, p["metal"], segs=6, axis='Y')
# gevşek (üstten çivili) ilanlar: kıpırdar
for i, (x, z, w, h) in enumerate(((-1.3, 2.6, 0.45, 0.6), (0.4, 2.2, 0.5, 0.55), (1.45, 2.75, 0.4, 0.62), (-0.4, 1.55, 0.42, 0.5))):
    yy = y - 0.01 - i * 0.004
    c = H.cloth(root, "loose%d_cloth" % i, (x, yy, z), w, h, paper_y if i % 2 else p["paper"], axis='X', nx=3, nz=4, thick=0.003)
    H.wave(c, axis='X', amp=0.035, periods=2, phase=i * 1.3, sway_deg=-5.0)
    K.cyl(root, "lpin%d" % i, (x, yy - 0.012, z - 0.03), 0.018, 0.02, p["metal"], segs=6, axis='Y')

H.finalize_anim(NAME)
H.shift(root, 0.0, 1.5)
H.bevel_some(0.01, min_dim=1.5)
K.finish(root, NAME, video="--novideo" not in sys.argv)
H.report_tris(root)
