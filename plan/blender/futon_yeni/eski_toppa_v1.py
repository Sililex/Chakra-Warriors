"""futon_toppa - ağızdan güçlü rüzgâr (20 m düz, yarı en 4).
Fikir: burulmuş halat. Üç kalın akım birbirine sarılarak matkap gibi ilerler; ağızdan koptuktan sonra kuyruğu toplanır, uçta halat çözülüp püskül püskül açılır.
Daitoppa'nın geniş cephesinin tersi: dar, uzun, delen. Yerde burgunun iki yana dizdiği kesekli tek oluk kalır."""
from hava import *
PALET = ['20252F', '8E93AE', 'DADCEB', 'FFFFFF', '6B5836', 'B79A62', '4F7434', '93B84C']
PRE = .38; HEDEF = 19.; SURE = .85
ANLAR = [-.3, -.1, 0, .05, .10, .16, .24, .33, .43, .54, .68, 1.1]; SON = 1.5
BAKIS = dict(yan=((17, 10, 3.6), (0, 10.5, 1.3), 66), on=((-4.5, 24, 3.4), (0, 12, 1.2), 50), uc=((3.6, -4.2, 3.0), (0, 7, 1.0), 56))
YAKIN = [(-.08, (2.6, 2.8, 1.8), (0, .8, 1.2), 45), (.12, (6, 6, 2.3), (0, 6.5, 1.4), 50), (.26, (6, 13, 2.4), (0, 15, 1.4), 52), (.46, (7.5, 15, 2.8), (0, 19, 1.4), 52), (1.3, (3, 4, 3), (0, 9, 0), 50), (.03, (2.8, 3., 1.9), (0, 1.2, 1.3), 45)]


def cekim(k, t):
    """nefes iki yandan, omuz hizasından sarmal çift kol hâlinde toplanır (döngü .5)"""
    for i in range(8):
        s = 1 if i % 2 else -1; f = (t / .5 + sa(i, 1)) % 1; R = 1.5 + .9 * sa(i, 2); z0 = (sa(i, 3) - .45) * 1.1
        yol = lambda u: V3(s * R * (1 - u) * np.cos(1.5 * u), .08 + 1.1 * np.sin(np.pi * u) * (1 - u) ** .5 * (.6 + .5 * sa(i, 5)), z0 * (1 - u) ** 1.4 + .18 * np.sin(u * 5 + i) * (1 - u)); p = pencere(yol, f * 1.5 - .5, f * 1.5, 10)
        if p is not None: k.serit(p, uc(10, .05 + .03 * sa(i, 4), .65), ust=(0, .3, 1), kal=.45, kontur=.012)


def eksen(y): return V3(.10 * np.sin(y * .45), y, 1.45 - .018 * y ** 1.25 - .10 * np.sin(y * .33))


