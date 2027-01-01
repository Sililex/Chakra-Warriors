"""ULKELER PARSEL PARSEL (2026-12-20, kullanici: "haritanin her yerini bu vadi gibi yapacaksin"): yol agi boyunca 1120 m'lik kareler.
Yer once, esya sonra: yol kotu -> ulkenin kendi yer sekli -> dere / golet -> yerlesim duzlugu -> yapilar -> orman / cayir. Her karenin kendi ana fikri (tema).
Yer sekli dunya koordinatinin surekli fonksiyonu: kareler arasi dikis yok. Cikti: godot/data/world/parsel/{parsel.json, yukseklik.bin, maske.bin, yer.bin}
python plan/parsel.py [--bak gx,gz]"""
import types, random
import sys, os, json, math, random, pickle, zlib, subprocess
import numpy as np, scipy.ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
ISCI = int(sys.argv[sys.argv.index('--isci') + 1]) if '--isci' in sys.argv else -1; NIS = 7; DUR = os.environ.get('PARSEL_DUR', 'D:/Naruto 3D Game/_tmp/sehir/parsel_durum.pkl'); HAMY = 'D:/Naruto 3D Game/_tmp/yol_ham/'   # 2026-12-20 tam kapsam: karadaki her kare; NIS is parcasi
W = 'D:/Naruto 3D Game/godot/data/world/'; OUT = W + 'parsel/'; os.makedirs(OUT, exist_ok=True); KOK = 'D:/Naruto 3D Game/'
w = json.load(open(W + 'world.json', encoding='utf8')); q = w['world']; RS = q['res']; HW, HH = q['w'], q['h']; X0, Z0 = q['x0'], -q['y1']
H = np.fromfile(HAMY + 'yol_height.bin', '<f4').reshape(HH, HW).astype(float); BI = np.asarray(Image.open(HAMY + 'yol_biome.png').convert('RGBA')).astype(np.float32); SH = np.asarray(Image.open(W + 'shape.png').convert('RGBA')).astype(np.float32)
OLC = json.load(open(KOK + 'plan/glb_olcu.json')); OLC.update(json.load(open(KOK + 'plan/glb_olcu_yikik.json'))); V = {v['id']: v for v in w['villages']}; B = 1120.; RES = 4.; N = 281; GW, GH = 69, 58
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


# ---------------------------------------------------------------- oyunun ham yuksekligi (game.gd terrain_height ile ayni)
def lat(ix, iz, s):
    h = (ix.astype(np.int64) * 374761393 + iz.astype(np.int64) * 668265263 + s * 2246822519) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h ^= h >> 16; return (h & 16777215) / 16777215.


def vn(x, z, s):
    ix, iz = np.floor(x), np.floor(z); fx, fz = x - ix, z - iz; ux, uz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz); a = lat(ix, iz, s) * (1 - ux) + lat(ix + 1, iz, s) * ux; b = lat(ix, iz + 1, s) * (1 - ux) + lat(ix + 1, iz + 1, s) * ux; return a * (1 - uz) + b * uz


def bil(A, x, z): return nd.map_coordinates(A, [(z - Z0) / RS - .5, (x - X0) / RS - .5], order=1, mode='nearest')


def teras(h, s, e): k = h / s; f = np.clip((k - np.floor(k) - e) / (1 - e), 0, 1); return (np.floor(k) + f * f * (3 - 2 * f)) * s


def ham(x, z):
    h = bil(H, x, z); amp = bil(BI[..., 3], x, z) / 255.; sr, mesa, dune, outc = (bil(SH[..., k], x, z) / 255. for k in (0, 1, 2, 3))
    f = vn(x / 300, z / 300, 1) * .5 + vn(x / 150, z / 150, 2) * .3 + vn(x / 70, z / 70, 3) * .2; r1 = 1 - abs(vn(x / 520, z / 520, 4) * 2 - 1); r2 = 1 - abs(vn(x / 230, z / 230, 5) * 2 - 1)
    d = (f - .5) + sr * ((r1 * r1 * .7 + r2 * r2 * .3) - .45) * 1.6 + (vn(x / 24, z / 24, 6) - .5) * .08; v = amp > .002; h = h + np.where(v, d * amp * q['detail_max'], 0); g = np.where(v, np.clip(amp * 5, 0, 1), 0)
    m = mesa * g; h = np.where(m > .004, h * (1 - m) + teras(h + 6, 22., .8) * m, h); m = outc * g; h = np.where(m > .004, h * (1 - m) + (teras(h, 14., .75) + 10) * m, h); m = dune * g
    return np.where(m > .004, h + m * np.abs(np.sin((x * .9 - z * .4) / 38 + vn(x / 300, z / 300, 7) * 6)) ** 1.5 * 12, h)


def fbm(x, z, o, s): return vn(x / o, z / o, s) * .55 + vn(x / o * 2.1 + 5, z / o * 2.1, s + 1) * .3 + vn(x / o * 4.3, z / o * 4.3 + 9, s + 2) * .15


# ---------------------------------------------------------------- ulkeler
A3 = ('a', 'b', 'c'); G = lambda *a: list(a)
OT = dict(cayir=G('gc_flowers_wild_a', 'gc_flowers_wild_b', 'gc_flowers_wild_c', 'gc_grass_seedhead', 'gc_clover_patch'), orman=G('gc_fern_a', 'gc_fern_b', 'gc_leaf_litter_a', 'gc_moss_mound_a', 'gc_mushrooms_a'), kaya=G('gc_earth_grass_b', 'gc_earth_thistle', 'gc_earth_scree', 'gc_earth_edelweiss'), kar=G('gc_frost_tundra_sedge', 'gc_frost_snow_grass', 'gc_frost_shrub', 'gc_frost_snow_clumps'), col=G('gc_wind_shrub_a', 'gc_wind_shrub_b', 'gc_wind_tumble_twigs', 'gc_wind_succulent_b', 'gc_wind_bones'), yagmur=G('gc_rain_dead_grass', 'gc_rain_wet_weed', 'gc_water_swamp_reeds', 'gc_rain_algae_mat'), uzun=G('gc_grass_headhigh_a', 'gc_grass_headhigh_b', 'gc_grass_tall_a', 'gc_grass_tall_b'), kiyi=G('gc_water_beach_grass', 'gc_water_marsh_grass_a', 'gc_water_marsh_grass_b'), simsek=G('gc_lightning_grass', 'gc_lightning_moss_cushion', 'gc_lightning_glass_shards', 'gc_earth_thistle'), sicak=G('gc_hot_momiji_carpet', 'gc_hot_steam_rocks', 'gc_flowers_wild_b', 'gc_fern_b'), selale=G('gc_falls_fern_large', 'gc_falls_drip_moss', 'gc_moss_mound_b', 'gc_water_wet_fern'))
MESE = G('flora_mese_A', 'flora_mese_B', 'flora_broadleaf_b', 'tree_konoha_young_a', 'tree_konoha_young_b'); CALI = G('flora_shrub_a', 'flora_shrub_b', 'flora_shrub_c'); GRA = G('flora_granit_A', 'flora_granit_B', 'flora_granit_C'); KON = G('konoha_home_a', 'konoha_home_b', 'konoha_home_c', 'konoha_farmhouse', 'konoha_laundry_house')
# stil, yukseklik, agaclar (tepe / duz / kenar), orman esigi, agac araligi, ot, ev takimi, kopru, dere sikligi, temalar, dukkan / han modeli eki
U = {
    'fire': dict(stil='yuvarlak', boy=62, agac=MESE, tepe=G('flora_ladin_A', 'flora_ladin_B', 'tree_konoha_young_a'), kenar=G('flora_maple_a', 'flora_shrub_a', 'flora_shrub_b', 'flora_broadleaf_c'), es=.47, ara=11.5, ot=('cayir', 'orman'), ev=KON, kop='konoha_bridge_stone_arch', dere=.42, tema=G('tarla_koyu', 'han', 'dev_orman', 'golet', 'tapinak', 'bambu', 'karakol', 'degirmen', 'mezarlik', 'kamp', 'talim', 'cayir'), ek=''),
    'rivers': dict(stil='vadi', boy=48, agac=G('willow_a', 'willow_b', 'flora_broadleaf_a', 'flora_broadleaf_b'), tepe=MESE[:4], kenar=G('reed_bed_strip', 'flora_shrub_a', 'flora_bambu_A'), es=.5, ara=14, ot=('cayir', 'kiyi'), ev=G('tn_ev_a', 'tn_ev_b', 'tn_ev_c', 'tn_kucuk'), kop='tn_kopru', dere=1., tema=G('iskele_koyu', 'golet', 'degirmen', 'magara', 'han', 'tarla_koyu', 'tapinak', 'kamp'), ek='_kaya'),
    'wind': dict(stil='kumul', boy=30, agac=G('dead_tree_ame_b', 'date_palm_a'), tepe=G('rock_needle_karst_c',), kenar=G('date_palm_a',), es=.78, ara=30, ot=('col', 'col'), ev=G('s2_ev', 's2_dar_ev', 's2_borulu', 's2_duz_kule', 's2_kubbeli'), kop='bridge_stone_arch_m', dere=0., tema=G('vaha', 'col_harabe', 'kaya_ormani', 'col_koyu', 'kervan', 'savas', 'magara', 'col_bos'), ek='_col'),
    'rain': dict(stil='batak', boy=14, agac=G('dead_tree_ame_a', 'dead_tree_ame_b', 'dead_tree_ame_c', 'willow_b'), tepe=G('dead_tree_ame_a', 'dead_tree_ame_c'), kenar=G('reed_bed_strip',), es=.49, ara=15, ot=('yagmur', 'yagmur'), ev=G('am_ev_a', 'am_ev_b', 'am_ev_c', 'am_kucuk'), kop='am_boru_g', dere=.8, tema=G('batik_koy', 'savas', 'boru_hat', 'golet', 'karakol', 'mezarlik'), ek=''),
    'grass': dict(stil='yuvarlak', boy=24, agac=G('flora_bambu_A', 'flora_bambu_B', 'flora_bambu_C', 'flora_broadleaf_c'), tepe=G('ks_mantar', 'mushroom_giant_c', 'flora_bambu_B'), kenar=G('mushroom_giant_a', 'flora_shrub_c'), es=.5, ara=16, ot=('uzun', 'uzun'), ev=G('ks_ev_a', 'ks_ev_b', 'ks_ev_c', 'ks_ev_d', 'ks_kucuk'), kop='ks_kopru', dere=.6, tema=G('mantar', 'bambu', 'tarla_koyu', 'golet', 'kamp', 'gozcu', 'han'), ek=''),
    'stone': dict(stil='mesa', boy=58, agac=G('flora_pine_jp_a', 'flora_pine_jp_b', 'flora_shrub_c'), tepe=G('rock_needle_karst_a', 'flora_pine_jp_a'), kenar=GRA, es=.54, ara=16, ot=('kaya', 'kaya'), ev=G('iw_ev', 'iw_kucuk'), kop='iw_kopru', dere=.3, tema=G('kaya_ormani', 'savas', 'ocak', 'karakol', 'kamp'), ek='_kaya'),
    'earth': dict(stil='mesa', boy=96, agac=G('flora_pine_jp_a', 'flora_pine_jp_b', 'pine_coast_wind_b'), tepe=G('rock_needle_karst_b', 'rock_needle_karst_a', 'flora_pine_jp_b'), kenar=GRA, es=.52, ara=16, ot=('kaya', 'kaya'), ev=G('iw_ev', 'iw_kucuk', 'iw_yassi'), kop='iw_kopru', dere=.3, tema=G('ocak', 'kaya_ormani', 'kaya_koyu', 'magara', 'gozcu', 'savas', 'han'), ek='_kaya'),
    'waterfall': dict(stil='basamak', boy=80, agac=G('flora_broadleaf_a', 'flora_mese_A', 'flora_maple_b', 'tree_konoha_young_b'), tepe=G('flora_ladin_A', 'flora_mese_B'), kenar=G('flora_shrub_a', 'flora_maple_a'), es=.4, ara=13, ot=('selale', 'selale'), ev=G('tk_ev_a', 'tk_ev_b', 'tk_ev_c', 'tk_kucuk'), kop='tk_kopru', dere=1., tema=G('selale', 'golet', 'tapinak', 'dev_orman', 'kaya_koyu', 'degirmen'), ek=''),
    'sound': dict(stil='duz', boy=20, agac=G('dead_tree_ame_a', 'flora_broadleaf_c', 'willow_a'), tepe=G('flora_pine_jp_a', 'dead_tree_ame_c'), kenar=G('flora_shrub_c', 'reed_bed_strip'), es=.5, ara=14, ot=('cayir', 'uzun'), ev=G('ot_ev_a', 'ot_ev_b', 'ot_ev_c', 'ot_ev_d', 'ot_kucuk'), kop='ot_kopru', dere=.5, tema=G('tarla_koyu', 'siginak', 'harabe', 'celtik', 'mezarlik'), ek=''),
    'hotwater': dict(stil='yuvarlak', boy=50, agac=G('momiji_big_a', 'momiji_big_b', 'momiji_big_c', 'flora_maple_a', 'flora_maple_b'), tepe=G('flora_pine_jp_a', 'flora_ladin_A', 'momiji_big_c'), kenar=G('flora_maple_b', 'flora_shrub_a'), es=.46, ara=14, ot=('sicak', 'cayir'), ev=G('yu_ev_a', 'yu_ev_b', 'yu_ev_c', 'yu_kucuk'), kop='yu_kopru', dere=.6, tema=G('kaplica', 'han', 'tapinak', 'kaplica', 'golet', 'tarla_koyu', 'bambu', 'karakol'), ek='_sicak'),
    'frost': dict(stil='yuvarlak', boy=58, agac=G('pine_snow_a', 'pine_snow_b', 'birch_tundra_a', 'birch_tundra_b'), tepe=G('pine_snow_b', 'pine_snow_a', 'pine_snow_c'), kenar=G('pine_snow_c', 'flora_kar_yastigi_A'), es=.45, ara=14, ot=('kar', 'kar'), ev=G('sm_ev_a', 'sm_ev_b', 'sm_ev_c', 'sm_kucuk'), kop='sm_kopru', dere=.5, tema=G('kar_koyu', 'donmus_gol', 'han', 'tapinak', 'kamp', 'magara'), ek='_kar'),
    'lightning': dict(stil='sivri', boy=130, agac=G('flora_pine_jp_a', 'flora_pine_jp_b', 'pine_coast_wind_a'), tepe=G('kumo_crag_needle_a', 'kumo_crag_needle_b', 'flora_pine_jp_b'), kenar=GRA, es=.5, ara=16, ot=('simsek', 'simsek'), ev=G('ku_kase_a', 'ku_etekli', 'ku_yuvar', 'ku_yayvan'), kop='bridge_red_steel', dere=.35, tema=G('kaya_ormani', 'gozcu', 'kaya_koyu', 'tapinak', 'karakol', 'magara', 'savas'), ek='_kaya'),
    'iron': dict(stil='sivri', boy=105, agac=G('pine_snow_a', 'pine_snow_b', 'birch_tundra_a'), tepe=G('pine_snow_b', 'pine_snow_c'), kenar=G('pine_snow_c', 'flora_kar_yastigi_B'), es=.46, ara=15, ot=('kar', 'kar'), ev=G('tt_ev_a', 'tt_ev_b', 'tt_kucuk'), kop='tt_kopru', dere=.4, tema=G('kar_koyu', 'karakol', 'donmus_gol', 'tapinak', 'magara', 'kamp', 'savas', 'han'), ek='_kar'),
    'north': dict(stil='sivri', boy=80, agac=G('birch_tundra_a', 'birch_tundra_b', 'pine_snow_c', 'flora_pine_jp_b'), tepe=G('pine_snow_c', 'flora_pine_jp_a'), kenar=GRA, es=.5, ara=15, ot=('kar', 'kaya'), ev=G('tt_ev_b', 'tt_kucuk'), kop='tt_kopru', dere=.2, tema=G('harabe', 'kaya_ormani', 'kamp', 'magara', 'gozcu'), ek='_kar'),
    'water': dict(stil='duz', boy=26, agac=G('mangrove_a', 'mangrove_b', 'willow_a'), tepe=G('flora_pine_jp_a', 'pine_coast_wind_a'), kenar=G('reed_bed_strip',), es=.45, ara=15, ot=('kiyi', 'yagmur'), ev=G('ki_alcak_a', 'ki_alcak_b', 'ki_kucuk'), kop='bridge_stone_arch_m', dere=.6, tema=G('iskele_koyu', 'golet', 'tapinak', 'harabe', 'kamp', 'mezarlik'), ek='_kiyi'),
    'waves': dict(stil='duz', boy=28, agac=G('pine_coast_wind_a', 'pine_coast_wind_b', 'flora_broadleaf_c', 'mangrove_a'), tepe=MESE[:3], kenar=G('flora_shrub_a', 'reed_bed_strip'), es=.46, ara=14, ot=('kiyi', 'cayir'), ev=G('nm_ev_a', 'nm_ev_b', 'nm_kucuk', 'nm_sira_a'), kop='nm_kopru', dere=.4, tema=G('iskele_koyu', 'tarla_koyu', 'han', 'dev_orman'), ek='_kiyi'),
    'whirlpool': dict(stil='yuvarlak', boy=34, agac=G('pine_coast_wind_a', 'flora_broadleaf_b', 'flora_mese_A'), tepe=G('flora_pine_jp_a',), kenar=G('flora_shrub_c', 'gc_water_beach_grass'), es=.48, ara=14, ot=('kiyi', 'cayir'), ev=G('uz_y1_ev_a', 'uz_y2_ev_b', 'uz_y1_kucuk', 'uz_ev_b'), kop='uz_kopru', dere=.4, tema=G('yikik_koy', 'tapinak', 'harabe', 'golet'), ek='_kiyi')}
for c in U.values():
    for k in ('agac', 'tepe', 'kenar', 'ev'): c[k] = [m for m in c[k] if m in OLC or m.startswith('kumo_crag')] or ['flora_shrub_c']
CO = [(c['id'], c['x'], -c['y'], c['r']) for c in w['countries']]


def ulke(x, z):
    for e in ELR:   # elle parsel kendi ulkesini soyleyebilir (Bes Muhur kanyonu Ruzgar sinirinda ama Nehir Ulkesi)
        if getattr(e, 'ulke', None) and e.R[0] < x < e.R[2] and e.R[1] < z < e.R[3]: return e.ulke
    return min(CO, key=lambda c: math.hypot(x - c[1], z - c[2]) / c[3])[0]


