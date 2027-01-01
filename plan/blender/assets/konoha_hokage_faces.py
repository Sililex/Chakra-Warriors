"""Hokage kayalığı yüz anıtı: 130 m genişlik, 70 m yükseklik granit blok; yüzüne oyulmuş beş dev Kage başı.
Kaynak: refs/konoha/_sheet.jpg + _tmp/plan_ref/konoha.jpg (okra / bej dikey sütunlu kayalık, tepesi çimen + koyu yeşil ağaç
kümeleri), konoha_cliff_module_a (renk, doku, sütun / raf / çatlak dili birebir: aynı Cliff sınıfı ve M_cliff_* malzemeleri).
Başlar oyunun KENDİ Kage'leri (kanon yüz yok), stilize anime anıt oyması; her biri farklı saç + çene + kaş:
  1 diken saçlı (sivri çene, sert eğik kaş, hafif gülümseme)
  2 uzun düz saçlı (ortadan ayrık perde, ince oval çene, yumuşak kaş, yüksek elmacık)
  3 kısa saç + alın bandı (kare çene, kalın düz kaş, sıkı ağız; band plakasında oyma girdap)
  4 yaşlı, takkeli (yuvarlak çene, sarkık gür kaş, alın kırışıkları, sarkık bıyık + sivri keçi sakal, büyük kulak)
  5 arkaya toplanmış saç + topuz (açılı çene, kalkık kaş, şakak perçemleri, yanakta yara izi)
Her baş ~18 m (çene-tepe), merkezler 22 m arayla x = -44..44, çene z~43. Başlar kayaya 2,2 m oyulmuş bir nişin içinden
öne taşar (burun ucu kaya yüzünün ~4 m önünde). Yıpranma: yüzey pürüzü + çentik çukurları + iki kılcal çatlak; oluklarda
koyu gölge taşı ve yosun, göz / burun / ağız köşesi / çeneden ve tepe kenarından aşağı yağmur izleri.
Döşeme: kenarlarda (x = +-65) yüz profili konoha_cliff_module_a/b/c ile aynı (y = 0,07 z + tepe yuvarlaması), tepe z=70,
derinlik 24 m: modüllerle aynı sırada dikişsiz yan yana. Orijin = taban ön orta, z=0 (taban -3 m'ye gömülü), yüz -Y'ye bakar.
Tepe kenarı: çimen örtüsü (konoha_cliff_top dili), kenar kaya başları, çalılar, çam + yuvarlak taçlı ağaçlar.
Çarpışma: kayanın kendi mesh'i (-col), çimen (-col), ağaç gövdeleri.
"""
import sys, os, math, random, bisect
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, noise
import asset_kit as K
import _konoha_wall_kit as W

NAME = "konoha_hokage_faces"
WW, HH, DD = 130.0, 70.0, 24.0
S = 9.0                  # yarım baş yüksekliği (m): v = -1 çene, v = +1 tepe
ZC = 52.0                # baş merkezi kotu
TARGET_TRIS = 38000      # kaya yüzü (inceltme sonrası)
ss = W.smoothstep

HEADS = [
    dict(x=-44.0, hair="spiky", cw=0.24, pw=1.5, brow_s=-0.28, brow_t=1.1, eye_w=1.0, eye_h=1.0, eye_tilt=0.10,
         smile=0.9, nose=1.0, look=0.0, ear=1.0),
    dict(x=-22.0, hair="long", cw=0.20, pw=1.3, brow_s=0.06, brow_t=0.75, eye_w=1.05, eye_h=1.1, eye_tilt=0.04,
         smile=0.15, nose=0.85, look=0.0, ear=0.0),
    dict(x=0.0, hair="band", cw=0.44, pw=2.8, brow_s=-0.05, brow_t=1.5, eye_w=0.95, eye_h=0.8, eye_tilt=0.0,
         smile=-0.25, nose=1.15, look=0.0, ear=1.0),
    dict(x=22.0, hair="cap", cw=0.34, pw=2.0, brow_s=-0.35, brow_t=1.7, eye_w=0.9, eye_h=0.6, eye_tilt=-0.08,
         smile=0.3, nose=1.2, look=0.0, ear=1.25),
    dict(x=44.0, hair="tied", cw=0.30, pw=2.2, brow_s=0.22, brow_t=1.0, eye_w=1.0, eye_h=0.9, eye_tilt=0.12,
         smile=0.5, nose=1.05, look=0.0, ear=1.0),
]
SEED = 41


def g2(u, v, cu, cv, su, sv):
    a = (u - cu) / su; b = (v - cv) / sv
    e = a * a + b * b
    return math.exp(-e) if e < 12 else 0.0


def seg_dist(u, v, a, b):
    ax, ay = a; bx, by = b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((u - ax) * dx + (v - ay) * dy) / (dx * dx + dy * dy)))
    px, py = ax + dx * t, ay + dy * t
    return math.hypot(u - px, v - py), t


