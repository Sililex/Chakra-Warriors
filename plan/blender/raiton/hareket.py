"""RAITON'ları YAPANIN hareketi: her jutsuya ayrı klip + basılı tutma döngüsü, oyunun kendi iskeletinde (yapan.py'nin çözücüsü).
bl.sh hareket.py -- [id,id]  ->  paket/data/anim/cagiran/r_<id>.json (+ r_<id>_tut.json) ve önizleme bedeni npz/b_<id>.npz
Klip zamanı: 0..1 hazırlık (0..bırakış karesi), 1..2 bırakış + toparlanma. Döngü: bırakıştan önceki gergin poz, başı sonu aynı."""
import sys, os, json, math
H_ = os.path.dirname(os.path.abspath(__file__)); K_ = os.path.abspath(H_ + '/../../..'); sys.path.insert(0, H_); sys.path.insert(0, H_ + '/../katon')
import numpy as np
import yapan as Y
from yapan import *
CIK = K_ + '/_tmp/raiton_yeni/paket/data/anim/cagiran'; NPZ = K_ + '/_tmp/raiton_yeni/npz'; os.makedirs(CIK, exist_ok=True); os.makedirs(NPZ, exist_ok=True)
RK = {}
def r(ad, pre, post, tut, *anah): RK[ad] = (pre, post, tut, anah)      # tut = (kare sayısı, [(oran, değişen poz)...]) : hazırlığın sonundaki poza eklenir
exec(open(H_ + '/hareketler.py', encoding='utf8').read())


def beden(arm, kareler, act):
    """önizleme için: pozlanmış gövdenin köşeleri (kare başına), köşe rengi dokudan"""
    sc = bpy.context.scene; obs = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent and not o.hide_render]; arm.animation_data.action = act
    for t in arm.animation_data.nla_tracks: t.mute = True
    P = []; idx = []; rk = []
    for n, f in enumerate(kareler):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); L = []; of = 0
        for o in obs:
            e = o.evaluated_get(dg); m = e.to_mesh(); v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', v); M = np.array(e.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; L.append(v)
            if n == 0:
                m.calc_loop_triangles(); T = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3); mi = np.empty(len(m.loop_triangles), np.int32); m.loop_triangles.foreach_get('material_index', mi)
                c = np.ones((len(v), 3), np.float32) * .6; al = np.ones(len(v)); uv = np.empty(len(m.loops) * 2, np.float32); m.uv_layers.active.data.foreach_get('uv', uv); li = np.empty(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', li); u = np.zeros((len(v), 2), np.float32); u[li] = uv.reshape(-1, 2)
                for k, mt in enumerate(o.data.materials):
                    im = next((q.image for q in (mt.node_tree.nodes if mt and mt.use_nodes else []) if q.type == 'TEX_IMAGE' and q.image and q.image.size[0]), None)
                    if im is None: continue
                    w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4); vs = np.unique(T[mi == k]); q = px[(u[vs, 1] % 1 * (h - 1)).astype(int), (u[vs, 0] % 1 * (w - 1)).astype(int)]; c[vs] = q[:, :3]; al[vs] = q[:, 3]
                rv = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', rv); RM = np.array(o.matrix_world); rv = rv.reshape(-1, 3) @ RM[:3, :3].T + RM[:3, 3]      # önizleme mankeni giyinik: gömlek, pantolon, sargı, ayakkabı
                if len(rv) == len(v) and rv[:, 2].min() < .2:
                    x = abs(rv[:, 0]); z = rv[:, 2]; ten = (z > 1.36) & (x < .12) | (x > .60); c[:] = (.20, .26, .42); c[z < .86] = (.13, .14, .20); c[(z > .84) & (z < .90) & (x < .25)] = (.75, .72, .62); c[(x > .46)] = (.78, .75, .68); c[z < .12] = (.10, .10, .14); c[ten] = (.86, .66, .52)
                T = T[(al[T] > .4).all(1)]; idx.append(T + of); rk.append(c)
            of += len(v); e.to_mesh_clear()
        P.append(np.vstack(L))
    P = np.array(P); return dict(p=np.stack([P[..., 0], P[..., 2], -P[..., 1]], -1).astype(np.float32), i=np.vstack(idx).astype(np.int32), c=np.vstack(rk))


