"""Nukegara no Ana (Dokulmus Deri Kuyusu): yilan yolunun yer alti ini. Ozgun tasarim: kurumus sarnic, kara bazalt, mor pul cini, kemik kemerler, kan kirmizisi vurgu (2026-12-27: yesil-sari palet reddedildi),
tavandan sarkan dokulmus deriler, deri dikicisinin atolyesi. Olcu: x yan, y derinlik, z yukari; oyundaki oda noktalariyla ayni."""
import sys, os, math; U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(os.path.dirname(U), 'siginak')]
import siginak as S
from siginak import *
DUZM = BETON
BAZALT = [h(q) for q in ('#3a3d43', '#484b51', '#2e3137', '#54555b')]; CINI, CINIK = h('#60467f'), h('#2f2145'); PAS, KEMIK, DERI, BAKIR, MUM = h('#74192a'), h('#dbd9e0'), h('#a19eaa'), h('#a5a2ae'), h('#e4e2ea'); TAHTA, TAHTAK = h('#4b434d'), h('#2c2731')
# oda: ad -> (x, y, yaricap, duvar yuksekligi)
ODA = {'kuyu': (0, 8, 6.5, 13.), 'kavsak': (0, 27, 6., 5.), 'cikmaz': (-20, 31, 4.5, 9.), 'sarnic': (0, 47, 7.5, 5.5), 'tabak': (21, 33, 7., 5.), 'kavsak2': (21, 52, 5., 4.6), 'kor': (36, 57, 4., 3.6), 'atolye': (3, 70, 10.5, 7.)}
YOL = [('kuyu', 'kavsak'), ('kavsak', 'cikmaz'), ('kavsak', 'sarnic'), ('kavsak', 'tabak'), ('tabak', 'kavsak2'), ('kavsak2', 'kor'), ('kavsak2', 'atolye')]


def oda_h(X, Y, Z, o):   # silindir + basik kubbe
    x, y, r, b = o; d = np.hypot(X - x, Y - y); return np.where(Z < b, d - r, np.sqrt(d ** 2 + ((Z - b) * 1.7) ** 2) - r)


def yol_h(X, Y, Z, a, b):   # kemerli tunel, hafif kivrimli
    a, b = np.array(a[:2], float), np.array(b[:2], float); d = b - a; L = np.hypot(*d); d = d / L; t = np.clip((X - a[0]) * d[0] + (Y - a[1]) * d[1], 0, L); e = 1.1 * np.sin(t / L * math.tau)
    px, py = a[0] + d[0] * t - d[1] * e, a[1] + d[1] * t + d[0] * e; q = np.hypot(X - px, Y - py); return np.where(Z < 2., q - 1.9, np.hypot(q, Z - 2.) - 1.9)


def hava_(X, Y, Z):
    A = 9.
    for o in ODA.values(): A = np.minimum(A, oda_h(X, Y, Z, o))
    for a, b in YOL: A = birles(A, yol_h(X, Y, Z, ODA[a], ODA[b]), .35)
    return A


def ini_f(X, Y, Z):
    d = -hava_(X, Y, Z); n = gur(X * .5, Y * .5, Z * .5); s = Z / .8; s = np.abs(s - np.round(s)); ust = np.clip((Z - 1.9) * 2, 0, 1)
    d = d - (.22 * n + .14 * np.clip(.14 - s, 0, .14) / .14 * -1) * ust   # tas siralari yalniz cininin ustunde
    x, y, r, b = ODA['kuyu']; a = np.arctan2(Y - y, X - x); q = np.hypot(X - x, Y - y); z0 = 1.2 + (a + math.pi) / math.tau * 5.2   # kuyunun sarmal rampasi (duvardan cikan sahanlik)
    for k in (0, 5.2): d = np.minimum(d, np.maximum(np.maximum(r - 1.5 - q, np.abs(Z - z0 - k) - .28), q - r - .6))
    x, y, r, b = ODA['atolye']   # atolyenin alti payesi: burgulu, yilan govdesi gibi
    for i in (0, 2, 3, 4, 5):   # arkadaki yer bos: dikilmis dev deri gorunsun; girisin onu da acik
        t = math.tau * i / 6 + math.pi / 4; px, py = x + 7.4 * math.cos(t), y + 7.4 * math.sin(t); w = Z * 1.5 + i; d = birles(d, np.hypot(X - px - .28 * np.cos(w), Y - py - .28 * np.sin(w)) - .52 - .5 * np.clip(np.abs(Z - 4) / 5, 0, 1.4) ** 3, .4)
    return np.minimum(d, Z)


