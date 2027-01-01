"""Her Suiton'un MADDESİ (su boyası): renkler referans karesinde GÖRÜNEN renk; oyunun renk eğrisinin tersiyle çevrilir (Katon madde.ters).
python plan/blender/suiton/madde.py -> godot/data/suiton_madde.json'u günceller (model yeniden üretilince kendiliğinden uygulanır).
Renk sırası: köpük beyazı, açık su, orta, koyu, kontur."""
import os, sys, json, importlib.util
_s = importlib.util.spec_from_file_location('katon_madde', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'katon', 'madde.py'))
_km = importlib.util.module_from_spec(_s); _s.loader.exec_module(_km); ters = _km.ters
K = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); VERI = K + '/godot/data/suiton_madde.json'


# ANİME SU (CLAUDE.md 25, kullanıcı 2026-12-21: "sudan bir şey anlamadım, beyaz kareler"): soluk gri-beyaz su paletleri
# Storm suyu gibi DOYGUN maviye çekilir: köpük beyaz kalır, açık / orta / koyu / kontur bantları belirgin mavi, ton korunur.
# Su olmayan maddeler (şurup, macun, krem, mürekkep, asit, yılan, el...) kendi rengini korur.
RENKLI = {'fuuton_daitoppa', 'seisui_ryujin_no_taki', 'suien_ryokuu', 'suien_ryuso', 'suien_shugo_izumi', 'suien_chakra_junkan', 'suien_eiyu_no_hana', 'suien_suihonryu', 'suien_midori_uzu', 'suien_mikazuki_suijin', 'suien_wakimizu_hashira', 'suien_kiyome_no_ike', 'suiton_gekiryudan', 'hoshigaki_gyojin', 'hozuki_mizu_muchi', 'suiton_kokuu_no_jutsu', 'komu_kekkaijutsu', 'chigiri_kyushu_no_jutsu', 'shabondama_no_ninjutsu', 'suiton_homatsu_rappa', 'ketsueki_henkan_no_jutsu', 'kibaku_awa', 'mekura_awa', 'sumi_awa_bakuhatsu', 'sekken_awa', 'joki_boi'}   # su rengine çekilmeyen teknikler (patlama ışığı, mürekkep, sabun)
SU_DEGIL = {'-', 'sis', 'surup', 'macun', 'kremsi', 'dikenli', 'kin', 'yilan', 'el', 'asit', 'hortum', 'turkuaz', 'ejder', 'kutle', 'parilti', 'sabun'}
_BANT = {'c_sari': (.42, .97), 'c_turuncu': (.68, .86), 'c_kizil': (.80, .66), 'c_kor': (.85, .34)}   # en az doygunluk, parlaklık


