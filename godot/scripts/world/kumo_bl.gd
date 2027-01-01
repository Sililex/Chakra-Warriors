extends RefCounted
## YENİ KUMOGAKURE (2026-12-16): plan _tmp/kumo_plan/plan2.py -> data/world/kumo_plan.json (iğneler, köprüler, binalar),
## Blender kumo_town.py -> world_bl/villages/kumo/kumo_town_<core|homes|rocks|ridge|paths>.glb + data/world/kumo_geo.json
## (köprü uçları / merdiven ağızları gerçek kaya yüzeyinden). Köy vadi tabanından (dünya havzası) yükselen kaya iğnelerinin
## tepesinde; iğneler arası kırmızı çelik / ip köprüler, büyük yükselmeler iğne duvarına oyulmuş merdivenle. Eski Kumo
## kurucusunun görünüşü villages_bl.reskin'de silinir; oyun noktaları (kapı, dükkân, NPC) rol eşlemesiyle yeni binalara taşınır.
## Game.terrain_height iğne tepesi / köprü güvertesi / kapı sırtı yüksekliğini buradan alır. NO_KUMO_BL=1: eski genel kaplama.
const VBL = preload("res://scripts/world/villages_bl.gd")
const VL = preload("res://scripts/world/village_life.gd")
const PLAN := "res://data/world/kumo_plan.json"
const GEO := "res://data/world/kumo_geo.json"
const DIR := "res://assets/world_bl/villages/kumo/"
const PARTS := ["core", "homes", "rocks", "ridge", "paths"]
const CELL := 16.0
const HOUSES := ["kumo_house_cyl_a", "kumo_house_cyl_b", "kumo_house_cyl_c", "kumo_house_cyl_d", "kumo_house_dome", "kumo_house_wood", "kumo_house_cup"]
const LANDMARK := ["kumo_raikage_tower", "kumo_academy", "kumo_hospital", "kumo_gate", "kumo_lightning_training_ground", "kumo_cemetery",
	"kumo_training_ground", "kumo_needle_top_platform", "kumo_eagle_perch"]
## rol -> yeni bina (konoha_bl_link._role_of ile aynı rol anahtarları)
const ROLE := {
	"academy": ["kumo_academy"], "kage": ["kumo_raikage_tower"], "hokage": ["kumo_raikage_tower"], "hospital": ["kumo_hospital"],
	"home_player": ["kumo_player_home"], "inn": ["kumo_inn"], "hotel": ["kumo_inn"], "gamble": ["kumo_gamble"], "tailor": ["kumo_tailor"],
	"weapon": ["kumo_weapon_shop"], "forge": ["kumo_weapon_shop"], "smith": ["kumo_weapon_shop"], "pharmacy": ["kumo_pharmacy"],
	"shop_items": ["kumo_pharmacy"], "mission": ["kumo_mission_office"], "mission_board": ["kumo_mission_office"],
	"bounty": ["kumo_mission_office"], "contract": ["kumo_contract"], "library": ["kumo_library"], "archive": ["kumo_library"],
	"scroll": ["kumo_library"], "bookshop": ["kumo_library"], "police": ["kumo_police"], "anbu": ["kumo_police"], "secret_hq": ["kumo_police"],
	"graveyard": ["kumo_cemetery"], "memorial": ["kumo_cemetery"], "training": ["kumo_training_ground"], "trainer": ["kumo_training_ground"],
	"dojo": ["kumo_training_ground"], "chunin": ["kumo_lightning_training_ground"], "exam": ["kumo_lightning_training_ground"],
	"stadium": ["kumo_lightning_training_ground"], "ramen": ["kumo_eatery"], "bbq": ["kumo_eatery"], "yakiniku": ["kumo_eatery"],
	"teahouse": ["kumo_eatery"], "tea": ["kumo_eatery"], "dango": ["kumo_eatery"], "fish": ["kumo_eatery"], "florist": ["kumo_eatery"],
	"flower": ["kumo_eatery"], "gate": ["kumo_gate"], "caravan": ["kumo_gate"], "farm": ["kumo_house_wood#farm"],
}

var O := Vector3.ZERO
var P: Dictionary = {}
var GE: Dictionary = {}
var N: Array = []
var byid := {}
var segs: Array = []      # köprü güverteleri [a (yerel Vector3), b]
var ridge_a := Vector3.ZERO
var ridge_b := Vector3.ZERO
var grid := {}            # Vector2i -> [["n", i] | ["l", i]]
var built := false
var _kage_out := Vector3.ZERO   # Raikage merdiveninin dibi: kapıya bağlı kişiler burada durur
var _bld := {}            # model adı -> [[kapı noktası (dünya), xf]]
var _home_used := {}
var _anchor: Array = []
var _lamps: Array = []
var _roofs: Array = []


