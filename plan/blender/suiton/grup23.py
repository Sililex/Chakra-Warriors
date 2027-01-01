"""Suiton grup 23 — Suien klanı II: Ryokuu, Ryūsō, Shugo Izumi, Chakra Junkan, Eiyū no Hana.
Birim metre, ileri = +Y, yukarı = +Z. blender -b --python grup23.py -- [id]
Kaynak: kullanıcının klan sayfası (Desktop/image.png, 2026-12-14) + eski oyun kodu (suien_fx.gd) ölçüleri: Ryokuu 14 m yarıçap, bulut 19 m;
Ryūsō 0.32 sn atılış; Shugo Izumi 4.6 m kubbe (içindeki görünmeli: akan su telleri arası açık); Chakra Junkan beden çevresi şerit;
Eiyū no Hana S=2.9 nilüfer (tomurcuk 0.55, açılış 0.6-0.92, patlama 0.95, sönüş 2.0 sn)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *
from grup21 import _sicrama, _patla, _halka, BK, BF, BP

fr = lambda x: x - np.floor(x)


# ================================================================ Ryokuu
def j_suien_ryokuu():
    """'bulut' 19 m'de dönen yeşil su bulutu, altından sarkan ters huni (döngü, merkez = bulut tabanı);
    'yagmur' 9.4 m kare, 4.75 m boy yağmur dilimi (22 m/sn düşen kalın çizgiler; döngü 0.216 sn, oyunda 3x3x4 dizilir);
    'zemin' 9.4 m karede açılıp kapanan damla halkaları (döngü)."""
    T = Teknik('suien_ryokuu')
    S = 3.0; R = 16.
    def bulut(al, t):
        f = TP * t / S
        for k in range(5):                                                                                # kollu disk
            w = np.linspace(0, 1, 36); r = R * (1 - w * .9); a = k * TP / 5 + f + w * 3.6
            yol_damga(al, np.stack([np.cos(a) * r, np.sin(a) * r, .4 * np.sin(w * 7 + k)], 1), 1.3 * (1 - .5 * w) + .2, .08 + .85 * (np.sin(w * 20 - f * 2) > .75), (0, 0, 0))
        rng = np.random.default_rng(231)
        for _ in range(40):                                                                               # kabarık gövde
            a = rng.uniform(0, TP) + f * .3; r = np.sqrt(rng.uniform()) * R * .9
            al.damga(np.array([np.cos(a) * r, np.sin(a) * r, rng.uniform(.2, 1.4)]), rng.uniform(1.0, 1.8), .05, .5, (0, 0, 0))
        for k in range(3):                                                                                # sarkan ters huni
            w = np.linspace(0, 1, 20); r = 6.0 * (1 - .85 * w); a = k * TP / 3 - f * 1.3 + w * 3
            yol_damga(al, np.stack([np.cos(a) * r, np.sin(a) * r, -4.0 * w], 1), .6 * (1 - .6 * w) + .1, .1 + .85 * (w > .85), (0, 0, -2))
    T.parca('bulut', 10, S, ((-18., -18., -5.), (18., 18., 3.6)), .2, .18, bulut, dongu=True, adapt=.3, pay=.2, boya=BK)
    Sy = 4.75 / 22.; W = 4.7
    def yagmur(al, t):
        rng = np.random.default_rng(232)
        for _ in range(16):
            x, y = rng.uniform(-W, W, 2); z0 = rng.uniform(0, 4.75)
            z = fr((z0 - 22 * t) / 4.75) * 4.75
            for zz in (z, z - 4.75, z + 4.75):                                                            # dilim sınırında kesilmez
                w = np.linspace(0, 1, 6); P = np.stack([x + 0 * w, y + 0 * w, zz + 1.1 * w], 1)
                m = (P[:, 2] > -.1) & (P[:, 2] < 4.85)
                if m.sum() > 1:
                    yol_damga(al, P[m], (.022 + .01 * w[m]), .2 + .7 * w[m], (0, 0, -6))
    T.parca('yagmur', 6, Sy, ((-W - .3, -W - .3, -.2), (W + .3, W + .3, 4.95)), .025, .022, yagmur, dongu=True, adapt=.3, pay=.05, boya=BF)
    Sz = .6
    def zemin(al, t):
        rng = np.random.default_rng(233)
        for _ in range(14):
            x, y = rng.uniform(-W, W, 2); q = fr(rng.uniform() + t / Sz)
            r = .1 + .5 * q
            for i in range(14):
                a = i * TP / 14
                al.damga(np.array([x + np.cos(a) * r, y + np.sin(a) * r, .04]), .06 * (1 - q) + .015, .8, .5, (np.cos(a), np.sin(a), 0))
    T.parca('zemin', 6, Sz, ((-W - .8, -W - .8, -.2), (W + .8, W + .8, .3)), .03, .025, zemin, dongu=True, adapt=.25, pay=.03, boya=BP)
    T.bitir()


# ================================================================ Ryūsō
def j_suien_ryuso():
    """'binek' yapanı taşıyan, hemen arkasında kabaran, öne (+Y) kıvrılan 3 m dalga sırtı (döngü; merkez yapanın 1.6 m gerisi);
    'cik' ayak altından fışkırma; 'bit' atılış sonunda dağılan dalga; iz: ıslak şerit."""
    T = Teknik('suien_ryuso')
    S = .3
    def binek(al, t):
        f = TP * t / S
        K = dalga_kesit(10, kivrim=1.0)
        for i in range(26):
            u = i / 25.; x = (u - .5) * 3.2; hk = np.sin(np.pi * u) ** .6
            for q, (y, z) in enumerate(K):
                v = q / (len(K) - 1.)
                al.damga(np.array([x, y * .8 * hk, z * 1.3 * hk]), .16 - .05 * v, .08 + .85 * (v > .7), .5, (0, 4, 1))
        for i in range(10):                                                                               # arkaya akan iz dilleri
            u = (i + .5) / 10; w = np.linspace(0, 1, 7)
            yol_damga(al, np.stack([(u - .5) * 3.0 * (1 - .3 * w), -w * 3.5, .3 * (1 - w) + .1 * np.sin(f + i)], 1), .12 * (1 - w) + .03, .4 + .6 * w, (0, -4, 0))
    T.parca('binek', 6, S, ((-2.2, -4.0, -.3), (2.2, 1.8, 2.6)), .035, .03, binek, dongu=True, adapt=.3, pay=.05, boya=BF)
    C = .5
    T.parca('cik', 5, C, ((-2.4, -2.4, -.3), (2.4, 2.4, 2.4)), .035, .03, lambda al, t: [_sicrama(al, 1.2, ss(0, C * .4, t), ss(C * .4, C, t), n=12, h=1.4, kal=.12),
            _patla(al, ss(0, C * .4, t), ss(C * .4, C, t), R=1.4, n=12, kal=.09, seed=234, gr=1.2, yon=(0, -1, 1))], adapt=.3, pay=.03, boya=BP)
    B = .6
    T.parca('bit', 6, B, ((-3.0, -3.0, -.3), (3.0, 3.0, 2.8)), .04, .035, lambda al, t: [_sicrama(al, 1.8, ss(0, B * .4, t), ss(B * .4, B, t), n=16, h=1.6, kal=.14),
            _patla(al, ss(0, B * .4, t), ss(B * .4, B, t), R=1.8, n=16, kal=.11, seed=235, gr=1.6, yon=(0, .6, 1))], adapt=.3, pay=.03, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.92, .6, abs(x) * 1.8 + .12 * g(5, 3)))
    T.bitir()


# ================================================================ Shugo Izumi
def j_suien_shugo_izumi():
    """'kubbe' 4.6 m su kubbesi: tepeden aşağı akan kalın su telleri (aralarından içerisi görünür), tepede pınar ağzı, dipte dönen
    su halkası (döngü); 'yut' mermiyi yutan küçük sıçrama (+Y = dışa)."""
    T = Teknik('suien_shugo_izumi')
    S = 1.0; R = 4.6
    def kubbe(al, t):
        f = TP * t / S
        for i in range(22):                                                                               # meridyen telleri, aşağı akar
            a = i * TP / 22 + .08 * np.sin(f + i); th = np.linspace(.08, np.pi / 2, 26)
            P = np.stack([np.cos(a) * np.sin(th) * R, np.sin(a) * np.sin(th) * R, np.cos(th) * R * .95], 1)
            yol_damga(al, P, .2 + .04 * np.sin(th * 6 + f * 2 + i), .08 + .85 * (np.sin(th * 9 + f * 3 + i * 1.3) > .82), (0, 0, -3))
        for k in range(3):                                                                                # enlem halkaları (ızgara)
            th = [.55, 1.0, 1.3][k]
            for i in range(60):
                a = i * TP / 60 + f * (.2 if k % 2 else -.2)
                al.damga(np.array([np.cos(a) * np.sin(th) * R, np.sin(a) * np.sin(th) * R, np.cos(th) * R * .95]), .1, .6 * (i % 6 == 0) + .1, .5, (-np.sin(a), np.cos(a), 0))
        al.damga(np.array([0, 0, R * .95]), .45, .9, .5, (0, 0, 1))                                      # tepe pınarı
        for i in range(48):                                                                               # dip halkası
            a = i * TP / 48 + f * .6
            al.damga(np.array([np.cos(a) * R * 1.02, np.sin(a) * R * 1.02, .2 + .1 * np.sin(a * 4 + f * 2)]), .3, .8 * (i % 4 == 0) + .1, .5, (-np.sin(a) * 3, np.cos(a) * 3, 0))
    T.parca('kubbe', 8, S, ((-5.2, -5.2, -.3), (5.2, 5.2, 5.0)), .07, .06, kubbe, dongu=True, adapt=.3, pay=.08, boya=BF)
    Y = .4
    T.parca('yut', 4, Y, ((-1.3, -1.3, -1.3), (1.3, 1.3, 1.3)), .02, .016, lambda al, t: [_patla(al, ss(0, Y * .4, t), ss(Y * .4, Y, t), R=.8, n=10, kal=.06, seed=236, gr=.5, yon=(0, 1.2, 0))], adapt=.3, pay=.02, boya=BP)
    T.bitir()


# ================================================================ Chakra Junkan
def j_suien_chakra_junkan():
    """'serit' bedeni saran üç yeşim su şeridi (biri ters döner), 3.2 m yükselip incelir; ayak çevresinde dönen halka (döngü);
    'cik' açılışta bedenden fışkıran su."""
    T = Teknik('suien_chakra_junkan')
    S = .9
    def serit(al, t):
        f = TP * t / S
        for k in range(3):
            sg = 1 if k != 1 else -1; w = np.linspace(0, 1, 70); r = (.95 - .12 * k) * (1 - .35 * w)
            a = k * TP / 3 + sg * (f + w * TP * 2.2)
            yol_damga(al, np.stack([np.cos(a) * r, np.sin(a) * r, .1 + 3.1 * w], 1), .09 * (1 - .6 * w) + .02, .1 + .85 * (np.sin(w * 22 - f * 2 + k) > .78), (0, 0, 2))
        for i in range(30):
            a = i * TP / 30 - f
            al.damga(np.array([np.cos(a) * 1.05, np.sin(a) * 1.05, .08]), .09, .8 * (i % 3 == 0) + .1, .5, (-np.sin(a), np.cos(a), 0))
    T.parca('serit', 8, S, ((-1.4, -1.4, -.2), (1.4, 1.4, 3.6)), .02, .016, serit, dongu=True, adapt=.3, pay=.03, boya=BF)
    C = .7
    T.parca('cik', 6, C, ((-3.0, -3.0, -.3), (3.0, 3.0, 3.6)), .035, .03, lambda al, t: [_patla(al, ss(0, C * .4, t), ss(C * .4, C, t), R=2.4, n=22, kal=.1, seed=237, gr=1.8, yon=(0, 0, 1.4)),
            _halka(al, .6 + 2.2 * ss(0, C, t), ss(C * .5, C, t), kal=.1, n=36)], adapt=.3, pay=.03, boya=BP)
    T.bitir()


# ================================================================ Eiyū no Hana
def j_suien_eiyu_no_hana():
    """'cicek' yerden yükselen yeşim nilüfer (2.0 sn): tomurcuk (0-0.55), açılış (0.6-0.92), 0.95'te patlayıp yapraklar aşağı yatar,
    erir; ortada burgulu sap. 'gayzer' patlamada 14 m fışkıran sütun; 'dalga' yerde 10 m'ye yayılan halka dalga."""
    T = Teknik('suien_eiyu_no_hana')
    D = 2.0; SC = 2.9
    RINGS = [(14, 1.3, 1.15, .3, .5), (10, .9, 1.3, .75, .3), (16, 1.75, .9, -.08, .7)]   # adet, boy, tomurcuk açısı, açık açı, taban yarıçapı
    def cicek(al, t):
        yuk = ss(0, .55, t) * (1 + .12 * np.sin(np.pi * ss(.3, .7, t)))
        ac = ss(.6, .92, t); dus = ss(.95, 1.45, t); er = ss(1.3, 1.95, t)
        for ri, (n, L, e0, e1, b) in enumerate(RINGS):
            for k in range(n):
                a = k * TP / n + ri * .2 + (.1 if ri == 2 else 0)
                el = (e0 + (e1 - e0) * ac) * (1 - dus) + (-.35) * dus
                o = np.array([np.cos(a), np.sin(a), 0]); side = np.array([-np.sin(a), np.cos(a), 0])
                d = o * np.cos(el) + np.array([0, 0, 1]) * np.sin(el)
                nrm = np.cross(side, d)
                Ls = L * SC * (1 - .5 * er)
                for j in range(12):
                    w = (j + .5) / 12
                    gen = np.sin(np.pi * min(1, w * 1.05)) ** .7 * .32 * SC * (1 - .5 * er) * (.9 + .2 * (ri == 2))
                    for s in np.linspace(-1, 1, 5):
                        p = o * b * SC * .4 + d * Ls * w + side * s * gen + nrm * .25 * SC * s * s * (1 - .5 * w)
                        p = p * np.array([1, 1, yuk]) + np.array([0, 0, .1])
                        al.damga(p, (.11 * SC / 2.9) * (1 - .6 * er) + .02, .08 + .85 * (abs(s) > .7) + .3 * (w > .88), .5, d * 2)
        w = np.linspace(0, 1, 30)                                                                         # sap burgusu
        for k in range(3):
            a = k * TP / 3 + t * 9 + w * 6
            r = 1.1 * SC * .35 * (1 - .4 * w) * (1 - dus)
            yol_damga(al, np.stack([np.cos(a) * r, np.sin(a) * r, 1.6 * SC * .55 * w * yuk], 1), .18 * (1 - er) + .03, .1 + .85 * (w > .85), (0, 0, 3))
    T.parca('cicek', 16, D, ((-6.6, -6.6, -.3), (6.6, 6.6, 6.4)), .09, .08, cicek, adapt=.35, pay=.08, boya=BF)
    G = 1.15
    def gayzer(al, t):
        f = TP * t / .3
        cik = ss(0, .18, t); cok = ss(.43, G, t)
        Hh = 14.0 * cik * (1 - cok * .97) + .1; r0 = 2.3 * (1 + .6 * cok)
        n = int(max(4, Hh / .4))
        for j in range(n):
            v = j / (n - 1.); rr = r0 * (1 - .4 * v) * (1 + .07 * np.sin(v * 16 - f))
            for i in range(16):
                a = i * TP / 16 + v * 4 - f * .4
                al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, Hh * v]), .45, .08 + .85 * (np.sin(a * 2 - v * 12 + f) > .8), .5, (0, 0, 8))
        for i in range(20):
            a = i * TP / 20; w = np.linspace(0, 1, 8)
            yol_damga(al, np.stack([np.cos(a) * (r0 * .6 + w * 4), np.sin(a) * (r0 * .6 + w * 4), Hh + 1.6 * np.sin(np.pi * w * .7) - w ** 2 * 5 * (.5 + cok)], 1), (.3 * (1 - w) + .06) * (1 - .5 * cok), .6 + .4 * w, (np.cos(a), np.sin(a), -2))
    T.parca('gayzer', 10, G, ((-7.5, -7.5, -.3), (7.5, 7.5, 16.5)), .1, .09, gayzer, adapt=.35, pay=.1, boya=BF)
    Dl = .9
    def dalga(al, t):
        u = ss(0, Dl, t); son = ss(Dl * .5, Dl, t)
        R = 2 + 12 * (1 - (1 - u) ** 2)
        for i in range(80):
            a = i * TP / 80
            for q in range(4):
                v = q / 3.
                al.damga(np.array([np.cos(a) * (R - v * .6), np.sin(a) * (R - v * .6), .1 + .7 * np.sin(np.pi * v) * (1 - son)]), .22 * (1 - .6 * son) + .03, .1 + .85 * (q == 1), .5, (np.cos(a) * 4, np.sin(a) * 4, 0))
    T.parca('dalga', 8, Dl, ((-14.8, -14.8, -.3), (14.8, 14.8, 1.4)), .1, .09, dalga, adapt=.3, pay=.08, boya=BP)
    T.bitir()


if __name__ == '__main__':
    calistir(globals())
