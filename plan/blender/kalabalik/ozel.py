# giysi.py kur() içinden, onun yerel adlarıyla çalışır: köye özel kıyafet (T['giysi'] == 'ozel')
def rk(r): return ('ffffff', KUMAS) if r == 'k1' else ('ffffff', KUMAS2) if r == 'k2' else (r, SABIT)
cy = mrk(0)[1]; bo_ = lambda t: (0, by[1] + (hd[1] - by[1]) * t + .004, by[2] + (hd[2] - by[2]) * t)      # boyun ekseni
def bant_v(v, f, no, r, **k): S.ekle(v, f, no, *rk(r), **k)
def govde_kat(z0, z1, pay_, bosluk, r, m=4, no=0):      # gövdenin üstünde ikinci kat; bosluk: önü açık
    H = [kesit(GOV, mrk(z0 + (z1 - z0) * i / m), *XY, n, pay_ + .022 * max(0, 1 - (z0 + (z1 - z0) * i / m - zH + .03) / .13), .35) for i in range(m + 1)]; v, f = loft(H); f = [p for p in f if not (bosluk and all(abs(v[i][0]) < bosluk and v[i][1] < cy for i in p))]; bant_v(v, f, no, r)
def eteklik(z, rx, ry, r, serb=.8, z0=None, bosluk=0, kat=.0): etek(z, rx, ry, rk(r), serb, z0, bosluk, kat)
def koni(r, z1, yanlar, no=0, bosluk=0, bant=None, tirtik=0., nn=None):      # omuzdan sarkan örtü: [(yükseklik, yarı en, yarı derinlik)]
    nn = nn or (18, 9)[q]; H = []
    for i, (z, rx, ry) in enumerate(yanlar):
        h = halka((0, cy + .004, z), rx, ry, nn, 2.2)
        if tirtik and i == len(yanlar) - 1: h = [(x, y, zz - tirtik * (j % 2)) for j, (x, y, zz) in enumerate(h)]
        H.append(h)
    for i in range(len(H) - 1):
        v, f = loft(H[i:i + 2]); f = [p for p in f if not (bosluk and all(abs(v[k][0]) < bosluk and v[k][1] < cy for k in p))]; bant_v(v, f, no if no else [10 if p[2] < zH - .01 else 0 for p in v], bant[i % len(bant)] if bant else r, agir=[agr(p[2]) * .8 if not no and p[2] < zH - .01 else 1. for p in v])      # belden aşağısı bacağı izler
# --- alt
al_, ar_ = T['alt'] or (None, None)
if al_ == 'salvar': bacak(rk(ar_), [.03, .052, .06, .055, .014])
elif al_ == 'dar': bacak(rk(ar_), [.016, .018, .017, .014, .012])
elif al_ == 'capri': bacak(rk(ar_), [.02, .024, .026, .024], .6, 1)
elif al_ == 'sort': bacak(rk(ar_), [.02, .026, .034], .3, 1)
elif al_ == 'hakama': eteklik(.09, .215, .17, ar_, .85, zH + .06)
else: bacak(None, 0, ten=1)
adlar = [e[0] for e in T['ek']]
if 'cizme' not in adlar: ayak()
# --- üst
hz, hrx, hry, hr = T['hem']; ur = T.get('ust_renk')
if ur: S.ekle(*loft([kesit(GOV, mrk(z), *XY, n, p + .003, .35) for z, p in zip(zs, pay)]), 0, *rk(ur)); c0 = rk(ur)
elif hr != 'k1': S.ekle(*loft([kesit(GOV, mrk(z), *XY, n, p + .003, .35) for z, p in zip(zs, pay)]), 0, *rk(hr)); c0 = rk(hr)
sk_ = .016 if al_ == 'salvar' else .016 if al_ == 'dar' and hz < .5 else 0
eteklik(hz, hrx + sk_, hry + sk_ * 1.3, hr, .9 if hz < .5 else .75, kat=.0 if hz < .5 else .012 + sk_)
kt, kb_ = T['kol']; KP = dict(genis=GENIS, dar=DAR, kalin=[.03, .045, .05, .05, .045, .036], dolgu=[.02, .034, .042, .048, .05, .046])
if kt == 'tek':      # Iwa: bir kol uzun, öbürü omuzdan çıplak
    KB0 = dict(KOLB); kollar(c0, GENIS, 1., yan='L'); kollar(c0, DAR, .2, yan='R')
