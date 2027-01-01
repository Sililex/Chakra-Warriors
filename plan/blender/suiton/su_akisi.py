"""Suiton üretim hattı: Katon'un gövde aracı (plan/blender/katon/alev_akisi.py: parçacık -> kare kare kapalı yüzey) aynen kullanılır,
çıkış yeri ve madde dosyası Suiton'un kendisi. Burada yalnız araç; her tekniğin biçimi, akışı ve ritmi kendi grup betiğinde.
Köşe rengi r (damga 'isi') suda KÖPÜK demektir: 0 berrak su, 1+ beyaz köpük."""
import sys, os, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'katon'))
import numpy as np
import alev_akisi as A
from alev_akisi import yol_damga, egri, ss, GA, gurultu, curl, izle, cizgi
A.CIK = os.path.join(A.KOK, 'godot', 'assets', 'fx_bl', 'suiton')
A.VERI = os.path.join(A.KOK, 'godot', 'data', 'suiton_madde.json')
A.ONZ = os.path.join(A.KOK, '_tmp', 'suiton', 'npz')
TP = 2 * np.pi
SU_MADDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'madde.py')


class Teknik(A.Teknik):
    def bitir(s):
        _r = subprocess.run
        subprocess.run = lambda *a, **k: None          # Katon'un madde betiği koşmasın: suyun maddesi aşağıda
        try: A.Teknik.bitir(s)
        finally: subprocess.run = _r
        _r(['python', SU_MADDE], capture_output=True)

    def damla(s, en=.16, kiv=.0, n=5, uc=.55):
        """tekniğin kendi savrulan damlası (Katon'daki kor yerine): kalın gövdeli, ucu incelen su tanesi"""
        s.kor(en, kiv, n, uc)

    ISLAK = .42   # ıslak toprak yalnız koyulaşır: yanık gibi kapkara iz değil (kullanıcı 2026-12-21 çekimi: kara şeritler)

    def iz(s, yan, n=320, ton=(.030, .045, .060), ad='iz'):
        """yerde kalan ıslaklık: kızgınlık yok (kor deseni boş); örtücülük ISLAK katı (zemin kendi rengini korur, koyulaşır)"""
        A.Teknik.iz(s, lambda *q: yan(*q) * Teknik.ISLAK, None, n, ton, ad)


def calistir(g):
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for ad, fn in [(k, v) for k, v in g.items() if k.startswith('j_')]:
        if not a or ad[2:] in a: fn()


def dalga_kesit(n=24, kivrim=1.0):
    """öne devrilen dalga kesiti (y ileri, z yukarı), birim yükseklik: arkadan yükselir, tepede öne kıvrılır"""
    u = np.linspace(0, 1, n)
    y = -.9 + 1.35 * u + .55 * kivrim * np.sin(np.pi * np.clip((u - .55) / .45, 0, 1)) ** 1.2
    z = np.sin(np.pi * np.clip(u / .8, 0, 1) * .5) ** .8 - .55 * kivrim * np.clip((u - .78) / .22, 0, 1) ** 1.6
    return np.stack([y, z], 1)


def isitma(maddeler):
    """gölgelendirici ısıtması için her su boyasından küçük birer parça: godot/assets/fx_bl/suiton/suiton_isitma.glb (menüde derlenir)"""
    T = Teknik('suiton_isitma')
    for i, m in enumerate(maddeler):
        T.parca(m, 2, .5, ((-.6, -.6, -.6), (.6, .6, .6)), .08, .05, lambda al, t: al.damga(np.array([0., 0, 0]), .35, .5, .5, (0, 0, 0)), dongu=True, adapt=.5, pay=.1,
                boya=dict(akis=0, eksen=(0, 1, 0), sik=(1, 1, 1, 0), yat=(0, 0, 0, 0), dil_boy=.02, katman=0))
    T.damla()
    T.bitir()