def groove(dist, w, depth):
    """Oluk: merkezde -depth, yarı genişlik w (normal birim)."""
    if dist > 2.5 * w:
        return 0.0
    return -depth * math.exp(-(dist / w) ** 2)


def skull_w(v, cw, pw):
    if v >= 0.3:
        t = (v - 0.3) / 0.78
        return 0.70 * math.sqrt(max(0.0, 1 - t * t))
    if v >= 0.0:
        return 0.70
    if v >= -1.0:
        return 0.70 + (cw - 0.70) * (-v) ** pw
    t = (-1.0 - v) / 0.08
    return cw * math.sqrt(1 - t * t) if t < 1 else 0.0


def skull_d(u, v, h):
    w = skull_w(v, h["cw"], h["pw"])
    if w <= 1e-4 or abs(u) >= w:
        return 0.0
    q = u / w
    d = 0.50 * (1 - q * q) ** 0.45
    d -= 0.30 * max(0.0, v - 0.4) ** 2
    return max(0.0, d)


def dome(u, v, cv, r):
    rr = math.hypot(u, v - cv) / r
    return 0.56 * math.sqrt(max(0.0, 1 - rr * rr))


def face_features(u, v, h, base):
    """Yüz kabartması (base > 0 olan deri bölgesi). Dönen: eklenecek kabartma (normal birim)."""
    ub = abs(u); r = 0.0
    old = h["hair"] == "cap"
    # alın kemiği + kaş
    r += 0.022 * g2(u, v, 0.0, 0.16, 0.45, 0.06)
    vb = 0.175 + h["brow_s"] * (ub - 0.27)
    bt = h["brow_t"]
    win = ss(0.05, 0.11, ub) * (1 - ss(0.43, 0.52, ub))
    r += 0.06 * bt * math.exp(-((v - vb) / (0.028 * bt)) ** 2) * win
    if old:          # gür kaş telleri
        r -= 0.012 * win * math.exp(-((v - vb) / 0.05) ** 2) * (0.5 + 0.5 * math.cos(ub * 95 + v * 40))
    # göz çukuru
    r -= 0.05 * g2(ub, v, 0.27, 0.03, 0.17, 0.085)
    # göz (badem: köşelerde sivrilen parabol kapak)
    du = ub - 0.27
    dv = v - (0.012 + h["eye_tilt"] * du)
    ew = 0.15 * h["eye_w"]; ehm = 0.075 * h["eye_h"]
    if abs(du) < ew * 1.5:
        eh = ehm * max(0.0, 1 - (du / ew) ** 2)
        lower = 0.62
        if abs(du) < ew:
            ve = dv / max(eh * (1.0 if dv > 0 else lower), 0.004)
            s = abs(ve)
            if s < 1:
                r -= 0.03                                     # göz küresi düzlemi
                ir = math.hypot(du - h["look"], dv * 1.15)
                if ir < 0.052:
                    r += 0.016                                # iris diski
                    r -= 0.012 * math.exp(-(ir / 0.016) ** 2)   # göz bebeği çukuru
                r += groove(abs(ir - 0.052), 0.008, 0.012)
            r += groove(abs(s - 1.0), 0.33 if dv > 0 else 0.24, 0.035 if dv > 0 else 0.022)
        # dış köşe uzantısı (çizgi gibi kapak devamı)
        if ew <= du < ew * 1.45:
            r += groove(abs(dv - 0.01), 0.012, 0.025 * (1 - (du - ew) / (ew * 0.45)))
        # üst kapak kıvrımı
        if abs(du) < ew * 0.9:
            r += groove(abs(dv - (ehm * 1.45 * (1 - (du / ew) ** 2) + 0.006)), 0.01, 0.012)
    # elmacık
    r += 0.034 * g2(ub, v, 0.37, -0.13, 0.12, 0.1) * (1.4 if h["hair"] == "long" else 1.0)
    if h["hair"] == "long":
        r -= 0.02 * g2(ub, v, 0.33, -0.42, 0.1, 0.12)
    # burun: kemer + uç + kanatlar
    ns = h["nose"]
    vt = -0.31
    if vt - 0.06 < v < 0.13:
        t = min(1.0, (0.13 - v) / (0.13 - vt))
        hgt = (0.03 + 0.12 * ns * t ** 1.3)
        if v < vt:
            hgt *= max(0.0, 1 - (vt - v) / 0.06)
        wn = 0.045 + 0.055 * t
        r += hgt * max(0.0, 1 - ub / wn) ** 0.8
    r += 0.045 * ns * g2(ub, v, 0.075, vt + 0.015, 0.04, 0.035)
    r -= 0.03 * g2(ub, v, 0.045, vt - 0.03, 0.02, 0.014)       # burun deliği gölgesi
    # dudak üstü oluğu
    r -= 0.012 * g2(u, v, 0.0, -0.42, 0.03, 0.06)
    # ağız
    vm = -0.555
    mw = 0.17
    if ub < mw * 1.25:
        cv = vm + h["smile"] * 0.35 * (u * u - 0.01)
        dist = abs(v - cv)
        fade = max(0.0, 1 - (ub / (mw * 1.1)) ** 4)
        r += groove(dist, 0.02, 0.04) * fade
        r += 0.02 * g2(u, v, 0.0, cv + 0.032, mw * 0.8, 0.022)
        r += 0.03 * g2(u, v, 0.0, cv - 0.048, mw * 0.75, 0.03)
    # dudak altı çukuru + çene
    r -= 0.015 * g2(u, v, 0.0, -0.67, 0.1, 0.03)
    r += 0.035 * g2(u, v, 0.0, -0.86, 0.13, 0.1)
    if h["cw"] > 0.4:      # kare çene köşeleri
        r += 0.025 * g2(ub, v, 0.42, -0.78, 0.08, 0.1)
    if old:
        for vw in (0.255, 0.305, 0.355):
            if ub < 0.38:
                r += groove(abs(v - (vw + 0.12 * u * u)), 0.011, 0.022) * (1 - (ub / 0.38) ** 2)
        for sg in (1,):
            d1, _ = seg_dist(ub, v, (0.09, -0.25), (0.23, -0.62))
            r += groove(d1, 0.014, 0.03)
            for k in range(3):
                d2, _ = seg_dist(ub, v, (0.44, 0.01 + 0.035 * (k - 1)), (0.53, 0.0 + 0.07 * (k - 1)))
                r += groove(d2, 0.008, 0.015)
            d3 = abs(v - (-0.085 - 0.25 * (ub - 0.27) ** 2))
            if 0.15 < ub < 0.4:
                r += groove(d3, 0.01, 0.015)
    return r


