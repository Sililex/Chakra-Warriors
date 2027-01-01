"""A-M3 Iwa kayaya oyulmuş merdiven modülleri (her yerde kullanılan geçiş). İki modül tek betikte, ayrı glb:
- iwa_carved_stair_straight: tabakalı kaya kütlesinde açılmış 2,2 m genişlik yarıkta 12 rıhtlı düz kol (rıht 0,16,
  basış 0,34) + 2,4 m sahanlık; yanlar kaya duvarı (korkuluk gerekmez), duvarda oyuk içinde asılı fener.
- iwa_carved_stair_turn: sahanlık (2,4 x 2,4) + 90° dönüp +X'te 12 rıhtlı kol; dış köşe kaya duvarı.
Modüller uç uca eklenir: düz kolun sonu (y 6,48, kot 1,92) = dönüşün başlangıcı (orijin). Çarpışma: kaya kendi şekli
(yarık duvarları), basamak gövdeleri katı + eğik yürüme rampası (-colonly).
Kaynak: DUNYA_PLANI §6.2 (A-M3 oyma merdiven her yerde), refs/iwa/Iwagakure_no_Sato.png (kaya tonu, oyma basamaklar)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import _iwa_kit as I
import _kiri_kit as KK

MODE = os.environ.get("IWA_STAIR", "straight")
NAME = "iwa_carved_stair_" + MODE
root, G = I.setup(NAME)
p = I.pal()
T = I.TREAD; R = I.R_MAX
H = 12 * R + 2.6
cut = I.Cutter()
an = KK.Anim(root, NAME)
if MODE == "straight":
    I.rock_block(G, p, 7.0, H, 7.08, seed=91, y0=-0.6, rough=0.0, amp=0.35)
    rock = I.rock_objs(G.flush())
    cut.box((0, 3.0, H / 2 + 0.01), (2.24, 8.2, H + 0.4))
    cut.box((1.45, 2.6, 2.3), (0.7, 0.9, 1.1))           # fener oyuğu
    I.carve(rock, cut)
    top, z1 = I.flight(G, root, p, "st", (0, 0.0, 0.0), (0, 1, 0), 12, 2.2)
    G.box(p["carve"], (0, top.y + 1.2, (z1 - 0.06) / 2), (2.2, 2.4, z1 - 0.06), col=True)
    G.box(p["pave"], (0, top.y + 1.2, z1 - 0.03), (2.2, 2.4, 0.06), col=True)
    G.flush()
    KK.hang_lantern(an, root, "lamp", (1.45, 2.6, 2.78), p, r=0.13, h=0.34, phase=0.6)
    G2 = I.BK.Geo(root); G2.cyl(p["iron"], (1.45, 2.6, 2.82), 0.02, 0.08, segs=6); G2.flush()
    print("MODULE_END", tuple(round(c, 2) for c in (0.0, top.y + 2.4, z1)))
else:
    I.rock_block(G, p, 10.0, H, 6.0, seed=93, y0=-1.4, x0=2.0, rough=0.0, amp=0.35)
    rock = I.rock_objs(G.flush())
    cut.box((0, -0.3, 3.0), (2.24, 5.4, 6.2))               # sahanlık
    cut.box((4.5, 1.2, 3.0), (7.0, 2.24, 6.2))              # dönüş kolu yarığı (+X)
    cut.box((-1.4, 1.6, 1.5), (0.7, 0.9, 1.1))              # fener oyuğu
    I.carve(rock, cut)
    G.box(p["carve"], (0, 1.2, -0.25), (2.2, 2.4, 0.5), col=True)
    G.box(p["pave"], (0, 1.2, -0.03), (2.2, 2.4, 0.06), col=True)
    top, z1 = I.flight(G, root, p, "st", (1.1, 1.2, 0.0), (1, 0, 0), 12, 2.2, fill_to=-0.5)
    G.flush()
    KK.hang_lantern(an, root, "lamp", (-1.4, 1.6, 1.98), p, r=0.13, h=0.34, phase=1.4)
    G2 = I.BK.Geo(root); G2.cyl(p["iron"], (-1.4, 1.6, 2.02), 0.02, 0.08, segs=6); G2.flush()
    print("MODULE_END", tuple(round(c, 2) for c in (top.x, top.y, z1)))
an.build()
I.finish(root, NAME, an, view=(30, 32), zoom=0.9)
