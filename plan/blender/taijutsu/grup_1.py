"""Taijutsu grup 1: Nikudan Sensha, Gatsūga, Akurobatto, Zankō, Rakanken.  bash bl.sh grup_1.py -- id
Oyun kodu godot/scripts/combat/fx/taijutsu_g1.gd (mekanik eski kayıtla aynı). Kaynak: naruto.fandom (Human Bullet Tank, Fang Over Fang,
Seven Swords Dance, Rakanken), Storm efekt dili: katı, 2-3 bant + koyu kontur."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *

AKIMICHI = ('F2CCA2', 'C99B74', 'C23C30', '6E1C1A', '1A0A08')   # ten açık, ten gölge, zırh kızılı, zırh koyu, kontur
BEYAZ = ('FFFFFF', 'EEF2F6', 'B8C4D2', '6A7686', '10141C')
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')
GRI = ('F6F2FF', 'BCB2D8', '8A7CB0', '4E4474', '140F22')        # Kiba'nın matkabı: ref refs/gatsuga/0 gri-mor gövde
CATIRTI = ('FFFFFF', 'FFFBE0', 'F4E6A0', 'B49A50', '2A2210')    # ref: çarpmada sarı-ak kırık çatırtı
AK = ('FFFFFF', 'EDEBE6', 'C9C3B8', '8A8276', '1C1914')         # Akamaru'nun matkabı
CELIK = ('FFFFFF', 'D6E4F0', '8FA8C4', '4A5E7A', '0E1420')
KESIK = ('FFFFFF', 'FFD8D8', 'D04050', '18141C', '3A0810')
SICAK = ('FFFFFF', 'FFE6B0', 'F0A050', 'A04A20', '2A1008')


# ================================================================ Nikudan Sensha: beden dev topa döner, kollar-bacaklar içeri, ileri yuvarlanır
def j_nikudan():
    T = Teknik('nikudan'); R = 1.6
    z, s = kare(8, 30)
    def topu(a, i, t):                                           # ten küre + kuşak zırh levhaları + tepe saç tutamı; her kare ileri dönüş (X ekseni)
        r = RS(5); th = -6.283 * i / 8
        V0 = []; top(a, (0, 0, 0), R, r, ton=(0, 1, 1), n=10, m=20, kon=.05, boz=.008)
        for k in range(12):                                     # kuşak: ekvator boyunca kızıl levhalar
            g = 6.283 * k / 12; c = V3(math.cos(g), math.sin(g) * .15, math.sin(g)) * 0 + V3(0, math.cos(g), math.sin(g)) * R
            n_ = birim(c); x = V3(1, 0, 0); y = np.cross(n_, x); w = .42; h = .30
            P = [c + x * sx * w + y * sy * h + n_ * dz for dz in (-.02, .09) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            a.kati(dondur(np.array(P), (1, 0, 0), th), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], kon=.025, tonlar=(2, 2, 3))
        for k in range(7):                                      # saç tutamı (kutbun yanında, dönerken görünür)
            g = 6.283 * k / 7; b = V3(.32 * math.cos(g), -.2 + .3 * math.sin(g), 0); b = birim(b + V3(0, 0, 1)) * R * .96
            P = np.array([b, b * 1.28 + V3(.1 * math.cos(g), .1 * math.sin(g), 0)])
            pa = dondur(P[:1], (1, 0, 0), th + .9)[0]; pb = dondur(P[1:], (1, 0, 0), th + .9)[0]; diken(a, pa, pb, .13, r, 4, (3, 3, 4), kon=.02)
    T.parca('top', z, s, topu, ('B88A64', '8A5A3C', '5A3620', '2E1A0C', '120804'), dongu=True)   # ref refs/nikudan/0: kahverengi tüylü top, koyu çizgili
    z, s = kare(4, 30)
    def hiz(a, i, t):                                            # topun iki yanında dönen beyaz hilaller + arkada hız çizgileri
        r = RS(i * 3 + 20)
        for sx in (-1, 1):
            for k in range(2): g0 = -6.283 * i / 8 + k * 3.14 + .3; yay(a, (sx * (R + .06), 0, 0), (1, 0, 0), (0, 0, 1), R * .86, g0, g0 + 1.6, .09, .05, r, 10)
        for k in range(6): y0 = -R * r.uniform(.6, 1.1); zz = r.uniform(-R * .8, R * .9); xx = r.uniform(-R, R) * .8; cizgi(a, (xx, y0, zz), (xx, y0 - r.uniform(1.2, 2.4), zz), .045)
    T.parca('hiz', z, s, hiz, BEYAZ, dongu=True)
    z, s = kare(8)
    def toz(a, i, t):                                            # duruşta / çarpışta yere vuran toz yumruları + taş
        r = RS(40)
        if i == 7: return soluk(a, r)
        for k in range(9):
            g = 6.283 * k / 9 + r.uniform(-.2, .2); q = .6 + 2.2 * (1 - (1 - t / .5) ** 2 if t < .5 else 1); b = .55 * (1 - i / 9) * r.uniform(.7, 1.2)
            top(a, (math.cos(g) * q, math.sin(g) * q, b * .6 + .05), b, r, ton=(1, 2, 3), n=3, m=7, kon=.03)
        savrul(a, t, (0, 0, 0), 10, 60, (2., 4.), 1.4, (.05, .16), ton=(2, 3, 3))
    T.parca('toz', z, s, toz, TOZ)
    z, s = kare(5)
    def darbe(a, i, t):
        r = RS(70 + i)
        if i == 4: return soluk(a, r)
        k = [.6, 1., .9, .5][i]; yildiz(a, (0, 0, 0), 1.4 * k, 9, r, .12, .3, (0, 1, 2), yassi=((0, 1, 0), .35))
    T.parca('darbe', z, s, darbe, AKIMICHI)
    r = RS(90); T.iz('oluk', [(np.array([[0, -1.9], [0, 1.9]]), np.array([1., 1.]))] + catlak(r, 1.8, 6, .3, (.2, .4), .25), 2.0, ('8A6A48', '4A3826'), '000000', kalin=.55)
    T.bitir()


# ================================================================ Gatsūga: beden yerinde fırıl döner, gri matkaba dönüşür (köpeğinki beyaz)
def _matkap(T, ad, renk, tohum):
    z, s = kare(6, 30)
    def matkap(a, i, t):                                         # +Y sivri uç; arka yarıçap 1, beş sarmal kanat + iç koni + arkaya savrulan tüy çizgileri
        r = RS(tohum); faz = -6.283 / 5 * i / 6
        diken(a, (0, -1.4, 0), (0, 1.55, 0), .72, r, 8, (2, 3, 3), kon=.03)
        sarmal(a, (0, -1.55, 0), (0, 1, 0), 3.15, 1.02, .06, 1.6, 5, faz, .16, r, ton=0, kat=3)
        sarmal(a, (0, -1.3, 0), (0, 1, 0), 2.4, .86, .1, 1.6, 3, faz + .6, .08, r, ton=1, kat=2)
        r2 = RS(tohum + i * 7 + 3)
        for k in range(5): g = r2.uniform(0, 6.28); q = r2.uniform(.6, 1.0); cizgi(a, (math.cos(g) * q, -1.3, math.sin(g) * q), (math.cos(g + .5) * q * 1.2, -1.3 - r2.uniform(.8, 1.8), math.sin(g + .5) * q * 1.2), .05)
    T.parca(ad, z, s, matkap, renk, dongu=True)


def j_gatsuga():
    T = Teknik('gatsuga')
    _matkap(T, 'matkap', GRI, 3); _matkap(T, 'matkap_ak', AK, 5)
    z, s = kare(6)
    def olusum(a, i, t):                                         # beden çevresinde yükselip sıkılaşan sarmal (matkabın doğuşu)
        r = RS(11 + i); b = (i + 1) / 6
        sarmal(a, (0, 0, .05), (0, 0, 1), 2.3 * b, 1.15 - .3 * b, .55, 1.3, 4, -i * .9, .12, r, ton=0, kat=3)
        for k in range(4): g = r.uniform(0, 6.28); cizgi(a, (math.cos(g) * 1.2, math.sin(g) * 1.2, .1), (math.cos(g + .8) * 1.5, math.sin(g + .8) * 1.5, .4 + b), .05)
    T.parca('olusum', z, s, olusum, GRI)
    z, s = kare(6)
    def yirtik(a, i, t):                                         # çarpılanda üç kıvrık pençe yırtığı + kopan gri parçalar
        r = RS(30)
        if i == 5: return soluk(a, r)
        k = [.5, 1, 1, .8, .5][i]
        for j in range(3): yay(a, (0, -.2, (j - 1) * .35), (0, 1, .25), (1, 0, -.3), .9 * k + .1, -.9 + j * .1, .9 - j * .1, .08, .05, r, 9)
        savrul(a, t, (0, 0, .9), 7, 33, (1.5, 3.), 1.2, (.04, .1), ton=(1, 2, 3))
    T.parca('yirtik', z, s, yirtik, CATIRTI)
    r = RS(50); dl = [(np.array([[0, -1.9], [0, 1.9]]), np.array([1., 1.]))]
    for k in range(9): y0 = -1.8 + k * .45; dl.append((np.array([[-.55, y0], [.0, y0 + .22], [.55, y0 + .05]]), np.array([.5, .7, .3])))
    T.iz('oyuk', dl, 2.0, ('6A5A50', '2E2622'), '000000', kalin=.3)
    T.bitir()


# ================================================================ Akurobatto: yedi kılıçla dönerek savuruş — her dönüşte iki üç katlı çelik hilal
def j_akurobatto():
    T = Teknik('akurobatto')
    z, s = kare(5)
    def yay_(a, i, t):                                           # +Y yönünde, yatay düzlemde ±1.1 rad: üç katlı (farklı yükseklikte) çelik yay + uçta parıltı
        r = RS(10 + i)
        if i == 4: return soluk(a, r)
        b = [.45, 1., 1., .7][i]; ac = [.5, 1.1, 1.2, 1.25][i]
        for j, (h, R) in enumerate(((0, 1.5), (.28, 1.3), (-.3, 1.65))):
            if i == 3 and j: continue
            yay(a, (0, 0, h), (0, .15 * (j - 1), 1), (0, 1, 0), R, -ac, ac * .9, .14 * b, .04, r, 12)
        if i < 3:
            for k in range(3): g = ac * .9; p = V3(-math.sin(g), math.cos(g), 0) * 1.5; diken(a, p, p + birim(r.normal(0, 1, 3)) * .35, .05, r, 3)
    T.parca('yay', z, s, yay_, CELIK)
    T.bitir()


# ================================================================ Zankō: kılıç çekilir, göz açıp kapayana dek hedefin içinden geçilir; geride iz, hedefte çapraz kesik
def j_zanko():
    T = Teknik('zanko')
    def kilic(a, i, t):                                          # sağ ele bağlı düz kılıç (-Y boyunca 0.9 m) + saplık
        r = RS(1)
        a.kati(np.array([[-.012, .0, -.035], [.012, .0, -.035], [.012, .0, .035], [-.012, .0, .035], [-.004, -.86, -.03], [.004, -.86, -.03], [.004, -.86, .03], [-.004, -.86, .03]]), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], kon=.008, tonlar=(0, 1, 2))
        a.kati(np.array([[0, -.86, -.03], [0, -.86, .03], [0, -.98, .0], [-.004, -.86, 0], [.004, -.86, 0]]), [(0, 3, 2), (3, 1, 2), (1, 4, 2), (4, 0, 2), (0, 4, 1, 3)], kon=.008, tonlar=(0, 1, 2))
        a.kati(np.array([[-.06, .0, -.06], [.06, .0, -.06], [.06, .0, .06], [-.06, .0, .06], [-.06, .02, -.06], [.06, .02, -.06], [.06, .02, .06], [-.06, .02, .06]]), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], kon=.006, tonlar=(3, 3, 3))
        a.kati(np.array([[-.02, .02, -.02], [.02, .02, -.02], [.02, .02, .02], [-.02, .02, .02], [-.02, .2, -.02], [.02, .2, -.02], [.02, .2, .02], [-.02, .2, .02]]), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], kon=.006, tonlar=(3, 3, 3))
    T.parca('kilic', [0], 1., kilic, CELIK, dongu=True)
    z, s = kare(6)
    def cizgi_(a, i, t):                                         # yol boyu (+Y 0..1, oyunda boyca uzatılır) hız çizgileri: önce tam, sonra arkadan silinir
        r = RS(20)
        if i == 5: return soluk(a, r)
        for k in range(9):
            x = r.uniform(-.55, .55); h = r.uniform(.4, 1.8); y0 = r.uniform(0, .25); y1 = r.uniform(.75, 1.)
            y0 = y0 + (y1 - y0) * max(0, (i - 1) / 4); cizgi(a, (x, y0, h), (x, y1, h), .035 * (1 - i / 7))
    T.parca('cizgi', z, s, cizgi_, BEYAZ)
    z, s = kare(7)
    def kalkis(a, i, t):                                         # ayağın bastığı yerden geriye fırlayan taş ve toz
        r = RS(40)
        if i == 6: return soluk(a, r)
        for k in range(4): g = r.uniform(-.6, .6); q = .3 + 1.6 * t; top(a, (math.sin(g) * q * .6, -q, .25 + t * .4), .35 * (1 - i / 7) + .05, r, ton=(1, 2, 3), n=3, m=6)
        savrul(a, t, (0, 0, 0), 6, 44, (1.5, 3.), .6, (.04, .1), yon=(0, -2.5, 0))
    T.parca('kalkis', z, s, kalkis, TOZ)
    z, s = kare(7)
    def kesik(a, i, t):                                          # hedefte: geniş çapraz beyaz-kızıl hilal (düzlemi yapana bakar) + kara şok dikenleri
        r = RS(60 + i)
        if i == 6: return soluk(a, r)
        b = [.5, 1, 1, .85, .6, .35][i]; g1 = -1.2 + 2.4 * min(1, (i + 1) / 2)
        yay(a, (0, 0, 0), (0, 1, 0), (.8, 0, .6), 1.3, -1.2, g1, .2 * b, .05, r, 14, (0, 1, 2))
        if i < 4: yildiz(a, (0, 0, 0), .9 + .25 * i, 10, RS(66), .07, .15, (3, 3, 3), yassi=((0, 1, 0), .15), cek=False)
    T.parca('kesik', z, s, kesik, KESIK)
    r = RS(80); dl = [(np.array([[x, -1.6], [x * 1.4, 1.6]]), np.array([.4, 1.])) for x in (-.18, .05, .2)] + catlak(r, 1.2, 4, .2, (.2, .4), .35)
    T.iz('iz', dl, 1.8, ('8A6A48', '4A3826'), '000000', kalin=.12)
    T.bitir()


# ================================================================ Rakanken: dört ağır yumruk; her biri öne dalga dalga yayılan halkalar (sonuncusu yer sarsar)
def j_rakanken():
    T = Teknik('rakanken')
    z, s = kare(7)
    def darbe(a, i, t):                                          # yumruk ucunda turuncu-beyaz patlama + öne (+Y) ilerleyen iki üç dikey halka
        r = RS(10 + i)
        if i == 6: return soluk(a, r)
        if i < 3: yildiz(a, (0, 0, 0), [.5, .8, .6][i], 8, r, .14, .35, (0, 1, 2))
        for j in range(3):
            u = i - j * 1.3
            if u < 0 or u > 4.5: continue
            halka(a, (0, .15 + u * .35, 0), (0, 1, 0), .35 + u * .22, .12 * (1 - u / 6), .04, r, 14, .15, (1, 2, 3))
    T.parca('darbe', z, s, darbe, SICAK)
    z, s = kare(9)
    def son(a, i, t):                                            # son yumruk: halka yere iner, yeri dalgalandıran geniş yatık halka + kalkan taşlar
        r = RS(30)
        if i == 8: return soluk(a, r)
        halka(a, (0, 1.2, -1.05), (0, 0, 1), .5 + i * .35, .22 * (1 - i / 9), .06, r, 22, .2, (1, 2, 3), dalga=.06)
        savrul(a, t, (0, 1.2, -1.1), 9, 66, (2., 4.), 1.2, (.05, .14), ton=(2, 3, 3))
    T.parca('son', z, s, son, SICAK)
    T.bitir()


calistir(globals())