func setup(v: Dictionary) -> bool:
	if not FileAccess.file_exists(PLAN) or not FileAccess.file_exists(GEO):
		return false
	P = JSON.parse_string(FileAccess.get_file_as_string(PLAN))
	GE = JSON.parse_string(FileAccess.get_file_as_string(GEO))
	N = P["needles"]
	for i in N.size():
		byid[String(N[i]["id"])] = N[i]
	var cx := float(v["x"])
	var cz := -float(v["y"])
	O = Vector3(cx, Game.terrain_height_gd(cx, cz), cz)
	for L in GE["links"]:
		var a: Array = L["p0"]
		var b: Array = L["p1"]
		segs.append([Vector3(a[0], a[1], a[2]), Vector3(b[0], b[1], b[2])])
	var g0: Array = P["gate"]["from"]
	var g1: Array = P["gate"]["to"]
	ridge_a = Vector3(g0[0], g0[2], g0[1])
	ridge_b = Vector3(g1[0], g1[2], g1[1])
	# hücre aday listeleri (yükseklik sorgusu her karede çok çağrılıyor)
	for i in N.size():
		var n: Dictionary = N[i]
		var rr := float(n["r"]) * 1.4
		_mark(Rect2(float(n["x"]) - rr, float(n["z"]) - rr, rr * 2.0, rr * 2.0), ["n", i])
	for i in segs.size():
		var a3: Vector3 = segs[i][0]
		var b3: Vector3 = segs[i][1]
		var r2 := Rect2(Vector2(a3.x, a3.z), Vector2.ZERO).expand(Vector2(b3.x, b3.z)).grow(4.0)
		_mark(r2, ["l", i])
	_mark(Rect2(Vector2(ridge_a.x, ridge_a.z), Vector2.ZERO).expand(Vector2(ridge_b.x, ridge_b.z)).grow(12.0), ["r", 0])
	print("Yeni Kumo: köken ", O, ", ", N.size(), " iğne, ", segs.size(), " köprü")
	return true


func _mark(r: Rect2, e: Array) -> void:
	for gx in range(floori(r.position.x / CELL), floori(r.end.x / CELL) + 1):
		for gz in range(floori(r.position.y / CELL), floori(r.end.y / CELL) + 1):
			var k := Vector2i(gx, gz)
			if not grid.has(k):
				grid[k] = []
			grid[k].append(e)


func rad(n: Dictionary, a: float) -> float:
	var sh: Array = n["sh"]
	var na := sh.size()
	var t := fposmod(a, TAU) / TAU * na
	var i := int(t) % na
	var f := t - floorf(t)
	return float(n["r"]) * lerpf(float(sh[i]), float(sh[(i + 1) % na]), f)


## yerel (köy kökenine göre) yürünen yükseklik; yapı yoksa NAN
## y: soranın yerel yüksekliği; köprünün belirgin altındaysa güverte zemin sayılmaz (2027-01-01: köprünün altına giren yukarı fırlıyordu)
func height_local(lx: float, lz: float, y := INF) -> float:
	var k := Vector2i(floori(lx / CELL), floori(lz / CELL))
	var cand: Array = grid.get(k, [])
	if cand.is_empty():
		return NAN
	var best := NAN
	for e in cand:
		if e[0] == "n":
			var n: Dictionary = N[e[1]]
			var dx := lx - float(n["x"])
			var dz := lz - float(n["z"])
			var d := sqrt(dx * dx + dz * dz)
			if d < rad(n, atan2(dz, dx)) * 0.985:
				return float(n["h"])
		elif e[0] == "l":
			var a: Vector3 = segs[e[1]][0]
			var b: Vector3 = segs[e[1]][1]
			var ab := Vector2(b.x - a.x, b.z - a.z)
			var t := clampf((Vector2(lx - a.x, lz - a.z)).dot(ab) / maxf(ab.length_squared(), 0.01), 0.0, 1.0)
			if Vector2(lx, lz).distance_to(Vector2(a.x, a.z) + ab * t) < 2.4:
				var guv := lerpf(a.y, b.y, t)
				if y > guv - 1.6:
					best = guv
		else:
			var ab2 := Vector2(ridge_b.x - ridge_a.x, ridge_b.z - ridge_a.z)
			var t2 := (Vector2(lx - ridge_a.x, lz - ridge_a.z)).dot(ab2) / ab2.length_squared()
			if t2 >= 0.0 and t2 <= 1.0 and Vector2(lx, lz).distance_to(Vector2(ridge_a.x, ridge_a.z) + ab2 * t2) < 8.0:
				best = lerpf(ridge_a.y, ridge_b.y, t2)
	return best


## hızlı seyahat / doğuş: pazar iğnesinde kapıdan merkeze çıkan cadde
func arrival() -> Vector3:
	var m: Dictionary = byid["market"]
	return O + Vector3(float(m["x"]) - 4.0, float(m["h"]) + 0.2, float(m["z"]) + 40.0)


func inside(x: float, z: float, _pad := 0.0) -> bool:
	return absf(x - O.x) < 1000.0 and absf(z - O.z) < 1000.0


func height_world(x: float, z: float, y := INF) -> float:
	var h := height_local(x - O.x, z - O.z, y - O.y)
	if is_nan(h):
		return Game.terrain_height_gd(x, z)
	return O.y + h


# ------------------------------------------------------------------ kurulum
## köy kareler boyunca kurulur (tek karede 5 sn donuyordu): dilim dolunca bir kare nefes. false: köy bu arada boşaltıldı
var _t_dilim := 0
func _nefes(root: Node3D) -> bool:
	if Time.get_ticks_msec() - _t_dilim < BuildSites.dilim("kumo", 8):
		return true
	await Engine.get_main_loop().process_frame
	_t_dilim = Time.get_ticks_msec()
	return is_instance_valid(root) and root.is_inside_tree()


## modeller iş parçacığında önceden okunur; ana oyun beklemez
func _on_yukle(root: Node3D, yollar: Array) -> bool:
	for p in yollar:
		ResourceLoader.load_threaded_request(p)
	for p in yollar:
		while ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			await Engine.get_main_loop().process_frame
		if ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_LOADED:
			_tut.append(ResourceLoader.load_threaded_get(p))
	_t_dilim = Time.get_ticks_msec()
	return is_instance_valid(root) and root.is_inside_tree()


var _tut: Array = []   # kurulum bitene dek modeller bellekte


