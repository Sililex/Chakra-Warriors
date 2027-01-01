"""Köy ortam sesleri (2026-12-21 kullanıcı: "Kirigakure'de kuş ötüyor, böyle tekinsiz köyde ne kuşu"): her büyük köyün kendi
havası, sıfırdan üretilir (kayıt yok). Köyün içinde orman sesinin (kuş / cırcır) yerine çalar.
  kiri: sis köyü, tekinsiz -> alçak inleyen rüzgâr, iskele kazıklarına vuran su, seyrek damla yankısı, gıcırdayan tahta; KUŞ YOK
  kumo: dağ tepesi -> sert rüzgâr hamleleri + kaya kenarında ıslık, uzak gök gürültüsü, aşağıdan şelale uğultusu
  suna: çöl -> yumuşak rüzgâr tıslaması, savrulan kum tanesi çıtırtısı, ara ara hamle
  iwa:  taş kanyon -> boğuk oyuk rüzgâr (kanyon tınısı), seyrek yuvarlanan çakıl
  ame:  hep yağmur -> sık damla, metal saçağa vuran damla tınısı, oluk akıntısı, uzak gürleme
Döngü dikişsiz: sonu başına çapraz geçişle bağlanır. Çıktı: godot/assets/sfx/koy_<id>.wav (16 bit mono 32 kHz)
python tools/ses/koy_ortam.py [--dinle]"""
import os, sys
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import su_sesleri as S

SR = 48000
OUTSR = 32000
SURE = 28.0
OUT = "D:/Naruto 3D Game/godot/assets/sfx/"


def gurultu(R, n):
    return R.standard_normal(n)


def yavas(R, n, hz, lo=0.0, hi=1.0):
    """yavaş değişen rastgele eğri (hz ~ değişim hızı)"""
    k = max(4, int(n / SR * hz) + 4)
    p = R.uniform(lo, hi, k)
    x = np.linspace(0, k - 1, n)
    i = np.floor(x).astype(int); f = x - i; f = f * f * (3 - 2 * f)
    i2 = np.minimum(i + 1, k - 1)
    return p[i] * (1 - f) + p[i2] * f


def kayan_bant(R, n, f_egri, q=6.0, blok=2048):
    """merkez frekansı zamanla kayan dar bant gürültü (rüzgâr ıslığı / inleme)"""
    from scipy import signal
    x = gurultu(R, n); y = np.zeros(n); zi = None
    for s in range(0, n, blok):
        fc = float(np.mean(f_egri[s:s + blok]))
        bw = fc / q
        sos = signal.butter(2, [max(20, fc - bw), fc + bw], 'bandpass', fs=SR, output='sos')
        if zi is None:
            zi = signal.sosfilt_zi(sos) * 0
        y[s:s + blok], zi = signal.sosfilt(sos, x[s:s + blok], zi=zi)
    return y


def yanki(x, gec=0.23, kat=0.35, n=4):
    y = x.copy()
    for k in range(1, n + 1):
        d = int(gec * k * SR)
        if d < len(x):
            y[d:] += x[:-d] * kat ** k
    return y


def olay(y, R, sn_arasi, uret, kat=1.0, bas=0.5):
    t = bas
    n = len(y)
    while True:
        t += R.uniform(*sn_arasi)
        i = int(t * SR)
        if i >= n:
            break
        b = uret(R) * kat
        e = min(n, i + len(b))
        y[i:e] += b[:e - i]
        if i + len(b) > n:   # taşan kuyruk başa sarılır (döngü)
            k = i + len(b) - n
            y[:k] += b[len(b) - k:]
    return y


def norm(x, tepe=0.5):
    return x / (np.max(np.abs(x)) + 1e-9) * tepe


# --- parçalar ---
def ruzgar_hamle(R, n, taban=0.25, hamle_hz=0.12, lo=180, hi=1400):
    zarf = taban + (1 - taban) * yavas(R, n, hamle_hz) ** 2.2
    return S.bp(gurultu(R, n), lo, hi) * zarf


def islik(R, n, f0, f1, hz=0.1, kat=1.0):
    fe = yavas(R, n, hz, f0, f1)
    return kayan_bant(R, n, fe, q=14.0) * yavas(R, n, hz * 1.3) ** 3 * kat


def su_vurus(R):
    """kazığa vuran küçük dalga: alçak şapırtı + birkaç kabarcık"""
    L = int(R.uniform(0.5, 0.9) * SR)
    g = S.bp(gurultu(R, L), 180, 900) * S.zarf(L, 0.04, 0.14)
    b = S.kabarcik_yagmuru(R, L, lambda t: 120 * np.exp(-t / 0.15), 0.002, 0.008) * 0.05
    return g * 0.8 + b


