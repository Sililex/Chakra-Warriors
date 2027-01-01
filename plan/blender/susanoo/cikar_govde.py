"""cikar_govde.py [cikar|kombi|renk|kademe|siluet|tek],.. : gövde / zırh / yüz glb + denetim görüntüleri"""
import sys, os, json; sys.path.insert(0, os.path.dirname(__file__))
from anim import *; from zirh2 import zirh, ZIRH; from yuz import yuz, YUZ; import klipler, random
from dene_zirh import PALS
a = sys.argv[sys.argv.index("--") + 1].split(","); RD = os.path.join(OUT, "render")
def govdeler(): return [kafes(), cati(), govde(), alt(), *kanat()]
def liste(tier, ar, fc, w):
    if tier == 1: return ["T1_kafes"]
    y, z = "Yuz%02d_" % fc, "Zirh%02d_" % ar
    if tier == 2: return ["T2_cati", y + "ic"]
    o = ["T3_govde", z + "T3", y + "ic", y + "dis"]
    if tier >= 4: o += ["T4_alt", z + "T4"]
    if tier >= 5: o += [z + "T5", y + "tac"] + (["T5_kanat_sol", "T5_kanat_sag"] if w else [z + "T5_sirt"])
    return o
def kur(tier, ar, fc, sl, w):
    """oyundaki seçimlerle tam muhafız (silah klibinin ilk karesindeki duruş)"""
    ad = sl if tier >= 3 else "iskelet"; Ks, sil, sol = klipler.set_(ad); arm = armature_silah(); bake(arm, Ks[0]); bpy.context.scene.frame_set(0)
    ps = {p.name: p for p in [*govdeler(), *zirh(ar), *yuz(fc)]}; O = []; n = 0
    for k in liste(tier, ar, fc, w): p = ps[k]; n += p.tris(); O.append(p.obj(arm=None if tier == 1 else arm))
    if tier >= 3:
        for fn, b in ((sil, "SilahSag"), (sol, "SilahSol")):
            for q in fn() if fn else []: q = q[0]; n += q.tris(); q.b = [b] * len(q.v); o_ = jp(J[b][0]) + OFF[b]; q.v = [(x + o_.x, y + o_.y, z + o_.z) for x, y, z in q.v]; O.append(q.obj(arm=arm))
    for o in O:
        if o.data.polygons: outline(o, .0038)
    return O, n
def temiz(L): [os.remove(p) for p in L]
def cek(L, ad, aci, size=2.9, tgt=(0, 1.02, .1), res=(520, 560), pit=6):
    for y in aci: p = os.path.join(RD, "_g%s_%d.png" % (ad, y)); shot(p, tgt, size, y, pit, res); L.append(p)
if "cikar" in a:
    top = {}
    def ver(ps, ad, arm_none=()):
        scene(); arm = armature(); O = [p.obj(arm=None if p.name in arm_none else arm) for p in ps if p.f]; export(O, arm, ad); top[ad] = {p.name: p.tris() for p in ps if p.f}
        if ad == "govde" or ad == "zirh_00" or ad == "yuz_00": bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "blend", ad + ".blend"), compress=True)
    ver(govdeler(), "govde", ("T1_kafes",))
    for i in range(13): ver(zirh(i), "zirh_%02d" % i); ver(yuz(i), "yuz_%02d" % i)
    json.dump(top, open(os.path.join(OUT, "glb", "parcalar.json"), "w"), indent=1)
    B = top["govde"]
    for i in range(13): z = top["zirh_%02d" % i]; print("ZIRH", i, ZIRH[i][0], z);
    for i in range(13): print("YUZ", i, YUZ[i][0], top["yuz_%02d" % i])
if "kombi" in a:
    random.seed(41); L = []; sl = [s for s in klipler.SET if s != "iskelet"]; zs, fs = random.sample(range(13), 9), random.sample(range(13), 9); ss = random.sample(sl, 9)
    for k in range(9):
        w = k % 3 == 0; c = random.sample(klipler_renk, 2) if False else [PALS[zs[k]][0], PALS[fs[k]][1]]; scene(); set_palette(*c); O, n = kur(5, zs[k], fs[k], ss[k], w); print("KOMBI", k + 1, "zirh", zs[k], ZIRH[zs[k]][0], "yuz", fs[k], YUZ[fs[k]][0], "silah", ss[k], "kanat", w, "UCGEN", n); cek(L, "k%d" % k, (28, 200))
    sheet(L, os.path.join(RD, "kombinasyonlar.jpg"), 6); temiz(L)
if "renk" in a:
    # oyundaki seçim karelerinden (COLORS) çok farklı renk takımları; 2. ve 5. satırda kenar seçilmemiş = ana renkle aynı
    CO = [((.1, .08, .16), (.1, .08, .16)), ((1, 1, 1), (1, 1, 1)), ((1, .35, .2), (.25, .95, .95)), ((.65, 1, .15), (.8, .15, .9)), ((.55, .35, 1), (.55, .35, 1)), ((.12, .2, .8), (1, .8, .25)), ((.5, .3, .16), (.85, .85, .95)), ((.1, .08, .16), (.8, .06, .12))]; L = []
    for k, c in enumerate(CO):
        if k == 0: scene(); O, n = kur(5, 0, 1, "kilic", True)
        set_palette(*c); cek(L, "r%d" % k, (28,), 2.7, res=(560, 640)); shot(os.path.join(RD, "_gy%d.png" % k), (0, 1.55, .1), 1.0, 28, 6, (560, 640)); L.append(os.path.join(RD, "_gy%d.png" % k))
    sheet(L, os.path.join(RD, "renk_takimlari.jpg"), 8); temiz(L)
if "kademe" in a:
    L = []
    for t in range(1, 6): scene(); set_palette((.55, .35, 1), (1, .8, .25)); O, n = kur(t, 4, 4, "mizrak", True); print("KADEME", t, n); cek(L, "t%d" % t, (0, 35, 180), 2.9)
    sheet([L[i * 3 + j] for j in range(3) for i in range(5)], os.path.join(RD, "kademeler.jpg"), 5); temiz(L)
if "siluet" in a:
    L = []
    for i in range(13):
        scene(); O, n = kur(5, i, i, "yok", False); print("TAM", i, n); mk = bpy.data.materials.new("siyah"); mk.use_nodes = True; mk.node_tree.nodes.clear(); e = mk.node_tree.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (0, 0, 0, 1); u = mk.node_tree.nodes.new("ShaderNodeOutputMaterial"); mk.node_tree.links.new(e.outputs[0], u.inputs[0])
        for o in O:
            for k in range(len(o.data.materials)): o.data.materials[k] = mk
        cek(L, "s%d" % i, (0, 35), 2.5, res=(330, 400))
    sheet(L, os.path.join(RD, "siluetler.jpg"), 13 if False else 8); temiz(L)
