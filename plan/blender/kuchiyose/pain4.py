"""Chikushodo (Pain'in Hayvan Yolu) dort ayaklilari, KANON, anime referansindan (refs/summons_pain/<ad>/):
gergedan (gri govde, omuz ve kalcada kara zirh, sirtta iki yuzgec, tek burun boynuzu, alninda alici),
okuz (kahverengi bizon, disa-asagi-one kivrilan dev boynuzlar, alnin onunde boynuzlari baglayan silindir kayis + iki alici, yele, sakal),
panda (dik duran yuvarlak dev panda, kara kollar/bacaklar/goz lekeleri, belde kara kusak, sivri beyaz kil dikenleri, sirittan disler),
bukalemun (yayvan yesil kertenkele, iri patlak goz, sarkan pembe dil, sirtta delikli iki yelken, yilan basli kuyruk),
kopek (uc basli kahverengi dev kopek, acik cenelerde sivri disler, sirtta iki uzun yirtik yuzgec, gur kuyruk).
Hepsinde Rinnegan gozleri (mor halkalar) ve bedene saplanmis kara chakra alicilari.
10 birim ~ omuz boyu; on +Y. blender -b --python pain4.py -- <ad>"""
import sys, os
B0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B0, '../yasli_kurbaga'))
import kit
kit.ROOT = os.path.normpath(os.path.join(B0, '../../../_tmp/kuchiyose/pain'))
from ortak import *
from y_uv import finish2
AD = sys.argv[-1]
# govde halkalari (y, z, yan, ust) arkadan one; bas (y, z); bacak: yan, ust z, r ust, r alt; adim
S_ = dict(
 gergedan=dict(boy=5.0, gov=[(-5.0, 5.9, 1.6, 1.7), (-3.3, 6.3, 2.6, 2.5), (-.6, 6.2, 2.8, 2.5), (2.2, 6.6, 2.8, 2.7), (4.0, 6.3, 2.0, 2.0)], boyun=(4.0, 6.1), bas=(6.0, 5.0), bl=3.3,
               bk=(1.4, 1.35), by=2.0, r=(1.4, .9, 1.0), arka=-3.3, on=2.5, kuy=5.2, kr=.42, yur=(44, 1.5), kos=(22, 3.0), agir=1.0, yay=1.0),
 okuz=dict(boy=5.5, gov=[(-4.6, 5.9, 1.5, 1.6), (-2.9, 6.2, 2.2, 2.2), (-.3, 6.6, 2.5, 2.6), (2.0, 7.6, 2.8, 3.1), (3.7, 7.2, 2.0, 2.3)], boyun=(3.8, 6.9), bas=(5.6, 5.6), bl=2.3,
           bk=(1.35, 1.45), by=1.8, r=(1.2, .62, .72), arka=-3.1, on=2.4, kuy=5.0, kr=.22, yur=(42, 1.6), kos=(20, 3.3), agir=.9, yay=1.0),
 panda=dict(boy=5.0, bas=(.9, 13.7), boyun=(.3, 11.6), bl=1.25, bk=(2.35, 2.1), by=1.9, r=(1.5, 1.15, 1.2), arka=-.2, on=0., kuy=.8, kr=.45, yur=(44, 1.3), kos=(26, 2.0), agir=1.0, yay=1.0,
            gov=[(-.6, 4.4, 2.9, 2.6), (-.35, 6.4, 3.6, 3.2), (-.05, 8.6, 3.5, 3.0), (.15, 10.4, 2.8, 2.4), (.3, 11.6, 1.9, 1.7)]),
 bukalemun=dict(boy=4.2, lz=2.7, kz=3.5, fx=1.3, gov=[(-4.8, 2.55, 1.35, 1.1), (-3.0, 2.95, 2.55, 1.7), (-.6, 3.1, 3.0, 1.95), (1.8, 3.05, 2.75, 1.8), (3.6, 2.9, 1.9, 1.4)], boyun=(3.6, 2.85), bas=(5.6, 3.3), bl=2.3,
                bk=(2.0, 1.35), by=2.0, r=(.85, .62, .75), arka=-3.2, on=2.3, kuy=7.0, kr=.85, yur=(52, 1.3), kos=(26, 2.4), agir=.4, yay=1.85),
 kopek=dict(boy=5.5, gov=[(-4.3, 6.6, 1.1, 1.3), (-2.8, 6.8, 1.5, 1.7), (-.3, 6.8, 1.6, 1.8), (1.9, 7.3, 2.1, 2.3), (3.3, 7.5, 1.8, 1.9)], boyun=(3.3, 7.8), bas=(5.5, 8.6), bl=2.4,
             bk=(1.05, 1.05), by=1.3, r=(.9, .45, .58), arka=-2.9, on=2.0, kuy=6.0, kr=.7, yur=(36, 1.9), kos=(18, 4.0), agir=.2, yay=1.0))
s = S_[AD]; PANDA = AD == 'panda'; OL = s['boy'] / 10.
BAS = A(0, *s['bas']); BOY = A(0, *s['boyun']); BLN = s['bl']; BK = s['bk']; YAY = s['yay']; LZ = s.get('lz', 5.6); KZ = s.get('kz', 3.2 + (YAY - 1) * .6); FX = s.get('fx', 1.)
BSL = [("", 0., 0.), ("_2", 2.1, -1.0), ("_3", -2.1, -1.0)] if AD == 'kopek' else [("", 0., 0.)]
PH = (0, 1, -1) if AD == 'kopek' else (1,)
ZB = {'gergedan': -.42, 'okuz': -.5, 'panda': -.25, 'bukalemun': -.12, 'kopek': -.28}[AD] * BK[1]   # burun ucunun dususlugu
BW = {'gergedan': .66, 'okuz': .62, 'panda': .55, 'bukalemun': .80, 'kopek': .40}[AD] * BK[0]    # burun eni
KOL = dict(R=(3.0, .55, 10.2), L=(-3.0, .55, 10.2))      # panda omuzlari


def bones():
    g = s['gov']; m = lambda i: (0, g[i][0], g[i][1])
    if PANDA:
        B = [("root", (0, 0, 0), (0, 2, 0), None), ("hips", (0, -.4, 5.0), (0, -.2, 7.6), "root"), ("spine_01", (0, -.2, 7.6), (0, .05, 9.6), "hips"), ("chest", (0, .05, 9.6), (0, .3, 11.4), "spine_01")]
    else:
        B = [("root", (0, 0, 0), (0, 2, 0), None), ("hips", (0, g[2][0], g[2][1]), m(1), "root"), ("spine_01", m(2), (0, (g[2][0] + g[3][0]) / 2, g[3][1]), "hips"), ("chest", (0, (g[2][0] + g[3][0]) / 2, g[3][1]), m(4), "spine_01")]
    for e, x, dy in BSL:
        H = BAS + A(x, dy, 0)
        B += [("neck_01" + e, tuple(BOY + A(x * .25, dy * .3, 0)), tuple(BOY * .4 + H * .6), "chest"), ("head" + e, tuple(BOY * .4 + H * .6), tuple(H + A(0, BLN, 0)), "neck_01" + e), ("jaw" + e, tuple(H + A(0, .1, -BK[1] * .45)), tuple(H + A(0, BLN, -BK[1] * .6)), "head" + e),
              ("head_top" + e, tuple(H + A(0, 0, BK[1])), tuple(H + A(0, 0, BK[1] + 1)), "head" + e)]
        for S, q in sides(): B += [("ear" + e + "." + S, tuple(H + A(q * BK[0] * .75, -.3, BK[1] * .8)), tuple(H + A(q * BK[0] * 1.3, -.5, BK[1] * 1.5)), "head" + e)]
    K = KUY()
    for i in range(4): B.append(("tail_%d" % (i + 1), tuple(K[i]), tuple(K[i + 1]), "hips" if i == 0 else "tail_%d" % i))
    if AD == 'bukalemun': B += [("yhead", tuple(K[4]), tuple(K[4] + A(0, 1.6, -.1)), "tail_4"), ("yjaw", tuple(K[4] + A(0, .2, -.25)), tuple(K[4] + A(0, 1.4, -.45)), "yhead")]
    for S, q in sides():
        if PANDA:                                    # kollar: omuzdan yana-asagi acik (referanstaki gibi), pence ucunda
            o = A(*KOL[S]); B += [("ust_f." + S, tuple(o), tuple(o + A(q * 2.0, .35, -1.6)), "chest"), ("alt_f." + S, tuple(o + A(q * 2.0, .35, -1.6)), tuple(o + A(q * 3.9, .9, -2.6)), "ust_f." + S),
                                  ("ayak_f." + S, tuple(o + A(q * 3.9, .9, -2.6)), tuple(o + A(q * 4.8, 1.4, -2.9)), "alt_f." + S)]
        for nm, y, pb, d in ((("f", s['on'], "chest", -.35), ("b", s['arka'], "hips", .45)) if not PANDA else (("b", s['arka'], "hips", .45),)):
            bx = q * s['by']; U = A(bx, y, LZ); D = A(bx * YAY, y + (.5 if nm == "f" else .7) * (1 if nm == "b" else -1), KZ); N = A(bx * YAY * FX, y + (0 if nm == "f" else -.35), .95)
            B += [("ust_%s.%s" % (nm, S), tuple(U), tuple(D), pb), ("alt_%s.%s" % (nm, S), tuple(D), tuple(N), "ust_%s.%s" % (nm, S)), ("ayak_%s.%s" % (nm, S), tuple(N), tuple(N + A(0, .9, -.75)), "alt_%s.%s" % (nm, S))]
    return B


