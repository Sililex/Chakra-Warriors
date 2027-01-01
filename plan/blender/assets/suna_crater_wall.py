"""B-S3 Krater duvarı modülü (tabakalı kumtaşı), uç uca eklenir (X boyunca 24 m; iki ucun kesiti birebir aynı).
Kaynak: refs/suna/Sunagakure.jpg, refs/suna/extra/Sunagakure_2.png (köyü saran açık kum rengi dik kaya çanağı: yatay
tabaka çizgileri, kenarı kırık düz sırt, yer yer dikey koyu yarıklar, içe doğru basamaklanan kademeler),
refs/suna/wall/Gaara_lost_control.png (gece: köyün arkasında kat kat kaya duvar).
Plan §3.2: iç yüzde 3 sıra kaya-ev sekisi (K2), sırtta devriye yolu (K3, +60 m). Orijin = modülün iç yüz dibi ortası;
iç yüz (köy tarafı) −Y'ye bakar, sırt +60 m'de düz ve yürünür.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _suna_kit as S

NAME = "suna_crater_wall"
root, G = S.setup(NAME)
RM = S.rock_mats()
W, H, DEPTH = 24.0, 60.0, 34.0
TERR = (14.0, 28.0, 42.0)      # seki kotları (kaya-ev cepheleri bunlara dizilir)
SEKI = 3.0                     # seki derinliği (2 m yürüme + cephe payı)


def inset(z):
    y = 0.22 * z                                  # ~77° genel eğim
    for t in TERR:
        if z >= t:
            y += SEKI
    return y


cracks = [(-6.5, 0, 13.5, 1.2), (7.0, 28, 41.5, 1.0), (2.0, 44, 60, 1.4), (-9.0, 30, 40, 0.8)]
hollows = [(4.0, 3, 9, 3.2, 1.6), (-3.0, 17, 24, 3.6, 1.8), (8.0, 46, 54, 2.8, 1.5), (-7.5, 50, 56, 2.4, 1.2)]
layers = S.strata(G, RM, W, H, DEPTH, inset, seed=7, cracks=cracks, hollows=hollows, breaks=TERR)
print("LAYERS", len(layers), [round(z0, 1) for z0, z1, b in layers])

G.flush()
S.box_uv(root, scale=6.0)
S.report(root)
S.cam_scale(1.45)
K.finish(root, NAME, views=((30, 14), (-140, 18), (0, 6)))
