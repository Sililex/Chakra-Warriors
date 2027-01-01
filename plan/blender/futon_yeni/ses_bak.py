"""python ses_bak.py <id> : karışımın dalga + tayf görüntüsü (yalnız denetim)"""
import sys, numpy as np, soundfile as sf; from scipy.signal import stft; from PIL import Image, ImageDraw
D = 'D:/Naruto 3D Game/_tmp/futon_yeni/ses/'; k = sys.argv[1]; A = sys.argv[2].split(',') if len(sys.argv) > 2 else ['karisim', 'topla', 'birakis', 'yol', 'carpma', 'yarilma']; s = Image.new('RGB', (1500, 230 * len(A))); d = ImageDraw.Draw(s)
for n, a in enumerate(A):
    x, sr = sf.read(D + f'{k}_{a}.ogg'); f, t, Z = stft(x, sr, nperseg=1024, noverlap=896); L = 20 * np.log10(np.abs(Z) + 1e-7); L -= L.max(); F = np.geomspace(40, 16000, 150); I = np.stack([np.interp(F, f, L[:, j]) for j in range(L.shape[1])], 1)[::-1]; I = np.uint8(np.clip((I + 70) / 70, 0, 1) * 255); w = int(len(x) / sr * 580); s.paste(Image.fromarray(I).resize((w, 150)), (0, n * 230))
    for c in range(w): q = x[int(c / w * len(x)):int((c + 1) / w * len(x)) + 1]; d.line((c, n * 230 + 190 - q.max() * 36, c, n * 230 + 190 - q.min() * 36), fill=(120, 200, 255))
    d.text((5, n * 230 + 4), a, fill=(255, 255, 0))
s.save(D + '../_ses_' + k + '.jpg')
