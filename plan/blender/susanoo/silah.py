"""Muhafız silahları: hepsi sıfırdan. Silah uzayı: kabza ortası 0, namlu +Z, keskin kenar +Y, kalınlık X. Ölçü 1.8'lik gövdeyle aynı.
Her silah parça listesi döndürür: [(P, kurulma)] kurulma = (başlangıç saniyesi, süre, kayma vektörü) -> çekiş canlandırması."""
from yuz import *
SX = Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))   # levha (x,y,kalınlık) -> (z,y,x)
def SL(p, ol, th, role, edge=KENAR, x=0, xf=None, **k): p.slab(ol, th, role, (xf or Matrix.Identity(4)) @ mv(x, 0, 0) @ SX, edge, **k)
def grip(p, a, b, r=.027, n=5, role=KOYU, ring=KENAR, pom=True):
    """ince bel, halkalı kabza: a..b (z)"""
    p.lathe([(r, a), (r * 1.06, lerp(a, b, .5)), (r, b)], role, 10, ax=(0, 0, 1))
    for k in range(n + 1): z = lerp(a, b, k / n); p.lathe([(r * 1.0, z - .008), (r * 1.22, z - .004), (r * 1.22, z + .004), (r * 1.0, z + .008)], ring, 10, ax=(0, 0, 1))
def ribbon(top, bot): return list(top) + list(bot)[::-1]
def curve(pts, n): return [tuple(cr([V((*p, 0)) for p in pts], k / (n - 1))[:2]) for k in range(n)]
def eskiz_a():   # Omurga: gemi omurgası gibi eğri, sırtı kaburga pencereli
    p = P("a"); grip(p, -.2, .16)
    e = curve([(.2, .05), (.6, .12), (1.1, .1), (1.6, -.06), (1.9, -.26)], 15); s_ = curve([(.2, .005), (.6, .03), (1.1, -.005), (1.55, -.13), (1.9, -.26)], 15); SL(p, ribbon(s_, e), .05, ACIK, KENAR, bev=.4)
    o = curve([(.2, -.12), (.55, -.115), (1.0, -.15), (1.42, -.24), (1.62, -.3)], 12); i = curve([(.2, -.07), (.55, -.065), (1.0, -.1), (1.42, -.19), (1.6, -.27)], 12); SL(p, ribbon(o, i), .075, ANA, KENAR)
    for k in range(7): t = k / 6.5; a = V((*cr([V((*q, 0)) for q in o], t)[:2], 0)); b = V((*cr([V((*q, 0)) for q in s_], t * .82 + .02)[:2], 0)); p.tube([(0, a.y, a.x), (0, (a.y + b.y) / 2, (a.x + b.x) / 2 + .02), (0, b.y + .01, b.x)], [(.022, .02), (.016, .015), (.022, .02)], PLAKA, 6, 2)
    p.tube([(0, .17, .1), (0, .06, .17), (0, -.1, .19), (0, -.19, .12)], [(.01, .012), (.04, .03), (.04, .03), (.01, .012)], KENAR, 8, 3, sq=3); return p
def eskiz_b():   # Kapı Dili: iç içe kayan dört basamaklı düz levha
    p = P("b"); grip(p, -.2, .14)
    for k, (z0, z1, w, th) in enumerate(((.16, .66, .15, .1), (.5, 1.1, .115, .074), (.95, 1.5, .085, .05), (1.38, 1.98, .056, .03))):
        SL(p, [(z0, -w), (z1 - w * .6, -w), (z1, w * (.2 if k < 3 else .6)), (z1 - w * .4, w), (z0, w)], th, [PLAKA, ANA, PLAKA, ACIK][k], KENAR)
    p.box((0, 0, .15), (.13, .4, .05), KENAR, None, KENARK); return p
def eskiz_c():   # Kürek Pala: ucu geniş kürek yaprağı, ortası oyuk
    p = P("c"); grip(p, -.24, .5, n=8); o = curve([(.5, .03), (.8, .06), (1.2, .22), (1.6, .24), (1.95, .0)], 14); u = curve([(.5, -.03), (.8, -.06), (1.2, -.2), (1.6, -.2), (1.95, .0)], 14)
    SL(p, ribbon(u, o), .06, ANA, KENAR); SL(p, [(q[0] * .8 + .28, q[1] * .55) for q in ribbon(u[3:], o[3:])], .075, KEMIK, KENARK); p.ring((0, 0, .6), .08, .016, KENAR, (0, 0, 1)); return p
