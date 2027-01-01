"""Grup 10 önizleme sahneleri (adı Katon olmayanlar 2)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sahne1 import calistir
from sahne2 import donus
from sahne4 import V, sm
TP = 2 * np.pi


def s_kumo_ryu_kaengiri():
    def sahne(t):
        L = []; q = t - .25
        if t < .9: L.append(('kilic', t, (.5, .95, -.3), 1, 0, dict(R=donus([.5, .45, -.7]), isik=.5)))
        if q > 0: L += [('kesik', q, (0, 1.0, 0), 1, 0, dict(isik=0)), ('halka', q, (0, 0, 0), 1, 0, dict(isik=2, hale=9, hale_yer=V(0, 1, 0), hale_guc=.12))]
        return L
    a = ((2.5, 5.5, 8.5), (0, .5, 0)); y = ((11, 3.2, 3), (0, .8, 0))
    return dict(ad='Kumo Ryū: Kaengiri', sahne=sahne, anlar=[(.15, ((2.2, 1.9, -2.6), (.2, 1.1, -.2))), (.36, a), (.6, a), (.6, y), (.95, a)], kaynak='refs/auto/kumo_ryu_kaengiri.png', notlar=['Kılıç tam çember çizer: önce ince ak kesik, ardından içi boş kalan, dışa yatıp açılan sapsarı yumuşak alev halkası.'])


def s_tenro_kaken():
    def sahne(t):
        L = []; h = V(.3, 1.2, -.75)
        if t < .58: L.append(('girdap', t, tuple(h), .35 + t * .9, 0, dict(isik=.6, hale=2.2, hale_guc=.25, hale_renk=(.2, .5, 1.))))
        else: b = min(1, (t - .55) / .18); z = -3.0 * sm(.8, .92, t); p = h + V(0, 0, z); L += [('kilic', t, tuple(p), b, 0, dict(isik=1, hale=3, hale_guc=.2)), ('kok', t, tuple(p), b, 0, dict(isik=0))]
        if t > .93: L.append(('sirt', t - .93, (.1, 1.2, -6.2), 1, 0, dict(isik=1.5, hale=5, hale_yer=V(0, 1.4, -8), hale_guc=.2)))
        return L
    k = ((2.4, 1.9, 1.6), (.2, 1.2, -1)); y = ((4.6, 2.0, -2.4), (0, 1.2, -2.2)); s = ((5.5, 2.4, -5), (0, 1.3, -6.6))
    return dict(ad='Tenrō Kaken', sahne=sahne, anlar=[(.40, k), (.75, k), (.78, y), (1.02, s), (1.2, ((2.2, 2.6, 2.5), (0, 1.2, -6)))], kaynak=None, hedef=(0, 0, -6), notlar=['Kare yok (oyuna özgü klan tekniği). Mavi chakra girdabı, kökü mavi kalan ve iki ağzı kurt dişi gibi tırtıklı geniş alev kılıcına döner; sırttan üç pençe alev.'])


def s_sanmai_no_shinka():
    def sahne(t): return ([('tutus', t, (0, 0, 0), 1, 0, dict(isik=1))] if t < .8 else []) + ([('manto', t, (0, 0, 0), min(1, .3 + (t - .35) * 2), 0, dict(isik=1.5, hale=3.5, hale_yer=V(0, 1.3, .4), hale_guc=.2))] if t > .35 else [])
    return dict(ad='Sanmai no Shinka', sahne=sahne, anlar=[(.25, ((1.5, 2.2, -4.2), (0, 1.2, 0))), (1.2, ((1.2, 1.9, -4.6), (0, 1.35, 0))), (1.5, ((1.5, 2.4, 4.6), (0, 1.4, 0))), (1.8, ((5, 1.8, 0), (0, 1.35, 0))), (2.1, ((-2.5, 3.6, 3.6), (0, 1.2, 0)))], kaynak='refs/auto/sanmai_no_shinka.png', notlar=['Ak-sarı akkor içli, kızıl kıvrımlı ateş; önü açık manto, sırtta üç ayrı tepe (üç kat). 12 saniye bedende kalır, yüz ve eller görünür.'])


def s_genjutsu_rinka():
    P = V(0, 0, -9); D180 = np.diag([-1., 1., -1.])
    def sahne(t):
        L = []; b = np.clip(t / .4, .1, 1)
        if t < 2.8: L += [('canavar', t, tuple(P + V(0, -2.4 * (1 - b), 0)), b, 0, dict(R=D180, isik=2, hale=8, hale_yer=P + V(0, 3.4, 0), hale_guc=.28))]
        else: L.append(('dagil', t - 2.8, tuple(P), 1, 0, dict(R=D180, isik=2, hale=7, hale_yer=P + V(0, 3, 0), hale_guc=.15)))
        L.append(('gol', t, tuple(P), min(1, t * 4) * (1 - .8 * sm(3.0, 3.6, t)), 0, dict(isik=.8))); return L
    k = ((1.2, 2.6, .5), (0, 3.2, -9)); a = ((2.5, 3.0, 6), (0, 2.8, -9)); y = ((8.5, 3.2, -8.5), (0, 3, -9))
    return dict(ad='Genjutsu: Rinka', sahne=sahne, anlar=[(.22, a), (1.0, k), (1.4, a), (1.6, y), (3.1, a)], kaynak='refs/auto/genjutsu_rinka.png' if os.path.exists('refs/auto/genjutsu_rinka.png') else 'refs/fx/genjutsu_rinka/' + [f for f in os.listdir('refs/fx/genjutsu_rinka') if f.lower().endswith('png')][0], hedef=(0, 0, -5.5), notlar=['Alevden kurt başlı, dev kaslı iblis: altın sarısı dolgun gövde, kas ve yüz hatları koyu turuncu çizgiyle, omuzlarından alev yükselir.'])


def s_byoen_hoka():
    s = 3.2
    def sahne(t):
        z = -4 - 34 * t; G = V(0, 0, -38)
        if t < 1.0: return [('top', t, (0, 5 - 2.5 * t, z), s, 0, dict(isik=2, hale=7, hale_guc=.2)), ('kuyruk', t, (0, 5 - 2.5 * t, z), s, 0, dict(isik=0))]
        q = t - 1.0; return [('patla', q, tuple(G), s * 1.6, 0, dict(isik=3, hale=14, hale_yer=G + V(0, 3, 0), hale_guc=.2)), ('halka', q, tuple(G), s * 1.6, 0, dict(isik=0))]
    a = ((4, 5, 6), (0, 3.5, -20)); y = ((16, 5, -14), (0, 4, -16)); b = ((14, 9, -16), (0, 3, -38))
    return dict(ad='Byōen Hōka', sahne=sahne, anlar=[(.30, a), (.42, y), (1.25, b), (1.45, ((20, 5, -38), (0, 4, -38))), (1.9, b)], kaynak='refs/auto/byoen_hoka.png', hedef=(0, 0, -38), notlar=['Canavarın ağzından dolu, benekli turuncu top; arkasında canavarın mavi alevi. Çarpınca benekli basık kubbe ve sivri dillerle açılır, yerde mavi alev koşar.'])


def s_nezumi_kedama():
    def sahne(t):
        L = []; z = -1 - 13 * t
        yer = [(0, 0)] if t < .3 else ([(-.8 * (t - .3) * 3, 1), (.8 * (t - .3) * 3, 1)] if t < .6 else [(x, 2) for x in (-1.6, -.5, .5, 1.6)]); sc = (1.6, 1.2, .88)
        if t < 1.0:
            for i, (x, g) in enumerate(yer): y = .75 + .15 * abs(np.sin(t * 20 + i)); L += [('fare', t + i * .07, (x, y, z - .3 * (i % 2)), sc[g], 0, dict(isik=0)), ('kilif', t + i * .07, (x, y, z - .3 * (i % 2)), sc[g], 0, dict(isik=.5, isik_renk=1, hale=1.6, hale_guc=.22, hale_renk=(.15, .3, 1.)))]
        else:
            for i, x in enumerate((-.5, .1, .5)): q = t - 1.0 - .05 * i; L += [('patla', q, (x, 1. + .2 * i, -14), 1, 0, dict(isik=0, hale=3, hale_guc=.3, hale_renk=(.15, .3, 1.))), ('kil', q, (x, 1. + .2 * i, -14), 1, 0, dict(isik=0))]
        return L
    k = ((1.5, 1.6, -3.0), (0, .8, -3.4)); a = ((1.4, 2.2, 1.5), (0, .9, -8)); y = ((5, 2, -12.5), (0, 1, -14))
    return dict(ad='Nezumi Kedama', sahne=sahne, anlar=[(.2, k), (.45, ((2.2, 2., -4.2), (0, .8, -7))), (.75, a), (1.1, y), (1.25, y)], kaynak='refs/auto/nezumi_kedama.png', hedef=(0, 0, -14.4), notlar=['Kara, benekli kıl yumağı fare; çevresinde arkaya akan saydam mavi-mor alev. Yolda ikiye, sonra dörde bölünür; çarpınca kara kıllar saçılır.'])


def s_kuchiyose_sototo_kaenken():
    P = V(0, 0, -4.5)
    def sahne(t): return [('cene', t, tuple(P), 1, 0, dict(isik=2, hale=5, hale_yer=P + V(0, 1, 0), hale_guc=.2, hale_renk=(1., .2, .05)))] + ([('direk', t - .25, tuple(P), 1, 0, dict(isik=1))] if t > .25 else [])
    a = ((3, 3.6, 4), (0, 1.3, -4.5)); y = ((7.5, 2.4, -4), (0, 1.4, -4.5))
    return dict(ad='Kuchiyose: Sōtō Kaenken', sahne=sahne, anlar=[(.16, a), (.34, a), (.42, y), (.7, a), (1.1, a)], kaynak=None, notlar=['Kare yok (oyuna özgü klan çağrısı). Mührün çevresinden kızıl-kara alev dişleri yükselip çene gibi kapanır, köpek içinden çıkar. Köpek ve eski mühür oyunda eklenir, burada görünmez.'])


if __name__ == '__main__': calistir(globals())