def KUY():
    g = s['gov'][0]; L = s['kuy']; p = A(0, g[0] - .5, g[1] + .3)
    if PANDA: return [A(0, -2.6, 5.4), A(0, -3.1, 5.3), A(0, -3.5, 5.1), A(0, -3.8, 4.9), A(0, -4.0, 4.6)]
    if AD == 'bukalemun': return [p, p + A(0, -2.3, .3), p + A(0, -4.0, 2.6), p + A(0, -3.0, 6.0), p + A(0, -.6, 7.4)]     # kuyruk sirtin ustune kivrilir, ucu yilan basi
    if AD == 'kopek': return [p, p + A(0, -1.6, -.3), p + A(0, -3.4, -.2), p + A(0, -5.0, .6), p + A(0, -6.2, 1.9)]
    if AD == 'okuz': return [p, p + A(0, -.6, -1.4), p + A(0, -.8, -2.9), p + A(0, -.7, -4.0), p + A(0, -.6, -4.8)]
    return [p, p + A(0, -1.4, -.1), p + A(0, -2.8, -.4), p + A(0, -4.0, -.8), p + A(0, -5.1, -1.3)]


def sculpt():
    c = Sculpt(); g = s['gov']; SP = ["hips", "spine_01", "chest"]
    c.tube([(0, y, z) for y, z, a, b in g], [(a, b) for y, z, a, b in g], "govde", SP, k=.6, n=22, up=(0, 1, 0) if PANDA else (0, 0, 1))
    if PANDA: c.ell((0, .35, 6.6), (3.7, 3.4, 3.3), "govde", ["hips", "spine_01"], k=.8)
    if AD == 'okuz': c.ell((0, 1.9, 9.1), (1.5, 2.6, 1.4), "govde", ["chest"], k=1.0)           # omuz horgucu
    for e, x, dy in BSL:
        H = BAS + A(x, dy, 0); nk = min(g[4][2], BK[0] * 1.25) * (.75 if AD == 'kopek' else 1)
        c.tube([BOY + A(x * .2, -.8 + dy * .3, -.1), (BOY + H) / 2 + A(0, .0, .15), H], [(nk, nk * 1.15), (nk * .9, nk), (BK[0] * .85, BK[1] * .85)], "boyun", ["neck_01" + e, "chest"], k=.6)
        c.ell(H, (BK[0], BK[0] * (1.05 if AD != 'bukalemun' else .9), BK[1] * (1 if AD != 'bukalemun' else .85)), "kafa", ["head" + e], k=.5)
        c.tube([H + A(0, .4, 0), H + A(0, BLN * .55, ZB * .6), H + A(0, BLN, ZB)], [(BK[0] * .85, BK[1] * .75), (BW + BK[0] * .12, BK[1] * .5), (BW, BK[1] * .42)], "burun", ["head" + e], k=.4)
        for S, w in sides():
            if AD in ('okuz', 'gergedan'): c.ell(H + A(w * BK[0] * .7, .3, -.35 * BK[1]), (.5 * BK[0], .7 * BK[0], .5 * BK[1]), "kafa", ["head" + e], k=.4)
            if AD == 'bukalemun': c.ell(H + A(w * BK[0] * .62, .55, BK[1] * .55), (.62, .7, .62), "kafa", ["head"], k=.3)      # goz tumsegi
            if AD == 'panda': c.ell(H + A(w * BK[0] * .55, -.1, -BK[1] * .25), (.9, .9, .85), "kafa", ["head"], k=.6)
    for S, w in sides():
        if PANDA:
            o = A(*KOL[S]); c.ell(o + A(-w * .3, 0, 0), (1.6, 1.5, 1.6), "kol", ["ust_f." + S, "chest"], k=.6)
            c.tube([o, o + A(w * 2.0, .35, -1.6), o + A(w * 3.9, .9, -2.6)], [1.45, 1.15, 1.0], "kol", ["ust_f." + S, "alt_f." + S], k=.4); c.ell(o + A(w * 4.2, 1.1, -2.75), (.95, 1.05, .85), "kol", ["ayak_f." + S], k=.3)
        for nm, y in ((("f", s['on']), ("b", s['arka'])) if not PANDA else (("b", s['arka']),)):
            a, b, ay = ["%s_%s.%s" % (t, nm, S) for t in ("ust", "alt", "ayak")]; x = w * s['by']; R = s['r']; kb = -.5 if nm == "f" else .7; ny = 0 if nm == "f" else -.35; xd = x * YAY; zd = KZ
            c.ell((x * .85, y, LZ + .3), (R[0] * 1.05, R[0] * 1.35, R[0] * 1.4), "govde", [a, "chest" if nm == "f" else "hips"], k=.7)
            c.tube([(x, y, LZ), ((x + xd) / 2 * 1.04, y + kb * .6, (LZ + zd) / 2 + (.5 if YAY > 1 else 0)), (xd, y + kb, zd)], [R[0] * 1.02, (R[0] + R[1]) * .52, R[1] * 1.08], "bacak", [a], k=.4); c.tube([(xd, y + kb, zd), (xd * (1 + FX) / 2, y + (kb + ny) * .5, (zd + .85) / 2), (xd * FX, y + ny, .85)], [R[1] * 1.05, R[1] * .9, R[1] * .95], "bacak", [b], k=.3)
            c.ell((xd * FX, y + ny + .3, .45), (R[2] * 1.05, R[2] * 1.3, .5), "ayak", [ay], k=.3)
    K = KUY(); r = s['kr']
    prof = {'kopek': (.6, .9, 1.25, 1.35, 1.0), 'bukalemun': (1.05, .8, .62, .5, .5), 'okuz': (1, .8, .6, .5, .45), 'gergedan': (1.25, 1.0, .72, .45, .12), 'panda': (1.1, 1.1, 1, .9, .7)}[AD]
    c.tube([K[0] + A(0, .8, 0)] + K, [(r * 1.1, r * 1.1)] + [(r * f, r * f) for f in prof], "kuyruk", ["tail_%d" % i for i in (1, 2, 3, 4)], k=.35, n=18, up=(1, 0, 0))
    if AD == 'bukalemun':                     # kuyrugun ucundaki yilan basi
        Y = K[4]; c.ell(Y + A(0, .4, 0), (.62, .8, .5), "ybas", ["yhead"], k=.3); c.tube([Y + A(0, .4, 0), Y + A(0, 1.3, -.05), Y + A(0, 1.9, -.12)], [(.6, .45), (.45, .3), (.3, .18)], "ybas", ["yhead"], k=.25, up=(0, 0, 1))
    return c