def ear(u, v, h):
    if h["ear"] <= 0:
        return 0.0
    sc = h["ear"]
    eu = abs(u) - (0.71 + 0.035 * sc); ev = v - 0.0
    e = (eu / (0.075 * sc)) ** 2 + (ev / (0.165 * sc)) ** 2
    if e >= 1:
        return 0.0
    d = 0.19 * math.sqrt(1 - e)
    if e < 0.45:
        d -= 0.07 * (1 - e / 0.45)
    return d


def hair(u, v, h, base):
    """Saç / takke / band. Dönen (kabartma veya None, tür)."""
    st = h["hair"]; ub = abs(u)
    if st == "spiky":
        cv = 0.26
        th = math.atan2(u, v - cv)
        rad = math.hypot(u, v - cv)
        if abs(th) < 2.35:
            N = 9
            ph = (th + 2.35) / 4.7 * N
            f = ph - math.floor(ph)
            tri = 1 - abs(2 * f - 1)
            r_out = 0.80 + 0.32 * tri ** 1.6 * ss(1.9, 0.9, abs(th))
            if rad < r_out and not (v < cv and ub > 0.73):
                # yüz açıklığı: perçem dişleri + favori
                pb = (u + 0.58) / 1.16 * 5
                fb = pb - math.floor(pb)
                tb = 1 - abs(2 * fb - 1)
                hl = 0.45 - 0.2 * tb ** 1.3 if ub < 0.58 else 0.45
                in_face = (v < hl and ub < skull_w(v, h["cw"], h["pw"]) * 0.96 and (ub < 0.585 or v < -0.02))
                if not in_face:
                    d = 0.58 * math.sqrt(max(0.0, 1 - (rad / (r_out + 0.06)) ** 2)) + 0.05 + 0.045 * tri
                    d -= 0.03 * (1 - tri) ** 3
                    d = max(d, base + 0.05)
                    # perçem uçları alnın üstünde öne kalkık
                    if v < 0.5 and ub < 0.58:
                        d = max(d, base + 0.06 + 0.03 * tb)
                    return d, "hair"
        return None, None
    if st == "long":
        cv = 0.3
        rad = math.hypot(u, v - cv)
        inside = False
        if v >= cv:
            inside = rad < 0.82
        else:
            inside = ub < 0.88 + 0.05 * (cv - v) and v > -1.38 + 0.04 * abs(math.sin(u * 23))
        if not inside:
            return None, None
        hl = 0.50 - 0.55 * ub ** 1.4
        sw = skull_w(v, h["cw"], h["pw"])
        in_face = v < hl and ub < sw * 0.87
        if v < -1.0 and ub < 0.5:
            return None, None          # boyun (perdelerin arası)
        if in_face:
            return None, None
        side = 0.48 * math.sqrt(max(0.0, 1 - (u / 0.97) ** 2)) * (1 - 0.18 * max(0.0, -v - 0.4))
        top = dome(u, v, cv, 0.84) + 0.02
        d = max(side, top, base + 0.05)
        ang = math.atan2(u, 1.6 - v)
        d -= 0.022 * (0.5 + 0.5 * math.cos(ang * 90)) * (1 - ss(0.55, 0.85, v))
        if v > 0.36:
            d += groove(ub, 0.02, 0.045)                  # ortadan ayrık
        return d, "hair"
    if st == "band":
        cv = 0.28
        th = math.atan2(u, v - cv)
        rad = math.hypot(u, v - cv)
        vbc = 0.385 - 0.05 * u * u
        sw = skull_w(v, h["cw"], h["pw"])
        if abs(v - vbc) < 0.07 and ub < max(sw, 0.705) + 0.02:
            q = min(1.0, ub / 0.73)
            d = 0.5 * (1 - q * q) ** 0.45 + 0.07
            if ub < 0.205 and abs(v - vbc) < 0.062:
                d += 0.045
                d += groove(min(abs(ub - 0.205), abs(abs(v - vbc) - 0.062)), 0.007, 0.02)
                pr = math.hypot(u, v - vbc)
                d += groove(abs(pr - 0.042), 0.007, 0.02)              # girdap arması
                sa = math.atan2(v - vbc, u)
                spr = pr - 0.042 * ((sa + math.pi) / (2 * math.pi))
                if pr < 0.04:
                    d += groove(abs(spr - 0.008), 0.006, 0.014)
                for su in (-0.17, 0.17):
                    for sv in (-0.038, 0.038):
                        d += 0.016 * g2(u, v, su, vbc + sv, 0.012, 0.012)
            else:
                d -= 0.01 * (0.5 + 0.5 * math.cos((v - vbc) * 60))      # bez dokusu
            return d, "band"
        if v > vbc and abs(th) < 1.95:
            r_out = 0.785 + 0.04 * (0.5 + 0.5 * math.cos(th * 15))
            if rad < r_out:
                d = 0.56 * math.sqrt(max(0.0, 1 - (rad / (r_out + 0.04)) ** 2)) + 0.05
                d += 0.02 * noise.noise(Vector((u * 18, v * 18, 3.3)))
                d -= 0.02 * (0.5 + 0.5 * math.cos(th * 34)) * ss(0.1, 0.35, rad)       # kısa kesim tutamları
                return max(d, base + 0.05), "hair"
        if 0.6 < ub < 0.73 and 0.1 < v <= vbc:
            return max(base + 0.04, 0.12), "hair"                     # kısa favori
        return None, None
    if st == "cap":
        cv = 0.3
        rad = math.hypot(u, v - cv)
        vb = 0.40 - 0.03 * u * u
        if v > vb and rad < 0.81 and ub < 0.77:
            if v < vb + 0.1:
                q = min(1.0, ub / 0.76)
                d = 0.5 * (1 - q * q) ** 0.45 + 0.11
                d += groove(abs(v - (vb + 0.1)), 0.01, 0.03)
                d += groove(abs(v - (vb + 0.05)), 0.006, 0.008)
                return d, "band"
            d = 0.56 * math.sqrt(max(0.0, 1 - (rad / 0.85) ** 2)) + 0.07
            for su in (0.0, 0.36):
                ang = math.atan2(u, v - (-0.6))
                a0 = math.atan2(su, 1.2)
                d += groove(abs(abs(ang) - a0), 0.012, 0.02)
            return max(d, base + 0.06), "band"
        kn = (u / 0.06) ** 2 + ((v - 1.09) / 0.05) ** 2
        if kn < 1:
            return 0.12 + 0.05 * math.sqrt(1 - kn), "band"
        # bıyık + keçi sakal
        if ub < 0.26:
            mc = -0.44 - 0.75 * max(0.0, ub - 0.06) ** 1.3
            th_ = 0.045 * (1 - (ub / 0.26) ** 2) + 0.012
            if abs(v - mc) < th_ and base > 0:
                d = base + 0.05 + 0.025 * (1 - abs(v - mc) / th_)
                d -= 0.012 * (0.5 + 0.5 * math.cos(ub * 120 - v * 30))
                return d, "hair"
        if -1.2 < v < -0.68:
            t = (-0.68 - v) / 0.52
            wb = 0.17 * (1 - t ** 1.6) + 0.01
            if ub < wb:
                d = max(base, 0.0) + 0.06 * (1 - t) + 0.02
                if v < -1.0:
                    d = 0.34 - 0.5 * (-1.0 - v)
                d -= 0.014 * (0.5 + 0.5 * math.cos(u * 110))
                return max(d, 0.08), "hair"
        return None, None
    if st == "tied":
        cv = 0.3
        rad = math.hypot(u, v - cv)
        hl = 0.40 + 0.07 * min(1.0, ub / 0.14) - 0.16 * ss(0.48, 0.66, ub)
        bun = (u / 0.18) ** 2 + ((v - 1.12) / 0.13) ** 2
        if bun < 1:
            d = 0.18 + 0.12 * math.sqrt(1 - bun)
            d += groove(abs(math.hypot(u, v - 1.12) - 0.07), 0.01, 0.02)
            return d, "hair"
        if abs(u) < 0.075 and 0.97 < v < 1.03:
            return 0.2, "band"
        for sg in (-1, 1):
            dl, t = seg_dist(u, v, (sg * 0.57, 0.42), (sg * 0.67, -0.32))
            wl = 0.05 * (1 - 0.5 * t)
            if dl < wl:
                d = max(base + 0.05, 0.14) + 0.02 * (1 - dl / wl)
                d -= 0.012 * (0.5 + 0.5 * math.cos(dl / wl * 6))
                return d, "hair"
        if v > hl and rad < 0.8 and ub < 0.74 and v > 0.05:
            d = 0.56 * math.sqrt(max(0.0, 1 - (rad / 0.84) ** 2)) + 0.045
            ang = math.atan2(u, v + 0.6)
            d -= 0.028 * (0.5 + 0.5 * math.cos(ang * 60))
            return max(d, base + 0.045), "hair"
        return None, None
    return None, None


