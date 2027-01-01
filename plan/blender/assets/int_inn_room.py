"""İç mekân: Han (ryokan) — OYUNUN MEVCUT ÖLÇÜSÜ: interiors.gd _inn W 12, D 11, H 3,4 tek kat (CW03 "inn" 22 x 16 x 3,4 iki kat
hedef; fark rapora). Oyundaki noktalar: kabul bankosu (-3, 3,0) 2,8 m, han sahibi (-3, 3,8), etkileşim (-3, 2,1), banko arkası anahtar
panosu (-3, 1,9, 3,9), sağda shoji bölmeli misafir odası (bölme x 0,6, d 3,1..9,1; tatami; 3 futon x 1,2 / 2,8 / 4,4 , d 6,0), lobi
alçak masa (-3, 7,5) + iki minder (-3,9 / -2,1), oturan yolcu (-3,9 , 7,5), bitki (-5,4 , 10,4), parşömen arka duvar (-3), fenerler
(-4,5 / 0 / 4,5 , d 5,5). CW03 kitleri: 'counter', 'futon' x3 (özel alan -> 12 cm bölme + 1,35 m sürgü boşluğu + sürgü kanadı 'door'),
'low' + 2 'pad', 'chest' (bagaj), 'plant'.
Sabit ayrıntı: anahtar panosu artık iki ayaklı çerçevede (oyunda havada duruyordu), kancalarda anahtar + ahşap etiket; her futonun
başucunda andon (yatağın yanında ışık). Yaşam: kakemono 宿, takvim, şemsiyelik, lobi masasında çay takımı, noren.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cw03 as C
import _life as Lf
from _cw03 import I, K, A

NAME = "int_inn_room"
W, D, H = 12.0, 11.0, 3.4
zones = [(0, "0A", "Kabul", "counter", -6.0, 0.6, 0.0, 5.0, 0.0, 0.0), (0, "0B", "Lobi", "low", -6.0, 0.6, 5.0, 11.0, 0.0, 5.0),
         (0, "0C", "Misafir odası", "futon", 0.6, 6.0, 3.1, 11.0, 0.6, 4.2), (0, "0D", "Giriş sağ", "bench", 0.6, 6.0, 0.0, 3.1, 0.6, 3.1)]
furn = [(0, "0A", "counter", -3.0, 3.0, 0.0, 0), (0, "0B", "low", -3.0, 7.5, 0.0, 0), (0, "0B", "pad", -3.9, 7.5, 0.0, 90),
        (0, "0B", "pad", -2.1, 7.5, 0.0, 270), (0, "0B", "plant", -5.4, 10.4, 0.0, 0), (0, "0D", "chest", 4.8, 0.6, 0.0, 0),
        (0, "0D", "plant", 5.5, 2.5, 0.0, 0)]
for k in range(3):
    furn.append((0, "0C", "futon", 1.6 + k * 1.5, 6.3, 0.0, 0))
lights = [(0, "0A", -4.5, 5.5, H - 0.6, "ana aday"), (0, "0B", -1.5, 5.5, H - 0.6, "gölgesiz / dekor"), (0, "0C", 3.3, 6.0, H - 0.6, "gölgesiz / dekor")]
P = C.manual(zones, furn, lights)


def extra(root, mv, M, hide_up):
    wood = K.mat("M_wood_dark", (0.40, 0.27, 0.16)); brass = K.mat("M_brass", (0.75, 0.62, 0.30), rough=0.35, metal=0.7)
    tag = K.mat("M_wood_light", (0.70, 0.54, 0.36)); paper = K.mat("M_andon_glow", (1.0, 0.92, 0.75), emit=(1.0, 0.85, 0.6))
    # anahtar panosu: iki ayak + çerçeve, 8 kanca, anahtar + numaralı ahşap etiket (oyunun pano noktası: (-3, 1,9, 3,9))
    BX, BD = -3.0, 3.9
    for s in (-1, 1):
        K.box(root, "keyb_leg_%d" % s, (BX + s * 0.85, BD, 1.15), (0.06, 0.06, 2.3), wood)
    K.box(root, "keyboard", (BX, BD, 1.9), (1.6, 0.04, 0.8), wood)
    I.colonly(root, "keyboard", (BX, BD, 1.15), (1.8, 0.1, 2.3))
    for k in range(8):
        x = BX - 0.6 + (k % 4) * 0.4
        z = 2.1 - (k // 4) * 0.35
        K.cyl(root, "key_hook_%d" % k, (x, BD - 0.04, z), 0.006, 0.05, brass, segs=5, axis='Y')
        if k not in (2, 5):   # iki oda dolu: anahtarı yok
            K.box(root, "key_%d" % k, (x, BD - 0.06, z - 0.07), (0.015, 0.006, 0.09), brass)
            K.box(root, "key_tag_%d" % k, (x, BD - 0.06, z - 0.15), (0.05, 0.012, 0.08), tag)
    # bankoda kayıt defteri + fırça
    K.box(root, "ledger", (-3.0, 2.95, 1.02), (0.5, 0.35, 0.04), K.mat("M_ledger", (0.92, 0.90, 0.85)))
    # misafir odası: her futonun başucunda andon (başucu ışığı)
    for k in range(3):
        x = 1.6 + k * 1.5 + 0.62
        d = 7.1
        for c in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            K.box(root, "andon_%d_l%d%d" % (k, c[0], c[1]), (x + c[0] * 0.12, d + c[1] * 0.12, 0.3), (0.025, 0.025, 0.6), wood)
        K.box(root, "andon_%d_shade" % k, (x, d, 0.38), (0.22, 0.22, 0.36), paper)
        K.box(root, "andon_%d_top" % k, (x, d, 0.6), (0.27, 0.27, 0.02), wood)
    # lobi: çay takımı, kakemono 宿 (oyun: parşömen x -3), takvim, şemsiyelik, noren
    Lf.tea_set(root, "tea", -3.0, 7.5, 0.37, 0)
    I.kakemono(root, mv, "kakemono", -3.0, D, 2.75, text="宿", w=0.5, h=1.1)
    Lf.calendar(Lf.wall(root, "cal", "L", 1.6, W, D), "cal", z=1.6)
    Lf.umbrella_stand(root, "umb", -1.4, 0.3)
    I.noren(root, mv, "noren", 0.0, 0.24, 2.33, 3, 0.55, 0.6, K.mat("M_cloth_navy", (0.20, 0.28, 0.52), rough=0.95),
            m_band=K.mat("M_cloth_white", (0.93, 0.92, 0.88)), m_rod=tag, text=" 宿 ", m_text=K.mat("M_cloth_white", (0.93, 0.92, 0.88)), text_size=0.28)


C.build(NAME, P, W, D, H, extra=extra, style=dict(wall=(0.90, 0.84, 0.70), floor=(0.48, 0.34, 0.22), ceil=(0.55, 0.42, 0.28)),
        cams=[((-0.3, 0.5, 1.6), (-3.0, 9.0, 1.0), 16), ((5.2, 9.8, 1.6), (2.0, 4.5, 0.4), 16), ((-5.4, 10.3, 1.7), (-1.0, 2.0, 1.0), 18)],
        video=((0.0, 0.5, 1.6), (-1.0, 4.5, 1.6), (-3.0, 9.0, 1.0), (2.0, 7.0, 0.6), 16))