def konik(Pp, pts, rads, tag, b, ring=10, n=14, shape=None, up=(0, 0, 1)):
    P, T, l = tube_mesh(pts, rads, ring, n, up=up, shape=shape); Pp.add(P, T, tag, b, l)


def cubuk(Pp, at, d, L, r, b):
    """chakra alicisi: bedene gomulu kara cubuk, ucta hafif kalin bas"""
    d = unit(A(*d)); at = A(*at); konik(Pp, [at - d * L * .35, at, at + d * L * .72, at + d * L * .8, at + d * L], [r, r, r, r * 1.22, r * 1.2], "cubuk", b, 12, 10, up=(0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0))


def sirtz(y):
    g = np.array(s['gov']); g = g[np.argsort(g[:, 0])]; return np.interp(y, g[:, 0], g[:, 1] + g[:, 3]), np.interp(y, g[:, 0], g[:, 2])


def kem(y): return "chest" if y > 1 else ("spine_01" if y > -.4 else "hips")


def yirtik(u):                                  # yirtik yuzgec kenari
    return (math.sin(math.pi * min(1, u * .95 + .05)) ** .6) * (1 - .22 * max(0, math.sin(u * 23)) ** 3)


def disler(Pp, H, e, n, ust, boy):
    """sivri dis dizisi: ust = burun altinda (head), degilse alt cenede (jaw); disler kenar boyunca"""
    for S, w in sides():
        for i in range(n):
            u = (i + .5) / n; yy = H[1] + .45 + (BLN * .92 - .45) * u; xx = w * (BW * (1.0 - .25 * u) + (BK[0] * .78 - BW) * (1 - u) ** 2) * .92
            zz = H[2] + (ZB - BK[1] * .38) * (u ** .8) - BK[1] * .1 * (1 - u) if ust else H[2] + (ZB - BK[1] * .34) * (u ** .8) - BK[1] * .48 * (1 - u)
            L = boy * (1.0 if i % 3 else 1.45) * (1.25 if i == n - 1 else 1)
            konik(Pp, [A(xx, yy, zz + (.08 if ust else -.08)), A(xx * .97, yy + .02, zz - L * .55 if ust else zz + L * .55), A(xx * .95, yy + .04, zz - L if ust else zz + L)], [.11 * boy / .5, .07 * boy / .5, .006], "dis", ("head" if ust else "jaw") + e, 6, 4)


