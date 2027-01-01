"""YENİ DÜNYA 1b (devam): Ateş DIŞINDAKİ biyomların zemin dokuları. Ateş seti tex_ground.py (stil kaynağı, dokunma).
Aynı hat: düğüm grafiği -> Cycles EMIT pişirme, dönemli gürültü (dikişsiz), LINEAR ton lekeleri, fırça izi, seyrek ayrıntı.
  blender -b --python tex_ground_biomes.py -- [ad ... | önek_]     (boş = hepsi; "wind_" gibi önek de olur)
Çıktı: _tmp/ground/<ad>.png (1024) + <ad>_n.png (512 normal) + <ad>_h.png (yükseklik)
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import _texgraph as T
import tex_ground as TG
from tex_ground import L, soft, brush


# ------------------------------------------------------------------ ortak fırçalar
def ridge(g, n, w=0.02):
    """gürültünün 0.5'ten geçtiği yerde ince kıvrık çizgi (çatlak / damar)."""
    return g.sub(1.0, g.smooth(0.0, w, g.m('ABSOLUTE', g.sub(n, 0.5))))


def blot(g, col, seed, sc, lc, dc, a=0.4, t=0.6, w=0.07):
    """orta ölçek açık + koyu ton lekesi (iki ayrı eşik, yumuşak kenar)."""
    mid = g.noise(sc, detail=2, seed=seed)
    col = g.mix(g.mul(soft(g, mid, t, w), a), col, lc)
    col = g.mix(g.mul(soft(g, g.sub(1, mid), t + 0.02, w), a), col, dc)
    return col


def strokes(g, col, seed, nu, nv, c, a=0.35, thr=0.64, w=0.015, u=None, v=None, gate=8):
    """fırça darbesi: gerilmiş gürültünün tepeleri, ikinci gürültüyle kesik kesik."""
    b = g.noise(nu, nv, detail=1, seed=seed, u=u, v=v)
    s = g.mul(soft(g, b, thr, w), soft(g, g.noise(gate, seed=seed + 0.5), 0.5, 0.1))
    return g.mix(g.mul(s, a), col, c)


def diag(g):
    """45 derece dönmüş dönemli koordinat (u+v, v-u): tam sayı birleşimi -> dikiş korunur."""
    return g.add(g.u, g.v), g.sub(g.v, g.u)


def warp_uv(g, amp, sc, seed):
    return (g.mad(g.sub(g.noise(sc, seed=seed), 0.5), amp, g.u),
            g.mad(g.sub(g.noise(sc, seed=seed + 1), 0.5), amp, g.v))


def sparse_bits(g, col, sc, seed, r, p, c0, c1, h=None):
    """seyrek küçük parça (çakıl, kabuk, parıltı): hücrelerin yalnız (1-p) kadarı."""
    f1, ed, idd = g.pvor(sc, jit=1.0, seed=seed)
    bit = g.mul(soft(g, g.sub(r, f1), 0.0, r * 0.3), g.gt(idd, p))
    col = g.mix(bit, col, L(g, idd, [(p, c0), (1.0, c1)]))
    return col, bit


def fissure(g, nu, nv, seed, w=0.012, keep=0.5, warp=0.04, mask_sc=3):
    """köşeli kırık çizgisi: Voronoi kenarının yalnız parçaları (kapalı halka / harita çizgisi olmasın)."""
    u2, v2 = warp_uv(g, warp, 5, seed)
    f1, ed, idd = g.pvor(nu, nv, jit=0.85, seed=seed + 2, u=u2, v=v2)
    line = g.sub(1, g.smooth(w * 0.3, w, ed))
    return g.mul(line, soft(g, g.noise(mask_sc, detail=2, seed=seed + 3), keep, 0.06))


def cell_local(g, C, off, seed, stagger=0.5):
    """C x C hücre, her hücrede rastgele döndürülmüş yerel koordinat (-0.5..0.5) + 3 rastgele sayı."""
    u = g.add(g.u, off[0]); v = g.add(g.v, off[1])
    fx, fy, e, r, iy, cc, ex, ey = g.cells(C, C, stagger if C % 2 == 0 else 0.0, u=u, v=v, seed=seed)  # tek satır sayısında kaydırma dikiş açar
    _, r2, r3 = g.sep_rgb(cc)
    x = g.sub(fx, 0.5); y = g.sub(fy, 0.5)
    a = g.mul(r, 6.2831853)
    ca, sa = g.m('COSINE', a), g.m('SINE', a)
    xr = g.add(g.mul(x, ca), g.mul(y, sa))
    yr = g.sub(g.mul(y, ca), g.mul(x, sa))
    return xr, yr, r, r2, r3


# ------------------------------------------------------------------ RÜZGÂR (Suna: sıcak okr / turuncu)
def wind_sand_ripple(g):
    big = g.noise(2, detail=3, seed=101)
    col = L(g, big, [(0.25, (0.78, 0.57, 0.34)), (0.5, (0.86, 0.66, 0.41)), (0.75, (0.92, 0.75, 0.50))])
    col = blot(g, col, 102, 4, (0.94, 0.79, 0.55), (0.73, 0.52, 0.31), 0.35)
    warp = g.add(g.mul(g.noise(2, detail=2, seed=103), 3.0), g.mul(g.noise(7, seed=104), 0.4))
    ph = g.add(g.add(g.mul(g.v, 20), g.u), warp)
    f = g.fract(ph)
    lit = g.mul(g.smooth(0.05, 0.66, f), g.sub(1, g.smooth(0.66, 0.74, f)))
    shd = g.mul(g.smooth(0.70, 0.78, f), g.sub(1, g.smooth(0.88, 1.0, f)))
    strength = g.smooth(0.3, 0.65, g.noise(3, detail=2, seed=105))
    strength = g.mad(strength, 0.6, 0.4)
    col = g.mix(g.mul(g.mul(lit, strength), 0.35), col, (0.97, 0.84, 0.62))
    col = g.mix(g.mul(g.mul(shd, strength), 0.45), col, (0.68, 0.46, 0.27))
    hgt = g.add(g.mul(g.mul(g.sub(lit, shd), strength), 0.4), g.mul(big, 0.6))
    return dict(color=col, height=hgt)


def wind_sand_hard(g):
    big = g.noise(2, detail=3, seed=111)
    col = L(g, big, [(0.25, (0.70, 0.50, 0.31)), (0.5, (0.78, 0.58, 0.37)), (0.75, (0.85, 0.66, 0.44))])
    col = blot(g, col, 112, 5, (0.88, 0.71, 0.49), (0.62, 0.43, 0.27), 0.35)
    col = strokes(g, col, 113, 4, 34, (0.90, 0.74, 0.52), 0.35)
    col = strokes(g, col, 114, 5, 40, (0.63, 0.44, 0.28), 0.3, thr=0.66)
    cr = fissure(g, 6, 6, 115, w=0.01, keep=0.62)
    col = g.mix(g.mul(cr, 0.35), col, (0.55, 0.38, 0.24))
    col, peb = sparse_bits(g, col, 24, 117, 0.12, 0.93, (0.66, 0.52, 0.38), (0.80, 0.66, 0.50))
    return dict(color=col, height=g.add(g.mul(big, 0.6), g.sub(g.mul(peb, 0.5), g.mul(cr, 0.2))))


def wind_canyon_rock(g):
    warp = g.add(g.mul(g.noise(2, 1, detail=3, seed=121), 0.6), g.mul(g.noise(7, 3, seed=122), 0.06))
    s = g.add(g.mul(g.v, 2), warp)
    band = g.fract(s)
    c1, c2, c2b, c3 = (0.74, 0.42, 0.26), (0.83, 0.55, 0.35), (0.80, 0.51, 0.32), (0.64, 0.34, 0.21)
    c4, c4b, c5, c6 = (0.87, 0.63, 0.41), (0.84, 0.58, 0.37), (0.77, 0.46, 0.28), (0.70, 0.40, 0.25)
    col = L(g, band, [(0.0, c1), (0.12, c1), (0.15, c2), (0.34, c2b), (0.36, c3), (0.42, c3), (0.45, c4),
                      (0.66, c4b), (0.69, c5), (0.83, c5), (0.86, c6), (0.97, c6), (1.0, c1)])
    lam = g.fract(g.add(g.mul(s, 9), g.mul(g.noise(10, 4, seed=129), 0.6)))
    lam = g.mul(g.smooth(0.0, 0.1, lam), g.sub(1, g.smooth(0.12, 0.3, lam)))
    col = g.mix(g.mul(g.mul(lam, soft(g, g.noise(4, seed=130), 0.5, 0.15)), 0.18), col, (0.55, 0.28, 0.17))
    ledge = g.add(g.sub(1, g.smooth(0.0, 0.03, g.m('ABSOLUTE', g.sub(band, 0.355)))),
                  g.sub(1, g.smooth(0.0, 0.025, g.m('ABSOLUTE', g.sub(band, 0.975)))))
    col = g.mix(g.mul(g.clamp01(ledge), 0.4), col, (0.48, 0.24, 0.15))
    col = blot(g, col, 123, 3, (0.93, 0.72, 0.52), (0.56, 0.28, 0.17), 0.3)
    col = strokes(g, col, 124, 3, 40, (0.93, 0.70, 0.48), 0.3)
    col = strokes(g, col, 125, 4, 46, (0.52, 0.26, 0.16), 0.22, thr=0.66)
    cr = fissure(g, 8, 2, 126, w=0.02, keep=0.55, warp=0.03)
    col = g.mix(g.mul(cr, 0.55), col, (0.40, 0.19, 0.12))
    return dict(color=col, height=g.sub(g.add(g.mul(band, 0.6), g.mul(g.noise(6, seed=128), 0.4)), g.mul(cr, 0.3)))


