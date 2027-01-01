"""Sakeme Giri sesi: tümü burada üretilir (numpy; kayıt / hazır ses / insan sesi yok, lisans derdi yok). python ses_sakeme.py -> godot/assets/sfx/sakeme_{yirt,kesik}_v0..2.ogg
Zaman 0 = bırakış. yirt: kalkış yerinde (yırtık açılır 0-.035, SUS, .112 ŞAK kapanır, taşlar). kesik: varış yerinde (.045 varış, SUS, .08 kesik, .09 yer yarılır, kırıntı)."""
import os, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt
SR = 48000; K = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); TMP = K + '/_tmp/efsane_yeni'; CIK = TMP + '/godot/assets/sfx'
def bant(x, a, b, n=2): return sosfilt(butter(n, [a, min(b, 23000)], 'bandpass', fs=SR, output='sos'), x)
def zarf(n, atak, son, us=1.): t = np.arange(n) / SR; return np.minimum(1, t / max(atak, 1e-5)) * np.exp(-np.maximum(0, t - atak) / son) ** us
def kay(f0, f1, sure, n): t = np.arange(n) / SR; f = f1 + (f0 - f1) * np.exp(-t / sure); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def koy(o, x, t, g=1.): i = int(t * SR); x = x[:len(o) - i]; m = min(96, len(x)); x = x.copy(); x[-m:] *= np.linspace(1, 0, m); o[i:i + len(x)] += g * x
def say(s): return int(s * SR)
def norm(x): return x / (np.abs(x).max() + 1e-9)
def kum(q, n, sik, a, b):
    """kopan lif / kırılan toprak: rastgele tıklar, dar banttan geçer"""
    x = np.zeros(n); i = q.rand(int(sik * n / SR)) * n; x[i.astype(int)] = q.randn(len(i)) * q.rand(len(i)) ** 2; return norm(bant(x, a, b))
def tas(q, o, t0, t1, adet, g):
    for _ in range(adet):
        t = t0 + (t1 - t0) * q.rand() ** 1.5; n = say(.05); f = 500 + 1900 * q.rand(); x = kay(f * 1.3, f, .004, n) * zarf(n, .0004, .006 + .008 * q.rand()) + .6 * bant(q.randn(n), 900, 6000) * zarf(n, .0004, .004); koy(o, x, t, g * (.3 + .7 * q.rand()) * (1 - .6 * (t - t0) / (t1 - t0)))
def susma(o, a, b, taban):
    """atlama anı: ses bıçak gibi kesilir"""
    t = np.arange(len(o)) / SR; o *= 1 - (1 - taban) * np.clip((t - a) / .005, 0, 1) * np.clip((b - t) / .0015, 0, 1)
def yirt(q):
    o = np.zeros(say(.80)); n = say(.045); p = 1 + .08 * (q.rand() - .5)
    koy(o, norm(bant(q.randn(n), 900 * p, 9000)) * zarf(n, .003, .016) * (.55 + .45 * np.abs(kum(q, n, 2600, 200, 3000))), 0, .55)      # gerilen hava ayrılır
    koy(o, kum(q, n, 5200, 1500 * p, 12000) * zarf(n, .001, .022), 0, .75); koy(o, kay(420 * p, 95, .010, n) * zarf(n, .001, .014), 0, .5)
    susma(o, .032, .1115, .0)
    n = say(.09); e = np.exp(-(.112 - .055 - np.arange(say(.057)) / SR) / .014); koy(o, norm(bant(q.randn(len(e)), 500, 2600)) * e, .055, .10)      # içine çeker (çok kısık)
    koy(o, norm(bant(q.randn(n), 1800, 14000)) * zarf(n, .0004, .007), .112, .62); koy(o, kay(210 * p, 52, .018, say(.22)) * zarf(say(.22), .001, .055), .112, .75)      # ŞAK
    tas(q, o, .15, .60, 11, .13); return o
def kesik(q):
    o = np.zeros(say(1.10)); p = 1 + .07 * (q.rand() - .5); n = say(.03)
    koy(o, norm(bant(q.randn(n), 250, 1800)) * zarf(n, .002, .006), .042, .16); koy(o, kay(150, 70, .008, n) * zarf(n, .001, .008), .042, .28); susma(o, .058, .0795, .0)      # varış: basan ayak, sonra SUS
    n = say(.26); w = norm(bant(q.randn(n), 3200 * p, 15000)) * zarf(n, .0005, .020) + .55 * norm(bant(q.randn(n), 1300 * p, 5200)) * zarf(n, .001, .045); koy(o, w, .080, .62)      # keskin ağız
    x = norm(q.randn(n)); t = np.arange(n) / SR; b_ = sum(norm(bant(x, f, f * 1.35)) * np.exp(-((t - c) / .022) ** 2) for f, c in ((7000 * p, .008), (4300 * p, .034), (2500 * p, .064), (1400 * p, .10))); koy(o, b_, .082, .24)      # çizgi uzaklaşır: tiz -> pes
    koy(o, kay(330 * p, 58, .012, say(.30)) * zarf(say(.30), .0008, .060), .080, .85)      # gövde darbesi
    n = say(.36); koy(o, np.tanh(1.6 * norm(bant(q.randn(n), 45, 210))) * zarf(n, .012, .085), .092, .42); koy(o, kum(q, n, 2300, 350, 3600) * zarf(n, .010, .080), .092, .50); koy(o, norm(bant(q.randn(n), 500, 1700)) * zarf(n, .02, .06), .092, .16)      # yer yarılır
    tas(q, o, .20, .85, 20, .16); return o
SES = dict(yirt=(yirt, .60), kesik=(kesik, .86))
def bitmis(ad, v):
    f, tepe = SES[ad]; o = f(np.random.RandomState(4100 + 17 * v + len(ad))); o = sosfilt(butter(2, 32, 'highpass', fs=SR, output='sos'), o); o = np.tanh(1.25 * norm(o)); return norm(o) * tepe
def oku(y): return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', y, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], stdout=subprocess.PIPE, check=True).stdout, '<f4')
def wav(y, x):
    with wave.open(y, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
def videoya(g, c, anlar, sure):
    o = np.zeros(say(sure))
    for i, a in enumerate(anlar):
        for ad, k in (('yirt', .72), ('kesik', .86)): koy(o, oku('%s/sakeme_%s_v%d.ogg' % (CIK, ad, i % 3)), a - 1024 / SR, k)          # - 1024: bu ffmpeg'in aac gecikmesi
    assert np.abs(o).max() < 1, np.abs(o).max(); y = TMP + '/video/_ses.wav'; wav(y, o); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', g, '-i', y, '-c:v', 'copy', '-c:a', 'aac', '-strict', '-2', '-b:a', '192k', c], check=True); os.remove(y); print('video ses tepe %.2f' % np.abs(o).max())
if __name__ == '__main__':
    os.makedirs(CIK, exist_ok=True)
    for ad in SES:
        for v in range(3): y = '%s/sakeme_%s_v%d' % (CIK, ad, v); wav(y + '.wav', bitmis(ad, v)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', y + '.wav', '-c:a', 'libvorbis', '-q:a', '7', y + '.ogg'], check=True); os.remove(y + '.wav')
