"""Suiton önizlemesi: Katon'un önizleme aracı (plan/blender/katon/onizle.py, oyunun gölgelendiricisini aynen GLSL'de çalıştırır)
Suiton'un kendi gölgelendiricileri, modelleri ve verisiyle. sayfa(...) Katon'unkiyle aynı biçimde sayfa yazar."""
import os, sys, json, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'katon'))
import onizle as O
import numpy as np
from PIL import Image, ImageDraw, ImageFont
K = O.K
SUD = os.path.join(K, 'godot/shaders/suiton')
_glsl = O.glsl


def glsl(yol):
    v, f, rm = _glsl(yol)
    for a in ('global uniform', ):
        v = v.replace(a, 'uniform'); f = f.replace(a, 'uniform')
    f = f.replace('CAMERA_POSITION_WORLD', 'goz').replace('FRAGCOORD', 'gl_FragCoord')
    return v, f, rm


class Cizer(O.Cizer):
    def prog(s, madde):
        if madde not in s.prg:
            y = os.path.join(SUD, 'suiton_%s.gdshader' % madde)
            if not os.path.exists(y): return O.Cizer.prog(s, madde)
            v, f, rm = glsl(y); s.prg[madde] = (s.c.program(vertex_shader=v, fragment_shader=f), rm)
        return s.prg[madde]

    def al(s, kid, ad, madde):
        if not hasattr(s, 'npz'): s.npz = {}
        if kid not in s.npz:
            p = os.path.join(K, '_tmp/suiton/npz', kid + '.npz')
            if os.path.exists(p): s.npz[kid] = np.load(p)
        return O.Cizer.al(s, kid, ad, madde)


_C = None
def sayfa(kid, ad, sahne, anlar, kam, cikti, hedef=None, notlar=(), sutun=3, kaynak=None, baslik='BLENDER, oyunda denenmedi'):
    global _C; _C = _C or Cizer(); veri = json.load(open(os.path.join(K, 'godot/data/suiton_madde.json'), encoding='utf8'))[kid]
    W, H = O.W, O.H
    F = lambda n: ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', n); g = []
    if kaynak:
        m = Image.open(os.path.join(K, kaynak)).convert('RGB'); k = min(W / m.width, H / m.height); m = m.resize((int(m.width * k), int(m.height * k)), Image.LANCZOS); b = Image.new('RGB', (W, H)); b.paste(m, ((W - m.width) // 2, (H - m.height) // 2)); g.append((b, 'KAYNAK (anime)'))
    for a in anlar:
        t, km = a if isinstance(a, tuple) else (a, kam); g.append((_C.kare(kid, veri, sahne, t, km, hedef), 'BLENDER  %.2f sn' % t))
    r = (len(g) + sutun - 1) // sutun; B = 66 + 30 * len(notlar); P = Image.new('RGB', (W * sutun, B + r * H), (18, 22, 28)); d = ImageDraw.Draw(P)
    d.text((16, 10), '%s  -  %s' % (ad, baslik), font=F(34), fill=(120, 200, 255))
    for i, n in enumerate(notlar): d.text((18, 58 + 30 * i), n, font=F(21), fill=(225, 232, 240))
    for i, (m, e) in enumerate(g):
        x, y = i % sutun * W, B + i // sutun * H; P.paste(m, (x, y)); d.rectangle((x, y, x + 14 + F(20).getlength(e), y + 30), fill=(18, 22, 28)); d.text((x + 7, y + 1), e, font=F(20), fill=(180, 225, 255))
    os.makedirs(os.path.dirname(cikti), exist_ok=True); P.save(cikti); k = P.copy(); k.thumbnail((1600, 1600)); k.save(os.path.join(K, '_tmp/suiton/son.png')); return cikti


def calistir(g, CIK):
    for k, f in list(g.items()):
        if k.startswith('s_') and (len(sys.argv) < 2 or k[2:] in sys.argv[1:]):
            d = f(); p = sayfa(k[2:], d['ad'], d['sahne'], d['anlar'], None, os.path.join(CIK, 'b_%s.png' % k[2:]), d.get('hedef'), d.get('notlar', ()), kaynak=d.get('kaynak')); print(p.encode('ascii', 'ignore').decode())
