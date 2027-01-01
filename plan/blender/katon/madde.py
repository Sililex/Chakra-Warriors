"""Her Katon'un MADDESİ (yüzeyi): referans karesinden. Renkler referansta GÖRÜNEN renk; oyunun renk eğrisinin tersiyle çevrilir.
python plan/blender/katon/madde.py -> godot/data/katon_alev.json'u günceller (model yeniden üretilince de kendiliğinden uygulanır)."""
import os, json, numpy as np
K = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); VERI = K + '/godot/data/katon_alev.json'
_T = None


def ters(hx):
    """ekranda görünen renk -> doğrusal boya değeri (onizle.LUT'un tersi)"""
    global _T
    if _T is None:
        from PIL import Image
        a = np.asarray(Image.open(K + '/_tmp/katon/renk.png').convert('RGB'), np.float32) / 255; c = ((np.arange(64) + .5) * a.shape[0] / 64).astype(int); L = a[c][:, c].reshape(16, 16, 16, 3)
        n = 61; g = np.linspace(0, 15, n); i = np.minimum(g.astype(int), 14); f = g - i
        def ara(A, ek): A0 = np.take(A, i, ek); A1 = np.take(A, i + 1, ek); s = [1, 1, 1, 1]; s[ek] = n; w = f.reshape(s); return A0 * (1 - w) + A1 * w
        for e in range(3): L = ara(L, e)
        b, gg, r = np.meshgrid(g, g, g, indexing='ij'); d = .003 * 2000 ** (np.stack([r, gg, b], -1).reshape(-1, 3) / 15.); _T = (L.reshape(-1, 3), d)
    h = np.array([int(hx[i:i + 2], 16) for i in (0, 2, 4)]) / 255.; e = ((_T[0] - h) ** 2 * [1., 1.4, .8]).sum(1) + 1e-6 * np.log(_T[1].max(1) + 1); return [round(float(x), 4) for x in _T[1][e.argmin()]]


def R(beyaz, sari, turuncu, kizil, kor): return dict(c_beyaz=beyaz, c_sari=sari, c_turuncu=turuncu, c_kizil=kizil, c_kor=kor)


def duz(renk, leke=.8, kontur=0., sogu=.4, cizgi=0., yum=.05, csik=1., merkez=.3, cton=0., **o): return dict(madde='duz', boya=(leke, kontur, sogu, cizgi), ek=(yum, csik, merkez, cton), **R(*renk), **o)
def isik(renk, kes=.8, tit=.12, par=.35, kenar=.55, kok=0., **o): return dict(madde='isik', boya=(kes, tit, par, 0), ek=(kenar, 0, kok, 0), **R(*renk), **o)
def tul(renk, taban=.6, ciz=.3, kenar=0., soguk=.5, leke=.7, cb=.3, **o): return dict(madde='tul', boya=(leke, cb, 0, 0), ek=(taban, ciz, kenar, soguk), **dict(dict(katman=2), **R(*renk), **o))
def yag(renk, girdap=.5, parlama=.93, ton=.5, **o): return dict(madde='yag', boya=(girdap, parlama, 0, 0), ek=(ton, 0, 0, 0), katman=0, **R(*renk), **o)
def kul(renk, oyna=.5, kor=9., nabiz=0., yarik=.35, **o): return dict(madde='kul', boya=(oyna, kor, nabiz, 0), ek=(yarik, 0, 0, 0), **R(*renk), **o)
def dantel(renk, delik=.42, kiymik=.74, ince=3., **o): return dict(madde='dantel', boya=(delik, kiymik, 0, 0), ek=(ince, 0, 0, 0), **dict(dict(katman=2), **R(*renk), **o))
def murekkep(renk, leke=.8, kontur=.3, kopuk=.6, firca=.2, yum=.08, merkez=.2, derz=.8, **o): return dict(madde='murekkep', boya=(leke, kontur, kopuk, firca), ek=(yum, 0, merkez, derz), **R(*renk), **o)
def koyu(renk, leke=.5, catlak=.10, sogu=.25, kivrim=.6, karar=.06, **o): return dict(madde='koyu', boya=(leke, catlak, sogu, 0), ek=(kivrim, karar, 0, 0), **R(*renk), **o)


