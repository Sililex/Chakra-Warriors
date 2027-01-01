"""ARAZI RENGI (2026-12-20): her ulkenin kendi zemin rengi. Eski haritanin gol / deniz / kanal renkleri karada kalmisti (turkuaz ot).
Ham kopya _tmp/yol_ham/albedo.png; Konoha, Suna, Sonun Vadisi, Olum Ormani ve deniz rengi korunur. Kosu: python plan/renk.py"""
import json, os, shutil
import numpy as np, scipy.ndimage as nd
from PIL import Image
W = 'D:/Naruto 3D Game/godot/data/world/'; HAM = 'D:/Naruto 3D Game/_tmp/yol_ham/albedo.png'
if not os.path.exists(HAM): shutil.copy2(W + 'albedo.png', HAM)
A = np.asarray(Image.open(HAM).convert('RGB')).astype(np.float32); w = json.load(open(W + 'world.json', encoding='utf8')); q = w['world']; RS = q['res']
H = np.fromfile(W + 'height.bin', '<f4').reshape(q['h'], q['w']); B = np.asarray(Image.open(W + 'biome.png').convert('RGBA'))[..., 0]
# ulke: (cukur / nemli, duz, tepe / kuru) sRGB
P = dict(fire=((62, 122, 48), (84, 142, 58), (108, 146, 62)), rivers=((86, 132, 58), (112, 146, 64), (136, 152, 74)), wind=((214, 178, 118), (230, 196, 134), (222, 170, 108)),
         rain=((58, 88, 62), (78, 106, 70), (104, 116, 82)), grass=((78, 144, 52), (108, 168, 62), (138, 176, 72)), stone=((132, 132, 88), (156, 146, 102), (166, 142, 102)),
         earth=((138, 122, 88), (162, 140, 102), (168, 134, 98)), waterfall=((64, 126, 56), (92, 146, 62), (114, 146, 66)), sound=((92, 140, 60), (120, 154, 70), (138, 154, 80)),
         hotwater=((92, 144, 62), (104, 152, 68), (114, 148, 72)), frost=((206, 218, 226), (228, 234, 238), (238, 242, 245)), lightning=((108, 124, 92), (130, 136, 104), (148, 146, 120)),
         iron=((214, 222, 230), (236, 240, 244), (246, 248, 250)), north=((128, 126, 112), (148, 144, 128), (180, 180, 174)), water=((60, 104, 62), (84, 128, 72), (112, 138, 86)),
         waves=((80, 138, 62), (102, 154, 68), (114, 152, 74)), whirlpool=((72, 136, 64), (104, 160, 74), (142, 164, 84)))
