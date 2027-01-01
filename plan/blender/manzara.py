"""ULKE MANZARALARI (2026-12-19): vadi.py kalitesinde, her ulkenin arazisi KENDI mantigiyla. Yol y boyunca gider (guney +y'ye bakis).
blender -b -t 6 --python manzara.py -- <cikti> <ruzgar|yagmur|demir|cimen>"""
import sys, os, math, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/konoha2')
import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
from mathutils import Vector as V, Matrix
A = sys.argv[sys.argv.index('--') + 1:]; O, U = A[0], A[1]
K = 'D:/Naruto 3D Game/godot/assets/world_bl/'; TOH = dict(ruzgar=11, yagmur=12, demir=13, cimen=14)[U]; R = random.Random(TOH); RN = np.random.default_rng(TOH); sc = bpy.context.scene
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); G1 = RN.random((256, 256))
GUR, MOD, BOS, DUG, ORGU = open(os.path.dirname(os.path.abspath(__file__)) + '/_manzara_parca.txt', encoding='utf8').read().split('\n@@\n'); exec(GUR)
a1, p1, a2, p2 = dict(ruzgar=(58, 120, 22, 51), yagmur=(34, 150, 10, 47), demir=(40, 170, 12, 70), cimen=(52, 140, 18, 66))[U]
yol = lambda y: a1 * np.sin(np.asarray(y) / p1) + a2 * np.sin(np.asarray(y) / p2); X0, X1, Y0, Y1, AD = -380, 380, -760, 60, 1.5; xs = np.arange(X0, X1 + .1, AD); ys = np.arange(Y0, Y1 + .1, AD); XX, YY = np.meshgrid(xs, ys); nx, ny = len(xs), len(ys); D = XX - yol(YY); RD = np.abs(D); SU = None; m = np.hypot


def katman(k, b, dik=.82):   # tortul basamak: b m'lik raflar, dik yuz
    q = np.floor(k / b); f = k / b - q; return (q + ss(dik, .985, f) + .10 * f) * b


duz = lambda H, x, y, r, h_: H + (h_ - H) * (1 - ss(r, r * 1.9, m(XX - x, YY - y)))
if U == 'ruzgar':   # kuru vadi: rafli kanyon, kuzey golgesinde vaha, kervan yolu dipten gider
    ic = 34 + 46 * gur(XX * .2, YY, 95) + 62 * np.exp(-((YY + 330) / 92) ** 2) * (D < 0); k = np.clip(RD - ic, 0, None); boy = 78 + 26 * gur(XX, YY, 210); ham = boy * (1 - np.exp(-k / 62.)) * ss(0, 16, k) + 7 * (gur(XX, YY, 33) - .5) * ss(4, 30, k); H = katman(np.maximum(ham, 0), 9.5 + 0 * ham); plato = ss(150, 230, k); H = H * (1 - plato) + (boy + 5 * np.abs(np.sin(XX / 26 + 5 * gur(XX, YY, 120))) ** 1.5) * plato
    H += 1.6 * gur(XX, YY, 40) * ss(8, 22, RD) * (k < 4) + .5 * gur(XX, YY, 9) * ss(6, 10, RD); VX, VY = float(yol(-330)) - 74, -330.; g_ = m((XX - VX) / 1.5, YY - VY) + 7 * (gur(XX, YY, 14) - .5); H -= 3.4 * (1 - ss(9, 22, g_)); SU = -1.15; EV = [(VX - 33, VY + 40, -.35), (VX - 10, VY + 58, -.9), (VX - 44, VY + 6, .1), (VX - 36, VY - 34, .5), (VX - 8, VY - 52, 1.1)]
    for x, y, _ in EV:
        H = duz(H, x, y, 9, 1.6)
