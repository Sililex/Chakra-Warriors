"""Orito yolu: önizleme sahneleri (oyundaki zamanlamayla aynı bileşim) -> _tmp/efsane_yeni/serit, video.  python sahne_hiraishin.py [id] [video]"""
import sys, math, os; from efs_onizle import *
BEN = (1, 1, 1); HEDEF = (1.35, .82, .70); I3 = np.eye(3)
v3 = lambda *a: np.array(a, float)
def kl(ad, t, pre): return max(0, t) * 30 * (round(pre * 30) / 30 / pre if t < pre else 1) if t < pre else round(pre * 30) + (t - pre) * 30
def el(klip, f, S='R'): z = cizer().ins(klip)[S]; return z[int(np.clip(f, 0, len(z) - 1))].astype(float)
G_ = {}
def dosdogru(p, q): d = q - p; return bakR(d)

BUYU = lambda r: .40 + .60 * min(1, r / .067)                          # elden çıkınca iki karede büyür
def ELDE(pr, kd, t, P):
    if .04 < t < P: pr.append((kd, 'yogur', t, el(kd, kl(kd, t, P)) + v3(0, .02, -.08), I3, .42 * min(1, (t - .04) / .05)))
def yon(d): return math.degrees(math.atan2(-d[0], -d[2]))
def kimse(kd, t, P, poz, yaw=0): return (kd, kl(kd, t, P), tuple(poz), yaw, BEN)
def vur(t, t0, h, d, guc=1.2, zip_=0.):                                # hedefin vuruş tepkisi (oyunda zaten var; burada yalnız temsil)
    q = max(0, t - t0); return tuple(np.array(h) + np.array(d) * guc * (1 - math.exp(-6 * q)) + v3(0, max(0, zip_ * q - 9 * q * q), 0))


def s_hiraishingiri():
    KD = 'hiraishingiri'; P = .1; h = v3(0, 0, -7.); son = v3(0, 0, -5.8)
    def sh(t):
        r = t - P; pr = []
        if t >= P - .06: pr.append((KD, 'kapan', t - P + .06, v3(0, 0, 0), I3, 1.))
        if r >= 0: pr.append((KD, 'kes', r, son, I3, 1.))
        ins = [(KD, 0, vur(t, P + .08, h, (0, 0, -1)), 180, HEDEF)]
        ins.append(kimse(KD, t, P, (0, 0, 0) if r < 0 else son)); return dict(parca=pr, insan=ins)
    a = ((3.0, 1.7, -3.4), (0, .95, -.2), 48); b = ((3.4, 1.9, -8.2), (0, .9, -6.2), 52); yan = ((5.6, 1.8, -6.2), (0, .9, -6.2), 48); arka = ((1.6, 2.4, -1.2), (0, .9, -6.2), 50)
    return [('git', sh, (.0, .06, .09, .13, .17, .22, .28, .34), [('3/4', a), ('ön', ((.6, 1.5, -4.2), (0, .95, 0), 45))]), ('vur', sh, (.11, .15, .18, .21, .25, .32, .60, .85), [('3/4', b), ('yan', yan), ('arka', arka)])], [(sh, 1.25, lambda t: a if t < P + .02 else yan), (sh, 1.25, arka)]


