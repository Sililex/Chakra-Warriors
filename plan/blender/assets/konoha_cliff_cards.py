"""Hokage kayalığı asset'lerinin YERİNE GEÇER (aynı çıktılar: konoha_cliff_module_a/b/c, konoha_cliff_top,
konoha_hokage_faces; eski betikler dokunulmadan çalıştırılır).
Değişen yalnız iki şey:
 1) Raf / çatlak / tepe bitkileri: _konoha_wall_kit.pine / shrub / round_tree (yassı küre yastık, küre çalı, küre taç)
    yerine KARTLI bitkiler (_flora_species.tree2): kaya çamı = kuromatsu yastık yöntemi (gövde -> dal -> sürgün -> yatay
    iğne kartı yastıkları, rüzgârla kayadan dışa eğik), çalı = dipten gövdeli yabani çalı, yuvarlak ağaç = Zelkova kartlı ağaç.
    FLORA_CHECK her bitki için; hepsi '<ad>_loop' ile sallanır; kart malzemeleri çift yüzlü.
 2) Yıpranma (_weather): kaya / çimen / toprak / kabuk düz renk değil -> döşenen doku (dikey fay çatlaklı okra granit,
    yosun, çimen, toprak) x köşe rengi yıpranması (dipte kir, raf / dudak / çatlak altında koyu ıslak yağmur izleri,
    üstlerde ve çatlaklarda yosun, çıkıntı kenarında aşınma, lekeler).
Kullanım: blender -b --python konoha_cliff_cards.py -- module_a|module_b|module_c|top|hokage_faces"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
from mathutils import Vector
import asset_kit as K
import konoha_shop_parts as P
import _konoha_wall_kit as W
import _flora_cards as FC
import _flora_species as FS
import _weather as WE

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V = argv[0] if argv else "module_a"
SCRIPT = {"module_a": "konoha_cliff_module_a.py", "module_b": "konoha_cliff_module_b.py", "module_c": "konoha_cliff_module_c.py",
          "top": "konoha_cliff_top.py", "hokage_faces": "konoha_hokage_faces.py"}[V]
NAME = os.path.splitext(SCRIPT)[0]

FS.SPECIES["pine_ledge"] = dict(FS.SPECIES["pine_coast"], tex="leaf_pine", n_main=5, n2=1, n3=1, per_tip=5, card=1.15,
                                trunk_r=0.30, roots=2,
                                tints=[(0.74, 0.86, 0.74), (0.62, 0.76, 0.64), (0.86, 0.96, 0.84), (0.56, 0.70, 0.58)])
FS.SPECIES["shrub_ledge"] = dict(FS.SPECIES["shrub_wild"], n_main=4, n2=1, n3=2, per_tip=3, card=0.5,
                                 tints=[(0.60, 0.76, 0.48), (0.48, 0.64, 0.40), (0.70, 0.84, 0.54), (0.54, 0.70, 0.42)])
FS.SPECIES["round_ledge"] = dict(FC.KINDS["broadleaf"], n_main=5, n2=3, n3=2, per_tip=3,
                                 tints=[(0.70, 0.86, 0.60), (0.58, 0.76, 0.50), (0.80, 0.94, 0.66), (0.52, 0.70, 0.46)])
_n = [0]
REPORT = []


def _nm(kind):
    _n[0] += 1
    return "%s_%s%d" % (NAME, kind, _n[0])


def pine(G, p, base, h, seed, lean=(0.0, -0.35), col=False):
    """kaya çamı: rafın / çatlağın ağzından dışa (lean) eğik kıvrık gövde, uçlarda yatay iğne yastıkları (kartlı)."""
    lx, ly = lean
    sc = FS.SPECIES["pine_ledge"]["h"] / h
    ctrl = [(0, 0, 0), (lx * 0.2 * h * sc, ly * 0.25 * h * sc, 0.3 * h * sc), (lx * 0.55 * h * sc, ly * 0.7 * h * sc, 0.62 * h * sc),
            (lx * h * sc, ly * h * sc, 0.92 * h * sc)]
    az = math.atan2(ly, lx) if abs(lx) + abs(ly) > 1e-3 else 0.0
    nm = _nm("pine")
    r = FS.tree2(G.root, nm, "pine_ledge", seed, base=base, h=h, yaw=az, trunk=ctrl, az_bias=(az, 110), max_groups=2,
                 col=col, amp=0.012)
    REPORT.append((nm, r["tris"], r["joints"], r["worst"]))


def shrub(G, p, base, r, seed, n=None):
    nm = _nm("shrub")
    res = FS.tree2(G.root, nm, "shrub_ledge", seed, base=base, h=max(0.5, r * 1.05), max_groups=1, amp=0.04)
    REPORT.append((nm, res["tris"], res["joints"], res["worst"]))


def round_tree(G, p, base, h, seed, col=True):
    nm = _nm("tree")
    res = FS.tree2(G.root, nm, "round_ledge", seed, base=base, h=h, max_groups=3, col=col)
    REPORT.append((nm, res["tris"], res["joints"], res["worst"]))


W.pine = pine
W.shrub = shrub
W.round_tree = round_tree

_Cinit = W.Cliff.__init__


def _cinit(self, *a, **kw):
    _Cinit(self, *a, **kw)
    WE.CLIFF[0] = self


W.Cliff.__init__ = _cinit
_finish = W.finish


def finish(root, name, views=None, video=True):
    WE.apply(root, s=3.0 + len(name) * 0.1)
    if P._anim:
        P.bake_loop(name)
    tp = sum(r[1] for r in REPORT)
    print("CLIFF_PLANTS %s n=%d tris=%d max_per_plant=%d worst_joint=%.4f" % (
        name, len(REPORT), tp, max([r[1] for r in REPORT] or [0]), max([r[3] for r in REPORT] or [0])))
    return _finish(root, name, views=views, video=video)


W.finish = finish
P._anim.clear()
path = os.path.join(HERE, SCRIPT)
src = open(path, encoding="utf-8").read()
g = {"__name__": "__main__", "__file__": path}
exec(compile(src, path, "exec"), g)
# kayalık modülü: ek yakın çekim (yıpranma + raf bitkileri)
if V.startswith("module"):
    W.closeup(NAME, (0, 4, 14), (-10, -26, 2), "weather")
