"""Suiton grup 3 - Suishōha, Suihachi, Hahonryū, Suidan no Jutsu, Mizudeppō. Birim metre, ileri = +Y, yukarı = +Z.
blender -b --python grup3.py -- [id...]   (kaynak kareleri: _tmp/vs/s_suishoha, s_suihachi, s_hahonryu, s_suidan, s_mizudeppo; suiton.mp4)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *


def halka_n(R, ara): return max(6, int(TP * R / ara))


# ================================================================ Suishōha
def j_suiton_suishoha():
    """Suishōha (suiton.mp4 1:21-1:30, Tobirama): ağızdan yere dökülen su yapanın çevresinde yatay şeritler hâlinde döner,
    şeritler halka halka dışa açılıp yükselir; ortada yapan, çevresinde dönen soluk gri-mavi su girdabı."""
    T = Teknik('suiton_suishoha')
    P = .5
    def dokum(al, t):                                                                                         # ağızdan (0,0,0) öne-aşağı (0, .6, -1.5) kalın döküm
        uz = ss(0, .15, t); inc = ss(P - .2, P, t); w = np.linspace(0, uz, 16)
        p = np.stack([.04 * np.sin(w * 9 - t * 30), .6 * w + .35 * np.sin(np.pi * w), -1.5 * w], 1)
        yol_damga(al, p, (.14 + .16 * w) * (1 - .8 * inc) + .02, .1 + .3 * w ** 3, (0, 1, -6))
        for i in range(14):
            a = i * TP / 14; R = .3 + 1.4 * ss(.08, P, t); al.damga(np.array([np.cos(a) * R, .6 + np.sin(a) * R, -1.45]), .12 * (1 - inc * .7), .6, .5, (np.cos(a) * 4, np.sin(a) * 4, 0))
    T.parca('dokum', 8, P, ((-2, -1.4, -1.65), (2, 2.4, .3)), .05, .035, dokum, zemin=-1.5, adapt=.4, pay=.15,
            boya=dict(akis=0, eksen=(0, 0, -1), sik=(1.4, .5, 3.0, 0), yat=(0, 0, 0, 0), dil_boy=.02, katman=0))
    G = 1.4
    def girdap(al, t):                                                                                        # üç şerit halkası: 0.25 + 0.18k'da doğar, dönerek dışa açılır ve yükselir; şerit = dik su bandı
        for k in range(3):
            t0 = .25 + k * .18 - .1; u = ss(t0, t0 + .55, t); son = ss(G - .45, G, t)
            if u <= 0: continue
            R = 1.4 + (2.6 + 4 * k) * u; H = (1.2 + .45 * k) * (.35 + .65 * u); don = t * (4.5 - k)
            n = halka_n(R, .34)
            for j in range(2):                                                                                # iki kol: sarmal eğimli, kopuk uçlu bant
                kes = .78 - .45 * son
                for i in range(n):
                    a = i * TP / n + don + j * np.pi; f = (i / n * 2) % 1
                    if f > kes: continue
                    bh = H * (.35 + .65 * np.sin(np.pi * f / kes) ** .6); z0 = .15 + .5 * H * f
                    m = max(2, int(bh / .2))
                    for q in range(m):
                        z = z0 + bh * q / (m - 1); ust = q == m - 1
                        al.damga(np.array([np.cos(a) * R, np.sin(a) * R, z]), .14 + .05 * ust, .05 + .9 * ust * .7 + .4 * ss(kes - .12, kes, f), .5, (-np.sin(a) * 9, np.cos(a) * 9, 2))
    T.parca('girdap', 16, G, ((-12.5, -12.5, -.2), (12.5, 12.5, 4.6)), .1, .065, girdap, zemin=0, adapt=.45, pay=.25,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(.8, .3, 2.5, 0), yat=(0, 0, 0, 0), dil_boy=.02, katman=0))
    T.damla(.14, .0, 5, .6)
    T.iz(lambda x, y, r, a, g: ss(.95, .75, r + .1 * g(3, 8)) * (.5 + .5 * ss(.2, .05, abs(np.sin(r * 9 - a * 1.0 + g(3, 2) * 2)))))
    T.bitir()


# ================================================================ Suihachi
def j_suiton_suihachi():
    """Suihachi (suiton.mp4 0:59-1:07, Yamato 'Hand of Waves'): hedefin dibinden koyu deniz suyu dalga yükselir, beş parmak gibi
    kıvrılan köpüklü tepeleriyle hedefin üstüne kapanıp avuçta sıkar; bırakınca yere çöküp dağılır."""
    T = Teknik('suiton_suihachi')
    def el(al, t, kap, sik=0.):
        """dalga eli: bilek kullanandan yana (-Y), avuç hedefin altında (0,0), parmaklar karşı yandan (+Y) yükselip hedefin üstüne kapanır"""
        for i in range(20):                                                                                   # avuç: hedefin çevresinde yere oturan su çanağı
            a = i * TP / 20; R = 2.3 - .15 * sik; al.damga(np.array([np.cos(a) * R, np.sin(a) * R, .4]), .7, .05 + .3 * ss(.6, 1, np.sin(a * 3) ** 2), .5, (0, 0, 2))
        w = np.linspace(0, 1, 10); yol_damga(al, np.stack([0 * w, -1.6 - 1.4 * w, .3 + .1 * w], 1), .9 - .2 * w, .05, (0, -3, 0))   # bilek: kullanandan gelen su
        for k in range(5):                                                                                    # beş parmak: hedefin çevresinden dikilip üstüne kıvrılır (başparmak yanda)
            s = (k - 2) / 2
            if k: aa = np.pi * .5 + s * 1.15; kok = np.array([np.cos(aa) * 2.3, np.sin(aa) * 2.3, .4])
            else: kok = np.array([-2.4, -1.0, .4])
            L = (5.4 - .9 * abs(s)) if k else 3.6; w = np.linspace(0, 1, 16)
            ac = (.18 + .8 * kap) * np.pi                                                                     # kıvrılma açısı: önce dik, sonra hedefin üstüne kapanır
            yukari = np.array([0, 0, 1.]); ice = -kok.copy(); ice[2] = 0; ice = ice / (np.linalg.norm(ice) + 1e-6)
            pts = kok + np.outer(L * np.sin(w * ac) / ac, yukari) + np.outer(L * (1 - np.cos(w * ac)) / ac, ice)
            yol_damga(al, pts, (.62 - .36 * w) * (1 - .12 * sik) + .05, .06 + .95 * ss(.7, 1, w), (0, 0, 4))
            for j in range(4):                                                                                # parmak ucunda köpük tutamları
                q = pts[-1] + .25 * np.array([np.cos(j * 1.6 + k), np.sin(j * 1.6 + k), .3]); al.damga(q, .25 + .06 * j, 1.1, .4, (0, 0, 0))
    K = .7
    T.parca('kalk', 12, K, ((-4.2, -4.6, -.2), (4.2, 4.2, 6.6)), .09, .06, lambda al, t: el(al, t, ss(.3, K, t) * 1.0, 0) if t > .02 else None, zemin=0, adapt=.45, pay=.25,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(.9, .35, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    S = .5
    T.parca('sik', 8, S, ((-4.2, -4.6, -.2), (4.2, 4.2, 6.6)), .09, .06, lambda al, t: el(al, t, 1.0, .5 + .5 * np.sin(TP * t / S)), dongu=True, zemin=0, adapt=.45, pay=.25,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(.9, .35, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    B = .7
    def birak(al, t):                                                                                         # el çöker: su yere yığılıp dört yana dalga olur
        u = ss(0, B, t)
        for i in range(36):
            a = i * GA; rr = 2.2 * np.sqrt((i + .5) / 36) * (1 + 1.4 * u)
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, 2.5 * (1 - u) ** 1.5 + .3]), .75 * (1 - .4 * u), .1 + .6 * u * ss(.5, 1, rr / 5), .5, (np.cos(a) * 5, np.sin(a) * 5, -6))
        n = halka_n(2.4 + 3 * u, .45)
        for i in range(n):
            a = i * TP / n; R = 2.4 + 3 * u; al.damga(np.array([np.cos(a) * R, np.sin(a) * R, .3 + .5 * np.sin(np.pi * u)]), .35 * (1 - .5 * u), .9, .5, (np.cos(a) * 6, np.sin(a) * 6, 1))
    T.parca('birak', 12, B, ((-6.4, -6.4, -.2), (6.4, 6.4, 4.4)), .1, .065, birak, zemin=0, adapt=.45, pay=.25,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(.9, .35, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    T.damla(.17, .0, 5, .55)
    T.iz(lambda x, y, r, a, g: ss(.95, .7, r + .12 * g(3, 8)) * (.6 + .4 * ss(.3, .7, g(6, 3))))
    T.bitir()


# ================================================================ Hahonryū
def j_suiton_hahonryu():
    """Hahonryū (suiton.mp4 7:12-7:15): avuçta dönen küçük su girdabı burgulu bir akıntı olup fırlar; önde sivri, arkada açılan
    üç kollu dönen burgu, yarı saydam gri-mavi."""
    T = Teknik('suiton_hahonryu')
    A = .3
    def avuc(al, t):                                                                                          # avucun (0,0,0) çevresinde dönüp sıkışan iki sarmal şerit; ileri +Y
        u = ss(0, A, t)
        for j in range(2):
            w = np.linspace(0, 1, 30); a = j * np.pi + w * TP * 2.2 + t * 30; R = (.32 * (1 - .5 * u)) * (.4 + .6 * w)
            yol_damga(al, np.stack([np.cos(a) * R, -.8 * (1 - u) + (w - .5) * 1.0 * (1 - .5 * u), np.sin(a) * R], 1), .04 + .025 * w, .2 + .3 * w, np.stack([-np.sin(a) * 6, 0 * w + 2, np.cos(a) * 6], 1))
        al.damga(np.array([0, .15, 0]), .12 + .2 * u, .3, .5, (0, 0, 0))
    T.parca('avuc', 8, A, ((-.9, -1.6, -.9), (.9, 1.0, .9)), .035, .024, avuc, adapt=.4, pay=.12,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.4, .5, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0))
    D = .25; LD = 3.0
    def burgu(al, t):                                                                                         # uç +Y'de sivri, arkaya açılan dolu burgu koni; yüzeyinde üç sarmal sırt
        f = TP * t / D; w = np.linspace(0, 1, 30)
        yol_damga(al, np.stack([0 * w, LD * .5 - LD * w, 0 * w], 1), .1 + .62 * w ** .8, .05 + .3 * ss(.75, 1, w), (0, 8, 0))
        for k in range(3):
            a = k * TP / 3 + w * 6 - f; R = .1 + .62 * w ** .8
            yol_damga(al, np.stack([np.cos(a) * R, LD * .5 - LD * w, np.sin(a) * R], 1), .05 + .1 * w, .3 + .6 * ss(.6, 1, w), np.stack([-np.sin(a) * 6, 0 * w - 6, np.cos(a) * 6], 1))
    T.parca('burgu', 6, D, ((-1.2, -LD * .6 - .3, -1.2), (1.2, LD * .6 + .3, 1.2)), .04, .028, burgu, dongu=True, adapt=.45, pay=.15,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.2, .4, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0))
    B = .6
    def patla(al, t):                                                                                         # çarpışta sarmal savrulan kollar + ileri koni
        on = 1 - np.exp(-t * 8); dus = ss(.25, B, t)
        for i in range(30):
            a = i * GA; w = np.linspace(0, 1, 9); L = (1 + 1.6 * ((i * .618) % 1)) * on; tw = w * 1.4
            d = np.array([np.cos(a), .5 + .5 * ((i * .37) % 1), np.sin(a)])
            pts = np.stack([np.cos(a + tw) * L * w, d[1] * L * w, np.sin(a + tw) * L * w], 1) - np.outer(w ** 2, [0, 0, dus * 1.2])
            yol_damga(al, pts, (.13 - .11 * w) * (1 - .4 * dus) + .01, .2 + .8 * w, d * 6)
    T.parca('patla', 10, B, ((-3, -1.5, -3), (3, 3.6, 3)), .055, .035, patla, us=1.2, adapt=.45, pay=.15,
            boya=dict(akis=1, eksen=(0, 0, 0), sik=(1.4, .5, 1.4, .3), yat=(0, 0, 0, 0), dil_boy=.02, katman=0))
    T.damla(.13, .0, 5, .6)
    T.iz(lambda x, y, r, a, g: ss(.9, .4, abs(x) * 1.6 + .15 * g(4, 8)) * ss(1., .5, abs(y)))
    T.bitir()


# ================================================================ Suidan no Jutsu
def j_suiton_suidan_no_jutsu():
    """Suidan no Jutsu (suiton.mp4 2:55-3:03): ağızdan fışkıran, ucu kalın ve sivri, geriye incelen beyaz su sivrisi; vurduğu yerde
    sivri taçlı sıçrama halkası (kaynakta yerde taç gibi açılan sıçramalar)."""
    T = Teknik('suiton_suidan_no_jutsu')
    S = .25
    def sivri(al, t):                                                                                         # uç +Y (y=1.2), kuyruk -Y'ye 3 m
        f = TP * t / S; w = np.linspace(0, 1, 40)
        r = np.interp(w, [0, .06, .2, 1], [.02, .26, .3, .04]) * (1 + .08 * np.sin(w * 30 - f))
        yol_damga(al, np.stack([.03 * np.sin(w * 11 - f) * w, 1.2 - 4.2 * w, .03 * np.cos(w * 9 - f) * w], 1), r, .05 + .4 * ss(.7, 1, w), (0, 12, 0))
        for i in range(10):
            u = .3 + .7 * ((i * .618 + t / S) % 1); a = i * GA; rr = .12 + .25 * u
            al.damga(np.array([np.cos(a) * rr, 1.2 - 4.4 * u, np.sin(a) * rr]), .05 + .04 * (1 - u), .6, .5, (0, -4, 0))
    T.parca('sivri', 6, S, ((-.8, -3.6, -.8), (.8, 1.6, .8)), .03, .02, sivri, dongu=True, adapt=.4, pay=.1,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.0, .3, 4.0, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0))
    C = .6
    def tac(al, t):                                                                                           # yerde sivri taç halkası: dışa yatık dişler, ortası çukur
        on = 1 - np.exp(-t * 9); dus = ss(.3, C, t); n = 22
        for i in range(n):
            a = i * TP / n + .1 * np.sin(i * 3); R = .9 + .5 * on; Hh = (.6 + .6 * ((i * .618) % 1)) * on * (1 - .7 * dus); w = np.linspace(0, 1, 7)
            pts = np.array([np.cos(a) * R, np.sin(a) * R, 0]) + np.outer(w * Hh, [np.cos(a) * .45, np.sin(a) * .45, 1])
            yol_damga(al, pts, (.16 - .14 * w) + .012, .2 + .9 * w ** 1.4, (np.cos(a) * 4, np.sin(a) * 4, 6))
        nr = halka_n(R, .22)
        for i in range(nr): a = i * TP / nr; al.damga(np.array([np.cos(a) * R, np.sin(a) * R, .1]), .2 * (1 - .5 * dus), .3, .5, (np.cos(a) * 3, np.sin(a) * 3, 0))
    T.parca('tac', 10, C, ((-2.4, -2.4, -.15), (2.4, 2.4, 2.4)), .04, .028, tac, zemin=0, adapt=.4, pay=.12,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.4, .5, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0))
    A = .2
    def agiz(al, t):
        on = ss(0, .08, t); ar = ss(.06, A, t)
        for i in range(10):
            a = i * TP / 10; d = np.array([np.cos(a) * .3, 1, np.sin(a) * .3]); w = np.linspace(ar, on, 5)
            yol_damga(al, np.outer(w * .8, d), .05 * (1 - w) + .012, .5 + .5 * w, d * 6)
    T.parca('agiz', 5, A, ((-.5, -.2, -.5), (.5, 1.0, .5)), .03, .02, agiz, adapt=.4, pay=.1,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(2, .8, 5, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0))
    T.damla(.12, .0, 5, .65)
    T.iz(lambda x, y, r, a, g: ss(.85, .4, np.hypot(x, (y - .3) * .55) + .12 * g(4, 8)))
    T.bitir()


# ================================================================ Mizudeppō
def j_mizudeppo_no_jutsu():
    """Mizudeppō (suiton.mp4 8:53-8:54, Hōzuki): parmak ucunda biriken tek berrak su tanesi, ardında ince uzayan kuyrukla fırlar;
    çarpınca küçük berrak sıçrama."""
    T = Teknik('mizudeppo_no_jutsu')
    S = .2
    def tane(al, t):                                                                                          # damla: önde yuvarlak (+Y), arkada incelen kuyruk
        f = TP * t / S; w = np.linspace(0, 1, 20)
        yol_damga(al, np.stack([0 * w, .12 - 1.4 * w ** 1.3, .015 * np.sin(w * 12 - f) * w], 1), .16 * (1 - w) ** 1.6 + .01, .05 + .3 * ss(.7, 1, w), (0, 10, 0))
        al.damga(np.array([0, .05, 0]), .17, .05, .5, (0, 0, 0))
    T.parca('tane', 4, S, ((-.35, -1.6, -.35), (.35, .4, .35)), .015, .01, tane, dongu=True, adapt=.3, pay=.06,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1, .4, 2, 0), yat=(0, 0, 0, 0), dil_boy=.005, katman=0))
    P = .18
    def parmak(al, t):                                                                                        # parmak ucunda toplanıp çıkan tane
        on = ss(0, P, t)
        for i in range(8):
            a = i * TP / 8 + t * 20; R = .25 * (1 - on); al.damga(np.array([np.cos(a) * R, np.sin(a) * R * .5, np.sin(a) * R]), .03 + .02 * on, .3, .5, (0, 0, 0))
        al.damga(np.array([0, 0, 0]), .04 + .08 * on, .1, .5, (0, 0, 0))
    T.parca('parmak', 5, P, ((-.4, -.4, -.4), (.4, .4, .4)), .015, .01, parmak, adapt=.3, pay=.06,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1, .4, 2, 0), yat=(0, 0, 0, 0), dil_boy=.005, katman=0))
    C = .5
    def sicra(al, t):                                                                                         # küçük berrak sıçrama: geri ve yukarı açılan ince diller
        on = 1 - np.exp(-t * 10); dus = ss(.2, C, t)
        for i in range(16):
            a = i * GA; d = np.array([np.cos(a), -.4 - .6 * ((i * .618) % 1), np.sin(a) * .8 + .4]); d /= np.linalg.norm(d); w = np.linspace(0, 1, 6)
            yol_damga(al, np.outer(w * (.6 + .5 * ((i * .37) % 1)) * on, d) - np.outer(w ** 2, [0, 0, dus * .6]), .05 * (1 - w) + .008, .3 + .6 * w, d * 5)
    T.parca('sicra', 8, C, ((-1.3, -1.4, -1.0), (1.3, .5, 1.4)), .02, .014, sicra, us=1.2, adapt=.3, pay=.06,
            boya=dict(akis=1, eksen=(0, 0, 0), sik=(1.4, .5, 1.4, .3), yat=(0, 0, 0, 0), dil_boy=.005, katman=0))
    T.damla(.08, .0, 5, .7)
    T.iz(lambda x, y, r, a, g: ss(.6, .25, r + .1 * g(5, 8)))
    T.bitir()


if __name__ == '__main__': calistir(globals())