def parcalar(Pp):
    rg = np.random.default_rng(7)
    for (e, x, dy), ph in zip(BSL, PH):
        H = BAS + A(x, dy, 0); hb = "head" + e
        # alt cene ve agiz ici
        konik(Pp, [H + A(0, .2, -BK[1] * .62), H + A(0, BLN * .55, ZB - BK[1] * .48), H + A(0, BLN * .97, ZB - BK[1] * .42)], [(BK[0] * .62, BK[1] * .26), (BW * 1.02, BK[1] * .24), (BW * .8, BK[1] * .16)], "cene", "jaw" + e, 14, 12)
        if AD not in ('bukalemun', 'gergedan', 'okuz'): konik(Pp, [H + A(0, .5, -BK[1] * .48), H + A(0, BLN * .55, ZB - BK[1] * .30), H + A(0, BLN * .85, ZB - BK[1] * .26)], [(BK[0] * .45, .07), (BW * .75, .07), (BW * .5, .05)], "dil", "jaw" + e, 8, 6)
        if AD == 'kopek':
            disler(Pp, H, e, 7, True, .42); disler(Pp, H, e, 6, False, .34)
            konik(Pp, [H + A(0, BLN * .8, ZB - BK[1] * .3), H + A(0, BLN * 1.05, ZB - BK[1] * .75), H + A(0, BLN * 1.12, ZB - BK[1] * 1.35)], [(.32, .06), (.30, .06), (.2, .05)], "dil", "jaw" + e, 8, 8)     # sarkan dil
        if AD == 'panda': disler(Pp, H, e, 6, True, .26); disler(Pp, H, e, 6, False, .22)
        if AD == 'bukalemun':                 # agizdan sarkan kalin pembe dil (yumrulu)
            konik(Pp, [H + A(0, .4, -BK[1] * .45), H + A(0, BLN * .8, ZB - BK[1] * .35), H + A(0, BLN * 1.25, ZB - BK[1] * .9), H + A(0, BLN * 1.55, ZB - BK[1] * 1.7), H + A(0, BLN * 1.6, ZB - BK[1] * 2.2)], [(.55, .22), (.62, .25), (.64, .26), (.58, .24), (.4, .2)], "dil", "jaw", 14, 20)
            for i in range(14): u = rg.uniform(.35, 1.0); p = H + A(rg.uniform(-.35, .35), BLN * (.8 + .8 * u), ZB - BK[1] * (.35 + 1.8 * u ** 1.6) + .2); Pp.add(*[(q if k else q) for k, q in enumerate(tube_mesh([p, p + A(0, 0, .14)], [.13, .09], 7, 2))][:2], "dil", "jaw", None)
        for S, w in sides():
            er = {'bukalemun': .42, 'kopek': .3, 'panda': .24, 'gergedan': .26, 'okuz': .24}[AD] * BK[0]
            ey = H + A(w * BK[0] * .78, .72 * BK[0], BK[1] * .42) if AD != 'bukalemun' else H + A(w * (BK[0] * .62 + .25), .6, BK[1] * .55 + .1)
            lk = unit(A(w * .8, .6, .1)) if AD != 'panda' else unit(A(w * .45, .9, .05))
            if AD == 'panda': ey = H + A(w * BK[0] * .38, BK[0] * .8, BK[1] * .18); er = .19 * BK[0]
            eye_part(Pp, ey, er, lk, hb); lid_part(Pp, ey, er, lk, hb, "kapak", a0=.55 if AD != 'bukalemun' else .9)
            ek = "ear" + e + "." + S; E = H + A(w * BK[0] * .75, -.3, BK[1] * .72)
            if AD == 'kopek': P, T, l = blade(1.5, .55, 6, .1, .5, .12); Pp.add(place(P, E, A(w * .45, -.5, .8), A(w, .3, .2)), T, "kulak", ek, l)
            elif AD == 'gergedan': P, T, l = blade(2.9, .85, 7, .05, .7, .14, lambda u: math.sin(math.pi * min(1, u * .85 + .15)) ** .5); Pp.add(place(P, E + A(0, .1, .1), A(w * .85, -.25, .75), A(0, 1, .1)), T, "kulak", ek, l)
            elif AD == 'okuz': P, T, l = blade(1.2, .45, 5, .1, .5, .1); Pp.add(place(P, H + A(w * BK[0] * .9, -.1, BK[1] * .25), A(w, -.2, -.3), A(0, 1, .2)), T, "kulak", ek, l)
            elif AD == 'panda': konik(Pp, [H + A(w * BK[0] * .62, -.5, BK[1] * .72), H + A(w * BK[0] * .78, -.55, BK[1] * 1.0), H + A(w * BK[0] * .82, -.55, BK[1] * 1.12)], [(.62, .3), (.66, .32), (.2, .1)], "kulak", ek, 12, 6, up=(0, 1, 0))
        if AD == 'kopek': cubuk(Pp, H + A(0, .3, BK[1] * .8), (0, .25, 1), 1.35, .25, hb)                    # her basta alici
        if AD == 'gergedan':
            konik(Pp, [H + A(0, BLN * .72, ZB + BK[1] * .25), H + A(0, BLN * .88, ZB + BK[1] * 1.4), H + A(0, BLN * .95, ZB + BK[1] * 2.6), H + A(0, BLN * .98, ZB + BK[1] * 3.4)], [(.95, .8), (.72, .62), (.38, .33), (.03, .03)], "boynuz", hb, 14, 14)
            konik(Pp, [H + A(0, BLN * .55, -BK[1] * .8), H + A(0, BLN * .62, -BK[1] * 1.3)], [(.28, .22), (.02, .02)], "boynuz", "jaw", 8, 5)       # cene ucu diken
            konik(Pp, [H + A(0, 1.0, BK[1] * .55), H + A(0, 1.15, BK[1] * 1.12), H + A(0, 1.17, BK[1] * 1.22)], [.6, .6, .46], "cubuk", hb, 16, 5)      # alnin ortasinda yassi alici
            konik(Pp, [H + A(0, 1.25, BK[1] * .42), H + A(0, 1.3, BK[1] * .72)], [.5, .5], "serit", hb, 12, 3)
            for S, w in sides(): konik(Pp, [H + A(w * BW * .45, BLN * 1.0, ZB - .05), H + A(w * BW * .45, BLN * 1.05, ZB - .05)], [.26, .26], "burun_halka", hb, 12, 2)
        if AD == 'okuz':
            for S, w in sides():                # disa, asagi, one ve yukari kivrilan boynuzlar
                konik(Pp, [H + A(w * .9, -.35, BK[1] * .75), H + A(w * 2.5, -.55, BK[1] * .95), H + A(w * 3.9, -.2, .2), H + A(w * 4.2, 1.0, -1.3), H + A(w * 3.6, 2.4, -1.4), H + A(w * 3.1, 3.2, -.4), H + A(w * 3.0, 3.3, .3)],
                      [.78, .74, .62, .5, .36, .2, .03], "boynuz", hb, 14, 30, lambda u, a: 1 + .035 * math.sin(u * 70) * (u < .5))
            konik(Pp, [H + A(-2.15, .25, BK[1] * .95), H + A(-1.9, .25, BK[1] * .95), H + A(1.9, .25, BK[1] * .95), H + A(2.15, .25, BK[1] * .95)], [(.95, .9), (1.0, .95), (1.0, .95), (.95, .9)], "kayis", hb, 18, 12, up=(0, 1, 0))
            for w in (-1, 1): cubuk(Pp, H + A(w * 1.05, .85, BK[1] * 1.15), (0, 1, .12), 1.1, .3, hb)
            for i in range(80):                 # sakal ve yele
                a = rg.uniform(-1.4, 1.4); u = rg.uniform(0, 1); o = H + A(math.sin(a) * BK[0] * .6, .3 + u * .9, -BK[1] * .8); P, T, l = blade(rg.uniform(1.0, 1.9), .3, 4, -.15, .3, .05); Pp.add(place(P, o, A(math.sin(a) * .3, .25, -1), A(math.sin(a), 1, 0)), T, "yele", "jaw", l)
    if AD == 'kopek':
        for S, w in sides():                    # sirttan yukari-geriye uzanan iki uzun yirtik yuzgec
            P, T, l = blade(7.8, 1.25, 9, .04, .25, .1, yirtik); Pp.add(place(P, A(w * .7, 1.2, 9.0), A(w * .42, -.55, 1.0), A(w, .4, -.2)), T, "yuzgec", "chest", l)
        for i in range(140):
            a = rg.uniform(-2.9, 2.9); y = 3.6 - 2.2 * i / 140; g = np.array(s['gov']); zc, rx, rz = [np.interp(min(y, 3.2), g[:, 0], g[:, q]) for q in (1, 2, 3)]; n = unit(A(math.sin(a) / rx, .05, math.cos(a) / rz)); P, T, l = blade(rg.uniform(.9, 1.5), .32, 4, -.08, .3, .05); Pp.add(place(P, A(math.sin(a) * rx * 1.02, y, zc + math.cos(a) * rz * 1.02), A(n[0] * .3, -.75, -.3 * abs(n[0])) + n * .4, n), T, "yele", "chest", l)
        K = KUY()
        for i in range(60): u = rg.uniform(.2, 1.0); k = min(3, int(u * 4)); p = K[k] + (K[k + 1] - K[k]) * (u * 4 - k); a = rg.uniform(0, math.tau); n = A(math.cos(a), 0, math.sin(a)); P, T, l = blade(rg.uniform(1.0, 1.6), .38, 4, -.1, .3, .05); Pp.add(place(P, p + n * s['kr'] * .9, A(n[0] * .4, -.9, n[2] * .4 + .2), n), T, "yele", "tail_%d" % (k + 1), l)
        cubuk(Pp, (0, -1.0, 8.4), (-.3, -.2, 1), 1.2, .26, "spine_01")
    if AD == 'gergedan':
        for S, w in sides():                    # omuzlarda yukari kalkan iki genis yuzgec (kenari centikli)
            P, T, l = slab([(-.9, 0), (-.7, 1.6), (-.35, 3.3), (0, 4.6), (.2, 3.6), (.45, 3.2), (.5, 2.4), (.85, 1.9), (.95, 0)], .32); Pp.add(place(P, A(w * 1.6, 2.4, sirtz(2.4)[0] - .8), A(w * .55, -.35, 1), A(w, .3, -.15)), T, "yuzgec", "chest", l)
    if AD == 'okuz':
        for i in range(150):                    # yele: boyun, omuz horgucu
            y = 4.4 - 3.6 * (i / 150) + rg.uniform(-.15, .15); a = rg.uniform(-1.9, 1.9); g = np.array(s['gov']); ky = min(y, 3.7); zc, rx, rz = [np.interp(ky, g[:, 0], g[:, q]) for q in (1, 2, 3)]
            if y > 1.0: zc += .6 * math.exp(-(y - 1.9) ** 2 / 2); rz += .5
            n = unit(A(math.sin(a) / rx, 0, math.cos(a) / rz)); o = A(math.sin(a) * rx * 1.0, y, zc + math.cos(a) * rz * 1.0)
            P, T, l = blade(rg.uniform(1.0, 1.7) * (1.4 if abs(a) < .5 and y > .5 else 1), .34, 5, -.10, .3, .06); Pp.add(place(P, o, A(n[0] * .4, -.6, -.45 * abs(n[0])) + n * .52, n), T, "yele", kem(y), l)
        for i in range(70):                     # gogus onunde sarkan uzun tuy
            a = rg.uniform(-1.2, 1.2); z = rg.uniform(5.0, 8.0); o = A(math.sin(a) * 1.8, 4.0 + .35 * math.cos(a), z); P, T, l = blade(rg.uniform(1.4, 2.2), .38, 5, -.1, .3, .05); Pp.add(place(P, o, A(math.sin(a) * .3, .35, -1), A(math.sin(a), 1, 0)), T, "yele", "chest", l)
        K = KUY()
        for i in range(12): a = i * math.tau / 12; P, T, l = blade(1.3, .22, 4, .1, .2, .05); Pp.add(place(P, K[4] + A(0, 0, .15), A(math.cos(a) * .35, math.sin(a) * .35, -1), A(math.cos(a), math.sin(a), .1)), T, "yele", "tail_4", l)
        cubuk(Pp, (-2.9, 1.5, 6.6), (-1, .05, .08), 1.5, .36, "chest"); cubuk(Pp, (2.4, -2.6, 7.2), (.85, .0, .5), 1.2, .3, "hips"); cubuk(Pp, (.3, 2.4, 10.2), (.1, -.2, 1), 1.0, .28, "chest")
    if AD == 'panda':
        cubuk(Pp, BAS + A(0, -.2, BK[1] * .9), (0, -.1, 1), 1.1, .27, "head")
        for i in range(150):                    # bedenden fiskiran sivri beyaz kil dikenleri
            a = rg.uniform(-math.pi, math.pi); z = rg.uniform(4.0, 11.5); g = np.array(s['gov']); rx, rz = np.interp(z, g[:, 1], g[:, 2]), np.interp(z, g[:, 1], g[:, 3])
            if z < 9: rx, rz = max(rx, 3.6 - abs(z - 6.6) * .25), max(rz, 3.3 - abs(z - 6.6) * .25)
            n = unit(A(math.sin(a) / rx, math.cos(a) / rz, rg.uniform(-.3, .4))); o = A(math.sin(a) * rx * .98, math.cos(a) * rz * .98 + .3, z)
            if math.cos(a) < -.2 and z < 6.5: continue
            konik(Pp, [o - n * .15, o + n * .5, o + n * rg.uniform(.9, 1.4)], [.08, .05, .005], "diken", "spine_01" if z > 7.6 else "hips", 5, 3)
    if AD == 'bukalemun':
        for k, (yy, L, a) in enumerate(((1.0, 4.6, .25), (-1.4, 4.0, -.15))):      # sirtta delikli iki yelken
            z, w = sirtz(yy); P, T, l = slab([(-1.1, 0), (-.9, 1.3), (-1.25, 2.6), (-.5, L * .82), (0, L), (.55, L * .8), (1.15, 2.4), (.85, 1.1), (1.1, 0)], .22); Pp.add(place(P, A(0, yy, z - .6), A(0, -.15 + a, 1), A(1, 0, 0)), T, "yelken", kem(yy), l)
        cubuk(Pp, BAS + A(-BK[0] * .2, -.7, BK[1] * .7), (-.5, -.4, .7), 1.0, .24, "head")
        Y = KUY()[4]
        for S, w in sides(): eye_part(Pp, Y + A(w * .38, .75, .25), .14, unit(A(w * .8, .5, .2)), "yhead")
        konik(Pp, [Y + A(0, .2, -.32), Y + A(0, 1.0, -.38), Y + A(0, 1.7, -.3)], [(.46, .14), (.35, .12), (.2, .08)], "ycene", "yjaw", 10, 8)
        for i in range(26):                     # sirt boyunca kucuk diken sirasi
            y = 3.6 - i * .32; z, w = sirtz(y); konik(Pp, [A(0, y, z - .15), A(0, y - .05, z + .35)], [.14, .01], "sirt", kem(y), 6, 3)