def head_relief(u, v, h):
    """(kabartma, tür) normal birimde. tür: None (niş duvarı), 'skin', 'hair', 'band'."""
    base = skull_d(u, v, h)
    hd, kind = hair(u, v, h, base)
    if hd is not None:
        return hd, kind
    r = 0.0; kind = None
    if base > 0:
        r = base + face_features(u, v, h, base)
        kind = "skin"
        if h["hair"] == "tied":
            d1, _ = seg_dist(u, v, (-0.47, 0.0), (-0.22, -0.31))      # yara izi
            r += groove(d1, 0.01, 0.022) + 0.01 * math.exp(-((d1 - 0.018) / 0.008) ** 2)
    e = ear(u, v, h)
    if e > r:
        r = e; kind = "skin"
    # boyun
    nw = 0.5 if h["hair"] == "long" else 0.42
    if -1.55 < v < -0.85 and abs(u) < nw:
        nd = 0.30 * (1 - (u / nw) ** 2) ** 0.8 * ss(-1.5, -1.12, v)
        if h["hair"] == "cap" and v > -1.2 and abs(u) < 0.2:
            pass
        if nd > r:
            r = nd; kind = "skin"
    return r, kind


# ------------------------------------------------------------------ kaya + oyma alanı
ROCKS = None