func build(node: Node3D) -> Node3D:
	var t0 := Time.get_ticks_msec()
	var root := Node3D.new()
	root.name = "KumoBL"
	# eski Kumo evlerinin görünmez gizleme kutuları (OccluderInstance3D) kalıyordu: arkalarındaki yeni binaları parça parça
	# siliyordu (2026-12-16 kullanıcı: "binalar kayboluyor parça parça")
	var occ_n := 0
	for oi in node.find_children("*", "OccluderInstance3D", true, false):
		(oi as Node).queue_free()
		occ_n += 1
	print("Yeni Kumo: eski gizleme kutusu silindi ", occ_n)
	node.add_child(root)
	root.global_transform = Transform3D.IDENTITY
	var yollar := {}
	for part in PARTS:
		yollar[DIR + "kumo_town_%s.glb" % part] = true
	for b in P["b"]:
		if b.has("m"):
			yollar["res://assets/world_bl/kumo2/%s.glb" % String(b["m"])] = true
	for e in P.get("agac", []):
		for dk in load("res://scripts/world/flora_bl.gd").DIRS:
			yollar[String(dk) + String(e[0]) + ".glb"] = true
	if not await _on_yukle(root, yollar.keys().filter(func(y): return ResourceLoader.exists(y))):
		return null
	for part in PARTS:
		if not await _nefes(root):
			return null
		var p := DIR + "kumo_town_%s.glb" % part
		var ps: PackedScene = load(p) if ResourceLoader.exists(p) else null
		if ps == null:
			push_warning("Kumo parçası yok: " + p)
			continue
		var inst: Node3D = ps.instantiate()
		inst.name = "Kumo_" + part
		root.add_child(inst)
		inst.global_position = O
		VBL.vcol_fix(inst)
		for gi in inst.find_children("*", "GeometryInstance3D", true, false):
			(gi as GeometryInstance3D).visibility_range_end = 0.0
	_bld.clear()
	_home_used.clear()
	_lamps.clear()
	_roofs.clear()
	for b in P["b"]:
		if not await _nefes(root):
			return null
		var nm := String(b["a"])
		var nid := String(b["n"])
		var y := 0.0
		if byid.has(nid):
			y = float(byid[nid]["h"])
		elif nid == "farm":
			y = Game.terrain_height_gd(O.x + float(b["x"]), O.z + float(b["z"])) - O.y
		if b.has("m"):   # kumogakure.png binaları (plan/blender/kumo2): a = işlevi, m = görünüşü
			_yeni(root, nm, b, y)
			continue
		_put(root, nm, float(b["x"]), float(b["z"]), y, float(b["r"]), float(b["s"]), not (nm in LANDMARK), nid == "farm")
	var nb := 0
	for L in GE["links"]:
		if not await _nefes(root):
			return null
		if _bridge(root, L):
			nb += 1
	if not await _agaclar(root) or not await _bas(root):
		return null
	if not await _sokak(root):
		return null
	var nmm := VBL._flush(root)
	for mmi in root.find_children("*", "MultiMeshInstance3D", false, false):
		if String(mmi.name).begins_with("KU"):
			continue
		(mmi as MultiMeshInstance3D).visibility_range_end = 2000.0
	if not await _nefes(root):
		return null
	_clouds(root)
	_relink()
	_tut.clear()
	var tm := Timer.new()
	tm.name = "KumoNoktaDuzelt"
	tm.wait_time = 2.0
	tm.autostart = true
	root.add_child(tm)
	tm.timeout.connect(_fix_new)
	built = true
	print("Yeni Kumo kuruldu: %d yapı, %d köprü, %d çoklu örnek, %d ms" % [P["b"].size(), nb, nmm, Time.get_ticks_msec() - t0])
	return root


var KM = null        # model okuyucu (koy_plan_bl.gd ile aynı): yakın + uzak mesh, çarpışma
var _isik := []      # modellerin fenerleri ve yanan pencereleri (lights.gd)
var _ku := {}        # [hücre, ad, uzak] -> {mesh, xf}


func _yeni(root: Node3D, nm: String, b: Dictionary, ly: float) -> void:
	if KM == null:
		KM = load("res://scripts/world/koy_plan_bl.gd").new()
		KM.dizin = "res://assets/world_bl/kumo2/"
	var m := String(b["m"])
	var d: Dictionary = KM._model(m)
	if d["y"] == null:
		push_warning("Kumo modeli yok: " + m)
		return
	var bb: AABB = (d["y"] as Mesh).get_aabb()
	var bs := Basis(Vector3.UP, deg_to_rad(float(b["r"]) + 180.0)).scaled(Vector3.ONE * float(b["ms"]))
	var xf := Transform3D(bs, O + Vector3(float(b["x"]), ly - 0.1, float(b["z"])) - bs * Vector3(bb.get_center().x, 0.0, bb.get_center().z))
	Lights.model(m, xf, _isik)
	_ku_ekle(m, false, d["y"], xf)
	_ku_ekle(m, true, d["u"], xf)
	var body := VBL._body_at(root, xf.origin)
	for s in d["sh"]:
		var cs := CollisionShape3D.new()
		cs.shape = s[0]
		if LazyFx.g("VillageRuin")._has_ruin(m):
			cs.set_meta("yapi", [m, bs, Color(0, 0, 0, 1), xf.origin])
		elif LazyFx.g("VillageBlast").altyapi(m):
			cs.set_meta("altyapi", true)
		body.add_child(cs)
		cs.global_transform = xf * (s[1] as Transform3D)
	var door: Vector3 = xf * Vector3(0, 0.0, 1.6)
	door.y = O.y + ly + 0.4
	if not _bld.has(nm):
		_bld[nm] = []
	_bld[nm].append([door, xf])
	_roofs.append(xf * Vector3(bb.get_center().x, bb.end.y, bb.get_center().z))


