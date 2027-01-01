"""YENİ DÜNYA 1c: su dokuları (Blender düğüm grafiği -> pişirme). Anime su boyaması: düz renk alanları, uzun beyaz parıltı
çizgileri (yatay), yumuşak dalga deseni, kıyı köpük şeritleri. Hepsi dikişsiz.
  blender -b --python tex_water.py
Çıktı _tmp/water/:
  water_wave_n.png   512 normal (iki ölçekli yumuşak dalga)  — oyunda iki yönde kayar
  water_glint.png    1024 gri: uzun ince parıltı çizgileri (anime su ışıltısı)
  water_foam.png     1024 gri: köpük öbekleri + kenar şeridi deseni
  water_flow.png     1024 gri: akış çizgileri (nehir / şelale, v yönünde)
  water_caustic.png  512 gri: sığ dip ışık ağı
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import _texgraph as T

OUT = r"D:\Naruto 3D Game\_tmp\water"
os.makedirs(OUT, exist_ok=True)


def soft(g, f, t, w=0.03):
    return g.smooth(t - w, t + w, f)


def save_gray(a, name):
    T.save_png(np.dstack([a, a, a]), os.path.join(OUT, name))


def gr(g, sock, res):
    return T.bake(g, sock, res)[..., 0]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    T.setup_cycles(1)
    mat = bpy.data.materials.new("w"); mat.use_nodes = True
    g = T.G(mat)
    # dalga yüksekliği: yuvarlak, sakin anime dalgası (düşük ayrıntı) + küçük kırışık
    h = g.add(g.mul(g.noise(4, detail=1, seed=1), 0.7), g.mul(g.noise(11, detail=2, seed=2), 0.3))
    H = gr(g, h, 1024)
    T.save_png(T.normal_from_height(H, 3.0), os.path.join(OUT, "water_wave_n.png"))
    # parıltı: yatay uzun ince çizgiler, kümeli
    g = T.G(mat)
    st = g.noise(3, 40, detail=1, seed=3)
    line = g.mul(soft(g, st, 0.70, 0.012), soft(g, g.noise(5, seed=4), 0.55, 0.08))
    save_gray(gr(g, line, 1024), "water_glint.png")
    # köpük: yuvarlak öbekler (voronoi kenarı) + ince köpük ağı
    g = T.G(mat)
    f1, ed, idd = g.pvor(10, jit=1.0, seed=5)
    net = g.sub(1, g.smooth(0.0, 0.06, ed))
    blob = soft(g, g.noise(6, detail=2, seed=6), 0.56, 0.05)
    foam = g.mx(g.mul(net, g.add(0.35, g.mul(blob, 0.65))), g.mul(blob, 0.6))
    save_gray(np.clip(gr(g, foam, 1024), 0, 1), "water_foam.png")
    # akış: v boyunca uzun çizgiler (nehir / şelale)
    g = T.G(mat)
    fl = g.noise(14, 2, detail=1, seed=7)
    fline = g.add(g.mul(soft(g, fl, 0.62, 0.015), 0.8), g.mul(soft(g, g.noise(30, 3, seed=8), 0.66, 0.01), 0.5))
    save_gray(np.clip(gr(g, fline, 1024), 0, 1), "water_flow.png")
    # kostik ağı: iki voronoi kenarının birleşimi
    g = T.G(mat)
    a1, e1, _ = g.pvor(6, jit=1.0, seed=9)
    a2, e2, _ = g.pvor(9, jit=1.0, seed=10)
    c = g.mx(g.sub(1, g.smooth(0.0, 0.05, e1)), g.mul(g.sub(1, g.smooth(0.0, 0.04, e2)), 0.6))
    save_gray(np.clip(gr(g, c, 512), 0, 1), "water_caustic.png")
    print("WATER_TEX_OK")


main()
