extends RefCounted
## Haritadaki (köy dışı) her yapı / eşya Blender modelinden (2026-12-19, kullanıcı: "kodla yapılmış her şey blender ile değişecek
## şehirde ve haritada"). Kırsal takım: plan/blender/assets/rural_*.py -> assets/world_bl/rural; gerisi köy / doğa takımlarından.
## Çarpışma modelin kendi çarpışma parçalarından (VillagesBL ile aynı kurucu). Yerel koordinat Builder'ınki (x doğu, n kuzey).

static var VB = load("res://scripts/world/villages_bl.gd")
const EV := {
	"wood": ["konoha:konoha_farmhouse", "konoha:konoha_laundry_house"],
	"suna": ["villages/suna:suna_shop_adobe", "villages/suna:suna_rock_house_facade"],
	"snow": ["villages/shimo:shimo_house_a", "villages/shimo:shimo_house_b"],
	"iwa": ["villages/tani:tani_house_a", "villages/tani:tani_house_b"],
	"kumo": ["villages/shimo:shimo_house_a", "villages/tani:tani_house_b"],
	"kiri": ["villages/nami:nami_house_a", "villages/nami:nami_house_b"],
	"ame": ["villages/ame:ame_shanty_a", "villages/ame:ame_shanty_b", "villages/ame:ame_shanty_c"],
}
const AGAC := ["flora_broadleaf_a", "flora_broadleaf_b", "flora_broadleaf_c", "flora_maple_a", "flora_sakura_a", "flora_pine_jp_a"]


static func var_mi(nm: String) -> bool:
	return VB.has_model(nm)


## iklim: "sicak" çöl, "kar", "kaya", "" orman
static func iklim(b: Builder, x: float, n: float) -> String:
	var wp := b.w(Vector3(x, 0, n))
	var bio := Game.biome_at(wp.x, wp.z)
	if bio in [3, 13]:
		return "col"
	if bio in [8, 15]:
		return "kar"
	if bio in [5, 9, 14]:
		return "kaya"
	return ""


## kırsal model adı: o iklimin çeşidi varsa o
static func kir(b: Builder, ad: String, x: float, n: float) -> String:
	var ik := iklim(b, x, n)
	for e in ([ik] if ik != "col" else ["col", "sicak", "kaya"]):
		if e != "" and ResourceLoader.exists("res://assets/world_bl/rural/" + ad + "_" + e + ".glb"):
			return "rural:" + ad + "_" + e
	return "rural:" + ad


## modeli koy. gy: yerel taban yüksekliği (NAN = zemin; geniş modelde taban köşelerinin ortalaması)
static func put(b: Builder, nm: String, x: float, n: float, yaw := 0.0, sc := 1.0, gy := NAN, shift := Vector2.ZERO) -> Node3D:
	if not is_instance_valid(b.root) or not b.root.is_inside_tree() or not var_mi(nm):
		return null
	VB._prep(nm)
	var bb: AABB = VB._aabb.get(nm, AABB())
	var f := Builder.rot(0.0, -1.0, yaw)
	var bas := Basis(Vector3.UP, atan2(f.x, -f.y)).scaled(Vector3.ONE * sc)
	var wp := b.w(Vector3(x, 0.0, n)) + bas * Vector3(shift.x, 0.0, shift.y)
	if is_nan(gy):
		var ust := 0.0
		var alt := 1e9
		for q in [Vector2(0.15, 0.15), Vector2(0.85, 0.15), Vector2(0.15, 0.85), Vector2(0.85, 0.85), Vector2(0.5, 0.5)]:
			var w := wp + bas * Vector3(bb.position.x + bb.size.x * q.x, 0.0, bb.position.z + bb.size.z * q.y)
			var hh := Game.terrain_height(w.x, w.z)
			ust += hh * 0.2
			alt = minf(alt, hh)
		wp.y = (ust if bb.size.x * sc > 9.0 else lerpf(alt, ust, 0.4)) - 0.04
	else:
		wp.y = b.origin.y + gy
	if wp.y < -0.3 and Game.terrain_height(wp.x, wp.z) < -0.3 and not nm.contains("dock"):
		return null
	var xf := Transform3D(bas, wp)
	VB._collide(b.root, nm, xf)
	var nd: Node3D = VB._inst(nm)
	b.root.add_child(nd)
	nd.global_transform = xf
	# yol kenarının feneri ve penceresi de ışık verir (han, köycük, kamp, iskele, tezgâh); parça sahneden kalkınca ışığı da kalkar
	var isik := []
	Lights.model(nm.get_slice(":", 1), xf, isik)
	if not isik.is_empty():
		var ad := "y:%d" % nd.get_instance_id()
		Lights.kaydet(ad, isik)
		nd.tree_exiting.connect(func(): Lights.sil(ad), CONNECT_ONE_SHOT)
	var boy := bb.size.length() * sc
	for mi in nd.find_children("*", "GeometryInstance3D", true, false):
		(mi as GeometryInstance3D).visibility_range_end = clampf(boy * 55.0, 140.0, 1800.0)
	if boy > 5.0:
		b.add_solid(xf * Vector3(bb.get_center().x, 0, bb.get_center().z), bb.size.x * sc * 0.42, bb.size.z * sc * 0.42, deg_to_rad(yaw))
	return nd


