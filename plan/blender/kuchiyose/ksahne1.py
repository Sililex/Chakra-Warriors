"""Kuchiyose A grubu önizleme (özgün efektler). python ksahne1.py [id]"""
import sys, os, json, numpy as np
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, '..', 'katon'))
import onizle as O
K = O.K; CIK = os.path.join(K, 'Ekran görüntüleri', '2026-12-20_kuchiyose')
VERI = json.load(open(os.path.join(K, 'godot/data/kuchiyose_madde.json'), encoding='utf8'))


def ciz(kid, ad, sahne, anlar, hedef=None, notlar=()):
    from PIL import Image, ImageDraw, ImageFont
    O._C = O._C or O.Cizer(); c = O._C
    c.npz = getattr(c, 'npz', {}); c.npz[kid] = np.load(os.path.join(K, '_tmp/kuchiyose/npz', kid + '.npz'))
    F = lambda n: ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', n); W, H = O.W, O.H
    g = [(c.kare(kid, VERI[kid], sahne, t, km, hedef), 'BLENDER  %.2f sn' % t) for t, km in anlar]; U = 66 + 30 * len(notlar)
    P = Image.new('RGB', (W * 3, U + (len(g) + 2) // 3 * H), (24, 20, 18)); d = ImageDraw.Draw(P)
    d.text((16, 10), ad + '  -  ÖZGÜN TASARIM, BLENDER, oyunda denenmedi', font=F(32), fill=(255, 190, 90))
    for i, n in enumerate(notlar): d.text((18, 58 + 30 * i), n, font=F(21), fill=(235, 225, 210))
    for i, (m, e) in enumerate(g): P.paste(m, (i % 3 * W, U + i // 3 * H)); d.text((i % 3 * W + 8, U + i // 3 * H + 2), e, font=F(20), fill=(255, 230, 170))
    os.makedirs(CIK, exist_ok=True); P.save(os.path.join(CIK, 'b_%s.png' % kid)); P.thumbnail((1600, 1600)); P.save(os.path.join(K, '_tmp/kuchiyose/%s.png' % kid))


def s_yatai():
    g = np.random.default_rng(3); T = [(a, g.uniform(4, 8), g.uniform(6, 11), i % 7, g.uniform(.8, 1.9)) for i, a in enumerate(np.linspace(0, 6.28, 26, False) + g.uniform(-.1, .1, 26))]
    def sahne(t):
        L = [('toz', t, (0, 0, -14), 1, 0, dict(isik=0))]
        for a, v, vy, i, b in T:
            y = vy * t - 9.8 * t * t
            if y > -.1: r = 4.5 + v * t; L.append(('#topak_%02d' % i, t, (np.cos(a) * r, max(y, .1), -14 + np.sin(a) * r), b, 0, dict(renk=(.30, .25, .18), isik=0)))
        return L
    a = ((3, 5.5, 13), (0, 1.5, -14)); u = ((0, 26, 4), (0, 0, -14))
    ciz('yatai', 'Yatai Kuzushi: iniş', sahne, [(.12, a), (.35, a), (.65, a), (1.0, a), (.45, u), (1.0, u)], notlar=['Toz ayrı kollar hâlinde dışa yürür; topaklar oyunda bastığı zeminin rengini alır.'])


def s_kirikiri():
    sahne = lambda t: [('kesik', t, (0, 0, 0), 1, 0, dict(isik=0))]
    a = ((5.5, 3.2, 5), (0, 1.8, -9)); y = ((16, 5, -12), (0, 2, -12))
    ciz('kirikiri', 'Kirikiri Mai: rüzgâr kesikleri', sahne, [(.2, a), (.4, a), (.6, a), (.3, y), (.5, y), (.7, y)], hedef=(0, 0, -14), notlar=['Yere iz ve kaya dökülmez; kesikler yerden en az yarım metre yüksekte.'])


if __name__ == '__main__':
    for k, f in list(globals().items()):
        if k.startswith('s_') and (len(sys.argv) < 2 or k[2:] in sys.argv[1:]): f()
