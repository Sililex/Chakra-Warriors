"""Grup 9 önizleme sahneleri (adı Katon olmayanlar 1)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sahne1 import calistir
from sahne2 import donus
from sahne4 import V, sm
TP = 2 * np.pi
RX = lambda a: np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
BEYAZ = (.5, .55, .6)


def s_bashosen_hi_no_maki():
    def sahne(t):
        L = [('yel', t - .1, (0, 0, 0), 1, 0, dict(isik=.6))] if t > .1 else []
        if t > .35: q = min(1, (t - .35) / .25); L.append(('sel', t, (0, 0, -4 - (t - .35) * 15), (1, .15 + .85 * q, 1), 0, dict(isik=2, hale=13, hale_yer=V(0, 2.5, -4 - (t - .35) * 15), hale_guc=.15)))
        return L
    a = ((2, 3.4, 8), (0, 2, -12)); y = ((24, 8, -14), (0, 1.5, -13)); n = ((4, 3.0, -27), (-1, 2.4, -12)); u = ((0, 20, 2), (0, 0, -14))
    return dict(ad='Bashōsen: Hi no Maki', sahne=sahne, anlar=[(.25, ((3, 2.4, 4), (0, 1.5, -2))), (.9, a), (.9, n), (.9, u), (1.1, y)], kaynak='_tmp/katon/b/bashosen_5.png', hedef=(0, 0, -16), notlar=['Yelpazenin savurduğu, kendi üstüne kıvrılarak akan yay biçimli alev nehri; içinde sarı girdap çizgileri.'])


def s_goton_dairendan_no_jutsu():
    G = V(0, 1, -20)
    def ak(ad, x, t, **o): s = V(x, 1.4, -.6); d = G - s; L = np.linalg.norm(d); g = min(1, t / .28); R = donus(list(d / L)); return (ad, t, tuple(s), (1, 1, L / 10 * g), 0, dict(R=R, **o))
    def sahne(t):
        L = []
        if .1 < t < .75: q = t - .1; L += [ak('ates', 0, q, isik=1), ak('ruzgar', -2.6, q, isik=0), ak('su', -1.3, q, isik=0), ak('simsek', 1.3, q, isik=0), ak('kum', 2.6, q, isik=0)]; L += [('#tas_%02d' % (k % 4), 0, tuple(V(2.6, 1.4, -.6) + (G - V(2.6, 1.4, -.6)) * ((q / .4 - k * .16) % 1.) + V(np.sin(k * 2) * .4, np.cos(k * 3) * .3, 0)), 1.3, 0, dict(R=donus([np.sin(k + q * 9), .3, np.cos(k + q * 9)]), renk=(.40, .29, .19))) for k in range(6) if q / .4 > k * .16]
        if t > .55: q = t - .55; P = V(0, 0, -20); L += [('patla', q, tuple(P), 1, 0, dict(isik=2, hale=12, hale_yer=P + V(0, 3, 0), hale_guc=.25)), ('tac', q, tuple(P), 1, 0, dict(isik=0))] + ([('dal', q, tuple(P + V(0, 1, 0)), 1, 0, dict(isik=0))] if q < .45 else [])
        return L
    a = ((1.2, 3.6, 7), (0, 1.5, -12)); y = ((11, 4, -4), (0, 1.5, -11)); b = ((11, 5, -8), (0, 2.4, -20))
    return dict(ad='Goton Dairendan', sahne=sahne, anlar=[(.45, a), (.45, y), (.75, b), (.95, b), (1.15, a)], kaynak='refs/auto/goton_dairendan_no_jutsu.png', hedef=tuple(G * V(1, 0, 1)), notlar=['Beş doğa beş ayrı madde: yırtık ateş kolu, yeşilimsi rüzgâr telleri, su halatı, şimşek, taşlı toprak; hedefte iç içe patlar.'])


def s_kimen_no_bakuen():
    P = V(0, 0, -13)
    def sahne(t):
        L = []; u = sm(0, 1, np.clip(t / .16, 0, 1)) * (1 - sm(.85, 1.05, t))
        if u > .03:
            for s in (-1, 1): p = V(s * .95 * u, 1.35 + .6 * u, .25 - .75 * u); bk = V(0, 1.3, .25); d = p - bk; L += [('#maske_%02d' % (s > 0), 0, tuple(p), max(.1, u) * 1.05, 0, dict(renk=(.86, .84, .78))), ('#iplik_00', 0, tuple(bk), (1, 1, np.linalg.norm(d)), 0, dict(R=donus(list(d / np.linalg.norm(d))), renk=(.03, .03, .03)))]
        q = (t - .15) / .6
        if 0 < q < 1: a, b = V(-.95, 1.75, -.7), V(.95, 1.75, -.7); L += [('top', t, tuple(a + (P + V(0, 1, 0) - a) * q), .6 + 2.2 * q, 0, dict(isik=1, hale=2 + 3 * q, hale_guc=.3)), ('ruzgar', t, tuple(b + (P + V(0, 1, 0) - b) * min(1, q * 1.06)), .8 + 2. * q, 0, dict(isik=0))]
        if t > .75: L += [('patla', t - .75, tuple(P), 1, 0, dict(isik=2, hale=11, hale_yer=P + V(0, 2.5, 0), hale_guc=.3)), ('halka', t - .75, tuple(P), 1, 0, dict(isik=0))]
        return L
    k = ((1.8, 2.3, -4.6), (0, 1.6, 0)); a = ((1.6, 2.8, 5), (0, 1.8, -8)); y = ((15, 5, -4), (0, 2.2, -13))
    return dict(ad='Kimen no Bakuen', sahne=sahne, anlar=[(.22, k), (.5, a), (.95, y), (1.1, a), (1.4, y)], kaynak='refs/auto/kimen_no_bakuen.png', hedef=tuple(P), notlar=['Sırttan kara ipliklerle uzanan iki ak kil maske: biri ateş, öteki rüzgâr üfler; birleşince kızıl kenarlı akkor kubbe ve ak rüzgâr halkaları.'])


def s_uzusenpuhi_no_jutsu():
    W = V(0, 0, -3.2)
    def sahne(t):
        L = []
        if t < .8: L.append(('perde', t, tuple(W), (1, min(1, t * 3), 1), 0, dict(isik=1)))
        if t > .7: L += [('firtina', t - .7, tuple(W), 1, 0, dict(isik=1.6, hale=8, hale_yer=W + V(0, 1.5, -8), hale_guc=.2)), ('basinc', t - .7, (0, 1.2, -.8), 1, 0, dict(isik=0))]
        return L
    a = ((2, 3.2, 5.5), (0, 1.4, -9)); y = ((15, 4, -7), (0, 1.4, -9)); n = ((3.5, 2.2, -22), (0, 1.6, -8))
    return dict(ad='Uzusenpūhi no Jutsu', sahne=sahne, anlar=[(.5, a), (.82, y), (1.1, a), (1.2, y), (1.3, n)], kaynak='refs/auto/uzusenpuhi_no_jutsu.png', hedef=(0, 0, -13), notlar=['Önce dingin alev perdesi; yumruğun ittiği hava onu dümdüz, ak-sarı, içi kızıl çizgili bir fırtınaya çevirir.'])


def s_futon_gamayu_endan():
    def sahne(t):
        L = []
        if t < .7: L.append(('yag', t, (0, 1.5, -.5 - t * 30), 1.1, 0, dict(isik=0)))
        if t > .4: L += [('sel', t - .4, (0, 0, -.5), 1, 0, dict(isik=2.5, hale=11, hale_yer=V(0, 3, -22), hale_guc=.15)), ('ruzgar', t - .4, (0, 0, -.5), 1, 0, dict(isik=0))]
        if t > .9: L += [('gol', t + k * .4, ((-1) ** k * 1.5, .02, -8 - 6 * k), 3.5, k, dict(isik=.5)) for k in range(4)]
        return L
    a = ((1.5, 3.4, 7), (0, 2, -14)); y = ((24, 8, -12), (0, 2.5, -15)); b = ((6, 3.4, -5), (0, .6, -13))
    return dict(ad='Fūton: Gamayu Endan', sahne=sahne, anlar=[(.25, ((6, 2.6, -3), (0, 1.4, -7))), (.65, a), (.85, y), (1.2, y), (2.1, b)], kaynak=None, hedef=(0, 0, -24), notlar=['Kare yok (kaynak yazısı: yağ + rüzgâr + ateş). Esmer yağ topağı önden gider; ak rüzgâr alevi burgu gibi sıkar, yağın kahverengisi alevin içinde görünür.'])


def s_senpo_goemon():
    FU, SH = V(-.27, 1.43, .0), V(.27, 1.43, .0)
    def sahne(t):
        L = []; q = t - .5; k = min(1, t / .16)
        for ad, p in (('fukasaku', FU), ('shima', SH)):
            fr = int(min(64, max(0, t * 30)) // 2 * 2); L.append(('@kurbaga:%s_ufle_%03d' % (ad, fr), 0, tuple(p), 1.0 * k, 0, {}))
        if 0 < q < .95: z = -6 - 27 * min(1, q / .85); L += [('dalga', t, (0, 0, z), (1, min(1, q * 4), 1), 0, dict(isik=.8)), ('damar', t, (0, 0, z), (1, min(1, q * 4), 1), 0, dict(isik=1, hale=8, hale_yer=V(0, 3, z), hale_guc=.10))]
        if 0 < q < .9:
            b = min(1, q * 4)
            for ad, o, sc, H in (('yag', V(0, 1.52, -.22), 1.0, V(0, .5, -15)), ('mizrak', SH + V(0, .33, -.22), 1.5, V(1.3, 2.3, -15)), ('ruzgar', FU + V(0, .32, -.22), 1.35, V(-1.8, 1.3, -15))):
                d = H - o; n = np.linalg.norm(d); L.append((ad, t, tuple(o), (sc * (.45 + .55 * b), sc * (.45 + .55 * b), n / 10 * b), 0, dict(R=donus(list(d / n)), isik=1 if ad == 'mizrak' else 0)))
        if q > .4: L.append(('gol', t, (0, .02, -16), (7, 4, 7), 0, dict(isik=.6)))
        return L
    k1 = ((.75, 2.15, -1.35), (0, 1.66, 0)); k2 = ((-1.0, 2.2, 1.35), (0, 1.62, -.1)); u = ((2.6, 3.0, -2.6), (-.2, 1.4, -1.2)); a = ((1.7, 3.2, 4.2), (0, 1.6, -8)); n = ((4, 2.0, -27), (0, 2.4, -12)); y = ((16, 6, -8), (0, 1.5, -13))
    return dict(ad='Senpō: Goemon', sahne=sahne, anlar=[(.33, k1), (.45, k2), (.72, u), (.72, a), (.80, n), (1.1, y), (1.5, a), (.2, ((1.6, 2.6, 3.2), (0, 1.5, -3)))], kaynak='refs/yasli_kurbaga/Sage_Art_Goemon.png', hedef=(0, 0, -20), notlar=['Omuzda iki ayrı model: solda Fukasaku (ak rüzgâr), sağda Shima (ateş); yağ çağıranın ağzından. Üç ayrı madde birleşip bej sırtlı, akkor damarlı kaynar yağ seli olur.'])


def s_senpo_gokashin_ensen():
    def sahne(t): return [('yaprak', t - .35 - .03 * abs(k), (0, .35, -.4), (1, .9, 1), -np.radians(k * 16 * 1.15), dict(isik=.8 if k else 1.5, tohum=.2 * k + .5, hale=9 if k == 0 else 0, hale_yer=V(0, 5, -12), hale_guc=.15)) for k in (-2, -1, 0, 1, 2) if t > .35 + .03 * abs(k)]
    a = ((1.5, 4.2, 9), (0, 4, -10)); n = ((2, 1.8, -4), (0, 5, -16)); y = ((26, 8, -6), (0, 4, -10)); o = ((4, 6, -32), (0, 5, -8))
    return dict(ad="Senpō: Gokashin'ensen", sahne=sahne, anlar=[(.6, a), (.8, a), (.85, n), (.95, y), (1.1, o)], kaynak='_tmp/katon/b/gokashin_2.png', hedef=(0, 0, -14), notlar=['Beş ateş tanrısının yelpazesi: öne açılan, ucu göğe kıvrılan beş dev ak-sarı taç yaprağı.'])


def s_uchiha_kaenjin():
    def sahne(t):
        L = []; u = sm(0, .35, t - .1)
        for k in range(4):
            a = k * np.pi / 2; p = V(-np.sin(a) * 4.6, 0, -np.cos(a) * 4.6); L += [('perde', t + k * .4, tuple(p), (1, max(.02, u), 1), a, dict(isik=.5, tohum=k * .2)), ('dip', t + k * .2, tuple(p), 1, a, dict(isik=0, tohum=k * .2))]
        return L
    a = ((6, 8, 24), (0, 5.5, 0)); u = ((17, 19, 17), (0, 3, 0)); i = ((1.2, 2.2, 3.4), (0, 2.4, -4)); y = ((14, 3, 4), (0, 5, 0))
    return dict(ad='Uchiha Kaenjin', sahne=sahne, anlar=[(.2, a), (.8, a), (.9, u), (1.0, i), (1.2, y)], kaynak='refs/auto/uchiha_kaenjin.png', hedef=(0, 0, -7.5), notlar=['Kare çizip göğe dümdüz yükselen, arkası görünen kan kızılı perde; dibinde koyu kızıl yanma çizgisi.'])


def s_uchiha_ryu_higasa_no_mai():
    def sahne(t):
        L = []
        if t < .5: L.append(('kilic', t, (.5, 1.0, -.3), 1, -.2, dict(R=RX(.5), isik=.4)))
        q = (t - .22) / .55
        if 0 < q < 1: R = (1.6 + 5.5 * q) / 4; c, s = np.cos(.18), np.sin(.18); L.append(('yay', t, (0, 1.1, -1 - 20 * q), R, 0, dict(R=np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]), isik=1.2, hale=3 * R + 2, hale_guc=.15)))
        return L
    k = ((1.8, 1.8, -2.2), (.3, 1.2, -.4)); a = ((1.5, 3.4, 5), (0, 1.2, -7)); y = ((10, 4, -4), (0, 1.2, -9)); u = ((1, 11, -4), (0, 1, -10))
    return dict(ad='Uchiha Ryū: Higasa no Mai', sahne=sahne, anlar=[(.15, k), (.34, a), (.45, a), (.5, u), (.6, y)], kaynak='refs/fx/uchiha_ryu_higasa_no_mai/Uchiha_Style_Halo_Dance_Uchiha_Style_Halo_Dance.png', hedef=(0, 0, -14), notlar=['Kılıçtan kopan, ilerledikçe açılan keskin güneş yayı; dışında ince ikinci hâle, arkasında kısa diller.'])


if __name__ == '__main__': calistir(globals())