func _ku_ekle(nm: String, uzak: bool, mesh: Mesh, xf: Transform3D) -> void:
	if mesh == null:
		return
	var k := [Vector2i(floori(xf.origin.x / 128.0), floori(xf.origin.z / 128.0)), nm, uzak]
	if not _ku.has(k):
		_ku[k] = {"mesh": mesh, "xf": []}
	_ku[k]["xf"].append(xf)


func _agaclar(root: Node3D) -> bool:
	var F = load("res://scripts/world/flora_bl.gd")
	for e in P.get("agac", []):
		if not await _nefes(root):
			return false
		var ms: Array = F.meshes(e[0])
		if ms.is_empty():
			continue
		var xf := Transform3D(Basis(Vector3.UP, float(e[3])).scaled(Vector3.ONE * float(e[4])), O + Vector3(float(e[1]), (float(e[5]) if not e[5] is String else Game.terrain_height_gd(O.x + float(e[1]), O.z + float(e[2])) - O.y) - 0.3, float(e[2])))
		_ku_ekle("agac_" + String(e[0]), false, ms[0], xf)
		_ku_ekle("agac_" + String(e[0]), true, ms[1], xf)
	return true


## yaşayan sokak (plan/sokak.py kumo): tezgâh, duvar dibi, fener, rüzgârgülü ipleri
func _sokak(root: Node3D) -> bool:
	var S = load("res://scripts/world/sokak_bl.gd").new()
	S.hazirla("kumo", O, func(x: float, z: float) -> float: return O.y + height_local(x, z))
	for b in P["b"]:
		if not b.has("m"):
			S.engel(float(b["x"]), float(b["z"]), 0.0, [-1.2, 1.2, 1.2, 1.2])
			continue
		var mm: Mesh = KM._model(String(b["m"]))["y"]
		if mm == null:
			continue
		var e: Vector3 = mm.get_aabb().size * float(b["ms"]) * 0.5
		S.yapi(float(b["x"]), float(b["z"]), deg_to_rad(float(b["r"]) + 180.0), [-e.x, e.x, e.z, e.z])
	if not await _nefes(root):
		return false
	S.yerlestir()
	if not await S.bitir(root):
		return false
	Lights.kaydet("v:kumo", _isik)
	_lamps.append_array(Array(S.sokak_fener))   # _relink köyün ışıklarını silip bu listeden yeniden ekler
	return true


func _bas(root: Node3D) -> bool:
	for k in _ku:
		if not await _nefes(root):
			_ku.clear()
			return false
		var g: Dictionary = _ku[k]
		var org: Vector3 = (g["xf"][0] as Transform3D).origin
		if load("res://scripts/world/village_ruin.gd")._has_ruin(String(k[1])):
			(g["mesh"] as Mesh).set_meta("k2", String(k[1]))
			(g["mesh"] as Mesh).set_meta("k2_uzak", k[2])
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = g["mesh"]
		mm.instance_count = g["xf"].size()
		for i in mm.instance_count:
			var xf: Transform3D = g["xf"][i]
			xf.origin -= org
			mm.set_instance_transform(i, xf)
			mm.set_instance_custom_data(i, Color(0, 0, 0, 1))
		var mi := MultiMeshInstance3D.new()
		mi.name = "KU%s_%s_%d_%d" % ["U" if k[2] else "Y", k[1], k[0].x, k[0].y]
		mi.multimesh = mm
		root.add_child(mi)
		mi.global_position = org
		if k[2]:
			mi.visibility_range_begin = 210.0
			mi.visibility_range_end = 1100.0 if String(k[1]).begins_with("agac_") else 4000.0
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else:
			mi.visibility_range_end = 210.0
	_ku.clear()
	return true


func _put(root: Node3D, nm: String, lx: float, lz: float, ly: float, yaw_plan: float, s: float, batch: bool, farm: bool) -> void:
	VBL._prep(nm)
	if not VBL.has_model(nm):
		return
	var bb: AABB = VBL._aabb[nm]
	var yaw := deg_to_rad(yaw_plan + 180.0)   # plan: ön yüz (-z) hedefe; kit modellerinde kapı +z
	var b := Basis(Vector3.UP, yaw).scaled(Vector3.ONE * s)
	var off := Vector3(bb.get_center().x, 0.0, bb.get_center().z)
	var p := O + Vector3(lx, ly - 0.1, lz) - b * off
	var xf := Transform3D(b, p)
	VBL._collide(root, nm, xf)
	if nm != "kumo_lamp":   # onun ışığı _lamps listesinden
		Lights.model(nm, xf, _isik)
	if batch:
		var ck := Vector2i(floori(p.x / 128.0), floori(p.z / 128.0))
		var gk := "%s|%s" % [nm, ck]
		if not VBL._groups.has(gk):
			VBL._groups[gk] = [nm, []]
		(VBL._groups[gk][1] as Array).append(xf)
	else:
		var n := VBL._inst(nm)
		root.add_child(n)
		n.global_transform = xf
		for gi in n.find_children("*", "GeometryInstance3D", true, false):
			(gi as GeometryInstance3D).visibility_range_end = 2500.0
	var door: Vector3 = xf * Vector3(bb.get_center().x, 0.0, bb.end.z + 1.5)
	door.y = O.y + ly + 0.4
	if nm == "kumo_raikage_tower":   # ofis kapısı +X yönündeki balkonda; merdiveni ayrı model, kuleyle aynı yerde (2026-12-27 Discord: giriş kapıda değildi)
		door = xf * Vector3(10.2, 3.35, 0.0)
		_kage_out = xf * Vector3(16.8, 0.3, 0.0)
		VBL._prep("kumo_raikage_stair")
		VBL._collide(root, "kumo_raikage_stair", xf)
		var md := VBL._inst("kumo_raikage_stair")
		root.add_child(md)
		md.global_transform = xf
	var key := nm + ("#farm" if farm else "")
	if not _bld.has(key):
		_bld[key] = []
	_bld[key].append([door, xf])
	if nm == "kumo_lamp":
		_lamps.append(xf * Vector3(0, 3.2, 0))
	if nm.begins_with("kumo_house") or nm == "kumo_player_home":
		_roofs.append(xf * Vector3(bb.get_center().x, bb.end.y, bb.get_center().z))


