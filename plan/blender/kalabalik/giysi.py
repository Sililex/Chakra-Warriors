# koylu.py içinden çalışır: kesit ölçümü, kıyafet parçaları, dışa verme
from mathutils.bvhtree import BVHTree
YAMA_UV = (.977, .04); CIZ = '--resim' in sys.argv; ISTE = [a for a in sys.argv[sys.argv.index('--') + 1:] if a in TIP] or list(TIP)


def bvh(g, ad, kemik=None):
    v, f, k = g[ad]; F = [p for p, _ in f if kemik is None or sum(k[i] in kemik for i in p) * 2 > len(p)]; return BVHTree.FromPolygons([tuple(p) for p in v], F)


def kesit(B, c, e1, e2, n, pay=0., r=.45, yedek=.05, faz=0.):
    """c çevresinde n yönden dıştan içe ışın: gövdenin gerçek kesiti + kumaş payı"""
    c, e1, e2 = Vector(c), Vector(e1), Vector(e2); R = []
    for i in range(n):
        a = 2 * math.pi * i / n + faz; d = e1 * math.cos(a) + e2 * math.sin(a); h = B.ray_cast(c + d * r, -d, r)[0]; R.append((h - c).length if h else None)
    d = [x for x in R if x]; o = sorted(d)[len(d) // 2] if d else yedek; R = [min(x if x else o, o * 1.9) for x in R]
    return [tuple(c + (e1 * math.cos(2 * math.pi * i / n + faz) + e2 * math.sin(2 * math.pi * i / n + faz)) * (R[i] + pay)) for i in range(n)]


def kes_kol(B, P, n, pay):      # kemik boyunca kesitler
    H = []
    for i, p in enumerate(P):
        t = (Vector(P[min(i + 1, len(P) - 1)]) - Vector(P[max(i - 1, 0)])).normalized(); a = Vector((0, 1, 0)); a = (a - t * a.dot(t)).normalized(); b = t.cross(a); H.append(kesit(B, p, b, a, n, pay[i] if hasattr(pay, '__len__') else pay, .16))
    return H


ara = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b)); XY = ((1, 0, 0), (0, 1, 0))