else: kollar(c0, KP[kt], kb_)
yk_ = T['yakasi']
if yk_ == 'v': yaka()
elif yk_ in ('dik', 'balikci'):
    py = .017 if yk_ == 'dik' else .011; ust = .72 if yk_ == 'dik' else .82; rb = .052 + py; H = [halka(bo_(t), rb + d, rb + d + .004, nk + 3) for t, d in ((-.34, .040), (-.12, .022), (.16, .004), (ust, .002), (ust + .03, -.006), (ust - .06, -.012))]
    v, f = loft(H); S.ekle(v, f, 0, *(c0 if yk_ == 'balikci' else rk('k2')))
# --- ekler
kabuk = lambda pay_, z0, z1, k, uc=0.: loft(kab(pay_, hd[2] + z0, hd[2] + z1, k, uc), (0, 1))
def orme(E1, bilek, dn, r1, r2, no, m, py):      # kol / bacak sargısı: halka halka iki renk
    a, b = E1; P = [ara(a, b, .16 + .8 * i / m) for i in range(m + 1)]; H = kes_kol(bilek, P, nk, py)
    for i in range(m): v, f = loft(H[i:i + 2]); bant_v(v, f, no, (r1, r2)[i % 2])
for e in T['ek']:
    a_ = e[0]
    if a_ == 'kemer': z0, z1 = zH + e[1], zH + e[2]; r_ = rk(e[3]); kusak(z0, z1, r_[0], r_[1], .036 + sk_ * 1.6 if hz >= .5 else .024 + sk_, fiyonk=len(e) > 4)
    elif a_ == 'serit_on': serit([(0, zB - .02), (0, zB - .18), (0, zH + .12)], .05, 'ffffff', KUMAS2, .012)
    elif a_ == 'atkilik':      # omuzdan inen iki şerit (Genji, Ajisai yakası)
        for s in (-1, 1): serit([(s * .052, zB), (s * .070, zB - .10), (s * .074, zH + .13)], .048, *rk(e[1]), .016)
        S.ekle(*boru([(-.055, by[1] - .045, zB + .005), (-.05, by[1] + .045, zB + .02), (0, by[1] + .068, zB + .024), (.05, by[1] + .045, zB + .02), (.055, by[1] - .045, zB + .005)], ((.022, .012),) * 5, 5, (1, 1)), 0, *rk(e[1]))
    elif a_ in ('havlu',):
        for s in (-1, 1): serit([(s * .056, zB - .005), (s * .074, zB - .10), (s * .078, zB - .24)], .055, *rk(e[1]), .020)
        S.ekle(*boru([(-.058, by[1] - .05, zB + .0), (-.062, by[1] + .03, zB + .018), (0, by[1] + .07, zB + .022), (.062, by[1] + .03, zB + .018), (.058, by[1] - .05, zB + .0)], ((.030, .015),) * 5, 6, (1, 1)), 0, *rk(e[1]))
    elif a_ == 'cowl':      # kalın boyunluk
        H = [halka((0, by[1] + .010 - .012 * k, by[2] + z), rx, ry, (14, 8)[q], 2.) for k, (z, rx, ry) in enumerate(((-.085, .128, .112), (-.040, .138, .120), (.010, .120, .110), (.044, .098, .096), (.052, .076, .078), (.030, .062, .062)))]; v, f = loft(H); bant_v(v, f, 0, e[1])
        if e[2] and not q: v, f = boru([(.05, by[1] - .105, by[2] - .03), (.072, by[1] - .135, by[2] - .15), (.078, by[1] - .125, by[2] - .30)], ((.036, .012), (.040, .012), (.044, .010)), 6, (1, 1)); bant_v(v, f, 0, e[1])
    elif a_ == 'yelek': kl_ = e[4] if len(e) > 4 else .0; govde_kat(zH - .02, zB - .075, .036 + kl_, e[3], e[1], 5); [bant_v(*boru([(s * .088, cy - .135 - kl_, zB - .10), (s * .092, cy - .085 - kl_ * .5, zB - .025), (s * .094, cy + .015, zB + .010), (s * .090, cy + .105 + kl_, zB - .085)], ((.046, .012),) * 4, 6, (1, 1)), 0, e[1]) for s in (-1, 1)]; eteklik(e[2], (hrx if hz < .62 else .17) + .03 + kl_, (hry if hz < .62 else .145) + .03 + kl_, e[1], .5, zH + .0, e[3], .034 + kl_)
    elif a_ == 'kolustu': kollar(rk(e[1]), [x + .008 for x in (GENIS if kt == 'genis' else [.016] * 6)], 1., ten_yok=1)
    elif a_ == 'kanat':
        for s in (-1, 1):
            o_ = Vector(E['L_UpperArm' if s > 0 else 'R_UpperArm']); H = [halka((o_[0] + s * d, o_[1], o_[2] + z), rx, ry, (9, 6)[q]) for d, z, rx, ry in ((-.045, .040, .035, .050), (.0, .040, .062, .062), (.055, .012, .070, .070), (.066, .004, .066, .066))]; v, f = loft(H, (1, 0)); bant_v(v, f, 0, e[1])
    elif a_ in ('tozluk', 'capraz'):
        for s, no in (('L', 7), ('R', 9)): orme((k_(s, 'LowerLeg'), k_(s, 'Foot')), BAC[s], 0, e[1], (e[2] if a_ == 'tozluk' else (rk(ar_) and ar_ or 'k2')), no, (7, 3)[q], .066 if al_ == 'salvar' else .042 if al_ == 'dar' else .028)
    elif a_ == 'kolluk':
        for s, no in (('L', 3), ('R', 5)): orme((k_(s, 'LowerArm'), k_(s, 'Hand')), KOLB[s], 0, e[1], e[2], no, (6, 2)[q], .030 if kt == 'dar' and kb_ == 1. else .019)
    elif a_ == 'cizme':
        for s, no in (('L', 7), ('R', 9)):
            P = [ara(k_(s, 'LowerLeg'), k_(s, 'Foot'), t) for t in (.42, .46, .75, 1.0)]; v, f = loft(kes_kol(BAC[s], P, nk, [.030, .038, .036, .034] if al_ != 'salvar' else [.070, .080, .072, .050])); bant_v(v, f, no, e[1]); f_, t_ = k_(s, 'Foot'), k_(s, 'ToeBase'); x = (f_[0] + t_[0]) / 2
            v, f = loft([[(x + dx * w, y, z) for dx, z in ((-1, 0.), (-1, h * .6), (-.7, h), (.7, h), (1, h * .6), (1, 0.))] for y, w, h in ((f_[1] + .062, .034, .085), (f_[1] - .02, .042, .115), (t_[1] + .01, .050, .070), (t_[1] - .07, .038, .045))], (1, 1)); bant_v(v, f, no, e[1])
    elif a_ == 'onluk':
        KB = BVHTree.FromPolygons([tuple(p) for p in S.v], S.f); alt_ = max(hz + .04, .34); w = []; X = (-.13, -.065, 0, .065, .13); Z = (zB - .16, zH + .14, zH + .06, zH - .06, zH * .55 + alt_ * .45, alt_)
        for zi, z in enumerate(Z):
            for x in X: x2 = x * (.55 if zi == 0 else .85 if zi < 3 else 1.02); h = KB.ray_cast(Vector((x2, -.6, z)), Vector((0, 1, 0)))[0]; w.append((x2, (h[1] if h and h[1] < cy else -.13) - .012, z))
        for zi in range(3, 6):      # kumaş düz iner, iki bacağın arasına çökmez
            y_ = min(w[zi * 5 + j][1] for j in range(5))
            for j in range(5): i = zi * 5 + j; w[i] = (w[i][0], min(w[i][1], y_ + .02 + .03 * abs(j - 2) / 2), w[i][2])
        w = [(x_, y_ - .030, z_) for x_, y_, z_ in w]; S.ekle(w, [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(5) for j in range(4)], 10, *rk(e[1]), agir=[0. if p[2] > zH - .01 else agr(p[2]) * (.9 if hz < .5 else .75) for p in w])
    elif a_ == 'tulum':      # göğüslük + askı
        govde_kat(zH - .03, zH + .12, .030, 0, e[1], 2); KB = BVHTree.FromPolygons([tuple(p) for p in S.v], S.f); w = []
        for z in (zH + .11, zH + .19, zB - .14):
            for x in (-.09, -.03, .03, .09): h = KB.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))[0]; w.append((x, (h[1] if h else -.1) - .010, z))
        S.ekle(w, [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(2) for j in range(3)], 0, *rk(e[1])); [serit([(s * .075, zB - .13), (s * .070, zB - .06), (s * .066, zB - .015)], .026, *rk(e[1]), .012) for s in (-1, 1)]
    elif a_ == 'canta': v, f = loft([halka((.155, cy - .02, zH + z), rx, ry, 6, 4.) for z, rx, ry in ((-.10, .030, .05), (-.02, .036, .055), (.0, .036, .055))], (1, 1)); bant_v(v, f, 0, e[1])
    elif a_ == 'kufe':
        y = cy + .19; v, f = loft([halka((0, y, z), rx, ry, (12, 7)[q], 2.6) for z, rx, ry in ((zH + .06, .10, .075), (zH + .10, .115, .085), (zB - .10, .155, .115), (zB - .075, .165, .125), (zB - .10, .14, .10))], (1, 1)); bant_v(v, f, 0, e[1]); [serit([(s * .078, zB - .02), (s * .092, zB - .12), (s * .10, zH + .16)], .024, '6a4a30', SABIT, .018) for s in (-1, 1)]
        if not q: v, f = loft([halka((dx, y + dy, zB + z), r1, r1, 6) for z, r1 in ((-.10, .05), (-.05, .075), (.0, .02)) for dx, dy in ((0, 0),)], (0, 1)); bant_v(v, f, 0, '6d8f45')
    elif a_ == 'panco': r2 = ('k2', 'e6dcc4') if e[3] else (e[1], e[1]); b_ = [e[1], e[1], r2[0], e[1], r2[1], e[1]] if e[3] else None; L_ = e[2]; zt = zB + .012; koni(e[1], 0, [(zt, .066, .062), (zt - .035, .125, .092), (zt - .075, .205, .130), (zt - .075 - .30 * L_, .250, .168), (zt - .075 - .48 * L_, .268, .182), (zt - .075 - .72 * L_, .285, .196), (zt - .075 - L_, .300, .208)], bant=b_)
    elif a_ == 'pelerin': zt = zB + .02; koni(e[1], 0, [(zt, .070, .066), (zt - .035, .120, .092), (zt - .080, .210, .132), (zB - .30, .262, .178), (zH - .02, .285, .200), (e[2] + .02, .305, .222), (e[2], .306, .223)], bosluk=.045)
    elif a_ == 'omuzluk': zt = zB + .02; koni(e[1], 0, [(zt, .072, .066), (zt - .035, .122, .094), (zt - .085, .206, .130), (zt - .20, .222, .148)])
    elif a_ == 'mino': zt = zB + .02; koni(e[1], 0, [(zt, .070, .064), (zt - .035, .125, .094), (zt - .085, .212, .134), (zt - .24, .262, .180)], tirtik=.05); koni('%02x%02x%02x' % tuple(int(int(e[1][i:i + 2], 16) * .84) for i in (0, 2, 4)), 0, [(zt - .16, .190, .125), (zH + .02, .245, .175), (e[2], .285, .212)], tirtik=.06)
    elif a_ == 'kurk':      # kürk yaka + etek ucu
        nn = (16, 8)[q]
        for z, rx, ry, h_ in ((by[2] - .012, .108, .096, .034), (e[2] + .02, e[3] + .016 + sk_ + .012 * (hz >= .5), e[4] + .016 + sk_ * 1.3 + .012 * (hz >= .5), .034)):
            no = 0 if z > zH else 10; oy = by[1] + .008 if z > zH else (lambda u_z: float(np.interp(z, [p[2] for p in u_z[::-1]], [p[1] for p in u_z[::-1]])))([k_('L', k) for k in ('UpperLeg', 'LowerLeg', 'Foot')]) + .012; H = [[(x * (1 + .05 * ((j + i) % 2)), oy + (y - oy) * (1 + .05 * ((j + i) % 2)), zz + .008 * ((j + i) % 2)) for j, (x, y, zz) in enumerate(halka((0, oy, z + dz), rx + dr, ry + dr, nn, 2.2))] for i, (dz, dr) in enumerate(((-h_, -.010), (-h_ * .4, .020), (h_ * .5, .018), (h_, -.016)))]; v, f = loft(H); w_ = 0. if no == 0 else agr(z) * (.9 if hz < .5 else .75); bant_v(v, f, no, e[1], agir=[w_ if no else 1.] * len(v))
    elif a_ == 'ip':      # Oto'nun kalın bel halatı, arkada / yanda düğüm
        nn = (16, 9)[q]; K_ = kesit(GOV, mrk(zH + .07), *XY, nn, .046, .35); v, f = boru(K_ + [K_[0]], (.021,) * (nn + 1), 6); bant_v(v, f, 0, e[1])
        for s in (-1, 1): v, f = boru([(s * .02 + .04, cy - .15, zH + .07), (s * .05 + .05, cy - .17, zH + .03), (s * .055 + .05, cy - .16, zH - .12)], (.017, .016, .014), 5, (1, 1)); bant_v(v, f, 0, e[1])
    elif a_ == 'tasuki':
        for s in (-1, 1): serit([(s * .066, zB - .02), (0, zB - .16), (-s * .09, zB - .27)], .018, *rk(e[1]), .020)
    elif a_ == 'etekucu':
        oy = (lambda u_z: float(np.interp(hz, [p[2] for p in u_z[::-1]], [p[1] for p in u_z[::-1]])))([k_('L', k) for k in ('UpperLeg', 'LowerLeg', 'Foot')]) + .012; kt_ = .0 if hz < .5 else .012; H = [halka((0, oy, hz + dz), hrx + kt_ + .004, hry + kt_ + .004, n, 2.2) for dz in (-.004, .045)]; w_ = agr(hz) * (.9 if hz < .5 else .75); v, f = loft(H); bant_v(v, f, 10, e[1], agir=[w_] * len(v))
    elif a_ == 'benek' and not q:      # kumaşta iri beyaz desen
        KB = BVHTree.FromPolygons([tuple(p) for p in S.v], S.f); rs = __import__('random').Random(5)
        for i in range(22):
            a = rs.uniform(0, 6.283); z = rs.uniform(max(hz, .15) + .06, zH - .06) if i < 15 else rs.uniform(zH + .22, zB - .12); d = Vector((math.cos(a), math.sin(a), 0)); h, nr, _, _ = KB.ray_cast(Vector((0, cy, z)) + d * .6, -d, .6)
            if not h or abs(h[0]) > .2: continue
            t1 = nr.cross(Vector((0, 0, 1))).normalized(); t2 = nr.cross(t1).normalized(); P = [tuple(h + nr * .006 + (t1 * math.cos(k * 1.2566) + t2 * math.sin(k * 1.2566)) * .017) for k in range(5)]; S.ekle(P, [(0, 1, 2, 3, 4)], 10 if z < zH else 0, *rk(e[1]), agir=[agr(z) * (.9 if hz < .5 else .75) if z < zH else 1.] * 5)
    elif a_ == 'girdap' and not q:      # sırtta Uzumaki girdabı
        KB = BVHTree.FromPolygons([tuple(p) for p in S.v], S.f); c_ = (0, zB - .19); V_ = []
        for i in range(30):
            t = i / 29; a = t * 2.4 * 2 * math.pi; r = .012 + .066 * t
            for dr in (-.007, .007): x, z = (r + dr) * math.cos(a), c_[1] + (r + dr) * math.sin(a); h = KB.ray_cast(Vector((x, .6, z)), Vector((0, -1, 0)))[0]; V_.append((x, (h[1] if h else .1) + .007, z))
        S.ekle(V_, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(29)], 0, *rk(e[1]))
    elif a_ == 'kilic' and not q: v, f = boru([(.165, cy - .22, zH + .13), (.185, cy - .05, zH + .05), (.20, cy + .42, zH - .16)], ((.012, .018),) * 3, 6, (1, 1)); bant_v(v, f, 0, '22222a'); v, f = boru([(.158, cy - .36, zH + .20), (.165, cy - .22, zH + .13)], (.014, .014), 6, (1, 1)); bant_v(v, f, 0, 'c9bfa8')
    # --- baş
    elif a_ == 'sarik':
        v, f = kabuk(.121, .098, .232, 4); bant_v(v, f, 1, e[1]); H = []
        for dz, dr in ((-.030, -.004), (-.012, .018), (.018, .022), (.040, .004)): H.append([(x, y, z + .018 * (y - m[1]) / .12) for x, y, z in halka((0, m[1] + .008, hd[2] + .130 + dz), .116 + dr, .130 + dr, nb)])
        v, f = loft(H); bant_v(v, f, 1, e[1])
        if not q: v, f = boru([(-.09, m[1] - .098, hd[2] + .108), (0, m[1] - .148, hd[2] + .142), (.085, m[1] - .098, hd[2] + .176)], ((.010, .016),) * 3, 5, (1, 1)); bant_v(v, f, 1, e[1])
    elif a_ == 'ense':      # enseden omza inen bez
        H = [[(rx * math.cos(a), m[1] + .02 + ry * math.sin(a), hd[2] + z) for a in np.linspace(-.25, math.pi + .25, (11, 6)[q])] for z, rx, ry in ((.125, .112, .118), (.05, .116, .118), (-.03, .118, .118), (-.10, .135, .125))]; k = len(H[0]); bant_v([p for h in H for p in h], [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(3) for j in range(k - 1)], 1, e[1])
    elif a_ in ('ortu', 'kukuleta'):
        ku = a_ == 'kukuleta'; pr_ = .128 if ku else .114; nn = (18, 10)[q]; H = []
        for z, k in ((-.075, .80), (-.03, .90), (.03, 1.), (.09, 1.02), (.135, .97), (.180, .80), (.215, .52), (.236 + .012 * ku, .10)): H.append(halka((0, m[1] + .012 + (.018 * ku if z > .15 else 0), hd[2] + z), pr_ * k, pr_ * k * 1.13, nn))
        v, f = loft(H, (0, 1)); f = [p for p in f if len(p) > 4 or not all(v[i][1] < m[1] - .030 and abs(v[i][0]) < .094 and hd[2] - .036 < v[i][2] < hd[2] + .137 for i in p)]; bant_v(v, f, 1, e[1])
        if not ku: koni(e[1], 0, [(by[2] + .055, .088, .090), (by[2] - .005, .128, .104), (by[2] - .055, .196, .128), (by[2] - .20, .222, .160)])
    elif a_ == 'basortu': bant_v(*kabuk(.119, .100, .235, 4, .05), 1, e[1]); v, f = boru([(0, hd[1] + .11, hd[2] + .10), (0, hd[1] + .15, hd[2] + .05), (0, hd[1] + .155, hd[2] - .02)], ((.05, .012), (.05, .012), (.03, .006)), 6); bant_v(v, f, 1, e[1])
    elif a_ == 'bandana':
        v, f = kabuk(.116, .104, .230, 4); bant_v(v, f, 1, e[1])
        for s in (-1, 1): v, f = boru([(s * .008, m[1] + .125, hd[2] + .105), (s * .035, m[1] + .155, hd[2] + .075), (s * .045, m[1] + .150, hd[2] + .01)], ((.022, .008), (.022, .007), (.010, .004)), 5, (1, 1)); bant_v(v, f, 1, e[1])
    elif a_ == 'bere': v, f = loft([halka((0, m[1] + .010 + dy, hd[2] + z), r, r * 1.08, nb) for z, r, dy in ((.098, .114, 0), (.128, .117, 0), (.140, .150, .004), (.170, .172, .012), (.205, .150, .018), (.226, .080, .020), (.230, .010, .020))], (0, 1)); bant_v(v, f, 1, e[1])
    elif a_ == 'kova':
        P_ = [(.082, .172, .0), (.094, .168, 0), (.135, .121, 0), (.150, .119, 0), (.178, .115, 0), (.216, .104, 0), (.226, .06, 0), (.228, .006, 0)]; H = [halka((0, m[1] + .008, hd[2] + z), r, r * 1.05, nb) for z, r, _ in P_]
        for i in range(len(H) - 1): v, f = loft(H[i:i + 2], (0, i == len(H) - 2)); bant_v(v, f, 1, e[2] if len(e) > 2 and i in (0, 3) else e[1])
    elif a_ == 'hasir':
        P_ = [(.112, .220, 0), (.118, .224, 0), (.128, .124, 0), (.150, .121, 0), (.200, .108, 0), (.222, .06, 0), (.225, .006, 0)]; H = [halka((0, m[1] + .008, hd[2] + z), r, r * 1.03, nb) for z, r, _ in P_]
        for i in range(len(H) - 1): v, f = loft(H[i:i + 2], (0, i == len(H) - 2)); bant_v(v, f, 1, '6a3a30' if i == 2 else e[1])
    elif a_ == 'kurklu':
        bant_v(*kabuk(.119, .12, .240, 4), 1, 'k2'); nn = (16, 9)[q]; H = [[(x * (1 + .035 * ((j + i) % 2)), m[1] + .008 + (y - m[1] - .008) * (1 + .035 * ((j + i) % 2)), z) for j, (x, y, z) in enumerate(halka((0, m[1] + .008, hd[2] + zz), r, r * 1.1, nn))] for i, (zz, r) in enumerate(((.098, .112), (.106, .138), (.150, .142), (.164, .118)))]; v, f = loft(H); bant_v(v, f, 1, e[1])
        v, f = boru([(0, m[1] + .118, hd[2] + .125), (0, m[1] + .126, hd[2] + .05), (0, m[1] + .100, hd[2] - .035)], ((.088, .020), (.086, .022), (.058, .014)), 8, (1, 1)); bant_v(v, f, 1, e[1])      # arka kulaklık: ense açıkta kalmasın
        for s in (-1, 1): v, f = boru([(s * .112, m[1] + .02, hd[2] + .12), (s * .118, m[1] + .02, hd[2] + .05), (s * .102, m[1] + .01, hd[2] - .012)], ((.030, .020), (.034, .022), (.018, .012)), 6, (1, 1)); bant_v(v, f, 1, e[1])
    elif a_ == 'tenugui': v, f = loft([halka((0, m[1] + .01, hd[2] + z), rx, ry, 8, 5.) for z, rx, ry in ((.212, .070, .052), (.218, .076, .058), (.246, .076, .058), (.252, .070, .052))], (1, 1)); bant_v(v, f, 1, e[1])
    elif a_ == 'sepetbas': v, f = loft([halka((0, m[1] - .005, hd[2] + z), r, r, nb) for z, r in ((-.075, .150), (-.060, .154), (.05, .146), (.15, .134), (.225, .112), (.246, .070), (.250, .006))], (0, 1)); bant_v(v, f, 1, e[1]); [bant_v(*loft([halka((0, m[1] - .005, hd[2] + z), r, r, nb) for z, r in ((zz - .006, rr), (zz + .006, rr))]), 1, '7a6236') for zz, rr in ((.0, .155), (.10, .146), (.19, .130))]
    elif a_ == 'maske':
        y_ = m[1] - .092; v, f = boru([(0, y_ + .030, hd[2] + .026), (0, y_ - .010, hd[2] + .022), (0, y_ - .022, hd[2] + .020)], ((.036, .030), (.030, .026), (.018, .016)), 8, (1, 1)); bant_v(v, f, 1, '5d666c')
        for s in (-1, 1): v, f = boru([(s * .024, y_ + .002, hd[2] + .016), (s * .052, y_ - .004, hd[2] + .006)], (.015, .017), 7, (1, 1)); bant_v(v, f, 1, '8d969b')
        if not q: v, f = loft([kesit(BVHTree.FromPolygons([tuple(p) for p in S.v[:nb * (hb + 1)]], [p for p in F]), (0, m[1], hd[2] + z), *XY, nb, .007, .3) for z in (.024, .040)]); bant_v(v, f, 1, '3a4046')
    elif a_ == 'sakal':
        S.ekle(*loft([kesit(BAS, (0, hd[1] - .035, hd[2] + z), *XY, (9, 6)[q], p, .2) for z, p in ((.045, .004), (.02, .012), (-.004, .016))] + [halka((0, hd[1] - .085, hd[2] - .06), .022, .016, (9, 6)[q]), halka((0, hd[1] - .08, hd[2] - .11), .004, .004, (9, 6)[q])]), 1, 'dedcd6', SABIT)