# ---------------------------------------------------------------- yollar (sik ornek) + kareler
YP, YH, YT = [], [], []
for r in json.load(open(W + 'roads.json')):
    if r['kind'] != 'road': continue
    P = np.array(r['pts'], float) * [1, -1]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = np.arange(0, d[-1], 8.); Q = np.c_[np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])]; h = nd.gaussian_filter1d(ham(Q[:, 0], Q[:, 1]), 12, mode='nearest'); T = np.gradient(Q, axis=0); T /= np.hypot(*T.T)[:, None]; YP.append(Q); YH.append(h); YT.append(T)
YA = np.vstack(YP); YAH = np.concatenate(YH); YAT = np.vstack(YT); YOF = np.zeros(len(YA)); AG = cKDTree(YA); kar = lambda x, z: (np.floor((x - X0) / B).astype(int), np.floor((z - Z0) / B).astype(int)); UNI = np.zeros((GH, GW), bool)
for b in range(GH):   # karasi olan her kare
    for a in range(GW): k = H[int(b * B / RS):int((b + 1) * B / RS), int(a * B / RS):int((a + 1) * B / RS)]; UNI[b, a] = k.size > 0 and (k > 2).mean() > .03
ANA = (YA, YAH, YAT, AG)   # yalniz ana yollar (nehir kopruleri bunlara gore)
# koy alani (2026-12-23): kare damga degil, koyun gercek yayilisi + girintili kenar. id: (bitki yaricapi, yer yaricapi, us, oynama). us 2 = yuvarlak, 60 = kare
KVR = dict(konoha=(1650., 1650., 2., .4), suna=(1110., 1120., 2., .5), kiri=(880., 900., 2., .7), kumo=(980., 960., 2., .7), iwa=(870., 800., 2., .6), ame=(800., 800., 2., .8), kusa=(880., 560., 2., 1.), taki=(880., 600., 2., 1.), oto=(880., 540., 2., 1.), yu=(880., 560., 2., 1.), shimo=(880., 540., 2., 1.), tani=(880., 530., 2., 1.), nami=(880., 860., 2., .5), uzushio=(880., 860., 2., .5), tetsu=(880., 600., 2., 1.))
KV = [(v['x'], -v['y'], *KVR[v['id']], round((i * 2.39996) % 6.283, 4)) for i, v in enumerate(V.values())] + [(1200., -6390., 300., 300., 60., 0., 0.), (-500., 300., 1240., 1240., 60., 0., 0.)]   # [x, z, bitki r, yer r, us, oynama, faz]; son: Konoha'nin kendi arazisi + gecis seridi (z -940ta biter; arkasindaki dag dogal arazidir)


def koy_uz(x, z, k, yer=0):   # koy alaninin kenarina uzaklik (icerisi eksi); parsel.gd koy_uz ile AYNI
    dx, dz = np.asarray(x, float) - k[0], np.asarray(z, float) - k[1]; r = k[3] if yer else k[2]; p = k[4]
    if p > 40: return np.maximum(abs(dx), abs(dz)) - r
    a = np.arctan2(dz, dx); f = k[6]; g = 1 + k[5] * (.07 * np.sin(2 * a + f) + .05 * np.sin(3 * a + 2.1 * f) + .035 * np.sin(5 * a + 3.3 * f) + .02 * np.sin(9 * a + 5 * f)); return np.hypot(dx, dz) - r * g if p == 2 else r * ((abs(dx) / r) ** p + (abs(dz) / r) ** p) ** (1 / p) - r * g
MAN = [(-1060., 1032., 1120.)]
for b in range(GH):   # tamamen koy / deniz icinde kalan kare yok
    for a in range(GW):
        if not UNI[b, a]: continue
        cx, cz = X0 + (a + .5) * B, Z0 + (b + .5) * B; g = np.linspace(-B / 2, B / 2, 9); gx, gz = np.meshgrid(cx + g, cz + g); ic = np.zeros(gx.shape, bool)
        for k_ in KV: ic |= koy_uz(gx, gz, k_, 1) < 40
        if ((~ic) & (ham(gx, gz) > 2)).mean() < .03: UNI[b, a] = False
for _y in range(6760, 9500, 200): a, b = kar(np.array(1200.), np.array(-float(_y))); UNI[b, a] = True   # Sonun Vadisi'ni besleyen nehir
UNI[22, 53] = True   # acik denizde Kaplumbaga Ada
EKK = {(31, 35)}   # Konoha'nin guneybati surdibi: patika ve orman boyasi icin kare (tema ve patika agi buraya ozellik koymaz; rastgele sira degismesin diye ayri)
for a, b in EKK: UNI[b, a] = True
KAR = [(int(a), int(b)) for b, a in zip(*np.nonzero(UNI))]; print('kare', len(KAR))


def kenar(x, z):   # bolge disina (islenmemis kareye) uzaklik
    a, b = kar(x, z); m = np.full(np.shape(x), 1e9)
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            A_, B_ = np.clip(a + dx, 0, GW - 1), np.clip(b + dz, 0, GH - 1); yok = ~UNI[B_, A_]; lx, lz = X0 + A_ * B, Z0 + B_ * B; d = np.hypot(np.maximum(np.maximum(lx - x, x - lx - B), 0), np.maximum(np.maximum(lz - z, z - lz - B), 0)); m = np.where(yok, np.minimum(m, d), m)
    return m


def koyden(x, z, konsuz=0, yer=0):   # korunan yerlere (koy yamasi, vadi, Olum Ormani) uzaklik; konsuz: Konoha'nin kareleri sayilmaz
    m = np.full(np.shape(x), 1e9)
    for k_ in KV:
        if konsuz and abs(k_[0] + 500) < 50 and k_[2] > 1400: continue
        m = np.minimum(m, koy_uz(x, z, k_, yer))
    for x0, z0, s in MAN: m = np.minimum(m, np.hypot(np.maximum(np.maximum(x0 - x, x - x0 - s), 0), np.maximum(np.maximum(z0 - z, z - z0 - s), 0)))
    return m


def _koy_sokak():   # koylerin kapiya giden sokaklari (data/world/<koy>_yol.json): dunya yolu listesinde yoklar; Ame'de guney koprusunun agzina kaya dusuyordu (2026-12-25)
    L = []
    for k, v in V.items():
        f = W + k + '_yol.json'
        if k == 'konoha' or not os.path.exists(f): continue
        for q in json.load(open(f, encoding='utf8'))['yol']:
            p = np.array(q['pts'], float)
            if q['kind'] != 'street' or len(p) < 2: continue
            u = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.arange(0, u[-1] + .1, 4.); L.append(np.c_[v['x'] + np.interp(t, u, p[:, 0]), -(v['y'] + np.interp(t, u, p[:, 1]))])
    return cKDTree(np.vstack(L))


SOK_ = _koy_sokak()
SIS = []   # yere yakin sis: [x, z, su kotu, rx, rz, tur (0 = yalniz safak, 1 = hep)]
ELR = []   # elle tasarlanan parseller (plan/parseller/p*.py)
KZ0 = np.fromfile(KOK + '_tmp/sehir/konoha_zemin.bin', '<f4'); KZH = KZ0[5:].reshape(int(KZ0[4]), int(KZ0[3])); KZ0 = KZ0[:5].astype(float)   # godot/tests/dbg_zemin_dok.gd: oyundaki gercek zemin
def kon_yer(x, z):   # Konoha cevresinin oyundaki yuksekligi (koyun kendi yer sekli + yamasi); disarida NaN
    i, j = (np.asarray(x, float) - KZ0[0]) / KZ0[2], (np.asarray(z, float) - KZ0[1]) / KZ0[2]; ic = (i >= 0) & (j >= 0) & (i <= KZ0[3] - 1) & (j <= KZ0[4] - 1); ic &= (np.minimum(koy_uz(x, z, KV[0], 1), koy_uz(x, z, KV[-1], 1)) < 0) | ((abs(np.asarray(x, float) + 500) < 1440) & (np.asarray(z, float) > -1160) & (np.asarray(z, float) < 1700)); return np.where(ic, nd.map_coordinates(KZH, [np.atleast_1d(j), np.atleast_1d(i)], order=1, mode='nearest').reshape(np.shape(i)), np.nan)


def kon_dis(x, z, sur=834.):   # Konoha'da gercekten bos kalmasi gereken yere uzaklik (sur, kayalik yuzu, Olum Ormani citi, nehir): eskiden 3000 m'lik kare komple bostu
    lx, lz = np.asarray(x, float) + 500., np.asarray(z, float) - 280.; o = np.sin(lx * .011 + .7) * 9 + np.sin(lx * .027 + 2.1) * 5 + np.sin(lx * .063) * 2; o = np.where(o > 0, o, o * .3); yuz = np.where(abs(lx) < 1440, np.maximum(-752. + o - lz, lz + 648. - o), 999.)
    rv = np.where((lz > -760) & (lz < 1300), abs(lx - (380. + 40. * np.sin(lz / 150.) + ss(-200, 700, lz) * 30.)) - 30., 999.); return np.minimum(np.minimum(np.hypot(lx, lz + 60.) - sur, yuz), np.minimum(np.maximum(abs(lx + 1000.), abs(lz - 300.)) - 200., rv))


def ekoy(x, z):   # koyden, ama elle tasarlanan parselin ici korunan yer sayilmaz (koy cemberinin altinda kalan bos serit buydu)
    m = np.where(np.hypot(np.asarray(x, float) + 500., np.asarray(z, float) - 700.) < 3200., np.minimum(koyden(x, z, 1), kon_dis(x, z)), koyden(x, z))
    for e in ELR: a, b, c, d = e.R; m = np.where((e.w(x, z) > .02) & ~np.any([(x > i - 1) & (x < i + k + 1) & (z > j - 1) & (z < j + k + 1) for i, j, k in MAN], axis=0), 999., m)
    r = np.hypot(np.asarray(x, float) + 500., np.asarray(z, float) - 220.) - 814.; m = np.where((r < 0) & (r > -30), np.minimum(m, r), m)   # elle parsel de olsa Konoha surunun icine / kapi esigine bitki girmez (2026-12-25: kapinin ortasinda agac)
    return m


UW = np.array([[c[1], c[2], c[3]] for c in CO])