## ev: Builder.house çağrısının gövdesi (yer / yol denetimi Builder'da)
static func ev(b: Builder, x: float, n: float, wdt: float, _dep: float, yaw: float, style: String) -> bool:
	var L: Array = EV.get(style, EV["wood"])
	var nm: String = L[absi(hash(Vector2i(int(x * 3.0), int(n * 3.0)))) % L.size()]
	if not var_mi(nm):
		nm = L[0]
	if not var_mi(nm):
		return false
	VB._prep(nm)
	var bb: AABB = VB._aabb[nm]
	var sc := clampf(wdt / bb.size.x, 0.8, 1.15)
	put(b, nm, x, n, yaw, sc, NAN, Vector2(-bb.get_center().x, -bb.get_center().z) * 1.0)
	return true


static func cit(b: Builder, cx: float, cn: float, w: float, d: float) -> void:
	for k in 4:
		var L := w if k % 2 == 0 else d
		var say := maxi(1, int(L / 6.1))
		for i in say:
			if k == 2 and i == say / 2:
				continue   # kapı boşluğu
			var t := (i + 0.5) * L / say - L * 0.5
			var s := 1.0 if k < 2 else -1.0
			var p := Vector2(t, d * 0.5 * s) if k % 2 == 0 else Vector2(w * 0.5 * s, t)
			put(b, "konoha:konoha_bamboo_fence", cx + p.x, cn + p.y, 0.0 if k % 2 == 0 else 90.0)


static func kaya(b: Builder, x: float, n: float, s: float) -> void:
	put(b, "common:rock_set", x, n, float(absi(hash(Vector2i(int(x), int(n)))) % 360), clampf(s * 0.55, 0.3, 1.0))