def kur(ad, q):      # q = 0 yakın, 1 uzak
    T = TIP[ad]; VID = ad.split('/')[0] if '/' in ad else 'konoha'; g_ = T['giysi']; E, g, _ = beden(T['beden']); S = Kisi(); n = (12, 8)[q]; nk = (8, 5)[q]; u_ = (0., .5)[T['beden'] == 'fem']; kad = T['beden'] == 'fem'
    GOV = bvh(g, 'Body', {'C_Hips', 'C_Spine', 'C_Chest', 'C_UpperChest', 'C_Neck', 'L_Shoulder', 'R_Shoulder', *(f'{s}_Bust{i}' for s in 'LR' for i in (1, 2))}); BAS = bvh(g, 'Face'); hd, by = Vector(E['C_Head']), Vector(E['C_Neck']); zH, zB = E['C_Hips'][2], E['C_Neck'][2]; mrk = lambda z: (0, E['C_Spine'][1] + .004, z)
    # --- baş: dıştan ölçülen kapalı kabuk; ön yüzler çizilmiş yüzü taşır
    m = (0, hd[1] + .005, hd[2] + .085); nb, hb = (16, 10)[q], (11, 6)[q]; v = []
    for i in range(hb + 1):
        t = math.pi * (.03 + .94 * i / hb); e = [(math.sin(t) * math.cos(2 * math.pi * j / nb - math.pi / 2), math.sin(t) * math.sin(2 * math.pi * j / nb - math.pi / 2), -math.cos(t)) for j in range(nb)]; s = []
        for d in e: d = Vector(d); h = BAS.ray_cast(Vector(m) + d * .4, -d, .4)[0]; s.append((h - Vector(m)).length if h else None)
        o = [x for x in s if x]; o = sum(o) / len(o) if o else .085; v += [tuple(Vector(m) + Vector(d) * (r or o)) for d, r in zip(e, s)]
    F = [(i * nb + j, i * nb + (j + 1) % nb, (i + 1) * nb + (j + 1) % nb, (i + 1) * nb + j) for i in range(hb) for j in range(nb)] + [tuple(range(nb - 1, -1, -1)), tuple(range(hb * nb, hb * nb + nb))]; on = [p for p in F if sum(v[i][1] for i in p) / len(p) < m[1] - .012 and len(p) == 4]; ar = [p for p in F if p not in on]
    S.ekle(v, [p for p in on if not (T['sac'] and sum(v[i][2] for i in p) / len(p) > hd[2] + .150)], 1, 'ffffff', TEN, uv=[(u_ + .5 * (.5 + p[0] / .26), .5 + (p[2] - hd[2] - .075) / .26) for p in v]); sac_ = [p for p in F if T['sac'] and (p in on and sum(v[i][2] for i in p) / len(p) > hd[2] + .150 or p in ar and (sum(v[i][2] for i in p) / len(p) > hd[2] + .155 or sum(v[i][1] for i in p) / len(p) > m[1] + .012 and sum(v[i][2] for i in p) / len(p) > hd[2] + .03))]; S.ekle(v, [p for p in ar if p not in sac_], 1, TENR, TEN); S.ekle([tuple(Vector(m) + (Vector(p) - Vector(m)) * 1.012) for p in v], sac_, 1, 'c8c8c8', SAC) if sac_ else None
    S.ekle(*loft([kesit(BAS if z > hd[2] - .01 else GOV, (0, by[1] + (hd[1] - by[1]) * t + .004, z), *XY, nk, 0, .1, .05) for t, z in ((0, by[2] - .03), (.5, (by[2] + hd[2]) / 2), (1, hd[2] + .02))]), 1, TENR, TEN)
    # --- saç
    if T['sac']:
        y, a = SACLAR[T['sac'][0]]; o = yap('sac', a[0], a[1]); sade(o, (430, 130)[q], (.0095, .016)[q]); mb_ = Vector(m); w = [mb_ + (Vector(p.co) + hd - mb_) * (1.09 if T['sac'][0] in ('AvatarSample_A', 'AvatarSample_C') else 1.055) for p in o.data.vertices]; z0, z1 = min(p[2] for p in w), max(p[2] for p in w)
        if any(e[0] in ('sarik', 'basortu', 'bandana', 'bere', 'kova', 'hasir', 'kurklu') for e in T.get('ek', ())) or T.get('kasa') or T.get('basortu'):      # başlığın altında kalan saç dışarı fırlamaz
            for i, p in enumerate(w):
                if p[2] > hd[2] + .085: d_ = p - mb_; r_ = .098 if p[2] > hd[2] + .11 else .104; w[i] = mb_ + d_ * min(1., r_ / max(d_.length, 1e-4))
        if not (any(e[0] in ('sarik', 'basortu', 'bandana', 'bere', 'kova', 'hasir', 'kurklu', 'ortu') for e in T.get('ek', ())) or T.get('kasa') or T.get('basortu')): S.ekle(*loft([halka((0, m[1] + .004 + dy, hd[2] + z), r, r * 1.10, nb) for z, r, dy in ((.112, .0955, .012), (.150, .0965, .006), (.185, .086, .002), (.212, .060, 0), (.224, .010, 0))], (0, 1)), 1, 'b4b4b4', SAC)      # tutamların arasından alın görünmesin
        S.ekle(w, [tuple(p.vertices) for p in o.data.polygons], 1, 'ffffff', SAC, kose_renk=[(*((.62 + .38 * ss_((p[2] - z0) / (z1 - z0))),) * 3, SAC) for p in w]); bpy.data.objects.remove(o)
    kab = lambda pay, z0, z1, k, uc=0.: [[tuple(Vector((m[0], m[1] + .01, z0 + (z1 - z0) * i / k)) + Vector((math.cos(2 * math.pi * j / nb), math.sin(2 * math.pi * j / nb) * 1.12, 0)) * (pay * math.sqrt(max(1 - ((i / k) ** 2.2) * (1 - uc), .0)))) for j in range(nb)] for i in range(k + 1)]
    if T.get('topuz'): c = (0, hd[1] + .13, hd[2] + .17); S.ekle(*loft([halka((c[0], c[1] + dy, c[2] + dz), r, r * .9, (8, 5)[q]) for dy, dz, r in ((-.01, -.045, .02), (0, -.02, .045), (.004, .012, .047), (.004, .04, .022))], (1, 1)), 1, 'e8e8e8', SAC); S.ekle(*boru([(-.085, c[1] + .005, c[2] - .012), (.085, c[1] + .005, c[2] + .012)], (.006, .006), 4), 1, 'b8472f', SABIT)
    if T.get('basortu'): S.ekle(*loft(kab(.122, hd[2] + .105, hd[2] + .235, 4, .05), (0, 1)), 1, 'f2ece0', KUMAS2); S.ekle(*boru([(0, hd[1] + .11, hd[2] + .10), (0, hd[1] + .155, hd[2] + .05), (0, hd[1] + .16, hd[2] - .02)], ((.05, .012), (.05, .012), (.03, .006)), 6), 1, 'e2dac8', KUMAS2)
    if T.get('bant'): S.ekle(*loft([kesit(BVHTree.FromPolygons([tuple(p) for p in S.v], S.f), (0, m[1], z), *XY, nb, .006, .3) for z in (hd[2] + .105, hd[2] + .135)]), 1, 'f4f1ea', SABIT)
    if T.get('kasa'): c = (0, hd[1] + .01, hd[2]); S.ekle(*loft([halka((c[0], c[1], c[2] + z), r, r, nb) for z, r in ((.108, .245), (.114, .25), (.165, .155), (.215, .06), (.235, .004))]), 1, 'cfa865', SABIT); S.ekle(*loft([halka((c[0], c[1], c[2] + z), r, r, nb) for z, r in ((.108, .245), (.15, .12))]), 1, '7d6236', SABIT)
    if T.get('sakal'):
        S.ekle(*loft([kesit(BAS, (0, hd[1] - .035, hd[2] + z), *XY, (9, 6)[q], p, .2) for z, p in ((.045, .004), (.02, .012), (-.004, .016))] + [halka((0, hd[1] - .085, hd[2] - .06), .022, .016, (9, 6)[q]), halka((0, hd[1] - .08, hd[2] - .11), .004, .004, (9, 6)[q])]), 1, 'dedcd6', SABIT)
        S.ekle(*loft(kab(.104, hd[2] + .06, hd[2] + .16, 3, .75)), 1, 'd8d6d0', SABIT)
    # --- gövde
    c0, c1 = ('ffffff', KUMAS), ('ffffff', KUMAS2); zs = [zH - .05, zH + .03, zH + .10, zH + .17, (zH + zB) / 2 + .10, zB - .10, zB - .045, zB - .005][::(1, 1)[q]]; pay = [.014, .012, .012, .013, .014, .016, .014, .012]
    G = [kesit(GOV, mrk(z), *XY, n, p, .35) for z, p in zip(zs, pay)]; S.ekle(*loft(G), 0, *c0); YU = BVHTree.FromPolygons(*(lambda V_, F_: ([tuple(p) for p in V_], F_))(*loft(G)))
    def serit(P, en, renk, yuva, kal=.006):
        P = [ara(P[i], P[i + 1], j / 3) for i in range(len(P) - 1) for j in range(3)] + [P[-1]] if not q else P      # göğüs yüzeyine oturan bant (yaka, önlük askısı)
        W = []
        for x, z in P: h = YU.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))[0]; W.append((x, (h[1] if h else W[-1][1] if W else -.09) - kal, z))
        V_ = [];
        for i, p in enumerate(W): t = (Vector(W[min(i + 1, len(W) - 1)]) - Vector(W[max(i - 1, 0)])).normalized(); k = t.cross(Vector((0, -1, 0))).normalized() * en / 2; V_ += [tuple(Vector(p) - k), tuple(Vector(p) + k)]
        S.ekle(V_, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(W) - 1)], 0, renk, yuva)
    yaka = lambda renk='f3efe6', y=SABIT: [serit([(s * .052, zB + .002), (s * .046, zB - .05), (s * .012, zB - .135), (-s * .03, zB - .20)], .034, renk, y, .013 + .004 * (s > 0)) for s in (-1, 1)]
    def kusak(z0, z1, renk='ffffff', y=KUMAS2, p=.022, fiyonk=0):
        S.ekle(*loft([kesit(GOV, mrk(z), *XY, n, p + b, .35) for z, b in ((z0, -.006), (z0 + .004, .004), (z1 - .004, .004), (z1, -.006))]), 0, renk, y)
        if fiyonk and not q: S.ekle(*loft([halka((0, mrk(0)[1] + .135, z), rx, ry, 6) for z, rx, ry in ((z0 - .02, .05, .02), (z0 + .02, .075, .038), (z1, .075, .038), (z1 + .02, .05, .02))], (1, 1)), 0, renk, y)
    # --- etek / bacak
    k_ = lambda s, p: Vector(E[f'{s}_{p}']); BAC = {s: bvh(g, 'Body', {f'{s}_UpperLeg', f'{s}_LowerLeg', f'{s}_Foot'}) for s in 'LR'}; KOLB = {s: bvh(g, 'Body', {f'{s}_UpperArm', f'{s}_LowerArm', f'{s}_Hand'}) for s in 'LR'}
    agr = lambda z: max(0., min((zH - z) / .16, 1.)) * (1. - .28 * max(0., min((.50 - z) / .42, 1.)))      # etek ve üstündeki her kat bacağı aynı oranda izler
    def etek(zson, rx, ry, renk=c0, serbest=.8, z0=None, bosluk=0, kat=0., alt=None):
        z0 = z0 or zH + .08; H = [kesit(GOV, mrk(z0), *XY, n, .015 + kat, .35)]; h1 = kesit(GOV, mrk(zH - .02), *XY, n, .022 + kat, .35); H.append(h1); mm = max(2, (4, 2)[q])
        for i in range(1, mm + 1): t = i / mm; z = zH - .02 + (zson - zH + .02) * t; u_z = [k_('L', k) for k in ('UpperLeg', 'LowerLeg', 'Foot')]; yb = float(np.interp(z, [p[2] for p in u_z[::-1]], [p[1] for p in u_z[::-1]])); hd_ = halka((0, yb + .012, z), rx + kat, ry + kat, n, 2.2); H.append([ara((a[0], a[1], z), b, t ** .8) for a, b in zip(h1, hd_)])
        v, f = loft(H); w = [0. if p[2] > zH - .01 else agr(p[2]) * serbest for p in v]
        if bosluk: f = [p for p in f if not all(abs(v[i][0]) < bosluk and v[i][1] < 0 for i in p[:4])]      # önü açık palto
        S.ekle(v, f, 10, *renk, agir=w)
        if alt and not q: j = len(v) - n; oy = sum(p[1] for p in v[j:]) / n; S.ekle([(p[0] * k2, oy + (p[1] - oy) * k2, p[2] + dz) for dz, k2 in ((.055, 1.03), (-.003, 1.045)) for p in v[j:]], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 10, *alt, agir=[w[j]] * (2 * n))
    def bacak(renk, pay_, diz=1., ten=0):      # diz: paça nereye kadar (1 = bilek); ten: altı çıplak
        for s in 'LR':
            a, b, c = k_(s, 'UpperLeg'), k_(s, 'LowerLeg'), k_(s, 'Foot'); no = (6, 7) if s == 'L' else (8, 9); P = [ara(a, b, .08), ara(a, b, .5), tuple(b), ara(b, c, .45), ara(b, c, 1.03)]; pp = [(no[0], 1.), (no[0], 1.), (no[1], .5), (no[1], 1.), (no[1], 1.)]; H = kes_kol(BAC[s], P, nk, 0.); H = [[tuple(Vector(c0_).lerp(Vector(p_), .80)) for p_ in h_] if i_ < 2 and not renk else h_ for i_, (h_, c0_) in enumerate(zip(H, P))]      # eteğin altındaki uyluk ince: yürürken kumaşı delmesin
            if ten: S.ekle(*loft(H), [p for p, _ in pp for _ in range(nk)], TENR, TEN, agir=[w for _, w in pp for _ in range(nk)])
            if renk: m_ = {1.: 5, .6: 4, .3: 3}[diz]; H2 = kes_kol(BAC[s], P[:m_], nk, pay_); S.ekle(*loft(H2), [p for p, _ in pp[:m_] for _ in range(nk)], *renk, agir=[w for _, w in pp[:m_] for _ in range(nk)])
    def ayak(renk='5b4632'):
        for s in 'LR':
            f, t = k_(s, 'Foot'), k_(s, 'ToeBase'); no = 7 if s == 'L' else 9; x = (f[0] + t[0]) / 2; y0, y1 = f[1] + .055, t[1] - .075
            if not q: S.ekle(*loft([[(x + dx * w, y, z) for dx, z in ((-1, .012), (-.8, h), (.8, h), (1, .012))] for y, w, h in ((y0, .026, .05), (f[1], .034, .085), (t[1] + .02, .042, .05), (y1 + .01, .032, .028))], (1, 1)), no, TENR, TEN)
            S.ekle(*loft([[(x + dx * w, y, z) for dx, z in ((-1, 0.), (-1, h), (1, h), (1, 0.))] for y, w, h in ((y0 + .008, .034, .018 + .05 * q), (t[1] + .02, .047, .016 + .03 * q), (y1, .036, .015))], (1, 1)), no, renk, SABIT)
    # --- kollar: üst / ön kol tek boru, dirsek halkası yarı döner; el
    def kollar(renk, R, boyu=1., acik=0, yan='LR', ten_yok=0):      # R: kumaş payı [omuz, üst, dirsek, ön, bilek]
        for s in yan:
            a, b, c = k_(s, 'UpperArm'), k_(s, 'LowerArm'), k_(s, 'Hand'); no = (2, 3) if s == 'L' else (4, 5); ic = Vector((math.copysign(.062, a[0]), 0, .004)); P = [tuple(a - ic), ara(a, b, .28), ara(a, b, .68), tuple(b), ara(b, c, .5), ara(b, c, .97)]; pp = [(no[0], .35), (no[0], 1.), (no[0], 1.), (no[1], .5), (no[1], 1.), (no[1], 1.)]
            m_ = {1.: 6, .75: 5, .4: 3, .2: 2}[boyu]; 
            if (acik or boyu < 1.) and not ten_yok: H = kes_kol(KOLB[s], P[1:], (6, 5)[q], 0.); r_ = (6, 5)[q]; S.ekle(*loft(H), [p for p, _ in pp[1:] for _ in range(r_)], TENR, TEN, agir=[w for _, w in pp[1:] for _ in range(r_)])
            H = kes_kol(KOLB[s], P[:m_], nk, R[:m_]); S.ekle(*loft(H, (1, 0)), [p for p, _ in pp[:m_] for _ in range(nk)], *renk, agir=[w for _, w in pp[:m_] for _ in range(nk)])
            if ten_yok: continue
            d = (c - b).normalized(); on_ = Vector((0, -1, 0)); on_ = (on_ - d * on_.dot(d)).normalized(); ya = d.cross(on_); h = [[tuple(c + d * t + on_ * (ox + r1 * math.cos(2 * math.pi * j / 6)) + ya * r2 * math.sin(2 * math.pi * j / 6)) for j in range(6)] for t, r1, r2, ox in ((-.012, .026, .019, 0), (.045, .040, .015, .004), (.10, .034, .013, .004), (.15, .012, .009, 0.))]
            S.ekle(*loft(h if not q else h[::2] + h[-1:], (0, 1)), no[1], TENR, TEN)
            if not q: S.ekle(*boru([tuple(c + d * .02 + on_ * .03), tuple(c + d * .06 + on_ * .058), tuple(c + d * .092 + on_ * .06)], (.013, .011, .006), 5), no[1], TENR, TEN)
    GENIS = [.012, .022, .032, .045, .058, .066]; DAR = [.010, .012, .012, .012, .012, .013]
    if g_ in ('kimono', 'onluk'):
        etek(.075 if g_ == 'kimono' else .24, .155, .135, alt=('b9b2a4', KUMAS2) if g_ == 'kimono' else None); kollar(c0, GENIS, .75 if g_ == 'onluk' else 1.); yaka(); kusak(zH + .09, zH + .215, fiyonk=1); bacak(None, 0, ten=1) if g_ == 'onluk' else None; ayak()
        if g_ == 'onluk':      # beyaz önlük: etek önünün üstünde ikinci kat
            w = []; X = (-.13, -.065, 0, .065, .13); Z = (zH + .1, zH, .72 * zH, .42 * zH); KB = BVHTree.FromPolygons([tuple(p) for p in S.v], [p for p in S.f])
            for z in Z:
                for x in X: h = KB.ray_cast(Vector((x * (1.05 if z < zH else .8), -.6, z)), Vector((0, 1, 0)))[0]; w.append((x * (1.05 if z < zH else .8), (h[1] if h else -.12) - .014, z))
            w = [(x_, y_ - .018, z_) for x_, y_, z_ in w]; S.ekle(w, [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(3) for j in range(4)], 10, 'f4f0e6', SABIT, agir=[0. if p[2] > zH - .01 else agr(p[2]) * .8 for p in w])
    elif g_ == 'yukata': etek(.27, .15, .13, alt=('c8c0b0', KUMAS2)); kollar(c0, GENIS); yaka('e9e4d8'); kusak(zH + .055, zH + .115); bacak(None, 0, ten=1); ayak()
    elif g_ == 'etek': etek(.44, .185, .16, c1, .7, kat=.012); kollar(c0, DAR, .4); yaka(); kusak(zH + .085, zH + .12, '6b4a34', SABIT, .018); bacak(None, 0, ten=1); ayak('7a4a34')
    elif g_ == 'happi': bacak(c1, [.02, .022, .022, .018, .008]); ayak(); kollar(c0, [.012, .02, .028, .034, .036, .036], .75); etek(zH - .15, .185, .155, c0, .7, kat=.014); yaka('2f3138', SABIT); kusak(zH + .06, zH + .10, 'efe9dc', SABIT, .034)
    elif g_ == 'haori':
        etek(.20, .145, .125, c1); kollar(c0, GENIS); yaka('e9e4d8'); kusak(zH + .055, zH + .11, '4a4038', SABIT); bacak(None, 0, ten=1); ayak(); etek(.40, .185, .165, c0, .6, zB - .12, .075, .012)
        [S.ekle(*boru([(s * .062, -.115 + mrk(0)[1], zB - .10), (s * .075, -.125 + mrk(0)[1], zH), (s * .082, -.165 + mrk(0)[1], .42)], ((.016, .008),) * 3, 4), 10, 'd9d2c2', SABIT, agir=[0.] * 8 + [.45] * 4) for s in (-1, 1)]
    elif g_ == 'cocuk': bacak(c1, [.02, .024, .03, .03, .03], .3, 1); ayak(); kollar(c0, DAR, .4); etek(zH - .08, .165, .14, c0, .6, kat=.012); kusak(zH - .02, zH + .012, '5a4632', SABIT)
    elif g_ == 'ozel': exec(OZEL, {**globals(), **locals()})
    exec(ARAC, {**globals(), **locals()})
    if T.get('sirt'):      # sırtta bohça
        y = mrk(0)[1] + .20; y_o = -.11 - .045 * any(e[0] in ('yelek', 'panco', 'pelerin', 'mino', 'kolustu') for e in T.get('ek', ())); y += .05 * (y_o < -.12); S.ekle(*loft([halka((0, y, z), rx, ry, (10, 6)[q], 3.) for z, rx, ry in ((zB - .42, .10, .06), (zB - .36, .16, .095), (zB - .18, .165, .10), (zB - .10, .10, .06))], (1, 1)), 0, '5d7a58', SABIT); None if y_o < -.12 else S.ekle(*boru([(-.09, y_o, zB - .16), (-.05, .02, zB + .035), (0, y - .05, zB - .06)], ((.02, .008),) * 3, 4), 0, '4a6246', SABIT); None if y_o < -.12 else S.ekle(*boru([(.09, y_o, zB - .16), (.05, .02, zB + .035), (0, y - .05, zB - .06)], ((.02, .008),) * 3, 4), 0, '4a6246', SABIT)
    if T.get('baston') and not q: h = k_('R', 'Hand') + Vector((-.01, -.05, -.09)); S.ekle(*boru([(h[0], h[1], h[2] + .10), tuple(h), (h[0], h[1] - .02, .02)], (.013, .012, .009), 5, (1, 1)), 5, '6b4a2c', SABIT)
    # --- iş araçları (yalnız işi olan kişide görünür: gölgelendirici har koduna göre açar); yön: aşağıdan öne açı, ön kol + omuz dönüşünden sonra yerine gelir
    if not T.get('kucuk') and not q:
        el_ = k_('R', 'Hand') + Vector((-.005, -.03, -.075)); yn_ = lambda d: Vector((0, -math.sin(math.radians(d)), -math.cos(math.radians(d))))
        u = yn_(-50); S.ekle(*boru([tuple(el_ - u * .42), tuple(el_ + u * .62)], (.013, .013), 5, (1, 1)), 11, '8a6a45', SABIT); S.ekle(*boru([tuple(el_ + u * .58), tuple(el_ + u * .72), tuple(el_ + u * .98)], ((.03, .03), (.05, .035), (.12, .045)), 8, (1, 1)), 11, 'b79a58', SABIT)
        u = yn_(92); w = yn_(182); S.ekle(*boru([tuple(el_ - u * .06), tuple(el_ + u * .30)], (.013, .012), 5, (1, 1)), 12, '7a5636', SABIT); S.ekle(*boru([tuple(el_ + u * .29 - w * .07), tuple(el_ + u * .29 + w * .07)], (.03, .03), 6, (1, 1)), 12, '5b6166', SABIT)
        u = yn_(-62); S.ekle(*boru([tuple(el_ - u * .10), tuple(el_ + u * .42)], (.011, .010), 5, (1, 1)), 13, '8a6a45', SABIT); S.ekle(*boru([tuple(el_ + u * .41), tuple(el_ + u * .47)], ((.035, .035), (.05, .05)), 7, (1, 1)), 13, '6a4a30', SABIT)
    # şemsiye (parça 14): sağ el önde, sap dik; bez rengi ikinci kumaş yuvasından
    if not T.get('kucuk'):
        el_ = k_('R', 'Hand') + Vector((-.005, -.03, -.075)); u = Vector((0, -math.sin(math.radians(65)), -math.cos(math.radians(65)))); e2 = u.cross(Vector((1, 0, 0))); nd = (10, 6)[q]; RS = .60
        S.ekle(*boru([tuple(el_ - u * .10), tuple(el_ + u * .92)], (.011, .011), (5, 3)[q], (1, 1)), 14, '4a3a2e', SABIT); H = [[tuple(el_ + u * z + (Vector((1, 0, 0)) * math.cos(2 * math.pi * i / nd) + e2 * math.sin(2 * math.pi * i / nd)) * RS * k) for i in range(nd)] for z, k in ((.66, 1.), (.80, .62), (.88, .24), (.90, .02))]
        S.ekle(*loft(H), 14, 'ffffff', KUMAS2); S.ekle(*loft([[tuple(Vector(p) - u * .012) for p in h] for h in H[1::-1]] ), 14, '8a8378', KUMAS2)
    # --- duruş ve boy
    J = dict(kalca=E['C_Hips'], boyun=E['C_Neck'], omuz_l=E['L_UpperArm'], dirsek_l=E['L_LowerArm'], omuz_r=E['R_UpperArm'], dirsek_r=E['R_LowerArm'], bacak_l=E['L_UpperLeg'], diz_l=E['L_LowerLeg'], bacak_r=E['R_UpperLeg'], diz_r=E['R_LowerLeg']); v = np.array(S.v); par = np.array(S.p)
    if T.get('kambur'):
        def eg(p, a, z0, y0): r = math.radians(a); d = p - np.array([0, y0, z0]); k = np.clip(d[:, 2] / .15, 0, 1); c, s = np.cos(r * k), np.sin(r * k); return np.c_[p[:, 0], y0 + d[:, 1] * c - d[:, 2] * s, z0 + d[:, 1] * s + d[:, 2] * c]
        ust = np.isin(par, (0, 1, 2, 3, 4, 5)) & (v[:, 2] > zH) | np.isin(par, (2, 3, 4, 5)); v[ust] = eg(v[ust], 20, zH + .02, 0.); jj = np.array([J[k] for k in J]); i_ = [i for i, k in enumerate(J) if k[:2] in ('bo', 'om', 'di') and not k.startswith('diz')]; jj[i_] = eg(jj[i_], 20, zH + .02, 0.); J = dict(zip(J, map(tuple, jj)))
    if T.get('bas'): c = np.array(J['boyun']); v[par == 1] = c + (v[par == 1] - c) * T['bas']
    b = T.get('boy', 1.); S.v = [tuple(p) for p in v * b]; return S, {k: [round(float(p[0] * b), 4), round(float(p[2] * b), 4), round(float(-p[1] * b), 4)] for k, p in J.items()}