def pose_fn(rig):
    F0 = {}
    for S, q in sides():
        for nm in ("b",) if PANDA else "fb": F0[nm + S] = rig.Tl["ayak_%s.%s" % (nm, S)].copy()
    def pose(o, ts=0.):
        p = Pose(rig); g = lambda k, d=0.: o.get(k, d)
        p.Tr["hips"] = V(g("hx"), g("hy"), g("hz")); p.D["hips"] = qz(g("yaw")) @ qx(g("pitch")) @ qy(g("roll")); p.D["spine_01"] = qz(g("tw") * .5) @ qx(g("bend") * .5); p.D["chest"] = qz(g("tw") * .5) @ qx(g("bend") * .5); b = 1 + .018 * g("br"); p.S["chest"] = (b, 1, b)
        for i, (e, x, dy) in enumerate(BSL):
            ph = PH[i]; np_ = g("np") + (g("ayri") * ph); p.D["neck_01" + e] = qz(g("ny") + (g("cap") * ph) + 7 * ph * (AD == 'kopek')) @ qx(np_ + (g("dalga") * math.sin(ts * 9 + i * 2.1) if g("dalga") else 0)); p.D["head" + e] = qz(g("hyaw") + g("bak") * ph) @ qx(g("hp")) @ qy(g("hr") * ph); p.D["jaw" + e] = qx(-(g("jaw") + g("jaw0")) * (1 if i == 0 else g("j2", 1.)))
            for S, q in sides(): p.D["ear" + e + "." + S] = qy(q * g("kul")) @ qx(g("kul") * .6)
        for i in range(4): p.D["tail_%d" % (i + 1)] = qz(g("tz") * math.sin(ts * g("th", 2.) - i * .7)) @ qx(-g("tx"))
        if AD == 'bukalemun': p.D["yhead"] = qz(g("yy") + 10 * math.sin(ts * 1.7)) @ qx(g("yp")); p.D["yjaw"] = qx(-g("yj"))
        for S, q in sides():
            for nm in ("b",) if PANDA else "fb":
                d = g("f" + nm + S, (0, 0, 0, 0)); leg(p, "ust_%s.%s" % (nm, S), "alt_%s.%s" % (nm, S), "ayak_%s.%s" % (nm, S), F0[nm + S], d[:3], d[3], pole=(q * (.1 if YAY == 1 else 1.), (-1 if nm == "f" else 1) * (1 if YAY == 1 else .2), .1 if YAY == 1 else 1.2))
            if PANDA:                           # kol: omuzdan dunya eksenli acilar (kal: kaldir, one: one getir), dirsek bukumu
                p.D["ust_f." + S] = qy(-q * g("kal" + S)) @ qz(q * g("one" + S)) @ qx(g("ileri" + S)); p.D["alt_f." + S] = qy(-q * g("dir" + S)); p.D["ayak_f." + S] = qx(g("pen" + S))
        return p
    return pose