SOM = ('FFA080', 'FF5A3C', 'EC2E1A', 'C81C10', '8A100A'); KAN = ('FFF2EA', 'E8462A', 'B01414', '6A060C', '1C0206')
M = {
 # 1 ağızdan
 'katon_endan': {'*': duz(('FFC98A', 'F9A65C', 'F0813A', 'DE6224', 'B8431A'), leke=.75, yum=.04, sogu=.30, merkez=.15)},
 'katon_dai_endan': {'*': yag(('FFFCE6', 'FFEFA0', 'FFB53C', 'EE7A22', 'A83C14'), girdap=.45, parlama=.94, ton=.75)},
 'katon_goen_no_jutsu': {'*': tul(('FFD9A6', 'F9A458', 'EC7C38', 'C85A2C', '8A3418'), taban=.62, ciz=.35, soguk=.6, leke=.6, cb=.45)},
 'gamayu_endan': {'*': yag(('FFFBD0', 'FFE81E', 'FFC80A', 'F09A08', '9A4A06'), girdap=1.1, parlama=.965, ton=.35)},
 # 2 ejderler
 'katon_karyuu': {'*': duz(('FFF9A8', 'FFE22E', 'F9A416', 'D8600C', '3C0C06'), leke=.9, kontur=.12, sogu=.35, yum=.03, merkez=.35)},
 'katon_goryuka_no_jutsu': {'*': murekkep(('FFF6A0', 'FFD23E', 'FB9E22', 'F27A16', '7E2410'), leke=1.1, kontur=.26, kopuk=.62, firca=.09, yum=.12, merkez=.25, derz=.84, isi=-.26)},
 'katon_ryuen_hoka_no_jutsu': {'*': duz(('FFE07A', 'FF8A3A', 'EE4A20', 'B82412', '4A0A08'), leke=.7, kontur=.16, yum=.02, merkez=.3)},
 'katon_karyudan': {'kok': isik(('FFFFFF', 'CFE4FF', '6FA8FF', '3A70E0', '2040A0'), kes=.9, tit=.05, par=.6, kenar=.6), '*': isik(('FFFFF0', 'FFE08A', 'F58A2C', 'E05A18', 'A03010'), kes=.8, tit=.05, par=.5, kenar=1.0)},
 'katon_ryuka': {'*': duz(('FFF3B0', 'FFD548', 'FB9E22', 'EE7216', 'C8460E'), leke=.7, sogu=.35, yum=.03, merkez=.5, cizgi=.10, csik=.5, cton=1., isi=-.05)},
 # 3 mermiler
 'katon_housenka': {'*': tul(('FFC25A', 'F9A530', 'F58A1E', 'E87018', 'C05010'), taban=.95, ciz=.1, soguk=.15, leke=.35, cb=.25)},
 'katon_hosenka_tsumabeni': {'*': isik(('FFFBD8', 'FFE98A', 'F79A2E', 'F07818', 'D05010'), kes=.9, tit=.08, par=.45, kenar=.62)},
 'katon_goenka': {'*': tul(('FFF4D0', 'FBDFA0', 'F3BE74', 'E79A50', 'B06A3A'), taban=.72, ciz=.12, kenar=0., soguk=.3, leke=.5, cb=.35)},
 'katon_homuranagase': {'*': duz(('FFFCC8', 'FFD048', 'F98A22', 'D8400F', '7A1608'), leke=.35, sogu=.5, yum=.10, merkez=1.5, isi=-.12)},
 'katon_homura_ryusei': {'alev': duz(('FFD9B0', 'FF8A50', 'E8421E', 'A01C10', '3A0606'), leke=1.0, sogu=.35, cizgi=.14, yum=.02, csik=1.4, merkez=0., cton=.45, isi=-.75), '*': duz(('FFD9B0', 'FF8A50', 'E8421E', 'A01C10', '3A0606'), leke=1.0, yum=.02, merkez=.1, isi=-.35)},
 # 4 alan
 'katon_goka_mekkyaku': {'*': duz(('FFE07E', 'FBC23E', 'F79C28', 'F08020', 'D86818'), leke=1.0, sogu=.22, yum=.13, merkez=.1)},
 'katon_goka_messhitsu': {'*': koyu(('FFB060', 'FF7A34', 'D2401C', '7A1610', '2A0808'), leke=.9, catlak=.07, kivrim=.45, karar=.035, isi=.16)},
 'katon_enryuheki': {'*': duz(('FFF06A', 'FFDB42', 'FB9A2E', 'E8451C', 'A8240E'), leke=.45, sogu=.35, yum=.07, merkez=1.1, isi=-.02)},
 'katon_kaenbu': {'*': duz(('FFF4A0', 'FFE05A', 'F8A82C', 'DC5A1E', 'A8301A'),   # tutuşmadan önceki gaz lifleri kızıl (kahverengi düz levha gibi görünüyordu)
                           leke=.8, sogu=.45, yum=.09, merkez=.45, cizgi=0.)},
 'katon_bakufu_ranbu': {'*': isik(('FFF8CE', 'FFD77E', 'F4792A', 'E0481A', 'A02810'), kes=.7, tit=.10, par=.4, kenar=.40, isi=.45)},
 # 5 hortum, bağ
 'katon_goka_senpu': {'*': dantel(('FFF7A0', 'FFE22C', 'F8A412', 'C4600A', '220E06'), delik=.40, kiymik=.72, ince=3.4)},
 'katon_kaen_senpu': {'*': duz(('FFF0B8', 'FFD27A', 'FBAA4E', 'F28434', 'DC6424'), leke=.55, sogu=.25, yum=.06, merkez=.45, cizgi=.10, csik=.6, cton=0.)},   # kaynakta ışık saçan şeftali alev: içi parlak, dışı turuncu (düz somon kütle görünüyordu)
 'katon_hobaku_en': {'*': isik(('FFFCE0', 'FFF08A', 'FFC832', 'F0A81E', 'D08010'), kes=.6, tit=.18, par=.6, kenar=.45)},
 'katon_enben': {'*': duz(('FFE9C0', 'FF9A3C', '7E1C0E', '3A0A08', 'FF7A28'), leke=.9, kontur=.36, sogu=.6, yum=.02, merkez=-.4, cizgi=.13, csik=.8, cton=1., isi=-.35)},
 'katon_beni_jigumo': {'orumcek': duz(('FFC0A0', 'E83A22', '6A0A10', '2A0408', 'FF4A28'), leke=.5, kontur=.30, sogu=.4, yum=.02, merkez=-.5, isi=-.42), '*': isik(('FF8A60', 'F03A24', 'C0101A', '90060E', '5A040A'), kes=.8, tit=.15, par=.35, kenar=.75)},
 # 6 yer, kül
 'katon_enshin_bakuha': {'*': tul(('FFEFA0', 'F8CB45', 'E2982A', 'B86A1C', '6A3010'), taban=.62, ciz=.35, soguk=.25, leke=.8, cb=.35, katman=3)},
 'katon_suyaki': {'*': duz(('FFD66A', 'F9A02A', 'E0641A', 'A03410', '3A1008'), leke=.8, sogu=.4, yum=.02, merkez=.1)},
 'katon_hiuchi_yagura': {'halka': isik(('FFFFFF', 'FFFBE0', 'FFE070', 'FFC040', 'F0A020'), kes=.6, par=.5, kenar=.4), '*': duz(('FFFCA8', 'FFE040', 'FA8A16', 'DC380E', '7A1006'), leke=1.2, sogu=.45, yum=.03, merkez=.5)},
 'sarutobi_haisekisho': {'kul': kul(('FFFFFF', 'D0D0D0', 'B9B5B2', '8E8A88', '5A5655'), oyna=.35, yarik=.4), 'patla': duz(('FFFBD2', 'FFF0A4', 'FBD673', 'F0A23E', 'D8782A'), leke=.35, sogu=.25, yum=.06, merkez=.55, cizgi=.07, csik=.45, cton=0.)},
 'katon_haijingakure_no_jutsu': {'*': kul(('FFB060', 'F0702E', 'A89486', '7C6A60', '463A36'), oyna=.55, kor=.52, nabiz=.03, yarik=.45)},
 # 7 damga, hayalet
 'katon_tenro': {'cicek': duz(KAN, leke=.9, sogu=.3, yum=.02, merkez=.1, cizgi=.16, csik=1.2, cton=0., isi=-.1), '*': isik(('FFD8C8', 'FF6A4A', 'C4161A', '9A0A12', '3A0206'), kes=.9, par=.55, kenar=.9)},
 'katon_goka_tenro': {'kefen': tul(('FF8A6A', 'E8302A', 'B00E18', '6A0610', '2A0206'), taban=.35, ciz=.25, kenar=1., soguk=0., leke=.5, cb=.3), '*': duz(KAN, leke=.8, sogu=.3, yum=.02, merkez=.1, cizgi=.14, csik=1., cton=0., isi=-.30)},
 'katon_onidoro': {'yuz': dict(madde='hayalet', ek=(.40, .85, .95, 0), boya=(0, 0, 0, 0), katman=0, **R('FFFFB8', 'E6D27A', 'FF7C62', 'E03A20', '7A1410')), '*': tul(('FF9A7A', 'F0482E', 'CC2416', '8A120E', '3A0606'), taban=.45, ciz=.3, kenar=1., soguk=.3, leke=.8, cb=.3)},
 'katon_karura': {'*': duz(SOM, leke=1.0, sogu=.22, yum=.05, merkez=0., cizgi=.0, isi=-.22)},
 'katon_hikakure': {'*': dict(madde='serap', boya=(.07, .10, 0, 0), ek=(.018, .0, 0, 0), katman=0, **R('FFF3A0', 'FFCB48', 'F89A30', 'E07020', 'A04010'))},
 # 8 küçükler
 'katon_enshodan': {'*': koyu(('F06A14', 'FB9220', 'FFFFF2', 'FFF2A0', 'F79A28'), leke=.25, catlak=.05, kivrim=1.3, karar=0., isi=.25, sogu=.6)},
 'katon_enarare': {'*': duz(('FFE070', 'FF9A28', 'FA6A14', 'E84A10', 'C0340A'), leke=.4, sogu=.35, yum=.06, merkez=.4, isi=-.36)},
 'katon_kibaku_enjin': {'*': koyu(('FFF0A0', 'FFA832', 'F0701C', '4A3E38', '241E1C'), leke=.9, catlak=.10, kivrim=1.3, karar=.012)},
 'katon_tenka': {'nokta': isik(('FFFFFF', 'D8ECFF', '8FC0FF', '4A80F0', '3060D0'), par=.6, kenar=.5), '*': isik(('FFFBE0', 'FFDC80', 'FF9A3C', 'F07830', '3C6CFF'), kes=.8, tit=.15, par=.35, kenar=.75, kok=.42)},
 # 9 adı Katon olmayanlar 1
 'bashosen_hi_no_maki': {'*': tul(('FFF690', 'FFE24C', 'FDB32A', 'F58A1E', 'CC5A16'), taban=.86, ciz=.2, soguk=.25, leke=1.1, cb=.45, isi=-.22)},
 'goton_dairendan_no_jutsu': {'su': yag(('F6FEFF', 'A6E2FA', '3C9AE0', '1C5CB4', '0E2F74'), girdap=.6, parlama=.93, ton=.55), 'tac': yag(('F6FEFF', 'BCEBFC', '4CA6E6', '2266BC', '123A80'), girdap=.6, parlama=.93, ton=.55),
  'ruzgar': tul(('FFFFFF', 'E8FFF2', 'B4EED0', '80CCA4', '58A884'), taban=0.62, ciz=.3, kenar=0., soguk=.0, leke=.8, cb=.6, katman=0), 'simsek': isik(('FFFFFF', 'DCD6FF', '8A78FF', '5A40F0', '3A28C0'), kes=.6, tit=.05, par=.7, kenar=.5), 'dal': isik(('FFFFFF', 'DCD6FF', '8A78FF', '5A40F0', '3A28C0'), kes=.6, tit=.05, par=.7, kenar=.5),
  'kum': tul(('EAD2A4', 'CBA76E', '9E7444', '6E4A2A', '40291A'), taban=.75, ciz=.2, soguk=.3, leke=.9, cb=.2), '*': duz(('FFE08A', 'FF9A34', 'F0561C', 'C02E12', '5A0E08'), leke=1.0, sogu=.35, yum=.05, merkez=.4, isi=-.18)},
 'kimen_no_bakuen': {'ruzgar': tul(('FFFFFF', 'F4F9FF', 'CCD8E4', 'A0AEC0', '7C8CA0'), taban=0.55, ciz=.3, kenar=0., soguk=.0, leke=.8, cb=.6, katman=0), 'halka': tul(('FFFFFF', 'F4F9FF', 'CCD8E4', 'A0AEC0', '7C8CA0'), taban=0.55, ciz=.3, kenar=0., soguk=.0, leke=.8, cb=.6, katman=0), '*': isik(('FFFFF4', 'FFE9A8', 'FA6A20', 'E0300E', 'A81808'), kes=.9, tit=.25, par=.45, kenar=.85)},
 'uzusenpuhi_no_jutsu': {'perde': duz(('FFF4B0', 'FFCE4C', 'FB8A2A', 'E2481A', '8E1C0C'), leke=.6, sogu=.4, yum=.06, merkez=.5, isi=-.1), 'basinc': tul(('FFFFFF', 'FFFBF0', 'E8E2D4', 'C8BEAC', 'A09684'), taban=0.5, ciz=.3, kenar=0., soguk=.0, leke=.8, cb=.6, katman=0), '*': tul(('FFFFE0', 'FFEE88', 'FFC040', 'E8381A', 'B01408'), taban=.85, ciz=.45, soguk=.0, leke=.35, cb=.5, isi=.05)},
 'futon_gamayu_endan': {'yag': yag(('FFF0C0', 'D8983A', '9A5C1C', '6A3A12', '3A1E0A'), girdap=.4, parlama=.93, ton=.5), 'gol': duz(('FFF0A0', 'FFC030', 'F07E1A', '6A3A14', '3A200C'), leke=.35, yum=.03, merkez=.0), 'ruzgar': tul(('FFFFFF', 'FFFBF0', 'E8E2D4', 'C8BEAC', 'A09684'), taban=0.5, ciz=.3, kenar=0., soguk=.0, leke=.8, cb=.6, katman=0), '*': duz(('FFF2A6', 'FFC23A', 'F08A1C', '8E4A14', '4A240C'), leke=1.15, sogu=.35, yum=.05, merkez=.35, cizgi=.07, csik=.7, cton=0., isi=-.14)},
 'senpo_goemon': {'damar': duz(('FFFFD0', 'FFF07A', 'FFC93A', 'FA9A22', 'E8701A'), leke=.5, sogu=.1, yum=.05, merkez=.7), 'mizrak': duz(('FFFCC0', 'FFE05A', 'FFA62A', 'F06A16', 'C84410'), leke=.8, sogu=.3, yum=.05, merkez=.6), 'ruzgar': tul(('FFFFFF', 'FFFBF0', 'E8E2D4', 'C8BEAC', 'A09684'), taban=0.5, ciz=.3, kenar=0., soguk=.0, leke=.8, cb=.6, katman=0), '*': yag(('FFEFC4', 'E6BC74', 'B67A2A', '8A5518', '57340F'), girdap=.75, parlama=.955, ton=.55, isi=-.06)},
 'senpo_gokashin_ensen': {'*': tul(('FFFDD8', 'FFF27A', 'FFCE3C', 'FA9420', 'E0600E'), taban=.80, ciz=.3, soguk=.1, leke=.6, cb=.4, isi=-.32)},
 'uchiha_kaenjin': {'perde': tul(('FF7A62', 'E42E24', 'B4161A', '7C0A12', '3A0408'), taban=.42, ciz=.22, kenar=0., soguk=.0, leke=.9, cb=.25, katman=0), '*': duz(('FF9A78', 'F04030', 'C41A18', '860C10', '3A0408'), leke=.6, sogu=.3, yum=.05, merkez=.2)},
 'uchiha_ryu_higasa_no_mai': {'*': duz(('FFF0B4', 'FFB84A', 'FB8220', 'E25A10', 'A83408'), leke=.4, sogu=.3, yum=.02, merkez=.1, isi=-.12)},
 # 10 adı Katon olmayanlar 2
 'kumo_ryu_kaengiri': {'kesik': isik(('FFFFFF', 'FFFEE0', 'FFF39A', 'FFE24A', 'F0C020'), kes=.7, tit=.02, par=.4, kenar=.6), '*': tul(('FFFA7A', 'FFEE22', 'FFD80C', 'F8B010', 'DE8010'), taban=.88, ciz=.15, soguk=.15, leke=1.1, cb=.5, isi=-.12)},
 'tenro_kaken': {'girdap': isik(('FFFFFF', 'C8F0FF', '5CB8FF', '2A78E8', '1840A0'), kes=.8, tit=.06, par=.5, kenar=.7), 'kok': tul(('F0FCFF', '9ADCFF', '4A9CF6', '2A5CD8', '1A2E90'), taban=.7, ciz=.3, soguk=.2, leke=.7, cb=.4), '*': duz(('FFFFC0', 'FFD84A', 'FF9A28', 'EC4A16', 'A01A0A'), leke=.8, sogu=.35, yum=.03, merkez=.8, isi=-.42)},
 'sanmai_no_shinka': {'*': duz(('FFFFE4', 'FFEC84', 'FF9C34', 'EE3C1A', '98100C'), leke=1.2, sogu=.35, yum=.05, merkez=.9, isi=-.36)},
 'genjutsu_rinka': {'canavar': murekkep(('FFFBC0', 'FFE25A', 'FFC03A', 'FB9A2C', 'D85A12'), leke=.5, kontur=.22, kopuk=.9, firca=.05, yum=.16, merkez=.55, derz=.9, isi=-.05), '*': tul(('FFF6A0', 'FFD24A', 'FB9C2E', 'E8641C', 'B03A10'), taban=.72, ciz=.2, kenar=.2, soguk=.3, leke=.8, cb=.4)},
 'byoen_hoka': {'kuyruk': tul(('D0F0FF', '62B4FF', '2E7CF6', '2048DC', '182A90'), taban=.85, ciz=.35, kenar=.2, soguk=.2, leke=.8, cb=.4), 'halka': isik(('FFFFFF', 'B8E8FF', '4A9CFF', '2A58E0', '1A2E98'), kes=.8, tit=.1, par=.4, kenar=.6), '*': duz(('FFD070', 'FDAE2C', 'F78A14', 'E8680E', 'B84208'), leke=1.5, sogu=.15, yum=.10, merkez=.12, isi=-.04)},
 'nezumi_kedama': {'kilif': tul(('D8F0FF', '6CB8FF', '3A78FF', '3040F0', '2A14C0'), taban=.34, ciz=.35, kenar=.85, soguk=.1, leke=.5, cb=.35, isi=-.30), 'patla': isik(('FFFFFF', 'C0E8FF', '5CA4FF', '3A54F0', '2818B0'), kes=.8, tit=.1, par=.5, kenar=.6), '*': koyu(('C8ECFF', '4A88E8', '16306E', '080E26', '020308'), leke=.7, catlak=.0, sogu=.1, kivrim=.1, karar=.0, isi=-.32)},
 'kuchiyose_sototo_kaenken': {'*': duz(('FFE090', 'FF8A2C', 'DA2E10', '7A0E0A', '200406'), leke=1.2, kontur=.24, sogu=.4, yum=.03, merkez=.3, cizgi=.08, csik=.8, isi=-.10)},
}


def uygula():
    v = json.load(open(VERI, encoding='utf8')); on = {}
    for kid, P in M.items():
        if kid not in v: continue
        for ad, d in v[kid].items():
            o = P.get(ad) or P.get('*')
            if not o: continue
            o = dict(o)
            for k, x in o.items(): d[k] = [round(float(q), 4) for q in x] if isinstance(x, tuple) else (on.setdefault(x, ters(x)) if k.startswith('c_') else x)
    json.dump(v, open(VERI, 'w', encoding='utf8'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    uygula()
    for h in ('FF7A5A', 'FFF2EA', 'B9B5B2', '48090A', 'FFE22E'): print(h, ters(h))
