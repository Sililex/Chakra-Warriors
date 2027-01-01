"""python ses.py toppa|... : Fūton sesleri, tamamı burada hesapla üretilir (örnek / kayıt / ses kütüphanesi yok, insan sesi yok). 48 kHz tek kanal ogg.
Gereçler: ruz (zaman-frekans zarfıyla biçimlenen rüzgâr), yirt (kumaş yırtılması gibi düzensiz çıtırtılı kopma), darbe (alçalan tok vuruş), catlak (taş / toprak çatlama taneleri), kesek (yere düşen parça).
Her teknik kendi katmanlarını kendi zamanlamasıyla kurar; t = 0 her zaman BIRAKIŞ anıdır."""
import sys, os, json, numpy as np, soundfile as sf, subprocess
from scipy.signal import stft, istft, butter, sosfilt, sosfiltfilt, resample_poly
SR = 48000; KOK = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); CIK = os.path.join(KOK, '_tmp', 'futon_yeni'); D = os.path.join(CIK, 'ses')
sm = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
zar = lambda T, V, t: np.interp(t, T, V)


def ruz(sure, G, r, dongu=False):
    """beyaz gürültü * G(t, f): t (1,m), f (n,1) dizileriyle kazanç döndürür. dongu: başı sonuna eklenir (dikişsiz)"""
    n = int(sure * SR); x = r.standard_normal(n); N = 1024
    if dongu: x = np.concatenate([x, x, x])
    f, t, Z = stft(x, SR, nperseg=N, noverlap=N * 3 // 4); tt = t[None] - (sure if dongu else 0); _, y = istft(Z * G(tt % sure if dongu else tt, f[:, None]), SR, nperseg=N, noverlap=N * 3 // 4); y = np.pad(y, (0, len(x)))[:len(x)]; return y[n:2 * n] if dongu else y


def bant(f, m, en):
    """log-frekansta çan: m merkez (Hz, t'ye bağlı olabilir), en oktav"""
    return np.exp(-.5 * (np.log2(np.maximum(f, 20) / m) / en) ** 2)


def ek(y, x, t, g=1.):
    i = int(round(t * SR)); j = max(0, -i); i = max(0, i); n = min(len(x) - j, len(y) - i)
    if n > 0: y[i:i + n] += g * x[j:j + n]


def suz(x, a=None, b=None, k=2):
    return sosfilt(butter(k, [a, b] if a and b else (a or b), 'band' if a and b else 'high' if a else 'low', fs=SR, output='sos'), x)


def darbe(f0, f1, dus, sure, r, vur=.35, doy=2.):
    """tok vuruş: frekansı düşen gövde + ilk 12 ms gürültü; doyurularak küçük hoparlörde de duyulur"""
    t = np.arange(int(sure * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-t / .035); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / dus); y = np.tanh(y * doy) / np.tanh(doy); return y + vur * suz(r.standard_normal(len(t)), 200, 2600) * np.exp(-t / .012)


def yirt(sure, yog, r, a=500, b=6500, dus=.0045):
    """düzensiz kopma taneleri; yog(t) -> saniyedeki tane sayısı. Her tane kısa bant gürültüsü, sıklaştıkça tek yırtılma olur"""
    n = int(sure * SR); y = np.zeros(n); t = 0.
    while t < sure:
        q = max(1., yog(t)); t += r.exponential(1 / q); m = int(r.uniform(.006, .022) * SR); g = r.standard_normal(m) * np.exp(-np.arange(m) / SR / (dus * r.uniform(.5, 2.2))); ek(y, g, t, r.uniform(.2, 1.) ** 1.6)
    return suz(y, a, b)


def catlak(r, boy=1.):
    """tek taş / kök kırılması: iki-üç kısa sönümlü tınlama + keskin baş; boy büyüdükçe pes ve uzun"""
    n = int(.14 * boy * SR) + 400; t = np.arange(n) / SR; y = np.zeros(n)
    for _ in range(3): f = r.uniform(260, 1500) / boy ** .8; y += np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * np.exp(-t / (r.uniform(.006, .022) * boy)) * r.uniform(.4, 1)
    return y * .5 + suz(r.standard_normal(n), 900 / boy ** .5, 7000) * np.exp(-t / .0035) + .5 * suz(r.standard_normal(n), 120, 700) * np.exp(-t / (.03 * boy))


def kesek(r, boy=1.):
    """düşen toprak parçası: boğuk, tınısız"""
    n = int(.10 * SR); t = np.arange(n) / SR; return suz(r.standard_normal(n), 90, 900 / boy) * np.exp(-t / (.016 * boy)) * 1.6 + .25 * suz(r.standard_normal(n), 1500, 5000) * np.exp(-t / .006)


def nor(x, db=-1.5, itis=1., bas=.002, son=.03, kes=28):
    """alçak kesim, yumuşak doyurma, gerçek tepe (4 kat örnekleme) = db, uçlarda kısa açılış / kapanış"""
    if kes: x = sosfiltfilt(butter(2, kes, 'high', fs=SR, output='sos'), x)
    x = np.tanh(x / np.abs(x).max() * itis) if itis > 0 else x; n = len(x); a, b = int(bas * SR), int(son * SR)
    if a: x[:a] *= np.linspace(0, 1, a)
    if b: x[n - b:] *= np.linspace(1, 0, b) ** 2
    return x * 10 ** (db / 20) / np.abs(resample_poly(x, 4, 1)).max()


def yaz(ad, x):
    p = os.path.join(D, ad + '.ogg'); sf.write(p, x, SR, format='OGG', subtype='VORBIS'); y, s = sf.read(p); g = 20 * np.log10(np.abs(resample_poly(y, 4, 1)).max()); S = np.abs(np.fft.rfft(y)) ** 2; f = np.fft.rfftfreq(len(y), 1 / s); C = np.cumsum(S) / S.sum(); print('%-26s %.2f sn  tepe %.1f dB  RMS %.1f dB  kırpılan %d  enerji ortası %d Hz  <120Hz %%%d  >2k %%%d  uçlar %.4f/%.4f  %d KB' % (ad, len(y) / s, g, 20 * np.log10(np.sqrt((y ** 2).mean())), (np.abs(y) >= .999).sum(), f[np.searchsorted(C, .5)], 100 * S[f < 120].sum() / S.sum(), 100 * S[f > 2000].sum() / S.sum(), abs(y[0]), abs(y[-1]), os.path.getsize(p) // 1024)); return y


# ------------------------------------------------------------------ futon_toppa - Yaburi Kaze: çekim sessizleşir, sonra duvar gibi patlar; karakteri YIRTILMA + yarılan toprak
def toppa():
    r = np.random.default_rng(41); O = {}; VUR = .24 * (10.3 / 20) ** (1 / .86)
    # topla: iki yandan içeri akan üç ayrı akış, yükselen perde, bırakıştan 30 ms önce boşluk
    P = .38; G = lambda t, f: (lambda q: q ** 1.7 * (1 - sm(.92, 1., q)))(np.clip(t / P, 0, 1)) * (1.1 * bant(f, 260 + 900 * (t / P) ** 2, .55) + .55 * bant(f, 900 + 2600 * (t / P) ** 2, .28) + .22 * bant(f, 5200, .5) * (.5 + .5 * np.sin(2 * np.pi * 13 * t)))
    x = ruz(P + .05, G, r); y = np.zeros(int((P + .05) * SR)); ek(y, x / x.std(), 0)
    for i in range(9): ek(y, catlak(r, .35), .10 + .25 * r.random(), .25)
    O['topla'] = nor(y, -7, 1.2, .02, .02)
    # topla_dongu: basılı tutma (1.0 sn, çizim döngüsü .5 sn olduğu için iki soluk), dikişsiz
    dal = lambda t, k, a: .5 + .5 * np.sin(2 * np.pi * (k * t + a)); G = lambda t, f: (.55 + .45 * dal(t, 2, 0)) * 1.1 * bant(f, 420 + 200 * np.sin(2 * np.pi * 2 * t), .5) + (.3 + .7 * dal(t, 2, .3)) * .5 * bant(f, 1500 + 500 * np.sin(2 * np.pi * 2 * t + 1), .28) + .16 * dal(t, 11, 0) * bant(f, 4800, .5); O['topla_dongu'] = nor(ruz(1., G, r, True), -9, 0, 0, 0, 0)
    # birakis: tok patlama + üst üste üç yırtık çatırtı; 0'da başlar
    y = np.zeros(int(.55 * SR)); ek(y, darbe(210, 62, .075, .5, r, .8, 3.2), 0, .62); x = ruz(.55, lambda t, f: np.exp(-t / .055) * (bant(f, 1100 * np.exp(-t * 6) + 250, 1.1)) + .55 * np.exp(-t / .12) * bant(f, 320, .7), r); ek(y, x / np.abs(x).max(), 0, 1.)
    for d, g in ((0, .9), (.018, .6), (.043, .45)): ek(y, yirt(.09, lambda t: 900 * np.exp(-t * 30) + 40, r, 900, 9000), d, g * .8)
    O['birakis'] = nor(y, -1.5, 1.9, .0008, .12)
    # yol: cephe 0-.24 sn kükreyerek uzaklaşır (perde düşer), sonra akım .8'e dek seyrelir; üstünde yırtılma
    S = 1.05; G = lambda t, f: zar([0, .03, .12, .24, .45, .8, 1.05], [.25, 1., .95, .8, .34, .07, 0], t) * (3.4 * bant(f, 170 + 330 * np.exp(-t * 5), .75) + .85 * bant(f, 600 + 1100 * np.exp(-t * 7), .5) + .13 * bant(f, 3200 + 3000 * np.exp(-t * 6), .6)) * (1 + .35 * np.sin(2 * np.pi * (19 * t + 9 * t * t)))
    y = ruz(S, G, r); y /= np.abs(y).max(); q = yirt(S, lambda t: 520 * np.exp(-((t - .10) / .13) ** 2) + 90 * np.exp(-t * 4), r, 450, 5200); y[:len(q)] += .55 * q / np.abs(q).max(); O['yol'] = nor(y, -3, 1.6, .004, .25)
    # carpma: hedefe değdiği an; bırakıştan daha pes ve kısa, hemen arkasında geriye savrulan hava
    y = np.zeros(int(.75 * SR)); ek(y, darbe(190, 55, .085, .6, r, 1.3, 3.6), 0, .52); ek(y, kesek(r, 1.2), .004, 1.); ek(y, catlak(r, 1.9), .002, .5); x = ruz(.75, lambda t, f: np.exp(-t / .045) * bant(f, 750, 1.1) + .60 * sm(.02, .07, t) * np.exp(-t / .16) * bant(f, 420 * np.exp(-t * 2.5) + 120, .6), r); ek(y, x / np.abs(x).max(), 0, .95)
    for i in range(5): ek(y, suz(r.standard_normal(1500), 180, 1300) * np.hanning(1500), .07 + .052 * i + .01 * r.random(), .42 * .75 ** i)          # havada çırpınan kumaş
    O['carpma'] = nor(y, -1.5, 1.8, .0008, .2)
    # yarilma: çatlak cepheyle koşar (0-.24), kenar levhaları kalkar, kesekler yağar, taneler süzülür
    S = 1.75; y = np.zeros(int(S * SR)); ek(y, suz(darbe(110, 48, .16, .8, r, .2, 2.6), None, 400), 0, .42)
    for i in range(34): t = .24 * (i / 33) ** 1.1 + .012 * r.random(); ek(y, catlak(r, r.uniform(.6, 2.) if i % 5 else 2.8), t, r.uniform(.35, .9) * (1.1 if i % 5 == 0 else .7))
    x = ruz(S, lambda t, f: sm(0, .03, t) * np.exp(-np.maximum(0, t - .2) / .14) * bant(f, 190, .8), r); ek(y, x / np.abs(x).max(), 0, .6)
    for i in range(30): t = .42 + .75 * r.beta(1.6, 3.2); ek(y, kesek(r, r.uniform(.6, 1.7)), t, r.uniform(.12, .5))
    q = yirt(S, lambda t: 260 * sm(.3, .6, t) * np.exp(-max(0, t - .6) * 3.2) + 1, r, 1800, 7000, .0016); ek(y, q / np.abs(q).max(), 0, .11); O['yarilma'] = nor(y, -2.5, 1.7, .001, .3)
    # yerleşim: (dosya, bırakışa göre an, kazanç dB)
    return 'futon_toppa', O, [('topla', -P, -4), ('birakis', 0., -5), ('yol', 0., -7), ('yarilma', .012, -7), ('carpma', VUR, -4)], .48, 60


def bitir(kid, O, Y, pre, kare):
    os.makedirs(D, exist_ok=True); W = {a: yaz(kid + '_' + a, x) for a, x in O.items()}; T0 = pre; L = int((kare / 30) * SR); m = np.zeros(int(3.2 * SR)); [ek(m, W[a], T0 + t, 10 ** (g / 20)) for a, t, g in Y]; ham = np.abs(m).max(); k = 10 ** (-1.5 / 20) / max(ham, 10 ** (-1.5 / 20)); mm = nor(np.tanh(m * 1.15), -2.2, 0, 0, .05, 0); yaz(kid + '_karisim', mm[:int(2.5 * SR)]); print('katmanlar üst üste ham tepe %.2f dB' % (20 * np.log10(ham)))
    json.dump(dict(id=kid, not_='t: bırakış anına göre saniye; kazanc: dB', kaynak='tamamı ses.py ile hesaplandı; dış kayıt yok', yerlesim=[dict(dosya='%s_%s.ogg' % (kid, a), t=round(t, 3), kazanc=g) for a, t, g in Y], dongu=[kid + '_topla_dongu.ogg'] if 'topla_dongu' in O else []), open(os.path.join(D, kid + '.json'), 'w', encoding='utf8'), indent=1, ensure_ascii=False)
    v = os.path.join(CIK, 'video_%s.mp4' % kid)
    if os.path.exists(v):
        n = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout.strip().strip(',')); a = np.zeros(int(n / 30 * SR))
        for c in range(max(1, round(n / kare))): p = mm[:L].copy(); p[-int(.06 * SR):] *= np.linspace(1, 0, int(.06 * SR)); ek(a, p, c * kare / 30)
        w = os.path.join(D, '_%s.wav' % kid); sf.write(w, a, SR); q = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', v, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'libvo_aacenc', '-b:a', '160k', '-shortest', v[:-4] + '_sesli.mp4'], capture_output=True, text=True); print(q.stderr or 'video: ' + v[:-4] + '_sesli.mp4'); os.remove(w)
    return W, mm


if __name__ == '__main__':
    for a in sys.argv[1:]: bitir(*globals()[a]())
