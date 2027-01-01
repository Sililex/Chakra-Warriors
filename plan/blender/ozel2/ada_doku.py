"""Kaplumbaga Ada doku dizisi: 0 cimen, 1 kabuk (boynuzsu kaya), 2 deri (pullu, 6 m doser), 3 yosun -> godot/assets/world_bl/ozel2/ada_dizi.png"""
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy import ndimage as nd
K = 'D:/Naruto 3D Game/godot/assets/world_bl/'; N = 1024; oku = lambda p: np.asarray(Image.open(K + p).convert('RGB').resize((N, N), Image.LANCZOS), float)
R = np.random.default_rng(12); P = []; n = 7   # deri: dongulu duzensiz iri pullar; R = pul maskesi (0 acik derz, 1 pul), G = ton
for i in range(n):
    for j in range(n): P.append(((i + .5 + .7 * (R.random() - .5)) / n, (j + .5 + .7 * (R.random() - .5)) / n))
P = np.array(P); T = np.vstack([P + (a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]); y, x = np.mgrid[0:N, 0:N] / N
wx = x + .006 * np.sin(2 * np.pi * (3 * y + x)) + .004 * np.sin(2 * np.pi * 7 * y); wy = y + .006 * np.sin(2 * np.pi * (3 * x - y)) + .004 * np.sin(2 * np.pi * 8 * x)
d, no = cKDTree(T).query(np.stack([wx, wy], -1).reshape(-1, 2), k=2); e = ((d[:, 1] - d[:, 0]) * n).reshape(N, N); no = (no[:, 0] % len(P)).reshape(N, N); ton = R.random(len(P))[no]
gur = nd.gaussian_filter(R.random((N, N)), 3, mode='wrap'); gur = (gur - gur.mean()) / gur.std()
mas = np.clip((e - .13) / .035, 0, 1) * 255; v = np.where(e < .13, 190, np.where(e < .24, 158, 196 + 26 * ton)) + 5 * gur; v += 20 * np.clip((nd.shift(e, (7, 5), mode='wrap', order=1) - e) * 3, -1, 1) * (e > .13); mas, v = [nd.gaussian_filter(q, 1., mode='wrap') for q in (mas, v)]
deri = np.stack([mas, v, v], -1)
def bulut(o, s): q = nd.gaussian_filter(R.random((N, N)), s, mode='wrap'); return (q - q.mean()) / q.std() * o
# kabuk: boynuzsu kaya; genis ton lekeleri iki keskin kademede, aralarinda ince asinma izleri ve gozenek. Izgara / derz yok, dongulu.
q = bulut(1., 46) + bulut(.45, 15); kt = .5 * (1 / (1 + np.exp(-(q - .35) * 14)) + 1 / (1 + np.exp(-(q + .55) * 14))); iz = nd.gaussian_filter(R.random((N, N)), (1.2, 17), mode='wrap'); iz = (iz - iz.mean()) / iz.std(); gz = bulut(1., 2.2)
t = 146 + 27 * kt + bulut(5., 90) + 5 * np.clip(iz, -1.6, 1.6) - 16 * (gz > 1.9) + 9 * (gz < -2.) ; kabuk = np.stack([t * 1.03, t * .985, t * .86], -1)
D = np.vstack([oku('_doku/o_uc_cimen.png'), kabuk, deri, oku('_doku/o_cw_moss.png')]); Image.fromarray(np.clip(D, 0, 255).astype('u1')).save(K + 'ozel2/ada_dizi.png'); print(D.shape, deri.mean((0, 1)))
s = open(K + 'ozel2/oz_dizi.png.import', encoding='utf8').read(); import re
s = re.sub(r'\nuid=.*', '', s).replace('oz_dizi.png', 'ada_dizi.png'); s = re.sub(r'-[0-9a-f]{32}\.', '-' + __import__('hashlib').md5(b'res://assets/world_bl/ozel2/ada_dizi.png').hexdigest() + '.', s); open(K + 'ozel2/ada_dizi.png.import', 'w', encoding='utf8', newline='\n').write(s)
