"""Kalan silahlar. Hepsi özgün, muhafızın gemi / zırh diliyle: levha, kaburga, kenar bandı, halka."""
from silah import *
def kal(p, z, r=.045, role=KENAR): p.lathe([(r * .7, z - .03), (r, z - .018), (r, z + .018), (r * .7, z + .03)], role, 12, ax=(0, 0, 1))
def sap(ad, a, b, r=.024, n=7, role=PLAKA):
    p = P(ad); p.lathe([(r, a), (r, b)], role, 10, ax=(0, 0, 1))
    for k in range(n): kal(p, lerp(a + .04, b - .04, k / (n - 1)), r * 1.55, KENAR if k % 2 == 0 else KENARK)
    for z in (-.05, .05): p.lathe([(r * 1.1, z - .06), (r * 1.12, z + .04)], KOYU, 10, ax=(0, 0, 1))
    return p
def pt(z, y, x=0): return V((x, y, z))
def yay():   # Boynuz Yay: iki koç boynuzu, ortada kaburga kabza. Kollar ±Y? tutuş: gövde Z boyunca, ok yönü +Y
    k = P("kabza"); grip(k, -.13, .13, .028, 4); k.tube([pt(-.2, -.03), pt(-.12, .05), pt(0, .075), pt(.12, .05), pt(.2, -.03)], [(.02, .03), (.03, .03), (.034, .034), (.03, .03), (.02, .03)], ANA, 8, 3, sq=3); k.sph((0, .1, 0), (.04, .035, .05), KEMIK, 10, 7); out = [(k, (0, .15, (0, 0, 0)))]
    for s, n in ((1, "ust"), (-1, "alt")):
        p = P("kol_" + n); q = [pt(s * .13, .0), pt(s * .38, .09), pt(s * .72, .04), pt(s * 1.0, -.18), pt(s * 1.12, -.42), pt(s * 1.02, -.6), pt(s * .9, -.56)]
        p.tube(q, [(.05, .05), (.058, .052), (.05, .045), (.036, .034), (.026, .024), (.016, .016), (.004, .004)], ANA, 8, 5, sq=2.8, roles=lambda a, j: KEMIK if a % 5 == 0 else (PLAKA if j in (1, 2) else ANA))
        for t in (.12, .3, .47, .62): c = cr(q, t); d = (cr(q, t + .02) - cr(q, t - .02)).normalized(); p.lathe([(.045, -.02), (.07 - .035 * t, -.012), (.07 - .035 * t, .012), (.045, .02)], KENAR, 10, c, d)
        p.spike(pt(s * .7, .07), (0, .8, s * .5), .16, .02, KENAR, tip=KEMIK); out.append((p, (.12, .28, (0, .05, -s * .5))))
    t = P("kiris"); t.tube([pt(1.1, -.44), pt(-1.1, -.44)], .008, KEMIK, 6, 1); out.append((t, (.42, .12, (0, .3, 0)))); return out
def ok_():   # okun kendisi (ayrı düğüm: sağ elde / uçuşta)
    p = P("ok"); p.lathe([(.016, -1.0), (.016, .1)], PLAKA, 8, ax=(0, 0, 1)); SL(p, [(.05, -.02), (.12, -.1), (.45, 0), (.12, .1), (.05, .02)], .04, KEMIK, KENAR); SL(p, [(.05, -.02), (.12, -.1), (.45, 0), (.12, .1), (.05, .02)], .04, KEMIK, KENAR, xf=rot(Z, 90))
    for k in range(3): p.slab([(-.98, .01), (-.62, .01), (-.7, .1), (-1.04, .1)], .012, ACIK if k else KENAR, rot(Z, 120 * k) @ SX, KENAR)
    p.v = [(x, y, (z + 1.0) * .85) for x, y, z in p.v]; return [(p, (0, .2, (0, 0, -.4)))]   # gez elde (0), uç önde