def s_hiraishin_ranbu():
    KD = 'hiraishin_ranbu'; P = .1; H = [v3(-4, 0, -5), v3(3.5, 0, -6.5), v3(-3, 0, -10), v3(4.5, 0, -11), v3(0, 0, -14)]; kon = [v3(0, 0, 0)]; yn = [0]
    for e in H: d = (e - kon[-1]) / np.linalg.norm(e - kon[-1]); kon.append(e - d * 1.2); yn.append(yon(d))
    dn = .2 + .16 * len(H)
    def sh(t):
        r = t - P; pr = []; j = 0; ins = []
        for k in range(len(H)):
            tk = .1 + .16 * k
            if r >= tk: j = k + 1; a, b = kon[k], kon[k + 1]; m = np.linalg.norm(b - a); pr += [(KD, 'paravan', r - tk, a, yR(yn[k + 1]) @ np.diag([1, 1, m / 6.]), 1.), (KD, 'tokat', r - tk, b, yR(yn[k + 1]), 1.)]
            ins.append((KD, 0, vur(r, tk + .03, H[k], (H[k] - kon[k]) / np.linalg.norm(H[k] - kon[k]), .9), yn[k + 1] + 180, HEDEF))
        if r >= dn: pr.append((KD, 'toplan', r - dn, v3(0, 0, 0), I3, 1.)); j = 0
        # klip her vuruşa kilitli: son vuruştan sonra dönüş anına atlar
        f = kl(KD, t, P) if r < dn else round(P * 30) + (min(1.65, 1.16 + (r - dn))) * 30; ins.append((KD, f, tuple(kon[j]), yn[j], BEN)); return dict(parca=pr, insan=ins)
    g = ((9.5, 6.0, 1.5), (0, .6, -6.5), 52); y = ((1.5, 1.7, -2.0), (-3.0, .9, -4.4), 55); s = ((2.4, 1.7, -3.4), (0, .95, 0), 48)
    return [('dolas', sh, (.10, .22, .28, .38, .54, .70, .86, 1.0), [('geniş', g), ('yakın', y)]), ('don', sh, (1.12, 1.16, 1.20, 1.26, 1.36, 1.48, 1.56, 1.65), [('3/4', s)])], [(sh, 1.85, g), (sh, 1.75, lambda t: y if t < 1.1 else s)]


def s_hiraishin_ni_no_dan():
    KD = 'hiraishin_ni_no_dan'; P = .25; h = v3(0, 0, -10.); son = v3(0, 0, -8.4)
    def sh(t):
        r = t - P; pr = []; e = el(KD, round(P * 30)); v = 40. if False else 26.
        ELDE2 = r < 0 and t > .08
        if ELDE2: pr.append(('hiraishin_kunai', 'yogur', t, el(KD, kl(KD, t, P)) + v3(0, .02, 0), I3, .42))
        if 0 <= r < .35: d = min(8.2, max(.4, v * r)); q = e + v3(0, 0, -d); pr.append(('hiraishin_kunai', 'civi', r, q, I3, BUYU(r))) if r < .3 else None
        if 0 <= r < .38: pr.append((KD, 'kopru', r, e, np.diag([1, 1, 8.2 / 8.]), 1.))
        if r >= .35: pr.append((KD, 'son_kat', r - .35, son, I3, 1.))
        return dict(parca=pr, insan=[kimse(KD, t, P, (0, 0, 0) if r < .35 else son), (KD, 0, vur(r, .43, h, (0, 0, -1), 1.4), 180, HEDEF)])
    a = ((3.6, 2.0, -3.4), (0, 1.0, -1.6), 58); yan = ((7.5, 2.6, -5.0), (0, .9, -5.0), 60); b = ((3.6, 2.0, -11.2), (0, .9, -9.0), 54); ar = ((1.8, 2.6, -4.2), (0, .9, -9.2), 50)
    return [('at', sh, (.0, .12, .20, .25, .30, .40, .50, .57), [('3/4', a), ('yan', yan)]), ('in', sh, (.60, .63, .67, .70, .76, .88, 1.05, 1.2), [('3/4', b), ('yan', ((5.4, 1.8, -9.0), (0, .9, -9.0), 50)), ('arka', ar)])], [(sh, 1.45, yan), (sh, 1.45, lambda t: a if t < P + .33 else b)]


def s_hiraishin_no_jutsu():
    KD = 'hiraishin_no_jutsu'; P = .05; h = v3(0, 0, -7.); son = v3(0, 0, -8.6)
    def sh(t):
        r = t - P; pr = []
        if r >= -.05: pr.append((KD, 'kapan', r + .05, v3(0, 0, 0), I3, 1.))
        if r >= 0: pr.append((KD, 'ac', r, son, yR(180), 1.))
        return dict(parca=pr, insan=[kimse(KD, t, P, (0, 0, 0) if r < .0 else son, 0 if r < 0 else 180), (KD, 0, vur(r, .06, h, (0, 0, 1), 1.6), 180, HEDEF)])
    a = ((2.6, 1.7, -3.4), (0, 1.0, 0), 50); b = ((3.4, 1.9, -5.4), (0, 1.0, -8.0), 52); yan = ((5.2, 1.7, -7.8), (0, 1.0, -7.8), 48); on = ((.4, 1.7, -4.0), (0, 1.0, -8.4), 50)
    return [('kapan', sh, (.0, .03, .06, .10, .16, .24, .30, .34), [('3/4', a), ('yan', ((3.8, 1.4, 0), (0, 1.0, 0), 45))]), ('ac', sh, (.06, .10, .13, .16, .20, .30, .45, .60), [('3/4', b), ('yan', yan), ('ön', on)])], [(sh, 1.1, lambda t: a if t < P + .02 else b), (sh, 1.1, yan)]


