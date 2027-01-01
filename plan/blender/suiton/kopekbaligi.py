"""Su köpekbalığı gövdesi (Suikōdan / Daikōdan ortak ANATOMİ ölçüsü; her tekniğin biçimi, boyu, ağzı, izi kendi grup betiğinde).
Kaynak: suiton.mp4 6:16-6:21 (Suikōdan), 14:27-14:38 (Daikōdan): iğ biçimli gövde, sivri konik burun, büyük üçgen sırt yüzgeci (ön kenarı
geriye kavisli), geriye yatık uzun göğüs yüzgeçleri, üst lobu büyük hilal kuyruk, yanda koyu solungaç yarıkları ve küçük koyu göz,
alt çene menteşeden açılır, ağız kıyısı boyunca üçgen dişler. Birim metre, burun +Y, yukarı +Z."""
import numpy as np
from su_akisi import yol_damga, ss, TP


def plaka(al, A, B, C, kal, isi=.1, v=(0, 0, 0)):
    """ince üçgen levha (yüzgeç): köşeleri A B C, yarı kalınlık kal; isi(a, b) ya da sayı (C'ye yaklaştıkça b)"""
    A, B, C = (np.asarray(p, float) for p in (A, B, C))
    L = max(np.linalg.norm(B - A), np.linalg.norm(C - A), np.linalg.norm(C - B)); n = max(2, int(L / (kal * 1.05)))
    for i in range(n + 1):
        for j in range(n + 1 - i):
            a, b = i / n, j / n
            al.damga(A + (B - A) * a + (C - A) * b, kal * (1 - .45 * b), isi(a, b) if callable(isi) else isi, .5, v)


def cene_don(P, A, m):
    """alt çene menteşesi m çevresinde A radyan aşağı aç (YZ düzleminde)"""
    c, s_ = np.cos(A), np.sin(A); m = np.asarray(m, float); P = np.atleast_2d(np.asarray(P, float)) - m
    return np.stack([P[:, 0], P[:, 1] * c + P[:, 2] * s_, -P[:, 1] * s_ + P[:, 2] * c], 1) + m