n, m = H.shape; r, c = np.mgrid[0:n, 0:m]; X = q['x0'] + (c + .5) * RS; Y = q['y1'] - (r + .5) * RS; rg = np.random.default_rng(11)
def gur(s): z = nd.zoom(rg.random((n // s + 3, m // s + 3)), s, order=3)[:n, :m]; return ((z - z.mean()) / z.std()).astype(np.float32)
kx = gur(40) * 260; ky = gur(40) * 260   # ulke siniri cetvel gibi degil
D = np.stack([np.hypot(X + kx - k['x'], Y + ky - k['y']) / k['r'] for k in w['countries']]).astype(np.float32); G = np.exp(-(D - D.min(0)) * 22.); G /= G.sum(0)
ton = np.clip(.5 + gur(24) * .2 + gur(7) * .12 + (nd.gaussian_filter(H, 2) - nd.gaussian_filter(H, 24)) / 70., 0, 1)[..., None]; C = np.zeros((n, m, 3), np.float32)
for k, g in zip(w['countries'], G):
    a, b, d = (np.array(t, np.float32) for t in P[k['id']]); C += g[..., None] * np.where(ton < .5, a + (b - a) * ton * 2, b + (d - b) * (ton * 2 - 1))
kar = nd.gaussian_filter(((B == 8) & (np.hypot(X + 500, Y + 750) > 4500)).astype(np.float32), 1.5)[..., None]; C = C * (1 - kar) + np.array((236, 240, 244), np.float32) * kar
# Samuray Koprusu bogazi (plan/parseller/p05): ulkenin kiyisi, kar yok; sari toprak + yesil (animedeki gibi)
sam = np.clip((430 - np.hypot(X - 10771, Y - 26605) + gur(6) * 22) / 110, 0, 1)[..., None]; C = C * (1 - sam) + np.where(ton < .55, np.array((112, 146, 70), np.float32), np.array((176, 148, 94), np.float32)) * sam
# Bes Muhur kanyonu (plan/parseller/p06, Akatsuki siginagi): Nehir Ulkesi'nin cimenli kayaligi, col kumu degil
bm = np.clip((900 - np.hypot(X + 11246, Y + 13781) + gur(6) * 40) / 260, 0, 1)[..., None]; C = C * (1 - bm) + np.where(ton < .5, np.array((98, 134, 62), np.float32), np.array((148, 138, 96), np.float32)) * bm; sam = np.maximum(sam, bm)
oo = np.clip((520 - np.hypot(X + 2000, Y + 12750) + gur(6) * 40) / 140, 0, 1)[..., None]; C = C*(1-oo) + np.where(ton < .5, (138, 128, 78), (166, 150, 96))*oo   # Olu Agac Ormani: kuru sari ot (kaynak)
my = np.clip((480 - np.hypot(X - 6300, Y + 5300) + gur(6) * 40) / 140, 0, 1)[..., None]; C = C*(1-my) + np.where(ton < .5, (78, 138, 50), (104, 162, 60))*my   # Myoboku: parlak yosun yesili
am = np.clip((1 - np.abs(np.arctan2(Y + 9250, X - 2500) - 2.6) / .45) * np.clip((np.hypot(X - 2500, Y + 9250) - 150) / 40, 0, 1) * np.clip((400 - np.hypot(X - 2500, Y + 9250) + gur(6) * 30) / 60, 0, 1), 0, 1)[..., None]; C = C*(1-am*.85) + np.array((44, 40, 36))*am*.85   # Uchiha siginagi: Amaterasu'nun yaktigi kara serit
V = {v['id']: v for v in w['villages']}; kor = np.zeros((n, m), np.float32)
for x, y, R in ((V['konoha']['x'], -280., 1500), (V['suna']['x'], V['suna']['y'], 1300)): kor = np.maximum(kor, np.clip((R + 350 - np.hypot(X - x, Y - y)) / 350, 0, 1))
mavi = (A[..., 2] > A[..., 1] * .98) & (B != 8) & (H > 1.); kor = np.where(mavi, 0, kor)
kum = (np.clip((4. - H) / 2, 0, 1) * np.clip((3.2 - nd.distance_transform_edt(H > .3)) / 2, 0, 1))[..., None]; kum = kum * (1 - bm); C = C * (1 - kum * .8) + np.array((214, 196, 146), np.float32) * kum * .8; kor = kor[..., None]
d_ = np.clip(-H, 0, 60)[..., None] / 60; C = np.where((H < .3)[..., None], np.array((58, 132, 176), np.float32) * (1 - d_ ** .5) + np.array((30, 92, 158), np.float32) * d_ ** .5, C); kor = np.where((H < .3)[..., None], 0, kor)
Image.fromarray((A * kor + C * (1 - kor)).clip(0, 255).astype('uint8')).save(W + 'albedo.png'); Image.open(W + 'albedo.png').resize((1200, 1000)).save('D:/Naruto 3D Game/_tmp/sehir/renk.png'); 
Bt = np.asarray(Image.open(W + 'biome.png').convert('RGBA')).copy(); iN = [k['id'] for k in w['countries']].index('rivers'); Bt[..., 0] = np.where((D.argmin(0) == iN) & (Bt[..., 0] == 5), 7, Bt[..., 0]); None   # biyom artik dunya.py'den; print('RENK_OK')   # Nehirler ulkesi cayirlik (ot tutar)
Image.fromarray(np.where(sam[..., 0] > .5, [k['id'] for k in w['countries']].index('rivers'), D.argmin(0)).astype('uint8')).save(W + 'ulke.png')   # zemin dokusu takimi bu haritadan secilir (terrain.gdshader ulke_map)
Bs = np.asarray(Image.open(W + 'biome.png').convert('RGBA')).copy(); ic_ = (sam[..., 0] > .5) & (Bs[..., 0] == 8); Bs[ic_, 0] = 7; Bs[bm[..., 0] > .5, 0] = 7; Image.fromarray(Bs, 'RGBA').save(W + 'biome.png')   # bogazda kar biyomu yok
