class_name ContractRealms
extends RefCounted
## Gizli sözleşme diyarları (dünyanın uzak köşelerinde): sözleşme imzalama + sennin eğitimi.
## Gamayama: dev mantarlar, kurbağa yağı şelalesi, taşa dönmüş öğrenci heykelleri.
## Hebiana: kaya kemer girişi, dev yılan iskeletleri, karanlık havuz.  Namekumori: yosunlu dev ağaçlar, sis, kabuklar.
## Ayrıca büyük köylerde Sözleşme Ustası (dağsız sözleşmeler).

static var _pos := {}


## Hedef koordinatın çevresinde karada, köylerden uzak bir nokta (deterministik)
static func realm_pos(id: String) -> Vector3:
	if _pos.has(id):
		return _pos[id]
	if id == "kurbağa":   # 2026-12-21: Myōboku elle yapılan yer (plan/parseller/p08_myoboku.py): arena ortası
		_pos[id] = Vector3(6300.0, Game.terrain_height(6300.0, 5300.0), 5300.0)
		return _pos[id]
	if id == "yılan":   # 2026-12-21: Ryūchidō elle yapılan yer (plan/parseller/p12_ryuchi.py): kireçtaşı çukurdaki tuğla cephenin arkasındaki mağara salonu
		_pos[id] = Vector3(-5500.0, Game.terrain_height(-5500.0, -2094.0), -2094.0)
		return _pos[id]
	var d: Dictionary = Contracts.DEFS.get(id, {})
	if d.is_empty() or d["realm"] == "":
		return Vector3.ZERO
	var target: Vector2 = d["realm_target"]
	var best = Vector3.ZERO
	var best_s = -1e9
	for ring in 12:
		for k in 16:
			var a = k * TAU / 16.0 + ring * 0.37
			var m = target + Vector2(cos(a), sin(a)) * ring * 600.0
			var wp = Game.from_map(m)
			var h = Game.terrain_height(wp.x, wp.z)
			if h < 4.0:
				continue
			var near_v = false
			for v in Game.world_info["villages"]:
				if Vector2(float(v["x"]), float(v["y"])).distance_to(m) < float(v.get("r", 300)) + 1500.0:
					near_v = true
					break
			if near_v:
				continue
			# düzlük puanı
			var flat = 0.0
			for o in [Vector2(30, 0), Vector2(-30, 0), Vector2(0, 30), Vector2(0, -30)]:
				flat -= absf(Game.terrain_height(wp.x + o.x, wp.z + o.y) - h)
			var s = flat - ring * 8.0
			if s > best_s:
				best_s = s
				best = Vector3(wp.x, h, wp.z)
		if best_s > -20.0:
			break
	_pos[id] = best
	return best


static func build_all(parent: Node3D) -> void:
	for id in ["kurbağa", "yılan", "sümüklü"]:
		var c = realm_pos(id)
		if c == Vector3.ZERO:
			continue
		var root = Node3D.new()
		root.name = "Realm_" + id
		parent.add_child(root)
		root.global_position = c
		match id:
			"kurbağa":
				_toad_mountain(root, c)
			"yılan":
				_snake_cave(root, c)
			"sümüklü":
				_slug_forest(root, c)
		_uzakta_kapali(root)
		var ep: Vector3 = c + (Vector3(0, _h(c, 0, -140) + 1.0, -140.0) if id == "kurbağa" else Vector3(0, 1.0, -6.0))
		Interact.add({"pos": ep, "radius": 5.0, "kind": "contract_realm", "contract": id,
			"label": "Konuş: %s" % Contracts.DEFS[id]["elder"]})
	_keepers(parent)


## Diyar yalnız yakınındayken çizilir: kilometrelerce öteden (Konoha sokağından bile) her karede çiziliyordu
static func _uzakta_kapali(root: Node3D) -> void:
	for g in root.find_children("*", "GeometryInstance3D", true, false):
		var gi := g as GeometryInstance3D
		if gi.visibility_range_end <= 0.0:
			gi.visibility_range_end = clampf(gi.get_aabb().size.length() * 25.0, 500.0, 2500.0)


