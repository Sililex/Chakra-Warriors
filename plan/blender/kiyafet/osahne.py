"""Oyundan çıkan karakter (yüz, saç, gövde, alın bandı) + verilen kıyafet ağı → cek.py sahnesi. Poz oyunun kendi durus / kosu pozu."""
import os, re, numpy as np, kit as K, oyun
from ayir import ana
rk = lambda s: np.array([float(x) for x in re.findall(r"-?[\d.]+(?:e-?\d+)?", s)])


class Kisi:
    def __init__(s, sid, g):
        s.sid, s.g = sid, g; s.O = O = oyun.oku(sid, g); s.ad = O["ad"]; s.din = O["din"]; s.idin = np.linalg.inv(O["din"]); s.ana = ana(O); s.bod = next(e for e in O["ag"] if e["ad"] == "Body"); s.rig = next((e for e in O["ag"] if e["ad"] == "RigidMerge"), None); p = s.bod["mat"]["par"]; s.pal = rk(p["pal"]).reshape(-1, 4); s.kutu = rk(p["hand_box"]); s.parmak_z = float(p["foot_toe_z"]); s.ten = rk(p["tint"])[:3]; s.fk = int(p["foot_kind"]); s.olc = np.linalg.norm(O["isk"][:3, 0])
        k = {}; import json
        for q in json.load(open(os.path.join(O["yol"], "veri.json"), encoding="utf-8"))["kemik"]: k[q["ad"]] = oyun.tf(q["poz"])
        s.dok = np.stack([k[a] for a in s.ad]); s.bas = s.din[:, :3, 3]; s.eb = np.array(O["eb"])
    def i(s, a): return s.ad.index(a)
    def M(s, poz):
        """oyunun pozu; parmaklar gevşek (el duruşu oyunda sonradan uygulanıyor, iskelet kaydında yumruk kalıyor)"""
        M = s.O["poz"][poz] @ s.idin; M = M.copy()
        for sd, y in (("Left", 1), ("Right", -1)):
            h = s.i(sd + "Hand")
            for p, a in (("Index", 12), ("Middle", 15), ("Ring", 18), ("Little", 21), ("Thumb", 8)):
                pr = M[h]
                for k in (("Proximal", "Intermediate", "Distal") if p != "Thumb" else ("Metacarpal", "Proximal", "Distal")):
                    b = s.i(sd + p + k); R = np.eye(4); R[:3, :3] = K.rot([0, 0, 1], -y * a) if p != "Thumb" else K.rot([0, 1, 0], y * a); R[:3, 3] = s.bas[b] - R[:3, :3] @ s.bas[b]; pr = pr @ R; M[b] = pr
        return M
    def kafa(s): return s.i("Head")


