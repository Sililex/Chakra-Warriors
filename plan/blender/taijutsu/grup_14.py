"""Taijutsu grup 14: Koyubi Kōgeki, Atama Hattō, Kakuran Taijutsu, Daburu Dainamikku Entorī, Konoha Daisenkō.
bash bl.sh grup_14.py -- id   Oyun kodu godot/scripts/combat/fx/taijutsu_g14.gd. Kaynaklar refs/<id>/0.png.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *

YESIL = ('FFFFFF', 'EEFFE4', '7CF070', '18A830', '04240A')         # ref koyubi: uçan hedefi saran yeşil chakra parıltısı
TAS = ('A8B890', '7A8A68', '56624A', '343C2E', '101410')           # ref koyubi: kırılan yeşilimsi taş levhalar
GYUKI = ('FFFFFF', 'FFD8B0', 'F06030', 'A01C10', '2A0604')         # ref atama: Gyūki chakra örtüsü (kızıl-turuncu, koyu kabarcık)
RUZ = ('FFFFFF', 'F4FAFF', 'D0E4F4', '88A8C8', '1C2838')           # ref kakuran / daburu: dalgalı ak rüzgâr çizgileri
CAKIM = ('FFFFFF', 'F8FCFF', 'D8F0FF', '78B0E0', '102438')          # ref daisenkō: ak zikzak çakım, soluk mavi kenar
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')


def zikzak(a, A, B, n, amp, w, r, ton=0):
    """A'dan B'ye kırık (zikzak) kalın ak çizgi: köşeleri sivri"""
    A = np.asarray(A, float); B = np.asarray(B, float); d = B - A; L = np.linalg.norm(d); d = d / L; x = birim(np.cross(d, [0, 0, 1])) if abs(d[2]) < .9 else V3(1, 0, 0)
    P = [A]
    for k in range(1, n): P.append(A + d * L * k / n + x * amp * (1 if k % 2 else -1) * r.uniform(.5, 1.2) + V3(0, 0, r.normal(0, amp * .3)))
    P.append(B)
    for k in range(len(P) - 1): a.ark(np.array([P[k], (P[k] + P[k + 1]) / 2, P[k + 1]]), [w * .5, w, w * .5], .5, oz=.55, kon=.25, kat=2, nab=0, sivri=(0, 0), yan=4, ton=ton)


def dalgali(a, A, B, amp, faz, w, r, n=12, ton=0):
    """A'dan B'ye dalgalı ince şerit (rüzgâr çizgisi): uçlar sivri"""
    A = np.asarray(A, float); B = np.asarray(B, float); u = np.linspace(0, 1, n); d = B - A; x = birim(np.cross(d, [0, 0, 1])) if abs(birim(d)[2]) < .9 else V3(1, 0, 0)
    P = A + np.outer(u, d) + np.outer(np.sin(u * 9 + faz) * amp * np.sin(u * math.pi), V3(0, 0, 1)) + np.outer(np.cos(u * 7 + faz) * amp * .5 * np.sin(u * math.pi), x)
    a.ark(P, w * np.sin(u * math.pi) ** .6 + .003, .5, oz=.5, kon=.25, kat=2, nab=0, sivri=(1, 1), yan=4, ton=ton)


# ================================================================ Koyubi Kōgeki: serçe parmak dürtüşü; hedef yeşil parıltıyla roket gibi uçar, yer levha levha kırılır
def j_koyubi_kogeki():
    T = Teknik('koyubi_kogeki')
    z, s = kare(5, 20)
    def durtu(a, i, t):                                          # temas noktasında küçük sert ak-yeşil yıldız + öne iğne çizgiler
        r = RS(10)
        if i == 4: return soluk(a, r)
        b = [.7, 1, .6, .3][i]
        yildiz(a, (0, 0, 0), .7 * b, 10, RS(11), .08, .2, (0, 1, 2))
        for k in range(6): rr = RS(12 + k); x, zz = rr.normal(0, .15, 2); cizgi(a, (x, .3, zz), (x * 2, .3 + 2.2 * b, zz * 2), .05 * b)
    T.parca('durtu', z, s, durtu, YESIL)
    z, s = kare(4, 20)
    def kuyruk(a, i, t):                                         # uçan hedefi saran yeşil kuyruklu parıltı (−Y boyunca 3.2 m; döngü)
        r = RS(20 + i)
        top(a, (0, 0, 0), .55, r, ton=(0, 1, 1), n=4, m=8, kon=.01, olc=(1, 1.3, 1.1))
        for k in range(7):
            rr = RS(30 + k + i * 7); g = rr.uniform(0, 6.283); q = rr.uniform(.15, .5); L = rr.uniform(1.6, 3.2)
            a.ark(np.array([[math.cos(g) * q, .2, math.sin(g) * q], [math.cos(g) * q * .8, -L * .5, math.sin(g) * q * .8], [math.cos(g) * q * .3, -L, math.sin(g) * q * .3]]), [.22, .14, .004], .5, oz=.5, kon=.22, kat=3, nab=0, sivri=(0, 1), yan=5, ton=0)
    T.parca('kuyruk', z, s, kuyruk, YESIL, dongu=True)
    z, s = kare(14)
    def levha(a, i, t):                                          # ayak dibinde kırılıp eğilen kalın taş levhalar + savrulan taş
        r = RS(40)
        if i == 13: return soluk(a, r)
        u = min(1, (i + 1) / 2)
        for k in range(10):
            rr = RS(41 + k); g = 6.283 * (k + rr.uniform(-.3, .3)) / 10; q = rr.uniform(.8, 2.2); w = rr.uniform(.5, .9); l = rr.uniform(.6, 1.1); tl = math.radians(rr.uniform(10, 35)) * u
            o = V3(math.cos(g), math.sin(g), 0); y = V3(-math.sin(g), math.cos(g), 0); c = o * q + V3(0, 0, -.12)
            P = np.array([c + o * uu * math.cos(tl) + y * vv + V3(0, 0, -uu * math.sin(tl)) for uu, vv in ((-l / 2, -w / 2), (l / 2, -w / 2), (l / 2, w / 2), (-l / 2, w / 2))])
            n = V3(0, 0, .22); a.kati(np.vstack([P, P - n]), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], kon=.012, tonlar=(1, 2, 3))
        savrul(a, t, (0, 0, 0), 12, 60, (3., 6.), 1.6, (.05, .16), ton=(1, 2, 3))
    T.parca('levha', z, s, levha, TAS)
    T.iz('iz', catlak(RS(70), 2.4, 9, .4, (.2, .4), .4), 2.6, ('3C4232', '14180E'), '000000', lekeler=[(0, 0, .5, 7)], kalin=.12)
    T.bitir()


# ================================================================ Atama Hattō: Gyūki chakrası başı sarar (ref: kızıl-turuncu örtü, koyu kabarcık), boğa gibi kafa
def j_atama_hatto():
    T = Teknik('atama_hatto')
    z, s = kare(4, 15)
    def ortu(a, i, t):                                           # baş kemiğine bağlı: başı ve omuzları saran kızıl chakra dilleri + iki kısa boynuz ucu (döngü)
        r = RS(10 + i)
        for k in range(12):
            rr = RS(20 + k + i * 12); g = rr.uniform(0, 6.283); f = rr.uniform(-.3, 1.2); d = V3(math.cos(g) * math.cos(f), math.sin(g) * math.cos(f), math.sin(f))
            diken(a, d * .16, d * rr.uniform(.32, .5) + V3(0, 0, .12), .07, rr, 5, (1, 2, 2), kon=.01, egri=rr.uniform(-.4, .4))
        for k in range(5): rr = RS(60 + k + i); top(a, rr.normal(0, .15, 3) + V3(0, 0, .05), .045, rr, ton=(3, 3, 4), n=3, m=6, kon=.004)
    T.parca('ortu', z, s, ortu, GYUKI, dongu=True)
    z, s = kare(7)
    def carpma(a, i, t):                                         # kafa teması: kızıl-ak yıldız + dik halka + koyu kabarcıklı sıçrama
        r = RS(30)
        if i == 6: return soluk(a, r)
        b = [.6, 1, .9, .6, .35, .2][i]
        yildiz(a, (0, 0, 0), 1.3 * b, 12, RS(31), .1, .22, (0, 1, 2))
        halka(a, (0, .2, 0), (0, 1, 0), .5 + i * .45, .22 * b, .04, r, 18, .15, (1, 2, 3))
        for k in range(8): rr = RS(40 + k); d = birim(rr.normal(0, 1, 3) + V3(0, 1, 0)); top(a, d * (.4 + t * 4), .1 * b + .02, rr, ton=(2, 3, 3), n=3, m=6, kon=.006)
    T.parca('carpma', z, s, carpma, GYUKI)
    T.bitir()


# ================================================================ Kakuran Taijutsu: zikzak atılışlar; dalgalı ak rüzgâr çizgileri (ref)
def j_kakuran_taijutsu():
    T = Teknik('kakuran_taijutsu')
    z, s = kare(5, 20)
    def hat(a, i, t):                                            # +Y 0..1 (oyunda uzar): beden boyunda dalgalı ak rüzgâr şeritleri
        r = RS(10)
        if i == 4: return soluk(a, r)
        for k in range(6): rr = RS(11 + k); dalgali(a, (rr.normal(0, .25), 0, .3 + k * .25), (rr.normal(0, .25), 1, .3 + k * .25 + rr.normal(0, .1)), .08, k + i, .06 * (1 - i / 5), rr)
    T.parca('hat', z, s, hat, RUZ)
    z, s = kare(6, 20)
    def darbe(a, i, t):                                          # varışta yana savrulan kıvrık rüzgâr dilleri + ak yıldız
        r = RS(20)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .8, .5, .25][i]
        yildiz(a, (0, 0, 0), .8 * b, 8, RS(21), .09, .22, (0, 1, 2))
        for k in range(8): rr = RS(22 + k); g = rr.uniform(-1.2, 1.2); dalgali(a, (0, 0, 0), (math.sin(g) * 2.2 * b, math.cos(g) * 2.2 * b, rr.normal(0, .5)), .15, k, .07 * b, rr)
    T.parca('darbe', z, s, darbe, RUZ)
    z, s = kare(8)
    def toz(a, i, t):                                            # kalkışta geri püsküren toz
        r = RS(30)
        if i == 7: return soluk(a, r)
        for k in range(5): rr = RS(31 + k); top(a, (rr.normal(0, .4), -t * 3 - k * .2, .2 + t * .5), .32 * (1 - i / 8) + .04, r, ton=(1, 2, 3), n=3, m=6)
    T.parca('toz', z, s, toz, TOZ)
    T.bitir()


# ================================================================ Daburu Dainamikku Entorī: gölge klonla iki uçan tekme; iki bedenin ardında dalgalı ak hız izleri (ref)
def j_daburu_dainamikku_entori():
    T = Teknik('daburu_dainamikku_entori')
    z, s = kare(4, 15)
    def hiz(a, i, t):                                            # bedene bağlı: arkaya (−Y) uzanan dalgalı ak rüzgâr şeritleri (döngü)
        r = RS(10 + i)
        for k in range(7): rr = RS(11 + k); x, zz = rr.normal(0, .3), rr.uniform(-.6, .7); dalgali(a, (x, .6, zz), (x * 1.4, -2.6 - rr.uniform(0, 1), zz * 1.2), .14, k + i * 1.7, .07, rr)
    T.parca('hiz', z, s, hiz, RUZ, dongu=True)
    z, s = kare(7)
    def tekme(a, i, t):                                          # iki tekme: yan yana iki ak yıldız + önde iki yatay hilal (±60 ve ±50)
        r = RS(20)
        if i == 6: return soluk(a, r)
        b = [.6, 1, .9, .6, .35, .2][i]
        for sx, R_, g in ((0, 1.5, 60), (1, 1.3, 50)):
            yildiz(a, (sx, 0, 0), (1.1 if sx == 0 else .85) * b, 10, RS(21 + sx), .1, .22, (0, 1, 2))
            yay(a, (sx, -.6, 0), (0, 0, 1), (0, 1, 0), R_, math.radians(-g), math.radians(-g) + math.radians(2 * g) * min(1, (i + 1) / 2), .35 * b, .05, r, 14, (0, 1, 2))
        halka(a, (.5, .4, 0), (0, 1, 0), .6 + i * .5, .2 * b, .04, r, 18, .15, (1, 2, 3))
    T.parca('tekme', z, s, tekme, RUZ)
    z, s = kare(10)
    def toz(a, i, t):
        r = RS(30)
        if i == 9: return soluk(a, r)
        for k in range(6): rr = RS(31 + k); top(a, (rr.normal(0, .8), t * 2.5 + rr.uniform(0, .5), .3 + t * .4), .4 * (1 - i / 10) + .05, r, ton=(1, 2, 3), n=3, m=6)
    T.parca('toz', z, s, toz, TOZ)
    T.iz('iz', catlak(RS(40), 1.6, 5, .3, (.2, .4), .3), 1.7, ('4A3A2A', '1A120C'), '000000', kalin=.1)
    T.bitir()


# ================================================================ Konoha Daisenkō: 14 m'lik anlık geçiş; ak zikzak çakım (ref), yerde iki kazınmış iz, ardından kalkan toz; hattakilere X kesik
def j_konoha_daisenko():
    T = Teknik('konoha_daisenko')
    z, s = kare(6, 20)
    def cakim(a, i, t):                                          # +Y 0..1 (oyunda 14 m'ye uzar): iki kırık ak çakım çizgisi + düz ince çizgiler
        r = RS(10)
        if i == 5: return soluk(a, r)
        b = [.7, 1, .7, .4, .2][i]
        for k, (x, h) in enumerate(((-.25, 1.1), (.2, .8))): zikzak(a, (x, 0, h), (x, 1, h + .1), 9, .05, .09 * b, RS(11 + k))
        for k in range(5): rr = RS(20 + k); x, h = rr.normal(0, .35), rr.uniform(.3, 1.6); cizgi(a, (x, 0, h), (x, 1, h), .03 * b)
    T.parca('cakim', z, s, cakim, CAKIM)
    z, s = kare(6, 20)
    def x_kesik(a, i, t):                                        # hedefte çapraz iki zikzak kesik + kısa dikenler
        r = RS(30)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .8, .5, .25][i]
        for sg in (-1, 1): zikzak(a, (-1.1 * b, 0, -1.1 * b * sg), (1.1 * b, 0, 1.1 * b * sg), 5, .1, .1 * b, RS(31 + sg))
        yildiz(a, (0, 0, 0), .7 * b, 8, RS(33), .08, .22, (0, 0, 1), yassi=((0, 1, 0), .3))
    T.parca('x_kesik', z, s, x_kesik, CAKIM)
    z, s = kare(10)
    def toz(a, i, t):                                            # +Y 0..1: geçişin ardından sırayla kalkan toz duvarı (oyunda yol boyuna uzar)
        r = RS(40)
        if i == 9: return soluk(a, r)
        for k in range(9):
            y = k / 8; u = max(0., min(1., t * 1.6 - y * .4))
            if u <= 0: continue
            for sx in (-1, 1): top(a, (sx * (.35 + u * .4), y, .2 + u * .4), .35 * (1 - u * .7) * (1 - i / 10) + .03, RS(41 + k), olc=(1, .06, 1), ton=(1, 2, 3), n=3, m=6)
    T.parca('toz', z, s, toz, TOZ)
    dl = [(np.array([[sx * .45, -1.9], [sx * .42, 0], [sx * .45, 1.9]]), np.array([.6, .8, .5])) for sx in (-1, 1)]
    T.iz('iz', dl, 2.0, ('5A4A3A', '22180E'), '000000', kalin=.12)
    T.bitir()


if __name__ == '__main__': calistir(globals())