static func _mesh(root: Node3D, b: MB, at := Vector3.ZERO) -> MeshInstance3D:
	var mi = MeshInstance3D.new()
	mi.mesh = b.build(Props.toon())
	mi.position = at
	root.add_child(mi)
	return mi


static func _solid(root: Node3D, shape: Shape3D, at: Vector3) -> void:
	var sb = StaticBody3D.new()
	sb.collision_layer = 1
	var cs = CollisionShape3D.new()
	cs.shape = shape
	sb.add_child(cs)
	sb.position = at
	root.add_child(sb)


static func _h(c: Vector3, lx: float, lz: float) -> float:
	return Game.terrain_height(c.x + lx, c.z + lz) - c.y


static func _elder(root: Node3D, model: String, h: float, length: float, at: Vector3, name: String, tint = null) -> void:
	var parts = SummonModels.build(model, h, length)
	var n: Node3D = parts["root"]
	n.position = at
	n.rotation.y = PI
	root.add_child(n)
	if tint != null:
		var m = StandardMaterial3D.new()
		m.albedo_color = tint
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			mi.material_override = m
	var l = Label3D.new()
	l.text = name
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.font_size = 48
	l.pixel_size = 0.01
	l.outline_size = 10
	l.position = at + Vector3(0, h + 1.2, 0)
	root.add_child(l)


## Blender doğa modeli (çarpışmasıyla): lx / lz diyar merkezine göre
static func _bl(root: Node3D, c: Vector3, nm: String, lx: float, lz: float, yaw := 0.0, s := 1.0, sink := 0.4) -> void:
	var P = load("res://scripts/world/parsel.gd")
	var VB = load("res://scripts/world/villages_bl.gd")
	var ky: String = P.yol_bul(nm)
	if ky == "":
		return
	VB._prep(ky)
	var xf := Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * s), Vector3(c.x + lx, c.y + _h(c, lx, lz) - sink, c.z + lz))
	var ms: Array = P._agac_mesh(nm) if P._bas(nm, P.AGAC) else []
	var n: Node3D
	if ms.is_empty():
		n = VB._inst(ky)
	else:
		n = MeshInstance3D.new()
		(n as MeshInstance3D).mesh = ms[0]
	root.add_child(n)
	n.global_transform = xf
	VB._collide(root, ky, xf)


static func _stone(col: Color) -> StandardMaterial3D:
	var m = StandardMaterial3D.new()
	m.albedo_color = col
	m.roughness = 0.95
	return m


# ------------------------------------------------------------------ Gamayama: Kurbağa Dağı
static func _toad_mountain(root: Node3D, c: Vector3) -> void:
	# 2026-12-21: Myōboku'nun kendisi (karst kayalar, testi evleri, dev yapraklar, heykel arenası, Kutsal Yağ Çeşmesi) haritada,
	# Blender modelleriyle elle yerleştirilmiş parsel (plan/parseller/p08_myoboku.py). Burada yalnız bilge: çeşme avlusunun ağzında.
	_elder(root, "toad_small", 1.2, 0.0, Vector3(0, _h(c, 0, -140) + 0.2, -140.0), Contracts.DEFS["kurbağa"]["elder"])


# ------------------------------------------------------------------ Hebiana: Yılan Mağarası
static func _snake_cave(root: Node3D, c: Vector3) -> void:
	# mağara, cephe, çukur ve bitkiler haritada (Blender ry_cephe + p12_ryuchi); burada yalnız ak yılan bilgesi
	_elder(root, "snake_giant", 0.9, 5.0, Vector3(0, _h(c, 0, -11) + 0.6, -11.0), Contracts.DEFS["yılan"]["elder"], Color(0.95, 0.95, 0.92))