def ini_renk(P, N, G):
    x, y, z = P.T; i = np.floor(z / .8 + .02).astype(int); j = np.floor((x + y) * .55 + (i % 2) * .5 + .6 * gur(x * .2, y * .2, z * .2)).astype(int); T = np.array([c[:3] for c in BAZALT]); c = T[(i * 5 + j * 3) % 4]
    ci = (z < 1.95) & (N[:, 2] < .7); k = (.8 + .4 * ((np.floor(z / .48) + np.floor((x - y) * 1.1)) % 2))[:, None]; dus = gur(x * .35, y * .35, z * .4 + 4) > .33; cc = np.where((z > 1.6)[:, None], np.array(BAKIR[:3]), np.array(CINI[:3]) * k); c = np.where(ci[:, None], np.array(h('#1d1727')[:3]) * k, c)
    zem = (N[:, 2] > .7) & (z < .3); g2 = gur(x * .3, y * .3, 2.); hv = hava_(x, y, np.full_like(z, .5)); is_ = np.clip(1 + hv * .45, 0, 1); tz = np.array(h('#5d5d62')[:3]) * (.85 + .3 * g2)[:, None]; c = np.where(zem[:, None], tz * (1 - .5 * is_)[:, None] + np.array(CINIK[:3]) * (.4 * is_)[:, None], c)
    akinti = np.clip((gur(x * .9, y * .9, z * .12 + 7) - .3) * 3, 0, 1) * (z > 1.9) * ~zem; c = c * (1 - .5 * akinti)[:, None] + np.array(CINI[:3]) * (.35 * akinti)[:, None]; return c * (.34 + .74 * G)[:, None]


def agiz(a, b):   # a odasindan b'ye acilan tunelin agzi: nokta + yon
    A, B = np.array(ODA[a][:2], float), np.array(ODA[b][:2], float); d = (B - A) / np.hypot(*(B - A)); p = A + d * (ODA[a][2] - .1); L = np.hypot(*(B - A)); e = 1.1 * math.sin((ODA[a][2] - .1) / L * math.tau); return p + np.array([-d[1], d[0]]) * e, d


def kemer(g, a, b):   # bakir kaburgali kapi kemeri + iki yaninda mum rafi; alev oyunda (dogru yola yatar)
    p, d = agiz(a, b); n = np.array([-d[1], d[0]]); q = [(p[0] + n[0] * 2. * math.cos(t), p[1] + n[1] * 2. * math.cos(t), 2. + 2. * math.sin(t)) for t in np.linspace(0, math.pi, 13)]
    g.boru([(q[0][0], q[0][1], 0)] + q + [(q[-1][0], q[-1][1], 0)], .17, BAKIR, 8, METAL)
    if g.kati: return
    for s in (-1, 1):
        x, y = p + n * s * 2.55 - d * .55; g.kutu((x, y, 1.42), (.5, .5, .08), PARCA, BAKIR, METAL, Matrix.Rotation(math.atan2(d[1], d[0]), 3, 'Z')); g.boru([(x, y, 1.45), (x, y, 1.75)], .085, MUM, 9, DUZ, PARCA, .07, True)
        for k in range(5): t = k * 1.26 + s; g.boru([(x + .09 * math.cos(t), y + .09 * math.sin(t), 1.6), (x + .13 * math.cos(t), y + .13 * math.sin(t), 1.46 - .08 * (k % 3))], .028, MUM, 5, DUZ, PARCA, .018, True)