## köprü: kit köprüsü (kırmızı çelik / ip) uzunluğuna göre boyuna ölçeklenir, eğime yatırılır
func _bridge(root: Node3D, L: Dictionary) -> bool:
	var nm := "kumo_red_bridge_24" if String(L["k"]) == "red" else ("kumo_rope_bridge_egim" if String(L["k"]) == "rope_egim" else "kumo_rope_bridge")
	VBL._prep(nm)
	if not VBL.has_model(nm):
		return false
	var bb: AABB = VBL._aabb[nm]
	var a: Array = L["p0"]
	var c: Array = L["p1"]
	var pa := O + Vector3(a[0], a[1], a[2])
	var pb := O + Vector3(c[0], c[1], c[2])
	var f := (pb - pa).normalized()
	# iki uçta 1.5 m tepeye biner; merdiven sahanlığına bağlanan uçta (w0 / w1) uzatma yok: köprü sahanlık kenarında,
	# sahanlık yüksekliğinde biter (eğimli köprüde uzatma ucu alçaltıp basamak, kapı çerçevesi dönüşü kapatıyordu)
	pa -= f * (0.0 if L.get("w0", false) else 1.5)
	pb += f * (0.0 if L.get("w1", false) else 1.5)
	var length := pa.distance_to(pb)
	var side := Vector3.UP.cross(f).normalized()
	var up := f.cross(side).normalized()
	var along_x := bb.size.x > bb.size.z
	var model_len := bb.size.x if along_x else bb.size.z
	var k := length / maxf(model_len, 1.0)
	var bs: Basis
	if along_x:
		bs = Basis(f * k, up, -side)
	else:
		bs = Basis(side, up, f * k)
	var mid := (pa + pb) * 0.5
	var xf := Transform3D(bs, mid - bs * Vector3(bb.get_center().x, 0.0, bb.get_center().z) + Vector3(0, 0.02, 0))
	# çarpışma: ölçekli şekil yerine yüzler dönüştürülüp yeni şekil (Jolt eşit olmayan ölçeği sevmiyor)
	var body := VBL._body_at(root, xf.origin)
	for e in VBL._col.get(nm, []):
		var sh = e[0]
		if sh is ConcavePolygonShape3D or sh is ConvexPolygonShape3D:
			var src: PackedVector3Array = (sh as ConcavePolygonShape3D).get_faces() if sh is ConcavePolygonShape3D else (sh as ConvexPolygonShape3D).points
			var out := PackedVector3Array()
			var t2: Transform3D = xf * (e[1] as Transform3D)
			if sh is ConcavePolygonShape3D:
				for q in src:
					out.append(t2 * q)
				var ns := ConcavePolygonShape3D.new()
				ns.set_faces(out)
				var cs := CollisionShape3D.new()
				cs.shape = ns
				body.add_child(cs)
				cs.global_transform = Transform3D.IDENTITY
			else:
				for q in src:
					out.append(t2 * q)
				var nc := ConvexPolygonShape3D.new()
				nc.points = out
				var cs2 := CollisionShape3D.new()
				cs2.shape = nc
				body.add_child(cs2)
				cs2.global_transform = Transform3D.IDENTITY
		else:
			var cs3 := CollisionShape3D.new()
			cs3.shape = sh
			body.add_child(cs3)
			cs3.global_transform = xf * (e[1] as Transform3D)
	Lights.model(nm, xf, _isik)   # köprünün asılı fenerleri
	var n := VBL._inst(nm)
	root.add_child(n)
	n.global_transform = xf
	for gi in n.find_children("*", "GeometryInstance3D", true, false):
		(gi as GeometryInstance3D).visibility_range_end = 2000.0
	return true


## bulut denizi (vadide, iğnelerin alt yarısı) + iğne bellerinde ince bulut kuşakları: gökteki Blender bulutlarının
## kendi örgüsü ve gölgelendiricisi (gün / gece rengi gökle birlikte değişir)
func _clouds(root: Node3D) -> void:
	var mat: ShaderMaterial = null
	var env = Game.world.get("env") if Game.world != null else null
	if env != null and env.get("clouds_bl") != null:
		mat = env.clouds_bl.mat
	if mat == null:
		mat = ShaderMaterial.new()
		mat.shader = load("res://shaders/cloud_bl.gdshader")
	var meshes := {}
	for k in ["sea_0", "sea_1", "sc_0", "sc_1"]:
		var p := "res://assets/sky/cloud_%s.glb" % k
		if not ResourceLoader.exists(p):
			continue
		var tmp: Node = (load(p) as PackedScene).instantiate()
		for mi in tmp.find_children("*", "MeshInstance3D", true, false):
			meshes[k] = (mi as MeshInstance3D).mesh
		tmp.free()
	if meshes.is_empty():
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 1907
	var cr := Node3D.new()
	cr.name = "KumoBulut"
	root.add_child(cr)
	# deniz: vadi tabanının ~85-115 m üstünde, köyün altını örter (pazar 140 m'de bulutun hemen üstünde)
	for i in 26:
		var k2: String = ["sea_0", "sea_1"][i % 2]
		if not meshes.has(k2):
			continue
		var mi := MeshInstance3D.new()
		mi.mesh = meshes[k2]
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var a := rng.randf() * TAU
		var rr := sqrt(rng.randf()) * 900.0
		mi.scale = Vector3(rng.randf_range(0.7, 1.1), rng.randf_range(0.5, 0.8), rng.randf_range(0.7, 1.1))
		mi.rotation.y = rng.randf() * TAU
		mi.position = O + Vector3(cos(a) * rr, rng.randf_range(70.0, 95.0), sin(a) * rr)
		cr.add_child(mi)
	# bel kuşakları: birkaç iğnenin belinde ince uzun sıra bulutu
	for i in 14:
		var n: Dictionary = N[rng.randi() % N.size()]
		var k3: String = ["sc_0", "sc_1"][i % 2]
		if not meshes.has(k3):
			continue
		var mi2 := MeshInstance3D.new()
		mi2.mesh = meshes[k3]
		mi2.material_override = mat
		mi2.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi2.scale = Vector3(rng.randf_range(0.25, 0.4), rng.randf_range(0.25, 0.4), rng.randf_range(0.25, 0.4))
		mi2.rotation.y = rng.randf() * TAU
		mi2.position = O + Vector3(float(n["x"]) + rng.randf_range(-40, 40), float(n["h"]) * rng.randf_range(0.6, 0.8), float(n["z"]) + rng.randf_range(-40, 40))
		cr.add_child(mi2)


