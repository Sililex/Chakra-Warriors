"""Taijutsu grup 12: Hakke Sanjūni Shō, Hakke Hyakunijūhachi Shō, Hakke Hasangeki, Funato: Isō Ryōdan.  bash bl.sh grup_12.py -- id
Oyun kodu godot/scripts/combat/fx/taijutsu_g12.gd."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *
from grup_10 import kutu

HYUGA = ('FFFFFF', 'E6F4FF', 'A6D2FF', '62A6F4', '3C82E8')           # Hyūga chakrası: ak öz, açık mavi kenar (kontur da mavi: koyu kabuk yok)
TRIGRAM = ('D8FFE8', '58F0A0', '28D880', '14A860', '0A8A44')   # ref refs/hakke_sanjuni_sho/0-1: yerde parlayan yeşil ince çizgiler (koyu kontur yok)
TOZ = ('D8C4A0', 'A88E68', '7A6248', '4E3C2A', '1A120C')
KESIK = ('FFFFFF', 'FFF8F0', 'E8D8D0', 'C02020', '300404')            # kıskaç kesiği: ak çizgi, kızıl kenar
DENIZ = ('FFFFFF', 'E8F6FF', 'A8D8F0', '3A88B8', '0A2030')


def serit(a, P, w, ton=0, h=.004, z=0.):
    """yere yatık ince parlak şerit (konturSUZ): XY düzleminde P noktaları boyunca, en w"""
    P = [np.asarray(q, float) for q in P]
    for A, B in zip(P[:-1], P[1:]):
        d = B - A; L = np.linalg.norm(d)
        if L < 1e-6: continue
        n = V3(-d[1], d[0], 0) / L * w / 2; Z = V3(0, 0, z); H = V3(0, 0, h)
        V = [A - n + Z, B - n + Z, B + n + Z, A + n + Z]; V = V + [q + H for q in V]
        a.kati(np.array(V), [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], tonlar=(ton, ton, ton), kontur=False)


def cember(a, R, w, ton=0, n=64, z=0., g0=0., g1=6.2832):
    serit(a, [V3(math.cos(g) * R, math.sin(g) * R, 0) for g in np.linspace(g0, g1, n)], w, ton, z=z)


def trigram(T, ad):
    """ref 0/1: birim yarıçap; ince dış / orta / iç çember, aradaki bantta sekiz trigram (üç çizgi, bütün / kırık),
    dış bantta küçük işaretler, ortada parlak yin-yang virgülü (karşı yarısı yerin kendisi) + karşı nokta"""
    def alan(a, i, t):
        cember(a, 1.0, .02, 1); cember(a, .70, .016, 1); cember(a, .44, .012, 1)
        for k in range(8):
            g = k * 6.283 / 8 + 6.283 / 16; rad = V3(math.cos(g), math.sin(g), 0); tang = V3(-math.sin(g), math.cos(g), 0); cen = rad * .57
            for line in range(3):
                p0 = cen + rad * (line - 1) * .045; w = .17
                if (k >> line) & 1: serit(a, [p0 - tang * w / 2, p0 + tang * w / 2], .026, 1, z=.002)
                else:
                    for sg in (-1, 1): serit(a, [p0 + tang * sg * w * .1, p0 + tang * sg * w / 2], .026, 1, z=.002)
            g2 = g + 6.283 / 16; c2 = V3(math.cos(g2), math.sin(g2), 0) * .85; t2 = V3(-math.sin(g2), math.cos(g2), 0); r2 = V3(math.cos(g2), math.sin(g2), 0)
            serit(a, [c2 - t2 * .06, c2 + t2 * .06], .02, 1, z=.002); serit(a, [c2 - r2 * .05, c2 + r2 * .05], .02, 1, z=.002)   # dış bant işareti
            serit(a, [c2 - t2 * .04 + r2 * .04, c2 + t2 * .04 - r2 * .04], .016, 1, z=.002)
        R = .34                                                      # yin-yang: parlak virgül tek düz çokgen (dış sağ yarım çember + üst küçük şişkinlik - alt küçük oyuk)
        P = [V3(R * math.cos(g), R * math.sin(g), 0) for g in np.linspace(-1.5708, 1.5708, 40)]
        P += [V3(R / 2 * math.cos(g), R / 2 + R / 2 * math.sin(g), 0) for g in np.linspace(1.5708, 4.7124, 24)[1:]]
        P += [V3(R / 2 * math.cos(g), -R / 2 + R / 2 * math.sin(g), 0) for g in np.linspace(1.5708, -1.5708, 24)[1:-1]]
        n = len(P); Vv = np.array(P + [q + V3(0, 0, .004) for q in P])
        a.kati(Vv, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], tonlar=(1, 1, 1), kontur=False)
        cember(a, R, .016, 1, z=.003)
        top(a, (0, -R / 2, .002), R / 8, RS(3), olc=(1, 1, .03), ton=(1, 1, 1), n=4, m=28, boz=0, kon=.004)
    T.parca(ad, [0], 1., alan, TRIGRAM, dongu=True)


def el_alevi(T):
    z, s = kare(4, 20)
    def el(a, i, t):                                             # el kemiğinde avucu saran ince ak-mavi chakra dilleri (döngü)
        r = RS(2 + i)
        for k in range(6): g = 6.283 * k / 6 + i * .6; b = V3(math.cos(g) * .045, -.08, math.sin(g) * .045); diken(a, b, b + V3(math.cos(g) * .04, -.04, math.sin(g) * .04 + .1 + .04 * math.sin(i + k)), .022, r, 4, (0, 1, 1), kon=.006, egri=.35)
    T.parca('el', z, s, el, HYUGA, dongu=True)


def serit_parca(T):
    z, s = kare(4)
    def seritp(a, i, t):                                         # el → tenketsu: +Y 0..1 ince chakra izi + iki soluk ardıl iz (oyunda boyu uzatılır)
        r = RS(5)
        if i == 3: return soluk(a, r)
        b = [1, .7, .35][i]
        cizgi(a, V3(0, .05 + t * .5, 0), V3(0, 1, 0), .035 * b + .006, ton=0)
        for k, (dx, dz) in enumerate(((.07, .03), (-.06, -.04))): cizgi(a, V3(dx, .15 + t * .6, dz), V3(dx * .4, .9, dz * .4), .018 * b + .004, ton=1 + k)
    T.parca('serit', z, s, seritp, HYUGA)


def hakke_ortak(T, buyuk):
    trigram(T, 'alan')
    el_alevi(T)
    serit_parca(T)
    z, s = kare(4)
    def vur(a, i, t):                                            # tenketsu darbesi: küçük keskin chakra yıldızı + bedenin içinden arkaya çıkan iğne
        r = RS(10 + i)
        if i == 3: return soluk(a, r)
        b = [.7, 1, .45][i]
        yildiz(a, (0, 0, 0), .2 * b, 7, RS(11), .07, .2, (0, 0, 1), yassi=((0, 1, 0), .35))
        diken(a, V3(0, -.05, 0), V3(0, .45 * b + .1, 0), .02 * b + .005, r, 3, (0, 0, 1), kon=.006)
    T.parca('avuc', z, s, vur, HYUGA)
    z, s = kare(7)
    def son(a, i, t):                                            # son darbe: chakra bedeni delip arkadan fışkırır (ileri iğneler) + önde keskin yıldız
        r = RS(20)
        if i == 6: return soluk(a, r)
        b = [.6, 1, 1, .8, .5, .25][i]
        yildiz(a, (0, -.1, 0), .55 * b, 11, RS(21), .06, .18, (0, 0, 1), yassi=((0, 1, 0), .3))
        for k in range(9):
            rr = RS(22 + k); o = V3(rr.uniform(-.25, .25), 0, rr.uniform(-.35, .35)); dd = birim(V3(rr.uniform(-.25, .25), 1, rr.uniform(-.2, .3)))
            diken(a, o + V3(0, .1, 0), o + V3(0, .1, 0) + dd * (1.1 * b + .2) * rr.uniform(.6, 1.1), .045 * b + .01, rr, 3, (0, 1, 1), kon=.008)
    T.parca('son', z, s, son, HYUGA)
    z, s = kare(8)
    def dalga(a, i, t):                                          # yerde birim yarıçaplı dışa açılan İNCE parlak çember (duvar değil)
        r = RS(30)
        if i == 7: return soluk(a, r)
        cember(a, .2 + t * 1.1, .022 * (1 - i / 8) + .004, 1, z=.004)
        if buyuk: cember(a, .1 + t * .8, .014 * (1 - i / 8) + .003, 2, z=.004)
    T.parca('dalga', z, s, dalga, TRIGRAM)
    if buyuk:
        z, s = kare(5)
        def aslan(a, i, t):                                      # ardıl kol: hedefe doğru kavis çizen ince ak-mavi savuruş izi (+Y hedefe)
            r = RS(40)
            if i == 4: return soluk(a, r)
            b = [.6, 1, .7, .35][i]
            yay(a, (0, 0, 0), (0, 0, 1), (0, -1, 0), .55, -1.2 + t * 1.2, 1.2 + t * .6, .05 * b + .01, .015, r, 14, (0, 0, 1), uc=.3)
            yay(a, (0, .05, 0), (0, 0, 1), (0, -1, 0), .45, -.9 + t * 1.2, 1.0 + t * .6, .03 * b + .006, .01, r, 12, (1, 1, 2), uc=.3)
        T.parca('aslan', z, s, aslan, HYUGA)


def j_hakke_sanjuni_sho():
    T = Teknik('hakke_sanjuni_sho'); hakke_ortak(T, False); T.bitir()


def j_hakke_hyakunijuhachi_sho():
    T = Teknik('hakke_hyakunijuhachi_sho'); hakke_ortak(T, True); T.bitir()


def avuc_sil(a, r, ton=(0, 0, 1), kon=.02):
    """ref hasangeki/1: açık avuç silüeti (+Y ileri bakar): yassı yuvarlak avuç + dört yuvarlak parmak + yana açık başparmak; kutu yok"""
    top(a, (0, 0, .05), .56, r, olc=(1, .16, 1.0), ton=ton, n=5, m=18, kon=kon, boz=.01)
    for k in range(4):
        x = (-1.5 + k) * .17; L = (.42, .5, .47, .36)[k]
        top(a, (x, 0, .48 + L * .75), 1., r, olc=(.095, .08, L * .8), ton=ton, n=5, m=12, kon=kon, boz=.01)
    top(a, (.6, 0, .2), 1., r, olc=(.24, .08, .1), ton=ton, n=5, m=12, kon=kon, boz=.01)


# ================================================================ Hakke Hasangeki: ref 0/2 avuçtan ileri dev beyaz hava basıncı, ref 1 açık avuç
def j_hakke_hasangeki():
    T = Teknik('hakke_hasangeki')
    el_alevi(T)
    z, s = kare(6)
    def topla(a, i, t):                                          # ele toplanan ince ak çizgiler (1.7 m'den içe)
        r = RS(10)
        if i == 5: return soluk(a, r)
        for k in range(10): d = birim(RS(11 + k).normal(0, 1, 3)); q = 1.7 * (1 - t / .3) + .15; cizgi(a, d * q, d * q * .5, .025)
    T.parca('topla', z, s, topla, HYUGA)
    def dev(a, i, t):                                            # dev chakra avucu: parlak öz, mavi kenar + arkasında akan basınç izleri
        r = RS(20); avuc_sil(a, r)
        for k in range(9):
            rr = RS(21 + k); x = rr.uniform(-.5, .5); zz = rr.uniform(-.4, .9); cizgi(a, V3(x, -.15, zz), V3(x * 1.2, -rr.uniform(1.4, 2.6), zz * 1.1), .04, ton=1 + k % 2)
    T.parca('dev', [0], 1., dev, HYUGA, dongu=True)
    z, s = kare(8)
    def basinc(a, i, t):                                         # ileri fışkıran hava basıncı: avuç önünden açılan yoğun ak çizgi demeti (halka / duvar yok)
        r = RS(30)
        if i == 7: return soluk(a, r)
        b = max(0, 1 - i / 7)
        for k in range(34):
            rr = RS(31 + k); off = V3(rr.uniform(-.7, .7), 0, rr.uniform(-.5, .8)); sp = V3(rr.uniform(-.2, .2), 0, rr.uniform(-.05, .14)); L = rr.uniform(8, 14)
            q0 = max(0, t * 2.2 - .45); q1 = min(1, t * 2.2)
            if q1 - q0 < .02: continue
            A = off + (V3(0, 1, 0) + sp * q0) * L * q0; B = off + (V3(0, 1, 0) + sp * q1) * L * q1
            cizgi(a, A, B, (.1 if k < 10 else .05) * b + .01, ton=0 if k < 10 else 1)
    T.parca('basinc', z, s, basinc, HYUGA)
    z, s = kare(14)
    def moloz(a, i, t):                                          # yarık boyunca (2 → 14 m) kademeli taş + toz
        r = RS(40)
        if i == 13: return soluk(a, r)
        for k in range(7):
            tk = t - k * .04
            if tk <= 0: continue
            y = 2 + k * 2
            for m in range(4): rr = RS(41 + k * 5 + m); top(a, (rr.uniform(-.9, .9), y + tk * 2, .5 + tk * rr.uniform(2, 4) - 4 * tk * tk), .28 * max(0, 1 - i / 13) + .04, r, ton=(0, 1, 2), n=3, m=6)
            savrul(a, tk, (0, y, 0), 4, 50 + k, (3., 6.), 1.5, (.05, .18), ton=(1, 2, 3))
    T.parca('moloz', z, s, moloz, TOZ)
    z, s = kare(4)
    def parilti(a, i, t):
        r = RS(50)
        if i == 3: return soluk(a, r)
        yildiz(a, (0, 0, 0), 1.0 * [.6, 1, .5][i], 8, RS(51), .06, .15, (0, 0, 1))
    T.parca('parilti', z, s, parilti, HYUGA)
    T.iz('oluk', [(np.array([[0, -6.5], [.15, -2], [-.1, 2], [0, 6.5]]), np.array([.6, 1, 1, .5]))] + [(np.array([[sx * .9, -6], [sx * 1.1, 6]]), np.array([.25, .1])) for sx in (-1, 1)] + catlak(RS(60), 6.5, 6, .3, (.3, .6), .25), 7.0, ('5A4834', '22180E'), '000000', kalin=.2)
    T.bitir()


# ================================================================ Funato: Isō Ryōdan — kıskaçla atılış, makas gibi kapanan kesik
def j_funato_iso_ryodan():
    T = Teknik('funato_iso_ryodan')
    z, s = kare(5)
    def hiz(a, i, t):                                            # +Y 0..1 (oyunda uzar): beden boyunca ince ak hız çizgileri + ayak dibinden deniz damlaları
        r = RS(10)
        if i == 4: return soluk(a, r)
        for k in range(8): rr = RS(11 + k); x = rr.uniform(-.7, .7); zz = rr.uniform(.4, 1.8); y0 = rr.uniform(.1, .5) + t * .8; cizgi(a, (x, y0, zz), (x, min(1, y0 + rr.uniform(.3, .6)), zz), .025 * (1 - i / 5))
        for k in range(6): rr = RS(21 + k); top(a, (rr.uniform(-.3, .3), -t * .3, .1 + t * 2.4 - 7 * t * t), .05, r, ton=(3, 3, 3), n=2, m=6, kon=.01)
    T.parca('hiz', z, s, hiz, DENIZ)
    z, s = kare(8)
    def makas(a, i, t):                                          # iki ak hilal (üst/alt) birbirine kapanır, yerinde yatay ince ak-kızıl kesik çizgisi uzar ve söner
        r = RS(30)
        if i == 7: return soluk(a, r)
        if i < 3:
            q = [.62, .3, .02][i]
            for sg in (1, -1): yay(a, (0, 0, sg * (q + .55)), (0, 1, 0), (0, 0, -sg), .6, -1.2, 1.2, .18, .04, r, 14, (0, 1, 2))
        else:
            u = min(1, (i - 2) / 2); w = [.09, .08, .06, .04][i - 3]; L = 1.0 * (.3 + .7 * u)
            a.ark(np.array([[-L, 0, 0], [0, 0, 0], [L, 0, 0]]), [.004, w, .004], .5, oz=.55, kon=.4, kat=2, nab=0, sivri=(1, 1), yan=4)
    T.parca('makas', z, s, makas, KESIK)
    T.bitir()


if __name__ == '__main__': calistir(globals())
