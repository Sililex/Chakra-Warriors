"""shijima_boya.py -- veri geçişinden resim: mürekkep eskizi (eskiz) ve oyun karesine bindirilmiş alev beden (oyun). sistem python'u: python shijima_boya.py <eskiz|oyun|kilic>"""
import numpy as np, cv2, sys, os
from PIL import Image, ImageDraw, ImageFont
Y = r"D:\Naruto 3D Game\_tmp\susanoo_yeni\yeni_yon" + "\\"
BEDEN, LEVHA, KUMAS, SAC, YUZ, NAMLU, SAP, MADEN, KASK, GOZ, KEMIK, KIN = range(1, 13)
lin = lambda c: np.where(np.asarray(c, np.float32) <= .04045, np.asarray(c, np.float32) / 12.92, ((np.asarray(c, np.float32) + .055) / 1.055) ** 2.4).astype(np.float32)
srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def gur(x, y, z, t=0):
    X = np.stack([x, y, z], -1).astype(np.float32) + 200; b = np.floor(X); f = X - b; f = f * f * (3 - 2 * f); o = 0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1): h = np.sin(((b[..., 0] + i) * 127.1 + (b[..., 1] + j) * 311.7 + (b[..., 2] + k) * 74.7) % 6283.185 + t) * 43758.5453; h -= np.floor(h); o = o + h * (f[..., 0] if i else 1 - f[..., 0]) * (f[..., 1] if j else 1 - f[..., 1]) * (f[..., 2] if k else 1 - f[..., 2])
    return o.astype(np.float32)
def g2(H, W, fx, fy, t, ox=0, oy=0): yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); return gur(xx * fx + ox, yy * fy + oy, np.zeros_like(xx), t)
def oku(ad):
    d = np.load(Y + "gecis\\" + ad + ".npz"); m = d["m"]; n = d["n"].astype(np.float32); p = d["p"]; k = np.where(m, np.clip(np.round(d["v"][..., 0]), 0, 12), 0).astype(int); v = d["kam"] - p; v /= np.linalg.norm(v, axis=-1, keepdims=True) + 1e-6; c = (n * v).sum(-1); n = np.where(c[..., None] < 0, -n, n); return dict(m=m, n=n, p=p, k=k, u=d["v"][..., 1], v=d["v"][..., 2], nv=np.clip(np.abs(c), 0, 1), kem=d["kem"] if "kem" in d else np.zeros_like(m))
def alevle(kay, olcek, boy, tohum=0, egik=.25, adim=3, sivri=1.0):
    """2B alev: kaynağı kare kare yukarı taşır, taşırken gürültüyle yer; döner: güç (1 kök, 0 uç) ve birlikte taşınan doku. olcek: piksel/birim"""
    H, W = kay.shape; N = int(boy * olcek / adim); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); f = 1.0 / olcek
    e = (g2(H, W, f * 3.2, f * .55, tohum) * .62 + g2(H, W, f * 7.5, f * 1.5, tohum + 3) * .38); yan = (g2(H, W, f * .9, f * .8, tohum + 7) - .5) * 2 + (g2(H, W, f * 2.4, f * 1.6, tohum + 9) - .5) * 1.3
    ek = (.78 + 4.2 * np.clip(e - .34, 0, 1) ** 1.2 * sivri) / N; F = kay.astype(np.float32).copy(); D = g2(H, W, f * 5, f * 1.1, tohum + 11); mx, my = xx - (yan * .85 + egik) * adim * .55, yy + adim
    for _ in range(N): a = cv2.remap(F, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) - ek * 1.35; q = cv2.remap(D, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); y = a > kay; D = np.where(y, q, D); F = np.maximum(a, kay)
    return np.clip(F, 0, 1), D