def make_cliff():
    ledges = [(12.0, 1.4, -58.0, -38.0), (19.0, 1.2, 14.0, 30.0), (26.0, 1.7, -24.0, -6.0), (33.0, 1.1, 40.0, 58.0)]
    C = W.Cliff(WW, HH, DD, SEED, zb=-3.0, batter=W.CLIFF_BATTER, ledges=ledges, n_cracks=0)
    rnd = random.Random(SEED + 5)
    cr = []
    for k, xc in enumerate((-61.0, -33.0, -11.0, 11.0, 33.0, 58.0, -52.0, 3.0, 52.0)):
        za = rnd.uniform(-3, 15); zt = 71.0 if k < 6 else rnd.uniform(30, 38)
        cr.append((xc + rnd.uniform(-0.6, 0.6), rnd.uniform(0.3, 0.8) if abs(xc) < 50 else 1.4, rnd.uniform(0.4, 0.65),
                   rnd.uniform(1.0, 1.9), za, zt, k))
    C.cracks = cr
    return C


def yp(z):
    return W.CLIFF_BATTER * z + 2.2


def niche_mask(x, z, h):
    u = (x - h["x"]) / S; v = (z - ZC) / S
    sv = 1.45 if v > 0.1 else 1.6
    e = (u / 1.05) ** 2 + ((v - 0.1) / sv) ** 2
    e += 0.12 * noise.noise(Vector((x * 0.12, z * 0.12, 9.1)))
    return 1 - ss(0.82, 1.08, e)


CRACKS_HEAD = [((-29.5, 64.0), (-27.0, 40.0)), ((27.5, 64.0), (21.0, 46.0)), ((50.0, 40.0), (45.5, 58.0))]


def field(C, x, z):
    """Ön yüz noktası: (y, tür, baş, u, v). tür 0 doğal, 1 niş duvarı, 2 deri, 3 saç, 4 band."""
    yn = C.yf(x, z)
    best = None
    for h in HEADS:
        if abs(x - h["x"]) < 11.5:
            best = h
            break
    if best is None:
        return yn, 0, None, 0, 0
    M = niche_mask(x, z, best)
    if M <= 0:
        return yn, 0, best, 0, 0
    u = (x - best["x"]) / S; v = (z - ZC) / S
    y = yn + (max(yn, yp(z) + 0.25 * noise.noise(Vector((x * 0.3, z * 0.3, 2.2)))) - yn) * M
    r, kind = head_relief(u, v, best)
    t = 1
    if kind is not None and r > 0:
        r += 0.007 * noise.noise(Vector((x * 1.3, z * 1.3, 5.5)))           # yüzey pürüzü
        pit = noise.noise(Vector((x * 0.7, z * 0.7, 7.7)))
        if pit > 0.42:
            r -= 0.03 * (pit - 0.42)                                        # çentik çukurları
        for a, b in CRACKS_HEAD:
            dd, _ = seg_dist(x, z, a, b)
            if dd < 0.6:
                r -= 0.028 * math.exp(-(dd / 0.18) ** 2)
        yh = yp(z) - r * S                     # baş düz oyma düzleminden ölçülür (kaya sütun basamakları yüze geçmez)
        if yh < y:
            y = yh
            t = {"skin": 2, "hair": 3, "band": 4}[kind]
    return y, t, best, u, v