def wind_clay_cracked(g):
    big = g.noise(2, detail=3, seed=131)
    col = L(g, big, [(0.25, (0.70, 0.50, 0.33)), (0.5, (0.78, 0.58, 0.39)), (0.75, (0.84, 0.65, 0.45))])
    col = blot(g, col, 132, 5, (0.88, 0.70, 0.50), (0.63, 0.44, 0.29), 0.3)
    u2, v2 = warp_uv(g, 0.05, 4, 133)
    f1, ed, idd = g.pvor(7, jit=0.85, seed=134, u=u2, v=v2)
    col = g.mix(0.22, col, L(g, idd, [(0.0, (0.72, 0.52, 0.34)), (0.5, (0.80, 0.60, 0.40)), (1.0, (0.86, 0.67, 0.46))]))
    lift = g.sub(1, g.smooth(0.03, 0.16, ed))
    col = g.mix(g.mul(lift, 0.28), col, (0.92, 0.76, 0.56))
    crack = g.sub(1, g.smooth(0.010, 0.026, ed))
    col = g.mix(g.mul(crack, 0.9), col, (0.34, 0.21, 0.13))
    f1b, edb, idb = g.pvor(17, jit=0.85, seed=135, u=u2, v=v2)
    crack2 = g.mul(g.sub(1, g.smooth(0.006, 0.02, edb)), soft(g, g.noise(4, seed=136), 0.55, 0.06))
    col = g.mix(g.mul(crack2, 0.55), col, (0.46, 0.30, 0.19))
    col = strokes(g, col, 137, 30, 6, (0.90, 0.74, 0.54), 0.2, thr=0.66)
    hgt = g.sub(g.add(g.mul(big, 0.3), g.mul(lift, 0.3)), g.add(g.mul(crack, 0.7), g.mul(crack2, 0.3)))
    return dict(color=col, height=hgt)


def wind_sandstone_pave(g):
    u2, v2 = warp_uv(g, 0.014, 4, 141)
    fx, fy, e, r, iy, cc, ex, ey = g.cells(3, 4, 0.5, u=u2, v=v2, seed=142)
    stn = L(g, r, [(0.0, (0.78, 0.60, 0.41)), (0.5, (0.83, 0.66, 0.46)), (1.0, (0.87, 0.72, 0.52))])
    stn = blot(g, stn, 143, 4, (0.92, 0.79, 0.59), (0.70, 0.52, 0.34), 0.3)
    stn = strokes(g, stn, 144, 6, 60, (0.72, 0.54, 0.36), 0.22, thr=0.65)
    stn = strokes(g, stn, 145, 6, 50, (0.93, 0.80, 0.60), 0.22, thr=0.66)
    dome = g.smooth(0.002, 0.018, e)
    stn = g.mix(g.mul(g.sub(1, dome), 0.3), stn, (0.64, 0.47, 0.31))
    chip = fissure(g, 10, 10, 146, w=0.008, keep=0.66)
    stn = g.mix(g.mul(chip, 0.4), stn, (0.56, 0.40, 0.26))
    joint = g.smooth(0.0015, 0.004, e)
    col = g.mix(joint, (0.58, 0.43, 0.28), stn)
    sandm = soft(g, g.noise(3, detail=3, seed=148), 0.56, 0.08)
    sandm = g.mx(g.mul(sandm, 0.85), g.mul(g.sub(1, g.smooth(0.0, 0.012, e)), 0.6))
    sandc = L(g, g.noise(12, seed=149), [(0.3, (0.83, 0.65, 0.42)), (0.7, (0.89, 0.72, 0.48))])
    sandc = strokes(g, sandc, 150, 4, 40, (0.93, 0.78, 0.55), 0.3)
    col = g.mix(sandm, col, sandc)
    return dict(color=col, height=g.sub(g.mul(dome, g.sub(1, g.mul(sandm, 0.5))), g.mul(chip, 0.2)))


def wind_salt_crust(g):
    big = g.noise(2, detail=3, seed=151)
    col = L(g, big, [(0.25, (0.86, 0.84, 0.80)), (0.5, (0.93, 0.91, 0.88)), (0.75, (0.97, 0.96, 0.94))])
    col = blot(g, col, 152, 4, (0.99, 0.98, 0.96), (0.80, 0.76, 0.70), 0.35)
    col = g.mix(g.mul(soft(g, g.noise(3, seed=153), 0.62, 0.08), 0.25), col, (0.95, 0.87, 0.84))
    u2, v2 = warp_uv(g, 0.05, 4, 154)
    f1, ed, idd = g.pvor(6, jit=0.85, seed=155, u=u2, v=v2)
    fade = g.smooth(0.35, 0.65, g.noise(3, detail=2, seed=156))
    rid = g.mul(g.sub(1, g.smooth(0.008, 0.04, ed)), fade)
    sh = g.mul(g.mul(g.smooth(0.03, 0.06, ed), g.sub(1, g.smooth(0.06, 0.13, ed))), fade)
    col = g.mix(g.mul(sh, 0.3), col, (0.76, 0.78, 0.80))
    col = g.mix(g.mul(rid, 0.8), col, (1.0, 1.0, 0.99))
    mud = soft(g, g.noise(5, detail=2, seed=157), 0.70, 0.04)
    col = g.mix(g.mul(mud, 0.45), col, (0.62, 0.57, 0.50))
    col = strokes(g, col, 158, 4, 36, (1.0, 0.99, 0.97), 0.3)
    return dict(color=col, height=g.sub(g.add(g.mul(big, 0.4), g.mul(rid, 0.6)), g.mul(mud, 0.3)))


# ------------------------------------------------------------------ TOPRAK (Iwa: soğuk gri)
def earth_granite(g):
    big = g.noise(2, detail=3, seed=201)
    col = L(g, big, [(0.25, (0.50, 0.51, 0.53)), (0.5, (0.59, 0.60, 0.61)), (0.75, (0.68, 0.68, 0.68))])
    u2, v2 = warp_uv(g, 0.08, 3, 210)
    f1, ed, idd = g.pvor(3, jit=0.85, seed=211, u=u2, v=v2)
    face = L(g, idd, [(0.0, (0.52, 0.53, 0.55)), (0.5, (0.61, 0.61, 0.62)), (1.0, (0.70, 0.70, 0.69))])
    col = g.mix(g.mul(g.smooth(0.0, 0.12, ed), 0.4), col, face)
    col = blot(g, col, 202, 5, (0.75, 0.75, 0.74), (0.43, 0.44, 0.47), 0.3)
    col = strokes(g, col, 203, 4, 36, (0.76, 0.76, 0.75), 0.25)
    col = strokes(g, col, 204, 5, 40, (0.42, 0.43, 0.46), 0.22, thr=0.66)
    gr = soft(g, g.noise(64, detail=1, seed=205), 0.7, 0.04)
    col = g.mix(g.mul(gr, 0.12), col, (0.34, 0.35, 0.37))
    gl = soft(g, g.noise(50, detail=1, seed=212), 0.7, 0.04)
    col = g.mix(g.mul(gl, 0.12), col, (0.80, 0.79, 0.76))
    cr = fissure(g, 4, 4, 206, w=0.012, keep=0.55, warp=0.05)
    col = g.mix(g.mul(cr, 0.7), col, (0.30, 0.31, 0.33))
    lic = soft(g, g.noise(5, detail=2, seed=208), 0.72, 0.04)
    col = g.mix(g.mul(lic, 0.35), col, (0.68, 0.66, 0.52))
    return dict(color=col, height=g.sub(g.add(g.mul(big, 0.5), g.mul(g.smooth(0.0, 0.15, ed), 0.4)), g.mul(cr, 0.4)))


def earth_scree(g):
    base = g.noise(3, detail=3, seed=211)
    col = L(g, base, [(0.3, (0.42, 0.41, 0.39)), (0.7, (0.52, 0.51, 0.48))])
    col = blot(g, col, 218, 5, (0.58, 0.57, 0.54), (0.36, 0.35, 0.33), 0.3)
    col = strokes(g, col, 219, 5, 40, (0.58, 0.57, 0.54), 0.3)
    h = g.mul(base, 0.15)
    dens = soft(g, g.noise(3, detail=2, seed=217), 0.45, 0.15)
    for k, (sc, p) in enumerate([(30, 0.5), (17, 0.58), (10, 0.7)]):
        u2, v2 = warp_uv(g, 0.4 / sc, sc, 230 + k)
        f1, ed, idd = g.pvor(sc, jit=0.85, seed=213 + k, u=u2, v=v2)
        pres = g.mul(g.gt(idd, p), g.gt(dens, g.mul(g.sub(idd, p), 1.0 / (1 - p) * 0.8)))
        body = g.mul(g.smooth(0.06, 0.10, ed), pres)
        stone = L(g, idd, [(p, (0.50, 0.51, 0.52)), (p + (1 - p) * 0.4, (0.58, 0.58, 0.58)),
                           (p + (1 - p) * 0.75, (0.64, 0.64, 0.63)), (1.0, (0.54, 0.54, 0.55))])
        lit = soft(g, g.noise(sc * 1.5, detail=1, seed=220 + k), 0.5, 0.12)
        stone = g.mix(g.mul(lit, 0.3), stone, (0.74, 0.74, 0.73))
        rim = g.sub(1, g.smooth(0.08, 0.2, ed))
        stone = g.mix(g.mul(rim, 0.3), stone, (0.42, 0.43, 0.45))
        shad = g.mul(g.sub(g.smooth(0.02, 0.06, ed), body), pres)
        col = g.mix(g.mul(g.clamp01(shad), 0.35), col, (0.30, 0.30, 0.29))
        col = g.mix(body, col, stone)
        h = g.mx(h, g.mul(body, g.mad(g.smooth(0.06, 0.4, ed), 0.6, 0.4)))
    return dict(color=col, height=h)