def s_hiraishin_rasengan():
    KD = 'hiraishin_rasengan'; P = .45; h = v3(0, 0, -8.); son = v3(0, 0, -9.3)
    def sh(t):
        r = t - P; pr = []; a = son if r >= .45 else v3(0, 0, 0); y = 180 if r >= .45 else 0; f = kl(KD, t, P); orta = (el(KD, f) + el(KD, f, 'L')) / 2; c = a + yR(y) @ (orta + v3(0, -.04, -.16))
        if .12 <= t < .57: pr.append((KD, 'kat', t - .12, c, yR(y), 1.))
        elif t < P + .53: pr.append((KD, 'kat', .30 + (t - .57) % .15 if t >= .57 else 0, c, yR(y), 1.)) if t >= .57 else None
        if r >= .53: pr.append((KD, 'patla', r - .53, son + v3(0, 1.1, .75), yR(180), 1.))
        return dict(parca=pr, insan=[(KD, f, tuple(a), y, BEN), (KD, 0, vur(r, .55, h, (0, 0, 1), 4.5, 4.), 180, HEDEF)])
    a = ((2.0, 1.6, -2.6), (0, 1.05, -.2), 46); b = ((4.6, 2.1, -5.2), (0, 1.1, -7.8), 56); yan = ((6.4, 1.8, -7.6), (0, 1.1, -7.6), 52)
    return [('kat', sh, (.13, .19, .25, .32, .45, .52, .66, .85), [('3/4', a), ('ön', ((.4, 1.4, -3.2), (0, 1.05, 0), 45))]), ('vur', sh, (.92, .98, 1.01, 1.06, 1.15, 1.32, 1.52, 1.70), [('3/4', b), ('yan', yan), ('arka', ((1.6, 2.2, -12.6), (0, 1.1, -7.6), 50))])], [(sh, 2.0, lambda t: a if t < P + .44 else b), (sh, 2.0, lambda t: a if t < P + .44 else yan)]


def s_hiraishin_dorai():
    KD = 'hiraishin_dorai'; P = .3; h = v3(0, 0, -7.)
    # düşüş: 14 m, -12 m/s ilk hız + yerçekimi 20
    td = .55
    while 14 - 12 * (td - .3) * .9 - 10 * (td - .3) ** 2 > 0: td += .01
    def sh(t):
        r = t - P; pr = []; y = 0. if r < .30 else max(0., 14 - 10.8 * (r - .30) - 10 * (r - .30) ** 2)
        if 0 <= r < .62: pr.append((KD, 'alt', r, h, I3, 1.))
        if r >= .24: pr.append((KD, 'ust', r - .24, h + v3(0, 16.2, 0), I3, 1.))
        if r >= td: pr.append((KD, 'dus', r - td, h, I3, 1.))
        return dict(parca=pr, insan=[kimse(KD, t, P, (0, 0, 0)), (KD, 0, tuple(h + v3(0, y, 0)), 180, HEDEF)])
    a = ((3.0, 2.8, -3.2), (0, .8, -6.4), 54); g = ((13, 7.5, 3.5), (0, 7.2, -6), 62); b = ((2.6, 1.6, -2.8), (0, 1.0, 0), 46); u = ((4.6, 13.4, -2.6), (0, 14.6, -7), 58)
    return [('ben', sh, (.0, .12, .22, .30, .40, .60, .80, 1.0), [('3/4', b), ('ön', ((.5, 1.5, -3.5), (0, 1.0, 0), 45))]), ('alt', sh, (.32, .38, .46, .54, .60, .66, .74, .88), [('3/4', a), ('yan', ((5.4, 1.7, -7), (0, .8, -7), 46))]), ('ust', sh, (.56, .60, .64, .68, .74, .90, 1.05, 1.2), [('alttan', u), ('geniş', g)]), ('dus', sh, (P + td - .06, P + td + .02, P + td + .06, P + td + .12, P + td + .2, P + td + .35, P + td + .6, P + td + .75), [('3/4', a)])], [(sh, 2.6, g), (sh, 2.4, lambda t: b if t < P else a if t < .62 else u if t < 1.0 else a)]