# ------------------------------------------------------------------ oyun noktaları: eski köyün noktaları yeni binalara
func _onto(p: Vector3) -> Vector3:
	var lx := p.x - O.x
	var lz := p.z - O.z
	var h := height_local(lx, lz)
	if not is_nan(h):
		return Vector3(p.x, O.y + h + 0.4, p.z)
	var best: Dictionary = {}
	var bd := 1e18
	for n in N:
		var d := Vector2(lx - float(n["x"]), lz - float(n["z"])).length() - rad(n, atan2(lz - float(n["z"]), lx - float(n["x"])))
		if d < bd:
			bd = d
			best = n
	var dv := Vector2(lx - float(best["x"]), lz - float(best["z"]))
	var a := dv.angle()
	var q := Vector2(float(best["x"]), float(best["z"])) + Vector2(cos(a), sin(a)) * minf(dv.length(), rad(best, a) * 0.7)
	return Vector3(O.x + q.x, O.y + float(best["h"]) + 0.4, O.z + q.y)


func _scaled(old: Vector3) -> Vector3:
	var rel := Vector2(old.x - O.x, old.z - O.z) * (650.0 / 1100.0)
	return _onto(Vector3(O.x + rel.x, 0.0, O.z + rel.y))


func _move(old: Vector3) -> Vector3:
	var best = null
	var bd := 60.0
	for a in _anchor:
		var d := (a[0] as Vector3).distance_to(old)
		if d < bd:
			bd = d
			best = a
	if best != null:
		return _onto((best[1] as Vector3) + (old - (best[0] as Vector3)) * Vector3(1, 0, 1))
	return _scaled(old)


func _new_of(role: String, old: Vector3) -> Variant:
	var oc := _scaled(old)
	if role == "home":
		var bestk := ""
		var bp := Vector3.ZERO
		var bd := 1e18
		for nm in HOUSES:
			var l: Array = _bld.get(nm, [])
			for i in l.size():
				var k := "%s#%d" % [nm, i]
				if _home_used.has(k):
					continue
				var d := Vector2(l[i][0].x, l[i][0].z).distance_squared_to(Vector2(oc.x, oc.z))
				if d < bd:
					bd = d
					bestk = k
					bp = l[i][0]
		if bestk == "":
			return null
		_home_used[bestk] = true
		return bp
	for nm in ROLE.get(role, []):
		var l2: Array = _bld.get(nm, [])
		if l2.is_empty():
			continue
		var b2: Vector3 = l2[0][0]
		for e in l2:
			if Vector2(e[0].x, e[0].z).distance_to(Vector2(oc.x, oc.z)) < Vector2(b2.x, b2.z).distance_to(Vector2(oc.x, oc.z)):
				b2 = e[0]
		return b2
	return null


func _set_pos(it: Dictionary, old: Vector3, np: Vector3) -> void:
	it["pos"] = np
	if it.has("out") and it["out"] is Vector3:
		var o: Vector3 = np + ((it["out"] as Vector3) - old) * Vector3(1, 0, 1)
		o.y = np.y
		it["out"] = o
	for k in it.keys():
		if k != "pos" and k != "out" and it[k] is Vector3 and (it[k] as Vector3).distance_to(old) < 40.0:
			it[k] = np + ((it[k] as Vector3) - old)


func _near(p: Vector3) -> bool:
	return Vector2(p.x - O.x, p.z - O.z).length() < 1300.0


## kurulumdan sonra eklenen noktalar (pano, hoca, iş yeri, doğuş): iğne alanında yerde / havada kalan en yakın tepeye
func _off(p: Vector3) -> bool:
	var lx := p.x - O.x
	var lz := p.z - O.z
	if Vector2(lx, lz).length() > 700.0:
		return false   # vadi çiftlikleri: zemin doğru
	var h := height_local(lx, lz)
	return is_nan(h) or absf(O.y + h + 0.4 - p.y) > 3.0


