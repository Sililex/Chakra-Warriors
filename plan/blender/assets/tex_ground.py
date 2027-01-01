"""YENİ DÜNYA 1b: biyom zemin dokuları (Blender düğüm grafiği -> pişirme). Anime arka plan boyaması tarzı:
yumuşak geçişli (LINEAR) ton lekeleri, iki-üç ölçekli fırça izi, seyrek ayrıntı; çıkartma gibi düz benek / benekli desen YOK.
  blender -b --python tex_ground.py -- [ad ...]      (boş = hepsi)
Çıktı: _tmp/ground/<ad>.png (1024 sRGB, dikişsiz) + <ad>_n.png (512 normal) + <ad>_h.png (yükseklik: oyunda karışım kenarı)
"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import _texgraph as T

OUT = r"D:\Naruto 3D Game\_tmp\ground"
RES = 1024
os.makedirs(OUT, exist_ok=True)


def L(g, fac, stops):
    return g.ramp(fac, stops, 'LINEAR')


def soft(g, fac, t, w=0.04):
    return g.smooth(t - w, t + w, fac)


def brush(g, nu, nv, seed, detail=1):
    """uzun fırça izi alanı (nu x nv dönemli; nv >> nu ise dikey çizgiler)."""
    return g.noise(nu, nv, detail=detail, seed=seed)


# ------------------------------------------------------------------ ATEŞ
def fire_grass(g):
    """kısa çimen: koyu-orta-açık yeşil büyük lekeler + iki yönlü kısa fırça darbeleri + seyrek açık tepe ışığı."""
    big = g.noise(2, detail=3, rough=0.55, seed=1)
    mid = g.noise(6, detail=2, seed=2)
    col = L(g, big, [(0.25, (0.22, 0.38, 0.13)), (0.48, (0.33, 0.52, 0.18)), (0.70, (0.45, 0.63, 0.23))])
    col = g.mix(g.mul(soft(g, mid, 0.58, 0.06), 0.5), col, (0.50, 0.68, 0.26))
    col = g.mix(g.mul(soft(g, g.sub(1, mid), 0.62, 0.06), 0.45), col, (0.20, 0.33, 0.12))
    b1 = brush(g, 10, 48, 3)
    b2 = brush(g, 48, 10, 4)
    s = g.mul(soft(g, b1, 0.64, 0.015), soft(g, g.noise(8, seed=5), 0.5, 0.1))
    col = g.mix(g.mul(s, 0.35), col, (0.56, 0.74, 0.30))
    s2 = g.mul(soft(g, b2, 0.66, 0.015), soft(g, g.noise(8, seed=6), 0.5, 0.1))
    col = g.mix(g.mul(s2, 0.3), col, (0.18, 0.30, 0.11))
    return dict(color=col, height=g.add(g.mul(big, 0.5), g.mul(mid, 0.5)))


def fire_forest_floor(g):
    """orman zemini: koyu nemli toprak; yere yayılmış soluk yaprak örtüsü (uzun yaprak lekeleri, kümelenmeden), seyrek yosun."""
    n = g.noise(3, detail=3, seed=11)
    col = L(g, n, [(0.3, (0.22, 0.17, 0.11)), (0.55, (0.30, 0.23, 0.15)), (0.75, (0.36, 0.28, 0.18))])
    for k, (sc, thr, c) in enumerate([(18, 0.10, (0.46, 0.35, 0.18)), (26, 0.09, (0.52, 0.40, 0.21)), (34, 0.08, (0.40, 0.26, 0.15))]):
        u2 = g.mad(g.noise(5, seed=100 + k), 0.04, g.u)
        f1, ed, idd = g.pvor(sc, int(sc * 0.6), jit=1.0, seed=12 + k, u=u2)
        leaf = g.mul(soft(g, g.sub(thr, f1), 0.0, 0.02), g.gt(idd, 0.35))
        col = g.mix(g.mul(leaf, 0.75), col, L(g, idd, [(0.35, c), (1.0, tuple(x * 1.15 for x in c))]))
    moss = soft(g, g.noise(3, detail=3, seed=14), 0.68, 0.06)
    col = g.mix(g.mul(moss, 0.75), col, L(g, g.noise(14, seed=15), [(0.3, (0.24, 0.34, 0.13)), (0.7, (0.31, 0.42, 0.16))]))
    return dict(color=col, height=n)

def fire_moss(g):
    n = g.noise(4, detail=3, seed=21)
    col = L(g, n, [(0.3, (0.17, 0.30, 0.10)), (0.55, (0.27, 0.43, 0.14)), (0.78, (0.39, 0.55, 0.18))])
    f1, ed, idd = g.pvor(40, jit=1.0, seed=22)
    tuft = soft(g, g.sub(0.35, f1), 0.0, 0.08)
    col = g.mix(g.mul(tuft, 0.35), col, (0.42, 0.58, 0.20))
    return dict(color=col, height=g.add(g.mul(n, 0.5), g.mul(tuft, 0.5)))


def fire_path(g):
    """köy dışı toprak yol: sıkışmış açık kahve, yol yönünde (v) teker izi, kenarda koyu nem, küçük yuvarlak taş seyrek."""
    n = g.noise(3, detail=3, seed=31)
    col = L(g, n, [(0.3, (0.52, 0.41, 0.28)), (0.55, (0.61, 0.49, 0.34)), (0.75, (0.68, 0.56, 0.40))])
    rut = brush(g, 3, 24, 32)
    col = g.mix(g.mul(soft(g, rut, 0.63, 0.02), 0.4), col, (0.45, 0.35, 0.23))
    col = g.mix(g.mul(soft(g, g.sub(1, rut), 0.66, 0.02), 0.3), col, (0.74, 0.63, 0.47))
    f1, ed, idd = g.pvor(26, jit=1.0, seed=33)
    peb = g.mul(soft(g, g.sub(0.12, f1), 0.0, 0.03), g.gt(idd, 0.93))
    col = g.mix(peb, col, L(g, idd, [(0.82, (0.62, 0.58, 0.52)), (1.0, (0.74, 0.70, 0.64))]))
    return dict(color=col, height=g.add(g.mul(n, 0.5), g.mul(peb, 0.6)))


def fire_gravel(g):
    """nehir çakılı: ıslak kum üstünde ayrık yuvarlak çakıllar (farklı boy), üstü açık, altı koyu gölge."""
    sandc = L(g, g.noise(10, detail=2, seed=43), [(0.3, (0.43, 0.39, 0.31)), (0.7, (0.52, 0.47, 0.37))])
    col = sandc
    h = g.mul(g.noise(10, seed=44), 0.2)
    for k, (sc, r) in enumerate([(9, 0.40), (15, 0.36), (24, 0.33)]):
        f1, ed, idd = g.pvor(sc, jit=0.8, seed=41 + k)
        rr = g.mad(idd, 0.12, r - 0.06)
        body = soft(g, g.sub(rr, f1), 0.0, 0.03)
        stone = L(g, idd, [(0.0, (0.50, 0.48, 0.44)), (0.4, (0.62, 0.59, 0.53)), (0.75, (0.72, 0.68, 0.61)), (1.0, (0.56, 0.52, 0.46))])
        dome = g.smooth(0.0, 1.0, g.sub(1, g.m('DIVIDE', f1, rr)))
        stone = g.mix(g.mul(g.sub(1, dome), 0.45), stone, (0.36, 0.34, 0.30))
        col = g.mix(body, col, stone)
        h = g.mx(h, g.mul(body, dome))
    return dict(color=col, height=h)

def fire_mud(g):
    n = g.noise(3, detail=3, seed=51)
    col = L(g, n, [(0.3, (0.24, 0.19, 0.13)), (0.6, (0.33, 0.26, 0.17)), (0.8, (0.40, 0.32, 0.21))])
    wn = g.noise(3, detail=3, seed=52)
    wet = soft(g, wn, 0.64, 0.015)
    rim = g.sub(soft(g, wn, 0.62, 0.02), wet)
    col = g.mix(g.mul(rim, 0.6), col, (0.18, 0.14, 0.10))
    sky = L(g, g.noise(2, 6, seed=53), [(0.3, (0.36, 0.42, 0.48)), (0.7, (0.52, 0.58, 0.62))])
    col = g.mix(g.mul(wet, 0.85), col, sky)
    return dict(color=col, height=g.sub(n, g.mul(wet, 0.4)))

def fire_cobble(g):
    """köy taş döşemesi: yuvarlatılmış ayrı taşlar, kenara doğru koyulaşan kubbe gölgesi, arası toprak + seyrek yosun."""
    f1, ed, idd = g.pvor(7, jit=0.8, seed=61)
    stn = L(g, idd, [(0.0, (0.56, 0.54, 0.50)), (0.3, (0.63, 0.60, 0.55)), (0.65, (0.70, 0.67, 0.61)), (1.0, (0.58, 0.55, 0.50))])
    stn = g.mix(g.mul(soft(g, g.noise(10, detail=2, seed=62), 0.6, 0.06), 0.35), stn, (0.75, 0.72, 0.66))
    dome = g.smooth(0.02, 0.16, ed)
    stn = g.mix(g.mul(g.sub(1, dome), 0.6), stn, (0.42, 0.40, 0.36))
    gapc = g.mix(soft(g, g.noise(9, seed=63), 0.6, 0.08), (0.33, 0.28, 0.21), (0.28, 0.38, 0.15))
    col = g.mix(g.smooth(0.005, 0.03, ed), gapc, stn)
    return dict(color=col, height=dome)

def fire_tallgrass(g):
    """uzun ot tabanı (ot tutamlarının altı): sarımsı-yeşil, uzun dikey fırça."""
    n = g.noise(2, detail=3, seed=71)
    col = L(g, n, [(0.3, (0.32, 0.42, 0.15)), (0.6, (0.45, 0.55, 0.20)), (0.8, (0.56, 0.62, 0.26))])
    b = brush(g, 6, 40, 72)
    col = g.mix(g.mul(soft(g, b, 0.6, 0.02), 0.5), col, (0.62, 0.66, 0.30))
    col = g.mix(g.mul(soft(g, g.sub(1, b), 0.64, 0.02), 0.4), col, (0.24, 0.34, 0.12))
    return dict(color=col, height=n)


TEX = {
    "fire_grass": fire_grass, "fire_forest_floor": fire_forest_floor, "fire_moss": fire_moss, "fire_path": fire_path,
    "fire_gravel": fire_gravel, "fire_mud": fire_mud, "fire_cobble": fire_cobble, "fire_tallgrass": fire_tallgrass,
}


def bake_tex(name, fn):
    t0 = time.time()
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    g = T.G(mat)
    d = fn(g)
    col = T.bake(g, d["color"], RES)
    T.save_png(col, os.path.join(OUT, name + ".png"))
    h = T.bake(g, d["height"], RES)[..., 0]
    T.save_png(T.normal_from_height(h, 2.5), os.path.join(OUT, name + "_n.png"))
    hh = (h - h.min()) / max(1e-6, h.max() - h.min())
    T.save_png(np.dstack([hh, hh, hh]), os.path.join(OUT, name + "_h.png"))
    c = col[..., :3]
    seam = (np.abs(c[:, 0] - c[:, -1]).mean() + np.abs(c[0] - c[-1]).mean()) / 2
    inner = (np.abs(c[:, 500] - c[:, 501]).mean() + np.abs(c[500] - c[501]).mean()) / 2
    print("TEX_OK %s seam=%.4f inner=%.4f t=%.1fs" % (name, seam, inner, time.time() - t0), flush=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    T.setup_cycles(1)
    for k, fn in TEX.items():
        if args and k not in args:
            continue
        bake_tex(k, fn)