def earth_alpine_grass(g):
    big = g.noise(2, detail=3, rough=0.55, seed=221)
    mid = g.noise(6, detail=2, seed=222)
    col = L(g, big, [(0.25, (0.25, 0.39, 0.26)), (0.48, (0.34, 0.49, 0.31)), (0.70, (0.44, 0.58, 0.37))])
    col = g.mix(g.mul(soft(g, mid, 0.58, 0.06), 0.45), col, (0.48, 0.62, 0.40))
    col = g.mix(g.mul(soft(g, g.sub(1, mid), 0.62, 0.06), 0.4), col, (0.21, 0.32, 0.22))
    col = strokes(g, col, 223, 14, 50, (0.54, 0.67, 0.44), 0.35)
    col = strokes(g, col, 224, 50, 14, (0.19, 0.30, 0.20), 0.3, thr=0.66)
    dirt = soft(g, g.noise(4, detail=2, seed=225), 0.66, 0.05)
    col = g.mix(g.mul(dirt, 0.4), col, (0.46, 0.43, 0.34))
    # taşlı toprak: çimenin seyreldiği yerde gri, düzensiz (disk değil) leke + kısa fırça
    sn = g.noise(5, detail=3, seed=226)
    rock = soft(g, sn, 0.68, 0.025)
    rc = L(g, g.noise(14, detail=2, seed=227), [(0.3, (0.48, 0.50, 0.48)), (0.7, (0.60, 0.61, 0.59))])
    rc = strokes(g, rc, 229, 30, 30, (0.70, 0.71, 0.69), 0.4, thr=0.6, gate=6)
    rc = strokes(g, rc, 228, 40, 12, (0.30, 0.40, 0.27), 0.5, thr=0.6, gate=5)
    col = g.mix(g.mul(rock, 0.75), col, rc)
    return dict(color=col, height=g.add(g.add(g.mul(big, 0.4), g.mul(mid, 0.3)), g.mul(rock, 0.5)))


def earth_stone_step(g):
    u2, v2 = warp_uv(g, 0.01, 3, 231)
    fx, fy, e, r, iy, cc, ex, ey = g.cells(2, 2, 0.5, u=u2, v=v2, seed=232)
    stn = L(g, r, [(0.0, (0.54, 0.53, 0.51)), (0.5, (0.59, 0.58, 0.56)), (1.0, (0.64, 0.63, 0.60))])
    stn = blot(g, stn, 233, 4, (0.70, 0.69, 0.66), (0.45, 0.45, 0.45), 0.3)
    du, dv = diag(g)
    ca = g.fract(g.add(g.mul(du, 60), g.mul(g.noise(5, seed=234), 2.5)))
    cb = g.fract(g.add(g.mul(dv, 60), g.mul(g.noise(5, seed=235), 2.5)))
    chis = g.mix_f(g.gt(r, 0.5), ca, cb)
    line = g.mul(g.smooth(0.0, 0.1, chis), g.sub(1, g.smooth(0.15, 0.45, chis)))
    line = g.mul(line, soft(g, g.noise(6, seed=236), 0.4, 0.15))
    stn = g.mix(g.mul(line, 0.28), stn, (0.40, 0.40, 0.40))
    wear = soft(g, g.noise(3, detail=2, seed=237), 0.58, 0.1)
    stn = g.mix(g.mul(wear, 0.35), stn, (0.72, 0.71, 0.68))
    dome = g.smooth(0.003, 0.03, e)
    stn = g.mix(g.mul(g.sub(1, dome), 0.3), stn, (0.44, 0.44, 0.45))
    chip = fissure(g, 6, 6, 238, w=0.008, keep=0.6)
    stn = g.mix(g.mul(chip, 0.55), stn, (0.34, 0.34, 0.35))
    col = g.mix(g.smooth(0.0015, 0.004, e), (0.36, 0.35, 0.34), stn)
    return dict(color=col, height=g.sub(g.mul(dome, g.sub(1, g.mul(line, 0.15))), g.mul(chip, 0.2)))


def earth_slag(g):
    big = g.noise(3, detail=3, seed=241)
    col = L(g, big, [(0.25, (0.16, 0.15, 0.15)), (0.5, (0.23, 0.22, 0.21)), (0.75, (0.31, 0.29, 0.28))])
    h = g.mul(big, 0.3)
    for k, sc in enumerate([16, 9]):
        f1, ed, idd = g.pvor(sc, jit=0.85, seed=242 + k)
        body = g.mul(g.smooth(0.03, 0.07, ed), g.gt(idd, 0.3))
        lump = L(g, idd, [(0.3, (0.22, 0.21, 0.21)), (1.0, (0.32, 0.30, 0.29))])
        hi = soft(g, g.noise(sc * 1.5, detail=1, seed=250 + k), 0.55, 0.1)
        lump = g.mix(g.mul(hi, 0.3), lump, (0.42, 0.42, 0.45))
        col = g.mix(body, col, lump)
        h = g.mx(h, g.mul(body, g.sub(1, g.smooth(0.0, 0.5, f1))))
    rust = soft(g, g.noise(3, detail=3, seed=246), 0.6, 0.06)
    col = g.mix(g.mul(rust, 0.6), col, L(g, g.noise(12, seed=247), [(0.3, (0.40, 0.21, 0.11)), (0.7, (0.56, 0.31, 0.15))]))
    sheen = soft(g, g.noise(5, detail=2, seed=248), 0.68, 0.05)
    col = g.mix(g.mul(sheen, 0.4), col, (0.32, 0.31, 0.44))
    col = strokes(g, col, 249, 5, 36, (0.40, 0.38, 0.37), 0.25)
    return dict(color=col, height=h)


# ------------------------------------------------------------------ YILDIRIM (Kumo: açık bej-gri)
def _crag_base(g, s0):
    big = g.noise(2, detail=3, seed=s0)
    col = L(g, big, [(0.25, (0.64, 0.62, 0.57)), (0.5, (0.73, 0.71, 0.66)), (0.75, (0.81, 0.79, 0.74))])
    u2, v2 = warp_uv(g, 0.08, 3, s0 + 2)
    f1, ed, idd = g.pvor(3, jit=0.85, seed=s0 + 3, u=u2, v=v2)
    face = L(g, idd, [(0.0, (0.64, 0.62, 0.58)), (0.5, (0.75, 0.73, 0.68)), (1.0, (0.84, 0.82, 0.77))])
    col = g.mix(g.mul(g.smooth(0.0, 0.1, ed), 0.45), col, face)
    col = blot(g, col, s0 + 1, 4, (0.87, 0.85, 0.80), (0.56, 0.54, 0.51), 0.3)
    col = strokes(g, col, s0 + 5, 30, 3, (0.58, 0.56, 0.52), 0.28, thr=0.64)
    col = strokes(g, col, s0 + 6, 26, 4, (0.88, 0.86, 0.82), 0.28, thr=0.66)
    cr = fissure(g, 4, 4, s0 + 7, w=0.012, keep=0.5, warp=0.06)
    cr2 = fissure(g, 9, 9, s0 + 9, w=0.007, keep=0.6, warp=0.03)
    col = g.mix(g.mul(cr2, 0.45), col, (0.46, 0.44, 0.41))
    col = g.mix(g.mul(cr, 0.7), col, (0.38, 0.36, 0.34))
    hgt = g.sub(g.add(g.mul(big, 0.5), g.mul(g.smooth(0.0, 0.2, ed), 0.4)), g.mul(g.add(cr, cr2), 0.3))
    return col, hgt, g.clamp01(g.add(cr, g.mul(cr2, 0.6)))


def lightning_crag(g):
    col, hgt, _ = _crag_base(g, 301)
    return dict(color=col, height=hgt)


def lightning_crag_moss(g):
    col, hgt, cr = _crag_base(g, 311)
    mm = g.noise(5, detail=3, seed=321)
    patch = soft(g, mm, 0.58, 0.012)
    near = g.mul(soft(g, g.noise(5, detail=2, seed=322), 0.45, 0.1), cr)
    moss = g.clamp01(g.add(patch, g.mul(near, 0.9)))
    mc = L(g, g.noise(8, detail=2, seed=323), [(0.3, (0.42, 0.50, 0.32)), (0.7, (0.53, 0.60, 0.38))])
    mc = strokes(g, mc, 324, 40, 40, (0.62, 0.69, 0.44), 0.4, thr=0.62, gate=6)
    mc = strokes(g, mc, 325, 40, 40, (0.32, 0.40, 0.26), 0.3, thr=0.64, gate=6)
    rim = g.sub(soft(g, mm, 0.56, 0.015), patch)
    col = g.mix(g.mul(g.clamp01(rim), 0.3), col, (0.44, 0.44, 0.38))
    col = g.mix(moss, col, mc)
    return dict(color=col, height=g.add(hgt, g.mul(moss, 0.3)))


