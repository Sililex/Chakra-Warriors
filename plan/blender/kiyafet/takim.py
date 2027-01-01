"""Takım çatısı: parçaları toplar, boyar, sadeleştirir, ağırlıklandırır, dinlenme duruşuna döndürür, kadın gövdeye oturtur, glb yazar."""
import os, json, struct, subprocess, sys
import numpy as np
from scipy.spatial import cKDTree
import kit as K, parca as P
from kit import ss, nrm, TMP, hexc
BL = K.ROOT + r"\tools\ext\blender-4.2.9-windows-x64\blender.exe"; BU = os.path.dirname(os.path.abspath(__file__))


def bellek():
    import ctypes
    class P_(ctypes.Structure): _fields_ = [("cb", ctypes.c_uint32), ("pf", ctypes.c_uint32)] + [(k, ctypes.c_size_t) for k in ("tepe", "ws", "a", "b", "c", "d", "e", "g")]
    p = P_(); p.cb = ctypes.sizeof(P_); f = ctypes.windll.psapi.GetProcessMemoryInfo; f.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32]; h = ctypes.windll.kernel32.GetCurrentProcess; h.restype = ctypes.c_void_p; f(h(), ctypes.byref(p), p.cb); return p.tepe // 2 ** 20


def blender(betik, *a):
    r = subprocess.run([BL, "-b", "-t", "2", "--python", os.path.join(BU, betik), "--", *a], capture_output=True, text=True, errors="replace")
    s = [l for l in r.stdout.splitlines() if any(k in l for k in ("Error", "Traceback", "SIM", "SADE", "CEK"))]; print("\n".join(s), flush=True)
    if not any("_OK" in l for l in s): print(r.stdout[-1500:], r.stderr[-1500:]); raise SystemExit("blender " + betik)


def boya(v, f, renk, cukur=1.0, leke=0.05, olcek=0.10, yum=6, e0=0.0011, gloss=0.0, astar=None, ast=None, toz=None, tohum=0):
    """boyalı 3 ton: çukur koyu + soğuk, sırt açık + ılık; iri yumuşak lekeler"""
    r = np.asarray(renk, float); r = np.tile(r, (len(v), 1)) if r.ndim == 1 else r.copy(); e = K.egrilik(v, f, yum) / e0; L = K.komsu(f, len(v))
    for _ in range(2): e = L @ e
    ko = 0.16 * ss(0.25, 0.60, e) + 0.17 * ss(0.95, 1.5, e); ac = 0.11 * ss(0.35, 0.8, -e); g = K.gur(v + tohum * 3.7, olcek) * 0.65 + K.gur(v + 9 + tohum, olcek * 0.45) * 0.35; l = leke * (ss(0.05, 0.22, g) - ss(0.05, 0.22, -g))
    k = cukur * ko[:, None] * np.array([1.0, 0.98, 0.80]); r = r * (1 - k) * (1 + cukur * ac[:, None] * np.array([1.05, 1.0, 0.85])) * (1 + l[:, None])
    if ast is not None: a = (ast > 0.6)[:, None]; r = np.where(a, np.asarray(astar if astar is not None else np.asarray(renk) * 0.55), r)
    if toz is not None: y0, y1, c, m = toz; q = (m * ss(y1, y0, v[:, 1] + 0.03 * K.gur(v, 0.05)))[:, None]; r = r * (1 - q) + np.asarray(c) * q
    return np.c_[np.clip(r, 0, 1), np.full(len(v), gloss)]