def hareket(rig):
    pose = pose_fn(rig); Sn = lambda t, k=1, ph=0: math.sin(2 * math.pi * k * t + ph); ag = s['agir']; J = 1.15 if AD == 'kopek' else 1.; E = lambda *L: list(L)
    sty = dict(gergedan=dict(np=-4), okuz=dict(np=-10, hp=4), panda=dict(jaw0=6), bukalemun=dict(np=-2, jaw0=8), kopek=dict(np=4, jaw0=14))[AD]
    R = lambda d: {**sty, **{k: v + sty.get(k, 0) if not isinstance(v, tuple) else v for k, v in d.items()}}
    if PANDA: return hareket_panda(rig, pose, Sn, E, R)
    idle = lambda f: R(dict(br=Sn(f / 120, 2), hz=.07 * Sn(f / 120, 2), np=2 * Sn(f / 120, 2, -.6), hyaw=9 * Sn(f / 120) * (1 if AD != 'kopek' else .4), bak=10 * Sn(f / 120, 1, 1.2) if AD == 'kopek' else 0, kul=max(0, Sn(f / 120, 6)) * 14 * (f % 60 < 22), tz=10 * (1 - .5 * ag), th=math.pi, yy=8 * Sn(f / 120), yj=6 + 6 * Sn(f / 120, 3)))
    agg = lambda f: R(dict(br=1.6 * Sn(f / 60, 2), hz=-.45 + .06 * Sn(f / 60, 2), np=-9 + 2 * Sn(f / 60, 2), bend=-4, jaw=9 + 3 * Sn(f / 60, 2), kul=-16, tz=15, th=2 * math.pi, hyaw=3 * Sn(f / 60), ayri=5, dalga=3 if AD == 'kopek' else 0, yp=-10, yj=22 + 6 * Sn(f / 60, 2)))
    rig.clip("idle", 120, lambda f: pose(idle(f), f / FPS), True); rig.clip("idle_aggro", 60, lambda f: pose(agg(f), f / FPS), True)
    for nm, (n, a), st, kos in (("walk", s['yur'], .64, 0), ("run", s['kos'], .36, 1)):
        of = {"fR": .0, "bL": .10, "fL": .5, "bR": .60} if kos and ag > .5 else ({"fR": .0, "fL": .14, "bR": .52, "bL": .66} if kos else {"fR": .25, "fL": .75, "bR": .0, "bL": .5})
        if AD == 'bukalemun': of = {"fR": 0., "bL": 0., "fL": .5, "bR": .5}     # kertenkele: capraz ayaklar birlikte
        a = a * (1.0 if not kos else .72)
        def yur(f, n=n, a=a, st=st, kos=kos, of=of):
            t = f / n; o = dict(hz=(.10 if not kos else .42) * Sn(t, 2 if not kos or ag > .5 else 1, .6) - (.12 if not kos else .25), pitch=(0 if not kos else 4.5 * Sn(t, 1, 1.)), roll=(2.2 * Sn(t) if not kos else 0), np=(2 if not kos else 5) * Sn(t, 2 if not kos else 1, .9), bend=(0 if not kos else -5 * Sn(t)), tz=12, th=2 * math.pi * FPS / n, hyaw=0, jaw=0 if not kos else 6, kul=0 if not kos else -12)
            if AD == 'bukalemun': o.update(yaw=9 * Sn(t), tw=-14 * Sn(t), hyaw=-6 * Sn(t), hz=-.1, roll=0, pitch=0)
            for k in of: dy, dz, pt, _ = gait_foot(t, of[k], st, a, .8 if not kos else 1.3); o["f" + k] = (0, dy, dz, pt)
            return pose(R(o), f / FPS)
        sp = 2 * a / (st * n / 30); rig.clip(nm, n, yur, True, speed=sp); slip_test(rig, nm, ["ayak_f.R", "ayak_f.L", "ayak_b.R", "ayak_b.L"], sp, st, [of["fR"], of["fL"], of["bR"], of["bL"]], n)
    bz = lambda f: R(dict(br=Sn(f / 60), tz=6, th=3.))
    K = lambda nm, n, rel=None, **k: rig.keyed(pose, nm, n, {a: v for a, v in k.items() if not a.startswith("f_")}, rel, base=lambda f: {**bz(f), **{"f" + a[2:]: tuple(curve(c, f) for c in v) for a, v in k.items() if a.startswith("f_")}})
    Z = E((0, 0), (1, 0))
    # bas vurusu / isirma: geri ceker, bekler, atilir, agirlikla toplar
    K("attack_a", 34, 13, hy=E((0, 0), (8, -.9), (10, -1.), (13, 1.5), (19, 1.2), (34, 0)), np=E((0, 0), (8, 13 * J), (10, 14), (13, -14), (19, -10), (34, 0)), hp=E((0, 0), (9, -8), (13, 10), (34, 0)), hz=E((0, 0), (9, -.5), (13, -.2), (20, -.35), (34, 0)), jaw=E((0, 0), (8, 8), (12, 24), (14, 3), (34, 0)), cap=E((0, 0), (9, 14 if AD == 'kopek' else 0), (13, -10 if AD == 'kopek' else 0), (34, 0)), tx=E((0, 0), (12, 12), (34, 0)), yj=E((0, 0), (8, 30), (13, 0), (34, 0)), yp=E((0, 0), (8, -20), (13, 25), (34, 0)))
    # on ayak darbesi
    K("attack_b", 40, 20, pitch=E((0, 0), (12, 15), (15, 16), (20, -5), (27, -3), (40, 0)), hz=E((0, 0), (13, .5), (20, -.55), (27, -.35), (40, 0)), np=E((0, 0), (13, 6), (20, -10), (40, 0)), jaw=E((0, 0), (14, 14), (21, 2), (40, 0)), f_fR=(Z, E((0, 0), (14, 1.2), (20, .9), (30, .9), (38, 0)), E((0, 0), (14, 3.4), (16, 3.5), (20, 0), (30, 0), (34, .5), (38, 0)), E((0, 0), (14, 25), (20, 0))), f_fL=(Z, E((0, 0), (14, 1.0), (20, .9), (34, .9), (39, 0)), E((0, 0), (14, 3.0), (16, 3.1), (20, 0), (34, 0), (37, .5), (39, 0)), E((0, 0), (14, 25), (20, 0))))
    K("hit", 18, hy=E((0, 0), (4, -.8), (18, 0)), np=E((0, 0), (4, 12), (9, -5), (18, 0)), hyaw=E((0, 0), (4, 14), (18, 0)), roll=E((0, 0), (4, 5), (18, 0)), jaw=E((0, 0), (4, 15), (18, 0)))
    K("roar", 48, 16, np=E((0, 0), (9, -10), (16, 14), (36, 12), (48, 0)), hz=E((0, 0), (9, -.5), (16, .15), (48, 0)), jaw=E((0, 0), (10, 3), (16, 30), (36, 26), (44, 2), (48, 0)), hyaw=E((16, 0), (21, 7), (26, -7), (31, 6), (36, 0)), tx=E((0, 0), (16, 10), (48, 0)), ayri=E((0, 0), (16, 8), (48, 0)), yj=E((0, 0), (16, 40), (36, 36), (48, 0)))
    rig.clip("stun", 60, lambda f: pose(R(dict(hz=-.5 + .06 * Sn(f / 60, 2), hx=.2 * Sn(f / 60), roll=4 * Sn(f / 60), np=-15 + 4 * Sn(f / 60, 2), hyaw=16 * Sn(f / 60), jaw=8, kul=24)), f / FPS), True)
    K("summon", 36, hz=E((0, 2.6), (9, 0), (12, -1.1), (20, -.4), (36, 0)), np=E((0, 8), (11, -14), (22, 6), (36, 0)), jaw=E((0, 0), (20, 0), (25, 18), (34, 0)), **{"f_" + k: (Z, Z, E((0, 2.6), (8, 0), (9, 0)), Z) for k in ("fR", "fL", "bR", "bL")})
    dz_ = -(s['gov'][2][1] - s['gov'][2][2] * .95) * (.6 if YAY > 1 else 1); yan = lambda q: (E((0, 0), (14, 0), (32, q * .9)), E((0, 0), (14, 0), (32, .9)), Z, Z)
    K("death", 60, hz=E((0, 0), (8, -.3), (16, -1.4), (32, dz_), (36, dz_ + .15), (40, dz_), (60, dz_)), roll=E((0, 0), (14, -4), (32, -24), (60, -26)), np=E((0, 0), (8, 14), (30, -8), (60, -12)), jaw=E((0, 0), (8, 20), (40, 9), (60, 9)), hx=Z, **{"f_" + a + b: yan(1 if b == "R" else -1) for a in "fb" for b in "RL"})
    # kendi teknigi (summon.gd icindeki kanon isleyisle eslesen hareket)
    if AD in ('gergedan', 'okuz'):           # boynuzlu hucum: esinir, basini indirir, atilir
        K("sk_ozel", 52, 20, hy=E((0, 0), (16, -1.6), (19, -1.7), (23, 2.0), (34, 1.6), (52, 0)), hz=E((0, 0), (15, -1.0), (22, -.5), (52, 0)), np=E((0, 0), (14, -16), (20, -22), (25, 4), (29, 14), (52, 0)), hp=E((0, 0), (15, -12), (25, 8), (52, 0)), f_fR=(Z, E((0, 0), (6, -1.3), (9, 0), (13, -1.3), (16, 0)), E((0, 0), (3, .7), (6, .0), (8, .6), (9, .0), (11, .7), (13, 0), (15, .5), (16, 0)), Z))
    elif AD == 'bukalemun':                  # agzini acip one atilir, yutar, kapanir (icine aldigini gorunmez kilar)
        K("sk_ozel", 60, 24, hy=E((0, 0), (14, -.6), (22, 1.6), (36, 1.2), (60, 0)), np=E((0, 0), (14, 10), (22, -12), (36, -8), (60, 0)), jaw=E((0, 0), (12, 10), (20, 46), (27, 46), (31, 0), (60, 0)), hz=E((0, 0), (14, -.4), (22, -.2), (60, 0)), yj=E((0, 0), (20, 30), (30, 0)), yp=E((0, 0), (20, -25), (60, 0)))
    else:                                    # kopek: uc bas birden uluyup havlar (surunun cagrisi)
        K("sk_ozel", 48, 16, np=E((0, 0), (9, -8), (16, 24), (38, 22), (48, 0)), hp=E((0, 0), (16, 16), (38, 14), (48, 0)), jaw=E((0, 0), (10, 2), (16, 26), (36, 22), (44, 0)), cap=E((0, 0), (16, 10), (38, 10), (48, 0)), dalga=E((0, 0), (16, 6), (38, 6), (48, 0)))