def pullu(g, T, en, boy, ton=1., orta=True, uc=True, c1=None, c2=None):   # T(u, v) -> nokta: u -1..1 yan, v 0..1 asagi. ust uste binen pullar + ortada karin plakalari
    c1, c2 = c1 or DERI, c2 or KEMIK; N = max(6, int(boy / .2)); M = max(4, int(en / .17)); r = g.r
    def ciz(q, c, v): c = kat_renk(c, ton); P = [V(T(*k)) for k in q]; al = 1 - .5 * v; n = (P[1] - P[0]).cross(P[-1] - P[0]); n = n.normalized() * .005 if n.length > 1e-9 else V((0, 0, 0)); [g.yuz(L, BEZM, [(.5, .5)] * len(L), [(*c[:3], al)] * len(L)) for L in ([k + n for k in P], [k - n for k in P[::-1]])]   # iki yuz ayrik: cakisik koseler cikista birlesip yuzun yarisini siliyordu
    for i in range(N):
        v, dv = i / N, 1 / N; k = 1 - .45 * v * v if uc else 1.
        for m in range(M + 1):
            u = (m + (i % 2) * .5) / M * 2 - 1; w = 1.12 / M
            if u > 1.01 or (orta and abs(u) < .3): continue
            if uc and v > .72 and (m * 7 + 3) % 5 < (v - .72) * 16: continue   # yirtik uc
            kenar = abs(u); c = [a * (1 - kenar) + b * kenar for a, b in zip(c2[:3], c1[:3])]; f = r.uniform(.84, 1.06); L, R = max(-1, u - w) * k, min(1, u + w) * k
            ciz([(L, v), (R, v), (R, v + dv * .75), (u * k, v + dv * 1.55), (L, v + dv * .75)], kat_renk((*c, 1), f), v); ciz([(u * k - .012, v + dv * .1), (u * k + .012, v + dv * .1), (u * k, v + dv * 1.3)], kat_renk((*c, 1), .55), v)
        if orta and i % 2 == 0 and not (uc and v > .9): ciz([(-.33 * k, v), (.33 * k, v), (.31 * k, v + dv * 2.05), (0, v + dv * 2.45), (-.31 * k, v + dv * 2.05)], kat_renk(c2, 1.05 - .06 * (i % 4)), v); ciz([(-.31 * k, v + dv * 1.98), (0, v + dv * 2.36), (.31 * k, v + dv * 1.98), (0, v + dv * 2.47)], kat_renk(c1, .6), v)


def deri(g, x, y, z, a, en, boy, ton=1.):   # tavandan sarkan dokulmus deri
    if g.kati: return
    c, s = math.cos(a), math.sin(a); g.boru([(x - c * en * .58, y - s * en * .58, z), (x + c * en * .58, y + s * en * .58, z)], .05, BAKIR, 6, METAL)
    def T(u, v): w = .17 * math.sin(v * 7 + x) + .22 * (1 - u * u) * (.4 + v); b = u * en / 2; return (x + c * b - s * w, y + s * b + c * w, z - boy * v)
    pullu(g, T, en, boy, ton)


def gergef(g, x, y, a):   # deri germe tezgahi: ahsap cerceve, iplerle gerilmis pullu deri
    R = Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(-.22, 3, 'X'); T = lambda p, q, s: tuple(V((x, y, 0)) + R @ V((p, q, s)))
    for s in (-1, 1): g.boru([T(s * 1.15, 0, 0), T(s * 1.15, 0, 2.6)], .08, TAHTAK, 7, AHSAP); g.boru([T(s * 1.05, 0, 1.9), T(s * 1.05, 1.2, .25)], .06, TAHTAK, 6, AHSAP)
    for z in (.35, 2.45): g.boru([T(-1.35, 0, z), T(1.35, 0, z)], .07, TAHTAK, 7, AHSAP)
    if g.kati: return
    pullu(g, lambda u, v: T(u * .86, .02, 2.28 - 1.72 * v), 1.7, 1.72, .9, True, False, PAS, DERI)
    for k in range(7): [g.boru([T(s * .84, 0, .65 + k * .26), T(s * 1.12, 0, .6 + k * .28)], .014, IP, 4, BEZ) for s in (-1, 1)]


def kazan(g, x, y, r=.95):   # bakir boya kazani, ici koyu sivi
    g.boru([(x, y, 0), (x, y, .5), (x, y, 1.05)], r * .82, BAKIR, 16, METAL, PARCA, r, True); g.boru([(x, y, 1.0), (x, y, 1.12)], r * 1.05, kat_renk(BAKIR, .75), 16, METAL, PARCA)
    g.kati or g.boru([(x, y, 1.0), (x, y, 1.07)], r * .93, h('#4a1012'), 16, DUZ, PARCA, None, True)


def kup(g, x, y, k=1., c=None):   # agzi muhurlu yilan kupu
    c = c or CINIK; P = [(0, .24), (.18, .4), (.5, .46), (.82, .32), (.95, .2), (1.05, .24)]
    [g.boru([(x, y, a * k), (x, y, b * k)], r * k, c, 11, BETON, PARCA, q * k) for (a, r), (b, q) in zip(P, P[1:])]; g.boru([(x, y, 1.03 * k), (x, y, 1.1 * k)], .26 * k, KEMIK, 11, BEZ, PARCA, .2 * k, True)


