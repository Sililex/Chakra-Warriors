"""Raiton sesleri: tümü burada sıfırdan sentezlenir (numpy; hiçbir kayıt / örnek ses kullanılmaz).   python ses.py [karistir]
Eda (raigeki): kuru, dar, tiz; tek keskin kırbaç.   Kaminari (raikyu): dolaşık, uğultulu; üst üste çok kollu gök çatırtısı.
-> paket/assets/sfx/rai_<ad>_vN.ogg   |   karistir: film/<id>.mp4 içine zamanına göre konur"""
import sys, os, subprocess
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
K = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../../..'); T = K + '/_tmp/raiton_yeni'; C = T + '/paket/assets/sfx'; os.makedirs(C, exist_ok=True); SR = 48000
bp = lambda x, a, b, n=2: sosfilt(butter(n, [a, b], 'band', fs=SR, output='sos'), x)
lp = lambda x, f, n=2: sosfilt(butter(n, f, 'low', fs=SR, output='sos'), x)
hp = lambda x, f, n=2: sosfilt(butter(n, f, 'high', fs=SR, output='sos'), x)
tm = lambda s: np.arange(int(s * SR)) / SR
def koy(y, t, x, g=1.):
    i = int(t * SR); n = min(len(x), len(y) - i)
    if n > 0: y[i:i + n] += x[:n] * g
def cit(r, f, son):
    """tek kıvılcım çıtı: çok kısa boşalma + dar tınlama"""
    t = tm(son * 6); return (r.normal(0, 1, len(t)) * np.exp(-t / son) + .8 * np.sin(6.283 * f * t * (1 + .3 * np.exp(-t / son))) * np.exp(-t / (son * .8)))
def citirti(r, sure, yog, f0, f1, s0=.0006, s1=.003):
    """düzensiz çıtlar; öbek öbek gelir. yog: t -> saniyedeki sayı"""
    y = np.zeros(int(sure * SR)); t = 0.
    while t < sure:
        t += r.exponential(1 / max(1., yog(t)))
        for k in range(1 + (r.uniform() < .35) * int(r.integers(2, 7))): koy(y, t + k * r.uniform(.002, .009), cit(r, np.exp(r.uniform(np.log(f0), np.log(f1))), r.uniform(s0, s1)), r.pareto(2.2) * .35 + .12)
    return np.tanh(y * .9)
def catlak(r, sure, kol, f, kuyruk):
    """gök çatırtısı: art arda sıklaşan geniş bantlı kollar + yüksekten alçağa inen kuyruk"""
    t = tm(sure); y = np.zeros(len(t))
    for a, g in kol: u = tm(.09); koy(y, a, hp(r.normal(0, 1, len(u)), f) * np.exp(-u / r.uniform(.006, .016)), g)
    n = r.normal(0, 1, len(t)); y += .5 * bp(n, 700, 5200) * np.exp(-t / (kuyruk * .35)) + .75 * bp(n, 160, 900) * np.exp(-t / kuyruk); return np.tanh(y * 1.5)