def kalkan():   # Kaplumbağa Kapısı: altıgen levhalar halinde açılan kapı kalkan; önkolda, yüzü +Y (dış)
    out = []; c = P("orta"); hx = lambda r, a0=0: [(r * cos(TAU * k / 6 + a0), r * sin(TAU * k / 6 + a0)) for k in range(6)]; M = lambda x, z, y: Matrix(((1, 0, 0, x), (0, 0, 1, y), (0, 1, 0, z), (0, 0, 0, 1)))
    c.slab(hx(.24), .06, ANA, M(0, 0, .2), KENAR, inset=.03); c.slab(hx(.13), .05, KEMIK, M(0, 0, .245), KENARK); c.box((0, .11, 0), (.09, .14, .09), PLAKA); grip(c, -.12, .12, .027, 3)
    for s in (1, -1): c.tube([pt(s * .12, 0), pt(s * .15, .09), pt(s * .1, .17)], .02, KENARK, 6, 2)
    out.append((c, (0, .18, (0, -.1, 0))))
    for k in range(6):
        a = TAU * (k + .5) / 6; d = V((cos(a), 0, sin(a))); p = P("levha%d" % k); ce = d * .435; ti = Matrix.Translation(V((ce.x, .165, ce.z))) @ Matrix.Rotation(-.32, 4, V((0, 1, 0)).cross(d) * -1 if False else d.cross(V((0, 1, 0)))) ; p.slab(hx(.235), .05, PLAKA if k % 2 else ANA, ti @ M(0, 0, 0), KENAR, inset=.03)
        p.slab(hx(.1), .03, ACIK, ti @ M(0, 0, .035), KENARK); q = d * .66; p.spike((q.x, .1, q.z), (d.x, -.25, d.z), .15, .03, KENAR, tip=KEMIK); out.append((p, (.14 + .05 * k, .18, tuple(-d * .4 + V((0, -.03, 0))))))
    return out
def mizrak():   # Kandil Mızrak: kafesli kandil içinde çekirdek, uzun yaprak uç
    s = sap("sap", -1.05, 1.05, .024, 9); s.spike((0, 0, -1.04), (0, 0, -1), .2, .032, KENAR, tip=KEMIK); u = P("uc"); u.lathe([(.03, 1.0), (.09, 1.05), (.09, 1.08), (.03, 1.1)], KENAR, 12, ax=(0, 0, 1)); u.lathe([(.03, 1.32), (.085, 1.33), (.085, 1.36), (.02, 1.42)], KENAR, 12, ax=(0, 0, 1)); u.sph((0, 0, 1.2), (.05, .05, .08), KEMIK, 10, 8)
    for k in range(6): a = TAU * k / 6; u.tube([(.08 * cos(a), .08 * sin(a), 1.06), (.115 * cos(a), .115 * sin(a), 1.2), (.08 * cos(a), .08 * sin(a), 1.34)], .013, ANA, 6, 3)
    n = P("namlu"); L = [(1.38, .03), (1.5, .11), (1.72, .085), (2.02, 0)]; SL(n, L + [(z, -y) for z, y in L[:-1][::-1]], .05, ACIK, KENAR, bev=.45); SL(n, [(1.42, .02), (1.86, .012), (1.86, -.012), (1.42, -.02)], .075, ANA, KENARK)
    for sg in (1, -1): n.tube([pt(1.38, sg * .04), pt(1.34, sg * .19), pt(1.5, sg * .27)], [(.022, .022), (.02, .02), (.003, .003)], KENAR, 7, 3)
    return [(s, (0, .2, (0, 0, 0))), (u, (.12, .18, (0, 0, -.5))), (n, (.24, .2, (0, 0, -.55)))]
def tuy():   # İkiz Tüy: tek kılıç = kısa sap + çakılı tüy namlu (iki ele aynı model)
    k = P("kabza"); grip(k, -.15, .11, .026, 4); kal(k, -.17, .045); k.tube([pt(.13, -.12), pt(.12, 0), pt(.2, .13)], [(.01, .01), (.04, .03), (.008, .008)], KENAR, 7, 3); out = [(k, (0, .15, (0, 0, 0)))]
    f = P("omurga"); q = [(.13, 0), (.5, .03), (.9, .02), (1.32, -.1)]; f.tube([pt(*v) for v in q], [(.03, .03), (.024, .024), (.018, .018), (.003, .003)], KENAR, 7, 4); out.append((f, (.08, .2, (0, 0, -.35))))
    for j, (z0, z1) in enumerate(((.16, .52), (.46, .84), (.78, 1.16))):   # kademeli tüy sakalları
        p = P("tuy%d" % j); w = .13 - .022 * j; SL(p, [(z0, .0), (z0 + .06, w), (z1 - .1, w * .95), (z1 + .06, .03), (z1, .0)], .03, [ANA, PLAKA, ANA][j], KEMIK, bev=.5); SL(p, [(z0, .0), (z0 + .1, -w * .5), (z1 - .04, -w * .45), (z1 + .02, .0)], .024, ACIK, KENAR); out.append((p, (.16 + .07 * j, .16, (0, 0, -.3))))
    return out
