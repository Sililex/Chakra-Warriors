"""dbg_kiyafet_cikar çıktısını okur: oyun(set, cins) -> ağlar (dinlenme duruşunda, iskelet uzayı → +Z ön, +X sol), pozlar"""
import os, json
import numpy as np
from kit import ROOT, TMP, nrm
R = os.path.join(TMP, "oyun"); DT = {"PackedVector3Array": ("<f4", 3), "PackedVector2Array": ("<f4", 2), "PackedColorArray": ("<f4", 4), "PackedInt32Array": ("<i4", 1), "PackedFloat32Array": ("<f4", 1)}


def tf(a): m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = a[0:3], a[3:6], a[6:9], a[9:12]; return m


def oku(sid, g):
    d = os.path.join(R, "%s_%s" % (sid, g)); J = json.load(open(os.path.join(d, "veri.json"), encoding="utf-8")); B = open(os.path.join(d, "veri.bin"), "rb").read(); km = J["kemik"]; ad = [k["ad"] for k in km]; din = np.stack([tf(k["din"]) for k in km]); isk = tf(J["iskelet"]); L = []
    for a in J["ag"]:
        for k, y in enumerate(a["yuz"]):
            e = {"ad": a["ad"], "ust": a["ust"], "ust_sinif": a["ust_sinif"], "kemik": a.get("kemik"), "gor": a["gor"], "mat": y["mat"], "tip": y["tip"], "tf": tf(a["tf"]), "no": k, "kap": a.get("kaplama")}
            for q in ("v", "n", "c", "uv", "uv2", "b", "w", "i"):
                if q in y: o, n, t, _ = y[q]; dt, m = DT[t]; x = np.frombuffer(B, dt, n // 4, o); e[q] = x.reshape(-1, m) if m > 1 else x.copy()
            nv = len(e["v"]); e["f"] = (e["i"] if "i" in e else np.arange(nv)).reshape(-1, 3)[:, ::-1].astype(int)                         # Godot saat yönü → dışa bakan
            if "b" in e:
                m = len(e["b"]) // nv; bi, bw = e["b"].reshape(nv, m), e["w"].reshape(nv, m).astype(float); W = np.zeros((nv, len(ad)))
                bag = a.get("bag")
                if bag: es = np.array([ad.index(n) if n in ad else (bb if bb >= 0 else 0) for n, bb, _ in bag]); BP = np.stack([tf(t) for _, _, t in bag]); bi2 = es[bi]
                else: bi2, BP, es = bi, np.linalg.inv(din), None
                np.add.at(W, (np.arange(nv)[:, None], bi2), bw); e["W"] = W / (W.sum(1, keepdims=True) + 1e-9)
                M = np.einsum("bij,bjk->bik", din[es] if bag else din, BP); T = np.einsum("nk,nkij->nij", bw / (bw.sum(1, keepdims=True) + 1e-9), M[bi]); e["vd"] = np.einsum("nij,nj->ni", T[:, :3, :3], e["v"]) + T[:, :3, 3]; e["nd"] = nrm(np.einsum("nij,nj->ni", T[:, :3, :3], e["n"])) if "n" in e else None
            L.append(e)
    P = {}
    for p in ("durus", "kosu"): q = json.load(open(os.path.join(d, "poz_%s.json" % p))); P[p] = np.stack([tf(t) for t in q["poz"]])
    return {"ad": ad, "eb": [k["eb"] for k in km], "din": din, "isk": isk, "ag": L, "poz": P, "yol": d}


if __name__ == "__main__":
    import sys
    O = oku(sys.argv[1], sys.argv[2]); print("iskelet tf\n", O["isk"].round(3)); print(O["ad"][:20], O["din"][O["ad"].index("LeftUpperArm")][:3, 3].round(3), O["din"][O["ad"].index("LeftToes")][:3, 3].round(3) if "LeftToes" in O["ad"] else "")
    for e in O["ag"]:
        v = e.get("vd", e["v"]); print(e["ad"][:26], e["no"], len(e["v"]), len(e["f"]), v.min(0).round(2), v.max(0).round(2), "C%d" % len(np.unique((e["c"][:, :3] * 255).round().astype(int), axis=0)) if "c" in e else "", (e["mat"].get("shader") or "")[-20:])