elif U == 'yagmur':   # bataklik ovasi: yol set ustunden gider, kuru yer yalniz tepecikler
    H = 2.3 * (gur(XX, YY, 62) * .6 + gur(XX, YY, 27) * .4) - 1.35 + 34 * ss(215, 360, RD) * (.6 + .6 * gur(XX, YY, 90)); kan = np.abs(XX - (yol(YY) * -.6 + 70 + 34 * np.sin(YY / 66))); H -= 2.6 * (1 - ss(9, 22, kan)); H = np.maximum(H, 1.35 - .2 * np.maximum(RD - 5, 0) ** 1.25 * .35) ; HX, HY = float(yol(-300)) - 62, -300.; H = duz(H, HX, HY, 30, 3.1); H = duz(H, HX + 34, HY + 6, 10, 2.2); SU = .0; EV = [(HX, HY, 0.)]
elif U == 'demir':   # buzul vadisi: genis U taban, donmus nehir, ruzgar yonunde yigilmis kar, dik yalin sirt
    t = ss(70, 330, RD); sirt = 1 - np.abs(gur(XX, YY, 130) * 2 - 1); H = 128 * t ** 1.5 * (.72 + .5 * sirt) + 9 * (gur(XX, YY, 24) - .5) * t + 1.9 * gur(XX, YY, 46) * ss(8, 30, RD) + 1.1 * ss(.5, 1, np.sin((XX * .8 + YY * .6) / 19 + 4 * gur(XX, YY, 70))) * ss(12, 30, RD) * (1 - t); kan = np.abs(D - 42 - 12 * np.sin(YY / 58)); H = H * ss(8, 20, kan) - 1.3 * (1 - ss(8, 15, kan)); SU = -.55; HX, HY = float(yol(-285)) - 34, -285.; H = duz(H, HX, HY, 17, .9); EV = [(HX, HY, 0.)]
else:   # dalgali cimen tepeleri, catlarda bambu, cukurda kucuk gol
    H = 19 * gur(XX, YY, 105) + 7 * gur(XX, YY, 48) - 11 + 22 * ss(190, 360, RD); H = H * (.25 + .75 * ss(5, 46, RD)); GX, GY = float(yol(-300)) + 66, -300.; g_ = m((XX - GX) / 1.35, YY - GY) + 10 * (gur(XX, YY, 18) - .5); H = H * ss(24, 60, g_) - 3. * (1 - ss(20, 36, g_)); SU = -.75; HX, HY = float(yol(-272)) - 40, -272.; H = duz(H, HX, HY, 24, 2.6); EV = [(HX, HY, 0.)]
w = 1 - ss(4, 13, RD); yk = np.interp(YY, ys, [float(np.mean(H[j, np.abs(D[j]) < 12])) for j in range(ny)]); yk = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 20, 'edge'), np.ones(41) / 41, 'valid'), 0, yk); yk = np.maximum(yk, (SU or -99) + 1.0); H = H * (1 - w) + yk * w; HH = H


def z(x, y):
    i = min(max((x - X0) / AD, 0), nx - 1.01); j = min(max((y - Y0) / AD, 0), ny - 1.01); a, b = int(i), int(j); u, v = i - a, j - b
    return float((HH[b, a] * (1 - u) + HH[b, a + 1] * u) * (1 - v) + (HH[b + 1, a] * (1 - u) + HH[b + 1, a + 1] * u) * v)


ij = lambda x, y: (min(max(int((y - Y0) / AD + .5), 0), ny - 1), min(max(int((x - X0) / AD + .5), 0), nx - 1)); gy, gx = np.gradient(HH, AD); EG = m(gx, gy); YM = 1 - ss(3.8, 6, RD + 2.4 * (gur(XX, YY, 5) - .5)); KIYI = 1 - ss(.2, 1.5, HH - SU)
for x, y, _ in EV:
    YM = np.maximum(YM, .8 * (1 - ss(8, 14, m(XX - x, YY - y) + 4 * (gur(XX, YY, 6) - .5))))
LEKE = gur(XX, YY, 38); exec(ORGU)
for ad, kat in (('m1', (LEKE, YM, KIYI)), ('m2', (ss(.6, 1.1, EG), ss(.45, .62, gur(XX, YY, 21)), LEKE))):
    c = me.color_attributes.new(ad, 'FLOAT_COLOR', 'POINT'); q = np.ones((len(V3), 4)); q[:, :3] = np.dstack(kat).reshape(-1, 3); c.data.foreach_set('color', q.ravel())
