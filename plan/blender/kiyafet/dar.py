"""dar.py — yeni setler için bedene OTURAN pantolon (2026-12-28, kullanıcı: "şalvar gibi yapma, ninja bunlar").
Yöntem onaylı İryōnin pantolonundan: bedenin kendi kalça + bacak derisi kesilir, boya göre 5-9 mm şişirilir, iç uylukta karşı bacağa
uzaklığın %45'ini geçmez (bacak arası birbirine geçmez). Ortak giysi.pantolon'a DOKUNMAZ (onaylı eski setler onu kullanır).
kullanım: import dar; dar.tak(G)  → G.alt(...) artık dar pantolon kurar. pay = (paça, baldır, diz, uyluk, kalça) mm; bol = baldırdan dize ek pay (m)"""
import numpy as np, kit as K, yeni as Y
from kit import ss, nrm
from scipy.spatial import cKDTree

PAY = (.0045, .0065, .0072, .0080, .0068)


def dar_pantolon(s, renk, pa, bol=0.0, yig=True, dikis=True, pay=PAY):
    o, T, j = s.o, s.T, s.j; renk = np.asarray(renk, float); kalca = s.kalca; diz = s.diz; bel_p = kalca + .050 * o; cat = j["LeftUpperLeg"][1] - .050 * o; zh = j["Hips"][2]; bi = T.P.ad.index
    y_ = T.v[:, 1]; s_ = np.where(T.kolW < .05, np.minimum(bel_p - y_, y_ - pa), -1)
    v, f, W, n = K.kes(T.v, T.f, s_, T.W, T.n); v, f, W, n = K.en_buyuk(v, f, W, n); n = nrm(n)
    p0, p1, p2, p3, p4 = pay
    xp = np.maximum.accumulate(np.array([pa, pa + .030 * o, pa + .070 * o, diz - .03 * o, diz + .08 * o, cat, kalca, bel_p])) + np.arange(8) * 1e-5   # şort / diz üstü paçada sıra bozulmasın
    py = np.interp(v[:, 1], xp, [p0, p1 + .0030 * yig, p1, p2, p3, p3, p4, p4 - .0010]) * o
    py = py + bol * ss(pa + .04 * o, pa + .12 * o, v[:, 1]) * ss(cat, diz, v[:, 1])
    yan = np.sign(v[:, 0]); bacak = v[:, 1] < cat - .02 * o
    for sg in (1, -1):
        a_ = bacak & (yan == sg); b_ = bacak & (yan == -sg)
        if a_.any() and b_.any(): dd = cKDTree(v[b_]).query(v[a_])[0]; py[a_] = np.minimum(py[a_], .45 * dd)
    v = v + n * py[:, None]; v = K.duzle(v, f, 10)
    n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x - yan * .09 * o, z - zh)
    h = .0016 * np.exp(-((y - pa - .035 * o) / (.022 * o)) ** 2) * np.sin(y * 170 / o + 1.5 * np.sin(an * 3)) * yig                  # bilekte hafif büzgü
    h += .0010 * ss(cat, diz, y) * ss(pa + .05 * o, diz - .03 * o, y) * np.sin(an * 4 + 1.2 * np.sin(y * 30 / o))                     # dikey düşüş
    h += .0014 * np.exp(-((y - diz) / (.040 * o)) ** 2) * np.sin(an * 3 + (y - diz) * 90 / o) * ss(.4, -.5, np.cos(an))              # diz arkası kırışığı
    h += .0012 * np.exp(-((y - cat + .02 * o) / (.035 * o)) ** 2) * np.sin(an * 2 + x * 60 / o) * ss(.6, .95, np.abs(np.cos(an)))    # kasık kırışığı
    v = K.duzle(v + n * (h * o)[:, None], f, 1)
    Hh = np.zeros_like(W); Hh[:, bi("Hips")] = 1; k_ = ss(kalca - .02 * o, bel_p, v[:, 1])[:, None]; W = W * (1 - k_) + Hh * k_
    V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3)
    s.T.ekle("pant", V2, F2, np.where((ast > .6)[:, None], renk * .72, s.boya(v, f, renk)[src]), W[src]); s.carp.append((v, f)); s.yuzey(v, f, W); s.hedef.update(pant=3600, yan=200); s.pant = (v, f, W, s.Yt)
    for sg in (1, -1) if dikis else ():                                                    # dış yan dikişi
        Q = [q[0] for q in Y.kesit(v, f, np.where(v[:, 0] * sg > .05, v[:, 2] - zh + .004, -1)) if np.ptp(q[0][:, 1]) > .15]
        if Q: q = max(Q, key=lambda q: q[:, 0].mean() * sg); vv, ff, _ = Y.serit(s.Yt, q, .0030, .0010, yum=2.5, adim=.013); s.giy("yan", vv, ff, renk * .66)


def tak(G, pay=PAY):
    G.pantolon = lambda renk, pa, bol=0.0, yig=True, dikis=True: dar_pantolon(G, renk, pa, bol, yig, dikis, pay)
    return G