def lightning_glass_sand(g):
    """yıldırım camı kumu: açık gri kum; yıldırımın erittiği koyu, parlak cam kabuk lekeleri (içi çatlak, kenarı ışık)."""
    big = g.noise(2, detail=3, seed=331)
    col = L(g, big, [(0.25, (0.64, 0.64, 0.62)), (0.5, (0.72, 0.71, 0.68)), (0.75, (0.79, 0.78, 0.75))])
    col = blot(g, col, 332, 5, (0.84, 0.83, 0.80), (0.56, 0.56, 0.55), 0.3)
    col = strokes(g, col, 333, 4, 34, (0.84, 0.83, 0.80), 0.3)
    col = strokes(g, col, 334, 5, 40, (0.55, 0.55, 0.55), 0.25, thr=0.66)
    gn = g.noise(4, detail=3, rough=0.6, seed=335)
    glass = soft(g, gn, 0.615, 0.008)
    scorch = g.sub(soft(g, gn, 0.57, 0.04), glass)
    col = g.mix(g.mul(g.clamp01(scorch), 0.45), col, (0.48, 0.47, 0.46))
    du, dv = diag(g)
    gc = L(g, g.noise(4, 10, detail=1, seed=336, u=du, v=dv), [(0.3, (0.30, 0.34, 0.40)), (0.7, (0.42, 0.48, 0.55))])
    refl = g.mul(soft(g, g.noise(4, 16, detail=1, seed=337, u=du, v=dv), 0.62, 0.02), 0.7)
    gc = g.mix(refl, gc, (0.78, 0.86, 0.92))
    gcr = fissure(g, 18, 18, 338, w=0.006, keep=0.4, warp=0.02)
    gc = g.mix(g.mul(gcr, 0.6), gc, (0.20, 0.22, 0.26))
    edge = g.mul(g.sub(soft(g, gn, 0.615, 0.008), soft(g, gn, 0.635, 0.008)), 1.0)
    gc = g.mix(g.mul(g.clamp01(edge), 0.5), gc, (0.70, 0.78, 0.84))
    col = g.mix(glass, col, gc)
    col, gl = sparse_bits(g, col, 36, 339, 0.06, 0.975, (0.80, 0.88, 0.93), (0.96, 0.98, 1.0))
    return dict(color=col, height=g.add(g.mul(big, 0.6), g.mul(glass, 0.3)))


# ------------------------------------------------------------------ SU (Kiri: gri-yeşil, sisli)
def water_wet_stone(g):
    big = g.noise(2, detail=3, seed=401)
    col = L(g, big, [(0.25, (0.28, 0.32, 0.31)), (0.5, (0.36, 0.40, 0.38)), (0.75, (0.44, 0.48, 0.45))])
    u2, v2 = warp_uv(g, 0.08, 3, 403)
    f1, ed, idd = g.pvor(3, jit=0.85, seed=404, u=u2, v=v2)
    face = L(g, idd, [(0.0, (0.29, 0.33, 0.32)), (0.5, (0.37, 0.41, 0.39)), (1.0, (0.45, 0.49, 0.46))])
    col = g.mix(g.mul(g.smooth(0.0, 0.1, ed), 0.4), col, face)
    col = blot(g, col, 402, 4, (0.48, 0.53, 0.50), (0.22, 0.26, 0.26), 0.35)
    cr = fissure(g, 4, 4, 405, w=0.012, keep=0.5, warp=0.06)
    col = g.mix(g.mul(cr, 0.7), col, (0.15, 0.18, 0.18))
    alg = soft(g, g.noise(4, detail=2, seed=406), 0.64, 0.06)
    col = g.mix(g.mul(alg, 0.5), col, (0.30, 0.40, 0.26))
    sheen = g.mul(soft(g, g.noise(2, 7, detail=2, seed=407), 0.6, 0.06), soft(g, g.noise(5, seed=408), 0.5, 0.15))
    col = g.mix(g.mul(sheen, 0.4), col, (0.60, 0.67, 0.70))
    col = strokes(g, col, 409, 5, 40, (0.56, 0.62, 0.64), 0.25)
    col = strokes(g, col, 410, 30, 4, (0.22, 0.26, 0.26), 0.25, thr=0.66)
    return dict(color=col, height=g.sub(g.add(g.mul(big, 0.5), g.mul(g.smooth(0.0, 0.15, ed), 0.4)), g.mul(cr, 0.3)))


def water_swamp_mud(g):
    n = g.noise(3, detail=3, seed=411)
    col = L(g, n, [(0.3, (0.21, 0.20, 0.13)), (0.55, (0.28, 0.26, 0.17)), (0.78, (0.35, 0.33, 0.22))])
    col = blot(g, col, 412, 6, (0.38, 0.37, 0.25), (0.16, 0.15, 0.10), 0.3)
    col = strokes(g, col, 416, 5, 40, (0.40, 0.38, 0.26), 0.3)
    wn = g.noise(2, detail=3, seed=413)
    wet = soft(g, wn, 0.5, 0.02)
    rim = g.sub(soft(g, wn, 0.47, 0.03), wet)
    col = g.mix(g.mul(rim, 0.55), col, (0.13, 0.12, 0.08))
    pc = L(g, g.noise(2, 6, seed=414), [(0.3, (0.27, 0.32, 0.28)), (0.7, (0.42, 0.48, 0.44))])
    pc = strokes(g, pc, 417, 3, 36, (0.52, 0.58, 0.54), 0.35)
    scum = soft(g, g.noise(5, detail=3, seed=415), 0.6, 0.05)
    pc = g.mix(g.mul(scum, 0.6), pc, L(g, g.noise(14, seed=418), [(0.3, (0.32, 0.40, 0.18)), (0.7, (0.42, 0.50, 0.22))]))
    col = g.mix(g.mul(wet, 0.9), col, pc)
    return dict(color=col, height=g.sub(n, g.mul(wet, 0.4)))


def water_moss(g):
    big = g.noise(2, detail=3, seed=421)
    col = L(g, big, [(0.25, (0.19, 0.31, 0.20)), (0.5, (0.28, 0.42, 0.25)), (0.75, (0.38, 0.51, 0.30))])
    lump = g.noise(9, detail=2, seed=422)
    col = g.mix(g.mul(soft(g, lump, 0.56, 0.08), 0.4), col, (0.44, 0.57, 0.31))
    col = g.mix(g.mul(soft(g, g.sub(1, lump), 0.6, 0.06), 0.4), col, (0.13, 0.22, 0.14))
    col = blot(g, col, 424, 4, (0.46, 0.58, 0.32), (0.15, 0.25, 0.16), 0.3)
    col = strokes(g, col, 425, 30, 30, (0.52, 0.64, 0.36), 0.3, thr=0.63, gate=5)
    col = strokes(g, col, 426, 36, 36, (0.14, 0.24, 0.15), 0.25, thr=0.65, gate=5)
    return dict(color=col, height=g.add(g.mul(big, 0.4), g.mul(lump, 0.6)))


def _wash_lines(g, col, seed, n, light, dark, a=0.4, warp=0.9):
    ph = g.add(g.mul(g.v, n), g.mul(g.noise(3, 2, detail=2, seed=seed), warp))
    f = g.fract(ph)
    dl = g.mul(g.smooth(0.0, 0.02, f), g.sub(1, g.smooth(0.02, 0.10, f)))
    ll = g.mul(g.smooth(0.08, 0.12, f), g.sub(1, g.smooth(0.12, 0.3, f)))
    m = soft(g, g.noise(3, seed=seed + 1), 0.45, 0.12)
    col = g.mix(g.mul(g.mul(dl, m), a), col, dark)
    col = g.mix(g.mul(g.mul(ll, m), a * 0.7), col, light)
    return col, f


def water_beach_sand(g):
    big = g.noise(2, detail=3, seed=431)
    col = L(g, big, [(0.25, (0.75, 0.71, 0.61)), (0.5, (0.82, 0.78, 0.68)), (0.75, (0.88, 0.84, 0.75))])
    col = blot(g, col, 432, 5, (0.92, 0.89, 0.81), (0.66, 0.62, 0.53), 0.3)
    col, f = _wash_lines(g, col, 433, 5, (0.93, 0.91, 0.85), (0.66, 0.62, 0.54), 0.28)
    col = strokes(g, col, 435, 4, 40, (0.92, 0.89, 0.82), 0.3)
    wet = soft(g, g.noise(3, detail=2, seed=436), 0.66, 0.06)
    col = g.mix(g.mul(wet, 0.35), col, (0.60, 0.58, 0.52))
    col, sh = sparse_bits(g, col, 30, 437, 0.06, 0.965, (0.90, 0.86, 0.80), (0.97, 0.95, 0.92))
    return dict(color=col, height=g.add(g.mul(big, 0.7), g.mul(sh, 0.3)))


def water_black_sand(g):
    big = g.noise(2, detail=3, seed=441)
    col = L(g, big, [(0.25, (0.12, 0.12, 0.13)), (0.5, (0.17, 0.17, 0.18)), (0.75, (0.23, 0.23, 0.24))])
    col = blot(g, col, 442, 5, (0.27, 0.27, 0.29), (0.08, 0.08, 0.09), 0.35)
    col, f = _wash_lines(g, col, 443, 4, (0.32, 0.33, 0.35), (0.08, 0.08, 0.09), 0.35)
    sheen = g.mul(soft(g, g.noise(2, 7, detail=2, seed=445), 0.62, 0.06), soft(g, g.noise(4, seed=446), 0.5, 0.15))
    col = g.mix(g.mul(sheen, 0.4), col, (0.36, 0.40, 0.45))
    col = strokes(g, col, 447, 4, 40, (0.30, 0.30, 0.32), 0.3)
    col, gl = sparse_bits(g, col, 40, 448, 0.05, 0.97, (0.45, 0.46, 0.50), (0.62, 0.64, 0.68))
    return dict(color=col, height=g.add(g.mul(big, 0.7), g.mul(gl, 0.3)))