func _fix_new() -> void:
	var n := 0
	_talim_kuklasi()
	for it in Interact.items:
		if it is Dictionary and (it.get("interior", false) or it.get("kapi_ust", false)):
			continue   # 2026-12-27 Discord: bina içi (köyün 1500 m üstünde) "havada kalmış" sanılıp çıkış / zirve kapısı tepeye iniyordu: içeride kalınıyordu
		if it is Dictionary and (it as Dictionary).has("pos") and it["pos"] is Vector3 and _off(it["pos"]):
			var old: Vector3 = it["pos"]
			_set_pos(it, old, _move(old))
			n += 1
	for i in Spawner.pending.size():
		var s2 = Spawner.pending[i]
		if s2 is Array and (s2 as Array).size() > 1 and s2[1] is Vector3 and _off(s2[1]):
			s2 = (s2 as Array).duplicate()
			s2[1] = _move(s2[1])
			Spawner.pending[i] = s2
			n += 1
		elif s2 is Dictionary and (s2 as Dictionary).has("pos") and s2["pos"] is Vector3 and _off(s2["pos"]):
			s2 = (s2 as Dictionary).duplicate()
			s2["pos"] = _move(s2["pos"])
			Spawner.pending[i] = s2
			n += 1
	if n > 0:
		print("Yeni Kumo: sonradan eklenen %d nokta tepeye taşındı" % n)


## Akademi avlusu ve kuklaları: eski köyün avlusundan taşınırken her kukla başka bir binanın yanına gidiyor, avluda kukla kalmıyordu
## (ilk görev bitmiyordu, 2026-12-31 oyuncu). Akademinin tepesinde binasız düz bir yer aranır, dört kukla oraya sıralanır.
func _avlu(sites: Array) -> void:
	var ak: Array = _bld.get("kumo_academy", [])
	var yer = null
	for s in sites:
		if String(s.get("type", "")) == "academy_yard":
			yer = s
	if ak.is_empty() or yer == null:
		return
	var a: Vector3 = ak[0][0]
	var best = null
	var bd := 1e9
	for i in 24:
		for r in [9.0, 13.0, 17.0, 22.0, 28.0, 35.0]:
			var p: Vector3 = a + Vector3(cos(i * TAU / 24.0), 0, sin(i * TAU / 24.0)) * r
			var cost: float = r
			var h0 := height_local(p.x - O.x, p.z - O.z)
			if is_nan(h0) or absf(O.y + h0 - a.y) > 2.5:
				continue
			for k in 8:   # 8 m çevresi aynı düzlükte
				var h1 := height_local(p.x - O.x + cos(k * TAU / 8.0) * 8.0, p.z - O.z + sin(k * TAU / 8.0) * 8.0)
				if is_nan(h1) or absf(h1 - h0) > 0.4:
					cost += 1000.0
			for nm in _bld:
				var ad: String = nm.get_slice("#", 0)
				var ufak: bool = ad in ["kumo_lamp", "kumo_bench", "kumo_planter", "kumo_signpost"]
				for e in _bld[nm]:
					var xf: Transform3D = e[1]
					VBL._prep(ad)
					var fr: float = VBL._foot_r(ad) * xf.basis.get_scale().x if VBL._aabb.has(ad) else 8.0
					var bos := Vector2(xf.origin.x - p.x, xf.origin.z - p.z).length() - fr - (0.0 if ufak else 7.0)
					if absf(xf.origin.y - p.y) < 15.0 and bos < 0.0:
						cost += 20.0 if ufak else 100.0 - bos * 10.0
			if cost < bd:
				bd = cost
				best = Vector3(p.x, O.y + h0 + 0.1, p.z)
	if best == null:
		return
	var eski: Vector3 = yer["pos"]
	yer["pos"] = best
	if yer.get("front") is Vector3:
		yer["front"] = best + (yer["front"] - eski) * Vector3(1, 0, 1)
	var yon: Vector3 = (a - best) * Vector3(1, 0, 1)
	var yan := yon.normalized().cross(Vector3.UP)
	# kuklalar köy kurulmadan önce, eski zeminde yaratılmış oluyor (bulutun altında kalıyorlardı): düğümün kendisi avluya taşınır
	var yerler: Array = []
	for i in 4:
		yerler.append(best + yan * (i - 1.5) * 3.2)
	var agac := Engine.get_main_loop() as SceneTree
	var sira := 0
	for d in agac.get_nodes_in_group("fighters"):
		if d is TrainingDummy and _off(d.global_position) and Vector2(d.global_position.x - O.x, d.global_position.z - O.z).length() < 700.0:
			d._anchor = null
			d.global_position = yerler[sira % 4] - yon.normalized() * 3.0 * (sira / 4)   # dörtten fazlası arka sıraya
			sira += 1
	while sira < 4:   # köy açılışta kurulduysa henüz kukla yok: sıraya yazılır; oyun içinde kurulduysa hemen dikilir
		if Game.player == null:
			Spawner.pending.append(["dummy", yerler[sira], false])
		else:
			var y := TrainingDummy.new()
			agac.current_scene.add_child(y)
			y.global_position = yerler[sira]
		sira += 1


## Talim alanının kuklaları: köy taşınırken başka tepelere dağılıyordu, alanda hiç kukla kalmıyordu (2027-01-01 oyuncu)
var _kukla_oldu := false
func _talim_kuklasi() -> void:
	if _kukla_oldu or Game.player == null:
		return
	var t: Vector3 = Exams.find_point(["training"], "kumo")
	if not _near(t) or _off(t):   # nokta henüz tepeye taşınmadı
		return
	_kukla_oldu = true
	var ana := (Engine.get_main_loop() as SceneTree).current_scene
	var n := 0
	for r in [4.5, 7.0, 10.0]:
		for i in 12:
			var p: Vector3 = t + Vector3(cos(i * TAU / 12.0), 0, sin(i * TAU / 12.0)) * r
			var h := height_local(p.x - O.x, p.z - O.z)
			if n >= 3 or is_nan(h) or absf(O.y + h - t.y) > 1.0:
				continue
			var dolu := false
			for nm in _bld:
				for e in _bld[nm]:
					if Vector2(e[0].x - p.x, e[0].z - p.z).length() < 7.0:
						dolu = true
			for d in ana.get_tree().get_nodes_in_group("fighters"):
				if d is TrainingDummy and d.global_position.distance_to(Vector3(p.x, O.y + h, p.z)) < 3.0:
					dolu = true
			if dolu:
				continue
			var y := TrainingDummy.new()
			ana.add_child(y)
			y.global_position = Vector3(p.x, O.y + h + 0.05, p.z)
			n += 1
	if n > 0:
		Spawner.maruta_near(ana, t)   # asılı kütük