def yelpaze():   # Palmiye Yelpaze: açılıp kapanan yedi yaprak
    s = sap("sap", -.55, .5, .025, 5); s.ring((0, 0, -.6), .05, .011, KENAR, (1, 0, 0), 14); s.sph((0, 0, .52), (.05, .1, .09), KENAR, 12, 8); out = [(s, (0, .18, (0, 0, 0)))]
    for k in range(7):
        a = lerp(-66, 66, k / 6); p = P("yaprak%d" % k); L = .98 - .12 * abs(k - 3) / 3; M = mv(.012 * (k - 3), 0, .5) @ rot(X, -a); o_ = [(.05, .02), (.35, .09), (.7, .13), (L, .0)]
        SL(p, o_ + [(z, -y) for z, y in o_[:-1][::-1]], .028, [ANA, PLAKA][k % 2], KENAR, xf=M, inset=.014); p.tube([M @ pt(.03, 0), M @ pt(L * .93, 0)], [(.016, .016), (.006, .006)], KEMIK, 6, 1); out.append((p, (.1, .35, ("don", -a))))
    return out
def tirpan():   # Hilal Saban: iki pullu saban namlusu, sırtında karşı ağırlık
    s = sap("sap", -.85, 1.05, .024, 8); s.lathe([(.03, -.85), (.05, -.87), (.045, -.93), (0, -.98)], KENAR, 10, ax=(0, 0, 1)); h = P("gobek"); h.lathe([(.05, .92), (.085, .95), (.085, 1.1), (.05, 1.14)], ANA, 8, ax=(0, 0, 1)); h.sph((0, 0, 1.17), (.045, .045, .05), KEMIK, 10, 7)
    h.slab([(1.0, -.05), (1.12, -.2), (1.02, -.36), (.88, -.3), (.92, -.05)], .08, PLAKA, SX, KENAR); out = [(s, (0, .18, (0, 0, 0))), (h, (.1, .16, (0, 0, -.4)))]
    E = curve([(1.1, .06), (1.2, .4), (1.08, .8), (.72, 1.1)], 13); I = curve([(.93, .06), (.98, .36), (.9, .7), (.72, 1.1)], 13)
    for j, (a, b) in enumerate(((0, 6), (5, 12))): p = P("namlu%d" % j); SL(p, ribbon(E[a:b + 1], [(lerp(x[0], y[0], .55), lerp(x[1], y[1], .55)) for x, y in zip(E, I)][a:b + 1]) if j == 0 else ribbon(E[a:b], [(lerp(x[0], y[0], .55), lerp(x[1], y[1], .55)) for x, y in zip(E, I)][a:b]) , .06 - .018 * j, [ANA, PLAKA][j], KENAR); SL(p, ribbon([(lerp(x[0], y[0], .55), lerp(x[1], y[1], .55)) for x, y in zip(E, I)][a:b + (1 if j == 0 else 0)], I[a:b + 1] if j == 0 else I[a:b + 1]), .032, KEMIK, KENAR, bev=.45); out.append((p, (.2 + .12 * j, .18, (0, -.3, .02))))
    return out
def cekic():   # Çan Tokmak: yatık iki çan arasında halka göbek
    s = sap("sap", -.6, .95, .028, 6); s.ring((0, 0, -.66), .055, .013, KENAR, (1, 0, 0), 14); g = P("gobek"); g.lathe([(.12, -.12), (.15, -.1), (.15, .1), (.12, .12)], ANA, 8, (0, 0, 1.0), (0, 1, 0), roles=[KENAR, PLAKA, KENAR]); g.spike((0, 0, 1.13), (0, 0, 1), .16, .04, KENAR, tip=KEMIK); out = [(s, (0, .2, (0, 0, 0))), (g, (.12, .18, (0, 0, -.4)))]
    for sg, n in ((1, "on"), (-1, "arka")): p = P("can_" + n); p.lathe([(.1, .1), (.16, .14), (.185, .28), (.21, .38), (.265, .45), (.265, .49), (.2, .5), (.17, .44), (0, .4)], ANA, 18, (0, 0, 1.0), (0, sg, 0), roles=[KENAR, ANA, PLAKA, ANA, KENAR, KENAR, KOYU, KOYU]); p.sph((0, sg * .47, 1.0), (.09, .07, .09), KEMIK, 10, 7); out.append((p, (.22, .2, (0, -sg * .3, 0))))
    return out