def doseme(g):   # duvar eteginde pul bicimli cini sirasi + bakir silme, zeminde halka halka bazalt plakalar
    r = np.random.RandomState(3)
    for ad, (x, y, R, b) in ODA.items():
        n = int(math.tau * R / .5); A = [math.tau * i / n for i in range(n)]
        dolu = lambda t, z, pay=.3: min(yol_h(np.array(x + R * math.cos(t)), np.array(y + R * math.sin(t)), np.array(z), ODA[p], ODA[q]) for p, q in YOL) > pay
        P = lambda t, z, q=0.: (x + (R - .07 - q) * math.cos(t), y + (R - .07 - q) * math.sin(t), z); d = math.pi / n
        for i, t in enumerate(A):
            if not dolu(t, .9): continue
            for k in range(5):   # asagidan yukari: ust sira alttakinin ustune biner
                if r.rand() < .09: continue
                tt = t + (k % 2) * d; z = .12 + k * .36; c = kat_renk((CINI, CINIK, h('#83709c'))[(i * 3 + k * 5) % 3], r.uniform(.8, 1.08)); o = lambda u, v: P(tt + d * u * .95, z + v, .05 * (1 - v / .45)); g.duz([o(-1, .44), o(-1, .14), o(-.55, .02), o(0, -.03), o(.55, .02), o(1, .14), o(1, .44)], DUZM, c, (-math.cos(tt), -math.sin(tt), 0))
            g.boru([P(t - d, 1.98, .04), P(t + d, 1.98, .04)], .075, kat_renk(BAKIR, .8 + .2 * (i % 2)), 6, METAL)
        nb = int(math.tau * R / 1.5)   # cininin ustunde sasirtmali bazalt bloklar; bazilari dokulmus
        for k in range(int((b - 2.1) / .82)):
            for i in range(nb):
                t = math.tau * (i + .5 * (k % 2)) / nb; z = 2.5 + k * .82
                if r.rand() < .1 or any(not dolu(t + e, z + f, .28) for e in (-.7 / R, 0, .7 / R) for f in (-.42, .42)): continue
                if ad == 'kuyu' and any(abs(z - 1.2 - ((t + math.pi) % math.tau) / math.tau * 5.2 - q) < .85 for q in (0, 5.2)): continue
                q = R - .12 + r.uniform(-.07, .05); c = kat_renk(BAZALT[r.randint(4)], r.uniform(.85, 1.3) * (1 - .035 * k)); c = [u * .72 + w * .28 for u, w in zip(c[:3], CINIK[:3])] if r.rand() < .12 else c[:3]
                g.kutu((x + q * math.cos(t), y + q * math.sin(t), z), (.5, math.tau * R / nb * .955, .77), BETON, (*c, 1), None, Matrix.Rotation(t, 3, 'Z'))
        for j in range(int((R - .4) / 1.05)):   # zemin
            q0, q1 = R - .35 - j * 1.05, R - .35 - (j + 1) * 1.05 + .06; m = max(5, int(math.tau * q0 / 1.5))
            for i in range(m):
                if r.rand() < .1: continue
                t0, t1 = math.tau * (i + .03 + .5 * (j % 2)) / m, math.tau * (i + .97 + .5 * (j % 2)) / m; z = .035 + r.uniform(0, .03); c = kat_renk(BAZALT[r.randint(4)], r.uniform(1.15, 1.5)); Q = [(x + q * math.cos(t), y + q * math.sin(t), z) for q, t in ((q0, t0), (q0, (t0 + t1) / 2), (q0, t1), (q1, t1), (q1, (t0 + t1) / 2), (q1, t0))]; g.duz(Q, BETON, c, (0, 0, 1))