class Takim:
    def __init__(s, no, ad, baslik, poz=None):
        s.no, s.ad, s.baslik = no, ad, baslik; s.G = K.Govde("m"); s.poz = poz or K.durus(); s.M = s.G.mat(s.poz); s.v, s.n = K.lbs(s.G.v, s.G.W, s.M, s.G.n); s.p = []; s.ek = []
        d = s.G.d; yv, yn = K.lbs(d["y_v"], s.G.WY, s.M, nrm(d["y_n"])); s.cv = np.concatenate([s.v, yv]); s.cf = np.concatenate([s.G.f, d["y_f3"] + len(s.v)]); s.W = np.concatenate([s.G.W, s.G.WY]).astype(np.float32); s.Y = K.Yuzey(s.cv, s.cf, np.concatenate([s.n, yn]))        # gövde + yüz: boyun önünde delik kalmasın
        s.bas = (s.M @ np.c_[s.G.bas, np.ones(len(s.G.bas))][:, :, None])[:, :3, 0]; s.simg = {}
    def b(s, k): return s.bas[s.G.i(k)]
    def d(s, p, k=6):
        """işaretli uzaklık + kol / bacak payı"""
        if len(p) > 20000: r = [s.d(p[b:b + 20000], k)[:2] for b in range(0, len(p), 20000)]; return np.concatenate([q[0] for q in r]), np.concatenate([q[1] for q in r]), None
        if not hasattr(s, "kolw"): s.kolw = sum(s.W[:, s.G.i(x + "_" + y)] for x in ("kol", "onkol", "el") for y in "lr")
        d, fi, w = s.Y.isaretli(p, k); return d, s.Y.al(s.kolw, fi, w), None
    def yanli(s, v, f, g, tur=22):
        """ağırlık yalnız kendi tarafındaki bacaktan (g=+1 sol, -1 sağ, 0 ikisi); karşı bacağın payı kalçaya"""
        W = K.agirlik(v, f, s.Y, s.W, 2); hp = s.G.i("kalca")
        for y, e in (("l", 1), ("r", -1)):
            if g and e != g:
                for b in ("uyluk_", "baldir_"): W[:, hp] += W[:, s.G.i(b + y)]; W[:, s.G.i(b + y)] = 0
            else:                                                                                     # levha sert: uyluk payı üstte az, etekte çok; baldır yok
                u, bl = s.G.i("uyluk_" + y), s.G.i("baldir_" + y); k = 0.25 + 0.65 * ss(0.98, 0.80, v[:, 1]); t = W[:, u] + W[:, bl]; W[:, bl] = 0; W[:, u] = t * k; W[:, hp] += t * (1 - k)
        L = K.komsu(f, len(v))
        for _ in range(tur): W = 0.5 * W + 0.5 * (L @ W)
        return W / W.sum(1, keepdims=True)
    def ekle(s, ad, v, f, c, W=None, hedef=None, tur=12, uv=8.0, kay=None):
        """kay: ağırlığı alınacak kumaş (Yuzey, W)"""
        if W is None:
            if kay is not None: Yk, Wk = kay; _, fi, w, _ = Yk.yakin(v); W = Yk.al(Wk, fi, w)
            else: W = K.agirlik(v, f, s.Y, s.W, tur)
        s.p.append(dict(ad=ad, v=v, f=f, c=c, W=W, n=K.normaller(v, f), hedef=hedef, uv=uv))
    def kemik(s, ad, ebeveyn, pos): s.ek.append((ad, ebeveyn, np.asarray(pos, float))); return len(s.G.ad) + len(s.ek) - 1
    def sim_ekle(s, ad, v, f, pin, rest=None, carp=None, buyu=None, **par):
        s.simg.update({ad + "_v": v, ad + "_f": f, ad + "_pin": pin, ad + "_par": json.dumps(par)}); s.simg.setdefault("l", []).append(ad)
        if rest is not None: s.simg[ad + "_rest"] = rest
        if carp is not None: s.simg[ad + "_carp_v"], s.simg[ad + "_carp_f"] = carp
    def sim(s, taze=True):
        a, b = (os.path.join(TMP, "k%d_%s.npz" % (s.no, x)) for x in ("sg", "sc"))
        if taze or not os.path.exists(b):
            g = dict(s.simg); g["adlar"] = np.array(g.pop("l")); np.savez(a, govde_v=s.cv, govde_f=s.cf, **g); blender("sim.py", a, b)
        O = np.load(b); return {k: O[k] for k in O.files}
    def bitir(s):
        a, b = (os.path.join(TMP, "k%d_%s.npz" % (s.no, x)) for x in ("dg", "dc")); D = {"adlar": []}
        for i, p in enumerate(s.p):
            if p["hedef"] and p["hedef"] < len(p["v"]): k = "p%d" % i; D["adlar"].append(k); D[k + "_v"], D[k + "_f"], D[k + "_hedef"] = p["v"], p["f"], p["hedef"]
        D["adlar"] = np.array(D["adlar"]); np.savez(a, **D); blender("sade.py", a, b); O = np.load(b); V, N, F, C, W, U, nv = [], [], [], [], [], [], 0; nb = len(s.G.ad) + len(s.ek)
        for i, p in enumerate(s.p):
            v, f, n, c, w = p["v"], p["f"], p["n"], p["c"], p["W"]
            if "p%d_v" % i in O.files:
                Yh = K.Yuzey(v, f, n); v2, f2 = O["p%d_v" % i], O["p%d_f" % i]; _, fi, bw, _ = Yh.yakin(v2, 14); n2 = nrm(Yh.al(n, fi, bw)); g = K.normaller(v2, f2); n2 = np.where(((n2 * g).sum(1) < 0.2)[:, None], g, n2); v, f, n, c, w = v2, f2, n2, Yh.al(c, fi, bw), Yh.al(w, fi, bw)
            if w.shape[1] < nb: w = np.c_[w, np.zeros((len(w), nb - w.shape[1]))]
            ax = np.abs(n).argmax(1); uv = np.where((ax == 0)[:, None], v[:, [2, 1]], np.where((ax == 1)[:, None], v[:, [0, 2]], v[:, [0, 1]])) * p["uv"]
            print("  %-14s %6d" % (p["ad"], len(v))); V.append(v); N.append(n); F.append(f + nv); C.append(c); W.append(K.dort(w)); U.append(uv); nv += len(v)
        v, n, f, c, W, uv = (np.concatenate(q) for q in (V, N, F, C, W, U)); M = np.concatenate([s.M, np.stack([s.M[pi] for _, pi, _ in s.ek])]) if s.ek else s.M; ebv = [pi for _, pi, _ in s.ek]
        Mk = list(s.M)
        for _, pi, _ in s.ek: Mk.append(Mk[pi])
        r, rn = K.lbs(v, W, np.stack(Mk), n, True); print("TAKIM", s.no, s.ad, "köşe", len(v), "üçgen", len(f)); gz = s.gizle(v, f, n); s.cik = dict(v=r, n=rn, f=f, c=c, W=W, uv=uv)
        ekb = [(a_, pi, (np.linalg.inv(Mk[pi]) @ np.r_[p_, 1])[:3]) for a_, pi, p_ in s.ek]
        print("TEPE BELLEK MB", bellek()); np.savez(os.path.join(TMP, "k%d_son.npz" % s.no), v=r, n=rn, f=f, c=c, W=W, uv=uv, gizle=gz, ek_ad=np.array([e[0] for e in ekb]), ek_eb=np.array([e[1] for e in ekb], int), ek_p=np.array([e[2] for e in ekb]).reshape(-1, 3), ad=s.ad, baslik=s.baslik)
    def gizle(s, v, f, n, uzak=0.10):
        """kumaşın örttüğü ten köşeleri: normal yönünde kumaşa çarpanlar; açıklıktan 2 halka içerisi görünür kalır"""
        Yk = K.Yuzey(v, f, n); d = nrm(s.n); t, _, _ = Yk.isin(s.v - d * 0.012, d, uzak); ort = np.isfinite(t); L = K.komsu(s.G.f, len(s.v)); A = (L > 0)
        if hasattr(s, "zorla"): ort |= s.zorla(s.v)
        yv = cKDTree(s.v); cift = yv.query(s.v, 4, distance_upper_bound=1e-5)[1]                       # dikiş yerindeki eş köşeler aynı karar
        for _ in range(2):
            ac = ~ort; ac = ac | (A @ ac.astype(float) > 0); ort = ~ac
            for k in range(1, 4): m = cift[:, k] < len(s.v); ort[m] &= ort[cift[m, k]]
        if hasattr(s, "zorla"): ort |= s.zorla(s.v)
        print("  gizlenen ten köşesi", ort.sum(), "/", len(ort)); return ort


