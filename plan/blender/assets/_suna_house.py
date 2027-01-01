"""B-S1 kerpiç kubbe ev, 5 varyant (suna_house_dome_a..e.py bunu çağırır).
Kaynak: refs/suna/Kazekage_Residence.jpg (arka plandaki tambur evler: silmeler arası koyu pencere sıraları, yumuşak
kubbe), refs/suna/wall/Gaara_lost_control.png (alçak kubbe + düz teraslı tamburlar, yarık pencere bantları),
refs/suna/extra/Deidara_captures_Gaara.png (üstten: düz damların kalkık kenarı), refs/suna_hospital (yuvarlak delik
sıraları, yastık silme, tepede topuz). Orijin = ön kapı eşiğinin önü (zemin); kapı -Y'ye bakar.
"""
import math
import asset_kit as K
import _suna_kit as S

D = math.radians


def build(variant):
    name = "suna_house_dome_" + variant
    root, G = S.setup(name)
    tone = {"a": "sand", "b": "ochre", "c": "honey", "d": "apricot", "e": "tile"}[variant]
    M = S.mats(tone)
    W, B = M["wall"], M["band"]
    door_a = D(-90)

    def plinth(cx, cy, r, skip=None):
        S.cushion(G, B, cx, cy, r, 0.18, h=0.36, out=0.14)

    def door(cx, cy, r, ang, z=0.0):
        S.arch_door(G, M, S.wframe(cx, cy, r, ang, z), w=1.1, h=2.25)

    def rwin(cx, cy, r, ang, z, ri=0.32):
        S.round_window(G, M, S.wframe(cx, cy, r + 0.02, ang, z), ri=ri)

    if variant == "a":
        # tek katlı: tambur + teraslı kubbe, helezon merdiven teras yürüyüş halkasına
        r, h = 3.2, 3.2
        cx, cy = 0.0, r + 0.45
        S.drum(G, W, cx, cy, r, 0, h)
        plinth(cx, cy, r)
        a_s = D(-55)
        a_end, R, n = S.helix_stair(G, root, M, cx, cy, r, 1.0, a_s, h, tag="stair")
        S.cushion(G, B, cx, cy, r, h - 0.55, a0=a_end + 0.12, a1=a_s - 0.12 + 2 * math.pi)
        S.parapet_ring(G, W, cx, cy, r, h, gaps=[(a_end - D(20), a_end + D(2))])
        zt = S.dome(G, W, cx, cy, 2.25, h, 2.1, top_r=0.42)
        S.vent(G, M, cx, cy, zt)
        door(cx, cy, r, door_a)
        for a in (130, 190, 238):
            rwin(cx, cy, r, D(a), 1.75)
        rwin(cx, cy, 2.25 * 0.9, D(-90), h + 0.95, ri=0.24)   # kubbe penceresi (çatı odası)

    elif variant == "b":
        # iki katlı: geniş alt tambur (teras) + geri çekilmiş üst tambur + kubbe; üst kapı terasa açılır
        r, h, r2, h2 = 4.2, 3.2, 2.8, 2.9
        cx, cy = 0.0, r + 0.45
        S.drum(G, W, cx, cy, r, 0, h)
        plinth(cx, cy, r)
        a_s = D(-50)
        a_end, R, n = S.helix_stair(G, root, M, cx, cy, r, 1.0, a_s, h, tag="stair")
        S.cushion(G, B, cx, cy, r, h - 0.5, a0=a_end + 0.1, a1=a_s - 0.1 + 2 * math.pi)
        S.parapet_ring(G, W, cx, cy, r, h, gaps=[(a_end - D(16), a_end + D(2))])
        S.drum(G, W, cx, cy, r2, h, h + 1.25)
        S.cushion(G, B, cx, cy, r2, h + 1.1, h=0.3, out=0.2)
        wins = [D(a) for a in (-150, -100, 150, 200, 250, 20)]
        S.window_band(G, M, cx, cy, r2, h + 1.25, h + 2.05, wins, 0.22)
        S.cushion(G, B, cx, cy, r2, h + 2.2, h=0.3, out=0.2)
        S.drum(G, W, cx, cy, r2, h + 2.05, h + h2)
        S.cushion(G, B, cx, cy, r2, h + h2, h=0.5, out=0.35)
        zt = S.dome(G, W, cx, cy, r2 - 0.1, h + h2, 1.9, top_r=0.4)
        S.vent(G, M, cx, cy, zt)
        door(cx, cy, r, door_a)
        door(cx, cy, r2, a_end - D(8), h)   # üst kat kapısı: merdiven varışında terasta
        for a in (140, 200, 245):
            rwin(cx, cy, r, D(a), 1.75)

    elif variant == "c":
        # iki kubbeli: ana tambur + yanda bitişik küçük tambur (ikinci kubbe), merdiven arkadan ana terasa
        r, h = 3.4, 3.4
        cx, cy = 0.0, r + 0.45
        r2, h2 = 2.3, 2.6
        c2 = (cx + 4.4, cy + 0.9)
        S.drum(G, W, cx, cy, r, 0, h)
        plinth(cx, cy, r)
        S.drum(G, W, c2[0], c2[1], r2, 0, h2)
        plinth(c2[0], c2[1], r2)
        S.cushion(G, B, c2[0], c2[1], r2, h2, h=0.42, out=0.3)
        zt2 = S.dome(G, W, c2[0], c2[1], r2 - 0.05, h2, 1.5, top_r=0.0)
        S.knob(G, W, c2[0], c2[1], zt2 - 0.12, 0.32)
        a_s = D(95)
        a_end, R, n = S.helix_stair(G, root, M, cx, cy, r, 1.0, a_s, h, tag="stair")
        S.cushion(G, B, cx, cy, r, h - 0.55, a0=a_end + 0.12, a1=a_s - 0.12 + 2 * math.pi)
        S.parapet_ring(G, W, cx, cy, r, h, gaps=[(a_end - D(18), a_end + D(2))])
        zt = S.dome(G, W, cx, cy, 2.4, h, 2.4, top_r=0.42)
        S.vent(G, M, cx, cy, zt)
        door(cx, cy, r, door_a)
        door(c2[0], c2[1], r2, D(-75))
        for a in (-60, 62):
            rwin(cx, cy, r, D(a), 1.75)
        for a in (-20, 20):
            rwin(c2[0], c2[1], r2, D(a), 1.6, ri=0.26)

    elif variant == "d":
        # iki katlı dar kule: düz teras + kubbeli merdiven başı (çatı kapısı), duvardan çıkan konsol basamaklar
        r, h = 3.0, 6.4
        cx, cy = 0.0, r + 0.45
        S.drum(G, W, cx, cy, r, 0, 3.6)
        plinth(cx, cy, r)
        S.window_band(G, M, cx, cy, r, 4.4, 5.2, [D(a) for a in (-55, -25, 5)], 0.2)
        S.drum(G, W, cx, cy, r, 3.6, 4.4)
        S.drum(G, W, cx, cy, r, 5.2, h)
        a_s = D(-72)
        a_end, R, n = S.helix_stair(G, root, M, cx, cy, r, 1.0, a_s, h, tag="stair", slab=0.75)
        S.parapet_ring(G, W, cx, cy, r, h, gaps=[(a_end - D(20), a_end + D(2))])
        S.cushion(G, B, cx, cy, r, h - 0.3, h=0.3, out=0.18, a0=a_s + 0.05, a1=a_end - 0.05)
        door(cx, cy, r, door_a)
        for a in (95, 150, 205):
            rwin(cx, cy, r, D(a), 1.75)
        # çatı kapısı köşkü (iç merdivenin çıkışı) + ayrı baca
        kx, ky = cx + 0.6, cy + 0.9
        S.drum(G, W, kx, ky, 1.15, h, h + 2.35)
        zk = S.dome(G, W, kx, ky, 1.2, h + 2.35, 0.9)
        S.knob(G, W, kx, ky, zk - 0.1, 0.22)
        S.arch_door(G, M, S.wframe(kx, ky, 1.15, D(-120), h), w=0.9, h=2.05, depth=0.25, t=0.22)
        S.vent(G, M, cx - 1.6, cy - 0.3, h + 0.3, r=0.3, h=0.5)
        S.drum(G, W, cx - 1.6, cy - 0.3, 0.42, h, h + 0.3)

    elif variant == "e":
        # geniş alçak ev: düz damda 3 küçük kubbe (her oda bir kubbe) + orta baca; merdiven sağdan dama
        r, h = 5.0, 3.0
        cx, cy = 0.0, r + 0.45
        S.drum(G, W, cx, cy, r, 0, 1.3)
        S.drum(G, W, cx, cy, r, 2.1, h)
        plinth(cx, cy, r)
        a_s = D(-40)
        a_end, R, n = S.helix_stair(G, root, M, cx, cy, r, 1.1, a_s, h, tag="stair")
        S.cushion(G, B, cx, cy, r, h - 0.45, h=0.4, a0=a_end + 0.1, a1=a_s - 0.1 + 2 * math.pi)
        S.parapet_ring(G, W, cx, cy, r, h, gaps=[(a_end - D(14), a_end + D(2))])
        wins = [D(a) for a in (-125, -150, 150, 180, 210, 240)]
        S.window_band(G, M, cx, cy, r, 1.3, 2.1, wins, 0.11)
        for k, a in enumerate((90, 210, 330)):
            dx, dy = cx + 2.55 * math.cos(D(a)), cy + 2.55 * math.sin(D(a))
            S.drum(G, W, dx, dy, 1.55, h, h + 0.5)
            zt = S.dome(G, W, dx, dy, 1.6, h + 0.5, 1.35, top_r=0.0)
            S.knob(G, W, dx, dy, zt - 0.1, 0.22)
        S.vent(G, M, cx, cy, h + 0.4, r=0.45, h=0.6)
        S.drum(G, W, cx, cy, 0.6, h, h + 0.4)
        door(cx, cy, r, door_a)

    G.flush()
    S.box_uv(root)
    S.report(root)
    K.finish(root, name)
