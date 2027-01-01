"""Doku kütüphanesi: Blender prosedürel düğümlerinden (noise / voronoi / tuğla ızgarası) PİŞİRİLMİŞ döşenebilir anime dokular.
Çıktı: _tmp/assets/tex/<ad>.png (1024 albedo, sRGB) + gerekenlerde <ad>_n.png (512 OpenGL normal).
Tarz: düz renk alanları (CONSTANT renk rampaları, 3-4 ton), sade belirgin desen, fırça izi hissi; fotogerçekçi değil.
Yaprak kümeleri (leaf_*) döşenmez: gerçek 3B yaprak geometrisi Eevee'de üstten çizilip alfa kesimli PNG olur.

Çalıştır:  blender -b --python tex_library.py -- [ad1 ad2 ...]     (boş = hepsi)
"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
import _texgraph as T

OUT = r"D:\Naruto 3D Game\_tmp\assets\tex"
RES = 1024


def k(c, f):
    return tuple(min(1.0, x * f) for x in c)


def st(g, fac, t, w=0.006):
    """yumuşak eşik (1024'te ~2 px kenar yumuşatma)."""
    return g.smooth(t - w, t + w, fac)


# ===================================================================== duvar / yapı
def plaster(g, base, warm=(0.80, 0.70, 0.55)):
    n1 = g.noise(3, detail=3, seed=1)
    col = g.ramp(n1, [(0, k(base, 0.955)), (0.44, base), (0.60, k(base, 1.03))])
    # yatay mala / fırça izi (u boyunca uzun, v'de sık)
    s = g.noise(2, 16, detail=1, seed=2)
    col = g.mix(g.mul(st(g, s, 0.63, 0.01), 0.55), col, k(base, 1.045))
    col = g.mix(g.mul(st(g, g.sub(1, s), 0.66, 0.01), 0.45), col, k(base, 0.965))
    # lekeler: seyrek, sıcak ton, iki kademe
    m = g.noise(7, detail=3, seed=3)
    big = g.noise(2, detail=1, seed=4)
    stain = g.mul(st(g, g.sub(1, m), 0.70, 0.01), st(g, big, 0.55, 0.05))
    col = g.mix(g.mul(stain, 0.22), col, warm)
    return dict(color=col, height=n1)


def stone_wall(g):
    wob = g.noise(3, detail=2, seed=11)
    u = g.mad(wob, 0.03, g.u)
    v = g.mad(g.noise(3, detail=2, seed=12), 0.02, g.v)
    fx, fy, e, r, iy, cc, ex, ey = g.cells(4, 8, 0.5, u=u, v=v, seed=1)
    blk = g.ramp(r, [(0, (0.47, 0.44, 0.40)), (0.35, (0.53, 0.50, 0.46)), (0.72, (0.59, 0.56, 0.51))])
    p = g.noise(8, detail=2, seed=13)
    blk = g.mix(g.mul(st(g, p, 0.60), 0.8), blk, (0.62, 0.59, 0.54))
    blk = g.mix(g.mul(st(g, g.sub(1, p), 0.62), 0.8), blk, (0.43, 0.40, 0.37))
    # cel pah: üst kenar açık, alt kenar koyu şerit
    top = g.mul(st(g, g.sub(0.016, ey), 0.0, 0.003), g.gt(fy, 0.5))
    bot = g.mul(st(g, g.sub(0.014, ey), 0.0, 0.003), g.lt(fy, 0.5))
    side = g.mul(st(g, g.sub(0.012, ex), 0.0, 0.003), g.gt(fx, 0.5))
    blk = g.mix(g.mul(top, 0.7), blk, (0.68, 0.65, 0.60))
    blk = g.mix(g.mul(g.mx(bot, side), 0.7), blk, (0.38, 0.35, 0.32))
    mortar = st(g, e, 0.0045, 0.0015)
    col = g.mix(mortar, (0.33, 0.31, 0.28), blk)
    h = g.mul(g.smooth(0.003, 0.02, e), g.add(0.85, g.mul(p, 0.3)))
    return dict(color=col, height=h)


def concrete(g):
    n1 = g.noise(3, detail=3, seed=21)
    col = g.ramp(n1, [(0, (0.655, 0.635, 0.595)), (0.43, (0.70, 0.68, 0.635)), (0.60, (0.735, 0.715, 0.67))])
    f1, ed, idd = g.pvor(48, seed=22)
    dots = g.mul(st(g, g.sub(0.09, f1), 0, 0.02), g.gt(idd, 0.78))
    col = g.mix(g.mul(dots, 0.6), col, (0.56, 0.54, 0.50))
    f1b, edb, idb = g.pvor(4, seed=23)
    crack = g.mul(st(g, g.sub(0.010, edb), 0, 0.003), st(g, g.noise(3, seed=24), 0.64, 0.01))
    col = g.mix(g.mul(crack, 0.5), col, (0.52, 0.50, 0.47))
    return dict(color=col, height=g.sub(n1, g.mul(crack, 0.5)))


def roof_tile(g, base):
    """Konoha kiremidi: geniş düz oluk (pan) + dar yuvarlak örtü kaburgası (bir yanı ışık, bir yanı gölge);
    her sıranın alt dudağı açık çizgi, üstteki sıranın gölgesi koyu bant. 8 sütun x 7 sıra."""
    fx, fy, e, r, iy, cc, ex, ey = g.cells(8, 6, 0.0, seed=31)
    rt = g.ramp(r, [(0, k(base, 0.94)), (0.4, base), (0.78, k(base, 1.05))])
    w = g.noise(3, detail=2, seed=32)
    rt = g.mix(g.mul(st(g, g.sub(1, w), 0.62), 0.6), rt, k(base, 0.86))
    rib_l = g.mul(st(g, fx, 0.78, 0.004), g.lt(fx, 0.885))
    rib_r = st(g, fx, 0.885, 0.004)
    cast = st(g, g.sub(0.09, fx), 0, 0.004)
    col = g.mix(g.mul(cast, 0.85), rt, k(base, 0.80))
    col = g.mix(rib_l, col, k(base, 1.14))
    col = g.mix(rib_r, col, k(base, 0.74))
    sh = st(g, fy, 0.88, 0.004)
    col = g.mix(g.mul(sh, 0.6), col, k(base, 0.66))
    lip = st(g, g.sub(0.035, fy), 0, 0.004)
    col = g.mix(g.mul(lip, 0.8), col, k(base, 1.20))
    h = g.add(g.mul(g.add(rib_l, rib_r), 0.6), g.mul(g.sub(1, fy), 0.4))
    return dict(color=col, height=h)


def wood(g, base):
    # kalaslar v boyunca (dikey); 6 kalas, uç birleşimleri şaşırtmalı
    fx, fy, e, r, iy, cc, ex, ey = g.cells(2, 6, 0.5, u=g.v, v=g.u, seed=41)
    vv = g.add(g.v, g.mul(r, 0.37))
    gr = g.noise(3, 70, detail=2, rough=0.55, seed=42, v=g.u, u=vv)
    tone = g.ramp(gr, [(0, k(base, 0.80)), (0.40, k(base, 0.92)), (0.52, base), (0.63, k(base, 1.10))])
    pl = g.ramp(r, [(0, (0.90, 0.90, 0.90)), (0.4, (1, 1, 1)), (0.75, (1.08, 1.08, 1.08))])
    tone = g.mix(1.0, tone, pl, 'MULTIPLY')
    f1, ed, idd = g.pvor(3, 9, seed=43)
    knot = g.mul(st(g, g.sub(0.11, f1), 0, 0.01), g.gt(idd, 0.86))
    ring = g.mul(st(g, g.sub(0.17, f1), 0, 0.01), g.gt(idd, 0.86))
    tone = g.mix(g.mul(ring, 0.5), tone, k(base, 0.78))
    tone = g.mix(g.mul(knot, 0.9), tone, k(base, 0.55))
    seam = st(g, e, 0.0035, 0.001)
    hi = g.mul(st(g, g.sub(0.008, ey), 0, 0.002), g.gt(fy, 0.5))
    tone = g.mix(g.mul(hi, 0.5), tone, k(base, 1.18))
    col = g.mix(seam, k(base, 0.42), tone)
    h = g.mul(g.smooth(0.002, 0.01, e), g.add(0.8, g.mul(gr, 0.4)))
    return dict(color=col, height=h)


def metal_dark(g):
    base = (0.24, 0.24, 0.27)
    n1 = g.noise(3, detail=2, seed=51)
    col = g.ramp(n1, [(0, k(base, 0.88)), (0.45, base), (0.6, k(base, 1.12))])
    s = g.noise(2, 90, detail=0, seed=52)
    col = g.mix(g.mul(st(g, s, 0.6, 0.01), 0.35), col, k(base, 1.2))
    rust = g.mul(st(g, g.sub(1, g.noise(6, detail=3, seed=53)), 0.7, 0.01), 0.55)
    col = g.mix(rust, col, (0.30, 0.24, 0.21))
    return dict(color=col, height=n1)


def paper(g):
    base = (0.95, 0.93, 0.86)
    n1 = g.noise(3, detail=2, seed=61)
    col = g.ramp(n1, [(0, k(base, 0.975)), (0.45, base), (0.6, k(base, 1.02))])
    f1, ed, idd = g.pvor(14, 10, jit=1.0, seed=62)
    fib = g.mul(st(g, g.sub(0.025, ed), 0, 0.006), st(g, g.noise(5, seed=63), 0.5, 0.05))
    col = g.mix(g.mul(fib, 0.55), col, (0.86, 0.83, 0.74))
    return dict(color=col, height=n1)


def tatami(g):
    base = (0.79, 0.76, 0.51); dark = (0.70, 0.67, 0.44)
    # iki hasır yan yana (u'da 0,5 genişlik), uzun kenarlarında koyu kumaş şerit (heri)
    lu = g.fract(g.mul(g.u, 2))
    edge = g.mn(lu, g.sub(1, lu))
    lines = g.fract(g.mul(g.v, 96))
    rnd = g.noise(4, 96, detail=0, seed=71)
    row = g.ramp(g.add(g.mul(st(g, lines, 0.5, 0.06), 0.5), g.mul(rnd, 0.5)),
                 [(0, dark), (0.42, k(base, 0.96)), (0.62, base), (0.8, k(base, 1.05))])
    st_line = st(g, g.sub(0.004, g.m('ABSOLUTE', g.sub(g.fract(g.mul(g.u, 8)), 0.5))), 0, 0.002)
    row = g.mix(g.mul(st_line, 0.4), row, dark)
    big = g.noise(2, detail=1, seed=72)
    row = g.mix(g.mul(st(g, big, 0.58, 0.02), 0.35), row, (0.74, 0.74, 0.50))
    heri_c = g.ramp(g.noise(3, 60, detail=0, seed=73), [(0, (0.13, 0.17, 0.13)), (0.5, (0.17, 0.21, 0.16))])
    heri = st(g, g.sub(0.07, edge), 0, 0.004)
    col = g.mix(heri, row, heri_c)
    col = g.mix(st(g, g.sub(0.004, g.m('ABSOLUTE', g.sub(edge, 0.07))), 0, 0.002), col, (0.10, 0.12, 0.10))
    h = g.add(g.mul(st(g, lines, 0.5, 0.15), 0.4), g.mul(heri, 0.6))
    return dict(color=col, height=h)


def noren(g):
    base = (0.22, 0.30, 0.50)
    n1 = g.noise(3, 5, detail=2, seed=81)
    col = g.ramp(n1, [(0, k(base, 0.93)), (0.44, base), (0.6, k(base, 1.06))])
    wu = g.gt(g.fract(g.mul(g.u, 160)), 0.5); wv = g.gt(g.fract(g.mul(g.v, 160)), 0.5)
    weave = g.m('ABSOLUTE', g.sub(wu, wv))
    col = g.mix(g.mul(weave, 0.25), col, k(base, 1.16))
    slub = g.noise(2, 40, detail=0, seed=82)
    col = g.mix(g.mul(st(g, slub, 0.64, 0.01), 0.3), col, k(base, 0.88))
    return dict(color=col, height=weave)


# ===================================================================== zemin
def grass(g):
    D, M, L = (0.31, 0.50, 0.20), (0.40, 0.61, 0.25), (0.50, 0.70, 0.29)
    n1 = g.noise(3, detail=3, seed=91)
    col = g.ramp(n1, [(0, D), (0.40, M), (0.60, L)])
    f1, ed, idd = g.pvor(36, 12, jit=1.0, seed=92)
    bl = st(g, g.sub(0.24, f1), 0, 0.03)
    col = g.mix(g.mul(bl, g.gt(idd, 0.62)), col, (0.56, 0.76, 0.33))
    col = g.mix(g.mul(bl, g.lt(idd, 0.16)), col, (0.27, 0.45, 0.18))
    f2, e2, i2 = g.pvor(60, seed=93)
    col = g.mix(g.mul(st(g, g.sub(0.12, f2), 0, 0.02), g.gt(i2, 0.93)), col, (0.66, 0.78, 0.36))
    return dict(color=col, height=n1)


def dirt(g):
    D, M, L = (0.58, 0.46, 0.31), (0.66, 0.535, 0.37), (0.73, 0.61, 0.44)
    n1 = g.noise(3, detail=3, seed=101)
    col = g.ramp(n1, [(0, D), (0.42, M), (0.60, L)])
    f1, ed, idd = g.pvor(30, seed=102)
    peb = st(g, g.sub(0.17, f1), 0, 0.03)
    col = g.mix(g.mul(peb, g.gt(idd, 0.86)), col, (0.79, 0.71, 0.58))
    col = g.mix(g.mul(peb, g.lt(idd, 0.07)), col, (0.47, 0.37, 0.25))
    tr = g.noise(2, 8, detail=1, seed=103)
    col = g.mix(g.mul(st(g, tr, 0.66, 0.01), 0.45), col, (0.55, 0.43, 0.29))
    return dict(color=col, height=g.add(n1, g.mul(peb, g.gt(idd, 0.86))))


def cobble(g):
    f1, ed, idd = g.pvor(8, jit=0.75, seed=111)
    stn = g.ramp(idd, [(0, (0.50, 0.48, 0.44)), (0.3, (0.58, 0.55, 0.50)), (0.62, (0.64, 0.61, 0.55)), (0.85, (0.55, 0.53, 0.50))])
    p = g.noise(12, detail=2, seed=112)
    stn = g.mix(g.mul(st(g, p, 0.62), 0.6), stn, (0.70, 0.67, 0.61))
    rim = st(g, g.sub(0.17, ed), 0, 0.01)
    stn = g.mix(g.mul(rim, 0.55), stn, (0.44, 0.42, 0.38))
    gap = st(g, g.sub(0.075, ed), 0, 0.01)
    col = g.mix(gap, stn, (0.34, 0.31, 0.26))
    h = g.smooth(0.04, 0.32, ed)
    return dict(color=col, height=h)


def paving(g):
    wob = g.noise(4, detail=1, seed=121)
    fx, fy, e, r, iy, cc, ex, ey = g.cells(3, 4, 0.5, u=g.mad(wob, 0.012, g.u), seed=122)
    sl = g.ramp(r, [(0, (0.66, 0.64, 0.60)), (0.33, (0.71, 0.69, 0.65)), (0.7, (0.75, 0.73, 0.68))])
    p = g.noise(6, detail=2, seed=123)
    sl = g.mix(g.mul(st(g, g.sub(1, p), 0.62), 0.6), sl, (0.62, 0.60, 0.56))
    top = g.mul(st(g, g.sub(0.008, ey), 0, 0.002), g.gt(fy, 0.5))
    sl = g.mix(g.mul(top, 0.6), sl, (0.80, 0.78, 0.74))
    j = st(g, e, 0.0035, 0.001)
    col = g.mix(j, (0.42, 0.40, 0.36), sl)
    return dict(color=col, height=g.smooth(0.002, 0.012, e))


def sand(g):
    B, S, L = (0.86, 0.73, 0.51), (0.77, 0.63, 0.43), (0.92, 0.81, 0.60)
    ph = g.add(g.mul(g.v, 9), g.mul(g.noise(2, 3, detail=1, seed=131), 2.0))
    fr = g.fract(ph)
    col = g.ramp(fr, [(0, S), (0.14, L), (0.42, B)])
    big = g.noise(2, detail=2, seed=132)
    col = g.mix(g.mul(st(g, big, 0.6, 0.02), 0.4), col, (0.90, 0.78, 0.56))
    f1, ed, idd = g.pvor(50, seed=133)
    col = g.mix(g.mul(st(g, g.sub(0.1, f1), 0, 0.02), g.gt(idd, 0.9)), col, (0.70, 0.57, 0.38))
    return dict(color=col, height=g.m('SINE', g.mul(fr, math.pi)))


def snow(g):
    W, M, S = (0.95, 0.97, 1.0), (0.89, 0.93, 0.98), (0.81, 0.87, 0.95)
    n1 = g.noise(2, detail=3, seed=141)
    col = g.ramp(n1, [(0, S), (0.34, M), (0.48, W)])
    ph = g.add(g.mul(g.v, 5), g.mul(g.noise(2, detail=1, seed=142), 2.2))
    rp = st(g, g.fract(ph), 0.1, 0.02)
    col = g.mix(g.mul(g.sub(1, rp), 0.35), col, S)
    f1, ed, idd = g.pvor(64, seed=143)
    col = g.mix(g.mul(st(g, g.sub(0.08, f1), 0, 0.02), g.gt(idd, 0.93)), col, (1, 1, 1))
    return dict(color=col, height=n1)


def ground_rock(g):
    f1, ed, idd = g.pvor(5, jit=1.0, seed=151)
    fac = g.ramp(idd, [(0, (0.46, 0.44, 0.41)), (0.28, (0.53, 0.51, 0.47)), (0.55, (0.60, 0.57, 0.52)), (0.8, (0.50, 0.48, 0.45))])
    f2, e2, i2 = g.pvor(13, jit=1.0, seed=152)
    sub_ = g.ramp(i2, [(0, (0.93, 0.93, 0.93)), (0.5, (1, 1, 1)), (0.8, (1.07, 1.07, 1.07))])
    fac = g.mix(1.0, fac, sub_, 'MULTIPLY')
    fac = g.mix(g.mul(st(g, g.sub(0.02, e2), 0, 0.005), 0.45), fac, (0.40, 0.38, 0.35))
    crack = st(g, g.sub(0.035, ed), 0, 0.006)
    col = g.mix(crack, fac, (0.27, 0.25, 0.23))
    h = g.add(g.mul(g.smooth(0.0, 0.2, ed), 0.6), g.mul(i2, 0.25))
    return dict(color=col, height=h)


# ===================================================================== bitki
def bark_broadleaf(g):
    D, M, L = (0.34, 0.28, 0.23), (0.45, 0.38, 0.31), (0.56, 0.50, 0.41)
    n1 = g.noise(12, 2, detail=3, seed=161)
    col = g.ramp(n1, [(0, D), (0.42, M), (0.58, L)])
    f1, ed, idd = g.pvor(16, 3, jit=0.9, seed=162)
    brk = st(g, g.noise(6, 3, detail=1, seed=165), 0.47, 0.02)       # yarıklar kesik kesik (dikey çatlak, plaka değil)
    cr = g.mul(st(g, g.sub(0.035, ed), 0, 0.006), brk)
    col = g.mix(cr, col, (0.23, 0.18, 0.14))
    moss = g.mul(st(g, g.noise(3, 2, detail=3, seed=163), 0.62, 0.01), 0.9)
    mc = g.ramp(g.noise(10, 4, detail=1, seed=164), [(0, (0.33, 0.43, 0.21)), (0.5, (0.42, 0.53, 0.26))])
    col = g.mix(moss, col, mc)
    h = g.add(g.mul(g.smooth(0.0, 0.15, ed), 0.7), g.mul(n1, 0.3))
    return dict(color=col, height=h)


def bark_pine(g):
    f1, ed, idd = g.pvor(7, 4, jit=0.85, seed=171)
    pl = g.ramp(idd, [(0, (0.48, 0.29, 0.20)), (0.35, (0.56, 0.35, 0.24)), (0.7, (0.63, 0.41, 0.28))])
    fl = g.noise(18, 6, detail=1, seed=172)
    pl = g.mix(g.mul(st(g, fl, 0.6), 0.6), pl, (0.68, 0.47, 0.33))
    rim = st(g, g.sub(0.14, ed), 0, 0.01)
    pl = g.mix(g.mul(rim, 0.5), pl, (0.40, 0.24, 0.17))
    gap = st(g, g.sub(0.07, ed), 0, 0.01)
    col = g.mix(gap, pl, (0.21, 0.14, 0.10))
    return dict(color=col, height=g.smooth(0.03, 0.25, ed))


def bamboo(g):
    D, M, L = (0.36, 0.52, 0.22), (0.45, 0.62, 0.28), (0.56, 0.72, 0.35)
    n1 = g.noise(16, 2, detail=2, seed=181)
    col = g.ramp(n1, [(0, D), (0.42, M), (0.6, L)])
    nv = g.fract(g.mul(g.v, 2))            # 2 boğum / döşeme (v boyunca)
    pw = g.mul(st(g, g.sub(0.07, nv), 0, 0.01), st(g, nv, 0.012, 0.003))
    col = g.mix(g.mul(pw, 0.6), col, (0.70, 0.78, 0.55))   # boğum altı pudra
    ridge = st(g, g.sub(0.012, g.mn(nv, g.sub(1, nv))), 0, 0.003)
    col = g.mix(ridge, col, (0.62, 0.68, 0.34))
    line = st(g, g.sub(0.004, g.m('ABSOLUTE', g.sub(nv, 0.986))), 0, 0.002)
    col = g.mix(line, col, (0.26, 0.37, 0.15))
    return dict(color=col, height=ridge)


# ===================================================================== su
def water_stream(g):
    """Akış v yönünde (oyunda UV.v kaydırılır). Açık turkuaz; uzun ince açık / beyaz akış çizgileri; alfa = yarı saydamlık."""
    Dp, B, L, Wt = (0.24, 0.56, 0.68), (0.35, 0.71, 0.79), (0.58, 0.86, 0.90), (0.93, 0.99, 1.0)
    big = g.noise(3, 1.5, detail=1, seed=190)
    col = g.ramp(big, [(0, Dp), (0.42, B)])
    s1 = g.noise(16, 1.2, detail=1, rough=0.4, seed=191)
    m = g.noise(5, 3, detail=1, seed=192)
    ln = g.mul(st(g, s1, 0.585, 0.006), st(g, m, 0.47, 0.03))
    col = g.mix(ln, col, L)
    s2 = g.noise(26, 1.4, detail=0, seed=193)
    wl = g.mul(st(g, s2, 0.69, 0.005), st(g, m, 0.55, 0.03))
    col = g.mix(wl, col, Wt)
    a = g.add(g.add(g.mul(big, 0.12), 0.62), g.add(g.mul(ln, 0.12), g.mul(wl, 0.22)))
    return dict(color=col, alpha=g.comb(a, a, a))


def water_foam(g):
    """Beyaz köpük lekeleri ve çizgileri, saydam zemin üstünde (akış yönü v)."""
    n1 = g.noise(6, 3, detail=4, rough=0.6, seed=201)
    f1, ed, idd = g.pvor(16, 8, jit=1.0, seed=202)
    bub = g.mul(st(g, f1, 0.16, 0.03), g.gt(idd, 0.35))     # köpük içindeki küçük delikler
    body = st(g, n1, 0.56, 0.008)
    alpha = g.mul(body, g.sub(1, g.mul(g.sub(1, bub), st(g, n1, 0.6, 0.02))))
    col = g.ramp(n1, [(0, (0.74, 0.90, 0.95)), (0.585, (0.86, 0.95, 0.98)), (0.62, (0.97, 0.99, 1.0))])
    return dict(color=col, alpha=alpha)


TEX = {
    "M_plaster": (lambda g: plaster(g, (0.90, 0.84, 0.71)), False),
    "M_plaster_white": (lambda g: plaster(g, (0.94, 0.93, 0.89), warm=(0.84, 0.80, 0.72)), False),
    "M_stone": (stone_wall, True),
    "M_concrete": (concrete, False),
    "M_roof_tile": (lambda g: roof_tile(g, (0.76, 0.39, 0.22)), True),
    "M_roof_tile_green": (lambda g: roof_tile(g, (0.36, 0.55, 0.40)), True),
    "M_roof_tile_blue": (lambda g: roof_tile(g, (0.32, 0.46, 0.64)), True),
    "M_wood": (lambda g: wood(g, (0.40, 0.27, 0.17)), True),
    "M_wood_light": (lambda g: wood(g, (0.72, 0.56, 0.38)), True),
    "M_metal_dark": (metal_dark, False),
    "M_paper": (paper, False),
    "M_tatami": (tatami, True),
    "M_cloth_noren": (noren, False),
    "ground_grass": (grass, False),
    "ground_dirt": (dirt, False),
    "ground_cobble": (cobble, True),
    "ground_paving": (paving, True),
    "ground_sand": (sand, False),
    "ground_snow": (snow, False),
    "ground_rock": (ground_rock, True),
    "bark_broadleaf": (bark_broadleaf, True),
    "bark_pine": (bark_pine, True),
    "bamboo_stalk": (bamboo, False),
    "water_stream": (water_stream, False),
    "water_foam": (water_foam, False),
}


def bake_tex(name, fn, want_n):
    t0 = time.time()
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    g = T.G(mat)
    d = fn(g)
    col = T.bake(g, d["color"], RES)
    rgba = col.copy()
    alpha = "alpha" in d
    if alpha:
        a = T.bake(g, d["alpha"], RES)
        rgba[..., 3] = a[..., 0]
    T.save_png(rgba, os.path.join(OUT, name + ".png"), alpha=alpha)
    if want_n and "height" in d:
        h = T.bake(g, d["height"], RES)[..., 0]
        T.save_png(T.normal_from_height(h, 3.0), os.path.join(OUT, name + "_n.png"))
    # dikiş ölçümü: karşı kenarlar arası fark ~ iç komşu pikseller arası fark olmalı
    c = col[..., :3]
    seam = (np.abs(c[:, 0] - c[:, -1]).mean() + np.abs(c[0] - c[-1]).mean()) / 2
    inner = (np.abs(c[:, 500] - c[:, 501]).mean() + np.abs(c[500] - c[501]).mean()) / 2
    print("TEX_OK %s seam=%.4f inner=%.4f t=%.1fs" % (name, seam, inner, time.time() - t0), flush=True)


# ===================================================================== yaprak kümeleri (3B geometri -> alfa PNG)
def _leaf_shape(n=12, w=0.42, tip=1.0, pointy=1.6):
    """Yaprak dış hattı (yerel: taban 0,0 -> uç 0,1)."""
    pts = []
    for i in range(n + 1):
        t = i / n
        x = w * math.sin(math.pi * t) ** 0.9 * (1 - 0.35 * t ** pointy)
        pts.append((x, t * tip))
    right = pts
    left = [(-x, y) for x, y in reversed(pts[1:-1])]
    return right + left


def _cel_mat(name, rgb_hi, rgb_lo, rgb_mid=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    df = nt.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    nt.links.new(df.outputs[0], s2r.inputs[0])
    rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.interpolation = 'CONSTANT'
    els = rp.color_ramp.elements
    lin = lambda c: tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c)
    els[0].position = 0; els[0].color = (*lin(rgb_lo), 1)
    els[1].position = 0.22; els[1].color = (*lin(rgb_mid or rgb_hi), 1)
    if rgb_mid:
        e = els.new(0.55); e.color = (*lin(rgb_hi), 1)
    nt.links.new(s2r.outputs[0], rp.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(rp.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def _leaf_mesh(bm, base, d, side, size, bend, shape, rnd):
    """base: sap ucu, d: yaprak yönü (birim), side: yaprak düzlemindeki yan vektör."""
    up = d.cross(side).normalized()
    vs = []
    for x, y in shape:
        p = base + d * (y * size) + side * (x * size) + up * (bend * size * (y ** 2) + 0.15 * size * abs(x) ** 1.5)
        vs.append(bm.verts.new(p))
    f = bm.faces.new(vs)
    return f


def leaf_cluster(name, kind, seed=1):
    import random
    rnd = random.Random(seed)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.eevee.taa_render_samples = 16
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x = sc.render.resolution_y = RES
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.0
    sun = bpy.data.lights.new("s", 'SUN'); sun.energy = 4.0
    so = bpy.data.objects.new("s", sun); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(35), math.radians(-25), math.radians(20))
    mats = []
    if kind == "broad":
        mats = [_cel_mat("l%d" % i, hi, lo, mid) for i, (hi, mid, lo) in enumerate([
            ((0.55, 0.74, 0.30), (0.42, 0.62, 0.24), (0.25, 0.43, 0.17)),
            ((0.50, 0.70, 0.28), (0.38, 0.57, 0.22), (0.22, 0.39, 0.16)),
            ((0.60, 0.78, 0.34), (0.46, 0.66, 0.27), (0.28, 0.46, 0.19))])]
        twig = _cel_mat("tw", (0.50, 0.40, 0.30), (0.30, 0.23, 0.17))
    elif kind == "pine":
        mats = [_cel_mat("n%d" % i, hi, lo, mid) for i, (hi, mid, lo) in enumerate([
            ((0.36, 0.56, 0.33), (0.25, 0.44, 0.27), (0.14, 0.29, 0.19)),
            ((0.40, 0.60, 0.35), (0.28, 0.48, 0.29), (0.16, 0.31, 0.20))])]
        twig = _cel_mat("tw", (0.52, 0.36, 0.25), (0.30, 0.20, 0.14))
    else:  # sakura
        mats = [_cel_mat("p%d" % i, hi, lo, mid) for i, (hi, mid, lo) in enumerate([
            ((1.00, 0.80, 0.87), (0.96, 0.66, 0.78), (0.82, 0.46, 0.62)),
            ((1.00, 0.88, 0.92), (0.98, 0.74, 0.84), (0.86, 0.54, 0.68)),
            ((0.98, 0.70, 0.82), (0.92, 0.58, 0.73), (0.76, 0.40, 0.58))])]
        twig = _cel_mat("tw", (0.45, 0.30, 0.28), (0.26, 0.17, 0.16))
        mats.append(_cel_mat("ctr", (0.95, 0.55, 0.62), (0.80, 0.35, 0.45)))
        mats.append(_cel_mat("lf", (0.55, 0.72, 0.32), (0.30, 0.46, 0.20), (0.44, 0.62, 0.26)))
    bm = bmesh.new()
    mesh = bpy.data.meshes.new(name)
    for m in mats + [twig]:
        mesh.materials.append(m)
    TW = len(mats)

    def twig_seg(a, b, r):
        d = (b - a); L = d.length; d.normalize()
        s = d.cross(Vector((0, 0, 1))).normalized() * r
        q = [bm.verts.new(a + s), bm.verts.new(b + s * 0.4), bm.verts.new(b - s * 0.4), bm.verts.new(a - s)]
        f = bm.faces.new(q); f.material_index = TW

    if kind == "broad":
        shape = _leaf_shape(12, 0.40, 1.0, 1.4)
        # yuvarlak dolu küme: kısa sap + merkezden dışa ışınsal yapraklar; içte yukarı bakan, dışta yatık (kubbe)
        twig_seg(Vector((0, -0.46, -0.05)), Vector((0, -0.05, -0.02)), 0.010)
        for s_ in range(5):
            ang = s_ * 1.256 + 0.3
            twig_seg(Vector((0, -0.05, -0.02)), Vector((math.cos(ang) * 0.16, math.sin(ang) * 0.16, -0.02)), 0.006)
        for i in range(78):
            ring = i / 78.0
            r0 = 0.20 * (1 - ring) ** 0.8
            ang = rnd.uniform(0, 2 * math.pi)
            base = Vector((math.cos(ang) * r0, math.sin(ang) * r0, 0.10 * ring))
            out = Vector((math.cos(ang + rnd.uniform(-0.5, 0.5)), math.sin(ang + rnd.uniform(-0.5, 0.5)), 0))
            d = (out + Vector((0, 0, rnd.uniform(-0.1, 0.5) * ring))).normalized()
            side = d.cross(Vector((0, 0, 1))).normalized()
            tilt = rnd.uniform(-0.5, 0.5)
            side = (side * math.cos(tilt) + Vector((0, 0, 1)) * math.sin(tilt)).normalized()
            f = _leaf_mesh(bm, base, d, side, rnd.uniform(0.15, 0.20) * (0.8 + 0.3 * (1 - ring)), rnd.uniform(-0.25, 0.05), shape, rnd)
            f.material_index = rnd.randrange(len(mats))
    elif kind == "pine":
        needle = [(0.012, 0.0), (0.008, 1.0), (-0.008, 1.0), (-0.012, 0.0)]
        twig_seg(Vector((0, -0.48, 0)), Vector((0, 0.40, 0)), 0.012)
        for j in range(9):
            y = -0.35 + j * 0.09
            for sgn in (-1, 1):
                a = Vector((0, y, 0.01)); b = a + Vector((sgn * 0.22, 0.12, 0))
                twig_seg(a, b, 0.006)
        for i in range(520):
            if i < 230:
                y = rnd.uniform(-0.40, 0.38); base = Vector((0, y, 0.0))
            else:
                j = rnd.randrange(9); sgn = rnd.choice((-1, 1)); t = rnd.uniform(0, 1)
                base = Vector((sgn * 0.22 * t, -0.35 + j * 0.09 + 0.12 * t, 0.01))
            ang = rnd.uniform(0, 2 * math.pi)
            d = Vector((math.cos(ang), math.sin(ang) * 0.8 + 0.35, rnd.uniform(-0.6, 0.6))).normalized()
            side = d.cross(Vector((0, 0, 1))).normalized()
            L = rnd.uniform(0.11, 0.17)
            vs = [bm.verts.new(base + d * (y_ * L) + side * x * 1.0) for x, y_ in needle]
            f = bm.faces.new(vs); f.material_index = rnd.randrange(len(mats))
    else:
        petal = _leaf_shape(8, 0.55, 1.0, 0.5)
        petal = [(x, y) for x, y in petal]
        # dallar + çiçek kümeleri (5 taç yaprak, üst-ortada kalp çentiği) + birkaç taze yaprak
        twig_seg(Vector((0, -0.48, 0)), Vector((0.05, 0.30, 0)), 0.012)
        for s in range(5):
            a = Vector((0.0, -0.3 + s * 0.15, 0)); b = a + Vector((rnd.choice((-1, 1)) * rnd.uniform(0.2, 0.32), rnd.uniform(0.0, 0.15), 0))
            twig_seg(a, b, 0.006)
        lshape = _leaf_shape(10, 0.38, 1.0, 1.6)
        for i in range(8):
            base = Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.35, 0.3), -0.02))
            ang = rnd.uniform(0, 2 * math.pi)
            d = Vector((math.cos(ang), math.sin(ang), 0)); side = d.cross(Vector((0, 0, 1)))
            f = _leaf_mesh(bm, base, d, side, 0.16, 0.0, lshape, rnd); f.material_index = len(mats) - 1
        for i in range(30):
            r_ = 0.36 * math.sqrt(rnd.random()); a_ = rnd.uniform(0, 2 * math.pi)
            c = Vector((r_ * math.cos(a_), r_ * math.sin(a_) * 1.1, 0.02 + i * 0.002))
            rot = rnd.uniform(0, 2 * math.pi); sz = rnd.uniform(0.055, 0.075)
            mi = rnd.randrange(len(mats) - 2)
            nrm = Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 1)).normalized()
            sd0 = nrm.cross(Vector((1, 0, 0))).normalized(); sd1 = nrm.cross(sd0)
            for p in range(5):
                aa = rot + p * 2 * math.pi / 5
                dd = (sd0 * math.cos(aa) + sd1 * math.sin(aa))
                sd = nrm.cross(dd)
                vs = []
                for x, y in petal:
                    notch = 0.12 * max(0.0, 1 - abs(x) / 0.12) if y > 0.9 else 0.0
                    vs.append(bm.verts.new(c + dd * (y - notch) * sz + sd * x * sz + nrm * (0.25 * y * y * sz)))
                f = bm.faces.new(vs); f.material_index = mi
            cv = [bm.verts.new(c + nrm * 0.004 + (sd0 * math.cos(q * 1.257) + sd1 * math.sin(q * 1.257)) * sz * 0.18) for q in range(5)]
            f = bm.faces.new(cv); f.material_index = len(mats) - 2
    bm.to_mesh(mesh); bm.free()
    for p in mesh.polygons:
        if p.normal.z < 0:
            p.flip()
    o = bpy.data.objects.new(name, mesh); sc.collection.objects.link(o)
    cd = bpy.data.cameras.new("c"); cd.type = 'ORTHO'; cd.ortho_scale = 1.0
    co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co); co.location = (0, 0, 5); sc.camera = co
    p = os.path.join(OUT, name + ".png")
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print("TEX_OK", name, "(yaprak kümesi, alfa)", flush=True)


LEAVES = {"leaf_broadleaf": "broad", "leaf_pine": "pine", "leaf_sakura": "sakura"}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = argv or (list(TEX) + list(LEAVES))
    tex_names = [n for n in names if n in TEX]
    if tex_names:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        T.setup_cycles(4)
        for n in tex_names:
            fn, wn = TEX[n]
            bake_tex(n, fn, wn)
    for n in names:
        if n in LEAVES:
            leaf_cluster(n, LEAVES[n])
