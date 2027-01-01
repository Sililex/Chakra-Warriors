"""Efsane yolları: YAPANIN hareketleri, oyunun kendi iskeletinde (katon/yapan.py çözücüsü). Duruşlar özgün, tekniğin işinden.
blender -b -t 2 --python efs_insan.py -- [id,id] [npz]  -> _tmp/efsane_yeni/godot/data/anim/cagiran/k_<id>.json ; npz: önizleme için pozlu ağ
Zaman 0..1 hazırlık (0..bırakış), 1..2 bırakış + toparlanma; s(sn) = bırakıştan sonraki saniye. _yog: basılı tutma döngüsü."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan as Y; from yapan import *
import numpy as np
TMP = "D:/Naruto 3D Game/_tmp/efsane_yeni"; CJ = TMP + "/godot/data/anim/cagiran"; NZ = TMP + "/npz"
E = {}


def e(ad, pre, post, *an, yog=None):
    """an: (zaman, fark, geçiş); zaman negatif/0 = hazırlık saniyesi (bırakıştan önce), pozitif = sonrası. yog: [(0..1, fark)] döngü"""
    f = lambda z: 1 + z / pre if z <= 0 else 1 + z / post
    E[ad] = (pre, post, [(f(a[0]),) + tuple(a[1:]) for a in an]); 
    if yog: E[ad + "_yog"] = yog


class Ins3(Ins2):
    """bilek sınırı: el, ön kolla en çok 58 derece yapar (kopuk / ters bilek olmaz); kalanı el ön kola doğru döner"""
    SINIR = 58.
    def poz(self, o):
        p = super().poz(o); H = self.r.H
        for S in "RL":
            ha, la = J + S + "_Hand", J + S + "_LowerArm"; f = (p.head(ha) - p.head(la)).normalized(); Q = p.X(ha).to_quaternion(); d = (Q @ (H[J + S + "_Middle1"] - H[ha])).normalized(); a = math.degrees(d.angle(f))
            if a > self.SINIR: ax = d.cross(f); p.orient(ha, Quaternion(ax.normalized(), math.radians(a - self.SINIR)) @ Q) if ax.length > 1e-4 else None
        return p


yumruk = lambda S, x=.25, y=.02, z=.99: el(S, x, y, z, (-.05, .97, -.1), (-1, 0, 0), 1., .9, dir=(.35, -1, -.15))      # kalçada yumruk: dirsek arkada
duz_el = lambda S, x, y, z, f, n, ac=.15, dir=None: el(S, x, y, z, f, n, .04, .05, ac, dir)      # kapı kanadı gibi düz, sert el
ALCAK = lambda d=.17: G(.20, .10, .20, -.10, 14, -24)

# ---------------------------------------------------------------- Orito yolu
KU0 = D_(g_(12, -.20, -.07, bk=36, yat=-4, bd=2), G(.15, .18, .18, -.22, 6, -24), duz_el("R", -.16, .20, 1.00, (-.6, .5, -.6), (.3, -.9, -.3)), duz_el("L", -.04, .42, 1.22, (.1, 1, .1), (.2, 0, -1)))
KU1 = D_(g_(16, -.24, .12, bk=-26, yat=5, bd=-6), G(.15, .32, .18, -.22, 4, -26), dict(rp=16.), duz_el("R", .20, .50, 1.13, (.25, 1, .02), (0, 0, -1), .7), yumruk("L", .27, .00, .98))
# karo dağıtır gibi: el karşı kalçadan düz çıkar, avuç aşağı, gövde açılır, öndeki ayak basar
e("hiraishin_kunai", .15, .48, (-.15, {}), (-.05, KU0, "d"), (0, KU1, "h"), (.07, D_(KU1, g_(18, -.255, .14, bk=-38, yat=7, bd=-7), duz_el("R", .42, .42, 1.16, (.6, .8, .05), (.1, 0, -1), .7)), "d"), (.24, D_(KU1, g_(17, -.25, .135, bk=-36, yat=6, bd=-6), duz_el("R", .41, .42, 1.15, (.6, .8, .02), (.1, 0, -1), .6))), (.48, SON),
  yog=[(0, KU0), (.25, D_(KU0, g_(15, -.235, -.08, bk=40, yat=-5, bd=0))), (.5, D_(KU0, g_(11, -.20, -.07, bk=36, yat=-4, bd=2))), (.75, D_(KU0, g_(15, -.24, -.08, bk=41, yat=-5, bd=0))), (1, KU0)])

# Orito Giri: kollar bedene kapanır (kanat gibi), öbür yerde sağ ön kol kapı gibi savrulur (kesik .08 sn)
OG0 = D_(g_(16, -.22, -.03, bk=40, bd=4), G(.14, .16, .16, -.18, 4, -22), duz_el("R", -.17, .22, 1.16, (-.8, .4, .2), (.3, -.9, .1)), duz_el("L", .10, .24, 1.02, (.8, .4, .1), (.2, -.9, .1)))
OG1 = D_(g_(16, -.25, .14, bk=-32, yat=-5, bd=-4), G(.16, .34, .20, -.24, 2, -28), dict(rp=18.), duz_el("R", .44, .34, 1.14, (.8, .6, 0), (-.5, .8, 0)), duz_el("L", .30, -.06, 1.02, (.6, -.3, -.6), (0, -.3, -.9)))
OG2 = D_(g_(27, -.36, .18, bk=-36, yat=-8, bd=-14), G(.18, .46, .22, -.34, 2, -30), dict(rp=30.), duz_el("R", .52, .22, 1.02, (.95, .25, -.15), (0, .3, -.95)), duz_el("L", .30, -.22, .98, (.5, -.7, -.4), (0, -.3, -.9)))
# Sakeme Giri: hedefin 1,2 m ÖNÜNE varır (oyundaki yer ve .30 toparlanma). Ayaklar varışta yerleşir, kol .08'deki kesikle savrulur
SG0 = D_(OG2, g_(24, -.31, .10, bk=38, yat=-2, bd=4), dict(rp=26.), duz_el("R", -.20, .20, 1.18, (-.8, .4, .2), (.3, -.9, .1)), duz_el("L", .12, .24, 1.02, (.8, .4, .1), (.2, -.9, .1)))
SG1 = D_(OG2, g_(26, -.35, .17, bk=-30, yat=-7, bd=-11))
e("hiraishingiri", .1, .30, (-.1, {}), (-.034, {q: x for q, x in OG0.items() if q not in [s + z for s in "lr" for z in "xyaz"]}, "d"), (0, SG0, "h"), (.05, D_(SG0, g_(25, -.33, .12, bk=42, yat=-2, bd=5)), "d"), (.10, SG1, "h"), (.167, D_(OG2, g_(28, -.375, .195, bk=-42, yat=-9, bd=-13)), "d"), (.30, SON))
# yalnız önizleme: biçilen hedefin temsili tepkisi (oyun kendi tepkisini oynatır)
HT0 = D_(g_(-30, .02, -.06, bk=-46, yat=16, bd=-26), G(.16, .22, .20, -.20, 6, -20), dict(rp=30., lp=18.), iki(.46, .10, 1.30, (.7, .6, .3), (0, -.4, -.9), .3))
HT1 = D_(g_(58, -.42, .10, bk=30, yat=-14, bd=20), G(.20, .10, .20, -.34, 10, -24), dict(rp=36.), duz_el("R", .22, .44, .30, (.1, .9, -.3), (0, -.2, -1), .7), duz_el("L", .10, .20, .86, (.6, .3, -.5), (0, -.9, 0), .8))
e("onizle_tepki", .1, 1.6, (-.1, {}), (0, {}), (.04, HT0, "h"), (.40, D_(HT0, g_(-24, .02, -.06, bk=-52, yat=20, bd=-10))), (.54, HT1, "h"), (.66, D_(HT1, g_(64, -.47, .12, bk=32, yat=-16, bd=26)), "d"), (1.6, D_(HT1, g_(60, -.44, .11, bk=30, yat=-14, bd=24))))

def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; arm, rig = yukle(); In = Ins3(rig); sec = list(E) if not a or a[0] == "-" else [x for x in E if any(x == q or x == q + "_yog" for q in a[0].split(","))]; os.makedirs(CJ, exist_ok=True); os.makedirs(NZ, exist_ok=True)
    for ad in sec:
        if ad.endswith("_yog"): N, H = 24, 24; an = E[ad]; fn = lambda f: In.poz(ara2([(q[0], q[1], "y") for q in an], f / N))
        else: pre, post, an = E[ad]; H = max(1, round(pre * 30)); N = H + round(post * 30); fn = lambda f: In.poz(ara2(an, f / H if f <= H else 1 + (f - H) / (N - H)))
        rig.clip("k_" + ad, N, fn, release=H); yaz(rig, "k_" + ad, dict(n=N, vurus=H), CJ); fr = rig.frames["k_" + ad]; kay = 0.; alt = 9.; hz = 0.; bk_ = 0.
        for f in range(1, N + 1):
            for S in "LR":
                p0, p1 = (fr[g].X(J + S + "_ToeBase") @ rig.H[J + S + "_ToeBase"] for g in (f - 1, f)); z0 = rig.H[J + S + "_ToeBase"].z
                if max(p0.z, p1.z) < z0 + .012: _d = math.hypot(p1.x - p0.x, p1.y - p0.y); kay = max(kay, _d); _d > .01 and print('KLIP kayma', ad, 'kare', f, S, round(_d, 3))
                alt = min(alt, p1.z - z0); hz = max(hz, (fr[f].head(J + S + "_Hand") - fr[f - 1].head(J + S + "_Hand")).length)
                la = fr[f].X(J + S + "_LowerArm") @ (rig.H[J + S + "_Hand"] - rig.H[J + S + "_LowerArm"]) if False else (fr[f].head(J + S + "_Hand") - fr[f].head(J + S + "_LowerArm")); q = fr[f].X(J + S + "_Hand").to_quaternion() @ (rig.H[J + S + "_Middle1"] - rig.H[J + S + "_Hand"]); bk_ = max(bk_, math.degrees(la.angle(q)))
        kr = [f for f in range(N + 1) for S in "LR" if math.degrees((fr[f].head(J + S + "_Hand") - fr[f].head(J + S + "_LowerArm")).angle(fr[f].X(J + S + "_Hand").to_quaternion() @ (rig.H[J + S + "_Middle1"] - rig.H[J + S + "_Hand"]))) > 80]; print("KLIP", "bilek>80:", kr, " %-28s birak %2d son %2d | kayma %.3f | ayak alt %.3f | el hizi %.2f | bilek %3.0f | R el %s L el %s" % (ad, H, N, kay, alt, hz, bk_, [round(x, 2) for x in fr[H].head(J + "R_Hand")], [round(x, 2) for x in fr[H].head(J + "L_Hand")]), flush=True)
    if len(a) > 1: aglar(arm, rig, sec)
    print("EFS_INSAN_OK", len(sec))


def aglar(arm, rig, sec):
    """pozlu ağ: köşe (oyun ekseni), normal; renk bölgeden: ten / koyu giysi / saç (yalnız önizleme mankeni)"""
    sc = bpy.context.scene; obs = [o for o in bpy.data.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)]; C = []; IX = []; o0 = 0
    for o in obs:
        me = o.data; gn = {g.index: g.name for g in o.vertex_groups}; c = np.zeros((len(me.vertices), 3)); mt = np.zeros(len(me.vertices), int)
        for p in me.polygons:
            for v in p.vertices: mt[v] = p.material_index
        ad = [m.name if m else "" for m in me.materials]
        for v in me.vertices:
            b = gn[max(v.groups, key=lambda g: g.weight).group] if v.groups else ""; m = ad[mt[v.index]] if ad else ""; r = (.87, .66, .50)
            if "Hair" in m or "HAIR" in m or "hair" in o.name.lower(): r = (.16, .13, .15)
            elif "Eye" in m or "Brow" in m or "Mouth" in m: r = (.16, .12, .12) if "White" not in m else (.95, .95, .93)
            elif any(q in b for q in ("Hips", "UpperLeg", "LowerLeg", "Skirt")): r = (.20, .22, .30)
            elif any(q in b for q in ("Foot", "Toe")): r = (.12, .12, .15)
            elif any(q in b for q in ("Spine", "Chest", "Bust", "Shoulder", "UpperArm")): r = (.33, .37, .44)
            c[v.index] = r
        me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t)
        gor = np.array([not any(q in ad[l.material_index] for q in ("Highlight", "EyeExtra", "Eyelash_", "FaceEyeline_")) for l in me.loop_triangles]); IX.append(t.reshape(-1, 3)[gor] + o0); C.append(c); o0 += len(c)
    for t in arm.animation_data.nla_tracks: t.mute = True
    for ad in sec:
        arm.animation_data.action = bpy.data.actions["k_" + ad]; n = int(bpy.data.actions["k_" + ad].frame_range[1]) + 1; V, N_ = [], []; dg = bpy.context.evaluated_depsgraph_get()
        for f in range(n):
            sc.frame_set(f); dg.update(); vv, nn = [], []
            for o in obs:
                eo = o.evaluated_get(dg); me = eo.to_mesh(); q = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", q); w = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("normal", w); M = np.array(eo.matrix_world); q = q.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; w = w.reshape(-1, 3) @ M[:3, :3].T; vv.append(q); nn.append(w / (np.linalg.norm(w, axis=1)[:, None] + 1e-9)); eo.to_mesh_clear()
            V.append(np.vstack(vv)); N_.append(np.vstack(nn))
        yz = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1); np.savez_compressed("%s/insan_%s.npz" % (NZ, ad), v=yz(np.array(V)).astype(np.float16), n=yz(np.array(N_)).astype(np.float16), c=np.vstack(C).astype(np.float32), i=np.vstack(IX).astype(np.int32),
            R=np.array([yz(np.array(p.head(J + "R_Hand"))) for p in rig.frames["k_" + ad]]), L=np.array([yz(np.array(p.head(J + "L_Hand"))) for p in rig.frames["k_" + ad]]))
        print("AG", ad, len(V), o0, flush=True)


if __name__ == "__main__": main()