ss_ = lambda t: (lambda x: x * x * (3 - 2 * x))(min(max(t, 0.), 1.))
bpy.ops.wm.read_factory_settings(use_empty=True); SACLAR = {}
for ad_ in {T['sac'][0] for k, T in TIP.items() if T['sac'] and k in ISTE}:      # saçlar: kaynak karakterin başına göre köşeler
    y, a = ac(ad_); h_ = np.array(a.matrix_world @ a.pose.bones['J_Bip_C_Head'].head); V_, F_ = [], []
    for o in y:
        if o.type == 'MESH' and o.name.startswith('Hair') and o.vertex_groups: v, f, k = ornek(o); F_ += [tuple(i + len(V_) for i in p) for p, _ in f]; V_ += (v - h_).tolist()
    SACLAR[ad_] = (None, (V_, F_))
    for o in y: bpy.data.objects.remove(o)


# --- yüz atlası: solda erkek, sağda kadın; zemin ten rengi, köşede beyaz yama
def oku(d): im = bpy.data.images.load(d, check_existing=False); a = np.array(im.pixels[:], 'f4').reshape(im.size[1], im.size[0], 4); bpy.data.images.remove(im); return a


AT = np.ones((512, 1024, 4), 'f4'); TENS = {}
for i, c in enumerate(('masc', 'fem')):
    d = K + f'_tmp/kalabalik/yuz_{c}{os.getpid() if KOYLER else ""}.png'; yuz_resmi(c, d); a = oku(d); p = a[150:190, 200:312]; ten = np.median(p[p[..., 3] > .9][:, :3], 0); TENS[c] = ten; AT[:, i * 512:i * 512 + 512, :3] = a[..., :3] * a[..., 3:] + ten * (1 - a[..., 3:])