def s_rasen_senko_cho_rinbuko_sanshiki():
    KD = 'rasen_senko_cho_rinbuko_sanshiki'; P = .3; m = v3(0, 0, -8.); A = [2 * math.pi * k / 6 for k in range(6)]; D = [m + 5 * v3(math.cos(a), 0, math.sin(a)) for a in A]; bas = v3(0, 0, 0)
    DUS = [v3(-1.2, 0, -7.4), v3(1.4, 0, -8.6), v3(.1, 0, -9.6)]
    def sh(t):
        r = t - P; pr = []; k0 = -1; ins = []
        for k in range(6):
            b = .25 + .02 * k - .10
            if r >= b: pr.append((KD, 'direk', min(r - b, .28 + max(0, r - 1.42 - .0) * 1.45 if r < 1.42 + .98 else 1.94) if r > b + .28 else r - b, D[k], I3, 1.))
            e = el(KD, round(P * 30))
            if 0 <= r < b + .02: u = r / (b + .02); q = e + (D[k] + v3(0, 3.6, 0) - e) * u + v3(0, 1.2 * math.sin(math.pi * u), 0); pr.append(('hiraishin_kunai', 'civi', r, q, dosdogru(e, D[k] + v3(0, 3.6, 0)), .7 * BUYU(r)))
            tk = .4 + .17 * k
            if r >= tk: k0 = k
            if tk <= r < 1.42: ic = m - (D[k] + D[(k + 1) % 6]) / 2; pr.append((KD, 'duvar', min(r - tk, .155) , m - ic, yR(yon(ic)), 1.))
        if r >= 1.42: pr.append((KD, 'son', r - 1.42, m, yR(30 - 0), 1.))
        p, y = (bas, 0) if k0 < 0 else (D[k0] + (m - D[k0]) * .16, yon(m - D[k0]))
        for d in DUS: ins.append((KD, 0, vur(r, 1.60, d, (d - m) / np.linalg.norm(d - m), 5., 4.5), yon(m - d) + 180, HEDEF))
        ins.append((KD, kl(KD, t, P), tuple(p), y, BEN)); return dict(parca=pr, insan=ins)
    g = ((11.5, 8.0, 3.5), (0, .6, -8), 54); b = ((3.0, 1.8, -3.4), (0, 1.1, 0), 52); yk = ((7.5, 2.2, -1.2), (0, 1.3, -8), 60); us = ((0.1, 16, -4), (0, 0, -8), 55)
    return [('at', sh, (.0, .15, .24, .30, .36, .44, .52, .62), [('3/4', b), ('geniş', g)]), ('gez', sh, (.70, .75, .88, 1.05, 1.22, 1.39, 1.56, 1.68), [('geniş', g), ('yakın', yk)]), ('son', sh, (1.74, 1.79, 1.84, 1.90, 1.96, 2.1, 2.5, 2.8), [('geniş', g), ('yakın', yk), ('üst', us)])], [(sh, 3.0, g), (sh, 3.0, lambda t: b if t < .5 else yk)]