KES = ("raigeki", "raikyu")      # oyundaki .35 sn toparlanmaya kesilir (son kare uzanmış hâlde; pozu oyun bırakır)
def kes(ad, H):
    y = CIK + "/%s.json" % ad; d = json.load(open(y, encoding="utf8")); n = H + 11; d["n"] = H + 10.5; d["hip"] = d["hip"][:n + 1]
    for b in d["b"]: d["b"][b] = d["b"][b][:(n + 1) * 4]
    json.dump(d, open(y, "w", encoding="utf8"), separators=(",", ":"))


def main():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; arm, rig = yukle(); I = Ins2(rig)
    for ad in (a[0].split(',') if a else list(RK)):
        pre, post, tut, an = RK[ad]; H = max(1, round(pre * 30)); N = H + round(post * 30); son = "SON" if ad.startswith("_") else ""
        fn = lambda f: I.poz(ara2(an, f / H if f <= H else 1 + (f - H) / max(1, N - H)))
        rig.clip("r_" + ad, N, fn, release=H); fr = rig.frames["r_" + ad]; kay = 0.; alt = 9.
        for f in range(1, N + 1):
            for S in "LR":
                p0, p1 = (fr[g].X(J + S + "_ToeBase") @ rig.H[J + S + "_ToeBase"] for g in (f - 1, f)); z0 = rig.H[J + S + "_ToeBase"].z
                if max(p0.z, p1.z) < z0 + .012: kay = max(kay, math.hypot(p1.x - p0.x, p1.y - p0.y))
                alt = min(alt, p1.z - z0)
        if not ad.startswith("_"): yaz(rig, "r_" + ad, dict(n=N, vurus=H), CIK); ad in KES and kes("r_" + ad, H)
        el = lambda F: np.array([[[*(q.head(J + s + "_Hand") * .35 + (q.X(J + s + "_Middle1") @ rig.H[J + s + "_Middle1"]) * .65)] for s in "RL"] for q in F])[..., [0, 2, 1]] * [1, 1, -1]
        d = beden(arm, range(N + 1), bpy.data.actions["r_" + ad]); D = dict(p=d['p'], i=d['i'], c=d['c'], el=el(fr), hit=H, n=N)
        if tut:
            n, tk = tut[:2]; taban = dict(ara2(an, max(k[0] for k in an if k[0] < 1)), **(tut[2] if len(tut) > 2 else {})); fs = [(0, taban)] + [(u, dict(taban, **q)) for u, q in tk] + [(1, taban)]
            def tf(f):
                u = f / n
                for (u0, x), (u1, y) in zip(fs[:-1], fs[1:]):
                    if u <= u1: w = (u - u0) / (u1 - u0); w = w * w * (3 - 2 * w); return I.poz({q: tuple(i + (j - i) * w for i, j in zip(x[q], y[q])) if isinstance(x[q], tuple) else x[q] + (y[q] - x[q]) * w for q in x})
            rig.clip("r_" + ad + "_tut", n, tf); yaz(rig, "r_" + ad + "_tut", dict(n=n, vurus=n), CIK); d = beden(arm, range(n + 1), bpy.data.actions["r_" + ad + "_tut"]); D.update(tp=d['p'], tel=el(rig.frames["r_" + ad + "_tut"]), tn=n)
        np.savez_compressed(NPZ + '/b_%s.npz' % ad, **D); q = D['el'][H]
        print("KLIP r_%-26s birakis %d son %d dongu %s | basan ayak kaymasi %.3f m/kare | ayak alt %.3f | R el %s L el %s | kose %d" % (ad, H, N, tut[0] if tut else '-', kay, alt, q[0].round(2), q[1].round(2), D['p'].shape[1]), flush=True)


main()
