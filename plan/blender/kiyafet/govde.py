"""Gövdeyi (masc_vroid / fem_vroid) glb'den doğrudan okur: çalışma uzayı +Z ön, +X karakterin solu, +Y yukarı (metre).
Çıktı _tmp/kiyafet_bl/govde_{m,f}.npz: v, n, uv, J (eklem no), W, f_ten, f_sac, kemik adları / başları / ebeveynleri; yüz ağı ve dokular."""
import json, struct, os, sys
import numpy as np
ROOT = r"D:\Naruto 3D Game"; TMP = os.path.join(ROOT, "_tmp", "kiyafet_bl")
CT = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def oku(yol):
    b = open(yol, "rb").read(); jl = struct.unpack_from("<I", b, 12)[0]
    J = json.loads(b[20:20 + jl]); B = b[28 + jl:]
    def acc(i):
        A = J["accessors"][i]; bv = J["bufferViews"][A["bufferView"]]; n = NC[A["type"]]; t = np.dtype(CT[A["componentType"]])
        o = bv.get("byteOffset", 0) + A.get("byteOffset", 0); st = bv.get("byteStride", 0) or t.itemsize * n
        if st == t.itemsize * n: return np.frombuffer(B, t, A["count"] * n, o).reshape(-1, n).copy()
        return np.stack([np.frombuffer(B, t, n, o + k * st) for k in range(A["count"])])
    return J, B, acc


def dunya(J):
    N = J["nodes"]; par = {c: i for i, n in enumerate(N) for c in n.get("children", [])}
    def R(q):
        x, y, z, w = q
        return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    M = {}
    def w(i):
        if i in M: return M[i]
        n = N[i]; m = np.eye(4); m[:3, :3] = R(n.get("rotation", [0, 0, 0, 1])) * np.array(n.get("scale", [1, 1, 1])); m[:3, 3] = n.get("translation", [0, 0, 0])
        M[i] = (w(par[i]) @ m) if i in par else m
        return M[i]
    return [w(i) for i in range(len(N))], par


if __name__ == "__main__":
    for g, fn in (("m", "masc_vroid"), ("f", "fem_vroid")):
        J, B, acc = oku(os.path.join(ROOT, "godot", "assets", "vrm", fn + ".glb"))
        M, par = dunya(J); S = J["skins"][1]; jn = S["joints"]; ibm = acc(S["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
        out = {}
        for kind, mi in (("b", 1), ("y", 0)):
            P = J["meshes"][mi]["primitives"]; a = P[0]["attributes"]
            v = acc(a["POSITION"]).astype(float); n = acc(a["NORMAL"]).astype(float); Jt = acc(a["JOINTS_0"]).astype(int); W = acc(a["WEIGHTS_0"]).astype(float)
            W /= W.sum(1, keepdims=True); SK = np.stack([M[jn[k]] @ ibm[k] for k in range(len(jn))])
            T = np.einsum("ij,ijkl->ikl", W, SK[Jt]); vw = np.einsum("ikl,il->ik", T, np.c_[v, np.ones(len(v))])[:, :3]; nw = np.einsum("ikl,il->ik", T[:, :3, :3], n)
            print(g, kind, "sapma", np.abs(vw - v * [-1, 1, -1]).max().round(5))
            out.update({kind + "_v": vw, kind + "_n": nw, kind + "_uv": acc(a["TEXCOORD_0"]).astype(float), kind + "_J": Jt, kind + "_W": W})
            for k, p in enumerate(P):
                out[kind + "_f%d" % k] = acc(p["indices"]).astype(int).reshape(-1, 3); mt = J["materials"][p["material"]]
                im = J["images"][J["textures"][mt["pbrMetallicRoughness"]["baseColorTexture"]["index"]]["source"]]; bv = J["bufferViews"][im["bufferView"]]
                yol = os.path.join(TMP, "doku_%s_%s%d.png" % (g, kind, k)); open(yol, "wb").write(B[bv.get("byteOffset", 0):][:bv["byteLength"]])
        names = [J["nodes"][k]["name"] for k in jn]; out["ad"] = np.array(names); out["bas"] = np.stack([M[k][:3, 3] for k in jn])
        out["ebeveyn"] = np.array([jn.index(par[k]) if par.get(k) in jn else -1 for k in jn])
        np.savez(os.path.join(TMP, "govde_%s.npz" % g), **out)
        i = names.index
        print(g, "sol kol", out["bas"][i("J_Bip_L_UpperArm")].round(3), "parmak ucu", out["bas"][i("J_Bip_L_ToeBase")].round(3), "aabb", out["b_v"].min(0).round(3), out["b_v"].max(0).round(3), "yuz", out["y_v"].min(0).round(3), out["y_v"].max(0).round(3), "f", [len(out[k]) for k in out if "_f" in k])
