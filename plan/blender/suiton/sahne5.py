"""Suiton grup 5 önizleme sahneleri: python sahne5.py [id...]  (Godot ekseni: y yukarı, -z ileri)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import onizle_su as O
import importlib.util as _iu
_sp = _iu.spec_from_file_location('su_sahne1', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sahne1.py')); _s1 = _iu.module_from_spec(_sp); _sp.loader.exec_module(_s1)
bakis, CIK = _s1.bakis, _s1.CIK


def s_suiton_suichu():
    M = (0, 0, -9)
    def sahne(t):
        L = [('kabar', t, M, 1, 0, dict(isik=0))] if t < .3 else []
        if .3 <= t < 1.7: L.append(('sutun', t - .3, M, 1, 0, dict(isik=0)))
        if .3 <= t < 1.5: L.append(('etek', (t - .3) % .4, M, 1, 0, dict(isik=0)))
        return L
    y = ((15, 5, 2), (0, 4.5, -9)); u = ((-5, 2, 4), (0, 4, -9))
    return dict(ad='Suiton: Suichū', sahne=sahne, anlar=[(.2, y), (.45, y), (.8, u), (1.1, y), (1.5, y)], kaynak='_tmp/suiton/kaynak/suiton_suichu.jpg', hedef=M,
                notlar=['Hedefin altından dimdik, dikine çizgili beyaz-mavi su sütunu; dibinde sıçrayan beyaz taç.'])


def s_suiton_daikaisuidan():
    def sahne(t):
        if t < .4: return [('topla', t, (0, 1.6, -1.8), 1, 0, dict(isik=0))]
        if t < 1.3: return [('kure', (t - .4) % .5, (0, 1.6, -1.8 - 18 * (t - .4)), 1, 0, dict(isik=0))]
        return [('patla', t - 1.3, (0, 0, -18), 1, 0, dict(isik=0))]
    y = ((18, 5, -4), (0, 1.5, -9)); a = ((3, 3, 6), (0, 1.6, -6)); p = ((14, 7, -4), (0, 1, -18))
    return dict(ad='Suiton: Daikaisuidan', sahne=sahne, anlar=[(.3, a), (.6, y), (1.0, y), (1.45, p), (1.8, p)], kaynak='_tmp/suiton/kaynak/suiton_daikaisuidan.jpg', hedef=(0, 0, -18),
                notlar=['Ağızda toplanan su gri-beyaz dev küreye döner, ardında beyaz iz; çarpınca ışınsal sivri dillerle yayılır.'])


def s_suiton_haran_bansho():
    def sahne(t):
        L = [('havuz', t % 1.0, (0, 0, 0), 1, 0, dict(isik=0))]
        for k in range(4):
            q = t - .2 - .3 * k
            if 0 <= q < .75: L.append(('halka', q, (0, 0, 0), 1, 0, dict(R=bakis((np.sin(k * 2.1), 0, -np.cos(k * 2.1))), isik=0)))
        return L
    y = ((14, 6, 12), (0, 1, 0)); u = ((0, 22, 8), (0, 0, -1)); d = ((4, 2.2, 7), (0, 1, -3))
    return dict(ad='Suiton: Haran Banshō', sahne=sahne, anlar=[(.3, d), (.5, y), (.8, y), (1.1, u), (1.5, y)], kaynak='_tmp/suiton/kaynak/suiton_haran_bansho.jpg', hedef=(0, 0, -8),
                notlar=['Yapanın altında koyu gölet; dört bir yana halka olup yayılan, tepesi sivri kırılan dalgalar üst üste biner.'])


def s_suiton_ja_no_kuchi():
    M = (0, 0, -10)
    def sahne(t):
        if t < .7: return [('yut', t, M, 1, 0, dict(isik=0))]
        if t < 3.2: return [('tepe', (t - .7) % .8, M, 1, 0, dict(isik=0))]
        return [('yikil', t - 3.2, M, 1, 0, dict(isik=0))]
    y = ((12, 3, -4), (0, 2, -10)); o = ((3, 3, 3), (0, 2, -10))
    return dict(ad='Suiton: Ja no Kuchi', sahne=sahne, anlar=[(.15, o), (.3, y), (.5, y), (1.5, y), (3.4, y)], kaynak='_tmp/suiton/kaynak/suiton_ja_no_kuchi.jpg', hedef=M,
                notlar=['Koyu kurşuni su hedefin çevresinden yükselir, tepesi çene gibi içe kıvrılır, kubbe olup hedefi hapseder; sonra yıkılır.'])


def s_mizudeppo_nicho():
    def sahne(t):
        L = []
        for k in range(4):
            q = t - .11 * k
            if 0 <= q < .15: L.append(('namlu', q, ((.35 if k % 2 == 0 else -.35), 1.3, -.5), 1, 0, dict(isik=0)))
            if 0 <= q < .2: L.append(('mermi', q % .15, ((.35 if k % 2 == 0 else -.35) * (1 - q * 4), 1.3, -.5 - 46 * q), 1, 0, dict(isik=0)))
            if .2 <= q < .6: L.append(('yildiz', q - .2, (.3 * (k % 2 - .5), 1.3, -9.5), 1, 0, dict(isik=0)))
        return L
    y = ((6, 2.2, -4), (0, 1.3, -6)); a = ((1.5, 1.8, 2.5), (0, 1.3, -4)); h = ((2.5, 2, -15), (0, 1.3, -9.5))
    return dict(ad='Mizudeppō Nichō', sahne=sahne, anlar=[(.05, a), (.12, y), (.3, h), (.45, h), (.6, y)], kaynak='_tmp/suiton/kaynak/mizudeppo_nicho.jpg', hedef=(0, 0, -10),
                notlar=['İki işaret parmağından art arda soluk camgöbeği su kurşunu; isabette atana bakan dikenli düz su yıldızı.'])


if __name__ == '__main__': O.calistir(globals(), CIK)
