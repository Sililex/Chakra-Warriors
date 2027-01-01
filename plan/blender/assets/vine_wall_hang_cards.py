"""vine_wall_hang.py'nin YERİNE GEÇER (aynı çıktılar: vine_wall_hang_a / vine_wall_hang_b; eski betik dokunulmadı).
Eski sürümdeki üst kenar "yaprak sırtı" topak kümelerdi (B.leaves); burada topak / çekirdek yok:
  - duvarın üst kenarında (z = D + 0.2) kenar boyunca kıvrılarak sürünen 2-3 sarmaşık ana sapı (gerçek ince tüp) +
    sapın üstüne yatık yaprak kartları (fc_vine / bio_ivy_strand),
  - ana saptan aşağı dökülen sürgünler: her biri ana sapın merkez çizgisinden başlar (FLORA_CHECK ile ölçülür), duvara
    yaslı (+Y yüzü), boyları farklı -> tırtıklı alt kenar; b'de ortada seyrek boşluk,
  - kenar boyunca 2,5 m'lik parçalar ayrı pivotta yavaş sallanır ('<ad>_loop').
Ölçü / yön eskisiyle aynı: model X boyunca W, sarkma D, perde +Y yüzünde, çarpışma yok (içinden geçilir).
Kaynak: gerçek Hedera / Ficus pumila perdesi; anime Ölüm Ormanı / Takigakure kaya yüzlerindeki sarkan sarmaşık şeritleri.
Kullanım: blender -b --python vine_wall_hang_cards.py -- [a b]"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
from mathutils import Vector
import asset_kit as K
import _konoha_new_kit as KN
import _konoha_land_kit as L
import _flora_cards as FC
import _flora_giant as FG
import _flora_species as FS

SPECS = {"a": dict(seed=1601, W=6.0, D=4.0, gap=None), "b": dict(seed=1611, W=10.0, D=8.0, gap=(0.5, 0.12))}
UP = Vector((0, 0, 1))
TINTS = [(0.62, 0.80, 0.50), (0.50, 0.68, 0.42), (0.72, 0.88, 0.56), (0.46, 0.62, 0.38)]


def build(v):
    sp = SPECS[v]
    name = "vine_wall_hang_" + v
    ctx = KN.Ctx(name, "dark")
    R = ctx.root
    rnd = random.Random(sp["seed"])
    W, D = sp["W"], sp["D"]
    Z = D + 0.2
    joins = []
    tris = 0
    # üst kenarda sürünen ana saplar (kenar boyunca, hafif dalgalı, duvar üstünde y -0.5..0.25)
    mains = []
    for m in range(2 if W < 8 else 3):
        y0 = rnd.uniform(-0.35, 0.15)
        pts = []
        n = int(W / 0.5) + 1
        ph = rnd.uniform(0, 6)
        for i in range(n):
            x = -W / 2 + W * i / (n - 1)
            pts.append(Vector((x, y0 + 0.18 * math.sin(i * 0.7 + ph), Z + 0.04 + 0.05 * math.sin(i * 1.3 + ph))))
        mains.append(pts)
    # parçalar: her 2,5 m'lik bölüm kendi pivotunda (üst kenar sapı da o bölümde)
    nch = max(2, int(round(W / 2.5)))
    for ci in range(nch):
        xa = -W / 2 + W * ci / nch; xb = -W / 2 + W * (ci + 1) / nch
        top_paths = []
        for pts in mains:
            seg = [p for p in pts if xa - 0.26 <= p.x <= xb + 0.26]
            if len(seg) >= 2:
                top_paths.append(seg)
        # üst sap + üstüne yatık yaprak kartları
        tris += FC.strands(R, "%s_top%d" % (name, ci), Vector(((xa + xb) / 2, 0.0, Z)), top_paths, sp["seed"] + ci,
                           tex="fc_vine", tints=TINTS, card=0.42, per_m=14.0, outward=(0, 0.35, 1.0), stem_r=0.022,
                           amp=(0.004, 0.008), phase=ci * 0.9)
        # sarkan sürgünler: ana sapın üstünden başlar, +Y yüzüne dökülür
        paths = []
        ns = int((xb - xa) * 2.6)
        for k in range(ns):
            x = xa + (xb - xa) * (k + rnd.uniform(0.15, 0.85)) / ns
            f = (x + W / 2) / W
            if sp["gap"] and abs(f - sp["gap"][0]) < sp["gap"][1] and rnd.random() < 0.7:
                continue
            mp = rnd.choice(mains)
            # ana sap üstündeki nokta (x'e en yakın)
            i = min(range(len(mp)), key=lambda j: abs(mp[j].x - x))
            q = mp[i].copy()
            edge = 1 - abs(f - 0.5) * 2
            Lh = D * rnd.uniform(0.45, 1.0) * (0.55 + 0.45 * edge ** 0.5)
            yw = 0.32 + rnd.uniform(0.0, 0.2)
            out = rnd.uniform(0.2, 0.6)
            pp = [q, Vector((q.x, (q.y + yw) / 2, Z + 0.12)), Vector((q.x + rnd.uniform(-0.1, 0.1), yw, Z - 0.1))]
            for j in range(1, 5):
                t = j / 4
                pp.append(Vector((q.x + math.sin(j * 1.7 + k) * 0.12, yw + out * t ** 2, Z - 0.1 - Lh * t)))
            paths.append(pp)
            joins.append(("hang%d_%d" % (ci, k), q, mp, [0.022] * len(mp)))
        if paths:
            tris += FG.hang(R, "%s_curtain%d" % (name, ci), Vector(((xa + xb) / 2, 0.3, Z)), paths, rnd, "bio_ivy_strand",
                            [(0.80, 0.94, 0.70), (0.66, 0.82, 0.58), (0.90, 1.0, 0.78)], seg=1.15, width=0.62, stem_r=0.012,
                            outward=Vector((0, 1, 0)), phase=ci * 1.1)
    FS.check_joins(name, "vine_wall", joins)
    print("VINE_TRIS", name, tris)
    L.finish(ctx, anim=True, views=((25, 12), (-120, 15), (0, 70)), closeups=[((0, 0.3, D * 0.6), D * 1.3, 15, 8)])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["a", "b"]):
        build(v)