# ------------------------------------------------------------------ YAĞMUR (Ame: koyu ıslak gri)
def _puddle(g, col, seed, t, sky0, sky1, a=0.9):
    wn = g.noise(4, detail=3, seed=seed)
    wet = soft(g, wn, t, 0.012)
    rim = g.sub(soft(g, wn, t - 0.02, 0.02), wet)
    col = g.mix(g.mul(rim, 0.3), col, (0.16, 0.17, 0.18))
    sky = L(g, g.noise(2, 7, detail=2, seed=seed + 1), [(0.3, sky0), (0.7, sky1)])
    sky = strokes(g, sky, seed + 2, 3, 40, (0.70, 0.74, 0.78), 0.3)
    col = g.mix(g.mul(wet, a), col, sky)
    return col, wet


def rain_wet_concrete(g):
    u2, v2 = warp_uv(g, 0.006, 4, 501)
    fx, fy, e, r, iy, cc, ex, ey = g.cells(2, 2, 0.0, u=u2, v=v2, seed=502)
    big = g.noise(2, detail=3, seed=503)
    col = L(g, big, [(0.25, (0.28, 0.29, 0.31)), (0.5, (0.34, 0.35, 0.37)), (0.75, (0.40, 0.41, 0.43))])
    col = g.mix(0.25, col, L(g, r, [(0.0, (0.30, 0.31, 0.33)), (1.0, (0.39, 0.40, 0.42))]))
    col = blot(g, col, 504, 5, (0.45, 0.46, 0.48), (0.20, 0.21, 0.23), 0.35)
    col = strokes(g, col, 505, 40, 4, (0.24, 0.25, 0.27), 0.25)
    stain = soft(g, g.noise(3, detail=3, seed=509), 0.6, 0.08)
    col = g.mix(g.mul(stain, 0.4), col, (0.22, 0.23, 0.23))
    cr = fissure(g, 6, 6, 506, w=0.008, keep=0.58)
    col = g.mix(g.mul(cr, 0.6), col, (0.17, 0.18, 0.19))
    joint = g.smooth(0.0015, 0.004, e)
    col = g.mix(g.mul(g.sub(1, joint), 0.75), col, (0.16, 0.17, 0.18))
    col, wet = _puddle(g, col, 508, 0.6, (0.36, 0.40, 0.46), (0.54, 0.58, 0.64))
    hgt = g.sub(g.sub(g.add(g.mul(big, 0.3), g.mul(joint, 0.5)), g.mul(wet, 0.3)), g.mul(cr, 0.2))
    return dict(color=col, height=hgt)


def rain_rust_plate(g):
    fx, fy, e, r, iy, cc, ex, ey = g.cells(2, 4, 0.5, seed=511)
    big = g.noise(2, detail=3, seed=512)
    col = L(g, big, [(0.25, (0.27, 0.29, 0.31)), (0.5, (0.33, 0.35, 0.37)), (0.75, (0.39, 0.40, 0.42))])
    col = g.mix(0.3, col, L(g, r, [(0.0, (0.28, 0.30, 0.33)), (1.0, (0.40, 0.41, 0.43))]))
    col = strokes(g, col, 513, 40, 4, (0.24, 0.25, 0.27), 0.3)
    rn = g.noise(3, detail=3, seed=514)
    rust = g.mx(soft(g, rn, 0.55, 0.06), g.mul(g.sub(1, g.smooth(0.0, 0.03, e)), soft(g, g.noise(6, seed=515), 0.4, 0.1)))
    rc = L(g, g.noise(14, detail=2, seed=516), [(0.25, (0.38, 0.20, 0.11)), (0.55, (0.55, 0.30, 0.15)), (0.85, (0.68, 0.42, 0.20))])
    rc = strokes(g, rc, 517, 40, 3, (0.30, 0.16, 0.09), 0.4)
    col = g.mix(g.mul(rust, 0.85), col, rc)
    drip = g.mul(soft(g, g.noise(36, 2, detail=1, seed=518), 0.66, 0.03), soft(g, g.noise(3, seed=519), 0.5, 0.15))
    col = g.mix(g.mul(drip, 0.4), col, (0.48, 0.26, 0.13))
    # dikiş: koyu çizgi + iç kenar ışığı
    inner = g.mul(g.smooth(0.003, 0.005, e), g.sub(1, g.smooth(0.006, 0.010, e)))
    col = g.mix(g.mul(inner, 0.35), col, (0.55, 0.56, 0.58))
    col = g.mix(g.sub(1, g.smooth(0.0015, 0.003, e)), col, (0.10, 0.10, 0.11))
    # perçin: plaka üst ve alt kenarında sıra
    rx = g.mul(g.sub(g.fract(g.mul(fx, 8)), 0.5), 0.0625)
    ry = g.mul(g.sub(g.mn(fy, g.sub(1, fy)), 0.12), 0.25)
    d = g.m('SQRT', g.add(g.mul(rx, rx), g.mul(ry, ry)))
    riv = g.sub(1, g.smooth(0.0055, 0.0075, d))
    rsh = g.sub(1, g.smooth(0.006, 0.011, d))
    col = g.mix(g.mul(rsh, 0.4), col, (0.12, 0.12, 0.13))
    rivc = L(g, g.mul(d, 140), [(0.0, (0.58, 0.58, 0.60)), (1.0, (0.36, 0.37, 0.39))])
    col = g.mix(riv, col, rivc)
    hgt = g.add(g.add(g.mul(g.smooth(0.0, 0.004, e), 0.5), g.mul(riv, 0.4)), g.mul(rust, 0.1))
    return dict(color=col, height=hgt)


def rain_grate(g):
    fx = g.fract(g.mul(g.u, 24))
    fyb = g.fract(g.mul(g.v, 6))
    bar = g.sub(1, g.smooth(0.24, 0.30, g.m('ABSOLUTE', g.sub(fx, 0.5))))      # 1 = çubuk dışı
    bar = g.sub(1, bar)
    cross = g.sub(1, g.smooth(0.03, 0.05, g.m('ABSOLUTE', g.sub(fyb, 0.5))))
    _, _, e, r, _, _, _, _ = g.cells(2, 2, 0.0, seed=521)
    frame = g.sub(1, g.smooth(0.014, 0.018, e))
    metal = g.clamp01(g.add(g.add(g.sub(1, bar), cross), frame))   # 1 = metal
    hole = g.sub(1, metal)
    under = L(g, g.noise(4, 12, detail=2, seed=522), [(0.3, (0.05, 0.06, 0.07)), (0.75, (0.14, 0.16, 0.18))])
    mc = L(g, g.noise(3, detail=3, seed=523), [(0.25, (0.24, 0.25, 0.27)), (0.6, (0.31, 0.32, 0.34)), (0.85, (0.37, 0.38, 0.40))])
    rust = soft(g, g.noise(4, detail=3, seed=524), 0.6, 0.06)
    mc = g.mix(g.mul(rust, 0.8), mc, L(g, g.noise(16, seed=525), [(0.3, (0.40, 0.22, 0.12)), (0.7, (0.56, 0.32, 0.16))]))
    edge = g.mul(g.smooth(0.10, 0.24, g.m('ABSOLUTE', g.sub(fx, 0.5))), g.sub(1, g.smooth(0.24, 0.28, g.m('ABSOLUTE', g.sub(fx, 0.5)))))
    mc = g.mix(g.mul(g.mul(edge, g.sub(1, frame)), 0.35), mc, (0.50, 0.52, 0.55))
    col = g.mix(hole, mc, under)
    col, wet = _puddle(g, col, 526, 0.6, (0.32, 0.36, 0.42), (0.50, 0.54, 0.60), a=0.55)
    hgt = g.sub(g.mul(metal, 0.8), g.mul(wet, 0.1))
    return dict(color=col, height=hgt)


# ------------------------------------------------------------------ ÇİMEN (Kusa: sarımsı yeşil)
def grass_tall_base(g):
    n = g.noise(2, detail=3, seed=601)
    col = L(g, n, [(0.3, (0.48, 0.54, 0.21)), (0.6, (0.60, 0.65, 0.27)), (0.8, (0.71, 0.72, 0.34))])
    col = blot(g, col, 602, 4, (0.76, 0.76, 0.38), (0.36, 0.44, 0.16), 0.35)
    du, dv = diag(g)
    lay = soft(g, g.noise(2, detail=2, seed=603), 0.5, 0.12)
    a1 = g.mul(soft(g, g.noise(6, 40, detail=1, seed=604), 0.6, 0.02), g.sub(1, lay))
    a2 = g.mul(soft(g, g.noise(6, 40, detail=1, seed=605, u=du, v=dv), 0.6, 0.02), lay)
    col = g.mix(g.mul(g.add(a1, a2), 0.5), col, (0.80, 0.79, 0.42))
    b1 = g.mul(soft(g, g.noise(6, 40, detail=1, seed=606), 0.64, 0.02), g.sub(1, lay))
    b2 = g.mul(soft(g, g.noise(6, 40, detail=1, seed=607, u=du, v=dv), 0.64, 0.02), lay)
    col = g.mix(g.mul(g.add(b1, b2), 0.4), col, (0.33, 0.41, 0.14))
    return dict(color=col, height=g.add(g.mul(n, 0.6), g.mul(g.add(a1, a2), 0.3)))