class Kopekbaligi:
    """L = burundan kuyruk köküne boy. f = yüzme evresi (radyan), agiz = alt çene açısı (radyan), sallan = kuyruk salınımı (L oranı),
    kal = yüzgeç yarı kalınlığı, en = gövde kalınlık oranı, sirt = sırt yüzgeci boy oranı"""
    def __init__(s, L, f=0., agiz=0., sallan=.05, kal=None, en=.105, sirt=.2, v=(0, -6, 0)):
        s.L, s.f, s.A, s.v = L, f, agiz, v
        s.kal = kal or L * .011; s.sirt = sirt
        q = np.linspace(0, 1, 64); s.q = q
        s.y = .5 * L - .92 * L * q
        s.w = L * en * np.interp(q, [0, .035, .1, .2, .38, .58, .78, .92, 1], [.1, .42, .72, .92, 1, .84, .48, .24, .17])
        s.x = sallan * L * np.sin(f - q * 4.5) * q ** 2
        s.z = L * np.interp(q, [0, .15, .5, 1], [-.015, 0, .012, .025])
        s.m = np.array([0, s.Y(.25), s.Z(.25) - .35 * s.W(.25)])      # çene menteşesi

    def X(s, u): return np.interp(u, s.q, s.x)
    def Y(s, u): return np.interp(u, s.q, s.y)
    def Z(s, u): return np.interp(u, s.q, s.z)
    def W(s, u): return np.interp(u, s.q, s.w)
    def P(s, u, dx=0., dz=0.): return np.array([s.X(u) + dx, s.Y(u), s.Z(u) + dz])

    def acik(s):
        return min(1., s.A / .45)

    def govde(s, al, isi=.1, burun_kopuk=.8):
        q = s.q; L = s.L; m = ss(.26, .12, q) * s.acik()                                                  # ağız açıkken baş üst çeneye incelir
        r = s.w * (1 - .3 * m); zc = s.z + .32 * s.w * m
        ii = isi + burun_kopuk * ss(.06, 0, q)
        yol_damga(al, np.stack([s.x, s.y, zc], 1), r, ii, s.v)
        b = (q > .14) & (q < .72)                                                                          # karın: gövde altta biraz derin
        yol_damga(al, np.stack([s.x[b], s.y[b], s.z[b] - .22 * s.w[b]], 1), s.w[b] * .8, isi, s.v)
        u = np.linspace(.04, .25, 12)                                                                      # alt çene (kapalıyken kurulur, A kadar açılır)
        J = np.stack([s.X(u), s.Y(u), s.Z(u) - .42 * s.W(u)], 1)
        rj = s.W(u) * np.interp(u, [.04, .25], [.3, .55])
        if s.acik() > 0: yol_damga(al, cene_don(J, s.A, s.m), rj, isi + .3 * ss(.08, .04, u), s.v)
        al.damga(s.m + [0, .03 * L, .05 * s.W(.25)], s.W(.25) * .55, isi, .5, s.v)                        # gırtlak: ağzın dibi
        # sırt yüzgeci: ön kenar geriye kavisli, tepesi taban arkasının üstünde
        h = s.sirt * L; tb = lambda u: s.P(u, 0, s.W(u) * .9)
        a, b2 = tb(.33), tb(.5); tep = s.P(.53, s.X(.53) * .5, s.W(.5) * .9 + h); tep[1] = s.Y(.535)
        orta = s.P(.38, 0, s.W(.38) * .9 + h * .62)
        kp = lambda a_, b_: isi + .7 * b_ ** 2
        plaka(al, a, orta, tep, s.kal, kp, s.v); plaka(al, a, b2, tep, s.kal, kp, s.v)
        plaka(al, tb(.76), tb(.82), s.P(.84, 0, s.W(.82) * .9 + .045 * L), s.kal * .8, isi, s.v)                 # ikinci sırt yüzgeci
        plaka(al, s.P(.76, 0, -s.W(.76) * .9), s.P(.82, 0, -s.W(.82) * .9), s.P(.85, 0, -s.W(.82) * .9 - .04 * L), s.kal * .8, isi, s.v)  # anal yüzgeç
        for k in (1, -1):                                                                                  # göğüs yüzgeçleri: geriye ve aşağı yatık
            r0 = s.P(.25, k * s.W(.25) * .7, -s.W(.25) * .45); r1 = s.P(.36, k * s.W(.36) * .7, -s.W(.36) * .5)
            uc = s.P(.5, k * (s.W(.3) * .7 + .2 * L), -s.W(.4) * .5 - .12 * L)
            plaka(al, r0, r1, uc, s.kal, kp, s.v)
            plaka(al, s.P(.62, k * s.W(.62) * .6, -s.W(.62) * .8), s.P(.68, k * s.W(.68) * .6, -s.W(.68) * .8), s.P(.73, k * (s.W(.62) * .6 + .04 * L), -s.W(.68) - .04 * L), s.kal * .8, isi, s.v)   # karın yüzgeci
        # kuyruk: üst lobu büyük hilal, yana salınır
        T0 = s.P(1.); ft = .9 * (s.x[-1] - s.x[-4]) / max(1e-4, s.y[-4] - s.y[-1]) * L * .17
        U = T0 + [ft, -.15 * L, .21 * L]; D = T0 + [ft * .6, -.09 * L, -.12 * L]; N = T0 + [ft * .35, -.055 * L, .015 * L]
        Uo = T0 + [ft * .55, -.06 * L, .13 * L]; Do = T0 + [ft * .4, -.03 * L, -.075 * L]
        tu = T0 + [0, .015 * L, .035 * L]; ta = T0 + [0, .015 * L, -.03 * L]
        plaka(al, tu, ta, N, s.kal, isi, s.v)
        plaka(al, tu, Uo, U, s.kal, kp, s.v); plaka(al, tu, N, U, s.kal, kp, s.v)
        plaka(al, ta, Do, D, s.kal, kp, s.v); plaka(al, ta, N, D, s.kal, kp, s.v)
        # koyu çizgiler: göz, ağız çizgisi (kapalıyken)
        for k in (1, -1):
            th = np.linspace(0, TP, 14); u = .12
            al.murekkep(np.stack([s.X(u) + k * s.W(u) * .8 + 0 * th, s.Y(u) + .012 * L * np.cos(th), s.Z(u) + .3 * s.W(u) + .012 * L * np.sin(th)], 1), .008 * L)
            if s.acik() < .3:
                u = np.linspace(.03, .24, 12)
                al.murekkep(np.stack([s.X(u) + k * s.W(u) * .55, s.Y(u), s.Z(u) - .45 * s.W(u)], 1), .006 * L)

    def disler(s, al, boy=.075, n=11, sira=2, isi=1.3):
        """ağız kıyısında üçgen dişler: üst çenede aşağı, alt çenede yukarı; arka sıralar kısa"""
        L = s.L; m = s.acik()
        for k in range(sira):
            for i in range(n):
                q = -1 + 2 * i / (n - 1); u = .045 + .19 * abs(q) ** 1.2 + k * .035
                x = s.X(u) + q / max(1e-3, abs(q)) * min(1, abs(q) * 1.6) * s.W(u) * .78 if q != 0 else s.X(u)
                Lk = boy * L * (1 - .35 * abs(q)) * (1 - .35 * k) * (.45 + .55 * m); w = np.linspace(0, 1, 5)
                ust = np.array([x, s.Y(u), s.Z(u) + .32 * s.W(u) * m - .62 * s.W(u) * (1 - .3 * m)])
                yol_damga(al, ust + np.outer(w * Lk, [0, .1, -1]), .3 * Lk * (1 - w) ** 1.1 + .006, isi, s.v)
                alt = np.array([x * .95, s.Y(u) - .02 * L, s.Z(u) - .42 * s.W(u) + .3 * s.W(u) * np.interp(u, [.04, .25], [.3, .55])])
                yol_damga(al, cene_don(alt + np.outer(w * Lk * .85, [0, .1, 1]), s.A, s.m), .28 * Lk * (1 - w) ** 1.1 + .006, isi, s.v)
