"""kgrup4 önizleme (özgün sahne efektleri). python ksahne4.py [ad]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ksahne1 import ciz, np
def tek(ad, baslik, anlar, kam, kam2, not_, kati=None):
    def sahne(t):
        L = [(ad.split('/')[1], t, (0, 0, -10), 1, 0, dict(isik=0))]
        if kati:
            for i in range(6): L.append(('#topak_%02d' % i, t, kati(i, t), 1, 0, dict(renk=(.30, .25, .18), isik=0)))
        return [x for x in L if x[2] is not None]
    ciz(ad.split('/')[0], baslik, sahne, [(t, kam if i < 3 else kam2) for i, t in enumerate(anlar)], notlar=[not_])
def s_cagri_sis(): tek('cagri_sis/sis', 'Çağrı sisi', (.2, .5, .9, .3, .7, 1.2), ((6, 3, -2), (0, 1.8, -10)), ((0, 9, -1), (0, 2, -10)), 'Mühürden dönerek kalkan üç kat sis; hayvanın boyuyla büyür.')
def s_pati_sis(): tek('pati_sis/sis', 'Ninken: yere yapışık sis', (.2, .5, .9, .3, .6, 1.0), ((4, 2, -4), (0, .4, -12)), ((0, 6, -6), (0, 0, -12)), 'Diz boyu sis ileri uzar; yerde pati izi kalır.')
def s_kabarti(): tek('kabarti/toz', 'Tsūga: toprak kabarması', (.2, .45, .8, .3, .6, .9), ((5, 2.5, -6), (0, .6, -15)), ((0, 9, -8), (0, 0, -15)), 'Toz ve topaklar zeminin renginde; çizgi boyunca sırayla kalkar.', lambda i, t: None if t < .1 + i * .1 else (((-1) ** i) * (.6 + 2 * (t - .1 - i * .1)), max(.1, 4 * (t - .1 - i * .1) - 9.8 * (t - .1 - i * .1) ** 2 + .2), -10 - 1.5 * i))
def s_serit(): tek('serit/serit', 'Ters çağrı: mühür şeritleri', (.15, .4, .8, .25, .55, .8), ((4, 2, -5), (0, 1.1, -10)), ((0, 6, -10.1), (0, 0, -10)), 'Mürekkep şeritler yapanın çevresinde içe sarılıp kapanır.')
def s_zehir(): tek('zehir/sis', 'Ibuse: zehir sisi', (.3, .8, 1.5, .5, 1.0, 1.8), ((7, 3, -4), (0, 1, -16)), ((0, 10, -12), (0, 0, -16)), 'Ağır sis ağızdan dökülür, yere çöker, dipte morarır.')
def s_kul_pul(): tek('kul_pul/pul', 'Edo: kül pulları', (.2, .6, 1.2, .4, .8, 1.3), ((3, 1.6, -7), (0, 1.1, -10)), ((0, 4, -10.1), (0, 1, -10)), 'Pullar burularak beden boyunda toplanır.')
def s_kapi_yarik(): tek('kapi_yarik/toz', 'Rashōmon: kapı yarığı', (.2, .5, 1.0, .3, .7, 1.2), ((7, 3, -3), (0, .6, -10)), ((0, 9, -7), (0, 0, -10)), 'Toprak iki yana yarılır; topaklar zeminin renginde.')
if __name__ == '__main__':
    for k, f in list(globals().items()):
        if k.startswith('s_') and (len(sys.argv) < 2 or k[2:] in sys.argv[1:]): f()