def hareket_panda(rig, pose, Sn, E, R):
    """dik duran panda: arka bacaklarla yurur, kollar yanlara acik sallanir; teknikte iki kolu kaldirip yere indirir"""
    Z = E((0, 0), (1, 0)); KB = dict(kalR=0, kalL=0)
    idle = lambda f: dict(br=1.5 * Sn(f / 120, 2), hz=.06 * Sn(f / 120, 2), np=2 * Sn(f / 120, 2, -.6), hyaw=9 * Sn(f / 120), kalR=4 * Sn(f / 120, 2), kalL=4 * Sn(f / 120, 2, .5), oneR=3 * Sn(f / 120), oneL=-3 * Sn(f / 120), jaw0=3)
    agg = lambda f: dict(br=2 * Sn(f / 60, 2), hz=-.35 + .06 * Sn(f / 60, 2), np=-6, bend=8, pitch=4, kalR=12 + 3 * Sn(f / 60, 2), kalL=12 + 3 * Sn(f / 60, 2, 1), oneR=18, oneL=18, dirR=-18, dirL=-18, jaw=10 + 3 * Sn(f / 60, 2), penR=-20, penL=-20)
    rig.clip("idle", 120, lambda f: pose(idle(f), f / FPS), True); rig.clip("idle_aggro", 60, lambda f: pose(agg(f), f / FPS), True)
    for nm, (n, a), st, kos in (("walk", s['yur'], .62, 0), ("run", s['kos'], .4, 1)):
        of = {"bR": .0, "bL": .5}
        def yur(f, n=n, a=a, st=st, kos=kos, of=of):
            t = f / n; o = dict(hz=(.12 if not kos else .3) * Sn(t, 2, .6) - .1, roll=4.5 * Sn(t), yaw=5 * Sn(t), tw=-6 * Sn(t), pitch=3 if not kos else 10, np=2 * Sn(t, 2, .9) - (0 if not kos else 6),
                     kalR=8 + 6 * Sn(t, 2), kalL=8 + 6 * Sn(t, 2, 1), oneR=-14 * Sn(t), oneL=14 * Sn(t), jaw0=3 if not kos else 9)
            for k in of: dy, dz, pt, _ = gait_foot(t, of[k], st, a, .9 if not kos else 1.4); o["f" + k] = (0, dy, dz, pt)
            return pose(o, f / FPS)
        sp = 2 * a / (st * n / 30); rig.clip(nm, n, yur, True, speed=sp); slip_test(rig, nm, ["ayak_b.R", "ayak_b.L"], sp, st, [of["bR"], of["bL"]], n)
    K = lambda nm, n, rel=None, **k: rig.keyed(pose, nm, n, {a: v for a, v in k.items() if not a.startswith("f_")}, rel, base=lambda f: {**{"f" + a[2:]: tuple(curve(c, f) for c in v) for a, v in k.items() if a.startswith("f_")}})
    # sag pence savurmasi
    K("attack_a", 34, 13, kalR=E((0, 0), (8, 55), (13, 10), (20, 0), (34, 0)), oneR=E((0, 0), (8, -30), (13, 50), (19, 45), (34, 0)), dirR=E((0, 0), (8, -40), (13, 0), (34, 0)), tw=E((0, 0), (8, 18), (13, -22), (20, -18), (34, 0)), pitch=E((0, 0), (13, 10), (34, 0)), jaw=E((0, 0), (9, 18), (14, 4), (34, 0)), penR=E((0, 0), (8, -30), (13, 10), (34, 0)))
    # iki pence birden yere
    kol = dict(kalR=E((0, 0), (12, 120), (15, 125), (20, 20), (30, 15), (40, 0)), kalL=E((0, 0), (12, 120), (15, 125), (20, 20), (30, 15), (40, 0)), oneR=E((0, 0), (12, 30), (20, 70), (40, 0)), oneL=E((0, 0), (12, 30), (20, 70), (40, 0)))
    K("attack_b", 40, 20, pitch=E((0, 0), (12, -10), (15, -11), (20, 30), (30, 26), (40, 0)), hz=E((0, 0), (12, .4), (20, -1.2), (30, -1.0), (40, 0)), jaw=E((0, 0), (14, 20), (21, 6), (40, 0)), **kol)
    K("hit", 18, hy=E((0, 0), (4, -.7), (18, 0)), pitch=E((0, 0), (4, -8), (18, 0)), np=E((0, 0), (4, 12), (9, -5), (18, 0)), hyaw=E((0, 0), (4, 14), (18, 0)), kalR=E((0, 0), (4, 25), (18, 0)), kalL=E((0, 0), (4, 25), (18, 0)), jaw=E((0, 0), (4, 15), (18, 0)))
    K("roar", 48, 16, np=E((0, 0), (9, -10), (16, 16), (36, 14), (48, 0)), hp=E((0, 0), (16, 10), (48, 0)), jaw=E((0, 0), (10, 3), (16, 30), (36, 26), (44, 2), (48, 0)), kalR=E((0, 0), (16, 70), (36, 70), (48, 0)), kalL=E((0, 0), (16, 70), (36, 70), (48, 0)), pitch=E((0, 0), (16, -8), (36, -8), (48, 0)), br=E((0, 0), (16, 3), (36, 3), (48, 0)))
    rig.clip("stun", 60, lambda f: pose(dict(hz=-.4, roll=5 * Sn(f / 60), pitch=8, np=-14 + 4 * Sn(f / 60, 2), hyaw=16 * Sn(f / 60), jaw=8, kalR=-6, kalL=-6), f / FPS), True)
    K("summon", 36, hz=E((0, 2.6), (9, 0), (12, -1.1), (20, -.4), (36, 0)), np=E((0, 8), (11, -14), (22, 6), (36, 0)), jaw=E((0, 0), (20, 0), (25, 18), (34, 0)), kalR=E((0, 60), (12, 0), (24, 20), (36, 0)), kalL=E((0, 60), (12, 0), (24, 20), (36, 0)), **{"f_" + k: (Z, Z, E((0, 2.6), (8, 0), (9, 0)), Z) for k in ("bR", "bL")})
    K("death", 60, hz=E((0, 0), (10, -1.0), (26, -3.6), (60, -3.6)), pitch=E((0, 0), (10, -6), (30, -24), (60, -26)), np=E((0, 0), (10, 14), (30, -8), (60, -12)), jaw=E((0, 0), (8, 20), (40, 9), (60, 9)), kalR=E((0, 0), (30, 30), (60, 34)), kalL=E((0, 0), (30, 30), (60, 34)),
      f_bR=(Z, E((0, 0), (20, 1.6), (60, 1.8)), Z, Z), f_bL=(Z, E((0, 0), (20, 1.6), (60, 1.8)), Z, Z))
    # kanon: iki pencesini birden kaldirip yere indirir (summon.gd rin_panda yarigi), birakma 24. kare
    K("sk_ozel", 56, 24, kalR=E((0, 0), (14, 150), (19, 155), (24, 25), (40, 20), (56, 0)), kalL=E((0, 0), (14, 150), (19, 155), (24, 25), (40, 20), (56, 0)), oneR=E((0, 0), (14, 20), (24, 75), (40, 70), (56, 0)), oneL=E((0, 0), (14, 20), (24, 75), (40, 70), (56, 0)),
      pitch=E((0, 0), (14, -14), (19, -15), (24, 38), (40, 34), (56, 0)), hz=E((0, 0), (14, .5), (24, -1.6), (40, -1.4), (56, 0)), hy=E((0, 0), (24, .8), (56, 0)), jaw=E((0, 0), (14, 22), (24, 8), (56, 0)), np=E((0, 0), (14, -16), (24, 6), (56, 0)),
      f_bR=(Z, E((0, 0), (18, 0), (24, .6), (56, 0)), Z, Z), f_bL=(Z, E((0, 0), (18, 0), (24, .6), (56, 0)), Z, Z))


def rinnegan(loc, base, xs=.32, zs=.34):
    """mor halkali goz: acik eflatun zemin, dort koyu halka, ortada nokta"""
    a, ex, ez = loc.T; w = lambda m, q, c: np.where(np.asarray(m)[:, None], q, c); r = a / 1.05
    ec = mix(np.repeat(C("#b9a3d4")[None], len(a), 0), C("#ddd0ec"), np.clip(.55 - ez * .8, 0, 1)); ring = np.abs(((r * 4.3 + .15) % 1) - .5) > .38
    ec = w(ring & (r < 1.0), C("#4b2f6e"), ec); ec = w(r < .07, C("#2a1840"), ec); ec = w(np.hypot(ex + .3, ez - .3) < .09, C("#ffffff"), ec); ec = w(a > 1.08, C("#1a1210"), ec); return ec