def topuz():   # Kozalak Topuz: bindirmeli pullar, vuruşta kabarır
    s = P("kabza"); grip(s, -.32, .2, .028, 7); kal(s, -.34, .055); g = P("cekirdek"); g.lathe([(.035, .18), (.09, .3), (.12, .75), (.09, 1.25), (.0, 1.42)], KOYU, 12, ax=(0, 0, 1)); g.spike((0, 0, 1.36), (0, 0, 1), .16, .05, KENAR, tip=KEMIK); out = [(s, (0, .15, (0, 0, 0))), (g, (.08, .2, (0, 0, -.5)))]
    for r in range(6):
        p = P("pul%d" % r); z = .3 + .185 * r; R_ = [.09, .115, .125, .12, .1, .07][r]; n = 7
        for k in range(n):
            a = TAU * (k + .5 * (r % 2)) / n; d = V((cos(a), sin(a), 0)); M = frame(d * R_ + V((0, 0, z)), (d + V((0, 0, -.42))).normalized(), (0, 0, 1)); w = .058; p.slab([(-w * .7, -.06), (w * .7, -.06), (w, .08), (0, .2), (-w, .08)], .04, [ANA, PLAKA][(r + k) % 2], M, KENAR, inset=.013)
        out.append((p, (.16 + .05 * r, .14, (0, 0, -.3))))
    return out
def asa():   # Rüzgârgülü Asa: uçta dönen dört kanatlı gül
    s = sap("sap", -1.0, 1.0, .022, 9); s.lathe([(.022, -1.0), (.05, -1.03), (.05, -1.1), (.0, -1.18)], KENAR, 10, ax=(0, 0, 1)); s.lathe([(.022, .96), (.05, 1.0), (.03, 1.1), (.05, 1.18), (.05, 1.24), (.03, 1.28)], KENAR, 12, ax=(0, 0, 1)); s.ring((0, 0, 1.22), .31, (.014, .02), KENAR, (1, 0, 0), 30); g = P("gul"); g.lathe([(.04, -.06), (.06, -.05), (.06, .05), (.04, .06)], KEMIK, 12, (0, 0, 1.22), (1, 0, 0))
    for k in range(4): M = mv(0, 0, 1.22) @ rot(X, 90 * k); g.slab([(.03, -.02), (.2, -.03), (.46, .0), (.3, .16), (.1, .12)], .03, [ANA, ACIK][k % 2], M @ SX, KENAR); g.sph(M @ pt(.46, 0), .025, KENAR, 8, 6)
    return [(s, (0, .2, (0, 0, 0))), (g, (.18, .25, (0, 0, -.5)))]
def yildiz():   # Kar Yıldızı: altı kollu katlanan yıldız; kabza ortadaki halkanın içinden geçer (silah düzlemi Y-Z)
    c = P("gobek"); c.ring((0, 0, 0), .13, (.022, .03), KENAR, (1, 0, 0), 24); grip(c, -.12, .12, .024, 3); out = [(c, (0, .15, (0, 0, 0)))]
    for k in range(6):
        a = 60 * k; M = rot(X, a); p = P("kol%d" % k); SL(p, [(.13, -.03), (.42, -.045), (.5, -.13), (.58, -.045), (.92, .0), (.58, .045), (.5, .13), (.42, .045), (.13, .03)], .04, [ANA, PLAKA][k % 2], KENAR, xf=M, inset=.014); SL(p, [(.2, -.012), (.75, -.006), (.75, .006), (.2, .012)], .056, KEMIK, KEMIK, xf=M); out.append((p, (.1 + .04 * k, .16, ("don", -a))))
    return out
def satir():   # Kapı Satırı: menteşeli kapı kanadı, halka tokmaklı
    k = P("kabza"); grip(k, -.34, .16, .028, 7); kal(k, -.36, .05); k.box((0, 0, .18), (.1, .22, .05), KENAR, None, KENARK); out = [(k, (0, .15, (0, 0, 0)))]
    O = [(.2, -.12), (1.42, -.12), (1.5, -.04), (1.42, .36), (.24, .36), (.2, .28)]
    a = P("kanat0"); SL(a, [(.2, -.12), (.82, -.12), (.82, .3), (.24, .3), (.2, .24)], .07, ANA, PLAKA, inset=.02); SL(a, [(.24, .27), (.82, .27), (.82, .4), (.22, .34)], .04, KEMIK, KENAR, bev=.45); b = P("kanat1"); SL(b, [(.82, -.12), (1.42, -.12), (1.5, -.04), (1.44, .3), (.82, .3)], .06, PLAKA, ANA, inset=.02); SL(b, [(.82, .27), (1.46, .27), (1.5, .4), (.82, .4)], .036, KEMIK, KENAR, bev=.45)
    for p, zs in ((a, (.34, .68)), (b, (.96, 1.3))):
        for z in zs: p.box((0, .09, z), (.09, .44, .05), KENAR, None, KENARK)
        z = sum(zs) / 2; p.lathe([(.045, -.055), (.06, -.045), (.06, .045), (.045, .055)], KENARK, 12, (0, .09, z), (1, 0, 0)); p.ring((.06, .06, z), .055, .01, KENAR, (1, 0, 0), 16); p.ring((-.06, .06, z), .055, .01, KENAR, (1, 0, 0), 16)
    a.lathe([(.028, .22), (.028, .82)], KENAR, 8, (0, -.14, 0), (0, 0, 1)); b.lathe([(.024, .82), (.024, 1.42)], KENAR, 8, (0, -.14, 0), (0, 0, 1)); return out + [(a, (.1, .2, (0, 0, -.45))), (b, (.24, .22, (0, 0, -.6)))]