def damla_yanki(R):
    r = R.uniform(0.0025, 0.004)
    b = S.kabarcik(R, r)
    x = np.zeros(int(1.6 * SR)); x[:len(b)] += b * 0.6
    return S.lp(yanki(x, R.uniform(0.18, 0.3), 0.4, 5), 3500)


def gicirti(R):
    """tahta gıcırtısı: sürtünme tıkırtı dizisi (hızı değişen) dar bantta"""
    L = int(R.uniform(0.5, 1.1) * SR)
    x = np.zeros(L)
    t = 0.0
    hz0, hz1 = R.uniform(25, 45), R.uniform(55, 90)
    while t < L / SR:
        u = t / (L / SR)
        t += 1.0 / (hz0 + (hz1 - hz0) * np.sin(np.pi * u))
        i = int(t * SR)
        if i < L:
            x[i] = R.uniform(0.6, 1.0)
    fc = R.uniform(380, 700)
    y = S.bp(x, fc * 0.8, fc * 1.25, 3) + S.bp(x, fc * 2.1, fc * 2.5, 2) * 0.4
    return y * np.sin(np.linspace(0, np.pi, L)) ** 0.7


def gurleme(R, uzun=4.0):
    L = int(uzun * SR)
    e = S.zarf(L, R.uniform(0.3, 0.8), uzun / 3.5) * (0.6 + 0.4 * yavas(R, L, 3.0))
    return S.lp(gurultu(R, L), 110, 3) * e


def kum_citirti(R, n, yogun):
    x = np.zeros(n)
    k = int(n / SR * yogun)
    idx = R.integers(0, n, k)
    x[idx] = R.uniform(-1, 1, k)
    return S.hp(x, 2500) * (0.4 + 0.6 * yavas(R, n, 0.2))


def cakil(R):
    """yuvarlanan çakıl: hızlanan, sönen tık kümesi"""
    L = int(R.uniform(0.6, 1.4) * SR)
    x = np.zeros(L); t = 0.0; a = 1.0
    while t < L / SR and a > 0.05:
        t += R.uniform(0.02, 0.11) * (0.6 + a)
        i = int(t * SR)
        if i < L:
            c = S.bp(gurultu(R, 400), R.uniform(1200, 2500), 5000) * np.exp(-np.arange(400) / 60)
            e = min(L, i + 400); x[i:e] += c[:e - i] * a
        a *= R.uniform(0.82, 0.95)
    return x


def metal_damla(R):
    f = R.uniform(1800, 4200)
    L = int(0.35 * SR); t = np.arange(L) / SR
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t / 0.06) * np.minimum(1, t / 0.0005)


# --- köyler ---
def kiri(R, n):
    inilti = islik(R, n, 140, 330, hz=0.06) * 1.3 + S.bp(gurultu(R, n), 60, 260) * 0.25 * yavas(R, n, 0.08)
    y = norm(inilti, 0.32)
    su = olay(np.zeros(n), R, (1.2, 3.2), su_vurus)
    y += norm(S.lp(su, 1200), 0.30)
    y = olay(y, R, (5.0, 11.0), damla_yanki, 0.22)
    y = olay(y, R, (7.0, 15.0), gicirti, 0.10)
    return y


def kumo(R, n):
    y = norm(ruzgar_hamle(R, n, 0.2, 0.14, 150, 1600), 0.42)
    y += norm(islik(R, n, 700, 1500, 0.09), 0.14)
    y += norm(S.lp(gurultu(R, n), 700) * 0.6 + S.bp(gurultu(R, n), 300, 2500) * 0.3, 0.09)   # aşağıdan şelale uğultusu
    y = olay(y, R, (9.0, 16.0), lambda R: gurleme(R, R.uniform(3.5, 6.0)), 0.55, bas=3.0)
    return y


def suna(R, n):
    y = norm(S.lp(ruzgar_hamle(R, n, 0.3, 0.09, 220, 2200), 1800), 0.30)
    y += norm(S.bp(gurultu(R, n), 120, 500) * yavas(R, n, 0.07), 0.14)
    y += norm(kum_citirti(R, n, 500), 0.05)
    return y