def ustune(z, c, a): a = a[..., None]; return z * (1 - a) + c * a
def yapi(d):
    """malzeme çizgileri: sıra gölgesi, bağcık, su dalgası, kabza örgüsü; hepsi çarpan / parlaklık olarak"""
    k, u, v, p = d["k"], d["u"], d["v"], d["p"]; g = np.ones(k.shape, np.float32); kor = np.zeros_like(g); L = k == LEVHA; fv = v - np.floor(v); fu = u - np.floor(u)
    dv = np.abs(np.gradient(np.where(L, v, 0), axis=0)); ince = np.clip(1 - np.abs(np.gradient(np.where(L, u, 0), axis=1)) * 3, 0, 1); g = np.where(L, .62 + .55 * ss(0, .30, fv), g); g = np.where(L & (np.abs(fu - .5) < .10), g * (1 - .30 * ince), g); kor = np.where(L, ss(.86, .97, fv) * .9, kor)
    K = k == KASK; g = np.where(K, g * (.80 + .20 * ss(.05, .20, np.abs(fu - .5) * 2)), g)
    S = k == SAP; q1 = (u * 2 + v * .5); a = np.abs(((u * 2 + v) % 1) - .5) * 2; b = np.abs(((u * 2 - v) % 1) - .5) * 2; bag = np.maximum(ss(.36, .44, a), ss(.36, .44, b)); g = np.where(S, .35 + .75 * bag - .25 * (ss(.36, .5, a) * ss(.36, .5, b)), g); d["bag"] = bag
    N = k == NAMLU; dal = .30 + .055 * np.sin(v * 95) + .05 * np.sin(v * 41 + 1.3) + .03 * np.sin(v * 173); d["ha"] = N & (u < dal); d["nio"] = N & (np.abs(u - dal) < .035); d["agiz"] = N & (u < .055); d["yokote"] = N & (np.abs(v - .955) < .0012)
    return g, kor
ANA, KOR_, UCU, DER = lin((.10, .62, .58)), lin((.98, .78, .36)), lin((1.0, .95, .82)), lin((.030, .085, .105))
def alev_renk(F, D, gun=1.0):
    """ince ve koyu uç, kat kat parlayan gövde, sıcak kök"""
    kat = 1 - np.abs(2 * D - 1); kat = kat ** 3; q = np.clip(F * .85 + kat * .30, 0, 1.2); c = DER * 1.6 + (ANA * .75 - DER * 1.6) * ss(.03, .30, q)[..., None]; c = c + (ANA * 1.45 - c) * ss(.30, .62, q)[..., None]; c = c + (KOR_ * 1.05 - c) * ss(.66, .92, q)[..., None]; c = c + (UCU * 1.1 - c) * ss(.98, 1.14, q)[..., None]; return c * gun, ss(.0, .05, F) * (.62 + .36 * ss(.1, .7, q))
def maske_kes(m, p, olcek, guc, tohum):
    """dış çizgi düz değil: yukarı akan gürültüyle lif lif açılır"""
    H, W = m.shape; dt = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5) / olcek; f = 1 / olcek; e = g2(H, W, f * 9, f * 1.6, tohum) * .6 + g2(H, W, f * 21, f * 4, tohum + 5) * .4; return ss(0, .018, dt - guc * np.clip(e - .42, 0, 1)), dt