def disari(v, Y, pay, yum=None, f=None):
    """alttaki katmana pay'den yakın köşeyi dışarı iter"""
    for _ in range(2):
        q, fi, w, _ = Y.yakin(v); n = nrm(Y.al(Y.n, fi, w)); d = ((v - q) * n).sum(1); v = v + n * np.maximum(pay - d, 0)[:, None]
    return v


def yukle(no): d = np.load(os.path.join(TMP, "k%d_son.npz" % no), allow_pickle=False); return {k: d[k] for k in d.files}


def kadina(T):
    """erkek dinlenme duruşundan kadın gövdesine: iki gövde aynı dokumalı (uv eş) → yer değiştirme alanı"""
    m, k = K.Govde("m"), K.Govde("f"); i = cKDTree(k.uv).query(m.uv)[1]; D = k.v[i] - m.v; t = cKDTree(m.v); d, j = t.query(T["v"], 64, workers=1); s = np.maximum(d[:, :1] * 0.6, 0.024); w = np.exp(-(d / s) ** 2 / 2); w /= w.sum(1, keepdims=True); G = (D[j] * w[..., None]).sum(1)
    L = K.komsu(T["f"], len(G))
    G = G.astype(float)
    v = T["v"] + G; Y = K.Yuzey(k.v, k.f, k.n); Ym = K.Yuzey(m.v, m.f, m.n); dm = Ym.isaretli(T["v"], 8)[0]; q, fi, w, _ = Y.yakin(v); n = nrm(Y.al(Y.n, fi, w)); dk = ((v - q) * n).sum(1); hed = np.minimum(dm, 0.02) * 0.9; it = np.where((dm > 0) & (dm < 0.10), np.maximum(hed - dk, 0), 0)
    # itme bütün katmanlara birlikte uygulanır (yoksa biye / kemer altındaki kumaşa gömülür)
    say = np.nonzero(it > 1e-4)[0]
    if len(say):
        ti = cKDTree(T["v"][say]); dd, jj = ti.query(T["v"], min(48, len(say)), distance_upper_bound=0.06, workers=1); g_ = np.where(np.isfinite(dd), it[say][np.minimum(jj, len(say) - 1)] * np.exp(-(np.where(np.isfinite(dd), dd, 1) / 0.028) ** 2 / 2), 0); it = np.maximum(it, g_.max(1))
        for _ in range(3): it = np.maximum(it, L @ it)
    v = v + n * it[:, None]; R = dict(T); R["v"] = v; R["n"] = K.normaller(v, T["f"]); g = (R["n"] * T["n"]).sum(1); R["n"] = nrm(R["n"] * 0.3 + T["n"] * 0.7); jj = cKDTree(m.uv).query(k.uv)[1]; R["gizle"] = T["gizle"][jj]
    if len(T["ek_p"]): d, j = t.query(T["ek_p"], 40); w = np.exp(-(d / (d[:, :1] * 0.9 + 0.01)) ** 2 / 2); w /= w.sum(1, keepdims=True); R["ek_p"] = T["ek_p"] + (D[j] * w[..., None]).sum(1)
    return R, k