def iwa(R, n):
    oyuk = sum(S.bp(gurultu(R, n), f * 0.92, f * 1.08, 3) * yavas(R, n, 0.05 + 0.03 * k) for k, f in enumerate((95, 170, 265)))
    y = norm(oyuk * (0.4 + 0.6 * yavas(R, n, 0.1)), 0.34)
    y += norm(ruzgar_hamle(R, n, 0.15, 0.1, 200, 900), 0.12)
    y = olay(y, R, (6.0, 13.0), cakil, 0.2)
    return y


def ame(R, n):
    y = norm(S.kabarcik_yagmuru(R, n, lambda t: 1600, 0.0012, 0.004), 0.20)
    y += norm(S.hp(gurultu(R, n), 2500) * (0.8 + 0.2 * yavas(R, n, 0.3)), 0.13)   # yağmur perdesi
    y += norm(S.kabarcik_yagmuru(R, n, lambda t: 260, 0.002, 0.006) * 1.0 + S.bp(gurultu(R, n), 250, 1600) * 0.002, 0.09)   # oluk
    y = olay(y, R, (0.15, 0.9), metal_damla, 0.035, bas=0.05)
    y = olay(y, R, (10.0, 18.0), lambda R: gurleme(R, 5.0), 0.35, bas=4.0)
    return y


# --- 2026-12-21 kullanıcı "HER köye özel": kalan köyler ---
def dalga_kiyi(R, n, per=(5.0, 9.0), kat=1.0):
    """kıyıya vuran dalga: yavaş kabarıp kırılan alçak uğultu + çekilirken çakıl hışırtısı"""
    y = np.zeros(n); t = R.uniform(0, 2)
    while t < n / SR:
        L = int(R.uniform(*per) * SR); i = int(t * SR); u = np.linspace(0, 1, L)
        e = np.where(u < 0.55, (u / 0.55) ** 2, np.exp(-(u - 0.55) / 0.12))
        b = S.lp(gurultu(R, L), 650) * e + S.hp(gurultu(R, L), 1800) * np.clip((u - 0.55) * 3, 0, 1) * np.exp(-(u - 0.55) / 0.2) * 0.25 * (u > 0.55)
        k = min(n, i + L); y[i:k] += b[:k - i]
        if i + L > n: y[:i + L - n] += b[n - i:]
        t += L / SR * R.uniform(0.75, 1.0)
    return y * kat


def cirlak(R, n, f=4800, hz=38, kat=1.0, yogun=0.5):
    """böcek cırlaması (ağustos böceği / çekirge): dar bant gürültü, hızlı titreşim, kabarıp susan"""
    am = 0.5 + 0.5 * np.sin(2 * np.pi * hz * np.arange(n) / SR + 2 * yavas(R, n, 0.5))
    zarf = np.clip(yavas(R, n, 0.18) * 1.6 - (1 - yogun), 0, 1)
    return S.bp(gurultu(R, n), f * 0.85, f * 1.15, 3) * am ** 3 * zarf * kat


def ruzgar_cani(R):
    """fūrin (cam rüzgâr çanı): uyumsuz kısmi tonlar, uzun sönüm"""
    L = int(2.2 * SR); t = np.arange(L) / SR; f = R.uniform(1900, 2600)
    return sum(a * np.sin(2 * np.pi * f * m * t + R.uniform(0, 6)) * np.exp(-t / (0.9 / m)) for m, a in ((1, 1), (2.32, 0.5), (4.1, 0.25))) * np.minimum(1, t / 0.002)


def bambu_tok(R):
    """shishi-odoshi: bambu borunun taşa vuruşu, oyuk tok ses + kısa yankı"""
    L = int(0.9 * SR); t = np.arange(L) / SR; f = R.uniform(420, 560)
    b = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.7 * t)) * np.exp(-t / 0.05) + S.bp(gurultu(R, L), 800, 3000) * np.exp(-t / 0.008) * 0.6
    return yanki(b, 0.16, 0.3, 3)


def yaprak(R, n, kat=1.0):
    """yaprak hışırtısı: rüzgâr hamlesiyle kabaran ince tiz hışırtı"""
    return S.bp(gurultu(R, n), 2200, 7000) * (0.15 + yavas(R, n, 0.15) ** 2) * kat


def halat(R):
    """iskele halatı / tekne gövdesi gerilme gıcırtısı: alçak, kısa"""
    g = gicirti(R)
    return S.lp(g, 900)


def tekne_tok(R):
    L = int(0.6 * SR); t = np.arange(L) / SR; f = R.uniform(90, 140)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.09) + S.lp(gurultu(R, L), 600) * np.exp(-t / 0.03) * 0.5)


