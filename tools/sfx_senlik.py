"""Köy şenliği sesleri: sıfırdan sentez (hazır örnek yok). python tools/sfx_senlik.py
taiko_don (deri ortası), taiko_ka (kasnak), fisek_ucus (yükselen ıslık), fisek_pat (uzak gümbürtü), fisek_cit (çıtırtı)"""
import os, wave
import numpy as np
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'godot', 'assets', 'sfx'); SR = 44100; R = np.random.default_rng(7)


def yaz(ad, x, tepe=.85):
    x = x - x.mean(); x = x / np.abs(x).max() * tepe; k = min(len(x), 400); x[-k:] *= np.linspace(1, 0, k)
    with wave.open(os.path.join(OUT, ad + '.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    print(ad, round(len(x) / SR, 2), 'sn')


def alcak(x, fc):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(f / (1 + (q / fc) ** 4), len(x))


def yuksek(x, fc): return x - alcak(x, fc)


def t(sn): return np.arange(int(SR * sn)) / SR


T = t(1.3)   # deri: temel ses kayarak iner, üst modlar çabuk söner
f = 68 + 34 * np.exp(-T * 26); ph = 2 * np.pi * np.cumsum(f) / SR
don = np.sin(ph) * np.exp(-T * 4.2) + .45 * np.sin(ph * 1.59 + .4) * np.exp(-T * 9) + .28 * np.sin(ph * 2.14) * np.exp(-T * 14) + .16 * np.sin(ph * 2.65 + 1) * np.exp(-T * 19)
don += .5 * alcak(R.normal(size=len(T)), 900) * np.exp(-T * 90) + .10 * alcak(R.normal(size=len(T)), 260) * np.exp(-T * 6)
yaz('taiko_don', np.tanh(don * 1.5))
T = t(.28)   # kasnak: kuru tahta tıkı
ka = sum(a * np.sin(2 * np.pi * fr * T + p) * np.exp(-T * d) for a, fr, d, p in ((1, 820, 42, 0), (.7, 1370, 55, 1), (.45, 2240, 80, 2), (.25, 3310, 110, 0)))
yaz('taiko_ka', ka + .5 * yuksek(R.normal(size=len(T)), 1500) * np.exp(-T * 160), .6)
T = t(1.5)   # roket: hafif titreyen, yükselen ince ıslık + hava
fr = 900 + 900 * (T / 1.5) ** 1.4 + 25 * np.sin(2 * np.pi * 17 * T); isl = np.sin(2 * np.pi * np.cumsum(fr) / SR) * (1 - T / 1.5) ** .6
yaz('fisek_ucus', (.35 * isl + .8 * yuksek(alcak(R.normal(size=len(T)), 3800), 700) * (1 - T / 1.5)) * np.minimum(1, T * 14), .4)
T = t(2.6)   # patlama: basınç vuruşu + gökte yuvarlanan yankı
p = alcak(R.normal(size=len(T)), 420) * np.exp(-T * 9) * 2.6 + np.sin(2 * np.pi * np.cumsum(38 + 50 * np.exp(-T * 18)) / SR) * np.exp(-T * 6)
yn = alcak(R.normal(size=len(T)), 170) * (np.exp(-((T - .55) / .28) ** 2) * .7 + np.exp(-((T - 1.15) / .4) ** 2) * .4)
yaz('fisek_pat', np.tanh((p + yn * 2.2) * 1.4))
T = t(1.4); c = np.zeros(len(T))   # çıtırtı: seyrek kısa çatlamalar
for i in range(120):
    a = int(SR * (R.random() ** .7) * 1.25); n = int(SR * .012); v = R.normal(size=n) * np.exp(-np.arange(n) / SR * 520) * R.uniform(.3, 1) * (1 - a / SR / 1.4); c[a:a + n] += v[:len(c) - a]
yaz('fisek_cit', yuksek(c, 1800), .45)