def build_rock(root, p):
    C = make_cliff()
    xs = [-WW / 2]
    while xs[-1] < WW / 2 - 1e-6:
        x = xs[-1]
        fine = any(abs(x - h["x"]) < 11.0 for h in HEADS)
        xs.append(min(WW / 2, x + (0.2 if fine else 0.6)))
    zs = [C.zb]
    while zs[-1] < HH - 1e-6:
        z = zs[-1]
        st = 0.2 if 36.0 <= z < 67.0 else (0.5 if z >= 67.0 else 1.0)
        for (zl, d, xa, xb) in C.ledges:
            if z < zl < z + st:
                st = max(0.05, zl - z) if zl - z > 0.05 else st
        zs.append(min(HH, z + st))
    print("GRID", len(xs), len(zs))
    Y = [[0.0] * len(zs) for _ in xs]
    TG = [[0] * len(zs) for _ in xs]
    bm = bmesh.new()
    F = []
    for i, x in enumerate(xs):
        col = []
        for j, z in enumerate(zs):
            fv = field(C, x, z)
            y = fv[0]
            Y[i][j] = y
            TG[i][j] = fv[1]
            col.append(bm.verts.new((x, y, z)))
        F.append(col)
    nk = 10
    T = []
    for i, x in enumerate(xs):
        yt = F[i][-1].co.y
        row = [F[i][-1]]
        for k in range(1, nk + 1):
            y = yt + (DD - yt) * k / nk
            ew = ss(0.0, 4.0, WW / 2 - abs(x))
            zz = HH + C.top_amp * noise.noise(Vector((x * 0.15, y * 0.15, C.s + 7))) * ew * min(1.0, (y - yt) / 3.0)
            row.append(bm.verts.new((x, y, zz)))
        T.append(row)
    nx, nz = len(xs), len(zs)
    for i in range(nx - 1):
        for j in range(nz - 1):
            bm.faces.new((F[i][j], F[i + 1][j], F[i + 1][j + 1], F[i][j + 1]))
        for k in range(nk):
            bm.faces.new((T[i][k], T[i + 1][k], T[i + 1][k + 1], T[i][k + 1]))
    for i, sg in ((0, -1), (nx - 1, 1)):
        x = xs[i]
        B = [bm.verts.new((x, DD, z)) for z in zs]
        for j in range(nz - 1):
            q = (F[i][j], F[i][j + 1], B[j + 1], B[j])
            if sg > 0:
                q = tuple(reversed(q))
            bm.faces.new(q)
    bk = [bm.verts.new(q) for q in ((WW / 2, DD, C.zb), (-WW / 2, DD, C.zb), (-WW / 2, DD, HH), (WW / 2, DD, HH))]
    bm.faces.new(bk)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(NAME + "_rock")
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(NAME + "_rock-col", me)
    K._link(o, root)
    print("ROCK_FINE_TRIS", len(me.polygons) * 2)
    o.data.update()
    # malzeme ince ızgarada (inceltmeden ÖNCE): oluk / çatlak / yosun / yağmur izi kesin sınırla
    LAP = [[0.0] * nz for _ in range(nx)]
    for i in range(1, nx - 1):
        for j in range(1, nz - 1):
            LAP[i][j] = Y[i][j] - (Y[i - 1][j] + Y[i + 1][j] + Y[i][j - 1] + Y[i][j + 1]) / 4.0
    streaks = make_streaks()
    mats = [p["rock"], p["rock_b"], p["rock_l"], p["crack"], p["rock"], p["streak"], p["carved"]]
    for m in mats:
        o.data.materials.append(m)
    nfront = (nx - 1) * (nz - 1)
    polys = o.data.polygons
    pi_ = 0
    for i in range(nx - 1):
        for j in range(nz - 1):
            poly = polys[pi_ * 1]
            pi_ += 1
            poly.material_index = front_mat(C, xs, zs, Y, TG, LAP, i, j, poly.normal, streaks)
            poly.use_smooth = TG[i][j] >= 2 and TG[i + 1][j + 1] >= 2
        # tepe şeridi bu sütunun ön yüz dörtgenlerinden sonra gelir
        for k in range(nk):
            polys[pi_].material_index = 4
            pi_ += 1
    for q in range(pi_, len(polys)):
        polys[q].material_index = 1
    # inceltme (eğrilik korunur: yüzler ayrıntılı kalır, düz kaya seyrekleşir)
    n0 = len(me.polygons) * 2
    md = o.modifiers.new("dec", 'DECIMATE')
    md.decimate_type = 'COLLAPSE'
    md.ratio = min(1.0, TARGET_TRIS / max(1, n0))
    md.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.modifier_apply(modifier="dec")
    print("DECIMATE", n0, "->", len(o.data.polygons))
    try:
        o.data.set_sharp_from_angle(angle=math.radians(40))
    except Exception as e:
        print("sharp", e)
    return C, o