## yol kenarı noktası; true = Blender'la kuruldu
static func slot(b: Builder, node: Node3D, t: String, x: float, n: float, yaw: float, rng: RandomNumberGenerator) -> bool:
	var R = load("res://scripts/world/roadside.gd")
	var g: float = R._g(x, n)
	var yan := func(nm: String, lx: float, ln: float, y2 := 0.0, sc := 1.0) -> void:
		var o := Builder.rot(lx, ln, yaw)
		put(b, nm, x + o.x, n + o.y, yaw + y2, sc)
	match t:
		"milestone":
			put(b, "konoha:konoha_life_signpost", x, n, yaw)
		"shrine":
			put(b, "konoha:konoha_small_shrine", x, n, yaw)
			cicek(b, x + 2.5, n + 1.5)
		"jizo_row":
			put(b, "konoha:konoha_small_shrine", x, n, yaw)
			yan.call("common:stone_toro", -2.2, -0.6)
			yan.call("common:stone_toro", 2.2, -0.6)
		"teahouse":
			put(b, "konoha:konoha_teahouse", x, n, yaw)
			var fo := Builder.rot(0, -4.6, yaw)
			b.interact(Vector3(x + fo.x, g, n + fo.y), 5, "teahouse", "[F] Çay evi: mola ver (20 Ryō, can + chakra dolar)")
			R._villager(node, b, "vendor", Vector3(x + fo.x, g, n + fo.y))
			R._villager(node, b, "sitter", Vector3(x + fo.x * 1.3 + 2.0, g, n + fo.y * 1.3))
		"campfire":
			put(b, kir(b, "rural_camp", x, n), x, n, yaw)
			for lx in [-3.0, 3.0]:
				var o := Builder.rot(lx, -9.5, yaw)
				R._villager(node, b, "sitter", Vector3(x + o.x, g, n + o.y))
		"stall":
			put(b, "common:vending_cart", x, n, yaw)
			yan.call("common:crates_barrels", 3.2, 0.6)
			yan.call("rural:npc_st_supply_stack", -3.4, 0.4)
			var vo := Builder.rot(0, -1.6, yaw)
			R._villager(node, b, "vendor", Vector3(x + vo.x, g, n + vo.y))
		"ruin_tower":
			put(b, kir(b, "rural_ruin", x, n), x, n, yaw)
		"statue":
			put(b, kir(b, "rural_monument", x, n), x, n, yaw)
		"battlefield":
			put(b, "nature:dead_tree_ame_a", x - 5.0, n + 3.0, rng.randf() * 360.0)
			put(b, "nature:dead_tree_ame_c", x + 7.0, n - 4.0, rng.randf() * 360.0)
			for k in 3:
				var a := rng.randf() * TAU
				put(b, "rural:banner_flag", x + cos(a) * rng.randf_range(3.0, 11.0), n + sin(a) * rng.randf_range(3.0, 11.0), rng.randf() * 360.0)
			put(b, "common:crates_barrels", x + 2.0, n + 5.0, rng.randf() * 360.0)
			kaya(b, x + 6.0, n + 3.0, 1.4)
			kaya(b, x - 7.0, n - 4.0, 1.0)
		"giant_tree":
			put(b, "nature:tree_konoha_giant_" + ["a", "b", "c"][absi(int(x)) % 3], x, n, rng.randf() * 360.0)
			yan.call("konoha:konoha_small_shrine", 0.0, -7.0)
		"rocks":
			kaya_obegi(b, x, n, yaw)
		"cave":
			var ik := iklim(b, x, n)
			put(b, "nature:cave_mouth_" + {"col": "canyon", "kar": "ice", "kaya": "granite"}.get(ik, "forest"), x, n, yaw, 0.5, NAN, Vector2(0, 7.0))
		"rest":
			yan.call("common:bench_red", -1.8, 0.0)
			yan.call("common:bench_red", 1.8, 0.0)
			yan.call("common:well_stone", 5.0, 2.0)
			b.tree(x - 4.0, n + 3.0, 1.0, rng, R._g(x - 4.0, n + 3.0))
		"haystack":
			put(b, "konoha:konoha_caravan_stop", x, n, yaw)
		"well":
			put(b, "common:well_stone", x, n, yaw)
			cicek(b, x + 2.5, n + 2.0)
			cicek(b, x - 2.0, n - 2.5)
		_:
			return false
	return true


static func cicek(b: Builder, x: float, n: float) -> void:
	for k in 3:
		put(b, "nature:gc_flowers_wild_" + ["a", "b", "c"][(absi(int(x)) + k) % 3], x + cos(k * 2.1) * 0.7, n + sin(k * 2.1) * 0.7, k * 100.0)


static func kaya_obegi(b: Builder, x: float, n: float, yaw: float) -> void:
	var ik := iklim(b, x, n)
	var gm: String = {"col": "nature:cliff_canyon_red_a", "kaya": "nature:granite_mass_a", "kar": "nature:granite_mass_b"}.get(ik, "nature:granite_mass_b")
	put(b, gm, x, n, yaw, 0.35)
	put(b, "nature:talus_" + {"col": "canyon", "kar": "ice", "kaya": "granite"}.get(ik, "forest"), x, n, yaw, 0.7)


## köyden / yoldan uzaktaki küçük yerler
static func yaban(b: Builder, t: int, x: float, n: float, rng: RandomNumberGenerator) -> void:
	var yaw := rng.randf() * 360.0
	match t:
		0:
			kaya_obegi(b, x, n, yaw)
		1, 2:
			var ik := iklim(b, x, n)
			var wp := b.w(Vector3(x, 0, n))
			var ad: String = {"col": "npc_sh_suna", "kar": "npc_sh_snow", "kaya": "npc_sh_konoha"}.get(ik, "npc_sh_kiri" if Game.biome_at(wp.x, wp.z) == 11 else "npc_sh_konoha")
			put(b, "rural:" + ad, x, n, yaw)
			var o := Builder.rot(3.4, 0.6, yaw)
			put(b, "konoha:konoha_life_firewood", x + o.x, n + o.y, yaw + 20.0)
		3:
			put(b, "nature:log_fallen_giant", x, n, yaw)
		_:
			put(b, kir(b, "rural_ruin", x, n), x, n, yaw)