def patikalar():   # yolsuz karelerin ici: her karede bir dugum, komsularla kivrilan patika (en ucuz agac + az halka). bir kismi boyanmaz: yalniz sahnenin dizildigi eksendir
    yh_ = lambda x, z: np.where(ham(x, z) < 2, ham(x, z), dogal(x, z))
    global YA, YAH, YAT, AG, YOF
    R = random.Random(20261220); DG = {}; yk = set(zip(*(v.tolist() for v in kar(YA[:, 0], YA[:, 1]))))
    for a, b in KAR:
        if (a, b) in EKK: continue
        cx, cz = X0 + (a + .5) * B, Z0 + (b + .5) * B; d, i = AG.query((cx, cz))
        if (a, b) in yk and d < B * .7: DG[(a, b)] = (*YA[i], True); continue
        g = np.array([(cx + R.uniform(-.3, .3) * B, cz + R.uniform(-.3, .3) * B) for _ in range(24)]); h = yh_(g[:, 0], g[:, 1]); e = abs(yh_(g[:, 0] + 30, g[:, 1]) - h) + abs(yh_(g[:, 0], g[:, 1] + 30) - h); p = np.where((h > 4) & (koyden(g[:, 0], g[:, 1]) > 90), e, 1e9); k = int(p.argmin())
        if p[k] < 1e9: DG[(a, b)] = (*g[k], False)
    ata = {k: ('yol' if v[2] else k) for k, v in DG.items()}; ata['yol'] = 'yol'; KN = []; S_ = []; n = 0
    def kok(k):
        while ata[k] != k: ata[k] = ata[ata[k]]; k = ata[k]
        return k
    for (a, b), p in DG.items():
        for da, db in ((1, 0), (0, 1), (1, 1), (1, -1)):
            q = DG.get((a + da, b + db))
            if not q or (p[2] and q[2]): continue
            t = np.linspace(0, 1, 24); x, z = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t; h = yh_(x, z); L = math.hypot(q[0] - p[0], q[1] - p[1])
            if (h < 2).mean() > .1 or (koyden(x, z) < 30).any(): continue
            KN.append((L * (1 + 5 * abs(np.diff(h)).sum() / L) * R.uniform(.75, 1.25), (a, b), (a + da, b + db)))
    KN.sort()
    for m, u, v in KN:
        if kok(u) != kok(v): ata[kok(u)] = kok(v); S_.append((u, v))
        elif R.random() < .07: S_.append((u, v))
    bag = {k for e in S_ for k in e}; P_, H_, T_, O_ = [YA], [YAH], [YAT], [YOF]; tek_ = [(k, None) for k, v in DG.items() if k not in bag and not v[2]]   # adacik: kendi ortasindan gecen kisa iz
    for n, (u, v) in enumerate(S_ + tek_):
        p = np.array(DG[u][:2]); q = np.array(DG[v][:2]) if v else p + 420 * np.array([math.sin(n), math.cos(n)]); p = p if v else p - (q - p) * .6; L = np.hypot(*(q - p)); t = np.arange(0, L, 8.)
        if len(t) < 6: continue
        d = (q - p) / L; w_ = ss(0, 130, t) * ss(0, 130, L - t); s_ = w_ * ((vn(t / 260, t * 0 + n * 7.3, 301) - .5) * min(330, L * .42) + (vn(t / 80, t * 0 + n * 3.1, 302) - .5) * 62); Q = p + d * t[:, None] + np.array([-d[1], d[0]]) * s_[:, None]
        h = nd.gaussian_filter1d(yh_(Q[:, 0], Q[:, 1]), 7, mode='nearest'); T = np.gradient(Q, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; of = 3. if R.random() < .4 else 30.; y = (h > 2) & (koyden(Q[:, 0], Q[:, 1]) > 20); P_.append(Q[y]); H_.append(h[y]); T_.append(T[y]); O_.append(np.full(int(y.sum()), of))
    YA, YAH, YAT, YOF = np.vstack(P_), np.concatenate(H_), np.vstack(T_), np.concatenate(O_); AG = cKDTree(YA); print('dugum', len(DG), 'patika', len(S_), 'adacik', len(tek_), 'nokta', len(YA), 'km %.0f' % (len(YA) * 8 / 1000), flush=True)


# yer sekli: butun dunyada su asinmasi (plan/dogal.py), colde ruzgarin yigdigi kumul (plan/kumul.py), kayalik ulkelerde tabakali sert kaya
DG_ = np.load(KOK + '_tmp/sehir/dogal.npz') if os.path.exists(KOK + '_tmp/sehir/dogal.npz') else None; KUM = np.load(KOK + '_tmp/sehir/kumul.npy')
if DG_ is not None: DH, DX = DG_['h'].astype('f4'), float(DG_['dx']); DR = DH - nd.gaussian_filter(DH, 14); YAH = DG_['YK'].astype(float) if len(DG_['YK']) == len(YAH) else YAH; ANA = (YA, YAH, YAT, AG)
dgl = lambda A, x, z, o=1: nd.map_coordinates(A, [(np.asarray(z, float) - Z0) / DX - .5, (np.asarray(x, float) - X0) / DX - .5], order=o, mode='nearest')
TABAKA = dict(earth=(1., 30.), stone=(1., 24.), waterfall=(.6, 26.), lightning=(.45, 34.), rivers=(.5, 20.), iron=(.3, 34.), water=(.25, 18.))


def agir(x, z, ad):   # noktadaki ulke agirliklari
    D = np.stack([np.hypot(x - a, z - b) / r for a, b, r in UW]); k = np.exp(-(D - D.min(0)) * 26); k /= k.sum(0); return sum((k[i] * ad.get(c[0], 0.) for i, c in enumerate(CO)), np.zeros(np.shape(x)))


def dogal(x, z):
    q1, q2 = 9 * (fbm(x, z, 46, 95) - .5), 9 * (fbm(x, z, 46, 97) - .5); h = dgl(DH, x + q1, z + q2) * .5 + .125 * (dgl(DH, x + q1 + 9, z + q2) + dgl(DH, x + q1 - 9, z + q2) + dgl(DH, x + q1, z + q2 + 9) + dgl(DH, x + q1, z + q2 - 9))
    t = agir(x, z, {k: v[0] for k, v in TABAKA.items()})
    if t.max() > .02:   # yatay sert tabakalar: sarp kaya bandi + altinda dokuntu etegi; her yerde degil (gurultuyle acilip kapanir)
        a = agir(x, z, {k: v[1] for k, v in TABAKA.items()}) + 24. * (1 - agir(x, z, {k: 1. for k in TABAKA})); y = h + 7 * (fbm(x, z, 90, 98) - .5) + 3 * (fbm(x, z, 22, 99) - .5); f = y / a - np.floor(y / a); g = np.where(f < .62, f * .55, np.where(f < .74, .341 + (f - .62) * 4.1, .833 + (f - .74) * .642)); h = h + (g - f) * a * t * ss(.38, .56, fbm(x, z, 330, 100)) * ss(6, 22, h)
    c = agir(x, z, dict(wind=1.))
    for e_ in ELR:
        if getattr(e_, 'kumsuz', 0): c = c * (1 - np.clip(e_.w(x, z) * 1.6, 0, 1))   # elle parsel kum istemiyorsa (Bes Muhur kanyonu Nehir Ulkesi'nde)
    if c.max() > .02: r = .72; u, v = (x * math.cos(r) - z * math.sin(r)) / 5, (x * math.sin(r) + z * math.cos(r)) / 5; h = h + c * nd.map_coordinates(KUM, [v % 1024, u % 1024], order=1, mode='wrap') * (.12 + .95 * ss(.3, .68, fbm(x, z, 900, 96)))   # kum denizi ile cakilli duzluk birbirini izler
    return h


def dogal_dereler():   # havzasi yeterince genis su yollari: kaynaktan denize / nehre / kendinden buyuk dereye
    al, A, dip = DG_['al'], DG_['A'].ravel(), DG_['dip'].ravel(); m = DH.shape[1]; esik = dict(wind=99., rain=6.0, grass=6.5, sound=6.4, fire=6.15, rivers=5.95, hotwater=6.15, waterfall=5.95, water=6.1, waves=6.1, whirlpool=6.1, earth=6.4, stone=6.4, lightning=6.35, frost=6.3, iron=6.4, north=6.5)
    z, x = np.divmod(np.arange(0, al.size), m); kb = np.array([[esik[ulke(X0 + (i * 64 + 32) * DX, Z0 + (j * 64 + 32) * DX)] for i in range(m // 64 + 1)] for j in range(DH.shape[0] // 64 + 1)]); E = kb[z // 64, x // 64]; su = (A > E) & ~dip; gl = np.zeros(al.size, bool); gl[al[su]] = True; bas = np.flatnonzero(su & ~gl); bas = bas[np.argsort(A[bas])]; uz = {}; gor = np.zeros(al.size, bool); L = []
    for b in bas:   # en uzun kol ana dere olur: once uzunluga bak
        k, n = int(b), 0
        while su[k] and al[k] != k and n < 6000: k = int(al[k]); n += 1
        uz[int(b)] = n
    for b in sorted(uz, key=lambda b: -uz[b]):
        k = b; P = []
        while True:
            P.append(k)
            if gor[k] or dip[k] or al[k] == k: break
            gor[k] = True; k = int(al[k])
        if len(P) < 22: continue
        P = np.array(P); q = np.c_[X0 + (P % m + .5) * DX, Z0 + (P // m + .5) * DX]; u = q.copy(); u = nd.gaussian_filter1d(u, 2.6, axis=0, mode='nearest'); u[0], u[-1] = q[0], q[-1]; t = np.arange(len(u)) * DX; T = np.gradient(u, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; e = np.gradient(nd.gaussian_filter1d(DH.ravel()[P].astype(float), 4)) / -DX; o = 13 * (1 - ss(.02, .12, e)) * np.sin(t / 37 + b % 7) * np.minimum(1, np.minimum(t, t[::-1]) / 90); u[:, 0] -= T[:, 1] * o; u[:, 1] += T[:, 0] * o
        g = np.clip(2.4 + 4.4 * (10 ** (A[P] - 6.)) ** .45, 2.6, 17.) * np.minimum(1, .45 + np.arange(len(P)) / 30.); L.append([(float(a), -float(c), 0., float(w_)) for (a, c), w_ in zip(u[::2], g[::2])])
    print('dogal dere', len(L), 'km %.0f' % (sum(len(l) for l in L) * 2 * DX / 1000), flush=True); return L


def yer0(x, z):   # dere / duzluk oncesi yer
    x, z = np.asarray(x, float), np.asarray(z, float); rd, i = AG.query(np.stack([x, z], -1).reshape(-1, 2), k=12); _w = 1 / (rd + 6) ** 2; rh = ((YAH[i] * _w).sum(1) / _w.sum(1)).reshape(x.shape); rd = rd + YOF[i]; rd = rd.min(1).reshape(x.shape); d = ham(x, z); kv = koyden(x, z, 0, 1); M = dogal(x, z)
    fk = np.abs(M - rh); b = np.clip(fk * 2.6, 12, 95); t = ss(5.5, 5.5 + b, rd + 5 * (fbm(x, z, 30, 52) - .5) * ss(5, 12, rd)); h = rh * (1 - t) + M * t + 1.3 * (fbm(x, z, 26, 53) - .5) * ss(8, 30, rd) + .5 * (fbm(x, z, 7, 54) - .5) * ss(8, 16, rd)
    k = ss(0, 200, kenar(x, z)) * ss(0, 150, kv) * ss(1., 7., d); return d * (1 - k) + h * k, rd, k


HY = nd.gaussian_filter(H, 5.); nd_ham = lambda x, z: bil(HY, x, z)
# ---------------------------------------------------------------- ozellikler (tum kareler icin once toplanir)
if ISCI < 0 and '--el' not in sys.argv: patikalar()
SELALE = []; AKT = [[], []]; DUZ, DERE, GOL, ISLER, POI = [], [], [], [], []   # duzluk (x,z,r,y,toprak), dere noktalari, gol (x,z,y,rx,rz), yerlestirme isleri
TEMA = {}; YOLLU = {}
for a, b in (KAR if ISCI < 0 and '--el' not in sys.argv else ()):
    m = (YA[:, 0] >= X0 + a * B) & (YA[:, 0] < X0 + a * B + B) & (YA[:, 1] >= Z0 + b * B) & (YA[:, 1] < Z0 + b * B + B); i = np.nonzero(m)[0]; i = i[koyden(YA[i, 0], YA[i, 1]) > 60] if len(i) else i; YOLLU[(a, b)] = i[YOF[i] < 1] if (YOF[i] < 1).sum() > 25 else i   # ana yollu kare yolun cevresine dizilir


OYUN = ('inn', 'camp', 'ruin', 'shrine', 'onsen', 'tower', 'checkpoint')   # yapiyi + kisileri + etkilesimi oyunun yol ustu yer kurucusu yapar (PoiBuilder)
YON = dict(fire='Yaprak', rivers='Nehir', wind='Rüzgâr', rain='Yağmur', grass='Çimen', stone='Taş', earth='Kaya', waterfall='Şelale', sound='Pirinç', hotwater='Buhar', frost='Kırağı', lightning='Bulut', iron='Demir', north='Kuzey', water='Sis', waves='Dalga', whirlpool='Girdap')
TURAD = dict(inn=('Hanı', 'Yolcu Hanı', 'Kervan Durağı'), camp=('Haydut Kampı', 'Kaçak Ninja Kampı', 'Soyguncu İni'), ruin=('Harabesi', 'Yıkık Kalesi', 'Unutulmuş Sığınağı'), shrine=('Tapınağı', 'Mabedi', 'Sunağı'), onsen=('Kaplıcası', 'Pınarı'), tower=('Gözetleme Kulesi',), checkpoint=('Sınır Karakolu',), hamlet=('Mezrası', 'Köyü', 'Çiftliği'))
NERE = ('Yolu', 'Tepesi', 'Geçidi', 'Deresi', 'Korusu', 'Yamacı', 'Eteği', 'Düzlüğü', 'Boğazı', 'Kavşağı', 'Pınarı', 'Koyağı', 'Sırtı', 'Beli', 'Çayırı', 'Kuytusu', 'Taşlığı', 'Dönemeci', 'Ovası', 'Burnu', 'Köşesi'); ADSAY = {}
def isim(K, tur):
    if tur not in TURAD: return ''
    n = ADSAY[(K.u, tur)] = ADSAY.get((K.u, tur), -1) + 1; return f"{YON[K.u]} {NERE[(n + len(tur)) % 21]} {TURAD[tur][n % len(TURAD[tur])]}"


# noktalar: _tmp/sehir/saha.py (oyundaki Game.saha_yeri ile ayni hesap). oyunun ozel mekanlari (legend_paths / kg_paths / contracts / tailed_beasts / hozuki_castle): agac, ev ve tarla girmez. (harita x, y, yaricap)
_c = {c['id']: (c['x'], c['y']) for c in w['countries']}
OZEL = [(6500, -7500, 90), (4300, 7600, 90), (8000, -9500, 90), (-12900, 5750, 140)] + [(x, y, 85) for x, y in ((690, 11680), (-900, -4300), (9900, 6300), (3440, -4700), (-13408, 855), (-5839, 11674), (-22300, 20100), (-7435, 13443), (17848, -5164), (4372, 32388), (8200, 7900), (27040, 22530), (3740, -3000), (-19070, -7200), (-18900, 16800), (5040, -7900))] \
    + [(x, y, 190) for x, y in ((-27000, -14000), (24000, -16000), (-26000, 27000), (30000, 29000), (26500, 23500), (15900, -7100), (-10400, 5940), (-4500, 17500), (-9000, 33000))]


class Kare:
    def __init__(s, a, b):
        s.a, s.b = a, b; s.R = random.Random(a * 977 + b * 31 + 5); s.cx, s.cz = X0 + (a + .5) * B, Z0 + (b + .5) * B; s.u = ulke(s.cx, s.cz); s.U = U[s.u]; s.yi = YOLLU[(a, b)]; s.vahsi = not len(s.yi) or YOF[s.yi].min() > 1; s.gizli = not len(s.yi) or YOF[s.yi].min() > 10; s.dol = [(x, -y, r) for x, y, r in OZEL if abs(x - s.cx) < B / 2 + r and abs(-y - s.cz) < B / 2 + r]

    def yol(s, f): i = s.yi[int(f * (len(s.yi) - 1))]; return YA[i], YAT[i], YAH[i]

    def yer(s, r, uz=None, dene=60):   # yol kenarinda r yaricapli bos duzluk; (x, z, yola bakan yon, kot)
        for _ in range(dene):
            if not len(s.yi): return None
            p, t, h = s.yol(s.R.uniform(.12, .88)); k = s.R.choice((-1, 1)); o = (uz or 15) + r * s.R.uniform(1., 1.25); x, z = p[0] - t[1] * k * o, p[1] + t[0] * k * o
            pay = r + 12 if r > 50 else 20
            if abs(x - s.cx) > B / 2 - pay or abs(z - s.cz) > B / 2 - pay: continue
            rd = AG.query((x, z))[0]
            if rd < r * .93 + 9 or koyden(np.array(x), np.array(z)) < r + 25 or kenar(np.array(x), np.array(z)) < r + 20 or ham(np.array([x]), np.array([z]))[0] < 3: continue
            if any(math.hypot(x - a, z - b) < r + c + 8 for a, b, c in s.dol): continue
            s.dol.append((x, z, r)); return x, z, math.atan2(p[0] - x, p[1] - z), float(h)
        return None

    def poi(s, tur, x, z, yaw=0., evler=None):
        d = dict(id=f'p{s.a}_{s.b}_{len(POI)}', t=tur, x=round(x, 1), y=round(-z, 1), yaw=round(-math.degrees(yaw), 1), name=isim(s, tur), country=s.u)
        if evler: d['evler'] = [[round(e[0] - x, 1), round(z - e[1], 1)] for e in evler]
        POI.append(d)


def ek(ad, u):   # ulkeye uyan rural_ modeli
    for e in (u['ek'], {'_kiyi': '', '_sicak': '', '_kar': '', '_col': '_kaya', '_kaya': ''}.get(u['ek'], '')):
        if ad + e in OLC: return ad + e
    return ad


KOY = []   # sonuc: (ad, x, z, yaw, s, dz, boya)
def koy(ad, x, z, yaw=0., s=1., dz=0., renk=-1.): KOY.append((ad, x, z, yaw, s, dz, renk))


def donuk(x, z, yaw, a, b): return x + math.cos(yaw) * a + math.sin(yaw) * b, z - math.sin(yaw) * a + math.cos(yaw) * b   # a: sag, b: on


def evler(K, n, r=None, takim=None, cit=True):   # kucuk yerlesim: ortada avlu + kuyu, evler avluya bakar, kenarda is yeri
    r = r or 20 + n * 3.2; y = K.yer(r, 18)
    if not y: return None
    x, z, yaw, h = y; DUZ.append((x, z, r + 4, h + .4, 0.)); DUZ.append((x, z, r * .5, None, .8)); R = K.R; T = takim or K.U['ev']; d = []
    for i in range(n * 6):
        if len(d) >= n: break
        ad = T[(len(d) + i // 5) % len(T)]; o = OLC[ad]; g = max(o[2] - o[1], o[6] - o[5]) / 2; a = yaw + math.pi / 2 + (len(d) + .5) * math.tau * .86 / n * (1 if i < n * 2 else R.uniform(.7, 1.4)) + R.uniform(-.12, .12); m = r - g - R.uniform(0, 2.5); px, pz = x + math.sin(a) * m, z + math.cos(a) * m
        if any(math.hypot(px - q0, pz - q1) < g + q2 + 1.2 for q0, q1, q2 in d): continue
        for t in np.arange(r * .4, m - g + 2, 3.): DUZ.append((x + math.sin(a) * t, z + math.cos(a) * t, 2.6, None, .7))   # avludan kapiya patika
        d.append((px, pz, g)); koy(ad, px, pz, math.atan2(x - px, z - pz) + R.uniform(-.1, .1), 1., 0., float(R.choice((0, 0, 1, 3, 6))))
    koy('well_stone', x, z); B_ = ('crates_barrels', 'konoha_life_firewood', 'konoha_life_rain_barrel', 'laundry_line', 'konoha_life_bench', 'npc_st_supply_stack')
    for i in range(6): a = R.uniform(0, 6.28); m = r * R.uniform(.25, .48); koy(R.choice(B_), x + math.sin(a) * m, z + math.cos(a) * m, a + math.pi)
    for i in (-1, 1): px, pz = donuk(x, z, yaw, i * 4.5, r + 2); koy('stone_toro', px, pz, yaw)
    if not K.vahsi or K.R.random() < .45: K.poi('hamlet', x, z, yaw, d)
    return x, z, yaw, h, r


def tarla(K, x, z, yaw, h, r, celtik=True):   # yerlesimin yaninda duzgun tarlalar
    for i in range(4):
        px, pz = donuk(x, z, yaw, (r + 24) * (1 if i < 2 else -1), (i % 2) * 24 - 12)
        if AG.query((px, pz))[0] < 24 or koyden(np.array(px), np.array(pz)) < 30: continue
        DUZ.append((px, pz, 19, h + .2, .15)); koy('konoha_paddy_plot' if celtik else 'npc_st_seed_bed', px, pz, yaw + math.pi / 2)
    px, pz = donuk(x, z, yaw, r * .2, -r * .55); koy('haystack' if 'haystack' in OLC else 'crates_barrels', px, pz)


def t_tarla_koyu(K):
    e = evler(K, K.R.randint(6, 9)); e and tarla(K, *e)
def t_celtik(K):
    e = evler(K, 4); e and tarla(K, *e); e = evler(K, 3); e and tarla(K, *e)
def t_kaya_koyu(K): evler(K, K.R.randint(6, 8)); tek(K, 'rural_shrine', 10)
def t_kar_koyu(K): evler(K, K.R.randint(6, 9)); tek(K, 'rural_tower', 8)
def t_col_koyu(K): evler(K, K.R.randint(6, 8)); tek(K, 'rural_dock', 0) if False else None
def t_yikik_koy(K): evler(K, 6, 48); evler(K, 5, 44)
def t_batik_koy(K):
    e = evler(K, 7)
    if e: x, z, yaw, h, r = e; px, pz = donuk(x, z, yaw, 0, -r - 26); GOL.append((px, pz, h - 1.6, 34, 24))


def tek(K, ad, r, uz=14, toprak=.7, don=0., s=1., poi=None):
    ad = ek(ad, K.U) if ad.startswith('rural_') else ad; o = OLC[ad]; r = r or max(o[2] - o[1], o[6] - o[5]) / 2 * s + 2; y = K.yer(r, uz)
    if not y: return None
    x, z, yaw, h = y; DUZ.append((x, z, r + 2, h + .3, toprak)); tur = ad.split('_')[1]
    if ad.startswith('rural_') and tur in OYUN and not (K.vahsi and K.R.random() > .3): K.poi(tur, x, z, yaw + don)
    else: koy(ad, x, z, yaw + don, s)
    return y


def t_han(K):
    y = tek(K, 'rural_inn', 16)
    if y:
        for i in (-1, 1): px, pz = donuk(y[0], y[1], y[2], i * 13, 12); koy('konoha_life_bench', px, pz, y[2]); px, pz = donuk(y[0], y[1], y[2], i * 6, 16.5); koy('stone_toro', px, pz, y[2])
        px, pz = donuk(y[0], y[1], y[2], -15, 4); koy('vending_cart', px, pz, y[2]); px, pz = donuk(y[0], y[1], y[2], 15, -5); koy('crates_barrels', px, pz, y[2])
    evler(K, 3, 24)


def t_dev_orman(K):   # dev agac korusu
    for _ in range(9):
        y = K.yer(17, 22)
        if y: koy(K.R.choice(('tree_konoha_giant_a', 'tree_konoha_giant_b', 'tree_konoha_giant_c', 'flora_giant_forest_a', 'flora_giant_forest_c')), y[0], y[1], K.R.uniform(0, 6.28), K.R.uniform(.9, 1.25), -.8)
    y = tek(K, 'log_fallen_giant', 14, toprak=.1); tek(K, 'konoha_small_shrine', 5, toprak=.4)


def t_golet(K):
    y = K.yer(58, 20)
    if not y: return t_kamp(K)
    x, z, yaw, h = y; rx, rz = K.R.uniform(40, 54), K.R.uniform(32, 44); GOL.append((x, z, h - 1.8, rx, rz)); px, pz = donuk(x, z, yaw, 0, 1.)   # iskele yol yonunde
    a = yaw; k = 1 / math.sqrt((math.sin(a) / rx) ** 2 + (math.cos(a) / rz) ** 2); koy(ek('rural_dock', K.U), x + math.sin(a) * (k - 3), z + math.cos(a) * (k - 3), yaw + math.pi, 1., 0.); K.poi('golet', x + math.sin(a) * (k + 6), z + math.cos(a) * (k + 6))
    for i in range(34): a = K.R.uniform(0, 6.28); m = K.R.uniform(.97, 1.1); koy(K.R.choice(('gc_reeds_a', 'gc_reeds_b', 'gc_water_swamp_reeds', *GRA)), x + math.sin(a) * rx * m, z + math.cos(a) * rz * m, a, K.R.uniform(.6, 1.2), -.2)
    for i in range(14): a = K.R.uniform(0, 6.28); m = K.R.uniform(.55, .85); koy('gc_lily_pads', x + math.sin(a) * rx * m, z + math.cos(a) * rz * m, a, K.R.uniform(1., 2.), ('su', h - 1.78))
def t_donmus_gol(K): t_golet(K)


def t_tapinak(K):   # yol ayrimi -> torolu yol -> tapinak
    y = tek(K, 'rural_shrine', 15, 44)
    if y:
        x, z, yaw, h = y; rd = AG.query((x, z))[0]
        for m in np.arange(13, rd - 7, 8):
            for i in (-1, 1): px, pz = donuk(x, z, yaw, i * 3.2, m); koy('stone_toro', px, pz, yaw + math.pi / 2 * i)
        for m in np.arange(10, rd - 3, 6): px, pz = donuk(x, z, yaw, 0, m); DUZ.append((px, pz, 3.4, None, .85))
    tek(K, 'rural_monument', 7)


def t_bambu(K):
    for _ in range(3):
        y = K.yer(46, 12)
        if not y: continue
        for i in range(120): a = K.R.uniform(0, 6.28); m = 46 * math.sqrt(K.R.random()); koy('flora_bambu_' + K.R.choice('ABC'), y[0] + math.sin(a) * m, y[1] + math.cos(a) * m, a, K.R.uniform(.9, 1.5), -.3)
    K.dol = [d for d in K.dol if any(d[0] == o[0] and d[1] == -o[1] for o in OZEL)]; tek(K, 'konoha_teahouse' if K.u == 'fire' else 'rural_inn', 13)


def t_karakol(K):
    p, t, h = K.yol(.5); K.poi('checkpoint', p[0], p[1], math.atan2(t[0], t[1]) + math.pi / 2); tek(K, 'rural_tower', 8); y = tek(K, 'rural_camp', 12)


def t_degirmen(K):
    p = K.yer(26, 22)
    if p: x, z, yaw, h = p; DUZ.append((x, z, 20, h + .3, .6)); koy('tn_cark' if K.u == 'rivers' else 'konoha_farmhouse', x, z, yaw); px, pz = donuk(x, z, yaw, 13, 0); koy('crates_barrels', px, pz); px, pz = donuk(x, z, yaw, -13, 4); koy('laundry_line', px, pz, yaw); K.poi('degirmen', x, z); tarla(K, x, z, yaw, h, 18)
    evler(K, 3, 24)


def t_mezarlik(K):
    y = K.yer(32, 18)
    if y:
        x, z, yaw, h = y; DUZ.append((x, z, 34, h + .5, .25)); K.poi('mezarlik', x, z)
        if K.u == 'fire': koy('konoha_graveyard', x, z, yaw)
        else:
            for i in range(-3, 4):
                for j in range(-2, 3): px, pz = donuk(x, z, yaw, i * 6., j * 6.5); koy('stone_toro' if (i + j) % 3 else ek('rural_monument', K.U), px, pz, yaw, .8 if (i + j) % 3 else .45)
    tek(K, 'rural_shrine', 13)


def t_kamp(K):
    y = tek(K, 'rural_camp', 12, poi='kamp')
    if y: px, pz = donuk(y[0], y[1], y[2], 10, 3); koy('konoha_life_firewood', px, pz); px, pz = donuk(y[0], y[1], y[2], -10, -2); koy('npc_st_supply_stack', px, pz)
    y = tek(K, 'log_fallen_giant', 14, toprak=.1, s=.6)
def t_kervan(K):
    y = tek(K, 'rural_camp', 12, poi='kamp')
    if y:
        for i in range(5): a = i * 1.25; koy(('s2_esya_araba', 's2_esya_sandik', 's2_esya_golgelik', 'npc_st_water_desert', 's2_esya_bank')[i], y[0] + math.sin(a) * 12, y[1] + math.cos(a) * 12, a)
    tek(K, 'rural_inn', 14)


def t_talim(K):   # yol kenari talim sahasi
    y = K.yer(26, 16)
    if y:
        x, z, yaw, h = y; DUZ.append((x, z, 28, h + .3, 1.)); K.poi('talim', x, z); koy('konoha_training_stumps', x, z, yaw)
        for i in range(-2, 3): px, pz = donuk(x, z, yaw, i * 7., -17); koy('konoha_kunai_targets' if i % 2 else 'konoha_training_stumps', px, pz, yaw)
    t_dev_orman(K)


def t_cayir(K): tek(K, 'rural_monument', 7); tek(K, 'konoha_park_pavilion', 6)
def t_gozcu(K): tek(K, 'rural_tower', 8); tek(K, 'rural_camp', 12); evler(K, 3, 24)


def t_harabe(K):
    for _ in range(3): tek(K, 'rural_ruin', 12, toprak=.4, poi='harabe')
    tek(K, 'rural_monument', 7)
def t_col_harabe(K):
    T = [m for m in OLC if m.startswith('s2_') and 'yikik' in m and OLC[m][2] - OLC[m][1] < 30]; evler(K, 6, 52, T[:8]); tek(K, 'rural_ruin', 12, poi='harabe')
def t_col_bos(K): tek(K, 'rural_monument', 7); tek(K, 'rural_ruin', 12, poi='harabe')


def t_savas(K):   # eski savas alani: cukurlar, kirik kule, anit
    for _ in range(7):
        y = K.yer(K.R.uniform(9, 17), 12)
        if y: DUZ.append((y[0], y[1], 8, ('cukur', K.R.uniform(2.5, 4.5)), .9))
    for _ in range(2): tek(K, 'rural_ruin', 12, toprak=.6, poi='savas')
    tek(K, 'rural_monument', 7)
    for _ in range(14):
        y = K.yer(3, 8)
        if y: koy(K.R.choice(('banner_flag', 'dead_tree_ame_b', 'flora_kutuk_A')), y[0], y[1], K.R.uniform(0, 6.28))


def t_magara(K):   # kayaliga acilan magara agzi
    ad = {'wind': 'cave_mouth_canyon', 'frost': 'cave_mouth_ice', 'iron': 'cave_mouth_ice', 'fire': 'cave_mouth_forest', 'water': 'cave_mouth_sea', 'rivers': 'cave_mouth_granite'}.get(K.u, 'cave_mouth_granite'); y = K.yer(24, 34)
    if y: x, z, yaw, h = y; DUZ.append((x, z, 15, h + .3, .7)); koy(ad, x, z, yaw, 1.25, -.6); K.poi('magara', *donuk(x, z, yaw, 0, 18)); [koy(K.R.choice(GRA), *donuk(x, z, yaw, K.R.uniform(-26, 26), K.R.uniform(-22, -6)), K.R.uniform(0, 6), K.R.uniform(2., 4.), -1.) for _ in range(12)]
    t_kamp(K)
def t_siginak(K): t_magara(K); t_harabe(K)


def t_ocak(K):   # tas ocagi
    y = K.yer(30, 18)
    if y: x, z, yaw, h = y; DUZ.append((x, z, 30, h - 1.5, 1.)); K.poi('ocak', x, z); koy('konoha_quarry_yard', x, z, yaw); koy('cave_mouth_mine', *donuk(x, z, yaw, 0, -27), yaw, 1.1, -.4); [koy('talus_granite', *donuk(x, z, yaw, K.R.uniform(-24, 24), K.R.uniform(-16, 18)), K.R.uniform(0, 6), K.R.uniform(.3, .6), -.2) for _ in range(6)]
    evler(K, 4, 28)


def t_kaya_ormani(K):   # sutun kayalar
    T = G('kumo_crag_needle_a', 'kumo_crag_needle_b', 'kumo_crag_needle_c') if K.u == 'lightning' else G('rock_needle_karst_a', 'rock_needle_karst_b', 'rock_needle_karst_c')
    for _ in range(16):
        y = K.yer(17, 16)
        if y: koy(K.R.choice(T), y[0], y[1], K.R.uniform(0, 6.28), K.R.uniform(.5, 1.15), -3.)
    tek(K, 'rural_camp', 12, poi='kamp')


def t_mantar(K):
    for _ in range(26):
        y = K.yer(K.R.uniform(6, 12), 8)
        if y: koy(K.R.choice(('ks_mantar', 'mushroom_giant_a', 'mushroom_giant_b', 'mushroom_giant_c')), y[0], y[1], K.R.uniform(0, 6.28), K.R.uniform(.7, 1.4), -.3)
    tek(K, 'rural_camp', 12, poi='kamp')


def t_vaha(K):
    y = K.yer(60, 16)
    if y:
        x, z, yaw, h = y; GOL.append((x, z, h - 1.5, 32, 25)); K.poi('vaha', x, z)
        for i in range(42): a = K.R.uniform(0, 6.28); m = K.R.uniform(1.15, 1.75); koy(K.R.choice(('palm_oasis_a', 'palm_oasis_b', 'date_palm_a')), x + math.sin(a) * 32 * m, z + math.cos(a) * 25 * m, a, K.R.uniform(.7, 1.15), -.3)
        for i in range(90): a = K.R.uniform(0, 6.28); m = K.R.uniform(1.0, 1.6); koy(K.R.choice(('gc_wind_oasis_grass', 'gc_reeds_a')), x + math.sin(a) * 32 * m, z + math.cos(a) * 25 * m, a, K.R.uniform(.9, 1.7), -.1)
    evler(K, 5, 34); tek(K, 'rural_camp', 12, poi='kamp')


def t_boru_hat(K):   # Ame'nin su depolari (yol kenarina dizilen boru kopruler kalkti: kuru cimende duruyordu)
    evler(K, 4, 28); tek(K, 'water_tank', 4, s=2.)


def t_iskele_koyu(K):
    e = evler(K, K.R.randint(6, 8))
    if e:
        x, z, yaw, h, r = e; px, pz = donuk(x, z, yaw, 0, -r - 34); GOL.append((px, pz, h - 1.8, 46, 32))
        for i in (-1, 1): qx, qz = donuk(x, z, yaw, i * 14, -r - 8); koy(ek('rural_dock', K.U), qx, qz, yaw, .8)


def t_kaplica(K):   # buharli havuzlar
    y = tek(K, 'rural_onsen', 15)
    if y:
        for i in range(3):
            g = donuk(y[0], y[1], y[2], (i - 1) * 24, -27 - 6 * (i % 2)); GOL.append((*g, y[3] - .9 + 1.1 * (i == 1), 10, 8))
            for j in range(16): a = j / 16 * 6.28; koy(K.R.choice(GRA), g[0] + math.sin(a) * 11.5, g[1] + math.cos(a) * 9.5, a * 3, K.R.uniform(.5, 1.), -.2)
    evler(K, 5, 34)


def t_selale(K):   # 2026-12-21 kullanici: "selale koyuyon, bu su nerden geliyo diye dusunmuyon": yol kenarina yapay 30 m tepe + kaynaksiz
    return         # selale kaldirildi. Selale artik yalniz gercek derenin dik dustugu yerde (dere_selaleleri, dereler hesaplaninca).


def dere_selaleleri(P, lv, hw):   # dogal derenin 40-56 m icinde 12+ m dustugu yer: suyu yukaridan gelen, dere yonunde akan selale
    n = len(P); en = None
    for k in range(n - 6):
        w = 7 if k + 7 < n else 6; d = lv[k] - lv[k + w]
        if d >= 12 and (en is None or d > en[1]): en = (k, d, w)
    if en is None: return
    k, d, w = en; a, b = P[k, :2], P[k + w, :2]; x, z = (a + b) / 2
    if any(math.hypot(x - q[0], z - q[1]) < 420 for q in SELALE): return
    if koyden(np.array(x), np.array(z)) < 120 or AG.query((x, z))[0] < 45 or any(e.R[0] - 60 < x < e.R[2] + 60 and e.R[1] - 60 < z < e.R[3] + 60 for e in ELR): return
    f = (b - a) / (np.hypot(*(b - a)) + 1e-9); yaw = math.atan2(f[0], f[1]); sc = float(np.clip(d / 30., .55, 1.2)); alt = float(lv[k + w])
    ox, oz = a[0] + f[0] * 4 * sc, a[1] + f[1] * 4 * sc   # model kokeni = kayanin dudagi (su +z yonune, 6 m ileriye duser)
    SELALE.append((ox, oz)); koy('water_fall_m', ox, oz, yaw, sc, ('yol', alt - .5 * sc))
    px, pz = donuk(ox, oz, yaw, 0, 12 * sc); DUZ.append((px, pz, 17 * sc, alt + .2, .6))   # model goletinin tabani: alt dere kotunda
    R_ = random.Random(int(ox * 7 + oz * 13))
    for _ in range(18): t_ = R_.uniform(0, 6.28); koy(R_.choice(OT['selale']), px + math.sin(t_) * 22 * sc, pz + math.cos(t_) * 18 * sc, t_, R_.uniform(.7, 1.6), -.4)
    u_ = ulke(px, pz); POI.append(dict(id=f'sel_{len(SELALE)}', t='selale', x=round(px, 1), y=round(-pz, 1), yaw=round(-math.degrees(yaw), 1), name=isim(types.SimpleNamespace(u=u_), 'selale'), country=u_))


def _selale_eski(K):   # yalniz Gercegin Selalesi (elle parsel yapilana kadar)
    y = K.yer(60, 40)
    if y:
        x, z, yaw, h = y; GOL.append((x, z, h - 1.5, 34, 26)); g = donuk(x, z, yaw, 0, -47); koy('water_fall_m', *g, yaw, 1., -1.5); DUZ.append((*donuk(x, z, yaw, 0, -95), 44, h + 30, 0.)); K.poi('selale', *donuk(x, z, yaw, 0, 34))
        for i in range(30): a = K.R.uniform(0, 6.28); koy(K.R.choice(GRA), x + math.sin(a) * 37, z + math.cos(a) * 29, a, K.R.uniform(.7, 1.9), -.4)
    tek(K, 'rural_shrine', 13)


# ---------------------------------------------------------------- yabani sahneler (2026-12-20 tam kapsam): yolsuz kareler bunlarla farklilasir
def coklu(K, n, r, uz, f):
    for _ in range(n):
        y = K.yer(r, uz)
        if y: f(*y)


def serp(K, x, z, r0, r1, n, L, s0=.7, s1=1.4, dz=-.2):
    for _ in range(n): a, m = K.R.uniform(0, 6.28), math.sqrt(K.R.uniform(r0 * r0, r1 * r1)); koy(K.R.choice(L), x + math.sin(a) * m, z + math.cos(a) * m, a * 3, K.R.uniform(s0, s1), dz)


def t_ucurum(K):   # kaya duvari: arkasi yuksek duzluk, onunde dokuntu
    C = dict(wind=('cliff_canyon_red_b', 'cliff_canyon_red_c'), earth=('cliff_granite_grey_a', 'cliff_granite_grey_b', 'cliff_granite_grey_c'), frost=('cliff_basalt_dark_a', 'cliff_basalt_dark_b'), iron=('cliff_basalt_dark_b', 'cliff_basalt_dark_c'), hotwater=('cliff_basalt_dark_a', 'cliff_basalt_dark_c')).get(K.u, ('cliff_crag_pale_a', 'cliff_crag_pale_b', 'cliff_crag_pale_c'))
    tl = dict(wind='talus_canyon', frost='talus_ice', iron='talus_ice', hotwater='talus_volcanic').get(K.u, 'talus_crag'); y = K.yer(52, 46)
    if not y: return t_kamp(K)
    x, z, yaw, h = y; s = K.R.uniform(.42, .62); n = K.R.choice((3, 4, 5)); DUZ.append((*donuk(x, z, yaw, 0, -62), 30 + n * 5, h + 68 * s, 0.))
    for i in range(n): a = (i - (n - 1) / 2) * 34 * s * 1.05; koy(K.R.choice(C), *donuk(x, z, yaw, a, -24 - 5 * abs(math.sin(i * 1.7))), yaw + K.R.uniform(-.08, .08), s * K.R.uniform(.95, 1.1), -3.); koy(tl, *donuk(x, z, yaw, a, -10), yaw + K.R.uniform(-.3, .3), K.R.uniform(.8, 1.2), -.4)
    serp(K, x, z, 8, 34, 9, GRA, .8, 2.4, -.5)
    if K.R.random() < .4 and K.u not in ('wind', 'rain'): GOL.append((*donuk(x, z, yaw, 0, 4), h - 1.6, 20, 13)); koy('water_cascade', *donuk(x, z, yaw, 0, -11), yaw, 1.3, -1.)


def t_kok_kemer(K):   # yoldan gecen dev kok kemerleri + yosunlu dev agaclar
    for f in (.3, .5, .7):
        if not len(K.yi): break
        p, t, h = K.yol(f)
        if all(math.hypot(p[0] - a, p[1] - b) > c + 20 for a, b, c in K.dol): koy(K.R.choice(('root_deathforest_arch_a', 'root_deathforest_arch_b')), p[0], p[1], math.atan2(t[0], t[1]), K.R.uniform(.9, 1.25), -1.); K.dol.append((p[0], p[1], 15))
    coklu(K, 5, 19, 24, lambda x, z, yw, h: (koy(K.R.choice(('tree_deathforest_giant_a', 'tree_deathforest_giant_b')), x, z, K.R.uniform(0, 6.28), K.R.uniform(.6, .85), -1.), serp(K, x, z, 7, 18, 8, ('gc_fern_a', 'gc_fern_b', 'gc_moss_mound_a', 'gc_mushrooms_a'), 1.2, 2.2, -.04)))


def t_devrik(K):   # firtinada devrilmis koru
    yon_ = K.R.uniform(0, 6.28); coklu(K, 9, 14, 12, lambda x, z, yw, h: (koy('log_fallen_giant', x, z, yon_ + K.R.uniform(-.35, .35), K.R.uniform(.6, 1.1), -.4), serp(K, x, z, 5, 13, 5, ('flora_kutuk_A', 'gc_fern_a', 'gc_mushrooms_a', 'flora_shrub_c'), .9, 1.6)))


def t_tas_cember(K):   # eski ayin yeri: cember dizilmis dikilitaslar
    y = K.yer(30, 20)
    if y:
        x, z, yaw, h = y; n = K.R.choice((7, 8, 9, 11)); DUZ.append((x, z, 28, h + .5, .25)); r = K.R.uniform(15, 21); ad = K.R.choice(('rock_needle_karst_a', 'rock_needle_karst_c', 'flora_granit_A'))
        for i in range(n): a = i / n * 6.283; koy(ad, x + math.sin(a) * r, z + math.cos(a) * r, a * 2, K.R.uniform(.13, .19) if 'needle' in ad else K.R.uniform(2.2, 3.4), -.6)
        koy(ek('rural_monument', K.U), x, z, yaw, K.R.uniform(.8, 1.1)); [koy('stone_toro', *donuk(x, z, yaw, s * 3.5, r + 4), yaw) for s in (-1, 1)]


def t_goller(K):   # zincir goletler
    for i in range(K.R.choice((3, 4, 5))):
        y = K.yer(27, 14)
        if not y: continue
        x, z, yaw, h = y; rx, rz = K.R.uniform(13, 23), K.R.uniform(11, 18); GOL.append((x, z, h - 1.4, rx, rz))
        for _ in range(16): a, m = K.R.uniform(0, 6.28), K.R.uniform(1., 1.15); koy(K.R.choice(('gc_reeds_a', 'gc_reeds_b', *GRA)), x + math.sin(a) * rx * m, z + math.cos(a) * rz * m, a, K.R.uniform(.6, 1.3), -.2)
        [koy('gc_lily_pads', x + math.sin(a) * rx * .6, z + math.cos(a) * rz * .6, a, 1.4, ('su', h - 1.38)) for a in (.5, 2.2, 4.1)]


def t_kiraz(K):   # kiraz korusu + cardak
    y = K.yer(48, 16)
    if y:
        x, z, yaw, h = y; DUZ.append((x, z, 12, h + .4, .3)); koy('konoha_park_pavilion', x, z, yaw)
        for i in range(46): a, m = K.R.uniform(0, 6.28), math.sqrt(K.R.uniform(170, 2300)); koy('tree_sakura', x + math.sin(a) * m, z + math.cos(a) * m, a, K.R.uniform(.8, 1.35), -.3)
        [koy('konoha_life_bench', *donuk(x, z, yaw, s * 7, 6), yaw + math.pi) for s in (-1, 1)]


def t_oduncu(K):   # oduncu ocagi: kulube, istif, kesilmis kutukler
    y = K.yer(28, 18)
    if y:
        x, z, yaw, h = y; DUZ.append((x, z, 25, h + .3, .75)); koy(K.R.choice(K.U['ev']), *donuk(x, z, yaw, -8, -9), yaw)
        for i in range(5): koy('konoha_life_firewood', *donuk(x, z, yaw, 5 + i * 3., -10), yaw)
        koy('log_fallen_giant', *donuk(x, z, yaw, 8, 4), yaw + 1.5, .7); koy('crates_barrels', *donuk(x, z, yaw, -12, 4), yaw); koy('npc_st_anvil', *donuk(x, z, yaw, -4, 1), yaw); serp(K, x, z, 20, 34, 18, ('flora_kutuk_A',), .8, 1.3, -.1)


def t_balikci(K):   # tek basina balikci kulubesi + golet
    y = K.yer(42, 16)
    if y:
        x, z, yaw, h = y; GOL.append((*donuk(x, z, yaw, 0, -12), h - 1.6, 27, 21)); g = donuk(x, z, yaw, -16, 18); DUZ.append((*g, 12, h + .3, .6)); koy(K.R.choice(K.U['ev']), *g, yaw + 2.6)
        koy('npc_st_fish_table', *donuk(x, z, yaw, -5, 17), yaw + 3.1); koy('konoha_boat_jetty', *donuk(x, z, yaw, 3, 11), yaw + math.pi, 1.2, 0.); koy('laundry_line', *donuk(x, z, yaw, 12, 19), yaw)


def t_tepe_mabet(K):   # torolu yokusla cikilan tepe mabedi
    y = K.yer(48, 24)
    if not y: return t_tapinak(K)
    x, z, yaw, h = y; g = donuk(x, z, yaw, 0, -10); Y = 12.; DUZ.append((*g, 17, h + Y, .4)); koy(ek('rural_shrine', K.U), *g, yaw)
    for i in range(6):
        DUZ.append((*donuk(x, z, yaw, 0, 8. + i * 5.2), 3.6, h + Y - 2 * (i + .5), .7))
        if i % 2 == 0: [koy('stone_toro', *donuk(x, z, yaw, s * 4.5, 8. + i * 5.2), yaw) for s in (-1, 1)]
    koy('sm_torii', *donuk(x, z, yaw, 0, 42), yaw, .55); serp(K, *g, 13, 17, 5, ('flora_pine_jp_a', 'flora_pine_jp_b'), .7, 1.)


def t_torii_yolu(K):   # yol boyunca art arda torii
    p0 = K.R.uniform(.3, .5)
    for i in range(9):
        if not len(K.yi): break
        j = min(len(K.yi) - 1, int(p0 * len(K.yi)) + i * 2); p, t = YA[K.yi[j]], YAT[K.yi[j]]
        if all(math.hypot(p[0] - a, p[1] - b) > c + 4 for a, b, c in K.dol): koy('sm_torii', p[0], p[1], math.atan2(t[0], t[1]), .5, -.1)
    tek(K, 'rural_shrine', 13)


def t_yikik_kopru(K):   # kurumus yatagin ustunde eski kopru ayaklari
    y = K.yer(44, 20)
    if y:
        x, z, yaw, h = y
        for i in range(-5, 6): DUZ.append((*donuk(x, z, yaw, i * 8, 5 * math.sin(i)), 8, ('cukur', 4.2), .7))
        for i in (-1, 1): koy(K.R.choice(('bridge_foot', 'bridge_stone_arch_m')), *donuk(x, z, yaw, i * 5, i * 19), yaw + math.pi / 2, .9, -1.)
        serp(K, x, z, 4, 40, 24, (*GRA, 'flora_kutuk_A'), .7, 2., -.4)
    tek(K, 'rural_ruin', 12, toprak=.4)


def t_kaya_bahce(K):   # katli kaya teraslari
    k_ = 'sandstone' if K.u == 'wind' else 'stone_masonry' if K.u in ('fire', 'rivers', 'grass') else 'rock'; T = [m for m in OLC if m.startswith('terrace_' + k_) and not m.endswith('slot_4')]
    def bir(x, z, yw, h):
        for i in range(5): a = yw + (i - 2) * .34; koy(K.R.choice(T), x - math.sin(a) * 13, z - math.cos(a) * 13, a, K.R.uniform(1., 1.35), -.5)
        DUZ.append((*donuk(x, z, yw, 0, -22), 9, h + 3.4, .1)); serp(K, x, z, 4, 17, 7, (*GRA, *K.U['kenar']), .7, 1.5)
    coklu(K, 4, 24, 14, bir)


def t_terk_han(K):
    tek(K, 'rural_ruin', 12, toprak=.4); tek(K, 'rural_ruin', 12, toprak=.4); y = tek(K, 'rural_inn', 15, toprak=.3)
    if y: serp(K, y[0], y[1], 12, 24, 12, ('dead_tree_ame_b', 'bush_a', 'bush_b', *GRA), .7, 1.4)


def t_cicek(K):   # cicek tarlalari: renk renk obekler
    C = G('gc_flowers_wild_a', 'gc_flowers_wild_b', 'gc_flowers_wild_c', 'gc_clover_patch')
    def bir(x, z, yw, h):
        c = K.R.choice(C)
        for i in range(210): a, m = K.R.uniform(0, 6.28), 25 * math.sqrt(K.R.random()); koy(c if K.R.random() < .8 else K.R.choice(C), x + math.sin(a) * m, z + math.cos(a) * m, a, K.R.uniform(1.3, 2.1), -.04)
    coklu(K, 7, 26, 10, bir); tek(K, 'konoha_park_pavilion', 6)


def t_siper(K):   # gecit gozetlemesi: kule + barikat
    y = tek(K, 'rural_tower', 9)
    if y: x, z, yaw, h = y; [koy('terrace_wood_pile_straight_2', *donuk(x, z, yaw, i * 8.6, 13), yaw, 1., -.4) for i in (-2, -1, 1, 2)]; [koy('banner_flag', *donuk(x, z, yaw, s * 6, 10), yaw) for s in (-1, 1)]; koy('npc_st_supply_stack', *donuk(x, z, yaw, 8, 2), yaw)
    tek(K, 'rural_camp', 12)


def t_kemik(K):   # eski dev yaratik kalintisi
    y = K.yer(34, 20)
    if y: koy(K.R.choice(('oz_kemik', 'oz_kafatasi')), y[0], y[1], K.R.uniform(0, 6.28), K.R.uniform(.45, .75), -2.); serp(K, y[0], y[1], 20, 33, 12, ('dead_tree_ame_a', 'dead_tree_ame_b', *GRA), .7, 1.6)


def t_volkan(K):   # kukurtlu tas ovasi: sicak goletler, siyah dokuntu
    for i in range(4):
        y = K.yer(22, 14)
        if y: GOL.append((y[0], y[1], y[3] - 1.1, 11, 9)); serp(K, y[0], y[1], 12, 19, 6, ('talus_volcanic',), .4, .8, -.3); serp(K, y[0], y[1], 11, 20, 26, ('gc_hot_sulphur_bits', *GRA), .8, 1.8, -.05)


SOG = ('frost', 'iron', 'north'); YAS = ('fire', 'grass', 'waterfall', 'rivers', 'hotwater', 'whirlpool', 'waves')
def yabani(u):   # 2026-12-20: yabani yerde esya sebepsiz durmaz. cogu kare yalniz arazi + bitki; arada magara, oduncu, balikci, tepe mabedi
    L = ['', '', '', '', '', 'magara', 'tepe_mabet']
    if u in YAS or u in SOG: L += ['oduncu', 'balikci', 'goller']
    if u in ('rain', 'water', 'sound'): L += ['balikci', 'goller', 'goller']
    if u in ('earth', 'stone', 'lightning'): L += ['magara', 'kaya_ormani']
    if u == 'wind': L += ['vaha', 'kaya_ormani']
    return L


KOYLU = ('tarla_koyu', 'celtik', 'kaya_koyu', 'kar_koyu', 'col_koyu', 'iskele_koyu', 'batik_koy', 'han', 'degirmen', 'kaplica', 'karakol', 'yikik_koy')
YAKIN = dict(wind=('vaha', 'kervan', 'col_koyu', 'karakol', 'kaya_bahce'), lightning=('kaya_ormani', 'kaya_koyu', 'gozcu', 'ucurum'), earth=('kaya_ormani', 'kaya_koyu', 'ocak', 'ucurum'), water=('iskele_koyu', 'kaya_ormani', 'golet', 'tapinak'), rain=('batik_koy', 'boru_hat', 'goller', 'karakol'), frost=('kar_koyu', 'donmus_gol', 'oduncu', 'tapinak'), iron=('kar_koyu', 'donmus_gol', 'oduncu', 'karakol'))


def tema_hav(K):   # koye yakin: o koyun cevresi (tarla, talim, karakol); yol boyu: ulke temalari; yabani: doga agirlikli
    if float(koyden(np.array(K.cx), np.array(K.cz))) < 1300: return list(YAKIN.get(K.u, ('tarla_koyu', 'degirmen', 'talim', 'golet', 'karakol', 'kiraz', 'oduncu')))
    if not K.vahsi: return K.U['tema']
    L = yabani(K.u); K.R.shuffle(L); L = L[:1]; k_ = [t for t in K.U['tema'] if t in KOYLU]
    return [K.R.choice(k_)] if k_ and K.R.random() < .12 else L


def sus(K):   # ikinci, kucuk kompozisyon: ayni temanin iki karesi ayni gorunmesin
    if K.R.random() < .25: return
    s = K.R.choice(('kaya', 'kaya', 'kutuk', 'anit', 'koru', 'koru', 'igne', 'cukur')); t_ = K.R.choice(K.U['agac'])
    if s == 'kaya': coklu(K, K.R.choice((2, 3, 4)), 10, 10, lambda x, z, yw, h: serp(K, x, z, 0, 8, 7, GRA, 1., 3.4, -.8))
    elif s == 'kutuk' and K.u != 'wind': coklu(K, 2, 12, 10, lambda x, z, yw, h: koy('log_fallen_giant', x, z, K.R.uniform(0, 6.28), K.R.uniform(.45, .8), -.4))
    elif s == 'anit': tek(K, K.R.choice(('rural_monument', 'konoha_small_shrine')), 7, toprak=.4)
    elif s == 'koru': coklu(K, 2, 20, 12, lambda x, z, yw, h: serp(K, x, z, 0, 19, 16, (t_,), .9, 1.45, -.35))
    elif s == 'igne' and K.u in ('earth', 'stone', 'lightning', 'water', 'iron', 'north'): coklu(K, 3, 14, 18, lambda x, z, yw, h: koy('rock_needle_karst_' + K.R.choice('abc'), x, z, K.R.uniform(0, 6.28), K.R.uniform(.3, .7), -3.))
    elif s == 'cukur' and K.u != 'wind': coklu(K, 2, 12, 12, lambda x, z, yw, h: (GOL.append((x, z, h - 1.2, 9, 7)), serp(K, x, z, 8, 11, 9, ('gc_reeds_a', 'gc_reeds_b', *GRA), .6, 1.2)))


# ---------------------------------------------------------------- 0) adi olan ozel yerler: kare -> yer (kanon yerleri; harita ve gorevler bunlari bilir)
LMK = []
OZY = {(33, 29): '', (31, 42): 'ates_tapinagi', (31, 45): 'tanzaku', (36, 30): 'sora', (29, 40): 'yelpaze', (35, 25): 'yilan_k', (36, 27): 'yilan_g', (38, 7): 'zirve', (47, 15): 'savas4', (46, 15): 'gercek', (53, 22): ''}


def lmk(id_, ad, x, z, r, **k): LMK.append(dict(id=id_, name=ad, x=round(float(x), 1), y=round(-float(z), 1), r=r, par=True, **k))


def saha(K, r, uz, toprak=.3, ek_h=.4):   # ozel yerin duzlugu: bulunamazsa biraz kucult
    for k in (1., .9, .8, .7):
        y = K.yer(r * k, uz, 400)
        if y: DUZ.append((y[0], y[1], r * k + 6, y[3] + ek_h, toprak)); return (*y, k)
    print('YER YOK', K.a, K.b); return None


def yolcuk(K, x, z, yaw, b0, gen=4.):   # kapidan ana yola patika
    rd = AG.query((x, z))[0]
    for m in np.arange(b0, rd + 2, 3.): px, pz = donuk(x, z, yaw, 0, m); DUZ.append((px, pz, gen, None, .9))


def o_ates_tapinagi(K):   # surlu ninja rahip tapinagi: dev demir kapi, avlu, ana mabet, iki pagoda
    y = saha(K, 62, 16, .75)
    if not y: return
    x, z, yaw, h, k = y; P = lambda ad, a, b, yw=0., s=1.: koy(ad, *donuk(x, z, yaw, a * k, b * k), yaw + yw, s * (k if ad in ('oz_sur', 'oz_tap_kapi') else 1.))
    P('oz_tap_kapi', 0, 48); [P('oz_sur', s * a, 48) for s in (-1, 1) for a in (26, 38)]; [P('oz_sur', s * 48, b, math.pi / 2 * s) for s in (-1, 1) for b in (38, 19, 0, -19, -38)]; [P('oz_sur', a, -48, math.pi) for a in (-38, -19, 0, 19, 38)]
    P('oz_tapinak', 0, -8); [P('oz_pagoda', s * 33, 14, -s * .5) for s in (-1, 1)]; [P('stone_toro', s * 5, b) for s in (-1, 1) for b in (8, 18, 28, 38)]; [P('tree_sakura', s * a, b, a) for s in (-1, 1) for a, b in ((20, 36), (38, 38), (39, -10), (36, -34))]; [P('rock_set', s * 22, -2) for s in (-1, 1)]
    P('konoha_training_stumps', -30, -14); P('konoha_training_stumps', 30, -14); P('well_stone', 18, 22); [DUZ.append((*donuk(x, z, yaw, 0, b * k), 6, None, .9)) for b in range(0, 56, 4)]; yolcuk(K, x, z, yaw, 50); K.poi('tapinak_ic', x, z); lmk('fire_temple', 'Ateş Tapınağı', x, z, 75.)
    tek(K, 'rural_shrine', 13); tek(K, 'rural_inn', 16)


def o_tanzaku(K):   # eglence kasabasi: kaleye cikan ana sokak, hanlar, kumar evi, tezgahlar
    y = saha(K, 88, 14, .7)
    if not y: return
    x, z, yaw, h, k = y; P = lambda ad, a, b, yw=0., s=1., rn=-1.: koy(ad, *donuk(x, z, yaw, a * k, b * k), yaw + yw, s, 0., rn); P('oz_kale', 0, -32); T = ['yu_ev_a', 'konoha_inn', 'konoha_teahouse', 'yu_ev_b', 'konoha_gamble', 'konoha_dango_shop', 'yu_ev_c', 'konoha_ramen', 'konoha_hotel', 'konoha_bbq', 'yu_ev_a', 'yu_ev_b']; i = 0
    for s in (-1, 1):
        for a, bb in ((8, (66, 45, 24, 3)), (44, (46, 25, 4, -17)), (66, (28, 6))):
            for b in bb:
                o = OLC[T[i % len(T)]]; P(T[i % len(T)], s * (a + 1.), b, -s * math.pi / 2, .95); i += 1
        for b in (76, 56, 35, 14): P('stone_toro', s * 6.2, b); P(('vending_cart', 'konoha_market_stall_a', 'konoha_market_stall_b', 'npc_st_fish_table')[int(b) % 4], s * 5.6, b - 9, -s * math.pi / 2)
        P('tree_sakura', s * 26, -28); P('tree_sakura', s * 34, 66); P('oz_pagoda', s * 46, -40, -s * .6) if s > 0 else P('yu_kule', s * 46, -40)
    for b in range(-30, 92, 4): DUZ.append((*donuk(x, z, yaw, 0, b * k), 7.5, None, .95))
    for s in (-1, 1): [DUZ.append((*donuk(x, z, yaw, s * 38 * k, b * k), 4.5, None, .85)) for b in range(-20, 56, 4)]; [DUZ.append((*donuk(x, z, yaw, s * a * k, 54 * k), 4.5, None, .85)) for a in range(4, 40, 4)]
    K.poi('kasaba', x, z); lmk('tanzaku', 'Tanzaku Kasabası', x, z, 105.); tek(K, 'rural_inn', 16)


def o_sora(K):   # Sora-ku: terk edilmis buyuk yerlesim; yikik kuleler arasinda otlar
    y = saha(K, 78, 14, .35)
    if not y: return
    x, z, yaw, h, k = y; T = [m for m in OLC if m.startswith('s2_') and 'yikik' in m and 14 < OLC[m][2] - OLC[m][1] < 30 and OLC[m][4] - OLC[m][3] > 7]; R = K.R; R.shuffle(T); i = 0
    for a in (-56, -28, 0, 28, 56):
        for b in (52, 22, -8, -38):
            if math.hypot(a, b) > 74 or (a == 0 and b > 0): continue
            koy(T[i % len(T)], *donuk(x, z, yaw, a * k + R.uniform(-2, 2), b * k), yaw + R.choice((0, math.pi / 2, math.pi)), R.uniform(.95, 1.15)); i += 1
    for _ in range(60): a, m = R.uniform(0, 6.28), 78 * k * math.sqrt(R.random()); koy(R.choice((*GRA, 'bush_a', 'bush_b', 'dead_tree_ame_b')), x + math.sin(a) * m, z + math.cos(a) * m, a, R.uniform(.7, 1.4), -.2)
    yolcuk(K, x, z, yaw, 0, 5.); K.poi('harabe', x, z); lmk('sora', 'Sora-ku (Terk Edilmiş Şehir)', x, z, 92.); tek(K, 'rural_camp', 12, poi='kamp'); tek(K, 'rural_ruin', 12, poi='harabe')


def siginak(K, ad, id_, isim_):
    y = saha(K, 30, 30, .45)
    if y: x, z, yaw, h, k = y; koy(ad, *donuk(x, z, yaw, 0, -2), yaw); yolcuk(K, x, z, yaw, 6, 2.4); [koy(K.R.choice(GRA), *donuk(x, z, yaw, s * K.R.uniform(20, 29), K.R.uniform(-22, 4)), K.R.uniform(0, 6), K.R.uniform(1.4, 3.2), -.8) for s in (-1, 1) for _ in range(7)]; [koy('stone_toro', *donuk(x, z, yaw, s * 5, 12), yaw) for s in (-1, 1)]; K.poi('magara', *donuk(x, z, yaw, 0, 14)); lmk(id_, isim_, x, z, 45.)
def o_yelpaze(K): siginak(K, 'oz_yelpaze_kapi', 'fan_hideout', 'Uchiha Sığınağı'); t_kamp(K)
def o_yilan_k(K): siginak(K, 'oz_yilan_kapi', 'snake_north', 'Yılan Sığınağı (Kuzey)'); t_harabe(K)
def o_yilan_g(K): siginak(K, 'oz_yilan_kapi', 'snake_south', 'Yılan Sığınağı (Güney)'); t_harabe(K)


def o_iskelet(K):   # Daglar Mezarligi: dev yaratik iskeletleri
    y = saha(K, 80, 18, .2)
    if not y: return
    x, z, yaw, h, k = y; R = K.R; koy('oz_iskelet', *donuk(x, z, yaw, 0, -8), yaw + .25, 1.1 * k, -1.); koy('oz_kafatasi', *donuk(x, z, yaw, 52 * k, 34 * k), yaw + .5, 1., -2.); koy('oz_kemik', *donuk(x, z, yaw, -50 * k, 42 * k), yaw + 1.2, 1.); koy('oz_kafatasi', *donuk(x, z, yaw, -44 * k, -52 * k), yaw - .7, .6, -2.); koy('oz_kemik', *donuk(x, z, yaw, 48 * k, -50 * k), yaw + 3., .7)
    for _ in range(26): a, m = R.uniform(0, 6.28), 80 * k * R.uniform(.5, 1.); koy(R.choice((*GRA, 'dead_tree_ame_a', 'dead_tree_ame_b')), x + math.sin(a) * m, z + math.cos(a) * m, a, R.uniform(.7, 1.8), -.3)
    for _ in range(3):
        q = K.yer(24, 16)
        if q: koy('oz_kemik', q[0], q[1], R.uniform(0, 6), R.uniform(.5, .9), -1.)
    yolcuk(K, x, z, yaw, 30, 3.); K.poi('mezarlik', x, z); lmk('bone_yard', 'Dağlar Mezarlığı', x, z, 95.)


def o_zirve(K):   # Kage Zirvesi: kar altinda surlu salon, bes ulkenin sancaklari
    y = saha(K, 70, 16, .4)
    if not y: return
    x, z, yaw, h, k = y; P = lambda ad, a, b, yw=0., s=1.: koy(ad, *donuk(x, z, yaw, a * k, b * k), yaw + yw, s); P('tt_salon', 0, -14); P('tt_kapi', 0, 56, 0., k); [P('tt_sur', s * a, 56, 0., k) for s in (-1, 1) for a in (23, 42)]; [P('tt_sur', s * 53, b, math.pi / 2 * s, k) for s in (-1, 1) for b in (46, 26, 6, -14, -34)]; [P('tt_kule', s * 50, b, 0 if b > 0 else math.pi) for s in (-1, 1) for b in (60, -52)]; [P('banner_flag', a, 12 + abs(a) * .2, 0., 1.5) for a in (-24, -12, 0, 12, 24)]; [P('tt_uzun', s * 36, 18, -s * math.pi / 2) for s in (-1, 1)]; [P('stone_toro', s * 6, b) for s in (-1, 1) for b in (22, 32, 42)]
    [DUZ.append((*donuk(x, z, yaw, 0, b * k), 6, None, .9)) for b in range(0, 64, 4)]; yolcuk(K, x, z, yaw, 60); K.poi('zirve', x, z); lmk('kage_summit', 'Kage Zirvesi Salonu', x, z, 85.)


def o_savas4(K):   # Dorduncu Savas Ovasi: cukurlarla delik desik duzluk, karargah cadirlari, sancak siralari
    y = saha(K, 100, 14, .7)
    if not y: return t_savas(K)
    x, z, yaw, h, k = y; R = K.R; C_ = []
    for _ in range(60):
        a, m, r = R.uniform(0, 6.28), 96 * k * math.sqrt(R.random()), R.uniform(5, 13); px, pz = x + math.sin(a) * m, z + math.cos(a) * m
        if len(C_) < 13 and m > 22 and all(math.hypot(px - c[0], pz - c[1]) > r + c[2] + 5 for c in C_): C_.append((px, pz, r)); DUZ.append((px, pz, r, ('cukur', r * .3), .95))
    for b in (70, 78):
        for a in range(-40, 41, 10): q = donuk(x, z, yaw, a * k, b * k); all(math.hypot(q[0] - c[0], q[1] - c[1]) > c[2] + 3 for c in C_) and koy('banner_flag' if b == 78 else 'npc_st_supply_stack', *q, yaw, 1.3 if b == 78 else 1.)
    for _ in range(34):
        a, m = R.uniform(0, 6.28), 95 * k * math.sqrt(R.random()); q = x + math.sin(a) * m, z + math.cos(a) * m
        if all(math.hypot(q[0] - c[0], q[1] - c[1]) > c[2] + 4 for c in C_): koy(R.choice(('banner_flag', 'dead_tree_ame_a', 'dead_tree_ame_b', 'flora_kutuk_A', *GRA)), *q, a, R.uniform(.8, 1.7), -.2)
    yolcuk(K, x, z, yaw, 60); K.poi('savas', x, z); lmk('war_field', 'Dördüncü Savaş Ovası', x, z, 110., arena=True); tek(K, 'rural_camp', 12, poi='kamp'); tek(K, 'rural_tower', 8)


def o_gercek(K):   # Gercegin Selalesi: goletin ortasinda oturma tasi
    n = len(KOY); m = len(GOL); _selale_eski(K)
    if len(GOL) > m: x, z, y, rx, rz = GOL[m]; koy('flora_granit_A', x, z, 0., 1.6, ('su', y - 1.2)); [koy('stone_toro', x + math.sin(a) * (rx + 6), z + math.cos(a) * (rz + 6), a) for a in np.linspace(0, 6.28, 9)[:-1]]; lmk('truth_falls', 'Gerçeğin Şelalesi', x, z, 70.)
    else: print('SELALE YOK')


ELM = '--el' in sys.argv
if ISCI < 0 and not ELM:
    # ---------------------------------------------------------------- 1) tema dagitimi + ozellikler
    SAY = {}; KAYIT = {}
    for a, b in KAR:
        if (a, b) in EKK: TEMA[(a, b)] = ''; KAYIT[(a, b)] = Kare(a, b); continue
        K = Kare(a, b); u = K.U; yas = {TEMA.get((a + i, b + j)) for i in (-1, 0, 1) for j in (-1, 0, 1)}; HV = tema_hav(K); T = [t for t in HV if t not in yas or not t] or ['']; T.sort(key=lambda t: (SAY.get((K.u, t), 0), HV.index(t) if t in HV else 99)); t = (T[0] if not K.vahsi else HV[0] if HV[0] not in yas else '') if len(K.yi) > 25 else ''; t = OZY.get((a, b), t); TEMA[(a, b)] = t; KAYIT[(a, b)] = K
        if t: SAY[(K.u, t)] = SAY.get((K.u, t), 0) + 1
        if OZY.get((a, b)): globals()['o_' + t](K); t = ''   # ozel yer once yerlesir, dere ondan kacar
        if (a, b) not in OZY and len(K.yi) > 60 and False:   # yolu kesen dere + kopru: bas tarafi kaynak, sonu golet
            p, tt, h = K.yol(K.R.uniform(.3, .7)); s = K.R.choice((-1, 1)); nrm = np.array([-tt[1], tt[0]]) * s; L = K.R.uniform(230, 360); sv = np.arange(-L, L + 1, 8.); sal = 34 * np.sin(sv / 74 + K.R.uniform(0, 6)) * ss(26, 90, abs(sv)); P = p + sv[:, None] * nrm + sal[:, None] * tt; rd = AG.query(P)[0]
            if not ((rd < 12) & (abs(sv) > 30)).any() and koyden(P[:, 0], P[:, 1]).min() > 40 and kenar(P[:, 0], P[:, 1]).min() > 30:
                lv = h - 4.6 - .006 * sv; hw = 5.5 + 1.5 * np.sin(sv / 50) + 1.5 * ss(-L, 0, sv); DERE.append(np.c_[P, lv, hw]); K.dol += [(x, z, 16) for x, z in P[::3]]; o = OLC[u['kop']]; bx = (o[2] - o[1]) >= (o[6] - o[5]); uz = max(o[2] - o[1], o[6] - o[5]); koy(u['kop'], p[0], p[1], math.atan2(tt[0], tt[1]) + (math.pi / 2 if bx else 0), max(1., 30. / uz), ('yol', h)); GOL.append((*(P[-1] + nrm * 18), lv[-1], 30, 24)); e = P[0]
                for i in range(16): c = K.R.uniform(0, 6.28); koy(K.R.choice(GRA), e[0] + math.sin(c) * 9, e[1] + math.cos(c) * 9, c, K.R.uniform(1., 2.6), -.5)
                for i in range(0, len(P), 2):
                    for k in (-1, 1): c = P[i] + tt * k * (hw[i] + K.R.uniform(1., 4.)); abs(sv[i]) > 14 and koy(K.R.choice((*GRA, 'gc_reeds_a', 'gc_reeds_b')), *c, K.R.uniform(0, 6), K.R.uniform(.5, 1.3), -.2)
        for _ in range({'rain': 70, 'water': 22, 'sound': 14, 'waves': 10, 'north': 8, 'frost': 8}.get(K.u, 0)):
            x, z = K.cx + K.R.uniform(-.5, .5) * B, K.cz + K.R.uniform(-.5, .5) * B; r = K.R.uniform(7, 34) if K.u == 'rain' else K.R.uniform(10, 26); q_ = np.arange(8) * math.pi / 4; e = dgl(DH, np.r_[x, x + np.cos(q_) * r * 1.3], np.r_[z, z + np.sin(q_) * r * 1.3])
            if e.max() - e.min() > 3.5 or e.min() < 2.2 or AG.query((x, z))[0] < r + 12 or koyden(np.array(x), np.array(z)) < r + 40 or kenar(np.array(x), np.array(z)) < r + 40 or any(math.hypot(x - a_, z - b_) < r + c_ + 6 for a_, b_, c_ in K.dol): continue
            GOL.append((x, z, float(e.min()) - .35, r, r * K.R.uniform(.55, 1.))); K.dol.append((x, z, r * .9))
        if t: (globals().get('o_' + t) or globals()['t_' + t])(K)
    for a, b in KAR:   # ikinci gecis: yolu kisa kaldigi icin bos kalan kareler de kendi ana fikrini alir
        K = KAYIT[(a, b)]
        if (a, b) in EKK or TEMA[(a, b)] or len(K.yi) < 8 or K.vahsi: continue
        yas = {TEMA.get((a + i, b + j)) for i in (-1, 0, 1) for j in (-1, 0, 1)}; HV = tema_hav(K); T = [t for t in HV if t not in yas] or HV; t = min(T, key=lambda t: SAY.get((K.u, t), 0)); n0 = len(KOY) + len(POI) + len(GOL) + len(DUZ); (globals().get('o_' + t) or globals()['t_' + t])(K)
        if len(KOY) + len(POI) + len(GOL) + len(DUZ) > n0: TEMA[(a, b)] = t; SAY[(K.u, t)] = SAY.get((K.u, t), 0) + 1
    print('bos kare', sum(not t for t in TEMA.values()))
    print('tema', sorted(((k, v) for k, v in SAY.items()), key=lambda t: -t[1])[:12], 'dere', len(DERE), 'gol', len(GOL), 'duz', len(DUZ))
    # buyuk nehirler (plan/dunya.py: havzasi, kaynagi ve denizi olan akislar): karelere islenir, yollarin ustunde kopru
    def yol_ayir(P):   # dere yolu ya dik keser (kopru enine gecer) ya da yolun disinda akar: yatik kesisme kopruyu dere boyunca uzatiyordu (201 koprunun 118'i)
        def sik(P):
            t = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; tt = np.linspace(0, t[-1], max(8, int(t[-1] / 8) + 1)); return np.c_[[np.interp(tt, t, P[:, i]) for i in range(P.shape[1])]].T
        P = sik(P)
        for tur in range(6):
            rd, ri = ANA[3].query(P[:, :2])
            if rd.min() > 40: break
            nr = np.c_[-ANA[2][ri][:, 1], ANA[2][ri][:, 0]]; of = ((P[:, :2] - ANA[0][ri]) * nr).sum(1); it = np.zeros((len(P), 2)); bas_ = 0
            for k in range(1, len(P) + 1):
                if k < len(P) and abs(int(ri[k]) - int(ri[k - 1])) < 25: continue
                q_ = slice(bas_, k); bas_ = k; m_ = q_.stop - q_.start; o_ = of[q_]
                yn = np.sign(nd.uniform_filter1d(np.sign(o_), min(29, m_ | 1), mode='nearest') + 1e-6); dg = np.flatnonzero(np.diff(yn)); uz_ = np.min([np.abs(np.arange(m_) - d_ - .5) for d_ in dg], axis=0) if len(dg) else np.full(m_, 99.)
                ger = (P[q_, 2] / 2 + 13) * ss(.4, 2.2, uz_); it[q_] = nr[q_] * np.where((o_ * yn < ger) & (rd[q_] < 60), yn * ger - o_, 0)[:, None]
            if np.abs(it).max() < 1.5: break
            it[:2] = 0; it[-2:] = 0; P[:, :2] += it; P[1:-1, :2] = nd.gaussian_filter1d(P[:, :2], .8, axis=0, mode='nearest')[1:-1]; P = sik(P)
        return sik(dolas(P))

    def yol_temas(P):   # yolun ustunde / dibinde yola paralel akan noktalar
        rd, ri = ANA[3].query(P[:, :2]); t = np.gradient(P[:, :2], axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; return (rd < np.clip(P[:, 2], 2.6, 34) / 2 + 7) & (abs((t * ANA[2][ri]).sum(1)) > .77)

    def dolas(P):   # iki yolun birlestigi dar aralikta sikisan dere butun halinde yana kayar, yolu tek yerde enine gecer (101 dere yolun ustunden akiyordu -> 3)
        P = P.copy()
        for _ in range(16):
            m = yol_temas(P); L, n = nd.label(nd.binary_closing(np.r_[False, m, False], iterations=2)[1:-1]); iyi = None
            for f in [f[0] for f in nd.find_objects(L) if f[0].stop - f[0].start >= 4]:
                a, b = f.start, f.stop; tt_ = ANA[2][ANA[3].query(P[(a + b) // 2, :2])[1]]; nr = np.array([-tt_[1], tt_[0]]); en = m.sum() - 1.5
                for g in (3, 6, 10, 16, 26):
                    A, C = max(1, a - g), min(len(P) - 1, b + g); s = np.arange(A, C); w = np.clip(np.minimum((s - A + 1) / (a - A + 1), (C - s) / (C - b + 1)), 0, 1); w = w * w * (3 - 2 * w)
                    for d in (16, 24, 34, 46, 60, 76, 94, 114, 140, 170):
                        for y_ in (d, -d):
                            Q = P.copy(); Q[s, :2] += nr * (w * y_)[:, None]; sk = yol_temas(Q).sum() + d * .03
                            if sk < en and (koyden(Q[s, 0], Q[s, 1]) > 20).all(): en, iyi = sk, Q
                if iyi is not None: break
            if iyi is None: break
            P = iyi
        return P

    KS = set(KAR); NKOP = []
    NHR = [(L_, 13.) for L_ in json.load(open(W + 'nehirler.json'))] + [(L_, 0.) for L_ in dogal_dereler()]
    for L_, sl_ in NHR:
        Q = np.array([(x, -y, g) for x, y, z_, g in L_]); t = np.r_[0, np.cumsum(np.hypot(*np.diff(Q[:, :2], axis=0).T))]; tt = np.arange(0, t[-1], 8.); Q = np.c_[[np.interp(tt, t, Q[:, i]) for i in range(3)]].T
        Q[:, 0] += sl_ * np.sin(tt / 61) * ss(0, 80, tt) * ss(0, 80, t[-1] - tt); Q[:, 1] += sl_ * np.cos(tt / 47) * ss(0, 80, tt) * ss(0, 80, t[-1] - tt); a_, b_ = kar(Q[:, 0], Q[:, 1]); ic = np.array([(int(i), int(j)) in KS for i, j in zip(a_, b_)]) & (koyden(Q[:, 0], Q[:, 1]) > 30)
        i = 0
        while i < len(Q):
            if not ic[i]: i += 1; continue
            j = i
            while j + 1 < len(Q) and ic[j + 1]: j += 1
            P = Q[i:j + 1]; i = j + 1
            if len(P) < 8: continue
            # yolla ayni vadiden akan nehir yolun tek yaninda kalir; yalniz gercekten karsiya gectigi yerde (uzun erimde yan degistirince) koprü olur
            rd, ri = ANA[3].query(P[:, :2]); bas_ = 0
            for k in range(1, len(P) + 1):
                if k < len(P) and abs(int(ri[k]) - int(ri[k - 1])) < 25: continue
                q_ = slice(bas_, k); bas_ = k; m_ = q_.stop - q_.start
                if m_ < 6 or rd[q_].min() > 45: continue
                nr = np.c_[-ANA[2][ri[q_]][:, 1], ANA[2][ri[q_]][:, 0]]; of = ((P[q_, :2] - ANA[0][ri[q_]]) * nr).sum(1); yn = np.sign(nd.uniform_filter1d(np.sign(of), min(75, m_ | 1), mode='nearest') + 1e-6); dg = np.flatnonzero(np.diff(yn)); uz_ = np.min([np.abs(np.arange(m_) - d_ - .5) for d_ in dg], axis=0) if len(dg) else np.full(m_, 99.)
                kenar_ = np.minimum(np.arange(m_), np.arange(m_)[::-1]) if m_ > 24 else np.full(m_, 99); ist = (26 + P[q_, 2] / 2) * ss(0, 2, uz_); ye = np.where((of * yn < ist) & (rd[q_] < 70), yn * ist, of); P[q_, :2] += nr * (ye - of)[:, None]
            P[:, :2] = np.where((np.minimum(np.arange(len(P)), np.arange(len(P))[::-1]) > 2)[:, None], nd.gaussian_filter1d(P[:, :2], 1.6, axis=0, mode='nearest'), P[:, :2])
            P = yol_ayir(P)
            h_ = nd.minimum_filter1d(yer0(P[:, 0], P[:, 1])[0], 5); lv = np.maximum(np.minimum.accumulate(h_ - (2. if sl_ else 1.1)), .05); hw = np.clip(P[:, 2], 2.6 if sl_ == 0 else 10, 34) / 2; hw = hw * (1 + .2 * np.sin(np.arange(len(P)) * .83) + .14 * np.sin(np.arange(len(P)) * .34)) if sl_ == 0 else hw; rd, ri = ANA[3].query(P[:, :2]); kes = [k for k in range(1, len(P) - 1) if rd[k] < 6 and rd[k] <= rd[k - 1] and rd[k] <= rd[k + 1]]
            for k in kes:
                p, tt_, yh = ANA[0][ri[k]], ANA[2][ri[k]], float(ANA[1][ri[k]])
                if any(math.hypot(p[0] - a, p[1] - b) < 28 for a, b in NKOP): continue   # 60 idi: yolu 44 m arayla iki kez kesen kivrimin ikinci koprusu atlaniyordu (2026-12-31)
                NKOP.append((p[0], p[1])); u = U[ulke(p[0], p[1])]; o = OLC[u['kop']]; bx = (o[2] - o[1]) >= (o[6] - o[5]); uz = max(o[2] - o[1], o[6] - o[5]); koy(u['kop'], p[0], p[1], math.atan2(tt_[0], tt_[1]) + (math.pi / 2 if bx else 0), max(1., (hw[k] * 2 + 17) / uz), ('yol', yh)); lv[max(0, k - 3):] = np.minimum(lv[max(0, k - 3):], yh - 3.4)
            DERE.append(np.c_[P[:, :2], lv, hw])
            if sl_ == 0: dere_selaleleri(P, lv, hw)
            for K_ in {(int(a), int(b)) for a, b in zip(*kar(P[:, 0], P[:, 1])) if (int(a), int(b)) in KAYIT}: KAYIT[K_].dol += [(x, z, w_ + 7) for x, z, w_ in P_[::2]] if len(P_ := np.c_[P[:, :2], hw]) else []
    print('nehir koprusu', len(NKOP), 'dere', len(DERE), 'dere selalesi', len(SELALE))
    DN = np.vstack(DERE) if DERE else np.zeros((1, 4)) + 1e9; DA = cKDTree(DN[:, :2])


def yer(x, z):   # son yukseklik; su maskesi; toprak maskesi; yola uzaklik; isleme agirligi
    h, rd, k = yer0(x, z)
    for e in ELR:
        if x.max() > e.R[0] and x.min() < e.R[2] and z.max() > e.R[1] and z.min() < e.R[3]: h = e.yer(x, z, h, rd); k = np.where(e.w(x, z) > .02, 1., k)
    top = np.zeros(h.shape); x0, x1, z0, z1 = x.min(), x.max(), z.min(), z.max()
    for px, pz, r, y, t in AKT[0]:
        if px + r + 155 < x0 or px - r - 155 > x1 or pz + r + 155 < z0 or pz - r - 155 > z1: continue
        d = np.hypot(x - px, z - pz)
        if y is None: top = np.maximum(top, t * (1 - ss(r * .6, r, d))); continue
        if isinstance(y, tuple): c = y[1] * np.maximum(1 - (d / r) ** 2, 0) - 1.1 * np.exp(-((d - r * 1.12) / 2.6) ** 2); h = h - c * k; top = np.maximum(top, t * (1 - ss(r, r * 1.5, d))); continue
        en = 22 + (np.clip(1.9 * abs(h - y), 0, 130) if r > 40 else np.clip(1.2 * abs(h - y), 0, 45)) * (1 - ss(-40, 0, r - d)); m = (1 - ss(r, r + en, d)) * k; h = h * (1 - m) + y * m; top = np.maximum(top, t * (1 - ss(r * .72, r * .98, d + 5 * (fbm(x, z, 17, 61) - .5))))
    su = np.full(h.shape, 99.); d, i = DA.query(np.stack([x, z], -1).reshape(-1, 2)); d, i = d.reshape(h.shape), i.reshape(h.shape); lv, hw = DN[i, 2], DN[i, 3]; e = d - hw; c = np.where(e < 0, lv - 1.5 * np.clip(-e / 3, 0, 1), lv + e * .85); h = np.where(d < 90, np.minimum(h, c), h); h = np.where((e > 0) & (e < 5) & (d < 90), np.maximum(h, lv + np.minimum(e, 3) * .25), h); su = np.minimum(su, e)
    for gx, gz, y, rx, rz in AKT[1]:
        r_ = GOLR(rx, rz)
        if gx + r_ < x0 or gx - r_ > x1 or gz + r_ < z0 or gz - r_ > z1: continue
        a = np.arctan2(z - gz, x - gx); n = np.hypot((x - gx) / rx, (z - gz) / rz) * (1 + .1 * np.sin(a * 3 + gx) + .06 * np.sin(a * 5 + gz)); e = (n - .93) * min(rx, rz); h = np.where(e < 0, np.minimum(h, y - 2.4 * np.clip(-e / 9, 0, 1)), np.where(e < 110, np.minimum(h, y + .35 + e * .45 + (e / 60) ** 3 * 20), h)); h = np.where((e > 0) & (e < 12), np.maximum(h, y + np.minimum(e, 2.) * .35), h); su = np.minimum(su, e)
    for e_ in ELR: h = e_.son(x, z, h); su = np.maximum(su, e_.kara(x, z)) if hasattr(e_, 'kara') else su; su = np.minimum(su, e_.nehir(x, z)) if hasattr(e_, 'nehir') else su   # nehir: suyu baska yerden gelen irmagin kiyisi (camur + otsuz); adacik karadir: kiyi camuru yalniz kenarinda
    return h, su, top, rd, k


# ---------------------------------------------------------------- 2) kareler: yukseklik + maske + bitki
if ISCI < 0 and not ELM:
    IS = {}
    for e in KOY: IS.setdefault(tuple(int(v) for v in kar(np.array(e[1]), np.array(e[2]))), []).append(e)
    # BUYUK KOPRU (Dalgalar ulkesi): denizi 30 m'lik beton parcalarla gecer; tabla duz 12 m (iki kiyi da 12 m), iki basinda torii kapi
    for P in json.load(open(W + 'kopruler.json')):
        if len(P) < 12: continue
        P = np.array([(x, -y) for x, y, _ in P])[1:-2]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = int(round(s[-1] / 29.4)); U_ = np.linspace(0, s[-1], n + 1); Q = np.c_[np.interp(U_, s, P[:, 0]), np.interp(U_, s, P[:, 1])]; ev = [kar(p[0], p[1]) for p in (Q[0], Q[-1])]; ev = next(tuple(int(v) for v in e) for e in ev if tuple(int(v) for v in e) in KAYIT)
        # sahne: ortada Zabuza dovusunun yeri (gnk_c), Dalgalar tarafinda insaattan kalanlar (gnk_d); iki ucta karaya inen rampa; ada kiyisinda iki mezar
        DZ = {n // 2 - 1: 'b', n // 2: 'c', n // 2 + 1: 'b', n - 5: 'd', n - 8: 'd'}
        for i in range(n):
            d = Q[i + 1] - Q[i]; yw = math.atan2(-d[1], d[0]); o = (Q[i] + Q[i + 1]) / 2; IS.setdefault(ev, []).append(('gnk_' + DZ.get(i, 'ab'[i * 7 % 3 == 0]), float(o[0]), float(o[1]), yw, 1., (0, 12.05 - .002 * (i % 2)), -1.))
        for p_, k_, t_ in ((Q[0], Q[1], 0.), (Q[-1], Q[-2], 0.)):
            d = (k_ - p_) / np.hypot(*(k_ - p_)); yw = math.atan2(-d[1], d[0]); IS[ev].append(('gnk_rampa', float(p_[0]), float(p_[1]), yw, 1., (0, 12.045), -1.)); IS[ev].append(('gnk_kapi', float(p_[0] + d[0] * 5), float(p_[1] + d[1] * 5), yw, 1., (0, 12.05), -1.))
        for p_, k_ in ((Q[0], Q[1]), (Q[-1], Q[-2])):   # rampanin altindaki zemin alcak, ucu yolla ayni kotta
            d = (p_ - k_) / np.hypot(*(p_ - k_))
            for t_ in (14, 28, 42, 60, 72): DUZ.append((float(p_[0] + d[0] * t_), float(p_[1] + d[1] * t_), 13, 2.47 if t_ > 50 else 2., .5))
        d = (Q[-1] - Q[-2]) / np.hypot(*(Q[-1] - Q[-2])); o = Q[-1] + d * 62 + np.array([d[1], -d[0]]) * 34; MEZ = tuple(int(v) for v in kar(np.array(o[0]), np.array(o[1]))); IS.setdefault(MEZ, []).append(('gnk_mezar', float(o[0]), float(o[1]), math.atan2(d[0], d[1]) + math.pi / 2, 1., -.06, -1.)); print('mezar', o, MEZ)
        print('buyuk kopru', n, ev)


GOLR = lambda rx, rz: max(rx, rz) * 1.16 * (110 / min(rx, rz) + .93)   # golun kiyi egimi uzun yonde bu kadar uzaga iner (120 m sayilinca kare ekinde 5.7 m basamak kaliyordu)
if ISCI < 0 and not ELM:
    DK, GK = {}, {}   # kareye degen duzlukler / goller (her karede hepsini taramamak icin)
    for L_, S_, pay in ((DUZ, DK, lambda e: e[2] + 155), (GOL, GK, lambda e: GOLR(e[3], e[4]))):
        for e in L_:
            p_ = pay(e); (a0, b0), (a1, b1) = [[int(v) for v in kar(np.array(e[0] + k * p_), np.array(e[1] + k * p_))] for k in (-1, 1)]
            for i in range(a0, a1 + 1):
                for j in range(b0, b1 + 1): S_.setdefault((i, j), []).append(e)
    pickle.dump(dict(YA=YA, YAH=YAH, YAT=YAT, YOF=YOF, IS=IS, DK=DK, GK=GK, DERE=DERE, DN=DN, GOL=GOL, TEMA=TEMA, YOLLU=YOLLU, _KY={k: (v.dol, v.R.getstate()) for k, v in KAYIT.items()}), open(DUR, 'wb')); print('PLAN_OK', len(KOY), flush=True)
else:
    globals().update(pickle.load(open(DUR, 'rb'))); AG = cKDTree(YA); DA = cKDTree(DN[:, :2]); KAYIT = {}
    for k, (dol, st) in _KY.items(): KAYIT[k] = Kare(*k); KAYIT[k].dol = dol; KAYIT[k].R.setstate(st)
    for k in EKK - set(KAYIT): YOLLU[k] = np.zeros(0, int); TEMA[k] = ''; KAYIT[k] = Kare(*k)
    if ELM:   # gol dagitimi bu dosyadaki kuralla yeniden (durum dosyasi eski uretimden kalmis olabilir)
        GK = {}
        for e in GOL:
            p_ = GOLR(e[3], e[4]); (a0, b0), (a1, b1) = [[int(v) for v in kar(np.array(e[0] + k * p_), np.array(e[1] + k * p_))] for k in (-1, 1)]
            for i in range(a0, a1 + 1):
                for j in range(b0, b1 + 1): GK.setdefault((i, j), []).append(e)


import glob
for _f in sorted(glob.glob(KOK + 'plan/parseller/p*.py')): exec(compile(open(_f, encoding='utf8').read(), _f, 'exec'))
KOY = []; _ic = lambda x, z: any(e.R[0] - 150 < x < e.R[2] + 150 and e.R[1] - 150 < z < e.R[3] + 150 and float(e.w(np.array(x, float), np.array(z, float))) > .25 for e in ELR)   # programin dagittigi esya / su / duzluk elle tasarlanan yerden cikar
if ELR:
    for k in list(IS): IS[k] = [e for e in IS[k] if not _ic(e[1], e[2])]
    for S_ in (DK, GK):
        for k in list(S_): S_[k] = [e for e in S_[k] if not _ic(e[0], e[1])]
    GOL[:] = [g for g in GOL if not _ic(g[0], g[1])]; POI[:] = [p for p in POI if not _ic(p['x'], -p['y'])]; _D = []
    for D in DERE:
        m = np.array([not _ic(p[0], p[1]) for p in D]) if any(D[:, 0].max() > e.R[0] and D[:, 0].min() < e.R[2] and D[:, 1].max() > e.R[1] and D[:, 1].min() < e.R[3] for e in ELR) else np.ones(len(D), bool); _D += [q for q in np.split(D, np.flatnonzero(np.diff(m.astype(int))) + 1) if len(q) > 3 and not _ic(q[len(q) // 2][0], q[len(q) // 2][1])]
    DERE = _D; _ng = len(GOL)
    for e in ELR: e.kur()
    if ISCI < 0: json.dump({e.lmk_id[6:]: e.SINAV for e in ELR if hasattr(e, 'SINAV')}, open(W + 'sinav_alan.json', 'w'), indent=0, default=float)   # Chunin sinavi bolgeleri (oyun: BuildVillageStory.exam_alan)
    for e in KOY: IS.setdefault(tuple(int(v) for v in kar(np.array(e[1]), np.array(e[2]))), []).append(e)
    for g in GOL[_ng:]:
        for i in (-1, 0, 1):
            for j in (-1, 0, 1): c_ = kar(np.array(g[0]), np.array(g[1])); GK.setdefault((int(c_[0]) + i, int(c_[1]) + j), []).append(g)
    for v in KAYIT.values(): v.dol = [d for d in v.dol if not _ic(d[0], d[1])]
    DN = np.vstack(DERE); DA = cKDTree(DN[:, :2]); print('elle parsel', [e.ad for e in ELR], 'esya', len(KOY), flush=True)


def paket(h, M, BY, KU, ox, oz, kba):   # kare -> bayt duzlemleri. yukseklik 2 cm (satir farki, zikzak), maske 16 kademe, esya 13 bayt; oyunda native/cw_fast.cpp acar
    u = np.clip(np.round((h + 100) * 50), 0, 65535).astype(np.int64); d = u.copy(); d[:, 1:] = u[:, 1:] - u[:, :-1]; d[1:, 0] = u[1:, 0] - u[:-1, 0]; d = ((d + 32768) % 65536 - 32768); zz = np.where(d >= 0, d * 2, -d * 2 - 1).astype(np.uint16)
    pl = lambda a: (a & 255).astype('u1').tobytes() + (a >> 8).astype('u1').tobytes(); m = np.round(M.astype(float) / 17).astype('u1'); g = pl(zz.ravel()) + b''.join(m[..., k].tobytes() for k in range(4)); E = np.array(BY + KU, float).reshape(-1, 7); nb = len(BY)
    if len(E): E = E[np.r_[np.lexsort((E[:nb, 1] // 70, E[:nb, 3] // 70, E[:nb, 0])), nb + np.lexsort((E[nb:, 1] // 70, E[nb:, 3] // 70, E[nb:, 0]))].astype(int)]
    q_ = lambda v, a, k: np.clip(np.round((v - a) * k), 0, 65535).astype(np.uint16)
    return g, [E[:, 0].astype(np.uint16), q_(E[:, 1], ox - 200, 43.), q_(E[:, 3], oz - 200, 43.), q_(E[:, 2], -100, 50.), q_(E[:, 4] % (2 * math.pi), 0, 10000.), q_(E[:, 5], 0, 2000.), (E[:, 6] + 1).clip(0, 255).astype('u1')], kba


if ISCI < 0 and '--bak' not in sys.argv and not ELM:   # kareleri is parcalarina dagit, sonra birlestir
    PR = [subprocess.Popen([sys.executable, __file__, '--isci', str(i)], env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')) for i in range(NIS)]; assert all(p.wait() == 0 for p in PR); exec(open(KOK + 'plan/parsel_birlestir.py', encoding='utf8').read()); sys.exit()


if ELM: ELK = sorted({(a, b) for a, b in KAR for e in ELR if e.ad in os.environ.get('EL_AD', e.ad).split(',') and X0 + a * B < e.R[2] and X0 + a * B + B > e.R[0] and Z0 + b * B < e.R[3] and Z0 + b * B + B > e.R[1]}) if 'EL_KARE' not in os.environ else [tuple(map(int, s_.split(','))) for s_ in os.environ['EL_KARE'].split(';')]; print('kareler', ELK, flush=True)
AGACLAR = ('flora_mese', 'flora_broad', 'flora_ladin', 'flora_maple', 'flora_pine', 'tree_', 'pine_', 'momiji', 'willow', 'flora_bambu'); TERS_ = lambda i: next(k for k, v in AD.items() if v == i)
AD = {}; HB, MB, YB = [], [], []; J = []; PAR_ = []; nk = 0; OZ = {'ks_mantar', 'mushroom_giant_a', 'mushroom_giant_b', 'mushroom_giant_c'}; KUCUK = ('gc_', 'flora_shrub', 'flora_granit', 'reed_bed', 'bush_'); tn = 0
BAK = [tuple(map(int, s.split(','))) for s in sys.argv[2:]] if '--bak' in sys.argv else None
SIKLIK = dict(fire=-.07, waterfall=-.04, frost=-.03, hotwater=-.04, grass=.13, sound=.03, rain=-.1, north=-.03, whirlpool=-.07, earth=.06, stone=.06, lightning=.0, iron=-.03, wind=.08)   # eksi: orman, arti: acik arazi
EGSIN = dict(earth=(.42, .7), stone=(.42, .7), lightning=(.5, .8), iron=(.5, .85), north=(.5, .85), wind=(.2, .34))
KYOG = dict(wind=(16, .1, .63), earth=(150, .3, .44), stone=(260, .06, .4), lightning=(200, .2, .4), iron=(140, .22, .43), north=(110, .22, .47), frost=(45, .42, .5), rain=(46, .0, .5), water=(60, .2, .5), waves=(50, .2, .5), whirlpool=(60, .16, .5), grass=(26, .2, .56), sound=(40, .2, .52))   # kare basina en cok kume, en az egim, obek esigi
DEVLI = dict(fire=('tree_konoha_giant_a', 'tree_konoha_giant_b', 'tree_konoha_giant_c'), waterfall=('tree_konoha_giant_b', 'tree_konoha_giant_c'), grass=('mushroom_giant_c', 'ks_mantar'))
for a, b in KAR:
    K = KAYIT[(a, b)]
    if BAK and (a, b) not in BAK or ELM and (a, b) not in ELK: continue
    if not BAK and not ELM and (a * 7 + b) % NIS != ISCI: continue
    AKT[0], AKT[1] = DK.get((a, b), []), GK.get((a, b), [])
    R = K.R; u = K.U; ox, oz = X0 + a * B, Z0 + b * B
    for e_ in ELR:   # elle parsel kendi ulkesini soyluyorsa degdigi karenin bitkisi de o ulkeden (Bes Muhur: Nehir Ulkesi, col palmiyesi yok)
        if getattr(e_, 'ulke', None) and ox < e_.R[2] and ox + B > e_.R[0] and oz < e_.R[3] and oz + B > e_.R[1]: u = U[e_.ulke]
    X, Z = np.meshgrid(ox + np.arange(N) * RES, oz + np.arange(N) * RES); hc, su, top, rd, k = yer(X, Z); h = kon_yer(X, Z); h = np.where(np.isfinite(h), h, hc); gz, gx = np.gradient(h, RES); eg = np.hypot(gx, gz); kd = ekoy(X, Z)
    n1 = fbm(X, Z, 240, 71) * .75 + fbm(X, Z, 60, 74) * .25; esik = u['es'] + SIKLIK.get(K.u, 0.) + .07 * (1 - ss(12, 60, rd)); eu = EGSIN.get(K.u, (.6, .95)); orm = ss(esik - .05, esik + .07, n1 + np.clip(-dgl(DR, X, Z), -8, 9) * .011 + .05 * (1 - ss(4, 40, su))) * ss(6, 19, rd + 9 * (fbm(X, Z, 26, 513) - .5)) * ss(2, 9, su + 5 * (fbm(X, Z, 22, 515) - .5)) * (top < .1) * (1 - ss(*eu, eg)) * (h > 1.5) * (1 - .9 * ss(.6, .7, fbm(X, Z, 46, 525)))
    for dx, dz, r in K.dol: orm = orm * ss(r + 1, r + 9, np.hypot(X - dx, Z - dz))
    for e in ELR:
        if ox < e.R[2] and ox + B > e.R[0] and oz < e.R[3] and oz + B > e.R[1]: orm, top = e.maske(X, Z, orm, top, rd, su)
    al = lambda A, x, z: float(A[min(N - 1, max(0, int(round((z - oz) / RES)))), min(N - 1, max(0, int(round((x - ox) / RES))))])
    def hz(x, z): fx, fz = min(max((x - ox) / RES, 0), N - 1.001), min(max((z - oz) / RES, 0), N - 1.001); i, j = int(fx), int(fz); p, r = fx - i, fz - j; return (h[j, i] * (1 - p) + h[j, i + 1] * p) * (1 - r) + (h[j + 1, i] * (1 - p) + h[j + 1, i + 1] * p) * r
    BY, KU = [], []; izg = {}
    def ekle(L, ad, x, z, yaw, s, dz, renk=-1.):
        if ad.startswith('reed_bed') and not isinstance(dz, tuple) and al(su, x, z) > 18: return   # sazlik yalniz su kiyisinda
        y = dz[1] if isinstance(dz, tuple) else hz(x, z) + dz; L.append((AD.setdefault(ad, len(AD)), x, y, z, yaw, s, renk))
    for e in IS.get((a, b), ()):
        if e[0].startswith('gc_') and not isinstance(e[5], tuple) and al(su, e[1], e[2]) < -3: continue
        ekle(KU if e[0].startswith(KUCUK) else BY, *e)
    ar = u['ara']; sira = [(i, j) for i in range(int(B / ar)) for j in range(int(B / ar))]; R.shuffle(sira); na = 0; DV_ = []
    for i, j in sira:
        if na >= 3300: break
        x, z = ox + (i + R.random()) * ar, oz + (j + R.random()) * ar; o = al(orm, x, z); e = al(eg, x, z)
        if al(kd, x, z) < 12 or al(su, x, z) < 3 or al(h, x, z) < 1.5 or al(rd, x, z) < 8 or al(top, x, z) > .1: continue
        if o >= .5 and DEVLI.get(K.u) and R.random() < .13 and e < .55 and all((x - p_) ** 2 + (z - q_) ** 2 > 900 for p_, q_ in DV_): DV_.append((x, z)); ekle(BY, R.choice(DEVLI[K.u]), x, z, R.uniform(0, 6.28), R.uniform(.6, 1.02), -1.); na += 1; continue
        if o < .5:
            if R.random() < (.07 if .12 < o else .034 if u['stil'] != 'kumul' else .004) and e < .7 and all(math.hypot(x - c[0], z - c[1]) > c[2] + 3 for c in K.dol): ekle(BY, R.choice(u['kenar'] if R.random() < .5 else u['agac']), x, z, R.uniform(0, 6.28), R.uniform(.8, 1.3), -.3); na += 1
            continue
        yk = al(h, x, z) - al(nd_rh, x, z) if False else float(fbm(np.array(x), np.array(z), 160, 81)); T = u['tepe'] if yk > .6 or e > .62 else u['kenar'] if o < .8 and R.random() < .5 else u['agac']; ad = T[int(float(vn(np.array(x / 90.), np.array(z / 90.), 91)) * 2.2 * len(T) + R.random() * 1.4) % len(T)]; s = R.uniform(.8, 1.35)
        if 'needle' in ad or 'crag' in ad:
            if R.random() > .2 or e > .5: ad = u['agac'][0]
            else: s *= .55
        ekle(BY, ad, x, z, R.uniform(0, 6.28), s, -.35 if 'needle' not in ad else -3.); na += 1
    # kaya: govdesi gomulu tek kayalar (kaya_tek.py), cikinti kumeleri: 1 ana kaya + eteginde kucukler + dokuntu; her parca KENDI yerine oturur, egimde alt kenarina gore gomulur
    KY_ = dict(earth=('kanyon', 'crag'), stone=('granit', 'granit', 'crag'), lightning=('bazalt', 'crag'), iron=('buz', 'granit'), frost=('buz',), north=('granit', 'buz'), wind=('kumtasi',), water=('deniz',), waves=('deniz',), whirlpool=('deniz', 'crag'), hotwater=('volkan', 'orman'), rain=('bazalt',), grass=('orman',), sound=('crag', 'orman')).get(K.u, ('orman', 'granit'))
    enk, ege, fk = KYOG.get(K.u, (55, .42, .47)); kn = 0; KZ_ = []
    def kaya(m, x, z, yw, s):
        if not (ox + 2 < x < ox + B - 2 and oz + 2 < z < oz + B - 2) or al(rd, x, z) < 9 or al(su, x, z) < 1.5 or al(top, x, z) > .1 or al(kd, x, z) < 14 or SOK_.query((x, z))[0] < 22: return False
        ekle(BY, m, x, z, yw, s, -.25 - min(al(eg, x, z), 1.3) * 1.6 * s); return True
    for _ in range(7000):
        if kn >= enk: break
        x, z = ox + R.random() * B, oz + R.random() * B; e = al(eg, x, z); f_ = float(fbm(np.array(x), np.array(z), 130, 607))
        if e < ege or al(kd, x, z) < 24 or al(su, x, z) < 4 or al(h, x, z) < 2 or al(rd, x, z) < 15 or f_ < fk or any((x - a_) ** 2 + (z - b_) ** 2 < 420 for a_, b_ in KZ_) or any(math.hypot(x - c[0], z - c[1]) < c[2] + 8 for c in K.dol): continue
        i_, j_ = min(N - 1, int((x - ox) / RES)), min(N - 1, int((z - oz) / RES)); yw = math.atan2(-gx[j_, i_], -gz[j_, i_]) + R.uniform(-.3, .3); t_ = 'kaya_' + KY_[int(float(vn(np.array(x / 210.), np.array(z / 210.), 93)) * 1.999 * len(KY_)) % len(KY_)] + '_'; s = R.uniform(.6, 1.2) * (1.5 if f_ > fk + .13 else 1.) * (1.7 if K.u == 'stone' else 1.3 if K.u in ('earth', 'lightning') else 1.)
        if K.u in ('stone', 'earth') and f_ > fk + (.03 if K.u == 'stone' else .1) and e < .6 and R.random() < (.5 if K.u == 'stone' else .3) and al(rd, x, z) > 26: ekle(BY, R.choice(('granite_mass_a', 'granite_mass_b')) if K.u == 'stone' else 'rock_needle_karst_' + R.choice('abc'), x, z, yw, R.uniform(.6, 1.7) if K.u == 'stone' else R.uniform(.35, .7), -2.5 - e * 9)
        elif not kaya(t_ + R.choice('abb'), x, z, yw, s): continue
        KZ_.append((x, z)); kn += 1; g0 = 5.5 * s
        for _q in range(R.randint(1, 4)):   # kopup asagi yuvarlananlar: cogu yamacin altina dogru
            a_ = yw + R.gauss(0, 1.); g_ = g0 + R.expovariate(.16); u_, v_ = x + math.sin(a_) * g_, z + math.cos(a_) * g_
            kaya(t_ + 'c', u_, v_, R.uniform(0, 6.28), R.uniform(.3, .8))
    nb = 0; on, oo = OT[u['ot'][0]], OT[u['ot'][1]]
    if True:   # yolsuz kareler de: oyuncu her yere cikar
        YB_ = {'kumul': 2200, 'sivri': 4500, 'mesa': 5000, 'batak': 6000}.get(u['stil'], 8200) * (.5 if K.vahsi else 1.) * (1. if len(K.yi) else .7)   # yakin bitki vadideki siklikta (20 bin parcalik tasarim); yalniz 190 m icinde cizilir
        for _ in range(int(YB_ * 4)):   # yakin bitki: yol boyu + orman ici
            if nb >= YB_: break
            if len(K.yi) and R.random() < .5: p, t, _h = K.yol(R.random()); o = R.choice((-1, 1)) * (6.5 + 60 * R.random() ** 1.7); x, z = p[0] - t[1] * o + R.uniform(-4, 4), p[1] + t[0] * o + R.uniform(-4, 4)
            else: x, z = ox + R.random() * B, oz + R.random() * B
            if not (ox < x < ox + B and oz < z < oz + B) or al(top, x, z) > .25 or al(su, x, z) < 1 or al(rd, x, z) < 6 or al(eg, x, z) > .9 or al(kd, x, z) < 4 or al(h, x, z) < 1.5: continue
            f = al(orm, x, z); cali = [m for m in u['kenar'] if m.startswith(('flora_shrub', 'bush_')) or m.startswith('reed_bed') and al(su, x, z) < 16]
            if cali and .06 < f < .94 and R.random() < .75: ekle(KU, R.choice([m for m in cali if m != 'flora_shrub_c'] or cali) if R.random() < .93 else R.choice(cali), x, z, R.uniform(0, 6.28), R.uniform(.7, 1.25), -.08); nb += 1; continue   # orman eteginde cali kusagi: agaclar cayira duvar gibi bitmesin
            n = float(fbm(np.array(x), np.array(z), 26, 85)); T = oo if f > .4 else on
            if f <= .4 and n < .46 and R.random() < .7: continue
            ekle(KU, T[int(n * 37 + R.random() * 1.3) % len(T)], x, z, R.uniform(0, 6.28), R.uniform(1.1, 1.9), -.04); nb += 1
    sus = [[round(float(v), 2) for v in r] for r in ()]; dr = [];   # suyu bu karede baslayan / gecen dereler
    for D in DERE:
        ic = (D[:, 0] >= ox - 8) & (D[:, 0] < ox + B + 8) & (D[:, 1] >= oz - 8) & (D[:, 1] < oz + B + 8); i = np.nonzero(ic)[0]
        if len(i) > 1: dr.append([[round(float(D[t, 0]), 1), round(float(D[t, 1]), 1), round(float(D[t, 2]), 2), round(float(D[t, 3] + 2.2), 1)] for t in range(i[0], i[-1] + 1)])
    gl = [[round(g[0], 1), round(g[1], 1), round(float(g[2]), 2), round(g[3] * 1.12, 1), round(g[4] * 1.12, 1)] for g in GOL if ox <= g[0] < ox + B and oz <= g[1] < oz + B]
    otm = np.clip(1.05 - 1.5 * top - 1. * (su < 2), 0, 1) * np.where(orm > .5, .24, 1.) * np.clip(.35 + 1.1 * fbm(X, Z, 27, 87), 0, 1) * {'kumul': .0, 'batak': .5, 'mesa': .5, 'sivri': .5}.get(u['stil'], 1.); dis = ss(0, 130, np.minimum(kenar(X, Z), np.maximum(kd, 0)) + 60 * (fbm(X, Z, 70, 88) - .5)); otm = otm * dis + (1 - dis); yolm = 1 - ss(3., 6.4, rd + 2.2 * (fbm(X, Z, 21, 611) - .5))   # sinirda ot sikligi disariyla esit; yol kendi karesinde de boyali (uzaktan da gorunur)
    kg = 6 + 7 * fbm(X, Z, 46, 301) + 3 * ss(.5, .7, fbm(X, Z, 140, 303)); kiyi = np.clip(1 - su / kg, 0, 1) * ss(4, 8, rd + 3); kiyi = np.maximum(kiyi, 1 - ss(.3, 1.7, h + 1.2 * (fbm(X, Z, 60, 305) - .5)))   # su kiyisi: camur -> kum -> ot (mavi kanal 0..0.4)
    M = (np.clip(np.dstack([orm, np.maximum(top, yolm * (su > 1.2)), ((kd < 0) & ~np.any([(X > a_ + 5) & (X < a_ + s_ - 5) & (Z > b_ + 5) & (Z < b_ + s_ - 5) for a_, b_, s_ in MAN], axis=0)) * 1. + (kd >= 0) * .4 * kiyi, otm * (1 - yolm)]), 0, 1) * 255).astype('uint8')
    if BAK: HB.append(hc.astype('<f4')); MB.append(M); YB += BY + KU   # dosyaya karenin kendi yuksekligi (hc); h Konoha cevresinde oyundaki gercek zemin: bitki ona oturur
    bh = np.where(M[..., 2] < 128, hc, np.nan)[:-1, :-1].reshape(35, 8, 35, 8); dl = np.isfinite(bh).all((1, 3)); kba = np.where(dl, np.where(np.isfinite(bh), bh, 0).mean((1, 3)), np.nan)   # 32 m'lik kaba haritaya islenecek ortalama
    IK = []   # isik huzmesi: catinin acik kaldigi nokta (en yakin buyuk agaca 4.5-10 m) ama cevresi orman
    _t = np.array([(e[1], e[3]) for e in BY if e[5] > .3 and TERS_(e[0]).startswith(AGACLAR)] or [(1e9, 1e9)]); _Q = np.array([(ox + R.random() * B, oz + R.random() * B) for _ in range(2600)]); _d = cKDTree(_t).query(_Q, k=min(4, len(_t)))[0].reshape(len(_Q), -1)
    for (x, z), d_ in zip(_Q, _d):
        if 4.2 < d_[0] < 10 and d_[-1] < 22 and al(orm, x, z) > .5 and al(su, x, z) > -1 and all((x - q[0]) ** 2 + (z - q[2]) ** 2 > 18 ** 2 for q in IK): IK.append([round(x, 1), round(float(hz(x, z)), 1), round(z, 1)])
        if len(IK) >= 260: break
    J.append(dict(k=[a, b], ulke=K.u, tema=TEMA[(a, b)], buyuk=len(BY), kucuk=len(KU), dere=dr, gol=gl)); J[-1].update(dict(isik=IK) if len(IK) > 3 else {}); J[-1].update(dict(sis=sl) if (sl := [g for g in SIS if ox <= g[0] < ox + B and oz <= g[1] < oz + B]) else {}); J[-1].update(dict(bas=tn) if BAK else {}); tn += len(BY) + len(KU); nk += 1
    if ELM: HB.append(hc.astype('<f4')); MB.append(M); YB.append(BY + KU)
    if not BAK: PAR_.append(paket(hc, M, BY, KU, ox, oz, kba))
    if nk % 20 == 0: print(nk, K.u, TEMA[(a, b)], len(BY), len(KU), flush=True)
if BAK:
    for h, M, j in zip(HB, MB, J):
        gz, gx = np.gradient(h, RES); sh = np.clip(.8 + .5 * (gx * .6 + gz * .5), .2, 1.4)[..., None]; c = np.array([150, 180, 90.]) * np.ones(h.shape + (3,)); c = np.where(M[..., :1] > 90, [60, 100, 50], c); c = np.where(M[..., 1:2] > 90, [190, 150, 100], c); im = Image.fromarray((c * sh).clip(0, 255).astype('uint8')).resize((1120, 1120)); d = ImageDraw.Draw(im); ox, oz = X0 + j['k'][0] * B, Z0 + j['k'][1] * B
        for p in YA[YOLLU[tuple(j['k'])]]: d.ellipse([p[0] - ox - 4, p[1] - oz - 4, p[0] - ox + 4, p[1] - oz + 4], (235, 205, 150))
        for D in j['dere']: d.line([(p[0] - ox, p[1] - oz) for p in D], (70, 130, 190), 12)
        for g in j['gol']: d.ellipse([g[0] - ox - g[3], g[1] - oz - g[4], g[0] - ox + g[3], g[1] - oz + g[4]], (70, 130, 190))
        TS = {v: k for k, v in AD.items()}
        for e in YB[j['bas']:j['bas'] + j['buyuk']]: o = OLC.get(TS[e[0]], [0, -3, 3, 0, 5, -3, 3]); r = max(1.5, (o[2] - o[1]) / 2 * e[5] * .6); ag = TS[e[0]].startswith(('flora', 'tree', 'pine', 'willow', 'momiji', 'birch', 'dead')); d.ellipse([e[1] - ox - r, e[3] - oz - r, e[1] - ox + r, e[3] - oz + r], (35, 80, 35) if ag else (190, 60, 50))
        im.save(f"D:/Naruto 3D Game/_tmp/sehir/par_{j['k'][0]}_{j['k'][1]}.png"); print(j['k'], j['ulke'], j['tema'], j['buyuk'], j['kucuk'], 'h', h.min(), h.max())
    sys.exit()
if ELM:   # Blender on izlemesi ve oyun ayni dosyadan: _tmp/sehir/el.pkl
    pickle.dump(dict(J=J, AD=AD, P=PAR_, H=HB, M=MB, Y=YB, POI=[p for p in POI], LMK=[l for l in LMK if l['id'] in {getattr(e, 'lmk_id', '') for e in ELR} | {'bone_yard', 'ryuchi', 'crashing_waves'}], GOL=GOL, X0=X0, Z0=Z0, B=B, RES=RES, N=N), open(DUR[:-16] + 'el.pkl', 'wb'), protocol=4); print('EL_OK', len(J), flush=True); sys.exit()
pickle.dump(dict(J=J, AD=AD, P=PAR_), open(DUR[:-4] + f'_{ISCI}.pkl', 'wb'), protocol=4); print('isci', ISCI, nk, flush=True)