mt = bpy.data.materials.new('zemin'); mt.use_nodes = True; N = mt.node_tree.nodes; L = mt.node_tree.links; B_ = N['Principled BSDF']; geo = N.new('ShaderNodeNewGeometry'); B_.inputs['Specular IOR Level'].default_value = .15; B_.inputs['Roughness'].default_value = .95; exec(DUG); m1, m2 = ayr('m1'), ayr('m2')
T = dict(ruzgar=('wind_sand_ripple', 'wind_sand_ripple', 'wind_canyon_rock', 'wind_sand_ripple', 'fire_grass'), yagmur=('grass_tall_base', 'fire_mud', 'falls_wet_moss_rock', 'fire_path', 'fire_mud'), demir=('frost_snow', 'frost_snow_packed', 'earth_granite', 'frost_snow_packed', 'frost_ice'), cimen=('grass_tall_base', 'fire_grass', 'fire_moss', 'fire_path', 'fire_mud'))[U]
ton = dict(ruzgar=((1, 1, 1, 1), (1.1, .98, .85, 1), (1, .9, .8, 1), (.86, .70, .56, 1), (1, 1, .7, 1)), yagmur=((.62, .78, .62, 1), (.6, .66, .6, 1), (.7, .8, .78, 1), (.62, .62, .62, 1), (.34, .4, .38, 1)), demir=((1, 1, 1, 1), (.93, .97, 1, 1), (.8, .84, .9, 1), (.78, .80, .86, 1), (.8, .95, 1, 1)), cimen=((.95, 1.05, .62, 1), (.8, 1, .66, 1), (1, 1, .9, 1), (1, 1, 1, 1), (.7, .7, .6, 1)))[U]
D_ = [kar(1., dok(t, o), c, 'MULTIPLY') for t, o, c in zip(T, (9, 7, 13, 6, 5), ton)]; c = kar(m1[0], D_[0], D_[1]); c = kar(m1[2], c, D_[4]); c = kar(m2[0], c, D_[2]); c = kar(m1[1], c, D_[3]); L.new(c, B_.inputs['Base Color']); me.materials.append(mt); sc.collection.objects.link(bpy.data.objects.new('zemin', me))
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -350, SU)); o = bpy.context.object; o.scale = (760, 820, 1); mt = bpy.data.materials.new('su'); mt.use_nodes = True; b = mt.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = dict(ruzgar=(.02, .24, .25, 1), yagmur=(.07, .13, .13, 1), demir=(.45, .70, .82, 1), cimen=(.03, .20, .25, 1))[U]; b.inputs['Roughness'].default_value = .28 if U == 'demir' else .08; n = mt.node_tree.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .9; bu = mt.node_tree.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .10; g_ = mt.node_tree.nodes.new('ShaderNodeNewGeometry'); mt.node_tree.links.new(g_.outputs['Position'], n.inputs['Vector']); mt.node_tree.links.new(n.outputs[0], bu.inputs['Height']); mt.node_tree.links.new(bu.outputs[0], b.inputs['Normal']); o.data.materials.append(mt)
exec(MOD.split("DOGU")[0].split("for ad, x in [('sur_kapi'")[0]); IZ = {}; exec(BOS); ry = lambda y, d: (float(yol(y)) + d, y); S = lambda L_: R.choice(L_); DN = lambda: R.uniform(0, 6.28); DOGU, BATI = math.pi / 2, -math.pi / 2