def halat(k, t):
    F = 20.5 * (1 - (1 - min(1, t / .40)) ** 1.5); A = 20 * ss(.30, .74, t) ** 1.15; coz = ss(.30, .62, t); son = ss(.6, SURE, t); don = -11 * t
    if F - A < .3: return
    def tel(j, m, u, r0, r1, kat=0.):
        y = A + (F - A) * u; r = (r0 + (r1 - r0) * (y / 20) ** .8) * min(1, .15 + (F - y) * .45 + .3 * coz); a = m * TP / 3 + y * .62 + don + kat; ac = max(0, y - 15.2) / 5 * coz; e = eksen(y); return e + V3(np.cos(a), 0, np.sin(a)) * (r + ac * 2.1) - V3(0, ac * ac * 1.6, 0)
    for m in range(3):                                                                                        # üç ana kol
        n = max(10, int((F - A) * 1.6)); u = np.linspace(0, 1, n); p = np.array([tel(m, m, x, .12, .72) for x in u]); p[:, 2] = np.maximum(p[:, 2], .08); w = np.interp(u, [0, .12, .55, .88, 1], [0, .5, 1, .85, 0]) * (.14 + .30 * np.clip((A + (F - A) * u) / 20, 0, 1)) * (1 - .55 * son) * min(1, .22 + (F - A) / 9); e = np.array([eksen(y) for y in A + (F - A) * u]); k.serit(p, w, ust=bir(p - e) + [0, 0, .02], kal=.30, kontur=.012 + .018 * min(1, (F - A) / 8))
    for m in range(6):                                                                                        # araya sarılan kesik ince teller
        c = (sa(m, 3) * .5 + t * 1.3) % 1; u = np.linspace(c * .72, min(1, c * .72 + .24), 9); p = np.array([tel(m, m * .5 + .5, x, .22, 1.05) for x in u]); p[:, 2] = np.maximum(p[:, 2], .06); e = np.array([eksen(y) for y in A + (F - A) * u]); k.serit(p, uc(9, .075, .6) * (1 - .5 * son), ust=bir(p - e) + [0, 0, .02], kal=.4, kontur=.018)
    for i in range(26):                                                                                       # oluktan iki yana fırlayan kesek
        y = 2.5 + 16.5 * (i + .5) / 26; g = .40 * (1 - (1 - y / 20.5) ** .667) + .02; q = t - g
        if q <= 0: continue
        s = 1 if i % 2 else -1; v = V3(s * sr(i, 1, 1.6, 4.5), sr(i, 2, 1, 7), sr(i, 3, 2.2, 5)); p = V3(s * .3, y, .05) + v * q * (1 - .3 * q) - V3(0, 0, 7.5 * q * q); p[2] = max(.05, p[2]); k.yaprak(p, .13, i, q * 9) if i % 4 == 0 else k.tas(p, .035 + .09 * sa(i, 5) ** 2, i, q * 11)


def iz(k, t):
    """tek dar oluk: burgu yönünde yatık kısa çentikler, iki yana sıralı dizilmiş kesek"""
    b = 1 - ss(6., 7, t)
    for i in range(17):
        y = 2.4 + i * 1.02; g = .40 * (1 - (1 - y / 20.5) ** .667); o = ss(g, g + .06, t); s = 1 if i % 2 else -1
        if o <= 0: continue
        u = np.linspace(-1, 1, 7); x0 = .10 * np.sin(y) + .25 * (sa(i, 20) - .5); k.yer(np.stack([x0 + u * .32 * o * (.4 + sa(i, 21)), y + u * (.8 + .3 * sa(i, 22)), 0 * u], 1), uc(7, (.15 + .16 * sa(i, 23)) * b + .001, .5), 4 + (i % 4 == 1), h=.013 + .001 * (i % 3)); i % 3 or k.yer(np.stack([x0 + u * .2 * o + .05, y + u * .45, 0 * u], 1), uc(7, .045 * b + .001, .5), 0, h=.022, zem=0.)
        for j in range(2): k.tas(V3(s * (.62 + .35 * sa(i, j) + .02 * y), y + .4 * sa(i, 4 + j), .03 * b), (.05 + .07 * sa(i, 7 + j)) * o * b + .002, i * 2 + j, 1)
    for i in range(46):
        y = 2 + 17 * sa(i, 1); s = 1 if i % 2 else -1; g = .40 * (1 - (1 - y / 20.5) ** .667); o = ss(g, g + .07, t); x = s * (.75 + 1.3 * sa(i, 2)); k.ot(V3(x, y, 0), V3(s * .8, .6, .15) * o + V3(0, 0, .8) * (1 - o), (.25 + .15 * sa(i, 3)) * (.15 + .85 * b), i=i)


def uret(bpy=None):
    T = Teknik('futon_toppa'); T.parca('cekim', np.arange(8) / 16, .5, cekim, True); T.parca('halat', [.012, .035, .065, .10, .14, .185, .235, .29, .35, .41, .48, .55, .62, .70, .77], SURE, halat, yirt_bas=.66)
    T.parca('iz', [0, .06, .12, .18, .25, .33, .42, 6., 6.3, 6.6], 7., iz, yirt_bas=.98); T.bitir(PALET, bpy)


def olaylar(t, agiz):
    m = agiz(0); return [('cekim', t + PRE, agiz(t), (0, 1, 0), 1., dict(omur=PRE)), ('halat', t, V3(m[0], m[1] - .05, m[2] - 1.45), (0, 1, 0), 1.), ('iz', t, V3(0, m[1], 0), (0, 1, 0), 1.)]