def s_hiraishin_kunai():
    KD = 'hiraishin_kunai'; P = .15; h = v3(0, 0, -7.5)
    def yere(t):                                                     # ıska: yere saplanır, işaret kalır, sonunda kapanır
        r = t - P; e = el(KD, round(P * 30)) + v3(0, -.02, -.22); u = np.linalg.norm(h - e) / 40.; pr = []
        ELDE(pr, KD, t, P)
        if 0 <= r < u: pr.append((KD, 'civi', r, e + (h + v3(0, .15, 0) - e) * r / u, dosdogru(e, h), BUYU(r)))
        if r >= u:
            q = r - u
            if q < .82: pr.append((KD, 'acil', q, h, I3, 1.))
            elif q < 2.2: pr.append((KD, 'isaret', q - .82, h, I3, 1.))
            else: pr.append((KD, 'kapan', q - 2.2, h, I3, 1.))
        return dict(parca=pr, insan=[(KD, kl(KD, t, P), (0, 0, 0), 0, BEN)])
    def hedef(t):
        r = t - P; e = el(KD, round(P * 30)) + v3(0, -.02, -.22); g = h + v3(0, 1.18, .30); u = np.linalg.norm(g - e) / 40.; pr = []
        ELDE(pr, KD, t, P)
        if 0 <= r < u: pr.append((KD, 'civi', r, e + (g - e) * r / u, dosdogru(e, g), BUYU(r)))
        if r >= u: q = r - u; pr.append((KD, 'damga', q, g, yR(180), 1.) if q < .80 else (KD, 'damga_bekle', q - .80, g, yR(180), 1.))
        return dict(parca=pr, insan=[(KD, kl(KD, t, P), (0, 0, 0), 0, BEN), (KD, 0, tuple(h), 180, HEDEF)])
    def yogur(t):
        f = (t * 30 / 1.) % 24; k = 1 + .6 * min(t, 2.); e = el(KD + '_yog', f); return dict(parca=[(KD, 'yogur', t, e + v3(-.05, .12, -.10), I3, .62 * k)], insan=[(KD + '_yog', f, (0, 0, 0), 0, BEN)])
    yan = ((4.6, 1.5, -3.2), (0, .85, -3.4), 62); on = ((1.1, 1.35, -3.4), (.0, 1.0, 0), 42); uc = ((2.4, 1.9, -9.9), (0, .85, -6.0), 50); arka = ((1.7, 1.9, 3.0), (0, 1.0, -3), 52); ben = ((2.2, 1.4, -2.0), (0, .95, 0), 45)
    return [('atis', yere, (.0, .07, .13, .15, .18, .22, .35, .55), [('yan3/4', ben), ('ön', on), ('arka', arka)]), ('yer', yere, (.33, .37, .41, .46, .55, .75, 1.0, 1.35), [('uc', uc), ('yakın', ((1.5, 1.5, -5.6), (0, .3, -7.5), 45)), ('yan', yan)]), ('kapanis', yere, (2.42, 2.55, 2.6, 2.65, 2.7, 2.78, 2.84, 2.88), [('yakın', ((1.5, 1.5, -5.6), (0, .3, -7.5), 45))]),
            ('hedef', hedef, (.30, .36, .40, .45, .60, .88, .98, 1.10), [('3/4', ((2.0, 1.7, -5.2), (0, 1.0, -7.5), 45)), ('ön', ((0.5, 1.5, -4.6), (0, 1.05, -7.5), 45))]), ('yogur', yogur, (0, .15, .3, .5, .7, 1.0, 1.4, 1.9), [('3/4', ben), ('ön', on)])], [(yere, 3.0, lambda t: arka if t < .28 else uc), (hedef, 1.4, lambda t: ((2.6, 1.8, -4.6), (0, 1.0, -7.2), 48) if t > .28 else arka), (yogur, 1.8, ben)]


def main():
    a = sys.argv[1:]; L = [k for k in globals() if k.startswith('s_') and (not a or k[2:] in a[0].split(','))]
    for k in L:
        ser, vid = globals()[k](); kid = k[2:]
        for ad, sh, an, km in ser: serit('%s · %s' % (kid, ad), sh, an, km, '%s/serit/%s_%s.jpg' % (TMP, kid, ad), .32); print(kid, ad)
        if 'video' in a:
            ys = []
            for i, (sh, sn, km) in enumerate(vid): ys.append(video(sh, sn, km, '%s/video/_p%d.mp4' % (TMP, i))); ys.append(video(sh, sn, km, '%s/video/_y%d.mp4' % (TMP, i), yavas=3))
            open(TMP + '/video/_l.txt', 'w').write(''.join("file '%s'\n" % os.path.basename(y) for y in ys)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', TMP + '/video/_l.txt', '-c', 'copy', '%s/video/%s.mp4' % (TMP, kid)]); [os.remove(y) for y in ys]; print('video', kid)
if __name__ == '__main__': main()