def esyalar(g):
    g.kati or doseme(g)
    for a, b in YOL: kemer(g, a, b); (b == 'kavsak' or b == 'kavsak2' or b == 'atolye') and kemer(g, b, a)
    r = np.random.RandomState(11)
    for ad, n, boy in (('kuyu', 5, 6.), ('kavsak', 5, 2.6), ('tabak', 7, 3.), ('kavsak2', 3, 2.4), ('atolye', 9, 4.4), ('cikmaz', 2, 5.)):
        x, y, R, b = ODA[ad]
        for i in range(n): t = math.tau * (i + .35) / n; q = R * (.62 if ad != 'atolye' else .5); deri(g, x + q * math.cos(t), y + q * math.sin(t), b + (.9 if ad != 'kuyu' else -.5), t + 1.57 + r.uniform(-.3, .3), r.uniform(1., 1.7), boy * r.uniform(.8, 1.1), r.uniform(.85, 1.1))
    x, y, R, b = ODA['tabak']; [gergef(g, x + 4.9 * math.cos(t), y + 4.9 * math.sin(t), t - math.pi / 2) for t in (-.55, .05, .65)]; [kazan(g, x + dx, y + dy) for dx, dy in ((-1.4, -4.6), (1., -4.9), (-.3, 1.2))]
    x, y, R, b = ODA['sarnic']
    for i in range(14): t = i * 2.4; q = 5.9 + .5 * (i % 2); (abs(math.sin(t) + 1) > .25) and kup(g, x + q * math.cos(t), y + q * math.sin(t), .9 + .35 * (i % 3), CINIK if i % 3 else PAS)
    g.boru([(x + 3.1 * math.cos(t), y + .8 + 3.1 * math.sin(t), .12) for t in np.linspace(0, math.tau, 25)], .3, BAZALT[3], 8, BETON)   # kuru havuzun kenari: yilanlar oyunda bunun icinde
    x, y, R, b = ODA['cikmaz']; [g.boru([(x + r.uniform(-2.5, 2.5), y + r.uniform(-2, 2.5), .06)] + [(x + r.uniform(-2.5, 2.5), y + r.uniform(-2, 2.5), .1)], .07, KEMIK, 6, DUZ, PARCA, .05, True) for i in range(9)]
    x, y, R, b = ODA['kor']; [kup(g, x + 2.6 * math.cos(t), y + 2.6 * math.sin(t), 1.1) for t in (-.6, .1, .8)]
    x, y, R, b = ODA['atolye']   # ustanin yeri: alcak daire sedir, dikis tezgahi, igneler, arkada dikilmis dev deri
    g.boru([(x, y + 4.8, 0), (x, y + 4.8, .32)], 3.6, BAZALT[1], 28, BETON, PARCA, 3.4, True); g.boru([(x, y + 4.8, .3), (x, y + 4.8, .38)], 3.45, CINI, 28, BETON, PARCA)
    g.kutu((x, y + 3.5, 1.02), (3.2, 1.1, .14), PARCA, TAHTA, AHSAP); [g.kutu((x + sx * 1.35, y + 3.5, .66), (.16, .9, .62), PARCA, TAHTAK, AHSAP) for sx in (-1, 1)]
    if not g.kati:
        [g.boru([(x - 1.2 + i * .22, y + 3.3, 1.11), (x - 1.16 + i * .22, y + 3.85, 1.11)], .014, h('#c9ccc4'), 5, METAL) for i in range(6)]; bez(g, [(x + .1, y + 3.1, 1.12), (x + 1.45, y + 3.1, 1.12)], [(x + .1, y + 2.9, .5), (x + 1.45, y + 2.9, .45)], PAS, n=6, m=4)
        for a0, a1, c1, c2 in ((.5, 1.2, PAS, DERI), (1.2, 1.94, DERI, KEMIK), (1.94, 2.64, PAS, KEMIK)):   # uc parcadan dikilmis dev deri: arka duvarda yelpaze
            pullu(g, lambda u, v, a0=a0, a1=a1: (x + (6.4 - 5.2 * v) * 1.15 * math.cos((a0 + a1) / 2 - u * (a1 - a0) / 2), y + 8.7 + .12 * u * u, 1.3 + (6.4 - 5.2 * v) * math.sin((a0 + a1) / 2 - u * (a1 - a0) / 2)), 3.4, 5.2, .95, True, False, c1, c2)
        for t in (1.2, 1.94): [g.boru([(x + q * 1.15 * math.cos(t - .035), y + 8.6, 1.3 + q * math.sin(t - .035)), (x + (q + .12) * 1.15 * math.cos(t + .035), y + 8.6, 1.3 + (q + .12) * math.sin(t + .035))], .03, KEMIK, 5, BEZ) for q in np.arange(1.4, 6.3, .32)]
    for s in (-1, 1): kazan(g, x + s * 5.6, y + 1.2, .7); kup(g, x + s * 6.3, y - 2.4, 1.3); gergef(g, x + s * 5.2, y + 5.4, -s * .9)


def ini(kati=False):
    g = Ag(5, False, None, 15, 45, (8, 40), kati); g.kati = kati; kaya_ekle(g, ini_f, (-26, .2, -1.), (42, 82.5, 19.), .9 if kati else .42, ini_renk); esyalar(g); return bitir(g, 'ini')