# ------------------------------------------------------------------ Namekumori: Sisli Sümüklüböcek Ormanı
static func _slug_forest(root: Node3D, c: Vector3) -> void:
	var rng = RandomNumberGenerator.new()
	rng.seed = 3303
	var b = MB.new()
	b.dok = true
	for i in 14:   # dev orman ağaçları (Blender)
		var a = i * TAU / 14.0 + rng.randf_range(-0.15, 0.15)
		var r = rng.randf_range(34.0, 88.0)
		_bl(root, c, ["flora_giant_forest_a", "tree_deathforest_giant_a", "flora_giant_forest_c", "flora_giant_forest_b"][i % 4], cos(a) * r, sin(a) * r, rng.randf() * TAU, rng.randf_range(0.8, 1.15), 0.8)
	for i in 9:
		var a = rng.randf() * TAU
		_bl(root, c, ["log_fallen_giant", "gc_moss_mound_a", "gc_fern_a", "mushroom_giant_a", "gc_moss_mound_b"][i % 5], cos(a) * rng.randf_range(18.0, 46.0), sin(a) * rng.randf_range(18.0, 46.0), rng.randf() * TAU, 0.7 if i % 5 in [0, 3] else 2.2, 0.2)
	# dev sümüklüböcek kabukları ve parlayan mantarlar
	for i in 6:
		var a = rng.randf() * TAU
		var lx = cos(a) * rng.randf_range(15.0, 40.0)
		var lz = sin(a) * rng.randf_range(15.0, 40.0)
		b.add("hemi", Vector3(lx, _h(c, lx, lz), lz), Vector3(8.0, 5.0, 10.0), Color(0.88, 0.9, 0.95), Vector3.ZERO, 12)
	for i in 30:
		var lx = rng.randf_range(-40, 40)
		var lz = rng.randf_range(-40, 40)
		b.add("sphere", Vector3(lx, _h(c, lx, lz) + 0.4, lz), Vector3(0.8, 0.5, 0.8), Color(0.55, 0.95, 0.85), Vector3.ZERO, 6)
	b.add("cyl", Vector3(0, _h(c, 0, -6) + 0.3, -6.0), Vector3(8.0, 0.6, 8.0), Color(0.45, 0.55, 0.45), Vector3.ZERO, 12)
	_mesh(root, b)
	for k in 5:
		Steam.add(c + Vector3(rng.randf_range(-30, 30), 1.0, rng.randf_range(-30, 30)))
	_elder(root, "slug_frag", 1.6, 0.0, Vector3(0, _h(c, 0, -11) + 0.2, -11.0), Contracts.DEFS["sümüklü"]["elder"])


# ------------------------------------------------------------------ köy sözleşme ustaları
static func _keepers(parent: Node3D) -> void:
	# her köyde Sözleşme Ustası salonu (içine girilir): sözleşmesi olan köyde usta imzalatır, olmayanda nerede olduğunu söyler
	for v in Game.world_info.get("villages", []):
		var vid = String(v["id"])
		var a = deg_to_rad(205.0)
		var r = float(v.get("r", 300)) * 0.33
		var m = Vector2(float(v["x"]) + cos(a) * r, float(v["y"]) + sin(a) * r)
		if vid == "tani":   # dar vadi: 205°'de kanyon duvarının içine / sekiye düşüyordu (2026-12-05 "Tani sözleşme ustasına gidiş yok") → vadi tabanı, batı yaka
			m = Vector2(float(v["x"]) - 46.0, float(v["y"]) - 190.0)
		var wp = Game.from_map(m)
		wp.y = Game.terrain_height(wp.x, wp.z)
		# salonun binası köyün planındaki kendi parselinde (plan/blender/kuchi, 2026-12-30; eskiden kodla kurulan kutu sokağa düşüyordu):
		# köy kurulunca kapı oraya oturur (suna_bl _kapilar, konoha_bl_link, kumo_bl)
		Interact.add({"pos": wp + Vector3(0, 0.2, -5.2), "radius": 3.0, "kind": "enter", "room": "contract_hall", "vid": vid, "village": vid,
			"label": "[F] Gir: Sözleşme Ustası (kuchiyose sözleşmeleri)"})
	load("res://scripts/world/konoha_bl_link.gd").sozlesme_kapi()