def beden(d, olcek, isik, gun, tohum=0, yuz_isik=1.0):
    m, n, p, k, nv = d["m"], d["n"], d["p"], d["k"], d["nv"]; yp, kor = yapi(d); X, Z, Yk = p[..., 0], p[..., 1], p[..., 2]; H, W = m.shape
    w = gur(X * .9, Z * .9, Yk * .55, 3) - .5; f1 = 1 - np.abs(2 * gur(X * 2.1 + w * 1.8, Z * 2.1, Yk * .50 + w * .6, 11) - 1); f2 = 1 - np.abs(2 * gur(X * 5.2 + w * 3, Z * 5.2, Yk * 1.15 + w, 17) - 1); kat = f1 ** 7 * .75 + f2 ** 8 * .55 + (f1 * f2) ** 5 * .8   # üst üste binen alev katları
    dif = np.clip((n * isik).sum(-1), 0, 1); gok = .5 + .5 * n[..., 2]; T = np.zeros(m.shape + (3,), np.float32)
    REN = {BEDEN: (.05, .13, .15), LEVHA: (.075, .21, .22), KUMAS: (.055, .15, .19), SAC: (.035, .08, .10), YUZ: (.34, .40, .37), NAMLU: (.42, .55, .55), SAP: (.06, .10, .12), MADEN: (.34, .29, .17), KASK: (.06, .17, .19), KIN: (.035, .08, .10), GOZ: (1, 1, 1)}
    for a, c in REN.items(): T[k == a] = lin(c)
    C = T * (.42 * gok + 1.25 * dif)[..., None] * yp[..., None]; ken = (1 - nv) ** 2.6; akt = np.select([k == YUZ, k == NAMLU, k == MADEN, k == SAP, k == LEVHA, k == SAC], [.10, 0, .10, .12, .50, .9], .85); C += ANA * (kat * akt * .80)[..., None] + ANA * (ken * np.where(np.isin(k, (YUZ, NAMLU, MADEN)), .15, .62))[..., None]; C += KOR_ * (np.clip(kat - .95, 0, 1) * akt * .8)[..., None]; C += (KOR_ * .55 + ANA * .25) * (kor * (.18 + .8 * f1 ** 3))[..., None]
    if d["kem"].any(): kb = cv2.GaussianBlur(d["kem"].astype(np.float32), (0, 0), olcek * .022); C += (KOR_ * .55 + ANA * .35) * (kb * np.isin(k, (LEVHA, KUMAS, BEDEN)) * (.10 + .55 * ss(.3, .9, f1)) * .50)[..., None]   # kaburga: örtünün altından kesik kesik
    Yz = k == YUZ; g = np.clip((n * np.array([.45, -.55, .70])).sum(-1), 0, 1); C = np.where(Yz[..., None], C * (.10 + .62 * g[..., None] ** 1.6) * yuz_isik, C)   # yüz çoğunlukla gölgede
    N = k == NAMLU; u = d["u"]; C = np.where(N[..., None], DER * 1.1 + C * .28, C); C = np.where(d["ha"][..., None], C + lin((.50, .72, .68)) * .55, C); C = np.where(d["nio"][..., None], C + UCU * .55, C); C = np.where((d["agiz"])[..., None], KOR_ * .5 + UCU * .75, C)
    C = np.where((k == GOZ)[..., None], UCU * 1.5, C); return C * np.where(k == GOZ, 1, gun)[..., None], kat
def tam(z, d, olcek, isik, gun=1.0, taban=.05, tohum=0, yuz_isik=1.0, hem=True):
    """z: doğrusal zemin. döner: ruh bindirilmiş resim ve ışık maskesi"""
    m, p, k = d["m"], d["p"], d["k"]; H, W = m.shape; Yk = np.where(m, p[..., 2], 99); X = p[..., 0]; C, kat = beden(d, olcek, isik, gun, tohum, yuz_isik); sert = np.isin(k, (NAMLU, SAP, MADEN, GOZ, YUZ, KIN))
    a_, dt = maske_kes(m, p, olcek, .07, tohum); a_ = np.where(sert, ss(-.01, .012, dt), a_)
    # arkada yanan: saç uçları, omuz levhalarının üstü, başlık arkası, namlu sırtı (çok ince)
    r = g2(H, W, 3.4 / olcek, 1.6 / olcek, 40 + tohum); kay = np.zeros((H, W), np.float32); ust = m & ~np.roll(m, int(.10 * olcek), 0); kay[ust & np.isin(k, (LEVHA, KUMAS, KASK)) & (Yk > 5.2)] = 1; kay *= ss(.38, .74, r); kay = np.where(m & (k == SAC) & (Yk < 9.4), .55 + .35 * r, kay); kay = np.where(m & np.isin(k, (KASK, SAC)) & (Yk > 9.5), .75 * ss(.42, .7, r), kay).astype(np.float32); F, D = alevle(kay, olcek, 1.9, 60 + tohum, .30); c, al = alev_renk(F, D, gun); z = ustune(z, c, al * .92)
    ns = m & (k == NAMLU) & (d["u"] > .93); F, D = alevle(cv2.dilate(ns.astype(np.float32), np.ones((3, 3))) * .55, olcek, .55, 71 + tohum, .5, 2, 1.5); c, al = alev_renk(F, D, gun); z = ustune(z, c, al * .75)
    # etek: aşağı indikçe katı kumaş kopar, alev dilleri kalır
    if hem:
        f = 1 / olcek; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); ek = ss(3.3, .25, Yk); ys_ = gur(X * 2.6, p[..., 1] * 2.6, Yk * .45, 23) * .65 + gur(X * 6.5, p[..., 1] * 6.5, Yk * 1.1, 29) * .35; dol = np.where(k == KUMAS, ss(-.05, .04, ys_ + .42 - ek * .74), 1); ken = np.where((k == KUMAS), ss(.16, .0, np.abs(ys_ + .42 - ek * .74)) * ss(.05, .4, ek), 0); C = C + (ANA * 1.1 + KOR_ * .55 * ek[..., None]) * ken[..., None] * gun; ic = m & (k == KUMAS) & (Yk < 3.6); C = np.where(ic[..., None], C * (1 + .5 * ek[..., None]), C); a_ = a_ * dol
        # arka taban alevi (eteğin içinden görünür)
        bx = lambda: None; tb = np.zeros((H, W), np.float32); et = m & (k == KUMAS) & (Yk < .75); cols = np.where(et.any(0))[0]
        if len(cols):
            x0, x1 = cols[0], cols[-1]; yb = np.where(et.any(1))[0][-1]; cx, hw = (x0 + x1) / 2, (x1 - x0) / 2; el = ((xx - cx) / (hw * 1.06)) ** 2 + ((yy - yb + .10 * olcek) / (hw * .20)) ** 2; tb = np.where(el < 1, 1, 0).astype(np.float32) * (.35 + .65 * ss(.35, .65, g2(H, W, 2.2 * f, .8 * f, 90 + tohum)))
        F, D = alevle(tb, olcek, 3.0, 80 + tohum, .12, 3, 1.25); F0 = np.where(yy > yb - .02 * olcek, F * ss(.06 * olcek, 0, yy - yb), F); c, al = alev_renk(F0 * .9, D, gun); z = ustune(z, c, al * .93)
    z = ustune(z, C, a_ * np.where(sert, 1, .965))
    if hem and len(cols):   # önde birkaç ayrı dil
        on = tb * (ss(.52, .66, g2(H, W, 3.1 * f, .1 * f, 97 + tohum))) * (yy > yb - .12 * olcek); F, D = alevle(on, olcek, 1.7, 88 + tohum, .1, 3, 1.4); F = F * ss(.05 * olcek, 0, yy - yb); c, al = alev_renk(F, D, gun); z = ustune(z, c, al * .95)
    gz = (k == GOZ).astype(np.float32)
    if gz.any(): b = cv2.GaussianBlur(gz, (0, 0), max(1, olcek * .018)); z = z + (KOR_ * .8)[None, None] * np.minimum(b * .55, .5)[..., None]
    return z
