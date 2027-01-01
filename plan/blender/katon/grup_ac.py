"""Bir grubun bütün önizleme sayfalarını tek resimde toplar ve ekranda açar: python grup_ac.py <çıktı adı> <id...>"""
import sys, os, subprocess
from PIL import Image
K = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); C = os.path.join(K, 'Ekran görüntüleri', '2026-12-20_katon')
ims = [Image.open(os.path.join(C, 'b_%s.png' % n)) for n in sys.argv[2:]]; ims = [m.resize((1600, m.height * 1600 // m.width), Image.LANCZOS) for m in ims]
s = 2 if len(ims) > 2 else 1; kol = [[], []][:s]; y = [0] * s
for m in ims: i = y.index(min(y)); kol[i].append((y[i], m)); y[i] += m.height
W = Image.new('RGB', (1600 * s, max(y)), (24, 20, 18))
for i, k in enumerate(kol):
    for h, m in k: W.paste(m, (1600 * i, h))
p = os.path.join(C, sys.argv[1] + '.png'); W.save(p); subprocess.run([sys.executable, os.path.join(K, 'tools', 'goster.py'), p], stdout=subprocess.DEVNULL)
k = W.copy(); k.thumbnail((1600, 1600)); k.save(os.path.join(K, '_tmp', 'katon', 'grup.png'))