def isle(x, y, r):
    IZ.setdefault((int(x // 10), int(y // 10)), []).append((x, y, r))


def ser(n, kosul, tur):   # yogunluk arazi kosulundan; kosul(i,x,y) -> 0..1, tur(i,x,y) -> (ad, aralik, olcek)
    for _ in range(n):
        x, y = R.uniform(X0 + 5, X1 - 5), R.uniform(Y0 + 5, Y1 - 5); i = ij(x, y)
        if YM[i] > .12 or R.random() > kosul(i, x, y):
            continue
        ad, r, s = tur(i, x, y)
        if r and not bos(x, y, r):
            continue
        if r:
            isle(x, y, r)
        koy(ad, x, y, DN(), s, -.12 * s if r < 5 else -.35)


for x, y, _ in EV:
    isle(x, y, 22 if len(EV) == 1 else 13)
if U == 'ruzgar':
    for (x, y, a), ad in zip(EV, ('suna_home_a', 'suna_home_b', 'suna_home_c', 'suna_inn', 'suna_teahouse')):
        p = [n for n in (ad, 'suna_shop_adobe') if os.path.exists(K + 'villages/suna/' + n + '.glb')]; koy(p[0], x, y, math.atan2(VY - y, VX - x) + math.pi / 2)
    koy('well_stone', VX + 26, VY + 16); koy('npc_sh_suna', VX + 34, VY + 4, DOGU); koy('npc_sh_suna', VX + 32, VY - 12, DOGU + .3); koy('konoha_caravan_stop', *ry(-318, 17), BATI); koy('npc_st_water_desert', VX + 22, VY + 26)
    ser(2600, lambda i, x, y: float(.2 < HH[i] - SU < 2.2) * (m(x - VX, y - VY) < 62) * .8, lambda i, x, y: (S(('palm_oasis_a', 'palm_oasis_b', 'date_palm_a')), 5.5, R.uniform(.7, 1.05)))
    ser(30000, lambda i, x, y: float(.1 < HH[i] - SU < 1.5) * (m(x - VX, y - VY) < 50) * .6, lambda i, x, y: (S(('gc_wind_oasis_grass', 'gc_grass_tall_a', 'gc_reeds_a', 'gc_wind_oasis_grass')), 0, R.uniform(.9, 1.6)))
    ser(5000, lambda i, x, y: float(RD[i] > 24 and EG[i] < .35 and HH[i] < 5 and EG[max(i[0] - 5, 0):i[0] + 6, max(i[1] - 5, 0):i[1] + 6].max() > 1.2) * .5, lambda i, x, y: ('talus_canyon', 15, R.uniform(.5, 1.0)))   # yar dibi dokuntusu
    ser(26000, lambda i, x, y: float(EG[i] < .5 and HH[i] < 60) * ss(.55, .75, gur(x, y, 19)) * .55, lambda i, x, y: (S(('gc_wind_shrub_a', 'gc_wind_shrub_b', 'gc_grass_dry_a', 'gc_wind_tumble_twigs', 'gc_wind_succulent_b')), 0, R.uniform(1., 2.2)))
    koy('bridge_rope_suspension', *ry(-560, 0), 0, 1.5, zz=38) if 0 else None
elif U == 'yagmur':
    koy('rural_hamlet', HX, HY, DOGU); koy('rural_dock', HX + 30, HY - 34, 0, .8, zz=SU + .2); koy('konoha_small_shrine', *ry(-262, -7), DOGU, 1.2)
    for y in range(-740, 50, 26):
        koy('konoha_life_stone_lantern', *ry(y, 5.6 * (1 if y % 52 else -1)), 0, 1.1)
    kuru = lambda i: HH[i] - SU
    ser(9000, lambda i, x, y: float(-.9 < kuru(i) < .25) * ss(.45, .6, gur(x, y, 70)) * .6, lambda i, x, y: (S(('mangrove_a', 'mangrove_b')), 11, R.uniform(.8, 1.3)))
    ser(5000, lambda i, x, y: float(-.5 < kuru(i) < .8) * ss(.5, .62, gur(x + 300, y, 60)) * .6, lambda i, x, y: (S(('dead_tree_ame_a', 'dead_tree_ame_b', 'dead_tree_ame_c')), 8, R.uniform(.9, 1.5)))
    ser(5000, lambda i, x, y: float(kuru(i) > .9 and RD[i] > 11) * ss(.4, .6, gur(x, y, 44)) * .7, lambda i, x, y: (S(('willow_a', 'willow_b', 'flora_broadleaf_a', 'flora_mese_A', 'flora_shrub_a')), 9, R.uniform(.75, 1.1)))
    ser(9000, lambda i, x, y: float(HH[i] > 5) * .9, lambda i, x, y: (S(('flora_mese_A', 'flora_mese_B', 'pine_coast_wind_a', 'flora_ladin_A')), 9, R.uniform(.9, 1.3)))
    ser(26000, lambda i, x, y: float(-.5 < kuru(i) < .5) * ss(.4, .55, gur(x, y, 16)) * .8, lambda i, x, y: (S(('gc_water_swamp_reeds', 'gc_reeds_a', 'gc_reeds_b', 'gc_water_marsh_grass_a')), 0, R.uniform(1.2, 2.1)))
    ser(30000, lambda i, x, y: float(kuru(i) > .35) * .7, lambda i, x, y: (S(('gc_water_marsh_grass_a', 'gc_water_marsh_grass_b', 'gc_rain_wet_weed', 'gc_rain_dead_grass', 'gc_water_wet_fern')), 0, R.uniform(1.1, 1.8)))
    for _ in range(1500):
        x, y = R.uniform(-200, 200), R.uniform(-700, 40)
        if -1.4 < kuru(ij(x, y)) < -.3 and gur(x, y, 12) > .6:
            koy('gc_lily_pads', x, y, DN(), R.uniform(1.2, 2.4), .03, zz=SU)
elif U == 'demir':
    koy('rural_inn_kar', HX, HY, DOGU); koy('npc_sh_snow', *ry(HY + 24, -9), DOGU); koy('konoha_life_firewood', HX + 11, HY + 12, DOGU); koy('rural_checkpoint_kar', *ry(-452, 0), 0, 1); koy('konoha_small_shrine', *ry(-206, 8), BATI, 1.2); koy('rural_tower', *ry(-470, 34), 0, 1)
    for y in range(-740, 50, 38):
        koy('stone_toro', *ry(y, 6.2 * (1 if y % 76 else -1)), 0, 1.2)
    ser(26000, lambda i, x, y: float(EG[i] < .95 and (SU + .8 < HH[i] < 92) and RD[i] > 15) * ss(.36, .56, gur(x, y, 64) + .16 * ss(60, 130, RD[i])) * (1 - .8 * ss(55, 92, HH[i])), lambda i, x, y: (S(('pine_snow_a', 'pine_snow_b', 'pine_snow_b', 'pine_snow_c')), 7.5, R.uniform(.95, 1.55)))
    ser(2600, lambda i, x, y: float(EG[i] < .8 and HH[i] < 12 and RD[i] > 12) * ss(.55, .7, gur(x, y, 31)) * .5, lambda i, x, y: (S(('flora_kar_yastigi_A', 'flora_kar_yastigi_B', 'birch_tundra_a', 'birch_tundra_b')), 7, R.uniform(1., 1.7)))
    ser(700, lambda i, x, y: float(.8 < EG[i] < 1.2 and HH[i] > 20) * .4, lambda i, x, y: ('talus_ice', 18, R.uniform(.6, 1.1)))
    ser(22000, lambda i, x, y: float(EG[i] < .7 and HH[i] < 30 and HH[i] > SU + .3) * ss(.5, .66, gur(x, y, 13)) * .6, lambda i, x, y: (S(('gc_frost_snow_clumps', 'gc_frost_snow_grass', 'gc_frost_shrub', 'gc_frost_tundra_sedge')), 0, R.uniform(1., 2.)))
else:
    koy('rural_hamlet', HX, HY, DOGU); koy('rural_dock', GX - 33, GY + 6, DOGU, .8, zz=SU + .2); koy('konoha_small_shrine', *ry(-228, -7), DOGU, 1.2); koy('flora_broadleaf_b', GX + 4, GY + 48, 0, 1.2, -.4); isle(GX + 4, GY + 48, 22)
    ser(26000, lambda i, x, y: float(HH[i] > SU + .6 and RD[i] > 10) * ss(.57, .62, gur(x, y, 74)) * .95, lambda i, x, y: (S(('flora_bambu_A', 'flora_bambu_B', 'flora_bambu_C')), 3.4, R.uniform(1.2, 1.75)))
    ser(1500, lambda i, x, y: float(RD[i] > 26 and HH[i] > 1) * ss(.6, .72, gur(x + 500, y, 60)) * .6, lambda i, x, y: (S(('mushroom_giant_a', 'mushroom_giant_b', 'mushroom_giant_a', 'mushroom_giant_c')), 14, R.uniform(.7, 1.2)))
    ser(9000, lambda i, x, y: float(RD[i] > 180 or (HH[i] > 9)) * ss(.42, .6, gur(x, y + 400, 58)) * .8, lambda i, x, y: (S(('flora_mese_A', 'flora_broadleaf_a', 'tree_konoha_young_a', 'flora_kestane_B')), 10, R.uniform(.8, 1.2)))
    ser(62000, lambda i, x, y: float(HH[i] > SU + .3 and RD[i] < 190) * (.25 + .75 * ss(.4, .6, gur(x, y, 30))), lambda i, x, y: ((S(('gc_grass_headhigh_a', 'gc_grass_headhigh_b', 'gc_grass_tall_a')) if gur(x, y, 30) > .5 and RD[i] > 8 else S(('gc_grass_short_a', 'gc_grass_short_b', 'gc_flowers_wild_a', 'gc_grass_tall_b'))), 0, R.uniform(.9, 1.4)))
    ser(9000, lambda i, x, y: float(-.8 < HH[i] - SU < .4) * .7, lambda i, x, y: (S(('gc_reeds_a', 'gc_reeds_b')), 0, R.uniform(1, 1.7)))
print('YER', len(YER)); json.dump(YER, open(O + '/yer_' + U + '.json', 'w'), default=float)
g0, g1, gun, gr_, sis, sr = dict(ruzgar=((.93, .84, .66, 1), (.20, .47, .80, 1), 4.6, (1, .88, .68), .50, 120), yagmur=((.50, .57, .60, 1), (.30, .37, .43, 1), 1.5, (.85, .93, 1), .80, 25), demir=((.80, .88, .95, 1), (.30, .52, .80, 1), 3.3, (1, .93, .84), .60, 90), cimen=((.70, .87, .93, 1), (.16, .42, .80, 1), 4.2, (1, .92, .74), .50, 120))[U]
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; gr = nt.nodes.new('ShaderNodeValToRGB'); tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs[2], gr.inputs[0]); gr.color_ramp.elements[0].color = g0; gr.color_ramp.elements[1].position = .5; gr.color_ramp.elements[1].color = g1; nt.links.new(gr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .85
s = bpy.data.lights.new('s', 'SUN'); s.energy = gun; s.color = gr_; s.angle = .3 if U == 'yagmur' else .012; o = bpy.data.objects.new('s', s); o.rotation_euler = (math.radians(50), 0, math.radians(52)); sc.collection.objects.link(o)
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 20; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = 1920; sc.render.resolution_y = 1035; sc.render.image_settings.file_format = 'JPEG'
w.mist_settings.start = sr; w.mist_settings.depth = 900; sc.view_layers[0].use_pass_mist = True; sc.use_nodes = True; n = sc.node_tree; rl = next(q for q in n.nodes if q.type == 'R_LAYERS'); cm = next(q for q in n.nodes if q.type == 'COMPOSITE'); mu = n.nodes.new('CompositorNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = sis; mx = n.nodes.new('CompositorNodeMixRGB'); mx.inputs[2].default_value = g0; n.links.new(rl.outputs['Mist'], mu.inputs[0]); n.links.new(mu.outputs[0], mx.inputs[0]); n.links.new(rl.outputs['Image'], mx.inputs[1]); n.links.new(mx.outputs[0], cm.inputs[0])
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.clip_end = 3000; c.data.clip_start = .2; c.data.lens = 28
KAM = dict(ust=((*ry(-95, 40), 46), (*ry(-330, -22), 2)), yol=((*ry(-196, 2), 2.8), (*ry(-300, -22), 5)))
for ad, (p, t) in KAM.items():
    p, t = V(p), V(t); p.z += z(p.x, p.y); c.location = p; c.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = O + '/u_' + U + '_' + ad + '.jpg'; bpy.ops.render.render(write_still=True)
print('MANZARA_OK', U)