def pence():   # Köstebek Pençe: yumruğun üstüne inen dört kürek tırnak (ileri = +Y, parmak yönü)
    k = P("kabza"); grip(k, -.1, .1, .024, 3); k.tube([pt(-.13, 0), pt(-.14, .1), pt(0, .15), pt(.14, .1), pt(.13, 0)], [(.02, .02), (.028, .028), (.035, .035), (.028, .028), (.02, .02)], ANA, 7, 3, sq=3); k.sph((0, .17, 0), (.05, .04, .08), KEMIK, 10, 7); out = [(k, (0, .14, (0, 0, 0)))]
    for j in range(4): z = lerp(-.12, .12, j / 3); p = P("tirnak%d" % j); L = .62 - .05 * abs(j - 1.5); p.tube([(0, .12, z), (.02, .32, z * 1.5), (.0, .5, z * 1.8), (-.07, L + .1, z * 1.9)], [(.03, .042), (.036, .046), (.026, .034), (.002, .003)], ANA, 7, 4, sq=3, roles=lambda a, q: KENAR if a > 7 else ([ANA, PLAKA][j % 2] if a > 1 else KENARK)); out.append((p, (.1 + .05 * j, .15, (0, -.4, 0))))
    return out
def kamis():   # Boğumlu Kamış: uzayan boğumlar, dilim uçlu
    k = P("kabza"); grip(k, -.22, .14, .025, 5); kal(k, -.24, .042); k.box((0, 0, .15), (.1, .15, .035), KENAR, None, KENARK); out = [(k, (0, .14, (0, 0, 0)))]
    for j in range(5):
        z0 = .16 + .32 * j; r = .042 - .005 * j; p = P("bogum%d" % j); p.lathe([(r * 1.25, z0), (r * 1.3, z0 + .03), (r * .92, z0 + .06), (r * .88, z0 + .27), (r * 1.2, z0 + .3), (r * 1.2, z0 + .33)], [ANA, ACIK][j % 2], 9, ax=(0, 0, 1), roles=[KENAR, KENAR, [ANA, PLAKA][j % 2], KENAR, KENAR])
        SL(p, [(z0 + .06, .02), (z0 + .28, .02), (z0 + .24, .095 - .008 * j), (z0 + .12, .085 - .008 * j)], .02, KEMIK, KENAR); out.append((p, (.08 + .07 * j, .14, (0, 0, -.32))))
    u = P("uc"); SL(u, [(1.76, -.03), (1.76, .04), (2.0, .055), (2.32, -.05)], .03, KEMIK, KENAR, bev=.45); out.append((u, (.44, .14, (0, 0, -.4)))); return out
SILAH = {"kilic": ("Omurga Kılıcı", kilic, None), "yay": ("Boynuz Yay", ok_, yay), "kalkan": ("Kaplumbağa Kapısı", None, kalkan), "mizrak": ("Kandil Mızrak", mizrak, None), "yok": ("Çıplak Yumruk", None, None), "cift_kilic": ("İkiz Tüy", tuy, tuy), "gunbai": ("Palmiye Yelpaze", yelpaze, None),
    "tirpan": ("Hilal Saban", tirpan, None), "cekic": ("Çan Tokmak", cekic, None), "kanabo": ("Kozalak Topuz", topuz, None), "asa": ("Rüzgârgülü Asa", asa, None), "fuma": ("Kar Yıldızı", yildiz, None), "kubikiri": ("Kapı Satırı", satir, None), "pence": ("Köstebek Pençe", pence, pence), "kusanagi": ("Boğumlu Kamış", kamis, None)}