def samandira_can(R):
    L = int(3.0 * SR); t = np.arange(L) / SR; f = R.uniform(520, 610)
    return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / d) for m, a, d in ((1, 1, 1.2), (2.0, 0.35, 0.6), (2.92, 0.3, 0.4))) * np.minimum(1, t / 0.003)


def oto_tini(R):
    """Ses köyü: yeraltından gelen, titreyen metal tını (çan kenarında sürtünme gibi), uzun yankı"""
    L = int(4.0 * SR); t = np.arange(L) / SR; f = R.uniform(180, 320)
    trem = 1 + 0.5 * np.sin(2 * np.pi * R.uniform(4, 7) * t)
    b = sum(a * np.sin(2 * np.pi * f * m * t) for m, a in ((1, 1), (1.503, 0.5), (2.76, 0.3))) * np.sin(np.pi * np.minimum(1, t / 4.0)) ** 2 * trem
    return yanki(b, 0.31, 0.45, 5)


def buz_catirti(R):
    L = int(0.5 * SR); x = np.zeros(L)
    for _ in range(R.integers(3, 9)):
        i = R.integers(0, L - 300); x[i:i + 300] += S.bp(gurultu(R, 300), 600, 4000) * np.exp(-np.arange(300) / 40) * R.uniform(.3, 1)
    return S.lp(x, 2500)


def bayrak(R):
    """sancak / bez dalgalanması: düzensiz hızlı çırpıntı"""
    L = int(R.uniform(1.5, 3.0) * SR); t = np.arange(L) / SR
    hz = 7 + 4 * np.sin(2 * np.pi * 0.7 * t)
    am = np.abs(np.sin(np.cumsum(2 * np.pi * hz / SR))) ** 6
    return S.bp(gurultu(R, L), 300, 2500) * am * np.sin(np.pi * t / t[-1])


def ors(R):
    """uzak demirci örsü: kısa metalik çın + yankı"""
    L = int(1.2 * SR); t = np.arange(L) / SR; f = R.uniform(1300, 1700)
    b = sum(a * np.sin(2 * np.pi * f * m * t) for m, a in ((1, 1), (2.41, .5), (3.9, .3))) * np.exp(-t / 0.12)
    return S.lp(yanki(b, 0.4, 0.3, 3), 3000)


def konoha(R, n):
    y = norm(yaprak(R, n), 0.18) + norm(ruzgar_hamle(R, n, 0.3, 0.1, 150, 900), 0.08)
    # rüzgâr çanı çıkarıldı (2026-12-21 kullanıcı: "zil sesi işkence gibi")
    y = olay(y, R, (12.0, 20.0), bambu_tok, 0.08, bas=3.0)
    return y


def kusa(R, n):
    y = norm(S.bp(gurultu(R, n), 1500, 6000) * (0.1 + yavas(R, n, 0.12) ** 1.5), 0.20)   # boy otları dalga dalga
    y += norm(cirlak(R, n, 5200, 42, 1.0, 0.7), 0.10) + norm(cirlak(R, n, 3600, 26, 1.0, 0.5), 0.07)
    return y


def nami(R, n):
    y = norm(dalga_kiyi(R, n), 0.36) + norm(ruzgar_hamle(R, n, 0.3, 0.1, 200, 1200), 0.07)
    y = olay(y, R, (3.0, 7.0), halat, 0.08)
    y = olay(y, R, (2.0, 5.0), tekne_tok, 0.12)
    y = olay(y, R, (11.0, 19.0), samandira_can, 0.05, bas=5.0)
    return y


def oto(R, n):
    dr = sum(np.sin(2 * np.pi * f * np.arange(n) / SR + R.uniform(0, 6)) for f in (55.0, 55.7, 82.4)) * (0.6 + 0.4 * yavas(R, n, 0.05))
    y = norm(dr, 0.16) + norm(S.bp(gurultu(R, n), 80, 400) * yavas(R, n, 0.08), 0.12)
    y = olay(y, R, (5.0, 10.0), oto_tini, 0.13, bas=1.5)
    y = olay(y, R, (3.0, 7.0), damla_yanki, 0.15)
    return y


def shimo(R, n):
    y = norm(ruzgar_hamle(R, n, 0.25, 0.12, 300, 2600), 0.30) + norm(islik(R, n, 900, 2000, 0.11), 0.12)
    y += norm(S.hp(gurultu(R, n), 4000) * yavas(R, n, 0.2), 0.05)   # savrulan kar
    y = olay(y, R, (6.0, 12.0), buz_catirti, 0.12)
    return y


