"""Su sesleri sıfırdan (2026-12-21 kullanıcı: "su sesleri tuvalete düşen bok gibi"): eski 'water' varyantları balçık
(slime) paketinden tok plop'lardı. Gerçek suyun sesi kabarcıklardır: her kabarcık Minnaert frekansında (f ≈ 3.26 / yarıçap)
yükselen, sönen bir ton verir (van den Doel 2005). Sıçrama = vuruş gümü + serpinti tıslaması + kabarcık yağmuru + geri düşen
damlalar; akıntı = yoğun kabarcık + şekillendirilmiş gürültü; dalga = alçak gürleme + kırılma + çekilen köpük.
python tools/ses/su_sesleri.py [--dinle]  ->  godot/assets/sfx/water_vN.ogg, step_water_vN.ogg (eskiler _tmp/sfx_eski/)"""
import os, sys, glob, shutil
import numpy as np
import soundfile as sf
from scipy import signal

SR = 48000
OUT = "D:/Naruto 3D Game/godot/assets/sfx/"
YEDEK = "D:/Naruto 3D Game/_tmp/sfx_eski/"


def bp(x, lo, hi, o=2):
    return signal.sosfilt(signal.butter(o, [lo, hi], 'bandpass', fs=SR, output='sos'), x)


def lp(x, f, o=2):
    return signal.sosfilt(signal.butter(o, f, 'lowpass', fs=SR, output='sos'), x)


def hp(x, f, o=2):
    return signal.sosfilt(signal.butter(o, f, 'highpass', fs=SR, output='sos'), x)


def zarf(n, atak, sonum):   # atak sn, sonum zaman sabiti sn
    t = np.arange(n) / SR
    return np.minimum(1.0, t / max(atak, 1e-4)) * np.exp(-np.maximum(0, t - atak) / sonum)


def kabarcik(R, r):
    """tek kabarcık: r metre. Minnaert frekansı, van den Doel sönümü ve yükselişi."""
    f0 = 3.26 / r
    d = 0.043 * f0 + 0.0014 * f0 ** 1.5
    sig = 0.1 * d * R.uniform(0.6, 1.6)
    L = int(min(0.25, 6.0 / d) * SR)
    t = np.arange(L) / SR
    faz = 2 * np.pi * f0 * (t + sig * t * t / 2)
    a = (r / 0.003) ** 1.1
    return a * np.sin(faz) * np.exp(-d * t) * np.minimum(1, t / 0.0006)


def kabarcik_yagmuru(R, n, hiz_fn, rmin, rmax, us=2.2):
    """hiz_fn(t) -> saniyede kabarcık; yarıçap kuvvet yasası (küçükler çok)."""
    y = np.zeros(n)
    t = 0.0
    while True:
        h = max(1e-3, hiz_fn(t))
        t += R.exponential(1.0 / h)
        i = int(t * SR)
        if i >= n:
            break
        u = R.random()
        r = (rmin ** (1 - us) + u * (rmax ** (1 - us) - rmin ** (1 - us))) ** (1 / (1 - us))
        b = kabarcik(R, r)
        e = min(n, i + len(b))
        y[i:e] += b[:e - i] * R.uniform(0.4, 1.0)
    return y