ten = TENS['masc']; AT[:, 512:, :3] = np.clip(AT[:, 512:, :3] * (ten / TENS['fem']), 0, 1); AT[:48, 976:, :3] = 1.; TENR = ''.join('%02x' % int(round(float(x) * 255)) for x in ten)
im = bpy.data.images.new('yuz', 1024, 512); im.pixels[:] = AT.ravel(); im.filepath_raw = OUT + 'yuz.png'; im.file_format = 'PNG'; im.save() if not KOYLER else None; print('ten', TENR)
EK = {}; NES = []
for ad in ISTE:
    for q in (0, 1):
        S, J = kur(ad, q); o = S.nesne(ad + '_ab'[q * 1] if 0 else f'{ad}_{"ab"[q]}'); bpy.context.view_layer.objects.active = o
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces) if 0 else None; bm.to_mesh(o.data); bm.free(); NES.append(o); print('KOYLU', o.name, 'üçgen', sum(len(p.vertices) - 2 for p in o.data.polygons), 'köşe', len(o.data.vertices), flush=True)
    EK[ad] = J
for kv in KOYLER: os.makedirs(OUT + kv, exist_ok=True); json.dump({a.split('/')[1]: j for a, j in EK.items() if a.startswith(kv + '/')}, open(OUT + kv + '/eklem.json', 'w'))
if not KOYLER and os.path.exists(OUT + 'eklem.json'): EK = {**json.load(open(OUT + 'eklem.json')), **EK}
if not KOYLER: json.dump(EK, open(OUT + 'eklem.json', 'w'))
mt = bpy.data.materials.new('kalabalik'); mt.use_nodes = True
for o in NES: o.data.materials.clear(); o.data.materials.append(mt); o.data.color_attributes.active_color_index = 0
for ad in ISTE:
    os.makedirs(os.path.dirname(OUT + ad), exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in NES:
        if o.name[:-2] == ad: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=OUT + ad + '.glb', use_selection=True, export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_yup=True, export_animations=False, export_skins=False, export_materials='EXPORT')