## harita noktaları (POI): görünüş + kapı / nöbet yerleri; true = kuruldu
static func poi(b: Builder, p: Dictionary, t: String) -> bool:
	var yaw := float(p.get("yaw", 0.0))
	match t:
		"inn":
			return put(b, kir(b, "rural_inn", 0, 0), 0, 0, yaw) != null
		"camp":
			var ok := put(b, kir(b, "rural_camp", 0, 0), 0, 0, yaw) != null
			var o := Builder.rot(14.0, 6.0, yaw)
			put(b, kir(b, "rural_tower", o.x, o.y), o.x, o.y, yaw)
			for k in 5:
				var q := Builder.rot(-12.4 + k * 6.2, 13.0, yaw)
				put(b, "konoha:konoha_bamboo_fence", q.x, q.y, yaw)
			return ok
		"ruin":
			var ok := put(b, kir(b, "rural_ruin", 0, 0), 0, 0, yaw) != null
			var o := Builder.rot(-15.0, 4.0, yaw)
			kaya(b, o.x, o.y, 1.6)
			return ok
		"shrine":
			return put(b, kir(b, "rural_shrine", 0, 0), 0, 0, yaw) != null
		"onsen":
			return put(b, kir(b, "rural_onsen", 0, 0), 0, 0, yaw) != null
		"dock":
			return put(b, kir(b, "rural_dock", 0, 0), 0, 0, yaw + 180.0, 1.0, -b.origin.y + 0.35) != null
		"checkpoint":
			return put(b, kir(b, "rural_checkpoint", 0, 0), 0, 0, yaw + 90.0, 1.0, NAN, Vector2(0.0, -4.0)) != null
		"tower":
			return put(b, kir(b, "rural_tower", 0, 0), 0, 0, yaw) != null
		"monument":
			var ad := String(p["name"])
			if ad.contains("Ağaç"):
				return put(b, "nature:tree_konoha_giant_a", 0, 0, yaw, 3.0) != null
			if ad.contains("Muhafız"):
				return put(b, kir(b, "rural_monument", 0, 0), 0, 0, yaw, 4.0) != null
			if ad.contains("Pagoda"):
				return put(b, "konoha:konoha_exam_tower", 0, 0, yaw, 0.6) != null
	return false


## ağaç türleri: [mesh, uzak mesh] (yaprak kartlı Blender ağaçları, köy ağacı boyuna getirilir)
static var _agac: Array = []
static func agaclar() -> Array:
	if _agac.is_empty():
		var FB = load("res://scripts/world/flora_bl.gd")
		for nm in AGAC:
			var ms: Array = FB.meshes(nm)
			if ms.is_empty():
				continue
			(ms[0] as ArrayMesh).set_meta("bl_far", ms[1])
			_agac.append([ms[0], 9.0 / maxf(1.0, (ms[0] as ArrayMesh).get_aabb().end.y)])
	return _agac


## tarla: pirinç parseli Blender karosu (30 x 20 m); eğim fazlaysa kurulmaz (false)
static func tarla(b: Builder, x: float, n: float, yaw: float, wd: float, dp: float) -> bool:
	var nx := maxi(1, int(round(wd / 30.0)))
	var nz := maxi(1, int(round(dp / 20.0)))
	for i in nx:
		for j in nz:
			var o := Builder.rot((i - (nx - 1) * 0.5) * 30.0, (j - (nz - 1) * 0.5) * 20.0, yaw)
			put(b, "konoha:konoha_paddy_plot", x + o.x, n + o.y, yaw, 1.0, NAN, Vector2(0, 10.0))
	return true


static func bahce(b: Builder, x: float, n: float, yaw: float, wd: float, dp: float) -> void:
	var nx := maxi(2, int(wd / 4.6))
	var nz := maxi(2, int(dp / 3.4))
	for i in nx:
		for j in nz:
			var o := Builder.rot((i - (nx - 1) * 0.5) * 4.6, (j - (nz - 1) * 0.5) * 3.4, yaw)
			put(b, "rural:npc_st_seed_bed", x + o.x, n + o.y, yaw)