def yazi(im, yer, s, b, c, ad="yumin.ttf"):
    try: f = ImageFont.truetype("C:/Windows/Fonts/" + ad, b)
    except Exception: f = ImageFont.truetype("C:/Windows/Fonts/georgia.ttf", b)
    ImageDraw.Draw(im).text(yer, s, font=f, fill=c, anchor="mm")
def kaydet(a, ad, etiket=None):
    im = Image.fromarray((np.clip(srgb(a), 0, 1) * 255 + .5).astype(np.uint8))
    for e in etiket or []: yazi(im, *e)
    im.save(Y + ad); print(ad, im.size)
def kagit(H, W): a = .93 - .035 * g2(H, W, .004, .004, 1) - .025 * g2(H, W, .3, .05, 2) - .012 * g2(H, W, .8, .8, 3); return a[..., None] * np.array([1, .985, .95], np.float32)
def murekkep(d, olcek, tohum, yuz=False):
    """mürekkep lekesi: siluet dolu, içeride yalnız birkaç ton; etek ve saç fırça gibi açılır. döner: sRGB kağıt üstü"""
    m, n, p, k, nv = d["m"], d["n"], d["p"], d["k"], d["nv"]; H, W = m.shape; P = kagit(H, W); yp, kor = yapi(d); X, Yk = p[..., 0], np.where(m, p[..., 2], 99); g = np.clip((n * np.array([.55, -.35, .75])).sum(-1), 0, 1); su = g2(H, W, 3 / olcek, 3 / olcek, 50) - .5; ton = np.full((H, W), .10, np.float32) + .05 * su
    ac = {LEVHA: .30, KUMAS: .24, BEDEN: .10, SAC: .05, YUZ: .86, NAMLU: .80, SAP: .16, MADEN: .42, KASK: .20, KIN: .07}
    for a, c in ac.items(): ton = np.where(k == a, .07 + (c - .07) * (ss(.10, .95, g + su * .25) if a != NAMLU else .8) * (yp if a in (LEVHA, SAP, KASK) else 1), ton)
    ton = np.where((k == LEVHA) & (kor > .5), .03, ton); ton = np.where(d["ha"], .93, ton); ton = np.where(d["nio"], .62, ton)
    if (k == YUZ).any(): ton = np.where(k == YUZ, .10 + .72 * ss(.40, .98, g) * (1 if yuz else 1.1), ton)
    a, dt = maske_kes(m, p, olcek, .035, tohum); sert = np.isin(k, (NAMLU, SAP, MADEN, GOZ, YUZ, KIN)); a = np.where(sert, ss(-.01, .010, dt), a); ek = ss(2.9, .1, Yk); ys_ = gur(X * 2.6, p[..., 1] * 2.6, Yk * .40, 23) * .6 + gur(X * 8, p[..., 1] * 8, Yk * .9, 29) * .4; a = a * np.where(k == KUMAS, ss(-.02, .05, ys_ + .40 - ek * .78), 1)
    r = g2(H, W, 3.4 / olcek, 1.6 / olcek, 40 + tohum); ust = m & ~np.roll(m, int(.08 * olcek), 0); ky = np.where(ust & np.isin(k, (LEVHA, KUMAS, KASK)) & (Yk > 5), ss(.42, .74, r), 0).astype(np.float32); ky = np.where((k == SAC) & m, .8 * ss(.36, .62, r), ky); ky = np.where((k == KUMAS) & (Yk < .7), .4 + .6 * ss(.4, .7, r), ky).astype(np.float32); F, D = alevle(ky, olcek, 1.5, 60 + tohum, .3); al = ss(0, .03, F) * (.22 + .42 * F + .30 * (1 - np.abs(2 * D - 1)) ** 3); P = P * (1 - al[..., None] * np.array([.80, .74, .70])); P = P * (1 - a[..., None]) + (ton[..., None] * np.array([.93, .97, 1.0])) * a[..., None]
    P = np.where((k == GOZ)[..., None], np.array([1, .86, .50]), P); return np.clip(P, 0, 1).astype(np.float32)