def front_mat(C, xs, zs, Y, TG, LAP, i, j, n, streaks):
    t = max(TG[i][j], TG[i + 1][j], TG[i][j + 1], TG[i + 1][j + 1])
    x = (xs[i] + xs[i + 1]) / 2; z = (zs[j] + zs[j + 1]) / 2
    lap = max(LAP[i][j], LAP[i + 1][j], LAP[i][j + 1], LAP[i + 1][j + 1])
    mn = noise.noise(Vector((x * 0.35, z * 0.35, 4.4)))
    if t == 0:
        cf = C.crackf(x, z)
        if n.z > 0.55:
            mi = 4 if mn > 0.05 else 2
        elif cf > 0.45:
            mi = 3
        elif n.z > 0.3:
            mi = 2
        else:
            tt = C.col_tone[C.colidx(x)] + 0.35 * noise.noise(Vector((x * 0.4, z * 0.02, C.s + 9)))
            mi = 1 if tt > 0.62 else 0
    else:
        mi = {1: 1, 2: 6, 3: 0, 4: 1}[t]
        if t >= 2 and lap > 0.3 and mn > 0.0 and n.z > -0.2:
            mi = 4                                                   # derin olukta yosun
        elif t >= 2 and lap > 0.085:
            mi = 3                                                   # gölgeli oluk (göz, ağız, saç arası)
        elif t == 1 and lap > 0.35:
            mi = 4                                                   # baş ile niş duvarı birleşimi
        elif t >= 2 and n.z > 0.75 and mn > 0.3:
            mi = 4                                                   # yukarı bakan çıkıntıda yosun
    if (mi in (0, 1, 2) or (mi == 6 and z < ZC - 0.92 * S)) and in_streak(streaks, x, z):
        mi = 5
    return mi


def make_streaks():
    rnd = random.Random(SEED + 11)
    out = []
    for h in HEADS:
        src = [(0.42, -0.02), (-0.42, -0.02), (0.08, -0.34), (-0.08, -0.34), (0.17, -0.6), (-0.17, -0.6), (0.0, -1.06)]
        if h["ear"] > 0:
            src += [(0.76, -0.17), (-0.76, -0.17)]
        for (u, v) in src:
            if rnd.random() < 0.75:
                out.append((h["x"] + u * S + rnd.uniform(-0.2, 0.2), ZC + v * S, rnd.uniform(3.0, 12.0), rnd.uniform(0.25, 0.45)))
    for k in range(34):
        x = rnd.uniform(-WW / 2 + 2, WW / 2 - 2)
        out.append((x, HH - rnd.uniform(0, 1.5), rnd.uniform(8.0, 34.0), rnd.uniform(0.35, 0.9)))
    for k in range(18):
        x = rnd.uniform(-WW / 2 + 2, WW / 2 - 2)
        z = rnd.uniform(8.0, 40.0)
        out.append((x, z, rnd.uniform(4.0, 12.0), rnd.uniform(0.3, 0.7)))
    return out


def in_streak(st, x, z):
    for (sx, sz, L, w) in st:
        if sz - L < z < sz + 0.2:
            t = (sz - z) / L
            ww = w * (1 - 0.6 * t)
            xx = sx + 0.35 * math.sin(z * 0.45 + sx)
            if abs(x - xx) < ww:
                return True
    return False