def yanki(x, R, sure=0.35, karisim=0.18):   # açık hava: kısa, seyrek yansıma
    L = int(sure * SR)
    ir = R.standard_normal(L) * np.exp(-np.arange(L) / SR / (sure / 5))
    ir = lp(ir, 5000)
    ir[:int(0.012 * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum())
    w = signal.fftconvolve(x, ir)[:len(x)]
    return x + karisim * w


def sicrama(R, boy):
    """boy 0..1: 0 = damla / adım, 1 = biri suya atlamış."""
    dur = 0.35 + 1.1 * boy
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    # vuruş: yüzeyi delen alçak güm (cavity), çok kısa
    g = R.standard_normal(n) * zarf(n, 0.002, 0.018 + 0.03 * boy)
    y += lp(g, 260 + 300 * (1 - boy), 2) * (1.2 + 1.5 * boy)
    f = (95 + 60 * (1 - boy)) * np.exp(-t / 0.06)
    y += 0.5 * boy * np.sin(2 * np.pi * np.cumsum(f) / SR) * zarf(n, 0.003, 0.05)
    # serpinti: yüksek tıslama, boyla uzar
    s = R.standard_normal(n)
    s = bp(s, 1800, 9000, 2) * zarf(n, 0.004 + 0.02 * boy, 0.06 + 0.22 * boy)
    s *= 1 + 0.4 * np.sin(2 * np.pi * R.uniform(9, 17) * t + R.uniform(0, 6))
    y += s * (0.35 + 0.5 * boy)
    # kabarcıklar: vuruştan hemen sonra yoğun, sonra seyrelir
    tep = 120 + 1600 * boy
    y += 0.55 * kabarcik_yagmuru(R, n, lambda q: tep * np.exp(-q / (0.07 + 0.25 * boy)) + 6, 0.0006, 0.002 + 0.006 * boy)
    # geri düşen damlalar (büyük sıçramada belirgin)
    if boy > 0.2:
        y += 0.35 * kabarcik_yagmuru(R, n, lambda q: 60 * boy * np.exp(-((q - 0.35 * dur) / (0.25 * dur)) ** 2), 0.0005, 0.0018)
    y = yanki(y, R, 0.25 + 0.3 * boy, 0.12 + 0.12 * boy)
    return y


def akinti(R, sure=1.3):
    """jutsu su akıntısı / su mermisi: güçlü fışkırma, kabarık gürültü + yoğun kabarcık, hafif lıkırtı."""
    n = int(sure * SR)
    t = np.arange(n) / SR
    env = np.minimum(1, t / 0.07) * np.exp(-np.maximum(0, t - sure * 0.45) / (sure * 0.25))
    no = R.standard_normal(n)
    gov = lp(no, 1400, 2) * 0.9 + bp(no, 900, 4200, 2) * 0.55 + bp(no, 4000, 11000, 2) * 0.22
    am = 1 + 0.25 * np.sin(2 * np.pi * R.uniform(6, 11) * t + R.uniform(0, 6)) + 0.12 * np.sin(2 * np.pi * R.uniform(15, 23) * t)
    y = gov * env * am
    y += 0.45 * kabarcik_yagmuru(R, n, lambda q: 900 * np.interp(q, t, env) + 20, 0.0007, 0.006)
    y += 0.5 * lp(R.standard_normal(n), 160, 2) * env   # gövdenin ağırlığı
    return yanki(y, R, 0.45, 0.2)


def dalga(R, sure=2.2):
    """dalga çarpması: yaklaşan gürleme -> kırılma -> çekilen köpük cızırtısı."""
    n = int(sure * SR)
    t = np.arange(n) / SR
    tk = R.uniform(0.45, 0.65)
    no = R.standard_normal(n)
    gur = lp(no, 220, 2) * np.exp(-((t - tk) / 0.35) ** 2) * 2.2
    kir = bp(no, 500, 6000, 2) * np.where(t < tk, (t / tk) ** 3, np.exp(-(t - tk) / 0.28)) * 1.1
    kop = hp(R.standard_normal(n), 3000, 2) * np.where(t < tk, 0, (1 - np.exp(-(t - tk) / 0.08)) * np.exp(-(t - tk) / 0.7)) * 0.4
    y = gur + kir + kop
    y += 0.4 * kabarcik_yagmuru(R, n, lambda q: 1400 * np.exp(-((q - tk - 0.15) / 0.35) ** 2) + 30, 0.0006, 0.004)
    return yanki(y, R, 0.6, 0.18)


def bitir(y, hedef_tepe, kuyruk=0.03):
    y = y - np.mean(y)
    k = int(kuyruk * SR)
    y[-k:] *= np.linspace(1, 0, k)
    y = hp(y, 35, 2)
    return y / (np.max(np.abs(y)) + 1e-9) * hedef_tepe


def main():
    os.makedirs(YEDEK, exist_ok=True)
    for p in glob.glob(OUT + "water_v*.ogg") + glob.glob(OUT + "step_water_v*.ogg"):
        b = os.path.basename(p)
        if not os.path.exists(YEDEK + b):
            shutil.copy2(p, YEDEK + b)
        os.remove(p)
        if os.path.exists(p + ".import"):
            os.remove(p + ".import")
    R = np.random.default_rng(2112)
    sesler = []
    for i, b in enumerate((0.15, 0.3, 0.45, 0.6, 0.75, 0.95)):
        sesler.append(("water", bitir(sicrama(R, b), 0.85)))
    for s in (1.0, 1.3, 1.6):
        sesler.append(("water", bitir(akinti(R, s), 0.8)))
    for s in (2.0, 2.4):
        sesler.append(("water", bitir(dalga(R, s), 0.85)))
    for i in range(8):
        sesler.append(("step_water", bitir(sicrama(R, R.uniform(0.0, 0.08))[:int(0.3 * SR)], 0.6)))
    say = {}
    for ad, y in sesler:
        k = say.get(ad, 0); say[ad] = k + 1
        sf.write(OUT + "%s_v%d.ogg" % (ad, k), y.astype(np.float32), SR, format='OGG', subtype='VORBIS')
    print("SU SESLERI", say)
    if "--dinle" in sys.argv:   # tek dosyada hepsi arka arkaya (kontrol)
        ara = np.zeros(int(0.35 * SR))
        hep = np.concatenate([np.concatenate([y, ara]) for _, y in sesler])
        sf.write("D:/Naruto 3D Game/_tmp/su_sesleri_dinle.wav", hep.astype(np.float32), SR)
        print("DINLE _tmp/su_sesleri_dinle.wav")


if __name__ == "__main__":
    main()