def ciz(P, yol, poz, kiy, gizle_kutu=True, cizgi=0.0011, ayak=True, M=None):
    """kiy: [(ad, v_din, n_din, f, c, uv, W, doku)]"""
    M = P.M(poz) if M is None else M; nb = len(P.ad); S = {}; ad = []; k = P.olc; hd = P.kafa(); R = lambda v: v * k
    def ekle(a, v, n, f, tur, uv=None, c=None, doku=None, isik=None):
        S.update({a + "_v": R(v), a + "_f": f, a + "_tur": tur}); ad.append(a)
        for q, x in (("n", n), ("uv", uv), ("c", c), ("doku", doku), ("isik", isik)):
            if x is not None: S[a + "_" + q] = x
    kon = []; b = P.bod; v, n = K.lbs(b["vd"].astype(float), b["W"], M[:nb], b["nd"].astype(float)); d = b["vd"]; ky, ka, kx = P.kutu; giz = (d[:, 1] < ky) & (d[:, 1] > ka) & (np.abs(d[:, 0]) < kx) if gizle_kutu else np.zeros(len(d), bool)
    f = b["f"][~giz[b["f"]].all(1)]; dk = os.path.join(P.O["yol"], b["mat"]["par"]["tex"][5:]); renk = np.tile(np.r_[P.ten, 0], (len(d), 1))
    if ayak:
        m = (d[:, 1] < ka + 0.03) & (d[:, 2] < P.parmak_z); renk[m, :3] = -1
    fa = (renk[f][:, :, 0] < 0).all(1); renk = np.clip(renk, 0, 1); ekle("govde", v, n, f[~fa], "kumas", None, renk, None, np.array([1.12, .89, .52])); kon.append((v, n, f[~fa]))
    if fa.any(): c = np.tile(np.r_[P.pal[6][:3], 0], (len(d), 1)); ekle("ayak", v + n * 0.002, n, f[fa], "kumas", None, c); kon.append((v + n * .002, n, f[fa]))
    bant = [np.concatenate([(e["v"] @ (np.linalg.inv(P.O["isk"] @ P.dok[hd]) @ e["tf"])[:3, :3].T + (np.linalg.inv(P.O["isk"] @ P.dok[hd]) @ e["tf"])[:3, 3]) @ P.O["poz"][poz][hd][:3, :3].T + P.O["poz"][poz][hd][:3, 3] for e in P.O["ag"] if "c" in e and "W" not in e and len(e["v"]) in (864, 312, 180)] or [np.zeros((1, 3))])][0]
    bantsiz = not os.environ.get("BANTLI")      # fotoğrafta alın bandı yok (kullanıcı 2026-12-29)
    if bantsiz: bant = np.zeros((8, 3))
    from scipy.spatial import cKDTree
    Mh = M[hd]; dokh = P.O["isk"] @ P.dok[hd]
    for j, e in enumerate(P.O["ag"]):
        if not e["gor"] or e["ad"] in ("Body", "Cloth", "GolgeBeden", "UzakYuz") or e is P.ana or e is P.rig or (bantsiz and "c" in e and len(e["v"]) in (864, 312, 180, 144)): continue
        rl = np.linalg.inv(dokh) @ e["tf"]; H = P.O["poz"][poz][hd] @ rl if P.M(poz) is not None else rl
        if "W" in e and e["ust"] == "GeneralSkeleton": vv, nn = K.lbs(e["vd"].astype(float), e["W"], M[:nb], e["nd"].astype(float))
        else: q = e["v"].astype(float); vv = q @ H[:3, :3].T + H[:3, 3]; nn = K.nrm(e["n"].astype(float) @ np.linalg.inv(H[:3, :3])) if "n" in e else None
        if e["ad"] == "VHair" and "b" in e: continue_ = False
        if e["ad"] == "VHair" and os.environ.get("SACSIZ"): continue                                # ölçüm: saç gölgesini ayırmak için saçsız çiz
        a = "e%d" % j; sh = e["mat"].get("shader", ""); par = e["mat"].get("par", {})
        if "c" in e: t = rk(par["tint"])[:3] if "tint" in par else np.ones(3); ekle(a, vv, nn, e["f"], "kumas", None, np.c_[e["c"][:, :3] * t, np.zeros(len(vv))])
        elif e["ad"] == "VHair":                                                                          # saç alın bandının altında kalır (oyundaki saç maskesi)
            mk = bant.mean(0); dd, jj = cKDTree(bant).query(vv, 6); rb = np.linalg.norm((bant[jj] - mk)[:, :, [0, 2]], axis=2).min(1) - .010; rv = np.linalg.norm((vv - mk)[:, [0, 2]], axis=1); t_ = 1 - K.ss(.024, .048, dd[:, 0]); o_ = 1 + (np.minimum(rb / np.maximum(rv, 1e-6), 1) - 1) * t_; vv = vv.copy(); vv[:, 0] = mk[0] + (vv[:, 0] - mk[0]) * o_; vv[:, 2] = mk[2] + (vv[:, 2] - mk[2]) * o_; ekle(a, np.r_[vv, vv], np.r_[nn, nn], np.r_[e["f"], e["f"][:, ::-1] + len(vv)], "kumas", None, np.tile([.12, .10, .10, 0], (2 * len(vv), 1))); continue
        elif "tex" in par and str(par["tex"]).startswith("doku:"): ekle(a, vv + nn * {5: .0006, 6: .0008, 1: .0003, 2: .0006, 7: .0008}.get(e["no"], 0), nn, e["f"], "ten" if e["no"] in (3, 4) else "goz", e["uv"], None, os.path.join(P.O["yol"], par["tex"][5:]), (rk(par["eye_color"])[:3] ** 2.2 * 2.2 if "eye_color" in par else rk(par["tint"])[:3] ** 2.2 if e["no"] in (5, 6, 7) and "tint" in par else None))
        else: ekle(a, vv, nn, e["f"], "kumas", None, np.tile([.75, .75, .78, 0], (len(vv), 1)))
        if "sclera" in sh or "eye" in sh or "parlama" in sh or "cizgi" in sh or "agiz" in sh: continue
        kon.append((vv, nn, e["f"]))
    if P.rig is not None: e = P.rig; vv, nn = K.lbs(e["vd"].astype(float), e["W"], M[:nb], e["nd"].astype(float))
    for (a, kv, kn, kf, kc, kuv, kW, kd) in kiy: p, q = K.lbs(kv, kW, M, kn); ekle(a, p, q, kf, "kumas", kuv, kc, kd); kon.append((p, q, kf, kc))
    if cizgi:
        for j, t in enumerate(kon):
            if t[1] is None: continue
            c = np.tile([0.13, 0.10, 0.12], (len(t[0]), 1)) if len(t) < 4 else np.clip(t[3][:, :3] * 0.30 + [0.02, 0.01, 0.03], 0, 1); ekle("ciz%d" % j, t[0] + t[1] * cizgi, None, t[2][:, ::-1], "cizgi", None, c)
    S["adlar"] = np.array(ad); np.savez(yol, **S)


AC = {"on": (0, 3, .90, 1.95, 0), "uc": (35, 6, .90, 1.95, 0), "yan": (90, 3, .90, 1.95, 0), "arka": (180, 5, .90, 1.95, 0), "kon": (18, 5, .90, 1.95, 0), "kar": (145, 8, .90, 1.95, 0), "y1": (22, 8, 1.38, .55, .05), "y2": (202, 14, 1.38, .55, .05)}
def gor(k, g="m"): az, el, cy, b, cx = AC[k]; cy = 1.26 if g == "f" and k in ("y1", "y2") else cy; return "%s:%s,%s,%s,%s,0,%s" % (k, az, el, cx * abs(np.cos(np.radians(az))), cy, b)


if __name__ == "__main__":
    import sys, takim as TK
    sid, g, poz = sys.argv[1:4]; P = Kisi(sid, g); e = P.ana; ks = [("kiy", e["vd"].astype(float), e["nd"].astype(float), e["f"], np.c_[e["c"][:, :3], np.zeros(len(e["v"]))], None, e["W"], None)]
    if P.rig is not None: r = P.rig; print("rig c", np.unique(r["c"].round(2), axis=0)[:4] if "c" in r else ""); ks.append(("rig", r["vd"].astype(float), r["nd"].astype(float), r["f"], np.c_[np.tile(P.pal[6][:3] * 0.35, (len(r["v"]), 1)), np.zeros(len(r["v"]))], None, r["W"], None))
    ciz(P, os.path.join(K.TMP, "o_ham.npz"), poz, ks); TK.blender("cek.py", os.path.join(K.TMP, "o_ham.npz"), os.path.join(K.TMP, "o_ham"), "620", "1000", *[gor(k, g) for k in sys.argv[4].split(",")])