if __name__ == "__main__":
    for is_ in sys.argv[1:]:
        if is_ == "eskiz":
            S = []; B = []
            for t in (1, 2, 3):
                o = 1500 / ((2 * 46 * np.tan(np.radians((20, 16.5, 17.5)[t - 1] / 2)))); d = oku("on%d" % t); S.append(murekkep(d, o, t)); d = oku("yuz%d" % t); B.append(murekkep(d, 1100 / (2 * 9.5 * np.tan(np.radians(15.5 / 2))), t, True))
            a = np.vstack([np.hstack(S), np.hstack(B)]); im = Image.fromarray((a * 255).astype(np.uint8))
            for i, s in enumerate(("1", "2", "3")): yazi(im, (1100 * i + 70, 80), s, 72, (40, 40, 44))
            im = im.resize((im.width * 2 // 3, im.height * 2 // 3), Image.LANCZOS); im.save(Y + "SHIJIMA_eskizler_v2.png"); print(im.size)
        if is_.startswith("oyun"):
            t = is_[4:] or "1"; src = Image.open(r"D:\Naruto 3D Game\Ekran görüntüleri\2026-12-20_harita\OYUN_konoha_cevresi_once.png").convert("RGB").crop((0, 1154, 960, 1670)); a = np.array(src); a[:52, :170] = a[:52, 170:340][:, ::-1]; O = 2; a = np.array(Image.fromarray(a).resize((960 * O, 516 * O), Image.LANCZOS)); z = lin(a / 255.); H, W = z.shape[:2]
            d = oku("oyun" + t); s0 = 1600 / (2 * 27 * np.tan(np.radians(35.6 / 2))); s = 26.0 * O / s0; h = int(1600 * s); q = {}
            for kk, v in d.items(): q[kk] = np.zeros((H, W) + v.shape[2:], v.dtype)
            yy, xx = np.mgrid[0:H, 0:W]; et = d["m"] & (d["p"][..., 2] < .3); fy = np.where(et.any(1))[0][-1]; fx = 800; gx, gy = 545 * O, 352 * O; sy = np.round((yy - gy) / s + fy).astype(int); sx = np.round((xx - gx) / s + fx).astype(int); ok = (sy >= 0) & (sy < 1600) & (sx >= 0) & (sx < 1600)
            for kk, v in d.items(): q[kk][ok] = v[sy[ok], sx[ok]]
            ol = 26.0 * O; U = lambda dx, dy: ((xx - gx) / (dx * ol)) ** 2 + ((yy - gy + .05 * ol) / (dy * ol)) ** 2
            yer = (yy > gy - 1.6 * ol); r = g2(H, W, 1.3 / ol, 4.0 / ol, 5); kav = ss(1.0, .35, U(4.1, .85) + (r - .5) * .9) * yer; z = z * (1 - .82 * kav[..., None]) + lin((.10, .075, .06)) * .5 * kav[..., None]   # basık, kavrulmuş toprak
            cat = np.abs(2 * g2(H, W, 2.2 / ol, 6 / ol, 9) - 1); z = z + KOR_ * (ss(.07, .0, cat) * ss(.25, .9, kav) * .55)[..., None]; hal = np.exp(-U(8.0, 2.6) * .9) * (yy > 224 * O); z = z * (1 + hal[..., None] * np.array([.10, .75, .80]) * .9)   # çevreye düşen ışık (ağaçlar da)
            gol = np.exp(-(((xx - gx + 3.2 * ol) / (4.2 * ol)) ** 2 + ((yy - gy - .55 * ol) / (.55 * ol)) ** 2) * 1.6) * (yy > gy - .3 * ol); z = z * (1 - .45 * gol[..., None])
            z = tam(z, q, ol, np.array([.62, -.42, .66]), 1.0, tohum=int(t)); rg = np.random.default_rng(4); L = np.zeros((H, W), np.float32)
            for _ in range(130): x = gx + rg.normal() * 2.6 * ol; y = gy - abs(rg.normal()) * 4.5 * ol; l = rg.uniform(1, 4); cv2.line(L, (int(x), int(y)), (int(x + rg.normal() * 2), int(y - l)), float(rg.uniform(.4, 1)), 1, cv2.LINE_AA)
            z = z + KOR_ * (L * .9)[..., None]; hv = z * .965 + lin((.42, .60, .78)) * .035; z = np.where((ss(0, 1, U(3, 13)) < 1)[..., None], hv, z); kaydet(z, "SHIJIMA_oyun_uzerinde%s_v2.png" % ("" if t == "1" else "_" + t))
        if is_ == "kilic":
            def par(ad, o, tb):
                d = oku(ad); H, W = d["m"].shape; z = np.full((H, W, 3), 1, np.float32) * lin((.70, .72, .72)) * (1 - .10 * np.linspace(0, 1, H)[:, None, None]); kk = d["k"]; C, _ = beden(d, o, np.array([.35, -.60, .70]), 1.0); yp, _k = yapi(d); g = np.clip((d["n"] * np.array([-.3, -.75, .55])).sum(-1), 0, 1); mad = (kk == MADEN); C = np.where(mad[..., None], lin((.36, .33, .25)) * (.35 + 1.2 * g[..., None] + 1.6 * np.clip((d['n'] * np.array([-.55, -.45, .70])).sum(-1), 0, 1)[..., None] ** 9) * (.86 + .28 * g2(H, W, .05, .05, 6)[..., None]) + ANA * ((1 - d["nv"]) ** 3 * .35)[..., None], C); sp = kk == SAP; C = np.where((sp & (d["bag"] < .5))[..., None], KOR_ * .32 + ANA * .10, C); C = np.where((sp & (d["bag"] >= .5))[..., None], lin((.10, .19, .22)) * (.15 + 1.2 * g[..., None]) * yp[..., None], C); ns = d["m"] & (kk == NAMLU) & (d["u"] > .93)
                if tb: F, D = alevle(ns.astype(np.float32) * .6, o, .42, 7, .7, 2, 1.7); c, al = alev_renk(F, D); z = ustune(z, c, al * .8)
                a = cv2.GaussianBlur(d["m"].astype(np.float32), (0, 0), .8); return ustune(z, C, np.where(d["m"], np.clip(a * 1.3, 0, 1), 0))
            a = par("kilic", 2400 / (2 * 30 * np.tan(np.radians(19.4 / 2))), True); b = par("kabza", 2400 / (2 * 6.2 * np.tan(np.radians(27 / 2))), False); im = np.vstack([a, b]); kaydet(im, "SHIJIMA_kilic_v2.png")