def grass_dry(g):
    n = g.noise(2, detail=3, seed=611)
    col = L(g, n, [(0.3, (0.62, 0.54, 0.32)), (0.6, (0.71, 0.63, 0.39)), (0.8, (0.79, 0.71, 0.46))])
    col = blot(g, col, 612, 5, (0.85, 0.77, 0.53), (0.50, 0.42, 0.25), 0.35)
    gr = soft(g, g.noise(3, detail=2, seed=613), 0.64, 0.06)
    col = g.mix(g.mul(gr, 0.4), col, (0.52, 0.55, 0.30))
    dirt = soft(g, g.noise(4, detail=3, seed=614), 0.68, 0.04)
    col = g.mix(g.mul(dirt, 0.6), col, L(g, g.noise(12, seed=615), [(0.3, (0.48, 0.38, 0.26)), (0.7, (0.56, 0.45, 0.31))]))
    col = strokes(g, col, 616, 12, 50, (0.88, 0.80, 0.56), 0.4)
    col = strokes(g, col, 617, 50, 12, (0.46, 0.38, 0.22), 0.35, thr=0.66)
    du, dv = diag(g)
    col = strokes(g, col, 618, 12, 50, (0.84, 0.76, 0.52), 0.3, thr=0.66, u=du, v=dv)
    return dict(color=col, height=g.sub(n, g.mul(dirt, 0.3)))


def grass_fern_floor(g):
    """yarık dibi eğrelti zemini: koyu nemli toprak; kümeler halinde eğrelti yaprağı (orta damar + açılı yaprakçık)."""
    n = g.noise(3, detail=3, seed=621)
    col = L(g, n, [(0.3, (0.17, 0.18, 0.11)), (0.55, (0.23, 0.25, 0.14)), (0.78, (0.29, 0.31, 0.17))])
    col = blot(g, col, 622, 6, (0.32, 0.36, 0.19), (0.12, 0.13, 0.08), 0.3)
    col = strokes(g, col, 632, 6, 40, (0.36, 0.30, 0.18), 0.3)
    cl = g.noise(3, detail=2, seed=624)
    cluster = soft(g, cl, 0.46, 0.08)
    col = g.mix(g.mul(cluster, 0.3), col, (0.18, 0.26, 0.11))
    h = g.mul(n, 0.3)
    for k, (C, off) in enumerate([(4, (0.0, 0.0)), (5, (0.37, 0.21)), (6, (0.64, 0.55)), (5, (0.81, 0.33)), (7, (0.2, 0.7))]):
        xr, yr, r, r2, r3 = cell_local(g, C, off, 640 + k)
        Lr = g.mad(r2, 0.06, 0.40)
        t = g.m('DIVIDE', yr, Lr)
        w = g.mul(g.clamp01(g.sub(1, g.mul(t, t))), g.mad(r3, 0.03, 0.10))
        ax = g.m('ABSOLUTE', xr)
        inside = g.lt(ax, w)
        pin = g.fract(g.sub(g.mul(yr, 30), g.mul(ax, 18)))
        leafl = g.mul(g.smooth(0.0, 0.1, pin), g.sub(1, g.smooth(0.5, 0.68, pin)))
        rach = g.mul(g.sub(1, g.smooth(0.004, 0.009, ax)), g.lt(g.m('ABSOLUTE', t), 1.05))
        on = g.mul(g.mul(cluster, g.gt(r3, 0.25)), soft(g, g.noise(6, seed=650 + k), 0.38, 0.1))
        fr = g.mul(g.clamp01(g.add(g.mul(inside, leafl), rach)), on)
        sh = g.mul(g.mul(inside, on), 0.45)
        col = g.mix(g.mul(sh, 0.45), col, (0.08, 0.10, 0.05))
        fc = L(g, r2, [(0.0, (0.28, 0.44, 0.15)), (1.0, (0.42, 0.58, 0.20))])
        fc = g.mix(g.mul(g.smooth(-0.02, 0.02, xr), 0.3), fc, (0.56, 0.70, 0.28))
        fc = g.mix(g.mul(g.smooth(0.4, 1.0, g.m('ABSOLUTE', t)), 0.35), fc, (0.20, 0.32, 0.12))
        col = g.mix(fr, col, fc)
        h = g.mx(h, g.mul(fr, 0.5 + k * 0.1))
    return dict(color=col, height=h)


# ------------------------------------------------------------------ ŞELALE / SICAK SU
def falls_wet_moss_rock(g):
    big = g.noise(2, detail=3, seed=701)
    col = L(g, big, [(0.25, (0.24, 0.26, 0.26)), (0.5, (0.32, 0.34, 0.34)), (0.75, (0.40, 0.42, 0.41))])
    u2, v2 = warp_uv(g, 0.08, 3, 703)
    f1, ed, idd = g.pvor(3, 4, jit=0.85, seed=704, u=u2, v=v2)
    face = L(g, idd, [(0.0, (0.25, 0.27, 0.27)), (1.0, (0.42, 0.44, 0.43))])
    col = g.mix(g.mul(g.smooth(0.0, 0.1, ed), 0.4), col, face)
    col = blot(g, col, 702, 4, (0.46, 0.48, 0.47), (0.17, 0.19, 0.19), 0.35)
    cr = fissure(g, 4, 5, 705, w=0.012, keep=0.5, warp=0.06)
    col = g.mix(g.mul(cr, 0.7), col, (0.12, 0.14, 0.14))
    mm = g.noise(5, detail=3, seed=706)
    moss = g.clamp01(g.add(g.mul(soft(g, mm, 0.54, 0.03), soft(g, g.noise(6, detail=2, seed=715), 0.42, 0.08)),
                           g.mul(cr, soft(g, g.noise(5, seed=707), 0.45, 0.1))))
    mc = L(g, g.noise(8, detail=2, seed=708), [(0.3, (0.27, 0.41, 0.20)), (0.7, (0.37, 0.52, 0.24))])
    mc = strokes(g, mc, 709, 40, 40, (0.46, 0.60, 0.29), 0.4, thr=0.62, gate=6)
    mc = strokes(g, mc, 714, 40, 40, (0.20, 0.32, 0.16), 0.3, thr=0.64, gate=6)
    col = g.mix(moss, col, mc)
    st = g.mul(soft(g, g.noise(32, 2, detail=1, seed=710), 0.64, 0.02), soft(g, g.noise(3, seed=711), 0.5, 0.12))
    col = g.mix(g.mul(st, 0.3), col, (0.62, 0.70, 0.74))
    dk = g.mul(soft(g, g.noise(28, 2, detail=1, seed=712), 0.66, 0.03), soft(g, g.noise(3, seed=713), 0.5, 0.12))
    col = g.mix(g.mul(dk, 0.35), col, (0.12, 0.15, 0.14))
    return dict(color=col, height=g.add(g.mul(big, 0.4), g.add(g.mul(g.smooth(0.0, 0.2, ed), 0.4), g.mul(moss, 0.2))))


def hot_travertine(g):
    """kaplıca traverteni: yukarıdan bakınca üst üste dizilmiş kıvrık set kenarları, her setin önünde sığ turkuaz havuz."""
    sc = g.add(g.mul(g.noise(8, 2, detail=2, seed=726), 0.3), g.mul(g.noise(2, detail=2, seed=721), 2.4))
    s = g.add(g.mul(g.v, 4), sc)
    t = g.fract(s)
    big = g.noise(3, detail=2, seed=722)
    col = L(g, big, [(0.25, (0.87, 0.82, 0.69)), (0.5, (0.91, 0.87, 0.75)), (0.75, (0.95, 0.92, 0.82))])
    col = blot(g, col, 723, 5, (0.98, 0.96, 0.88), (0.82, 0.74, 0.58), 0.3)
    pm = soft(g, g.noise(3, seed=724), 0.42, 0.12)
    pool = g.mul(pm, g.mul(g.smooth(0.10, 0.22, t), g.sub(1, g.smooth(0.62, 0.8, t))))
    pc = L(g, t, [(0.15, (0.58, 0.78, 0.78)), (0.7, (0.74, 0.87, 0.84))])
    pc = strokes(g, pc, 727, 3, 30, (0.86, 0.94, 0.92), 0.35)
    col = g.mix(g.mul(pool, 0.75), col, pc)
    face = g.mul(g.smooth(0.80, 0.93, t), g.sub(1, g.smooth(0.97, 1.0, t)))
    col = g.mix(g.mul(face, 0.5), col, (0.82, 0.68, 0.46))
    drip = g.mul(face, soft(g, g.noise(40, 3, detail=1, seed=728), 0.6, 0.04))
    col = g.mix(g.mul(drip, 0.4), col, (0.72, 0.56, 0.36))
    rim = g.mul(g.smooth(0.0, 0.015, t), g.sub(1, g.smooth(0.03, 0.09, t)))
    col = g.mix(g.mul(rim, 0.9), col, (0.99, 0.98, 0.94))
    col = strokes(g, col, 725, 4, 34, (0.84, 0.72, 0.50), 0.15, thr=0.67)
    hgt = g.add(g.mul(g.sub(1, t), 0.5), g.mul(rim, 0.2))
    return dict(color=col, height=hgt)


