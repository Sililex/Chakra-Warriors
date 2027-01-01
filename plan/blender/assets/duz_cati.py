"""Dükkân ve evlerin DÜZ, YÜRÜNÜR çatısı (kullanıcı 2026-12-23, hedef refs/sokak/konoha_sokak.png madde 5 ve 2: sivri çatı yalnız
önemli binada, bazı çatılarda tel korkuluk). Çepeçevre kiremit etek + alçak sıvalı duvar + beton döşeme + kafes telli korkuluk +
çatı eşyası (su deposu, merdiven kulübesi, klima, havalandırma borusu, çamaşır ipi). Çarpışma: etek, duvar, döşeme, kulübe, depo.
kur(...): x0..x1 / y0..y1 SAÇAK DAHİL dış ölçü, z saçak altı, s eteğin içeri payı, r eteğin yükselişi. Dönüş: döşemenin kotu."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
from konoha_shop_parts import MB


def kur(parent, ad, x0, x1, y0, y1, z, tile, rib, wall=None, s=1.05, r=.5, tohum=1, korkuluk=True, esya=("depo", "kulube", "klima"), ara=.36, alin=None):
    R = random.Random(tohum); wall = wall or K.mat("M_plaster", (0.88, 0.82, 0.70)); alin = alin or K.mat("M_wood_dark", (0.30, 0.20, 0.13))
    bet = K.mat("M_roof_concrete", (0.70, 0.66, 0.58)); met = K.mat("M_roof_metal", (0.20, 0.21, 0.23)); dep = K.mat("M_roof_tank", (0.62, 0.62, 0.60)); kap = K.mat("M_roof_door", (0.36, 0.22, 0.14)); kl = K.mat("M_roof_ac", (0.80, 0.80, 0.77))
    t = .14; zd = z + t + r - .06; X0, X1, Y0, Y1 = x0 + s, x1 - s, y0 + s, y1 - s
    m = MB()   # etek: dışı kiremit, altı ahşap; içi döşemeyle kapalı
    V = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, y0, z + t), (x1, y0, z + t), (x1, y1, z + t), (x0, y1, z + t),
         (X0, Y0, z + t + r), (X1, Y0, z + t + r), (X1, Y1, z + t + r), (X0, Y1, z + t + r)]
    m.solid(V, [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11), (8, 9, 10, 11)], [1, 1, 1, 1, 1, 0, 0, 0, 0, 2])
    m.obj(parent, ad + "_etek", [tile, alin, bet], col=True)
    b = MB(); lf = .035
    for u0, u1, sab, ic, ek in ((x0, x1, y0, Y0, 0), (x0, x1, y1, Y1, 0), (y0, y1, x0, X0, 1), (y0, y1, x1, X1, 1)):
        n = max(3, int((u1 - u0) / ara))
        for k in range(n):
            u = u0 + (u1 - u0) * (k + .5) / n; pay = min(1., min(u - u0, u1 - u) / s)
            if pay < .12: continue
            a = (u, sab, z + t + lf); c = (u, sab + (ic - sab) * pay, z + t + r * pay + lf)
            if ek: a = (a[1], a[0], a[2]); c = (c[1], c[0], c[2])
            b.tube(a, c, .055, 0, segs=5)
    for (a, c) in (((x0, y0), (X0, Y0)), ((x1, y0), (X1, Y0)), ((x1, y1), (X1, Y1)), ((x0, y1), (X0, Y1))): b.tube((*a, z + t + .05), (*c, z + t + r + .05), .1, 0, segs=6)
    b.obj(parent, ad + "_kiremit", [rib])
    w = MB(); h = .34 if korkuluk else .62; g = .22; ust = zd + h   # alçak duvar + harpuşta
    for cx, cy, sx, sy in (((X0 + X1) / 2, Y0 + g / 2, X1 - X0, g), ((X0 + X1) / 2, Y1 - g / 2, X1 - X0, g), (X0 + g / 2, (Y0 + Y1) / 2, g, Y1 - Y0 - 2 * g), (X1 - g / 2, (Y0 + Y1) / 2, g, Y1 - Y0 - 2 * g)):
        w.box((cx, cy, zd + h / 2 - .05), (sx, sy, h + .1), 0); w.box((cx, cy, ust + .04), (sx + .1, sy + .1, .08), 1)
    w.box(((X0 + X1) / 2, (Y0 + Y1) / 2, zd - .04), (X1 - X0 - .1, Y1 - Y0 - .1, .1), 1); w.obj(parent, ad + "_doseme", [wall, bet], col=True)
    if korkuluk:   # kafes tel: direkler, üst boru, çapraz ince teller
        c = MB(); zu = ust + .95
        for ax, ay, bx, by in ((X0 + .11, Y0 + .11, X1 - .11, Y0 + .11), (X1 - .11, Y0 + .11, X1 - .11, Y1 - .11), (X1 - .11, Y1 - .11, X0 + .11, Y1 - .11), (X0 + .11, Y1 - .11, X0 + .11, Y0 + .11)):
            L = math.hypot(bx - ax, by - ay); n = max(1, round(L / 1.9)); P = lambda q, zz: (ax + (bx - ax) * q, ay + (by - ay) * q, zz)
            for k in range(n): c.tube(P(k / n, ust), P(k / n, zu + .06), .04, 0, segs=5)
            for zz in (zu, ust + .16): c.tube(P(0, zz), P(1, zz), .028, 0, segs=4, cap=False)
            d = .79; q = max(1, round(L / d))
            for k in range(q):
                for i in (0, 1): c.tube(P((k + i * .5) / q, ust + .16), P(min(1., (k + i * .5 + 1) / q), zu), .011, 0, segs=3, cap=False); c.tube(P(min(1., (k + i * .5 + 1) / q), ust + .16), P((k + i * .5) / q, zu), .011, 0, segs=3, cap=False)
        c.obj(parent, ad + "_tel", [met])
    W, D = X1 - X0, Y1 - Y0; e = MB(); kat = MB(); yon = R.choice((-1, 1)); mx = (X0 + X1) / 2
    if "kulube" in esya and W > 5 and D > 4.4:
        x, y = mx + yon * (W / 2 - 1.75), Y1 - 1.75; kat.box((x, y, zd + 1.1), (1.9, 1.9, 2.3), 0); kat.box((x, y - .12, zd + 2.31), (2.3, 2.5, .14), 1); e.box((x, y - .97, zd + 1.0), (1.0, .07, 1.95), 3); e.box((x, y - 1.0, zd + 1.0), (.8, .06, 1.75), 1); e.box((x + .28, y - 1.05, zd + 1.0), (.05, .05, .16), 0)
    if "depo" in esya:
        rr = min(1.15, W * .13, D * .2); x, y = mx - yon * (W / 2 - rr - .7), Y1 - rr - .75; kat.tube((x, y, zd + .45), (x, y, zd + .45 + rr * 1.75), rr, 2, segs=16); kat.tube((x, y, zd + .45 + rr * 1.75), (x, y, zd + .6 + rr * 2.), rr * 1.06, 2, segs=16, r2=rr * .18)
        for zz in (.5, 1.05): e.tube((x, y, zd + .45 + rr * zz), (x, y, zd + .52 + rr * zz), rr * 1.03, 0, segs=16)
        for a in range(4): q = math.pi / 4 + a * math.pi / 2; e.box((x + math.cos(q) * rr * .72, y + math.sin(q) * rr * .72, zd + .23), (.13, .13, .48), 0)
        e.tube((x + yon * rr * .98, y, zd + .6), (x + yon * (rr + .45), y, zd + .6), .06, 0, segs=6); e.tube((x + yon * (rr + .45), y, zd + .62), (x + yon * (rr + .45), y, zd), .06, 0, segs=6)
    if "klima" in esya:
        x, y = mx + yon * W * .12, Y0 + 1.0; e.box((x, y, zd + .42), (1.1, .5, .74), 2); e.box((x, y - .26, zd + .42), (.62, .03, .56), 0)
        for i in range(4): e.box((x, y - .285, zd + .24 + i * .12), (.6, .02, .03), 2)
        for i in (-.4, .4): e.box((x + i, y, zd + .03), (.1, .5, .07), 0)
    if "ip" in esya and D > 5:   # çamaşır ipi: iki direk, bez
        ya = Y0 + D * .42; xa, xb = mx - W * .3, mx + W * .3
        for x in (xa, xb): e.tube((x, ya, zd), (x, ya, zd + 2.05), .045, 0, segs=6); e.box((x, ya, zd + 1.98), (.06, .7, .06), 0)
        e.tube((xa, ya, zd + 1.96), (xb, ya, zd + 1.96), .012, 0, segs=3); bz = [K.mat("M_cloth_white", (0.93, 0.92, 0.88)), K.mat("M_cloth_indigo", (0.17, 0.20, 0.42)), K.mat("M_cloth_red", (0.68, 0.18, 0.15))]; q = MB(); x = xa + .5
        while x < xb - .7: gw = R.uniform(.5, .95); gh = R.uniform(.6, 1.15); q.box((x + gw / 2, ya + R.uniform(-.02, .02), zd + 1.94 - gh / 2), (gw, .025, gh), R.randrange(3)); x += gw + R.uniform(.12, .3)
        q.obj(parent, ad + "_camasir", bz)
    for i in range(2):   # havalandırma boruları
        x, y = mx + (i - .5) * W * .45 + R.uniform(-.4, .4), Y0 + D * .55 + R.uniform(-.5, .5); e.tube((x, y, zd), (x, y, zd + .75), .1, 0, segs=7); e.tube((x, y, zd + .82), (x, y, zd + .95), .19, 0, segs=7, r2=.03)
    kat.obj(parent, ad + "_kulube", [wall, bet, dep], col=True); e.obj(parent, ad + "_esya", [met, kap, kl, alin]); return zd