func _relink() -> void:
	var LK = load("res://scripts/world/konoha_bl_link.gd")
	_anchor.clear()
	var unmapped := {}
	var rest: Array = []
	var moved := 0
	for it in Interact.items:
		if not (it is Dictionary) or it.get("interior", false) or not (it as Dictionary).has("pos") or not (it["pos"] is Vector3) or not _near(it["pos"]):
			continue
		var old: Vector3 = it["pos"]
		var role: String = LK._role_of(it)
		var np = _new_of(role, old) if role != "" else null
		if np == null:
			rest.append(it)
			if role != "":
				unmapped[role] = unmapped.get(role, 0) + 1
			continue
		var kage := role in ["kage", "hokage"] and _kage_out != Vector3.ZERO
		_anchor.append([old, _kage_out if kage else np])   # kulenin çevresindeki kişiler merdiven dibinde, balkonda değil
		_set_pos(it, old, np)
		if kage:
			it["kapi_ust"] = true
			if it.has("out"):
				it["out"] = np
		moved += 1
	for it2 in rest:
		var old2: Vector3 = it2["pos"]
		_set_pos(it2, old2, _move(old2))
		moved += 1
	for i in Spawner.pending.size():
		var s2 = Spawner.pending[i]
		if s2 is Dictionary and (s2 as Dictionary).has("pos") and s2["pos"] is Vector3 and _near(s2["pos"]):
			s2 = (s2 as Dictionary).duplicate()
			s2["pos"] = _move(s2["pos"])
			Spawner.pending[i] = s2
		elif s2 is Array and (s2 as Array).size() > 1 and s2[1] is Vector3 and _near(s2[1]):
			s2 = (s2 as Array).duplicate()
			s2[1] = _move(s2[1])
			Spawner.pending[i] = s2
		elif s2 is Array and (s2 as Array).size() > 0 and s2[0] is Vector3 and _near(s2[0]):
			s2 = (s2 as Array).duplicate()
			s2[0] = _move(s2[0])
			Spawner.pending[i] = s2
	var sites: Array = []
	for st in VL.sites.get("kumo", []):
		var s3: Dictionary = (st as Dictionary).duplicate()
		if s3.has("pos") and s3["pos"] is Vector3:
			var o3: Vector3 = s3["pos"]
			s3["pos"] = _move(o3)
			if s3.has("front") and s3["front"] is Vector3:
				s3["front"] = s3["pos"] + ((s3["front"] as Vector3) - o3) * Vector3(1, 0, 1)
		sites.append(s3)
	VL.sites["kumo"] = sites
	_avlu(sites)
	# akşam eve girenler: yeni ev kapıları
	var doors: Array = []
	for nm in HOUSES:
		for e in _bld.get(nm, []):
			doors.append(e[0])
	VL.doors["kumo"] = doors
	CityInfill.lots_by["kumo"] = []
	CityInfill.done["kumo"] = true
	Builder.roof_points["kumo"] = _roofs
	# eski köyün fener ışıkları (vadi tabanında, bulutun altında) yerine yeni fenerler
	var keep := PackedVector3Array()
	for q in Lights.points:
		if not _near(q):
			keep.append(q)
	Lights.points = keep
	for q2 in _lamps:
		Lights.add(q2)
	# sokak noktaları: iğne tepelerinde boş yerler (köylüler bunlar arasında yürür; kenar korkuluğu düşmeyi önler)
	var pts: Array = []
	var rng := RandomNumberGenerator.new()
	rng.seed = 77
	for n in N:
		var want := clampi(int(PI * float(n["r"]) * float(n["r"]) / 260.0), 4, 40)
		var got := 0
		for t in want * 6:
			if got >= want:
				break
			var a := rng.randf() * TAU
			var rr := sqrt(rng.randf()) * 0.8
			var lx := float(n["x"]) + cos(a) * rad(n, a) * rr
			var lz := float(n["z"]) + sin(a) * rad(n, a) * rr
			if n.has("crest") and Vector2(lx, lz).distance_to(Vector2(n["crest"][0], n["crest"][1])) < float(n["crest"][2]) + 2.0:
				continue
			var w := Vector3(O.x + lx, O.y + float(n["h"]) + 0.1, O.z + lz)
			var bad := false
			for nm in _bld:
				if nm == "kumo_lamp" or nm == "kumo_bench" or nm == "kumo_planter" or nm == "kumo_signpost":
					continue
				for e in _bld[nm]:
					var xf: Transform3D = e[1]
					VBL._prep(nm.get_slice("#", 0))
					var fr: float = VBL._foot_r(nm.get_slice("#", 0)) * xf.basis.get_scale().x if VBL._aabb.has(nm.get_slice("#", 0)) else 8.0
					if Vector2(xf.origin.x, xf.origin.z).distance_to(Vector2(w.x, w.z)) < fr + 1.5:
						bad = true
						break
				if bad:
					break
			if bad:
				continue
			pts.append(w)
			got += 1
	var life = Game.find_named(Engine.get_main_loop().current_scene, "VillageLife")
	if life != null:
		life.street_cache["kumo"] = pts
	LazyFx.g("VillageSpots")._parks_done["kumo"] = true
	print("Yeni Kumo noktaları: %d taşındı (%d rollü), %d sokak noktası; eşlenemeyen roller %s" % [moved, _anchor.size(), pts.size(), unmapped])
