"""konoha_death_forest_fence.py'nin YERİNE GEÇER (aynı çıktı adları: konoha_death_forest_fence / konoha_death_forest_gate).
Eski betik dokunulmadan okunur ve çalıştırılır; yalnız çit dibi bitki örtüsü değişir: küre çalı + küre yapraklı sarmaşık
yerine KARTLI çalılar (_flora_species 'shrub_wild': dipten çıkan gövdeler -> dal -> alfa yaprak kartı), kartlı ot öbekleri
(_flora_cards.flower_clump) ve tele tırmanan kartlı sarmaşık (_flora_giant.hang, fc_vine). Hepsi rüzgârda sallanır
(fence da artık '<ad>_loop' taşır). Kural: küre / topak / düz yeşil çekirdek yok.
Kullanım: blender -b --python konoha_death_forest_fence_cards.py -- fence|gate"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

OLD = os.path.join(HERE, "konoha_death_forest_fence.py")
src = open(OLD, encoding="utf-8").read()

NEW_OVERGROWTH = '''
import _flora_cards as FC
import _flora_giant as FG
import _flora_species as FS
_og_n = [0]
# yıpranma: konoha_ öneki -> _tex_map (BLDWX=1: v2 doku + _bld_weather nesne kiri) beton / çelik / tel
SHRUB_TRIS = []


def overgrowth(x0, x1):
    """Orman tarafında (+Y) çit dibine yaslanan kartlı yabani çalı + ot öbeği; birkaç sarmaşık tele tırmanır."""
    x = x0 + 0.45
    vp = []
    while x < x1 - 0.3:
        k = _og_n[0]; _og_n[0] += 1
        hh = rnd.uniform(0.6, 1.15)
        nm = "%s_shrub%d" % (NAME, k)
        r = FS.tree2(ctx.root, nm, "shrub_wild", 900 + k, base=(x, rnd.uniform(0.32, 0.5), 0.0), h=hh, phase=k * 0.8)
        SHRUB_TRIS.append((nm, r["tris"], r["joints"]))
        if rnd.random() < 0.6:
            FC.flower_clump(ctx.root, "%s_weeds%d" % (NAME, k), (x + rnd.uniform(0.4, 0.7), rnd.uniform(0.2, 0.55), 0.0),
                            rnd.uniform(0.35, 0.55), 0.28, ["white"], 950 + k, h=0.55, n_herb=14, n_fl=2, phase=k * 0.6)
        if rnd.random() < 0.45:
            hv = rnd.uniform(1.2, 2.6)
            xv = x + rnd.uniform(-0.2, 0.2)
            vp.append([Vector((xv + math.sin(i * 1.3) * 0.12, 0.05, hv - hv * i / 5)) for i in range(6)])
        x += rnd.uniform(1.1, 1.9)
    if vp:
        k = _og_n[0]; _og_n[0] += 1
        FG.hang(ctx.root, "%s_ivy%d" % (NAME, k), Vector(((x0 + x1) / 2, 0.05, 1.2)), vp, rnd, "fc_vine",
                [(0.62, 0.78, 0.52), (0.52, 0.68, 0.44)], seg=0.9, width=0.55, stem_r=0.012, outward=Vector((0, 1, 0)), phase=0.6)
    for k in range(8):
        FC.flower_clump(ctx.root, "%s_grass%d_%d" % (NAME, _og_n[0], k), (rnd.uniform(x0, x1), rnd.uniform(-0.25, 0.45), 0.0),
                        rnd.uniform(0.18, 0.3), 0.16, ["white"], 980 + k + _og_n[0] * 10, h=0.42, n_herb=7, n_fl=1,
                        phase=k * 0.7)


'''
marker = 'if V == "fence":'
assert marker in src
src = src.replace(marker, NEW_OVERGROWTH + marker, 1)
# çit modülü de artık sallanan bitki taşıyor -> döngü animasyonu pişir
src = src.replace("KN.finish(ctx, anim=False, closeups=[((-1.2, 0.0, 2.0), 4.5, 15, 8)])",
                  "print('SHRUBS', SHRUB_TRIS)\n    KN.finish(ctx, anim=True, closeups=[((-1.2, 0.0, 2.0), 4.5, 15, 8), ((-2.0, 0.9, 0.6), 3.0, 160, 15)])")
src = src.replace("KN.finish(ctx, anim=True, closeups=[((0.0, 0.0, 2.2), 6.0, 12, 6)])",
                  "print('SHRUBS', SHRUB_TRIS)\n    KN.finish(ctx, anim=True, closeups=[((0.0, 0.0, 2.2), 6.0, 12, 6), ((-3.5, 0.9, 0.6), 3.0, 160, 15)])")
assert "SHRUBS" in src
exec(compile(src, OLD, "exec"), {"__name__": "__main__", "__file__": OLD})
