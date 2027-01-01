"""CW03 U merdiven — PARAMETRİK (kat yüksekliği H, kuyu eni W, kuyu derinliği D).
Kural (CLAUDE-CW03.md + merdiven.csv): kol 1,45, basış 0,28, ara sahanlık >= 1,25, rıht sayısı n = ceil(H / 0,16),
rıht = H / n (tam), tek sayıda fazla rıht ilk kola. İlk kol +d (Blender +Y), sahanlıkta dönüş, ikinci kol -d.
Kuyu derinliği = (ilk kol rıht - 1) x 0,28 + sahanlık (H=3,15 -> 20 rıht, 10+10, 2,52 + 1,25 = 3,77 = merdiven.csv).
Pivot: kuyu tabanının ortası. İlk kol sağda (+X), ikinci kol solda (-X); ikinci kol üst kata y=-D/2 kenarında çıkar.
Kollar arası orta duvar (spine) = ikinci kolun 1,05 korkuluğu, ilk kolda 0,9 tutamak borusu; üst katta ilk kolun
üstündeki kuyu kenarı (y=-D/2) 1,05 korkuluk ("upper_guard": bina döşemesi varsa kenar kirişiyle birlikte silinebilir).
Fizik: görünür basamak burun çizgisine paralel sürekli rampa (-colonly), sahanlık / üst şerit düz kutu.
  blender -b --python f_stair.py -- [H] [W] [D]
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _furn_kit as F
import asset_kit as K
import _prop_anim as A

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def build_stair(H=3.15, W=3.2, D=None, name="f_stair", run=1.45, T=0.28, landing_min=1.25, rmax=0.16, render=True):
    n = int(math.ceil(H / rmax - 1e-9))
    R = H / n
    r1 = (n + 1) // 2          # tek sayıda fazla ilk kola
    r2 = n - r1
    run1 = (r1 - 1) * T
    if D is None:
        D = run1 + landing_min
    land = D - run1
    assert land >= landing_min - 1e-6, "kuyu derinliği sahanlığa yetmiyor"
    assert W >= 2 * run, "kuyu eni iki kola yetmiyor"
    K.reset()
    r = K.root(name)
    m = F.M()
    y0 = -D / 2
    yL = y0 + run1                      # sahanlık başlangıcı
    xa0, xa1 = W / 2 - run, W / 2       # ilk kol (+X)
    xb0, xb1 = -W / 2, -W / 2 + run     # ikinci kol (-X)
    g0, g1 = xb1, xa0                   # orta duvar
    # --- ilk kol: testere profilli dolu kütle (YZ), basamak üst kalası, rıht yüzü
    prof = [(y0, 0.0)]
    for i in range(1, r1):
        ys = y0 + (i - 1) * T
        prof += [(ys, i * R), (ys + T, i * R)]
    prof += [(yL, r1 * R), (yL, 0.0)]
    K.side_prism(r, "flightA", prof, xa0, xa1, m["wm"])
    for i in range(1, r1):
        ys = y0 + (i - 1) * T
        F.B(r, "trA%02d" % i, ((xa0 + xa1) / 2, ys + T / 2 - 0.01, i * R - 0.0125), (run, T + 0.02, 0.025), m["wl"], 0.004)
    # --- sahanlık (tam en)
    F.B(r, "landing", (0, (yL + D / 2) / 2, r1 * R / 2), (W, D / 2 - yL, r1 * R), m["wm"])
    F.B(r, "landing_top", (0, (yL + D / 2) / 2 - 0.01, r1 * R - 0.0125), (W, D / 2 - yL + 0.02, 0.025), m["wl"], 0.004)
    # --- ikinci kol: -Y yönünde çıkar
    yend = yL - (r2 - 1) * T
    prof = [(yL, 0.0), (yL, r1 * R)]
    for j in range(1, r2):
        ys = yL - (j - 1) * T
        prof += [(ys, (r1 + j) * R), (ys - T, (r1 + j) * R)]
    prof += [(yend, H), (yend, 0.0)]
    K.side_prism(r, "flightB", prof[::-1], xb0, xb1, m["wm"])
    for j in range(1, r2):
        ys = yL - (j - 1) * T
        F.B(r, "trB%02d" % j, ((xb0 + xb1) / 2, ys - T / 2 + 0.01, (r1 + j) * R - 0.0125), (run, T + 0.02, 0.025), m["wl"], 0.004)
    if yend > y0 + 1e-6:   # tek sayıda: üst kata kadar düz şerit
        F.B(r, "top_strip", ((xb0 + xb1) / 2, (y0 + yend) / 2, H / 2), (run, yend - y0, H), m["wm"])
        F.B(r, "top_strip_t", ((xb0 + xb1) / 2, (y0 + yend) / 2, H - 0.0125), (run, yend - y0, 0.025), m["wl"])
    # --- orta duvar: üstü ikinci kolun burun çizgisi + 1,05 (sahanlıkta biter)
    def zB(y):   # ikinci kol burun çizgisi (rampa ile aynı)
        return min(H, max(r1 * R, (r1 + 1) * R + (yL - y) * R / T))
    spine = [(y0, 0.0), (y0, zB(y0) + 1.05)]
    for k in range(1, 9):
        y = y0 + (yL - y0) * k / 8
        spine.append((y, zB(y) + 1.05))
    spine += [(yL, 0.0)]
    K.side_prism(r, "spine", spine, g0, g1, m["plaster"])
    capp = [(y0, zB(y0) + 1.05), (yL, zB(yL) + 1.05)]
    A.pipe(r, "spine_cap", (0, capp[0][0], capp[0][1] + 0.02), (0, capp[1][0], capp[1][1] + 0.02), 0.05, m["wd"], segs=6)
    # ilk kol tutamak borusu (orta duvarda, burun + 0,9) ve dirsekler
    zA = lambda y: R + (y - y0) * R / T
    pa, pb = (g1 + 0.06, y0 + 0.1, zA(y0 + 0.1) + 0.9), (g1 + 0.06, yL - 0.05, zA(yL - 0.05) + 0.9)
    A.pipe(r, "handA", pa, pb, 0.022, m["wd"], segs=8)
    for t in (0.1, 0.5, 0.9):
        y = pa[1] + (pb[1] - pa[1]) * t
        z = pa[2] + (pb[2] - pa[2]) * t
        A.pipe(r, "brkA%.1f" % t, (g1, y, z - 0.03), (g1 + 0.06, y, z), 0.008, m["metal"], segs=5)
    # --- üst kat kuyu kenarı korkuluğu (ilk kolun üstü, y = -D/2)
    gz = H
    F.B(r, "upper_guard_rim", ((g1 + xa1) / 2, y0 + 0.04, gz - 0.1), (xa1 - g1, 0.08, 0.2), m["wd"])
    for k in range(4):
        x = g1 + 0.05 + (xa1 - g1 - 0.1) * k / 3
        F.B(r, "upper_guard_post%d" % k, (x, y0 + 0.04, gz + 0.525), (0.05, 0.05, 1.05), m["wd"])
    F.B(r, "upper_guard_rail", ((g1 + xa1) / 2, y0 + 0.04, gz + 1.025), (xa1 - g1, 0.07, 0.05), m["wl"], 0.006)
    F.B(r, "upper_guard_mid", ((g1 + xa1) / 2, y0 + 0.04, gz + 0.5), (xa1 - g1, 0.03, 0.03), m["wd"])
    for k in range(1, 9):
        F.B(r, "upper_guard_bal%d" % k, (g1 + (xa1 - g1) * k / 9, y0 + 0.04, gz + 0.525), (0.02, 0.02, 1.0), m["wd"])
    # temas izi: kütle dipleri
    F.B(r, "ctA", ((xa0 + xa1) / 2, (y0 + D / 2) / 2, 0.0075), (run - 0.01, D - 0.01, 0.015), m["ct"])
    F.B(r, "ctB", ((xb0 + xb1) / 2, (yend + D / 2) / 2, 0.0075), (run - 0.01, D / 2 - yend - 0.01, 0.015), m["ct"])
    # --- fizik: burun çizgisine paralel rampalar + düz sahanlık / üst şerit + kütle ve duvar kutuları
    K.ramp_col(r, "rampA", xa0, xa1, y0 - T, yL, 0.0, r1 * R, thick=0.4)
    K.ramp_col(r, "rampB", xb0, xb1, yL + T, yend, r1 * R, H, thick=H + 0.2)
    F.colonly(r, "landing_c", (0, (yL + D / 2) / 2, r1 * R / 2), (W, D / 2 - yL, r1 * R))
    if yend > y0 + 1e-6:
        F.colonly(r, "top_c", ((xb0 + xb1) / 2, (y0 + yend) / 2, H / 2), (run, yend - y0, H))
    sp = K.side_prism(r, "spine_c", spine, g0, g1, None)
    sp.name = "spine_c-colonly"
    F.colonly(r, "guard_c", ((g1 + xa1) / 2, y0 + 0.04, gz + 0.45), (xa1 - g1, 0.08, 1.1))
    print("STAIR", name, "H=%.3f n=%d R=%.4f r1=%d r2=%d run1=%.2f landing=%.2f W=%.2f D=%.3f" % (H, n, R, r1, r2, run1, land, W, D))
    F.fin(r, name, render=render)
    return dict(n=n, R=R, r1=r1, r2=r2, D=D)


if __name__ == "__main__":
    vals = [float(a) for a in argv[:3]]
    if vals:
        H = vals[0]
        build_stair(H, *(vals[1:]), name="f_stair_h%03d" % round(H * 100), render=False)
    else:
        build_stair(3.15)                                      # örnek (home_player)
        build_stair(3.4, name="f_stair_h340", render=False)    # parametre denemesi (inn: 22 rıht)