def hot_sulphur(g):
    big = g.noise(2, detail=3, seed=731)
    col = L(g, big, [(0.25, (0.62, 0.60, 0.55)), (0.5, (0.71, 0.69, 0.63)), (0.75, (0.78, 0.76, 0.70))])
    col = blot(g, col, 732, 5, (0.84, 0.82, 0.77), (0.50, 0.48, 0.44), 0.3)
    col = strokes(g, col, 739, 4, 36, (0.84, 0.82, 0.78), 0.25)
    sn = g.noise(3, detail=3, seed=733)
    crust = soft(g, sn, 0.52, 0.05)
    edge = g.sub(soft(g, sn, 0.48, 0.05), crust)
    col = g.mix(g.mul(g.clamp01(edge), 0.55), col, (0.80, 0.54, 0.24))
    yc = L(g, g.noise(10, detail=2, seed=734), [(0.25, (0.84, 0.70, 0.24)), (0.55, (0.92, 0.81, 0.34)), (0.85, (0.96, 0.90, 0.52))])
    yc = strokes(g, yc, 735, 30, 30, (0.98, 0.94, 0.66), 0.35, thr=0.64, gate=6)
    yc = strokes(g, yc, 740, 30, 30, (0.78, 0.60, 0.20), 0.25, thr=0.66, gate=6)
    col = g.mix(g.mul(crust, 0.9), col, yc)
    wh = soft(g, g.noise(4, detail=2, seed=736), 0.68, 0.05)
    col = g.mix(g.mul(wh, 0.6), col, (0.95, 0.94, 0.89))
    cr = fissure(g, 6, 6, 737, w=0.012, keep=0.56)
    col = g.mix(g.mul(cr, 0.65), col, (0.36, 0.30, 0.22))
    return dict(color=col, height=g.sub(g.add(g.mul(big, 0.5), g.mul(crust, 0.4)), g.mul(cr, 0.3)))


def hot_momiji(g):
    """kızıl akçaağaç yaprak örtüsü: sivri beş-yedi loblu yaprak + sap, rastgele yön / boy / renk, altı kat üst üste."""
    n = g.noise(3, detail=3, seed=741)
    col = L(g, n, [(0.3, (0.24, 0.16, 0.10)), (0.6, (0.32, 0.21, 0.13))])
    under = L(g, g.noise(7, detail=2, seed=745), [(0.3, (0.42, 0.14, 0.08)), (0.5, (0.52, 0.24, 0.10)), (0.7, (0.50, 0.36, 0.14))])
    col = g.mix(g.mul(soft(g, g.noise(5, detail=2, seed=746), 0.45, 0.12), 0.7), col, under)
    h = g.mul(n, 0.2)
    pal = [(0.0, (0.66, 0.15, 0.09)), (0.25, (0.78, 0.23, 0.10)), (0.45, (0.86, 0.36, 0.12)),
           (0.62, (0.90, 0.52, 0.16)), (0.78, (0.86, 0.66, 0.24)), (1.0, (0.55, 0.26, 0.12))]
    layers = [(4, (0.0, 0.0)), (6, (0.31, 0.17)), (6, (0.57, 0.71)), (8, (0.13, 0.43)), (8, (0.79, 0.91)), (10, (0.45, 0.06)),
              (10, (0.66, 0.58))]
    for k, (C, off) in enumerate(layers):
        xr, yr, r, r2, r3 = cell_local(g, C, off, 750 + k)
        jx = g.mul(g.sub(r2, 0.5), 0.22); jy = g.mul(g.sub(g.fract(g.mul(r, 7.13)), 0.5), 0.3)
        xr = g.sub(xr, jx); yr = g.sub(yr, jy)
        rho = g.m('SQRT', g.add(g.mul(xr, xr), g.mul(yr, yr)))
        th = g.m('ARCTAN2', yr, xr)
        c = g.m('ABSOLUTE', g.m('COSINE', g.mul(th, 2.5)))
        lob = g.m('POWER', c, 0.7)
        size = g.mad(r2, 0.06, 0.24)
        R = g.mul(size, g.mad(lob, 0.6, 0.4))
        R = g.mul(R, g.mad(g.smooth(0.85, 1.0, c), 0.12, 1.0))
        keep = g.gt(r3, 0.0 if k < 4 else 0.25)
        dd = g.sub(R, rho)
        stem = g.mul(g.mul(g.sub(1, g.smooth(0.006, 0.011, g.m('ABSOLUTE', yr))), g.lt(xr, 0.0)), g.gt(xr, g.mul(size, -1.05)))
        leaf = g.mul(g.clamp01(g.add(g.smooth(-0.004, 0.01, dd), stem)), keep)
        ring = g.mul(g.sub(g.smooth(-0.045, 0.0, dd), leaf), keep)
        col = g.mix(g.mul(g.clamp01(ring), 0.4), col, (0.16, 0.08, 0.05))
        lc = L(g, r3, pal)
        sn = g.m('SINE', g.mul(th, 2.5))
        vein = g.mul(g.sub(1, g.smooth(0.0, 0.12, g.m('ABSOLUTE', sn))), g.smooth(0.02, 0.05, rho))
        lc = g.mix(g.mul(vein, 0.3), lc, (0.98, 0.76, 0.40))
        lc = g.mix(g.mul(g.smooth(-0.05, 0.05, sn), 0.15), lc, (0.40, 0.10, 0.06))
        lc = g.mix(g.mul(g.sub(1, g.smooth(0.0, 0.04, dd)), 0.2), lc, (0.45, 0.12, 0.07))
        lc = g.mix(g.mul(stem, 0.7), lc, (0.42, 0.20, 0.10))
        col = g.mix(leaf, col, lc)
        h = g.mx(h, g.mul(leaf, 0.3 + k * 0.12))
    col = blot(g, col, 790, 3, (0.95, 0.62, 0.30), (0.30, 0.10, 0.06), 0.18)
    return dict(color=col, height=h)


# ------------------------------------------------------------------ DON (beyaz-mavi)
def frost_snow(g):
    big = g.noise(2, detail=3, seed=801)
    col = L(g, big, [(0.25, (0.84, 0.88, 0.95)), (0.5, (0.91, 0.94, 0.98)), (0.75, (0.97, 0.98, 1.0))])
    dn = g.noise(2, detail=2, seed=802)
    drift = soft(g, dn, 0.6, 0.1)
    col = g.mix(g.mul(drift, 0.45), col, (0.72, 0.80, 0.92))
    col = blot(g, col, 803, 5, (1.0, 1.0, 1.0), (0.78, 0.84, 0.94), 0.3)
    ph = g.add(g.mul(g.v, 12), g.mul(g.noise(2, detail=2, seed=804), 2.5))
    sw = g.mul(g.add(g.m('SINE', g.mul(ph, 6.2831853)), 1), 0.5)
    sm = soft(g, g.noise(3, seed=805), 0.5, 0.15)
    col = g.mix(g.mul(g.mul(g.smooth(0.6, 1.0, sw), sm), 0.2), col, (0.76, 0.83, 0.94))
    col = strokes(g, col, 806, 4, 36, (1.0, 1.0, 1.0), 0.4)
    col = strokes(g, col, 807, 5, 40, (0.78, 0.85, 0.95), 0.25, thr=0.66)
    return dict(color=col, height=g.sub(g.mul(big, 0.7), g.mul(drift, 0.3)))


def frost_snow_packed(g):
    big = g.noise(2, detail=3, seed=811)
    col = L(g, big, [(0.25, (0.78, 0.82, 0.89)), (0.5, (0.85, 0.88, 0.93)), (0.75, (0.91, 0.93, 0.97))])
    col = blot(g, col, 812, 5, (0.95, 0.96, 0.99), (0.70, 0.76, 0.86), 0.3)
    col = strokes(g, col, 813, 5, 40, (0.95, 0.96, 0.99), 0.3)
    col = strokes(g, col, 814, 40, 5, (0.72, 0.78, 0.88), 0.25, thr=0.66)
    # kızak izi: v boyunca iki ray
    uc = g.add(0.28, g.mul(g.sub(g.noise(1, 2, detail=1, seed=815, u=0.0), 0.5), 0.08))
    trod = g.sub(1, g.smooth(0.03, 0.045, g.m('ABSOLUTE', g.sub(g.u, g.add(uc, 0.035)))))
    col = g.mix(g.mul(trod, 0.25), col, (0.76, 0.81, 0.89))
    grooves = None
    for off in (0.0, 0.07):
        dd = g.m('ABSOLUTE', g.sub(g.u, g.add(uc, off)))
        gr = g.sub(1, g.smooth(0.003, 0.007, dd))
        lip = g.mul(g.smooth(0.006, 0.009, dd), g.sub(1, g.smooth(0.009, 0.014, dd)))
        col = g.mix(g.mul(lip, 0.5), col, (0.97, 0.98, 1.0))
        col = g.mix(g.mul(gr, 0.75), col, (0.58, 0.67, 0.80))
        grooves = gr if grooves is None else g.add(grooves, gr)
    # ayak izi sırası
    uc2 = g.add(0.72, g.mul(g.sub(g.noise(1, 2, detail=1, seed=816, u=0.0), 0.5), 0.1))
    N = 7
    vv = g.mul(g.v, N)
    side = g.sub(g.mul(g.fmod(g.floor(vv), 2), 2), 1)
    py = g.sub(g.fract(vv), 0.5)
    px = g.sub(g.sub(g.u, uc2), g.mul(side, 0.02))
    pxs = g.m('DIVIDE', px, 0.012)
    pys = g.m('DIVIDE', py, 0.25)
    d = g.m('SQRT', g.add(g.mul(pxs, pxs), g.mul(pys, pys)))
    fp = g.sub(1, g.smooth(0.85, 1.0, d))
    fsh = g.mul(fp, g.smooth(-0.3, 0.4, py))
    col = g.mix(g.mul(g.sub(1, g.smooth(1.0, 1.3, d)), 0.35), col, (0.96, 0.97, 1.0))
    col = g.mix(g.mul(fp, 0.45), col, (0.72, 0.79, 0.89))
    col = g.mix(g.mul(fsh, 0.35), col, (0.56, 0.65, 0.80))
    hgt = g.sub(g.sub(g.mul(big, 0.5), g.mul(grooves, 0.3)), g.mul(fp, 0.4))
    return dict(color=col, height=hgt)