def gum(sure, f0, f1, d): t = tm(sure); f = f1 + (f0 - f1) * np.exp(-t / .035); return np.sin(6.283 * np.cumsum(f) / SR) * np.exp(-t / d) * np.minimum(1, t / .002)
def ugultu(r, sure, f, sivri):
    """akım uğultusu: iki yakın dişli dalga (vurum) + düzensiz kesik"""
    t = tm(sure); w = np.cumsum(r.normal(0, 1, len(t))); w = lp(r.normal(0, 1, len(t)), 9) * 14; x = sum(np.sin(6.283 * (f * d * k * t) + w * k * .3) / k ** sivri for d in (1, 1.013) for k in range(1, 26))
    k = lp((r.uniform(size=int(sure * 60) + 2) > .22).astype(float).repeat(SR // 60)[:len(t)], 300); return x * (.35 + .65 * k)
def yarilma(r, sure, tane, alt):
    """toprak: alçak gürleme + kesilen kaya çatırtıları + dökülen kesek"""
    t = tm(sure); y = 1.1 * lp(r.normal(0, 1, len(t)), alt, 4) * np.exp(-t / (sure * .28)) * 7
    for _ in range(tane): a = r.exponential(sure * .20); u = tm(.05); koy(y, a, bp(r.normal(0, 1, len(u)), *[(220, 1100), (500, 2400), (900, 3600)][int(r.integers(3))]) * np.exp(-u / r.uniform(.004, .014)), r.uniform(.4, 1.5) * np.exp(-a / (sure * .5)))
    return np.tanh(y * .8)
def bitir(y, tepe, ac=.001, kap=.06):
    y = hp(y, 32); n = len(y); a = int(ac * SR); k = int(kap * SR); y[:a] *= np.linspace(0, 1, a); y[-k:] *= np.linspace(1, 0, k) ** 1.5; return y / abs(y).max() * tepe
def dongu(y, tepe, g=.12):
    """dikişsiz döngü: son g sn başa çapraz geçirilir"""
    k = int(g * SR); y = hp(y, 60); b = y[:-k].copy(); w = np.linspace(0, 1, k); b[:k] = b[:k] * np.sqrt(w) + y[-k:] * np.sqrt(1 - w); return b / abs(b).max() * tepe

def uret(v):
    r = np.random.default_rng(900 + v * 37); S = {}
    # --- Tsuranuki Eda
    S['eda_topla'] = dongu(citirti(r, 1.32, lambda t: 34, 2600, 9500) + .05 * ugultu(r, 1.32, 172, 1.1), .50)
    u = tm(.30); S['eda_salim'] = bitir(bp(r.normal(0, 1, len(u)), 900, 7000) * np.interp(u, [0, .10, .15, .30], [0, 1, .3, 0]) ** 1.5 * .8 + .7 * citirti(r, .30, lambda t: 90, 3000, 9000), .55)
    y = np.zeros(int(.85 * SR)); koy(y, 0, catlak(r, .85, [(0, 2.4), (.012, .9), (.10, .8)], 1900, .085)); koy(y, 0, gum(.5, 190, 58, .11), .9); koy(y, .183, catlak(r, .5, [(0, 1.3), (.02, .6)], 2600, .05), .5); S['eda_vurus'] = bitir(y, .86)
    S['eda_yer'] = bitir(yarilma(r, .85, 26, 150), .70, kap=.2)
    S['eda_sonme'] = bitir(citirti(r, 1.6, lambda t: 40 * np.exp(-t / .5) + 2, 2800, 9000) * np.linspace(1, .35, int(1.6 * SR)), .42, kap=.3)
    # --- Hodoke Kaminari
    S['kaminari_topla'] = dongu(.16 * ugultu(r, 1.32, 98, .85) + .9 * citirti(r, 1.32, lambda t: 20, 900, 4200, .001, .006), .50)
    y = catlak(r, .42, [(0, 1.5), (.03, 1.0), (.055, .7)], 1100, .07); u = tm(.42); y += .7 * bp(r.normal(0, 1, len(u)), 300, 1800) * np.exp(-((u - .06) / .05) ** 2); S['kaminari_salim'] = bitir(y, .72)
    y = .30 * ugultu(r, .92, 124, .62); y = y * (1 + .5 * np.sin(6.283 * 27 * tm(.92))) + .6 * citirti(r, .92, lambda t: 55, 1200, 6000, .0008, .004); S['kaminari_ucus'] = dongu(np.tanh(y), .60)
    y = np.zeros(int(1.5 * SR)); koy(y, 0, catlak(r, 1.5, [(0, 1.8), (.033, 2.2), (.052, 1.4), (.081, 1.1), (.118, .8), (.15, .5)], 900, .24)); koy(y, .033, gum(1., 135, 40, .26), 1.25); koy(y, .233, catlak(r, 1., [(0, 1.5), (.03, 1.1), (.07, .7)], 1300, .16), .55); S['kaminari_vurus'] = bitir(y, .88, kap=.35)
    S['kaminari_yer'] = bitir(yarilma(r, 1.25, 44, 105), .74, kap=.3)
    S['kaminari_sonme'] = bitir(citirti(r, 1.6, lambda t: 30 * np.exp(-t / .55) + 3, 1000, 5000, .001, .006) * np.linspace(1, .4, int(1.6 * SR)) + .05 * ugultu(r, 1.6, 98, .9) * np.exp(-tm(1.6) / .25), .42, kap=.3)
    return S

def ad(k, v): return '%s/rai_%s_v%d.ogg' % (C, k, v)
def dur(k, v=0): return sf.read(ad(k, v))[0]
if __name__ == '__main__':
    if sys.argv[1:] != ['karistir']:
        for v in (0, 1):
            for k, y in uret(v).items():
                tp = abs(y).max(); g = 1.
                for _ in range(8):      # Vorbis tepeyi yükseltir: düzey ÇÖZÜLMÜŞ dosyadan ayarlanır
                    sf.write(ad(k, v), y * g, SR, format='OGG', subtype='VORBIS'); z = sf.read(ad(k, v))[0]
                    if abs(z).max() <= tp * 1.02: break
                    g *= tp / abs(z).max() * .985
                X = abs(np.fft.rfft(z)) ** 2; f = np.fft.rfftfreq(len(z), 1 / SR); print('%-16s v%d %.2f sn tepe %.2f rms %.3f agirlik %5.0f Hz | %3d KB%s' % (k, v, len(z) / SR, abs(z).max(), (z ** 2).mean() ** .5, (X * f).sum() / X.sum(), os.path.getsize(ad(k, v)) // 1024, '  !! KIRPILMA' if abs(z).max() >= .99 else ''))
    else:
        TC = 7.7 / 34      # sahnedeki uçuş süresi
        P = {'raigeki': (3.0, 1.05, [('eda_topla', .10, 1.35, .8), ('eda_salim', 1.20, None, .8), ('eda_vurus', 1.35, None, 1.), ('eda_yer', 1.43, None, .45), ('eda_sonme', 1.50, None, .8)]),
             'raikyu': (3.2, 1.3, [('kaminari_topla', .22, 1.50, .8), ('kaminari_salim', 1.50, None, .85), ('kaminari_ucus', 1.50, 1.50 + TC, .9), ('kaminari_vurus', 1.50 + TC, None, 1.), ('kaminari_yer', 1.60 + TC, None, .45), ('kaminari_sonme', 1.60 + TC, None, .8)])}
        for kid, (son, t0, L) in P.items():
            kam = 4; y = np.zeros(int(kam * son * SR) + SR)
            for c in range(kam):
                b = np.zeros(int(son * SR))
                for k, a, e, g in L:
                    x = dur(k, c % 2)
                    if e: n = int((e - a) * SR); x = np.tile(x, n // len(x) + 2)[:n]; m = int(.04 * SR); x = x * np.minimum(1, np.minimum(np.arange(n) / (.15 * SR), (n - np.arange(n)) / m)) if 'topla' in k else x * np.minimum(1, (n - np.arange(n)) / 480)
                    koy(b, a, x, g)
                b[-2400:] *= np.linspace(1, 0, 2400); koy(y, c * son, b)
            tp = abs(y).max(); y *= min(1, .92 / tp); w = '%s/ses_%s.wav' % (T, kid); sf.write(w, y, SR); m = '%s/film/%s.mp4' % (T, kid); g = m[:-4] + '_s.mp4'
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', m, '-i', w, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-strict', '-2', '-b:a', '192k', '-t', str(kam * son), g], check=True); os.replace(g, m); print(kid, 'karisim tepe', round(tp, 2), '->', round(abs(y).max(), 2))
