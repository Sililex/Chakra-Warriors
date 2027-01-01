# Fūton şerit genişliği (çıkış kuralı): hava şeritleri boylarına göre çok inceydi, oyunda uzaktan kayboluyordu.
# v2_kit.disa_aktar Fūton betiklerinde bunu çağırır; doğrudan çalıştırılırsa var olan fx_*.bin dosyalarına BİR KEZ uygular.
import struct, os, sys, re
import numpy as np

DOKUNMA = {"kaze_no_yaiba", "futon_fuhakujin", "kazahana_kaze_no_yaiba", "fuma_kaze_guruma", "juha_reppusho", "kujaku_senpu",
           "gufu_suika_no_jutsu", "futon_rasengan", "senpo_yoton_rasenshuriken"}   # görünmez kılıç / metal / zaten ölçüsünde
OZEL = {("futon_renkudan", "supurme"): 1.3, ("kyodai_sensu", "yay0"): 1.7, ("kyodai_sensu", "yay1"): 1.7, ("kyodai_sensu", "yay2"): 1.6}
KATI = re.compile(r"cekirdek|yaprak|yarim_|govde|kabza|kilic|tas_|kaya|goz|kum_|bilye|odak|parilti|kara$|^ic$x|parca|lob|damla|sicrama|^on$|mercek|perde$")
BICAK = re.compile(r"bicak|hilal|^yay|kesit|orak|cephe$|^orak|agiz")


def dokunulur(id_):
    return not (id_ in DOKUNMA or "rasen" in id_)


def genislet(id_, ad, P, U, I):
    """P (n,3), U (n,2), I (m,3) -> yeni P ve kat; şerit değilse aynen"""
    if not dokunulur(id_) or KATI.search(ad) or len(I) == 0:
        return P, 1.0
    a, c, d = I.T
    e1, e2 = P[c] - P[a], P[d] - P[a]
    u1, u2 = U[c] - U[a], U[d] - U[a]
    det = u1[:, 0] * u2[:, 1] - u2[:, 0] * u1[:, 1]
    ok = np.abs(det) > 1e-9
    if ok.sum() < len(I) * 0.6:
        return P, 1.0
    g = np.zeros_like(P[a])
    g[ok] = (e2 * u1[:, 0:1] - e1 * u2[:, 0:1])[ok] / det[ok][:, None]
    w = float(np.median(np.linalg.norm(g[ok], axis=1)))
    L = float(np.linalg.norm(P.max(0) - P.min(0)))
    if w < 1e-4:
        return P, 1.0
    hedef = (0.13 if BICAK.search(ad) else 0.06) * min(L, 9.0)
    kat = float(np.clip(hedef / w, 1.0, 3.0 if BICAK.search(ad) else 2.6))
    kat = OZEL.get((id_, ad), kat)
    if kat < 1.05:
        return P, 1.0
    top = np.zeros((len(P), 3)); say = np.zeros(len(P))
    for k in range(3):
        np.add.at(top, I[ok][:, k], g[ok]); np.add.at(say, I[ok][:, k], 1.0)
    yon = top / np.maximum(say, 1.0)[:, None]
    n = np.linalg.norm(yon, axis=1)
    yon *= np.minimum(1.0, 2.0 * w / np.maximum(n, 1e-9))[:, None]   # uçtaki bozuk üçgenler fırlamasın
    return P + yon * (np.clip(U[:, 1:2], 0.0, 1.0) - 0.5) * (kat - 1.0), kat


def dosya(yol, id_):
    b = bytearray(open(yol, "rb").read()); o = 4
    n = struct.unpack_from("<I", b, o)[0]; o += 4; cik = []
    for _ in range(n):
        l = struct.unpack_from("<H", b, o)[0]; o += 2; ad = b[o:o + l].decode(); o += l
        nv, ni = struct.unpack_from("<II", b, o); o += 8
        P = np.frombuffer(bytes(b[o:o + nv * 12]), "<f4").reshape(-1, 3).astype(float)
        U = np.frombuffer(bytes(b[o + nv * 40:o + nv * 48]), "<f4").reshape(-1, 2).astype(float)
        I = np.frombuffer(bytes(b[o + nv * 48:o + nv * 48 + ni * 4]), "<i4").reshape(-1, 3)
        Q, kat = genislet(id_, ad, P, U, I)
        if kat > 1.0:
            b[o:o + nv * 12] = Q.astype("<f4").tobytes(); cik.append("%s x%.1f" % (ad, kat))
        o += nv * 48 + ni * 4
    if cik:
        open(yol, "wb").write(bytes(b))
    return cik