# ---------------------------------------------------------------- KILIÇ: Omurga Kılıcı (seçilen eskiz A, bitmiş)
def kilic():
    E = curve([(.17, .06), (.45, .115), (.8, .15), (1.15, .13), (1.5, .03), (1.78, -.12), (1.98, -.3)], 25); S_ = curve([(.17, -.0), (.45, .03), (.8, .045), (1.15, .015), (1.5, -.085), (1.78, -.2), (1.98, -.3)], 25)
    O = curve([(.15, -.15), (.5, -.13), (.9, -.14), (1.25, -.2), (1.5, -.285), (1.68, -.37)], 21); I = curve([(.15, -.09), (.5, -.075), (.9, -.085), (1.25, -.145), (1.5, -.225), (1.66, -.32)], 21)
    out = []; k = P("kabza"); grip(k, -.24, .12, .027, 7)
    k.lathe([(.03, -.24), (.045, -.25), (.05, -.275), (.036, -.3), (.018, -.33), (0, -.335)], KENAR, 12, ax=(0, 0, 1)); k.ring((0, 0, -.345), .035, .008, KENARK, (1, 0, 0), 14)
    # balçak: ters çevrilmiş küçük tekne burnu
    k.tube([(0, .235, .02), (0, .17, .1), (0, .05, .15), (0, -.09, .155), (0, -.2, .11), (0, -.27, .03)], [(.006, .008), (.034, .024), (.05, .036), (.05, .036), (.034, .024), (.006, .008)], ANA, 8, 4, sq=3, roles=lambda a, j: KENAR if j in (1, 2, 5, 6) else ANA)
    k.sph((0, 0, .155), (.062, .05, .045), KEMIK, 12, 8); out.append((k, (0, .15, (0, 0, 0))))
    cuts = [0, 7, 13, 19, 24]
    for j in range(4):   # namlu dört kaplama tahtası: her biri bir öncekinin üstüne biner
        a, b = cuts[j], cuts[j + 1]; p = P("namlu%d" % j); sl = lambda C, w: C[a:b + 1]
        e, s_ = E[a:b + 1], S_[a:b + 1]
        # gövde + ayrı keskin ağız bandı
        m = [(lerp(x[0], y[0], .6), lerp(x[1], y[1], .6)) for x, y in zip(s_, e)]
        if j == 3: SL(p, ribbon(s_[:-1], m[:-1]) , .036, PLAKA, ANA, bev=.3); SL(p, ribbon(m[:-1], e), .02, KEMIK, KENAR, bev=.45)
        else: SL(p, ribbon(s_, m), .06 - .009 * j, [ANA, PLAKA, ANA][j], ANA, bev=.3); SL(p, ribbon(m, e), .034 - .005 * j, KEMIK, KENAR, bev=.45)
        q = V((0, *s_[0][::-1])); r = V((0, *m[0][::-1])); d = (r - q)
        if j: p.tube([q - d * .25, r + d * .12], [(.018, .036 - .005 * j)] * 2, KENAR, 6, 1, up=(1, 0, 0), sq=4)
        out.append((p, (.12 + .09 * j, .16, (0, 0, -.42 + .03 * j))))
    r = P("omurga"); SL(r, ribbon(O, I), .085, ANA, KENAR, bev=.3)
    OV, SV = [V((*q, 0)) for q in O], [V((*q, 0)) for q in S_]
    for n in range(8):
        t = .05 + n / 8.6; a = cr(OV, t); b = cr(SV, t * .8 + .03); r.tube([(0, a.y + .01, a.x), (0, (a.y + b.y) / 2, (a.x + b.x) / 2 + .025), (0, b.y + .015, b.x + .01)], [(.026, .024), (.017, .016), (.024, .022)], PLAKA if n % 2 else KENAR, 6, 2)
    for n in range(5): a = cr(OV, .1 + .2 * n); r.box((0, a.y - .012, a.x), (.1, .03, .05), KENAR, None, KENARK)
    r.spike((0, O[-1][1] + .02, O[-1][0] - .02), (0, -.45, 1), .16, .03, KENAR, tip=KEMIK); out.append((r, (.3, .25, (0, .1, -.12))))
    return out