if CIZ:      # kontrol resmi: örnek boyalarla ön + arka
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        if o not in NES: bpy.data.objects.remove(o)
    BOYA = [('3f6f8f', 'c9563c', '3a2a20'), ('b8674f', 'f0e6d2', '2a2320'), ('7b9a5a', '34495e', '6b4326'), ('8a5a83', 'd8b25a', '1f1f26'), ('4a5f7a', '8b6b4a', '4a3524'), ('6d5a48', 'b9a27c', '2b2522'), ('5a6a5c', '3b3f45', 'cfcac0'), ('d08a3c', '4a5d73', '3b2a1c')]
    for i, ad in enumerate(ISTE):
        i %= 8
        for q in (0, 1):
            o = bpy.data.objects[f'{ad}_{"ab"[q]}']; o.location = (i * .95 - (min(len(ISTE), 8) - 1) * .475, 0, 0); o.hide_render = q == 1; b = BOYA[list(TIP).index(ad) % 8]; m = bpy.data.materials.new(ad); m.use_nodes = True; nt = m.node_tree; N, L_ = nt.nodes.new, nt.links.new; nt.nodes.clear()
            vc = N('ShaderNodeVertexColor'); vc.layer_name = 'Col'; tx = N('ShaderNodeTexImage'); tx.image = im; uv = N('ShaderNodeUVMap'); uv.uv_map = 'uv0'; L_(uv.outputs[0], tx.inputs[0]); mu = N('ShaderNodeMixRGB'); mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; L_(vc.outputs[0], mu.inputs[1]); L_(tx.outputs[0], mu.inputs[2])
            r = N('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements; e[0].color = lin(b[0]) + (1,); e[1].position = .3; e[1].color = lin(b[1]) + (1,); x = e.new(.5); x.color = lin(b[2]) + (1,); x = e.new(.7); x.color = (1, 1, 1, 1); L_(vc.outputs[1], r.inputs[0]); m2 = N('ShaderNodeMixRGB'); m2.blend_type = 'MULTIPLY'; m2.inputs[0].default_value = 1; L_(mu.outputs[0], m2.inputs[1]); L_(r.outputs[0], m2.inputs[2])
            d = N('ShaderNodeBsdfDiffuse'); s2 = N('ShaderNodeShaderToRGB'); L_(d.outputs[0], s2.inputs[0]); r2 = N('ShaderNodeValToRGB'); r2.color_ramp.interpolation = 'CONSTANT'; r2.color_ramp.elements[0].color = (.42, .44, .55, 1); r2.color_ramp.elements[1].position = .25; r2.color_ramp.elements[1].color = (1, 1, 1, 1); L_(s2.outputs[0], r2.inputs[0]); m3 = N('ShaderNodeMixRGB'); m3.blend_type = 'MULTIPLY'; m3.inputs[0].default_value = 1; L_(m2.outputs[0], m3.inputs[1]); L_(r2.outputs[0], m3.inputs[2]); em = N('ShaderNodeEmission'); L_(m3.outputs[0], em.inputs[0]); ou = N('ShaderNodeOutputMaterial'); L_(em.outputs[0], ou.inputs[0]); o.data.materials.clear(); o.data.materials.append(m)
            if '--arac' not in sys.argv: bm = bmesh.new(); bm.from_mesh(o.data); uvl = bm.loops.layers.uv['uv1']; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.loops[0][uvl].uv[0] > 10.5], context='FACES'); bm.to_mesh(o.data); bm.free()
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .66, 1); g = bpy.data.lights.new('g', 'SUN'); g.energy = 3.; go = bpy.data.objects.new('g', g); sc.collection.objects.link(go)
    sc.render.film_transparent = False; sc.render.resolution_x, sc.render.resolution_y = 1920, 620; c = bpy.data.cameras.new('c'); c.angle = math.radians(24); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; me_ = max(min(len(ISTE), 8), 4) * .95 / 2 / math.tan(math.radians(12))
    for kv in (KOYLER or ['konoha']):
        for k, yo in ((0, -1), (1, 1)):
            for q in ((0,) if k or KOYLER else (0, 1)):
                for o in NES: o.hide_render = o.name[-1] != 'ab'[q] or bool(KOYLER and not o.name.startswith(kv + '/'))
                co.location = (yo * -1.2, yo * me_, 1.7); co.rotation_euler = (Vector((0, 0, .82)) - co.location).to_track_quat('-Z', 'Y').to_euler(); go.rotation_euler = (math.radians(50), 0, math.radians(30 if yo < 0 else 210)); sc.render.filepath = K + f'_tmp/kalabalik/kontrol_{kv}_{k}{q}.png'; bpy.ops.render.render(write_still=True)
print('KALABALIK tamam')