def anime(madde, k, hx):
    import colorsys
    if madde in SU_DEGIL or k not in _BANT:
        return hx
    r, g, b = (int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if s < .12:
        h = 0.57   # renksiz griyse: su mavisi
    h = min(max(h, .50), .62)   # camgöbeği .. lacivert arası
    s0, v0 = _BANT[k]
    r, g, b = colorsys.hsv_to_rgb(h, max(s, s0), min(v, v0) if k != 'c_sari' else max(min(v, v0), .85))
    return '%02X%02X%02X' % (round(r * 255), round(g * 255), round(b * 255))


def R(b, a, o, k, c): return dict(c_beyaz=b, c_sari=a, c_turuncu=o, c_kizil=k, c_kor=c)


def ejder(renk, leke=.35, kontur=.30, damar=.10, kopuk=.75, sik=1.6, ton=0., kk=.5, **o): return dict(madde='ejder', boya=(leke, kontur, damar, kopuk), ek=(sik, 0, ton, kk), **R(*renk), **o)
def duvar(renk, leke=.3, kontur=.25, cizgi=.07, kopuk=.7, sik=1.2, dalga=0., ton=0., kk=.6, **o): return dict(madde='duvar', boya=(leke, kontur, cizgi, kopuk), ek=(sik, dalga, ton, kk), **R(*renk), **o)
def cam(renk, leke=.25, kenar=.45, cizgi=.08, kopuk=.7, sik=1.4, ort=.55, ton=0., **o): return dict(madde='cam', boya=(leke, kenar, cizgi, kopuk), ek=(sik, ort, ton, 0), **R(*renk), **o)
def derin(renk, leke=.35, kontur=.28, tel=.05, kopuk=.72, sik=1.1, ton=0., kk=.8, **o): return dict(madde='derin', boya=(leke, kontur, tel, kopuk), ek=(sik, 0, ton, kk), **R(*renk), **o)
def basinc(renk, leke=.25, kontur=.30, bosluk=.06, kopuk=.75, sik=.35, hiz=6., ton=0., kk=.5, **o): return dict(madde='basinc', boya=(leke, kontur, bosluk, kopuk), ek=(sik, hiz, ton, kk), **R(*renk), **o)
def turkuaz(renk, leke=.3, kiyi=.30, parilti=.74, kopuk=.72, sik=1.3, ton=0., kk=.4, **o): return dict(madde='turkuaz', boya=(leke, kiyi, parilti, kopuk), ek=(sik, 0, ton, kk), **R(*renk), **o)
def burgu(renk, leke=.3, kontur=.28, oluk=.07, kopuk=.74, sik=1.1, hiz=2.5, ton=0., kk=.6, **o): return dict(madde='burgu', boya=(leke, kontur, oluk, kopuk), ek=(sik, hiz, ton, kk), **R(*renk), **o)
def kopek(renk, leke=.3, kontur=.32, cizgi=.06, kopuk=.74, sik=.55, akis=1.2, ton=0., kk=.7, **o): return dict(madde='kopek', boya=(leke, kontur, cizgi, kopuk), ek=(sik, akis, ton, kk), **R(*renk), **o)
def deniz(renk, leke=.3, kontur=.25, cizgi=.07, kopuk=.72, sik=44., akis=.03, ton=0., kk=.6, **o): return dict(madde='deniz', boya=(leke, kontur, cizgi, kopuk), ek=(sik, akis, ton, kk), **R(*renk), **o)
def serit(renk, leke=.3, kiyi=.3, cizgi=.07, kopuk=.74, sik=2.2, hiz=1.5, ton=0., kk=.5, **o): return dict(madde='serit', boya=(leke, kiyi, cizgi, kopuk), ek=(sik, hiz, ton, kk), **R(*renk), **o)
def el(renk, leke=.3, kontur=.28, damar=.06, kopuk=.72, sik=1.0, ton=0., kk=.6, **o): return dict(madde='el', boya=(leke, kontur, damar, kopuk), ek=(sik, 0, ton, kk), **R(*renk), **o)
def kasirga(renk, leke=.3, kiyi=.4, cizgi=.08, kopuk=.74, sik=.8, hiz=3., saydam=.3, **o): return dict(madde='kasirga', boya=(leke, kiyi, cizgi, kopuk), ek=(sik, hiz, saydam, 0), **R(*renk), **o)
def fiskiye(renk, leke=.25, kontur=.28, cizgi=.05, kopuk=.74, sik=7., hiz=0., ton=0., kk=.4, **o): return dict(madde='fiskiye', boya=(leke, kontur, cizgi, kopuk), ek=(sik, hiz, ton, kk), **R(*renk), **o)
def inci(renk, leke=.2, kiyi=.45, isik=.12, kopuk=.8, ort=.35, ton=0., **o): return dict(madde='inci', boya=(leke, kiyi, isik, kopuk), ek=(0, ort, ton, 0), **R(*renk), **o)
def girdap(renk, leke=.3, kontur=.3, kol=.09, kopuk=.74, sik=.35, hiz=.6, ton=0., kk=.5, **o): return dict(madde='girdap', boya=(leke, kontur, kol, kopuk), ek=(sik, hiz, ton, kk), **R(*renk), **o)
def dolu(renk, leke=.2, kiyi=.45, isik=.12, kopuk=.8, sik=1.5, ort=.4, ton=0., **o): return dict(madde='dolu', boya=(leke, kiyi, isik, kopuk), ek=(sik, ort, ton, 0), **R(*renk), **o)
def ip(renk, leke=.25, kontur=.3, burgu=.08, kopuk=.76, sik=2.5, hiz=2., ton=0., **o): return dict(madde='ip', boya=(leke, kontur, burgu, kopuk), ek=(sik, hiz, ton, 0), **R(*renk), **o)
def selale(renk, leke=.25, kontur=.25, bant=.12, kopuk=.74, sik=3., hiz=2.5, ton=0., **o): return dict(madde='selale', boya=(leke, kontur, bant, kopuk), ek=(sik, hiz, ton, 0), **R(*renk), **o)
def kutle(renk, leke=.3, kontur=.28, cizgi=.06, kopuk=.74, sik=.8, hiz=2., ton=0., kk=.5, **o): return dict(madde='kutle', boya=(leke, kontur, cizgi, kopuk), ek=(sik, hiz, ton, kk), **R(*renk), **o)
def serpinti(renk, leke=.4, dag=.5, benek=.30, kopuk=.8, sik=9., ort=.85, ton=0., **o): return dict(madde='serpinti', boya=(leke, dag, benek, kopuk), ek=(sik, ort, ton, 0), **R(*renk), **o)

def sutun(renk, leke=.25, kontur=.25, cizgi=.06, kopuk=.74, sik=14., hiz=2.5, ton=0., kk=.5, **o): return dict(madde='sutun', boya=(leke, kontur, cizgi, kopuk), ek=(sik, hiz, ton, kk), **R(*renk), **o)
def kure(renk, leke=.3, kontur=.28, halka=.05, kopuk=.74, sik=1.1, hiz=.8, ton=0., kk=.5, **o): return dict(madde='kure', boya=(leke, kontur, halka, kopuk), ek=(sik, hiz, ton, kk), **R(*renk), **o)
def kiyi(renk, leke=.3, kontur=.3, puruz=.3, kopuk=.74, yuk=.75, gur=.5, ton=0., kk=.6, **o): return dict(madde='kiyi', boya=(leke, kontur, puruz, kopuk), ek=(yuk, gur, ton, kk), **R(*renk), **o)
def yilan(renk, leke=.3, kontur=.3, benek=.6, kopuk=.74, sik=.9, cizgi=1.3, ton=0., kk=.6, **o): return dict(madde='yilan', boya=(leke, kontur, benek, kopuk), ek=(sik, cizgi, ton, kk), **R(*renk), **o)
def yildiz(renk, leke=.2, kontur=.3, benek=.68, kopuk=.8, sik=9., ort=.22, ton=0., **o): return dict(madde='yildiz', boya=(leke, kontur, benek, kopuk), ek=(sik, ort, ton, 0), **R(*renk), **o)
def sel(renk, leke=.3, kontur=.28, benek=.72, kopuk=.74, zy=2.5, za=.9, ton=0., kk=.5, **o): return dict(madde='sel', boya=(leke, kontur, benek, kopuk), ek=(zy, za, ton, kk), **R(*renk), **o)
def surup(renk, leke=.25, kenar=.3, cizgi=.06, kopuk=.86, sik=1.2, saydam=.72, ton=0., parla=.8, **o): return dict(madde='surup', boya=(leke, kenar, cizgi, kopuk), ek=(sik, saydam, ton, parla), **R(*renk), **o)
def hapis(renk, leke=.2, kenar=.45, cizgi=.07, kopuk=.8, sik=1.4, saydam=.4, ton=0., hiz=.25, **o): return dict(madde='hapis', boya=(leke, kenar, cizgi, kopuk), ek=(sik, saydam, ton, hiz), **R(*renk), **o)
def kalkan(renk, leke=.2, kontur=.3, cizgi=.08, kopuk=.8, sik=.45, saydam=.55, ton=0., akis=.15, **o): return dict(madde='kalkan', boya=(leke, kontur, cizgi, kopuk), ek=(sik, saydam, ton, akis), **R(*renk), **o)
def macun(renk, leke=.25, kontur=.3, cizgi=.05, kopuk=.86, sik=1.5, parla=.78, ton=0., guc=1., **o): return dict(madde='macun', boya=(leke, kontur, cizgi, kopuk), ek=(sik, parla, ton, guc), **R(*renk), **o)
def kremsi(renk, leke=.25, kontur=.3, serit=.06, kopuk=.86, sik=1.2, delik=0., ton=0., parla=.62, **o): return dict(madde='kremsi', boya=(leke, kontur, serit, kopuk), ek=(sik, delik, ton, parla), **R(*renk), **o)
def vizkoz(renk, leke=.2, kenar=.4, cizgi=.05, kopuk=.86, sik=1.2, saydam=.35, ton=0., parla=.8, **o): return dict(madde='vizkoz', boya=(leke, kenar, cizgi, kopuk), ek=(sik, saydam, ton, parla), **R(*renk), **o)
def kin(renk, leke=.3, kontur=.3, kol=.12, kopuk=.86, sik=.35, kolsay=3., ton=0., hiz=.12, **o): return dict(madde='kin', boya=(leke, kontur, kol, kopuk), ek=(sik, kolsay, ton, hiz), **R(*renk), **o)
def tasan(renk, leke=.25, kontur=.25, ag=.06, kopuk=.74, sik=.45, akis=.12, ton=0., kk=.5, **o): return dict(madde='tasan', boya=(leke, kontur, ag, kopuk), ek=(sik, akis, ton, kk), **R(*renk), **o)
def igne(renk, leke=.15, kontur=.3, cizgi=0., kopuk=.8, sik=1., ort=.6, ton=0., isik=0., **o): return dict(madde='igne', boya=(leke, kontur, cizgi, kopuk), ek=(sik, ort, ton, isik), **R(*renk), **o)

def sabun(renk, leke=.2, kiyi=.5, kopuk=.86, sik=1.6, gk=.8, saydam=.08, parla=.9, **o): return dict(madde='sabun', boya=(leke, kiyi, 0, kopuk), ek=(sik, gk, saydam, parla), **R(*renk), **o)
def dikenli(renk, leke=.25, kontur=.3, isin=.08, kopuk=.86, sik=6., ton=0., **o): return dict(madde='dikenli', boya=(leke, kontur, isin, kopuk), ek=(sik, 0, ton, 0), **R(*renk), **o)
def fiskin(renk, leke=.25, kontur=.3, cizgi=.06, kopuk=.86, sik=2., cek=.55, ton=0., **o): return dict(madde='fiskin', boya=(leke, kontur, cizgi, kopuk), ek=(sik, cek, ton, 0), **R(*renk), **o)
def tel(renk, kontur=.25, sik=2.5, hiz=1.2, guc=.8, **o): return dict(madde='tel', boya=(0, kontur, 0, 9.), ek=(sik, hiz, 0, guc), **R(*renk), **o)
def parilti(renk, leke=.3, halka=.08, kopuk=.86, sik=3., hiz=.6, saydam=.45, **o): return dict(madde='parilti', boya=(leke, 0, halka, kopuk), ek=(sik, hiz, saydam, 0), **R(*renk), **o)
def perde(renk, leke=.2, saydam=.75, **o): return dict(madde='perde', boya=(leke, 0, 0, 9.), ek=(0, saydam, 0, 0), **R(*renk), **o)
def hortum(renk, leke=.3, kontur=.28, serit=.09, kopuk=.74, sik=.55, kol=2., ton=0., hiz=.5, **o): return dict(madde='hortum', boya=(leke, kontur, serit, kopuk), ek=(sik, kol, ton, hiz), **R(*renk), **o)
def cise(renk, leke=.2, kontur=.3, kopuk=.86, cek=.6, ton=0., isik=0., **o): return dict(madde='cise', boya=(leke, kontur, 0, kopuk), ek=(0, cek, ton, isik), **R(*renk), **o)
def algi(renk, leke=.2, kiyi=.45, halka=.06, kopuk=.86, sik=4., hiz=.35, saydam=.08, alt=.55, **o): return dict(madde='algi', boya=(leke, kiyi, halka, kopuk), ek=(sik, hiz, saydam, alt), **R(*renk), **o)
def asit(renk, leke=.25, kontur=.3, kopuk=.86, saydam=.06, mod=0., sirt=0., **o): return dict(madde='asit', boya=(leke, kontur, 0, kopuk), ek=(0, sirt, saydam, mod), **R(*renk), **o)

def ayna(renk, leke=.3, kontur=.3, serit=.09, kopuk=.86, kol=5., hiz=.35, saydam=.3, mod=0., **o): return dict(madde='ayna', boya=(leke, kontur, serit, kopuk), ek=(kol, hiz, saydam, mod), **R(*renk), **o)
def sis(renk, leke=.3, kontur=.26, cizgi=.05, kopuk=.82, bas=2.5, son=6.0, ton=0., hiz=.25, **o): return dict(madde='sis', boya=(leke, kontur, cizgi, kopuk), ek=(bas, son, ton, hiz), **R(*renk), **o)
def kiragi(renk, leke=.3, kontur=.3, cizgi=.08, kopuk=.86, kristal=6., dikey=0., saydam=1., parilti=1., **o): return dict(madde='kiragi', boya=(leke, kontur, cizgi, kopuk), ek=(kristal, dikey, saydam, parilti), **R(*renk), **o)
def kamakiri(renk, leke=.2, kiyi=.5, bogum=.06, kopuk=.86, sik=7., parla=1., saydam=.08, **o): return dict(madde='kamakiri', boya=(leke, kiyi, bogum, kopuk), ek=(sik, parla, saydam, 0), **R(*renk), **o)
def hiromori(renk, leke=.25, kiyi=.35, kopuk=.86, gk=1.4, yildiz=1., saydam=.02, mod=0., **o): return dict(madde='hiromori', boya=(leke, kiyi, 0, kopuk), ek=(gk, yildiz, saydam, mod), **R(*renk), **o)
def tadayoi(renk, leke=.25, kiyi=.45, kopuk=.86, gk=1.2, tortu=-.55, saydam=.05, mod=0., **o): return dict(madde='tadayoi', boya=(leke, kiyi, 0, kopuk), ek=(gk, tortu, saydam, mod), **R(*renk), **o)

M = {
 # Grup 1 · Ejder, sed, köpekbalığı, şelale, mermi
 'suiton_suiryuudan': {'goz': ejder(('FFF6B0', 'FFE680', 'F2C84A', 'C89A30', '8A6A20'), leke=.1, kontur=.0, damar=0., kopuk=9.),
                       '*': ejder(('F4FFFC', 'BFEDE6', '96D6D0', '6CB4B4', '3E7E8A'), leke=.42, kontur=.20, damar=.075, kopuk=.78, sik=2.4, kk=.4)},
 'suiton_suijinheki': {'*': duvar(('F8FDFF', 'BDE6F4', '8CCAE6', '5E9EC6', '2E5E86'), leke=.32, kontur=.22, cizgi=.06, kopuk=.70, sik=1.0, dalga=2.6, kk=.7)},
 'suiton_suikoudan': {'goz': ejder(('FFFFFF', '2A3A5A', '1A2440', '101830', '080C18'), leke=0., kontur=0., damar=0., kopuk=9.),
                      '*': cam(('F4FBFF', '7CCBFF', '3E9CF0', '2466C8', '123A86'), leke=.28, kenar=.42, cizgi=.07, kopuk=.74, sik=1.3, ort=.62)},
 'suiton_daibakufu_no_jutsu': {'*': derin(('F2F7FA', '4C86B4', '2E6496', '1C4474', '0E2648'), leke=.32, kontur=.30, tel=.045, kopuk=.70, sik=.9, kk=.85)},
 'suiton_teppodama': {'*': serpinti(('F6FBFF', 'C8DEEC', 'A4C2DA', '7E9EBC', '7896B2'), leke=.35, dag=.55, benek=.28, kopuk=.82, sik=7.5, ort=.9)},
 # Grup 2 · Basınç jeti, turkuaz borazan, burgu dişler, dev köpekbalığı, deniz
 'suiton_suidanha': {'*': basinc(('FFFFFF', 'D2F0FF', '9ED2EE', '6EA8CC', '34607E'), leke=.2, kontur=.30, bosluk=.025, kopuk=.74, sik=.32, hiz=7.)},
 'suiton_mizurappa': {'*': turkuaz(('F4FFFD', '8FF2E0', '5AD8CC', '2FA6A8', '1E6E78'), leke=.3, kiyi=.32, parilti=.72, kopuk=.72, sik=1.2)},
 'suiton_suigadan': {'*': burgu(('F2FAFF', '9CCBEF', '5E9AD8', '2E64A8', '183C70'), leke=.3, kontur=.28, oluk=.08, kopuk=.74, sik=.9, hiz=3.)},
 'suiton_daikodan_no_jutsu': {'dis': kopek(('FFFFFF', 'F4FAFC', 'E2EEF2', 'C4D8DE', '5A7C88'), leke=0., kontur=.18, cizgi=0., kopuk=9., kk=0.),
                              '*': kopek(('EAF8FA', '5FB4C4', '2E8496', '1A5868', '0C2C38'), leke=.3, kontur=.32, cizgi=.05, kopuk=.74, sik=.5, akis=1.5)},
 'suiton_bakusui_shoha': {'*': deniz(('EEF6F6', '8CB4C0', '6A98A8', '4A7488', '28465C'), leke=.3, kontur=.25, cizgi=.05, kopuk=.72, sik=44., akis=.03)},
 # Grup 3 · Dönen şerit, dalga eli, burgu akıntı, ağız fıskiyesi, su tanesi
 'suiton_suishoha': {'*': serit(('F6FAFC', 'C6D6E0', 'A6BCCA', '8098AC', '50687E'), leke=.3, kiyi=.3, cizgi=.06, kopuk=.74, sik=1.6, hiz=1.2)},
 'suiton_suihachi': {'*': el(('EEF2EA', '6E9A88', '4E7A6A', '33584C', '1C342C'), leke=.3, kontur=.28, damar=.05, kopuk=.72, sik=.8)},
 'suiton_hahonryu': {'*': kasirga(('F4FAFF', 'B4CCE0', '8EAACC', '6A86AA', '3A5070'), leke=.3, kiyi=.42, cizgi=.07, kopuk=.74, sik=.9, hiz=4., saydam=.5)},
 'suiton_suidan_no_jutsu': {'*': fiskiye(('FFFFFF', 'EEF6FA', 'D2E4EE', 'A8C4D4', '6E8CA0'), leke=.22, kontur=.26, cizgi=.04, kopuk=.76, sik=9.)},
 'mizudeppo_no_jutsu': {'*': inci(('FFFFFF', '9AD8FF', '5EB4F0', '3484D0', '1C4C90'), leke=.2, kiyi=.5, isik=.10, kopuk=.8, ort=.3)},
 # Grup 4 · Azgın akıntı, dolu, kırbaç, şelale, su kütlesi
 'suiton_daibakuryu': {'*': girdap(('E8F2F6', '3C7A98', '23587A', '163E5C', '0A2034'), leke=.3, kontur=.3, kol=.09, kopuk=.74, sik=.3, hiz=.5)},
 'suiton_amearare': {'*': dolu(('FFFFFF', 'B6DCEC', '7CB6D4', '4C88B0', '22507A'), leke=.2, kiyi=.45, isik=.11, kopuk=.8, sik=1.3, ort=.45)},
 'suiton_suiben': {'*': ip(('FFFFFF', 'F0F6F8', 'D6E4EA', 'A6BAC4', '66808E'), leke=.25, kontur=.3, burgu=.07, kopuk=.76, sik=2.2, hiz=2.)},
 'suiton_takitsubo_no_jutsu': {'*': selale(('FFFFFF', 'F4F9FC', 'DCEBF4', 'A6CBE2', '6A98B8'), leke=.25, kontur=.22, bant=.14, kopuk=.74, sik=2.5, hiz=3.)},
 'suiton_suijinchu': {'*': kutle(('F2FBFA', 'A8D8D6', '86C0C0', '5E9EA4', '2E6670'), leke=.3, kontur=.28, cizgi=.05, kopuk=.74, sik=.7, hiz=2.)},
 # Grup 5 · Dik sütun, dev küre, kırılan dalga halkası, yılan ağzı, su kurşunu
 'suiton_suichu': {'*': sutun(('FFFFFF', 'DCEEF8', 'A8D0EA', '78A8CC', '3E6E96'), leke=.25, kontur=.25, cizgi=.07, kopuk=.74, sik=14., hiz=2.5)},
 'suiton_daikaisuidan': {'*': kure(('FFFFFF', 'D2D7DA', 'B2B9BE', '8A939A', '545C64'), leke=.3, kontur=.26, halka=.08, kopuk=.74, sik=1.1, hiz=.8)},
 'suiton_haran_bansho': {'*': kiyi(('EEF8FC', 'A8D4E8', '3A5E86', '213C64', '14233E'), leke=.3, kontur=.3, puruz=.3, kopuk=.74, yuk=1.35, gur=.6)},
 'suiton_ja_no_kuchi': {'*': yilan(('C8D4E6', '7286B2', '50669A', '3A4C7A', '222E52'), leke=.3, kontur=.3, benek=.6, kopuk=.74, sik=.9, cizgi=1.3)},
 'mizudeppo_nicho': {'*': yildiz(('FFFFFF', 'D8F6F8', 'A8E4EC', '78C4D4', '3E8C9E'), leke=.2, kontur=.3, benek=.68, kopuk=.8, sik=9., ort=.22)},
 # Grup 6 · Köpekbalığı seli, şurup, su hapsi, su kalkanı
 'suiton_senshokuko': {'*': sel(('F4F8FC', '3A64A0', '24487E', '182E5C', '0A1430'), benek=.8, zy=3.6, za=1.1), 'sura': sel(('F4FAFF', 'B6D2EA', '8EB4D8', '6A92BE', '2A4A78'), benek=1.2, za=0., kontur=.32)},
 'suiton_mizuame_nabara': {'*': surup(('FFF6E0', 'E2C48A', 'C8A064', '9A7444', '3E7280'), saydam=.55), 'dok': surup(('FFF6E0', 'D8B888', 'C09A68', '8A6A44', '3E7280'), saydam=.85), 'tel': surup(('FFF6E0', 'D8B888', 'C09A68', '8A6A44', '3E7280'), saydam=.9)},
 'suiro_no_jutsu': {'*': hapis(('FFFFFF', '7CC8F4', '48A8EC', '2A78D8', '123C9C'), saydam=.22, cizgi=.05), 'kol': hapis(('FFFFFF', 'A8DAF4', '6EB8E8', '3A86D0', '1A4EA8'), saydam=.7), 'cik': hapis(('FFFFFF', 'A8DAF4', '6EB8E8', '3A86D0', '1A4EA8'), saydam=.75), 'cok': hapis(('FFFFFF', 'A8DAF4', '6EB8E8', '3A86D0', '1A4EA8'), saydam=.7)},
 'suiton_tate_eboshi': {'*': kalkan(('F4F8FA', 'B4C6D4', '98AEC0', '7690A6', '465C70'), saydam=.4, cizgi=.06), 'yut': kalkan(('F4F8FA', 'B4C6D4', '98AEC0', '7690A6', '465C70'), saydam=.8)},
 # Grup 7 · Sarmal şurup, şurup tüfeği, yapışkan mercek, kin yağmuru, bin iğne
 'mizuame_bakujo': {'*': macun(('FFFCEE', 'F2E6BC', 'DECA92', 'BA9C64', '6E5634'))},
 'mizuame_teppo': {'*': kremsi(('FFFFFF', 'D8DCD2', 'B6BAB0', '8E9288', '2C3030'), parla=.8), 'kapla': kremsi(('FFFFFF', 'D8DCD2', 'B6BAB0', '8E9288', '1A1E1E'), kontur=.22, delik=.14, parla=.8), 'sicra': kremsi(('FFFFFF', 'D8DCD2', 'B6BAB0', '8E9288', '1A1E1E'), kontur=.22, delik=.06, parla=.8)},
 'nensuikai': {'*': vizkoz(('FFFFFF', 'D6DEE6', 'B6C0CA', '8E9AA8', '4C5664'), parla=.95)},
 'uramiame': {'*': tasan(('FFFFFF', '9CCCD8', '6AA8BC', '4A889E', '2A5A70')), 'bulut_ac': kin(('C8D0DA', '6E7A8C', '566274', '3E4858', '262E3A')), 'bulut': kin(('C8D0DA', '6E7A8C', '566274', '3E4858', '262E3A'))},
 'sensatsu_suisho': {'*': igne(('FFFFFF', 'CDE6F0', '9CC8DE', '6A9EBE', '2E5A7C'), ort=.86), 'patla': igne(('F4FCFF', 'B4DEEE', '86C2DC', '5A9EC4', '3A7AA4'), leke=.35, kontur=.22, cizgi=.07, sik=1.1, ort=1.5, isik=1.)},
 # Grup 8 · Su balonu, kukla jeti + çakra ipi, yağmura çözülme, burgulu sütun, çakralı yağmur
 'mizufusen_no_jutsu': {'*': sabun(('FFFFFF', 'E6F0F4', 'C8D8E0', 'A0B4C0', '7C7CA8')), 'patla': dikenli(('FFFBEA', 'EADFC0', 'D4C29A', 'B49C74', '7A6448'))},
 'kugutsu_suiton_yoame': {'*': fiskin(('FFFFFF', 'E8F0F4', 'C4D2DC', '9AACBC', '5A6E84')), 'tel': tel(('F0F8FF', 'B8D4FF', '6E9EEC', '3E6CC8', '1E3C88'))},
 'ame_kakure': {'gol': parilti(('F4F8F6', 'C6D6D0', 'A0B4AE', '7A9090', '4A6060'), halka=.05, saydam=.38), '*': perde(('FFFFFF', 'DDE6E8', 'BCC8CC', '98A6AC', '6A7880'))},
 'suiton_suigun_suima': {'*': hortum(('E6FFF2', '86D8B6', '52B892', '2E8C6E', '145040'), serit=.11, sik=.8, kol=3.)},
 'ukojizai_no_jutsu': {'*': cise(('FFFFFF', 'C8CED6', 'A8B0BA', '828C98', '4E5662'), cek=.85), 'arayici': cise(('FFFFFF', 'E0ECF8', 'B4CCE8', '86A6D0', '4A6A98'), cek=.45, isik=.35)},
 'kanchi_suikyu': {'*': algi(('FFFFFF', 'D8EEF4', 'A8D4E4', '6AAACC', '3E7A9A'), sik=0., hiz=0., saydam=.5, alt=.0), 'kure': algi(('FFFFFF', 'D8EEF4', 'A8D4E4', '3E80B0', '2E6A90'), alt=.65), 'dalga': algi(('FFFFFF', 'D8EEF4', 'A8D4E4', '6AAACC', '3E7A9A'), sik=0., hiz=0., saydam=.22, alt=.0)},
 'santoka': {'*': asit(('FFFFFF', 'E4E8EE', 'C4CCD6', 'A0A8B8', '4C5060')), 'havuz': asit(('C8C49A', 'A4A070', '86825A', '66633F', '3A3822'), mod=1., sirt=.85), 'buhar': asit(('FFFFFF', 'F4F4F0', 'DCDCD6', 'B8B8B4', '6E6E6A'), mod=1.)},
 # Grup 10 · Su aynası, kırağı gizlenmesi, su peygamberdevesi, köpük kalkanı, süzülen köpük
 'suiton_mizukagami_no_jutsu': {'*': ayna(('FFFFFF', 'C6EEF2', '8ED0DA', '3A6E78', '1E3E46')), 'disk': ayna(('FFFFFF', 'D6F4F8', '8ED0DA', '3A6E78', '1E3E46'), mod=1., saydam=.35, serit=.1)},
 'mizu_bunshin_no_jutsu': {'*': ejder(('F8FDFF', 'BDE6F4', '8CCAE6', '5E9EC6', '2E5E86'), damar=.07, kopuk=.72)},
 'suiton_gosuiwan_no_jutsu': {'*': ejder(('F8FDFF', 'C4E8F6', '8CCAE6', '5096C0', '24507A'), damar=.06, kopuk=.70)},
 'tenkyu': {'*': ejder(('FFFFFF', 'D8F2FC', '9ED6EE', '5A9CC8', '1E4470'), damar=.0, kopuk=.66, kontur=.34)},
 'obore_awa': {'*': tadayoi(('FFFFFF', 'E6F0F2', 'C0D8E0', '90B4C4', '5C6E84')), 'su': ejder(('F8FDFF', 'BDE6F4', '7CC0E2', '4A8EBE', '22507E'), damar=.05, kopuk=.8), 'patla': tadayoi(('FFFFFF', 'EEF6F8', 'C8DEE6', '98BACA', '6A7888'), mod=1.)},
 'kibaku_awa': {'*': tadayoi(('FFFFFF', 'E6F0F2', 'C0D8E0', '90B4C4', '5C6E84')), 'patla': fiskin(('FFFFFF', 'FFF8D8', 'F0E0A0', 'C8A868', '5A4630'))},
 'mekura_awa': {'*': tadayoi(('FFFFFF', 'F0F8FA', 'D0E4EC', 'A0C4D4', '6A8898')), 'parla': fiskin(('FFFFFF', 'FFFFF2', 'F6F2D0', 'D8D0A0', '7A7050'))},
 'sumi_awa_bakuhatsu': {'*': tadayoi(('E8EEF0', '8894A0', '3A4250', '1A2028', '080A10')), 'patla': ejder(('6A7080', '2E3440', '1A1E26', '0E1016', '000000'), damar=.0, kopuk=.95)},
 'sekken_awa': {'*': tadayoi(('FFFFFF', 'F4F8FA', 'DCE8EE', 'B4C8D4', '7A8C9C'))},
 'bubble_clone_technique': {'*': tadayoi(('FFFFFF', 'E6F0F2', 'C0D8E0', '90B4C4', '5C6E84')), 'patla': tadayoi(('FFFFFF', 'EEF6F8', 'C8DEE6', '98BACA', '6A7888'), mod=1.)},
 'suiro_sameodori_no_jutsu': {'*': duvar(('F8FDFF', 'A8DCF2', '6AB4E0', '3A80BC', '1A4A84'), leke=.32, kontur=.22, cizgi=.06, kopuk=.74, sik=.6, kk=.7)},
 'suiton_suikosandan_no_jutsu': {'*': ejder(('F8FDFF', 'B4E2F6', '78C0E6', '3E88C2', '1C4A80'), damar=.08, kopuk=.74)},
 'hoshigaki_same': {'*': ejder(('F8FDFF', 'A8DCF2', '6AB4E0', '3A80BC', '1A4A84'), damar=.08, kopuk=.74)},
 'suiton_mizu_shuriken': {'*': ejder(('FFFFFF', 'D4F0FC', '96D0EE', '5698C8', '1E4C80'), damar=.05, kopuk=.7)},
 'suiton_suisandan': {'*': ejder(('FFFFFF', 'C8EAF8', '88C6E8', '4A8EC4', '1C4A80'), damar=.05, kopuk=.7)},
 'kirigakure_no_jutsu': {'*': sis(('F4F6F7', 'D2D9DE', 'A9B4BE', '7F8C9B', '46546A'))},
 'joki_boi': {'*': tadayoi(('FFFFFF', 'EEF2F4', 'CED8DE', '98A6B2', '2E3644')), 'patla': tadayoi(('FFFFFF', 'F6F8FA', 'DCE4EA', 'B0BCC6', '7C8894'), mod=1.)},
 'iryo_suiton_mizukurage': {'*': tadayoi(('F4FCFF', 'B8E4F8', '7CC4EE', '4A90D0', '24569A'))},
 'suiton_kakuremino': {'*': ejder(('F8FDFF', 'B4E2F6', '78C0E6', '3E88C2', '1C4A80'), damar=.06, kopuk=.74)},
 'suiton_mizu_arare': {'*': ejder(('F8FDFF', 'BCE6F8', '80C6EA', '4690CC', '205290'), damar=.06, kopuk=.7)},
 'suiton_taihodan': {'*': ejder(('F8FDFF', 'B0E0F6', '72BCE4', '3A84C0', '1A467E'), damar=.08, kopuk=.74)},
 'shimogakure_no_jutsu': {'*': kiragi(('FFFFFF', 'E4EEF4', 'C2D2DE', '94A8BC', '5C708A')), 'perde': kiragi(('FFFFFF', 'E8F0F6', 'C8D6E2', 'A0B2C4', '6E84A0'), kristal=3., dikey=4., saydam=.1, cizgi=.12), 'sis': kiragi(('FFFFFF', 'E8F0F6', 'D2DEE8', 'B0C0D0', '8094AA'), kristal=2., saydam=.22, parilti=.4)},
 'iryo_suiton_mizukamakiri': {'*': kamakiri(('FFFFFF', 'D4EEF6', 'A8D8EC', '78B4D4', '4A7C9C')), 'kesik': kamakiri(('FFFFFF', 'D4EEF6', 'A8D8EC', '78B4D4', '4A7C9C'), sik=0., saydam=.3)},
 'homatsu_hiromori': {'*': hiromori(('FFFFFF', 'E8F2F4', 'B8D8E4', '88B4C8', '6A8898')), 'patla': hiromori(('FFFFFF', 'E8F4F8', 'B8D8E4', '88B4C8', '6A8898'), mod=1.)},
 'homatsu_tadayoi': {'*': tadayoi(('FFFFFF', 'E6F0F2', 'C0D8E0', '90B4C4', '707C8C')), 'patla': tadayoi(('FFFFFF', 'EEF6F8', 'C8DEE6', '98BACA', '6A7888'), mod=1.)},
 'araumi_shibuki': {'*': deniz(('F6FCFC', '5EA8B8', '2E7690', '1A4E6A', '0C2A42'), sik=36., akis=.04), 'kabar': ejder(('FFFFFF', 'C4E6F2', '7EB8D4', '3E7FA6', '1A4A70'), damar=.06, kopuk=.76),
                    'kir': ejder(('FFFFFF', 'CCEAF4', '86BED8', '4484AA', '1C4C74'), damar=.05, kopuk=.8)},
 'sento': {'*': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.05, kopuk=.72)},
 'suiton_suichu_hogeki': {'*': ejder(('FFFFFF', 'C0E6F6', '7EC0E4', '3E86C0', '1A4880'), damar=.06, kopuk=.74), 'serit': serit(('FFFFFF', 'B6E0F4', '74B8E0', '3A7EB8', '1A4478'))},
 'suiton_kaisui_hodan': {'*': kutle(('F2FAFC', '6CB2C8', '347E9E', '1C5274', '0C2C48')), 'cok': ejder(('FFFFFF', 'BEE2EE', '6EAEC8', '2E7298', '143E62'), damar=.05, kopuk=.78)},
 'suiton_suijun': {'*': ejder(('FFFFFF', 'C6E8F6', '84C2E4', '4488C0', '1C4A80'), damar=.06, kopuk=.74), 'kalkan': girdap(('F4FAFC', '7CC0E0', '3E88BE', '1E5690', '0C2C58'), sik=.5, hiz=.8)},
 'suiton_meikyo_shisui': {'*': cam(('FFFFFF', 'D6F2FC', '9AD2EE', '5C9CCC', '22568C'), leke=.15, kenar=.5, cizgi=.06, kopuk=.8, ort=.45), 'cok': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.05, kopuk=.76)},
 'suiton_dogo_tatsumaki': {'*': burgu(('F4FAFC', '86BEDC', '4688BC', '22568E', '0E2C58'), hiz=3.), 'yut': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.05, kopuk=.76),
                           'dagil': ejder(('FFFFFF', 'BEE2EE', '6EAEC8', '2E7298', '143E62'), damar=.05, kopuk=.78)},
 'suiton_teppunokyu': {'*': ejder(('FFFFFF', 'C0E6F6', '7EC0E4', '3E86C0', '1A4880'), damar=.07, kopuk=.74)},
 'suiton_teppunokyu_kaiten': {'*': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.06, kopuk=.74)},
 'ketsueki_henkan_no_jutsu': {'*': ejder(('FFE8E8', 'E0505A', 'B0202E', '7A0A18', '3A0008'), damar=.05, kopuk=.6), 'kure': ejder(('FFFFFF', 'D0EEFA', '90CCEC', '4C92C6', '1E4E84'), damar=.05, kopuk=.74),
                              'patla': ejder(('FFFFFF', 'D0EEFA', '90CCEC', '4C92C6', '1E4E84'), damar=.05, kopuk=.78)},
 'suiton_gosuikyaku_no_jutsu': {'*': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.05, kopuk=.74)},
 'mujin_meisai': {'*': cam(('FFFFFF', 'E2F6FE', 'B0E0F6', '74B4DC', '3A78A8'), leke=.15, kenar=.55, cizgi=.08, kopuk=.86, ort=.35)},
 'mizu_tatsumaki': {'*': burgu(('F4FAFC', '92C8E4', '5494C6', '286096', '10325E'), hiz=3.5), 'sek': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.05, kopuk=.76), 'yikil': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.05, kopuk=.78)},
 'dekisui_suiho_no_jutsu': {'*': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.05, kopuk=.74), 'kese': cam(('FFFFFF', 'D6F2FC', '9AD2EE', '5C9CCC', '22568C'), leke=.15, kenar=.5, cizgi=.06, kopuk=.8, ort=.45)},
 'suiton_suika_bakuso_no_jutsu': {'*': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.06, kopuk=.76), 'gol': ejder(('F4FAFC', '7CBAD8', '3E84B6', '1E5288', '0C2A52'), damar=.05, kopuk=.74)},
 'shabondama_no_ninjutsu': {'*': tadayoi(('FFFFFF', 'F0F6E8', 'D4E6C4', 'A6C490', '6E8A5A')), 'pat': tadayoi(('FFFFFF', 'F4FAEC', 'DCEAC8', 'B0CC98', '7C9468'), mod=1.)},
 'suiton_ameshiko': {'*': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.06, kopuk=.76), 'kopek': ejder(('F4FAFC', '8EBCD6', '4E86B4', '28588C', '102E58'), damar=.04, kopuk=.7)},
 'suiton_mizutoge_no_jutsu': {'*': ejder(('FFFFFF', 'D2F0FC', '92CCEC', '4E92C8', '1E4E86'), damar=.04, kopuk=.74)},
 'chigiri_kyushu_no_jutsu': {'*': ejder(('FFE8E8', 'E0505A', 'B0202E', '7A0A18', '3A0008'), damar=.05, kopuk=.6), 'sis': sis(('F6D0D0', 'D8848A', 'B4545E', '84303C', '4A1420'))},
 'suiton_homatsu_rappa': {'*': ejder(('FFFFFF', 'F6FAFC', 'DEEAF0', 'AEC4D2', '5E7486'), damar=.0, kopuk=.9), 'kabarcik': tadayoi(('FFFFFF', 'F4F8FA', 'DCE8EE', 'B4C8D4', '7A8C9C'))},
 'suiton_hato': {'*': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.06, kopuk=.76)},
 'komu_kekkaijutsu': {'*': sis(('FFFFFF', 'EEF2F4', 'D2DADF', 'AAB6BE', '74828E'))},
 'suiton_kokuu_no_jutsu': {'*': ejder(('8A9098', '3A4048', '1C2028', '0E1016', '000000'), damar=.0, kopuk=.92), 'bulut': sis(('9AA0A8', '5A6068', '383E46', '22262C', '0C0E12'))},
 'suiton_amefuribari': {'*': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.05, kopuk=.74), 'bulut': sis(('D8DEE4', '8E98A4', '626E7C', '3E4856', '1C2430')),
                        'igne': ejder(('FFFFFF', 'EAF4FA', 'B8D4E4', '7A9CB4', '2E4A62'), damar=.0, kopuk=.6)},
 'suiton_mizu_shibari': {'*': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.06, kopuk=.74)},
 'suiton_abare_kurage': {'*': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.05, kopuk=.74), 'kurage': cam(('FFFFFF', 'D6F2FC', '9AD2EE', '5C9CCC', '22568C'), leke=.15, kenar=.5, cizgi=.06, kopuk=.8, ort=.45)},
 'funato_suisairin': {'*': ejder(('FFFFFF', 'E2F4FC', 'B0DAF0', '6CA6D0', '2A5C90'), damar=.0, kopuk=.7)},
 'bashosen_mizu_no_maki': {'*': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.06, kopuk=.76), 'dalga': deniz(('F6FCFC', '5EA8B8', '2E7690', '1A4E6A', '0C2A42'), sik=36., akis=.04)},
 'hozuki_mizu_muchi': {'*': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.06, kopuk=.74), 'simsek': ejder(('FFFFFF', 'F4FAFF', 'C8E0FF', '7AA8F0', '2A4C9A'), damar=.0, kopuk=.9)},
 'hoshigaki_gyojin': {'*': ejder(('E8EEF4', '8C9EB8', '5C6E8A', '3A4860', '141C2C'), damar=.0, kopuk=.6), 'sarmal': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.06, kopuk=.74),
                      'cik': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.05, kopuk=.76)},
 'hoshigaki_bakusui_shoha': {'*': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.06, kopuk=.76), 'deniz': deniz(('F6FCFC', '5EA8B8', '2E7690', '1A4E6A', '0C2A42'), sik=36., akis=.04)},
 'terumi_suiton_suiryu': {'*': ejder(('F8FDFF', 'B4E2F6', '78C0E6', '3E88C2', '1C4A80'), damar=.1, kopuk=.74)},
 'suiton_suikyu': {'*': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.05, kopuk=.74), 'kask': cam(('FFFFFF', 'D6F2FC', '9AD2EE', '5C9CCC', '22568C'), leke=.15, kenar=.5, cizgi=.06, kopuk=.8, ort=.45)},
 'suiton_suiren': {'*': ejder(('FFFFFF', 'D8F2FC', '9ED2EE', '5C9ACC', '22508A'), damar=.04, kopuk=.72)},
 'suiton_gekiryudan': {'*': ejder(('FFFFFF', 'C8EAF8', '86C4E6', '468CC2', '1C4A80'), damar=.07, kopuk=.76), 'kaya': ejder(('C8B8A0', '8A7458', '5E4A36', '3C2E22', '1C140E'), damar=.0, kopuk=.5),
                       'yirt': ejder(('D8C8B0', '9A8468', '6E5A44', '4A3A2A', '241A12'), damar=.0, kopuk=.6)},
 'suien_suihonryu': {'*': ejder(('F4FFF8', 'A8F0C8', '4ED69A', '1C9E6C', '06503A'), damar=.06, kopuk=.76)},
 'suien_midori_uzu': {'*': ejder(('F4FFF8', 'A8F0C8', '4ED69A', '1C9E6C', '06503A'), damar=.06, kopuk=.74)},
 'suien_mikazuki_suijin': {'*': ejder(('FFFFFF', 'C4F8DC', '6EE2A8', '24A872', '08583E'), damar=.04, kopuk=.72)},
 'suien_wakimizu_hashira': {'*': ejder(('F4FFF8', 'A8F0C8', '4ED69A', '1C9E6C', '06503A'), damar=.06, kopuk=.76)},
 'suien_kiyome_no_ike': {'*': ejder(('F4FFF8', 'A8F0C8', '4ED69A', '1C9E6C', '06503A'), damar=.05, kopuk=.74), 'havuz': deniz(('F0FFF6', '6ED8A6', '2AA878', '127A56', '064030'), sik=30., akis=.03)},
 'suien_ryokuu': {'*': ejder(('F4FFF8', 'A8F0C8', '4ED69A', '1C9E6C', '06503A'), damar=.05, kopuk=.74), 'bulut': ejder(('DCF6E8', '7CCAA2', '3E9A74', '1C6A4E', '0A3626'), damar=.04, kopuk=.82)},
 'suien_ryuso': {'*': ejder(('F4FFF8', 'A8F0C8', '4ED69A', '1C9E6C', '06503A'), damar=.06, kopuk=.76)},
 'suien_shugo_izumi': {'*': ejder(('F4FFF8', 'A8F0C8', '4ED69A', '1C9E6C', '06503A'), damar=.05, kopuk=.74)},
 'suien_chakra_junkan': {'*': ejder(('FFFFFF', 'C4F8DC', '6EE2A8', '24A872', '08583E'), damar=.04, kopuk=.72)},
 'suien_eiyu_no_hana': {'*': ejder(('F4FFF8', 'A8F0C8', '4ED69A', '1C9E6C', '06503A'), damar=.06, kopuk=.76), 'cicek': ejder(('FFFFFF', 'D2FAE4', '7EE8B4', '2EB07C', '0A5C40'), damar=.08, kopuk=.7)},
 'seisui_ryujin_no_taki': {'*': ejder(('F4FFF8', 'A8F0C8', '4ED69A', '1C9E6C', '06503A'), damar=.07, kopuk=.76), 'ejderler': ejder(('F4FFF8', 'B8F4D2', '5EDCA2', '1E9E6C', '06503A'), damar=.1, kopuk=.74)},
 'fuuton_daitoppa': {'*': basinc(('E6EEF2', 'CCDCE6', 'AEC4D2', '86A0B2', '4E6476'), leke=.2, kontur=.22, bosluk=.04, kopuk=.8, sik=.3, hiz=8.), 'toz': kutle(('F2E4C8', 'D6BE96', 'AE9068', '7A6046', '3A2A1C'), leke=.35, kontur=.2, cizgi=.03, kopuk=.7, sik=.6, hiz=1.)},
 'suiton_isitma': {'ejder': ejder(('F4FFFC', 'BFEDE6', '96D6D0', '6CB4B4', '3E7E8A')), 'duvar': duvar(('F8FDFF', 'BDE6F4', '8CCAE6', '5E9EC6', '2E5E86')), 'cam': cam(('F4FBFF', '7CCBFF', '3E9CF0', '2466C8', '123A86')),
                   'derin': derin(('F2F7FA', '4C86B4', '2E6496', '1C4474', '0E2648')), 'serpinti': serpinti(('F6FBFF', 'C8DEEC', 'A4C2DA', '7E9EBC', '7896B2')),
                   'basinc': basinc(('FFFFFF', 'DDF4FF', 'A8D8F0', '6EA8CC', '34607E')), 'turkuaz': turkuaz(('F4FFFD', '8FF2E0', '5AD8CC', '2FA6A8', '1E6E78')), 'burgu': burgu(('F2FAFF', '9CCBEF', '5E9AD8', '2E64A8', '183C70')),
                   'kopek': kopek(('EAF8FA', '5FB4C4', '2E8496', '1A5868', '0C2C38')), 'deniz': deniz(('E8F4F4', '4E9CA8', '2E7488', '1A4E66', '0C2A40')),
                   'serit': serit(('F6FAFC', 'C6D6E0', 'A6BCCA', '8098AC', '50687E')), 'el': el(('EEF2EA', '6E9A88', '4E7A6A', '33584C', '1C342C')), 'kasirga': kasirga(('F4FAFF', 'B4CCE0', '8EAACC', '6A86AA', '3A5070')),
                   'fiskiye': fiskiye(('FFFFFF', 'EEF6FA', 'D2E4EE', 'A8C4D4', '6E8CA0')), 'inci': inci(('FFFFFF', '9AD8FF', '5EB4F0', '3484D0', '1C4C90')),
                   'girdap': girdap(('E8F2F6', '3C7A98', '23587A', '163E5C', '0A2034')), 'dolu': dolu(('FFFFFF', 'B6DCEC', '7CB6D4', '4C88B0', '22507A')), 'ip': ip(('FFFFFF', 'F0F6F8', 'D6E4EA', 'A6BAC4', '66808E')),
                   'selale': selale(('FFFFFF', 'F4F9FC', 'DCEBF4', 'A6CBE2', '6A98B8')), 'kutle': kutle(('F2FBFA', 'A8D8D6', '86C0C0', '5E9EA4', '2E6670')),
                   'sutun': sutun(('FFFFFF', 'DCEEF8', 'A8D0EA', '78A8CC', '3E6E96')), 'kure': kure(('FFFFFF', 'E6EAEC', 'C6CCD0', '9AA2A8', '5E6870')), 'kiyi': kiyi(('EEF8FC', 'A8D4E8', '5E8CB0', '2C4A70', '182A44')),
                   'yilan': yilan(('C8D4E6', '7286B2', '50669A', '3A4C7A', '222E52')), 'yildiz': yildiz(('FFFFFF', 'D8F6F8', 'A8E4EC', '78C4D4', '3E8C9E')),
                   'sel': sel(('F4F8FC', '4E7CB4', '2E5A94', '1E3E72', '0E1E40')), 'surup': surup(('FFF6E0', 'D8B888', 'C09A68', '8A6A44', '3E7280')), 'hapis': hapis(('FFFFFF', 'A8DAF4', '6EB8E8', '3A86D0', '1A4EA8')), 'kalkan': kalkan(('FFFFFF', 'D6E2EA', 'B8C8D4', '92A6B6', '5A6E80')),
                   'macun': macun(('FFFCEE', 'F2E6BC', 'DECA92', 'BA9C64', '6E5634')), 'kremsi': kremsi(('FFFFFF', 'E6E8E0', 'C6CAC0', '9CA098', '2C3030')), 'vizkoz': vizkoz(('FFFFFF', 'D6DEE6', 'B6C0CA', '8E9AA8', '4C5664')),
                   'kin': kin(('C8D0DA', '6E7A8C', '566274', '3E4858', '262E3A')), 'tasan': tasan(('FFFFFF', '9CCCD8', '6AA8BC', '4A889E', '2A5A70')), 'igne': igne(('FFFFFF', 'E2F4FA', 'B4DCEE', '78B4D4', '2E6A90')),
                   'sabun': sabun(('FFFFFF', 'E6F0F4', 'C8D8E0', 'A0B4C0', '7C7CA8')), 'dikenli': dikenli(('FFFBEA', 'EADFC0', 'D4C29A', 'B49C74', '7A6448')), 'fiskin': fiskin(('FFFFFF', 'E8F0F4', 'C4D2DC', '9AACBC', '5A6E84')),
                   'tel': tel(('F0F8FF', 'B8D4FF', '6E9EEC', '3E6CC8', '1E3C88')), 'parilti': parilti(('F4F8F6', 'C6D6D0', 'A0B4AE', '7A9090', '4A6060')), 'perde': perde(('FFFFFF', 'DDE6E8', 'BCC8CC', '98A6AC', '6A7880')),
                   'hortum': hortum(('E8FFF4', '9FE0C4', '6CC4A4', '3E9A80', '1E5A4A')), 'cise': cise(('FFFFFF', 'C8CED6', 'A8B0BA', '828C98', '4E5662')), 'algi': algi(('FFFFFF', 'D8EEF4', 'A8D4E4', '6AAACC', '3E7A9A')), 'asit': asit(('FFFFFF', 'E4E8EE', 'C4CCD6', 'A0A8B8', '4C5060')),
                   'ayna': ayna(('FFFFFF', 'C6EEF2', '8ED0DA', '3A6E78', '1E3E46')), 'kiragi': kiragi(('FFFFFF', 'E4EEF4', 'C2D2DE', '94A8BC', '5C708A')), 'kamakiri': kamakiri(('FFFFFF', 'D4EEF6', 'A8D8EC', '78B4D4', '4A7C9C')), 'hiromori': hiromori(('FFFFFF', 'E8F2F4', 'B8D8E4', '88B4C8', '6A8898')), 'tadayoi': tadayoi(('FFFFFF', 'E6F0F2', 'C0D8E0', '90B4C4', '707C8C'))},
}


def uygula():
    v = json.load(open(VERI, encoding='utf8')); on = {}
    for kid, P in M.items():
        if kid not in v: continue
        for ad, d in v[kid].items():
            o = P.get(ad) or P.get('*')
            if not o or ad == 'kor': continue
            for k, x in dict(o).items(): d[k] = [round(float(q), 4) for q in x] if isinstance(x, tuple) else (on.setdefault(anime('-' if kid in RENKLI else d.get('madde', ''), k, x), ters(anime('-' if kid in RENKLI else d.get('madde', ''), k, x))) if k.startswith('c_') else x)
    json.dump(v, open(VERI, 'w', encoding='utf8'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    uygula()