def tam_mat(G, T, poz, kay=(0, 0, 0), ekp=None):
    M = list(G.mat(poz, kay)); ekp = ekp or {}
    for i, (a, pi, p) in enumerate(zip(T["ek_ad"], T["ek_eb"], T["ek_p"])):
        R = ekp.get(str(a), np.eye(3)); L = np.eye(4); L[:3, :3] = R; L[:3, 3] = p - R @ p; M.append(M[pi] @ L)
    return np.stack(M)


def glb_yaz(no, cins, T, yol):
    """özgün iskelet düğümleri + tek örgü + tek malzeme; köşe rengi, uv, 4 kemik"""
    from govde import oku, dunya
    J, B, acc = oku(os.path.join(K.ROOT, "godot", "assets", "vrm", {"m": "masc", "f": "fem"}[cins] + "_vroid.glb")); N = [{k: v for k, v in n.items() if k in ("name", "translation", "rotation", "scale", "children")} for n in J["nodes"]]; S = J["skins"][1]; jn = list(S["joints"]); ibm = acc(S["inverseBindMatrices"]).reshape(-1, 16).astype("<f4")
    Mw, par = dunya(J); don = np.array([-1.0, 1, -1]); eski = [i for i, n in enumerate(J["nodes"]) if "mesh" in n]
    for n in N: n["children"] = [c for c in n.get("children", []) if c not in eski]; n.pop("children") if not n["children"] else None
    G = K.Govde(cins); ekn = []
    for a, pi, p in zip(T["ek_ad"], T["ek_eb"], T["ek_p"]):
        pn = jn[pi] if pi < len(G.ad) else ekn[pi - len(G.ad)][0]; pw = G.bas[pi] if pi < len(G.ad) else ekn[pi - len(G.ad)][1]; N.append({"name": str(a), "translation": [float(x) for x in (p - pw) * don]}); N[pn].setdefault("children", []).append(len(N) - 1); ekn.append((len(N) - 1, p)); m = np.eye(4); m[:3, 3] = -p * don; jn.append(len(N) - 1); ibm = np.concatenate([ibm, m.T.reshape(1, 16).astype("<f4")])
    v = (T["v"] * don).astype("<f4"); n = (T["n"] * don).astype("<f4"); W = T["W"]; i4 = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, i4, 1); w4 = np.round(w4 / w4.sum(1, keepdims=True) * 65535); w4[:, 0] += 65535 - w4.sum(1); i4 = np.where(w4 > 0, i4, 0)
    c = T["c"]; lin = np.where(c[:, :3] <= 0.04045, c[:, :3] / 12.92, ((c[:, :3] + 0.055) / 1.055) ** 2.4); cc = np.round(np.c_[lin, c[:, 3]] * 65535).astype("<u2"); bl, bv, ac = [], [], []; off = 0
    def ek(a, ct, tp, tg, nor=False, mm=False):
        nonlocal off
        b = a.tobytes(); b += b"\0" * (-len(b) % 4); bl.append(b); bv.append({"buffer": 0, "byteOffset": off, "byteLength": a.nbytes, **({"target": tg} if tg else {})}); off += len(b); A = {"bufferView": len(bv) - 1, "componentType": ct, "count": len(a), "type": tp}
        if nor: A["normalized"] = True
        if mm: A["min"], A["max"] = a.min(0).tolist(), a.max(0).tolist()
        ac.append(A); return len(ac) - 1
    at = {"POSITION": ek(v, 5126, "VEC3", 34962, mm=True), "NORMAL": ek(n, 5126, "VEC3", 34962), "TEXCOORD_0": ek(T["uv"].astype("<f4"), 5126, "VEC2", 34962), "COLOR_0": ek(cc, 5123, "VEC4", 34962, True), "JOINTS_0": ek(i4.astype("<u2"), 5123, "VEC4", 34962), "WEIGHTS_0": ek(w4.astype("<u2"), 5123, "VEC4", 34962, True)}
    ix = ek(T["f"].astype("<u4").reshape(-1), 5125, "SCALAR", 34963); ib = ek(ibm, 5126, "MAT4", None); png = open(os.path.join(TMP, "kumas_firca.png"), "rb").read(); png += b"\0" * (-len(png) % 4); bv.append({"buffer": 0, "byteOffset": off, "byteLength": len(png)}); bl.append(png); off += len(png)
    N.append({"name": "Kiyafet", "mesh": 0, "skin": 0}); kok = J["scenes"][0]["nodes"]; kok = [k for k in kok if k not in eski] + [len(N) - 1]
    D = {"asset": {"version": "2.0", "generator": "kiyafet kiti"}, "scene": 0, "scenes": [{"nodes": kok}], "nodes": N, "skins": [{"inverseBindMatrices": ib, "joints": jn, "skeleton": S.get("skeleton", jn[0])}], "meshes": [{"name": str(T["ad"]), "primitives": [{"attributes": at, "indices": ix, "material": 0}]}], "materials": [{"name": "kiyafet_" + str(T["ad"]), "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0.0, "roughnessFactor": 0.9}}], "textures": [{"source": 0, "sampler": 0}], "samplers": [{"wrapS": 10497, "wrapT": 10497, "magFilter": 9729, "minFilter": 9987}], "images": [{"bufferView": len(bv) - 1, "mimeType": "image/png"}], "buffers": [{"byteLength": off}], "bufferViews": bv, "accessors": ac}
    j = json.dumps(D, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4); g = b"".join(bl); open(yol, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(g)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(g), 0x004E4942) + g); print("GLB", yol, os.path.getsize(yol) // 1024, "KB")


def firca():
    """dikişsiz boyalı fırça dokusu (ortalama beyaza yakın): kumaşa çarpılır"""
    from PIL import Image
    yol = os.path.join(TMP, "kumas_firca.png"); rs = np.random.RandomState(5); n = 512; x = rs.randn(n, n)
    from scipy.ndimage import gaussian_filter as gf
    a = gf(x, (2.0, 26), mode="wrap"); b = gf(rs.randn(n, n), (26, 2.0), mode="wrap"); c = gf(rs.randn(n, n), 22, mode="wrap"); z = lambda q: q / q.std(); g = z(a) * 0.6 + z(b) * 0.45 + z(c) * 0.8; g = z(g); t = 0.975 - 0.035 * ss(0.4, 1.1, -g) + 0.02 * ss(0.5, 1.1, g); im = np.stack([t, t * 0.998, 0.4 * t + 0.6 * np.minimum(t + 0.012, 1)], -1); Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(yol); return yol


if __name__ == "__main__": print(firca())