def paint(M, d):
    t = M.t; P, N, loc, tag = t["P"], t["N"], t["loc"], t["tag"]; x, y, z = P.T; v = light_val(t, .07, .8); w = lambda m, q, c: np.where(np.asarray(m)[:, None], q, c); TH = (.40, .60, .90); G = lambda a, th=TH, sf=.025, vv=None: tones(v if vv is None else vv, [C(h) for h in a], th, sf)
    nz = fbm(P, 1.1, 3, 4); ns = fbm(P * (1, 1, .35), 3., 2, 9); bel = -N[:, 2] + .5 * (ns - .5); go = M.vm("govde", "boyun") > .5; L1 = None
    KARA = ("#121216", "#1c1c22", "#28282f", "#36363e"); CUB = ("#1d1d22", "#2e2e35", "#45454e", "#62626c")
    if AD == 'gergedan':
        c = G(("#3e3e44", "#5d5d64", "#77777e", "#8c8c92"))
        zr = np.isin(tag, ["govde", "boyun", "bacak"]) & (z > 4.3 + .25 * np.cos(y * 1.3)) & (((y > .9) & (y < 4.6)) | ((y < -2.0) & (y > -5.6)))      # omuz ve kalcadaki kara zirh
        c = w(zr, G(KARA), c); c = w(zr & (np.abs(z - 4.3 - .25 * np.cos(y * 1.3)) < .09), C("#0b0b0e"), c)
        H = BAS; mk = np.isin(tag, ["kafa", "burun"]) & (np.abs(x) > .25) & (z < H[2] + BK[1] * .62) & (z > H[2] - BK[1] * .2) & (y > H[1] + .2) & (y < H[1] + BLN * .7)
        c = w(mk, G(KARA), c); c = w(tag == "yuzgec", G(("#2e2e34", "#46464d", "#5e5e66", "#73737a")), c); c = w(tag == "boynuz", G(("#3a3a40", "#56565d", "#6f6f76", "#85858b")), c)
        c = w(tag == "serit", C("#c9805a"), c); c = w(tag == "burun_halka", C("#2a2a30"), c)
    elif AD == 'okuz':
        c = G(("#3a281d", "#58402f", "#6e523e", "#82654e")); c = w((bel > .35) & (z > 3) & go, G(("#33241a", "#4c3828", "#5f4733", "#715a44")), c)
        c = w(tag == "yele", G(("#271a12", "#3d2a1d", "#52392a", "#674a37"), vv=v + .1 * loc[:, 0]), c); c = w(tag == "boynuz", G(("#241d1a", "#3b312c", "#52463f", "#6a5d55"), vv=v + .2 * (loc[:, 0] - .4)), c)
        c = w(tag == "kayis", G(("#4a3322", "#6b4c33", "#835f42", "#9a7454")), c); c = w((tag == "kayis") & (np.abs(np.abs(loc[:, 0] - .5) - .44) < .03), C("#2c1e14"), c)
        c = w(np.isin(tag, ["burun"]) & (y > BAS[1] + BLN * .75), G(("#2e211b", "#46342a", "#5a4538")), c)
    elif AD == 'panda':
        BEY = ("#9a9aa2", "#cfcfd4", "#e8e8ea", "#f8f8f8"); c = G(BEY); kr = np.isin(tag, ["kol", "bacak", "ayak", "kulak"]) | ((tag == "govde") & (np.abs(z - 5.2 - .15 * np.sin(x * 2)) < .85)); c = w(kr, G(KARA), c)
        c = w((tag == "govde") & (z > 9.4) & (np.abs(x) > 1.2) & (z < 11.8) & (y < 1.5), G(KARA), c)                  # omuz kusagi
        H = BAS
        for wq in (-1, 1): c = w(np.isin(tag, ["kafa", "burun"]) & (np.hypot((x - wq * BK[0] * .4) / .78, (z - H[2] - BK[1] * .12 + .25 * wq * (x - wq * BK[0] * .4)) / .62) < 1) & (y > H[1]), G(KARA), c)
        c = w(np.isin(tag, ["burun"]) & (y > H[1] + BLN * .9) & (z > H[2] + ZB - .1), C("#161618"), c); c = w(tag == "diken", G(("#b5b5ba", "#dcdce0", "#f4f4f6")), c)
    elif AD == 'bukalemun':
        c = G(("#2b3a1a", "#44592a", "#5a7136", "#718848")); c = w((bel > .3) & np.isin(tag, ["govde", "boyun", "kafa", "burun", "kuyruk", "ybas"]), G(("#8c8466", "#b8ae88", "#d2c9a2", "#e3dcbb")), c)
        sp = worley(P, 3.2, 11); sp = sp[0] if isinstance(sp, tuple) else sp; c = w((sp < .12) & np.isin(tag, ["govde", "bacak", "boyun", "kafa", "kuyruk"]) & (bel < .3), C("#33461f"), c)
        c = w(tag == "yelken", G(("#2f3a1e", "#4a5530", "#5f6b3e", "#76824f")), c); dl = (tag == "yelken") & (np.abs(np.sin(loc[:, 0] * 2.3) * np.sin(loc[:, 1] * 1.7)) > .8) & (loc[:, 2] < .7); c = w(dl, C("#1a2010"), c)
        c = w(tag == "sirt", G(("#2b3a1a", "#44592a", "#5a7136")), c); c = w(np.isin(tag, ["ycene"]), G(("#8c8466", "#b8ae88", "#d2c9a2")), c)
    else:
        c = G(("#4a2d24", "#6b4437", "#835646", "#986857")); c = w((bel > .4) & (z > 3) & go, G(("#5a3a2f", "#7a5244", "#926656")), c)
        c = w(tag == "yele", G(("#3f261e", "#5e3c30", "#77503f", "#8c6150"), vv=v + .1 * loc[:, 0]), c); c = w(tag == "yuzgec", G(("#3e251d", "#5a3a2e", "#71493b", "#875a4a"), vv=v + .08 * np.abs(loc[:, 1])), c)
        c = w((tag == "yuzgec") & (np.abs(np.sin(loc[:, 0] * 22 + loc[:, 1] * 3)) < .06), C("#2e1a14"), c)
    c = w((tag == "ayak") & (z < .55 + .06 * ns), G(("#1e1a18", "#332c28", "#463e38")), c)
    c = w(tag == "kulak", np.where((loc[:, 2] > .5)[:, None], mix(c, C("#5a3a36"), .0 * x + .35), c), c); c = w(tag == "dil", G(("#6c2f3a", "#a4596a", "#c97f8c", "#dca2aa")), c); c = w((tag == "cene") & (AD not in ('gergedan', 'okuz')), np.where((N[:, 2] > .5)[:, None], C("#4a1a20"), c), c)
    c = w(tag == "dis", G(("#b8b2a2", "#e6e0d2", "#faf6ec")), c); c = w(tag == "cubuk", G(CUB, vv=v + .2 * (loc[:, 0] > .75)), c); c = w((tag == "cubuk") & (np.abs(loc[:, 0] - .73) < .025), C("#101014"), c)
    for e, xo, dy in BSL:
        if AD != 'panda': c = w(np.isin(tag, ["burun"]) & (y > BAS[1] + dy + BLN * .93) & (np.hypot((np.abs(x - xo) - BK[0] * .2) / .17, (z - BAS[2] - ZB - .1) / .12) < min(BK[0] * .9, .75)), C("#141010"), c)
        if AD == 'kopek': c = w(np.isin(tag, ["burun"]) & (y > BAS[1] + dy + BLN * .97) & (np.abs(x - xo) < BW * .75) & (z > BAS[2] + ZB - .05), C("#2a1a16"), c)
    c = w(tag == "kapak", np.where((loc[:, 0] < .12)[:, None], C("#141012"), mix(c, C("#000000"), .0 * x + .25)), c)
    c = w(tag == "eye", rinnegan(loc, c), c)
    M.obj.data.materials.append(mat_tex("M_" + AD, M.save_tex(AD + "_renk", c, os.path.join(d, "tex"))))


def build():
    reset(); d = outdir(AD); B = bones(); c = sculpt(); P, T = sculpt_to_mesh(c, .13, 7500); W, tags = skin_sculpt(c, P, T, B, soft=.3, it=8)
    M = Model(AD, B); M.add(P, T, W, tags); Pp = Parts(); parcalar(Pp); M.add_parts(Pp); M.ic = np.zeros(len(M.P)); finish2(M, 2048, [(tuple(BAS + A(x, 1, 0)), 2.6, .7) for e, x, dy in BSL[:1]], M.ic, tur=2)
    paint(M, d); arm = build_arm(AD + "_rig", B); M.Wn = bind(M.obj, arm, M.W, M.bn); rig = Rig(arm, B); hareket(rig); finalize(AD, M, rig, arm, d, None, {"olcek": OL, "yukseklik_m": s['boy'], "kaynak": "refs/summons_pain/" + AD})


build()