def taki(R, n):
    y = norm(S.lp(gurultu(R, n), 500) * (0.9 + 0.1 * yavas(R, n, 0.4)) + S.bp(gurultu(R, n), 500, 3000) * 0.35, 0.40)   # şelale gürlemesi
    y += norm(S.kabarcik_yagmuru(R, n, lambda t: 900, 0.002, 0.006), 0.10)   # dere çağıltısı
    y += norm(yaprak(R, n), 0.07)
    return y


def tani(R, n):
    y = norm(islik(R, n, 220, 520, 0.07), 0.20) + norm(yaprak(R, n), 0.10) + norm(ruzgar_hamle(R, n, 0.3, 0.1, 150, 800), 0.10)
    y = olay(y, R, (8.0, 14.0), lambda R: yanki(bambu_tok(R), 0.5, 0.4, 4), 0.08, bas=3.0)   # vadide yankılanan balta sesi
    return y


def tetsu(R, n):
    y = norm(ruzgar_hamle(R, n, 0.35, 0.16, 200, 2200), 0.32) + norm(islik(R, n, 500, 1100, 0.08), 0.10)
    y += norm(S.hp(gurultu(R, n), 3500) * (0.5 + 0.5 * yavas(R, n, 0.3)), 0.07)   # tipi
    y = olay(y, R, (3.0, 6.0), bayrak, 0.10)
    y = olay(y, R, (6.0, 11.0), ors, 0.06, bas=2.0)
    return y


def uzushio(R, n):
    don = S.lp(gurultu(R, n), 260) * (0.6 + 0.4 * np.sin(2 * np.pi * np.arange(n) / SR / 7.0) ** 2)   # girdap uğultusu, dönerek kabarır
    y = norm(don, 0.30) + norm(dalga_kiyi(R, n, (6.0, 10.0)), 0.20) + norm(islik(R, n, 400, 900, 0.06), 0.10)   # yıkıntı aralarında ıslık
    return y


def yu(R, n):
    y = norm(S.kabarcik_yagmuru(R, n, lambda t: 240, 0.003, 0.009), 0.20)   # kaynayan kaplıca
    y += norm(S.hp(gurultu(R, n), 3000) * (0.3 + 0.7 * yavas(R, n, 0.15) ** 2), 0.06)   # buhar
    y += norm(S.kabarcik_yagmuru(R, n, lambda t: 1100, 0.0015, 0.004), 0.08)   # oluktan akan su
    y = olay(y, R, (8.0, 13.0), bambu_tok, 0.11, bas=2.5)
    return y


KOYLER = {"kiri": kiri, "kumo": kumo, "suna": suna, "iwa": iwa, "ame": ame, "konoha": konoha, "kusa": kusa, "nami": nami, "oto": oto, "shimo": shimo,
          "taki": taki, "tani": tani, "tetsu": tetsu, "uzushio": uzushio, "yu": yu}


def dongu(x, cf=2.0):
    """son cf saniye başa çapraz geçer: dikişsiz döngü (uzunluk cf kadar kısalır)"""
    k = int(cf * SR)
    w = np.linspace(0, 1, k)
    y = x[:-k].copy()
    y[:k] = x[:k] * np.sqrt(w) + x[-k:] * np.sqrt(1 - w)
    return y


def main():
    from scipy import signal
    dinle = []
    for i, (ad, f) in enumerate(KOYLER.items()):
        if len(sys.argv) > 1 and not sys.argv[1].startswith('--') and ad not in sys.argv[1].split(','):
            continue
        R = np.random.default_rng(700 + i)
        n = int((SURE + 2.0) * SR)
        y = dongu(f(R, n))
        y = norm(y, 0.7)
        y = signal.resample_poly(y, OUTSR, SR)
        sf.write(OUT + "koy_%s.wav" % ad, y.astype(np.float32), OUTSR, subtype="PCM_16")
        print("KOY", ad, "%.1f sn" % (len(y) / OUTSR), "tepe %.2f rms %.3f" % (np.max(np.abs(y)), np.sqrt(np.mean(y * y))))
        dinle.append(y[: int(9 * OUTSR)])
    if "--dinle" in sys.argv:
        sus = np.zeros(int(0.8 * OUTSR))
        sf.write("D:/Naruto 3D Game/_tmp/koy_ortam_dinle.wav", np.concatenate([np.concatenate([d, sus]) for d in dinle]).astype(np.float32), OUTSR, subtype="PCM_16")


if __name__ == "__main__":
    main()
