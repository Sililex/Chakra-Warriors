"""Taijutsu grup 17 (Inuzuka matkapları): Garōga, Chō Garōga, Gatenga, Ooiga Gatenga.
bash bl.sh grup_17.py -- id   Oyun kodu godot/scripts/combat/fx/taijutsu_g17.gd. Kaynaklar refs/<id>/0.png.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *

KURT = ('FFFFFF', 'F4F6FF', 'D4DCF4', 'A0B0DC', '5A6A9A')           # ref garoga: ak gövde, mor gölgeli burgu
NINKEN = ('FFFFFF', 'FFFBF2', 'E8DCC8', 'A89474', '221A10')         # ikinci matkap: ninkenin ak-krem tüyü
CHAKRA = ('FFFFFF', 'E8F6FF', '90D0FF', '3A8AE0', '0A1E40')         # ref: matkabın çevresinde mavi chakra çıtırtısı
TESTERE = ('B8B8C0', '6A6A74', '3A3A44', '1E1E26', '08080C')        # ref gatenga: kara-gri dönen testere top
SARI = ('FFFFFF', 'FFFCD0', 'FFE840', 'C8A010', '2A2004')           # ref gatenga: sarı dikenli hale
DEV = ('FFFFFF', 'F4F6F8', 'D4D8DE', '8A909A', '1A1C20')            # ref ooiga: ak-gri dev dönen tambur
TOZK = ('8A9478', '687058', '4A5040', '30342A', '101210')           # ref ooiga: koyu yeşilimsi toz dalgası
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')


def burgu(a, i, n, L, R, kol, tur, w, r, ton=0, faz=0.):
    """ileri (+Y) ucu sivri, arkaya açılıp uzun kuyrukla incelen matkap: eksen çevresinde dönen kalın şeritler (her kare döner)"""
    for k in range(kol):
        u = np.linspace(0, 1, 26); g = faz - i * 6.283 / n * 1.0 + 6.283 * (tur * u + k / kol)
        prof = np.sin(np.clip(u / .35, 0, 1) * math.pi / 2) * (1 - np.clip((u - .35) / .65, 0, 1) ** 1.6 * .75)
        P = np.stack([np.cos(g) * R * prof, -u * L + L * .25, np.sin(g) * R * prof], 1)
        a.ark(P, w * (.4 + prof) * r.uniform(.8, 1.1), .5, oz=.55, kon=0, kat=3, nab=0, sivri=(1, 1), yan=8, ton=ton)   # ref: parlak ak burgu, kontur yok


def kivilcim_(a, i, R, L, r, n=8):
    """mavi chakra çıtırtısı: matkap kabuğunda kırık kısa şimşekler (döngü)"""
    for k in range(n):
        rr = RS(500 + k + i * n); g = rr.uniform(0, 6.283); y = rr.uniform(-L * .5, L * .2); p = V3(math.cos(g) * R, y, math.sin(g) * R)
        P = [p];
        for q in range(3): P.append(P[-1] + birim(V3(math.cos(g), 0, math.sin(g)) + rr.normal(0, .8, 3)) * .25)
        a.ark(np.array(P), .03, .5, oz=.6, kon=0, kat=2, nab=0, sivri=(1, 1), yan=3, ton=0)


def _matkap_teknik(kid, R, L, kol, renkler):
    T = Teknik(kid)
    z, s = kare(6, 30)
    for ad, renk, tohum in renkler:
        T.parca(ad, z, s, lambda a, i, t, tohum=tohum: (burgu(a, i, 6, L, R, kol, 2.2, .22 * R, RS(tohum)), burgu(a, i, 6, L * .8, R * .62, kol - 1, -1.6, .16 * R, RS(tohum + 1), ton=1, faz=1.)), renk, dongu=True)
    z, s = kare(4, 20)
    T.parca('kivilcim', z, s, lambda a, i, t: kivilcim_(a, i, R * 1.05, L, RS(9), 10), CHAKRA, dongu=True)
    z, s = kare(7, 20)
    def cikis(a, i, t):                                          # matkap bitince bedenin yeniden belirişi: ak savrulan yaylar + toz yumruları (duman değil)
        r = RS(30)
        if i == 6: return soluk(a, r)
        b = [.6, 1, .8, .55, .3, .15][i]
        for k in range(6): g = 6.283 * k / 6; yay(a, (0, 0, .9), (0, 0, 1), (math.cos(g), math.sin(g), 0), 1.0 + t * 3, 0, 1.1, .16 * b, .04, r, 10, (0, 1, 2))
    T.parca('cikis', z, s, cikis, renkler[0][1])
    z, s = kare(6, 20)
    def vurus(a, i, t):                                          # isabette yırtık: üç kıvrık pençe yarığı + mavi kıvılcım
        r = RS(40)
        if i == 5: return soluk(a, r)
        k = [.5, 1, 1, .7, .4][i]
        for j in range(3): yay(a, (0, -.2, (j - 1) * .35), (0, 1, .25), (1, 0, -.3), .9 * k + .1, -.9 + j * .1, .9 - j * .1, .08, .05, r, 9, (0, 1, 2))
        kivilcim_(a, i, .5, .8, r, 6)
    T.parca('vurus', z, s, vurus, CHAKRA)
    return T


# ================================================================ Garōga: iki dev kurt dişi matkabı (ref: ak, mor gölgeli burgu, mavi çıtırtı), biri ninken renginde
def j_garoga():
    _matkap_teknik('garoga', 1.9, 6.5, 4, [('matkap', KURT, 10), ('matkap_ninken', NINKEN, 20)]).bitir()


# ================================================================ Chō Garōga: daha büyük, daha çok şeritli ikiz matkap; önünde basınç halkası
def j_cho_garoga():
    T = _matkap_teknik('cho_garoga', 2.6, 8.5, 5, [('matkap', KURT, 50), ('matkap_ninken', NINKEN, 60)])
    z, s = kare(4, 20)
    def basinc(a, i, t):                                         # matkabın burnunda dönen dik basınç halkası (döngü)
        r = RS(70 + i)
        halka(a, (0, 2.3, 0), (0, 1, 0), 1.2 + .1 * math.sin(i), .2, .04, r, 18, .25, (0, 1, 2))
        halka(a, (0, 1.6, 0), (0, 1, 0), 1.8, .16, .03, r, 20, .3, (1, 2, 3))
    T.parca('basinc', z, s, basinc, CHAKRA, dongu=True)
    T.bitir()


# ================================================================ Gatenga: kullanıcı ve ninkeni kara-gri dönen testere top olur, çevresinde sarı dikenli hale (ref)
def j_gatenga():
    T = Teknik('gatenga')
    z, s = kare(6, 30)
    def testere(a, i, t):                                        # koyu küre çevresinde sarmal testere dişleri + spiral çizgi (her kare döner)
        r = RS(10); th = -6.283 * i / 6
        top(a, (0, 0, 0), .75, r, ton=(1, 2, 2), n=8, m=14, kon=.03, boz=.01)
        for k in range(18):
            g = 6.283 * k / 18 + th; f = math.sin(k * 2.3) * .7; d = V3(math.cos(g) * math.cos(f), math.sin(f), math.sin(g) * math.cos(f))
            diken(a, d * .7, d * 1.05 + birim(np.cross(d, [0, 1, 0]) + 1e-6) * .25, .12, r, 3, (2, 3, 3), kon=.01)
        sarmal(a, (0, -.8, 0), (0, 1, 0), 1.6, .78, .78, 2.5, 3, th, .04, r, ton=0)
    T.parca('testere', z, s, testere, TESTERE, dongu=True)
    z, s = kare(4, 20)
    def hale(a, i, t):                                           # sarı zikzak dikenli hale (manga karesi): topun çevresinde düzensiz uzun dikenler (döngü)
        r = RS(20 + i)
        for k in range(16): rr = RS(30 + k + i * 16); d = birim(rr.normal(0, 1, 3)); diken(a, d * .85, d * rr.uniform(1.4, 2.1), .16, rr, 3, (0, 1, 2), kon=.012)
    T.parca('hale', z, s, hale, SARI, dongu=True)
    z, s = kare(5, 20)
    def isirik(a, i, t):
        r = RS(40)
        if i == 4: return soluk(a, r)
        k = [.6, 1, .6, .3][i]
        for j in range(3): yay(a, (0, -.2, (j - 1) * .3), (0, 1, .25), (1, 0, -.3), .7 * k + .1, -.9, .9, .07, .04, r, 9, (0, 1, 2))
    T.parca('isirik', z, s, isirik, SARI)
    T.bitir()


# ================================================================ Ooiga Gatenga: üç başlı kurt dev ak-gri tambur gibi kıvrılıp yuvarlanır (ref), ardında koyu toz dalgası, hendek
def j_ooiga_gatenga():
    T = Teknik('ooiga_gatenga')
    z, s = kare(6, 30)
    def tambur(a, i, t):                                         # ileri (+Y) yuvarlanan dev tambur: yatay eksen çevresinde (X) dönen kalın tüy şeritleri
        r = RS(10); th = 6.283 * i / 6
        for k in range(22):
            rr = RS(11 + k); g0 = 6.283 * k / 22 - th; x = rr.uniform(-2.0, 2.0); R_ = 2.6 * (1 - (x / 2.6) ** 2 * .35)
            G = np.linspace(g0, g0 + 1.3, 9); P = np.stack([np.full(9, x) + np.linspace(0, .3, 9), np.cos(G) * R_, np.sin(G) * R_], 1)
            a.ark(P, np.sin(np.linspace(0, math.pi, 9)) * .34 + .02, .5, oz=.4, kon=.18, kat=3, nab=0, sivri=(1, 1), yan=4, ton=k % 3)
    T.parca('tambur', z, s, tambur, DEV, dongu=True)
    z, s = kare(4, 20)
    T.parca('kivilcim', z, s, lambda a, i, t: kivilcim_(a, i, 2.7, 2.6, RS(30), 12), CHAKRA, dongu=True)
    z, s = kare(10)
    def dalga(a, i, t):                                          # tamburun ardında iki yana açılan koyu toz dalgası (ref) + kesek
        r = RS(40)
        if i == 9: return soluk(a, r)
        for k in range(10): sx = 1 if k % 2 else -1; q = (k // 2) * .5; top(a, (sx * (1.6 + t * 2.4 + q * .3), -q - t * 1.5, .4 + t * .6), .7 * (1 - i / 10) + .06, r, ton=(1, 2, 3), n=3, m=7)
        savrul(a, t, (0, 0, 0), 8, 45, (3., 5.), 1.6, (.06, .18), ton=(2, 3, 4))
    T.parca('dalga', z, s, dalga, TOZK)
    z, s = kare(6, 20)
    def yirt(a, i, t):
        r = RS(50)
        if i == 5: return soluk(a, r)
        k = [.6, 1, .9, .5, .25][i]
        for j in range(4): yay(a, (0, -.2, (j - 1.5) * .35), (0, 1, .25), (1, 0, -.3), 1.1 * k + .1, -.9, .9, .1, .05, r, 9, (0, 1, 2))
    T.parca('yirt', z, s, yirt, DEV)
    T.iz('hendek', [(np.array([[0, -1.9], [0, 1.9]]), np.array([1.6, 1.6]))] + [(np.array([[sx * 1.2, -1.9], [sx * 1.1, 1.9]]), np.array([.3, .3])) for sx in (-1, 1)], 2.0, ('4A4A3A', '1A1A12'), '000000', kalin=.35)
    T.bitir()


if __name__ == '__main__': calistir(globals())