def frost_ice(g):
    big = g.noise(2, detail=3, seed=821)
    col = L(g, big, [(0.25, (0.48, 0.66, 0.80)), (0.5, (0.60, 0.76, 0.88)), (0.75, (0.72, 0.85, 0.93))])
    col = blot(g, col, 822, 4, (0.80, 0.90, 0.96), (0.34, 0.50, 0.67), 0.35)
    cloud = soft(g, g.noise(4, detail=3, seed=823), 0.62, 0.08)
    col = g.mix(g.mul(cloud, 0.45), col, (0.86, 0.92, 0.97))
    du, dv = diag(g)
    col = strokes(g, col, 824, 4, 30, (0.90, 0.96, 1.0), 0.4, u=du, v=dv)
    col = strokes(g, col, 825, 5, 36, (0.40, 0.56, 0.72), 0.25, thr=0.66, u=du, v=dv)
    cr1 = fissure(g, 4, 4, 826, w=0.008, keep=0.45, warp=0.06)
    cr2 = fissure(g, 9, 9, 827, w=0.006, keep=0.58, warp=0.03)
    col = g.mix(g.mul(cr1, 0.8), col, (0.93, 0.97, 1.0))
    col = g.mix(g.mul(cr2, 0.6), col, (0.88, 0.94, 0.99))
    snow = soft(g, g.noise(6, detail=3, seed=829), 0.67, 0.03)
    col = g.mix(g.mul(snow, 0.85), col, (0.93, 0.95, 0.98))
    return dict(color=col, height=g.add(g.mul(big, 0.3), g.mul(snow, 0.5)))


def frost_tundra(g):
    n = g.noise(2, detail=3, seed=831)
    col = L(g, n, [(0.3, (0.43, 0.37, 0.26)), (0.6, (0.51, 0.44, 0.30)), (0.8, (0.59, 0.51, 0.35))])
    col = blot(g, col, 832, 5, (0.64, 0.56, 0.40), (0.32, 0.27, 0.19), 0.35)
    ol = soft(g, g.noise(3, detail=2, seed=833), 0.6, 0.07)
    col = g.mix(g.mul(ol, 0.4), col, (0.42, 0.43, 0.29))
    col = strokes(g, col, 834, 12, 50, (0.68, 0.60, 0.44), 0.35)
    col = strokes(g, col, 835, 50, 12, (0.30, 0.25, 0.17), 0.3, thr=0.66)
    h = g.mul(n, 0.4)
    for k, (sc, p) in enumerate([(12, 0.88), (7, 0.9)]):
        u2, v2 = warp_uv(g, 0.4 / sc, sc * 1.5, 836 + k * 3)
        f1, ed, idd = g.pvor(sc, jit=0.85, seed=837 + k * 3, u=u2, v=v2)
        gate = g.mul(g.gt(idd, p), soft(g, g.noise(sc * 2, detail=2, seed=850 + k), 0.4, 0.06))
        st = g.mul(g.mul(g.smooth(0.15, 0.19, ed), g.lt(f1, 0.5)), gate)
        sc_ = L(g, idd, [(p, (0.50, 0.49, 0.46)), (1.0, (0.60, 0.59, 0.55))])
        sc_ = strokes(g, sc_, 840 + k, 30, 30, (0.70, 0.69, 0.65), 0.4, thr=0.6, gate=6)
        sc_ = g.mix(g.mul(g.sub(1, g.smooth(0.17, 0.3, ed)), 0.25), sc_, (0.38, 0.37, 0.34))
        sc_ = g.mix(g.mul(soft(g, g.noise(sc * 3, seed=845 + k), 0.64, 0.04), 0.45), sc_, (0.62, 0.62, 0.44))
        shd = g.mul(g.mul(g.smooth(0.10, 0.15, ed), g.lt(f1, 0.55)), gate)
        col = g.mix(g.mul(g.clamp01(g.sub(shd, st)), 0.3), col, (0.26, 0.22, 0.16))
        col = g.mix(st, col, sc_)
        h = g.mx(h, g.mul(st, 0.8))
    sn = g.noise(3, detail=3, seed=837)
    snow = soft(g, sn, 0.71, 0.02)
    srim = g.sub(soft(g, sn, 0.69, 0.02), snow)
    col = g.mix(g.mul(srim, 0.4), col, (0.62, 0.68, 0.78))
    col = g.mix(snow, col, L(g, g.noise(8, seed=838), [(0.3, (0.86, 0.90, 0.96)), (0.7, (0.95, 0.97, 1.0))]))
    return dict(color=col, height=g.add(h, g.mul(snow, 0.3)))


# ------------------------------------------------------------------ ORTAK
def common_road_edge(g):
    """yol şeridi (u yönünde akar): ortada toprak yol, v kenarlarında çimen; kenar çimen tutamlarıyla yırtık."""
    d = g.m('ABSOLUTE', g.sub(g.v, 0.5))
    edge = g.add(g.add(0.22, g.mul(g.sub(g.noise(3, detail=3, seed=901), 0.5), 0.14)),
                 g.mul(g.sub(g.noise(16, seed=902), 0.5), 0.04))
    tuft = g.mul(soft(g, g.noise(40, 6, detail=1, seed=903), 0.6, 0.02), 0.035)
    dirt = g.sub(1, g.smooth(0.0, 0.016, g.sub(g.add(d, tuft), g.sub(edge, 0.008))))
    # toprak
    nd = g.noise(3, detail=3, seed=904)
    dc = L(g, nd, [(0.3, (0.52, 0.41, 0.28)), (0.55, (0.61, 0.49, 0.34)), (0.75, (0.68, 0.56, 0.40))])
    rut = brush(g, 3, 24, 905)
    dc = g.mix(g.mul(soft(g, rut, 0.63, 0.02), 0.4), dc, (0.45, 0.35, 0.23))
    dc = g.mix(g.mul(soft(g, g.sub(1, rut), 0.66, 0.02), 0.3), dc, (0.74, 0.63, 0.47))
    dc, peb = sparse_bits(g, dc, 26, 906, 0.12, 0.93, (0.62, 0.58, 0.52), (0.74, 0.70, 0.64))
    near = g.sub(1, g.smooth(0.0, 0.05, g.sub(edge, d)))
    dc = g.mix(g.mul(near, 0.35), dc, (0.40, 0.31, 0.20))
    # çimen
    big = g.noise(2, detail=3, rough=0.55, seed=907)
    gc = L(g, big, [(0.25, (0.22, 0.38, 0.13)), (0.48, (0.33, 0.52, 0.18)), (0.70, (0.45, 0.63, 0.23))])
    gc = blot(g, gc, 908, 6, (0.50, 0.68, 0.26), (0.20, 0.33, 0.12), 0.45, t=0.58)
    gc = strokes(g, gc, 909, 10, 48, (0.56, 0.74, 0.30), 0.35)
    gc = strokes(g, gc, 910, 48, 10, (0.18, 0.30, 0.11), 0.3, thr=0.66)
    worn = soft(g, g.noise(5, detail=2, seed=911), 0.62, 0.06)
    gc = g.mix(g.mul(g.mul(worn, g.sub(1, g.smooth(0.0, 0.12, g.sub(d, edge)))), 0.6), gc, (0.50, 0.46, 0.28))
    col = g.mix(dirt, gc, dc)
    return dict(color=col, height=g.add(g.mul(g.sub(1, dirt), 0.5), g.add(g.mul(nd, 0.3), g.mul(peb, 0.3))))


def common_shore_wet(g):
    big = g.noise(2, detail=3, seed=921)
    col = L(g, big, [(0.25, (0.48, 0.44, 0.36)), (0.5, (0.56, 0.52, 0.43)), (0.75, (0.63, 0.59, 0.49))])
    col = blot(g, col, 922, 5, (0.68, 0.64, 0.55), (0.40, 0.37, 0.30), 0.3)
    film = soft(g, g.noise(2, 6, detail=2, seed=923), 0.56, 0.08)
    sky = L(g, g.noise(2, 8, seed=924), [(0.3, (0.56, 0.60, 0.62)), (0.7, (0.70, 0.74, 0.76))])
    sky = strokes(g, sky, 931, 3, 40, (0.80, 0.83, 0.84), 0.35)
    col = g.mix(g.mul(film, 0.5), col, sky)
    col, f = _wash_lines(g, col, 925, 3, (0.72, 0.70, 0.64), (0.42, 0.39, 0.32), 0.25, warp=1.2)
    fw = g.mad(g.noise(6, 2, seed=932), 0.06, 0.0)
    foam = g.mul(g.smooth(0.08, 0.10, f), g.sub(1, g.smooth(0.11, 0.15, g.sub(f, fw))))
    lace = soft(g, g.noise(14, 5, detail=3, rough=0.6, seed=927), 0.42, 0.08)
    foam = g.mul(g.mul(foam, lace), soft(g, g.noise(3, 2, detail=2, seed=933), 0.55, 0.1))
    col = g.mix(g.mul(foam, 0.45), col, (0.88, 0.89, 0.88))
    col = strokes(g, col, 930, 4, 40, (0.70, 0.70, 0.66), 0.22)
    return dict(color=col, height=g.sub(g.mul(big, 0.6), g.mul(film, 0.2)))


TEX = {k: v for k, v in list(globals().items())
       if callable(v) and k.split("_")[0] in ("wind", "earth", "lightning", "water", "rain", "grass", "falls", "hot",
                                             "frost", "common") and not k.startswith("_")}


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    T.setup_cycles(1)
    for k, fn in TEX.items():
        if args and not any(k == a or (a.endswith("_") and k.startswith(a)) for a in args):
            continue
        TG.bake_tex(k, fn)