# ------------------------------------------------------------------ tepe: çimen örtüsü + ağaçlar
def build_top(root, G, p, C):
    rnd = random.Random(SEED + 23)
    Sn = 2.7

    def hz(x, y):
        ew = ss(0.0, 4.0, WW / 2 - abs(x))
        z = 0.25 + ew * (0.45 * noise.noise(Vector((x * 0.12, y * 0.12, Sn))) + 0.25 * noise.noise(Vector((x * 0.4, y * 0.4, Sn + 2))))
        return z

    lip = {}
    xs = [-WW / 2 + i * 1.0 for i in range(int(WW / 1.0) + 1)]
    for x in xs:
        lip[x] = field(C, x, HH)[0]
    ys_rel = [0.9, 1.5] + [2.0 + i * 1.0 for i in range(40)]
    bm = bmesh.new()
    V = []
    for x in xs:
        row = []
        yl = lip[x]
        for k, yr in enumerate(ys_rel):
            y = yl + yr
            if y >= DD:
                y = DD
            if k == 0:
                z = HH - 1.0 + 0.3 * noise.noise(Vector((x * 0.5, 0, Sn + 4)))
            else:
                z = HH + hz(x, y) - 0.35 * (1 - ss(1.5, 4.0, yr))
            row.append(bm.verts.new((x, y, z)))
            if y >= DD:
                break
        V.append(row)
    n = min(len(r) for r in V)
    for i in range(len(xs) - 1):
        for j in range(n - 1):
            f = bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
            c = f.calc_center_median()
            f.material_index = 2 if j == 0 else (0 if noise.noise(Vector((c.x * 0.15, c.y * 0.15, Sn + 6))) > -0.15 else 1)
    me = bpy.data.meshes.new("turf"); bm.to_mesh(me); bm.free()
    for m in (p["grass"], p["grass_d"], p["soil"]):
        me.materials.append(m)
    for poly in me.polygons:
        poly.use_smooth = True
    K._link(bpy.data.objects.new(NAME + "_turf-col", me), root)

    def lip_at(x):
        return lip[min(xs, key=lambda q: abs(q - x))]
    # kenar kaya başları + çalılar
    x = -WW / 2 + 2.5; k = 0
    while x < WW / 2 - 2:
        s = rnd.uniform(0.7, 1.8)
        y = lip_at(x) + rnd.uniform(1.4, 2.6)
        W.boulder(G, p["rock"] if k % 3 else p["rock_b"], (x, y, HH + hz(x, y) - s * 0.3), s, 600 + k, flat=0.55)
        if rnd.random() < 0.45:
            xx = x + rnd.uniform(-1.5, 1.5); yy = lip_at(xx) + rnd.uniform(1.6, 3.5)
            W.shrub(G, p, (xx, yy, HH + hz(xx, yy) - 0.1), rnd.uniform(0.6, 1.1), 700 + k, n=3)
        x += rnd.uniform(6.0, 11.0); k += 1
    # ağaçlar (az: üçgen bütçesi) - yüzlerin arasında ve gerisinde
    for k, x in enumerate((-55.0, -33.0, 11.0, 34.0, 58.0)):
        y = lip_at(x) + rnd.uniform(3.0, 5.0)
        W.pine(G, p, (x, y, HH + hz(x, y) - 0.05), rnd.uniform(5.5, 8.0), 900 + k, lean=(rnd.uniform(-0.1, 0.1), -rnd.uniform(0.1, 0.25)), col=True)
    for k, x in enumerate((-48.0, -12.0, 4.0, 26.0, 50.0)):
        y = rnd.uniform(12.0, 20.0)
        W.round_tree(G, p, (x, y, HH + hz(x, y) - 0.05), rnd.uniform(7.0, 10.0), 950 + k)
    for k in range(18):
        x = rnd.uniform(-62, 62); y = lip_at(x) + rnd.uniform(1.0, 12.0)
        W.grass_tufts(G, p, (x, y, HH + hz(x, y) - 0.02), 0.8, 7, 1000 + k, h=0.45)
    # niş dibindeki çıkıntılarda (raflar) birkaç çalı
    for k, (zl, d, xa, xb) in enumerate(C.ledges[:5]):
        for q in range(2):
            x = rnd.uniform(xa + 2, xb - 2)
            W.shrub(G, p, (x, (C.yf(x, zl) + C.yf(x, zl + 0.05)) / 2, zl), rnd.uniform(0.6, 1.1), 1200 + k * 5 + q, n=3)
    # taban: düşmüş kaya blokları
    for k in range(9):
        x = rnd.uniform(-WW / 2 + 3, WW / 2 - 3); s = rnd.uniform(0.7, 2.2)
        W.boulder(G, p["rock_b"] if k % 2 else p["rock"], (x, C.yf(x, 0.5) - s * 0.9 - rnd.uniform(0, 2), s * 0.35), s, 1300 + k)


root, G = W.setup(NAME)
p = W.pal()
p["streak"] = K.mat("M_cliff_streak", (0.70, 0.57, 0.41))
p["carved"] = K.mat("M_cliff_carved", (0.83, 0.71, 0.53))
C, rock = build_rock(root, p)
build_top(root, G, p, C)
G.flush()
if os.environ.get("FACES_NOPREVIEW") != "1":
    W.preview_cliff((-85.0, 0, 0), "konoha_cliff_module_a")
    W.preview_cliff((85.0, 0, 0), "konoha_cliff_module_b")
W.finish(root, NAME, views=((0, 6), (28, 14), (-40, 22)), video=False)
for k, h in enumerate(HEADS):
    W.closeup(NAME, (h["x"], 0.0, ZC + 2.0), (0.0, -46.0, -6.0), "head%d" % (k + 1), lens=35)
W.closeup(NAME, (-11.0, 0.0, ZC), (-30.0, -42.0, 4.0), "side", lens=35)
W.closeup(NAME, (0.0, 8.0, HH), (10.0, -40.0, 18.0), "top", lens=30)
