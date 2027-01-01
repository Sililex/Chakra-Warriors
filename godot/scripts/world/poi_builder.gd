class_name PoiBuilder
extends RefCounted
## Vahşi doğa noktalarını kurar (WorldStream çağırır). Yerel koordinat: Builder (x doğu, y yukarı, n kuzey), POI merkezinde.
## NPC ve düşmanlar POI'nin bölge düğümüne eklenir: bölge silinince onlar da gider.

const STYLE := {"fire": "wood", "waves": "wood", "rivers": "wood", "grass": "wood", "sound": "wood", "rain": "ame",
	"wind": "suna", "earth": "iwa", "stone": "iwa", "north": "snow", "lightning": "kumo", "frost": "snow", "iron": "snow",
	"water": "kiri", "hotwater": "wood", "waterfall": "wood", "whirlpool": "wood"}


static func build(parent: Node3D, p: Dictionary) -> void:
	var x := float(p["x"])
	var y := float(p["y"])
	var g := Game.terrain_height(x, -y)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(p["id"])
	var node := Node3D.new()
	node.name = p["id"]
	parent.add_child(node)
	var b := Builder.new(node, x, y, g, p["id"])
	b.shift_off_road = true   # POI yapıları yola değerse atlanmasın, yoldan kaydırılsın (han tabelası/karakol binasız kalıyordu)
	b.view_dist = 1800.0
	b.bl = true
	var style: String = STYLE.get(p.get("country", "fire"), "wood")
	# arazi biyomu ülkeden baskın: çölde kerpiç, karda ahşap-karlı, kayalıkta taş
	match Game.biome_at(x, -y):
		3, 13: style = "suna"
		8, 15: style = "snow"
		5, 9, 14: style = "iwa" if style in ["wood", "kumo"] else style
	match p["t"]:
		"hamlet":
			await _hamlet(b, node, p, rng, style)
		"inn":
			_inn(b, node, p, rng, style)
		"camp":
			await _camp(b, node, p, rng)
		"ruin":
			_ruin(b, node, p, rng)
		"shrine":
			_shrine(b, p, rng)
		"onsen":
			_onsen(b, node, p, rng)
		"dock":
			_dock(b, node, p, rng, style)
		"checkpoint":
			_checkpoint(b, node, p, rng, style)
		"tower":
			_tower(b, node, p, rng)
		"monument":
			_monument(b, p, rng)
	if is_instance_valid(b.root):
		b.finish()


## Oyun akarken uzun kurulumu karelere böl (yükleme ekranında beklemez). false: yer bu arada silindi
static func _spread() -> bool:
	return Builder.spread_ok() and not BuildSites.boost


static func _brk(node: Node3D) -> bool:
	if _spread():
		await Engine.get_main_loop().process_frame
	return is_instance_valid(node) and node.is_inside_tree()


# ------------------------------------------------------------------ yardımcılar
static func _villager(node: Node3D, b: Builder, role: String, lp: Vector3, pts: Array) -> void:
	var vg = Villager.new()
	vg.role = role
	var wpts: Array = []
	for q in pts:
		var wp = b.w(q)
		wp.y = Game.terrain_height(wp.x, wp.z)
		wpts.append(wp)
	vg.points = wpts
	var wp0 = b.w(lp)
	wp0.y = Game.terrain_height(wp0.x, wp0.z) + 0.1
	# kişiler yapıyla aynı karede kurulmaz (mezra 3-5 köylüyle tek karede 150 ms takıyordu): yüzü / saçı arka planda
	# hazırlanır, her biri ayrı karede sahneye girer
	vg.plan_look()
	await CharacterModel.ready_turn(node, vg.look)
	var pm = await CharacterModel.staged_model(node, vg.look)   # model aşama aşama, sahne dışında kurulur
	if not is_instance_valid(node) or not node.is_inside_tree():
		if is_instance_valid(pm):
			pm.queue_free()
		vg.free()
		return
	if pm != null:
		vg.model = pm
	node.add_child(vg)
	vg.global_position = wp0
	vg.home = wp0
	vg.goal = wp0


static func _enemy(node: Node3D, b: Builder, kind: String, i: int, lp: Vector3) -> void:
	var e = Enemy.new()
	e.setup(Enemy.archetype(kind, i))
	var wp = b.w(lp)
	wp.y = Game.terrain_height(wp.x, wp.z) + 0.2
	await CharacterModel.ready_turn(node, e.look if e.look is Dictionary else {})   # köylülerle aynı: ayrı karede, hazır olunca
	var pm = await CharacterModel.staged_model(node, e.look) if e.look is Dictionary else null
	if not is_instance_valid(node) or not node.is_inside_tree():
		if is_instance_valid(pm):
			pm.queue_free()
		e.free()
		return
	if pm != null:
		e.model = pm
	node.add_child(e)
	e.global_position = wp
	e.home = wp


static func _ring_pts(r: float, n: int) -> Array:
	var out = []
	for i in n:
		var a = TAU * i / n
		out.append(Vector3(cos(a) * r, 0, sin(a) * r))
	return out


static func _ground(b: Builder, x: float, n: float) -> float:
	var wp = b.w(Vector3(x, 0, n))
	return Game.terrain_height(wp.x, wp.z) - b.origin.y


static func _fence(b: Builder, cx: float, cn: float, w: float, d: float, rng: RandomNumberGenerator) -> void:
	load("res://scripts/world/rural_bl.gd").cit(b, cx, cn, w, d)


# ------------------------------------------------------------------ mezra: birkaç ev, tarla, çit, kuyu, köylüler
## Mezra ev konumları (Roadside patikaları da aynı noktaları kullanır: ayrı, deterministik tohum)
static func hamlet_spots(p: Dictionary) -> Array:
	if p.has("evler"):   # tasarlanmış karedeki mezra (plan/parsel.py): evleri kareyle kurulur
		return (p["evler"] as Array).map(func(e): return Vector3(float(e[0]), 0, float(e[1])))
	var r2 := RandomNumberGenerator.new()
	r2.seed = hash(String(p["id"]) + "_evler")
	var out: Array = []
	var nh = r2.randi_range(4, 8)
	for i in nh:
		var a = TAU * i / nh + r2.randf_range(-0.3, 0.3)
		var r = r2.randf_range(16, 38)
		out.append(Vector3(cos(a) * r, 0, sin(a) * r))
	return out


static func _hamlet(b: Builder, node: Node3D, p: Dictionary, rng: RandomNumberGenerator, style: String) -> void:
	var spots: Array = hamlet_spots(p)
	if p.has("evler"):
		if spots.is_empty():
			return
		var hp := _ring_pts(8.0, 6)
		for i in rng.randi_range(3, 5):
			_villager(node, b, ["walker", "sitter", "walker", "kid"][i % 4], (spots[i % spots.size()] as Vector3) * 0.5, hp)
		return
	for sp in spots:
		var a = atan2(sp.z, sp.x)
		b.house(sp.x, sp.z, rng.randf_range(7, 11), rng.randf_range(6, 9), rng.randi_range(1, 2),
			rad_to_deg(-a) + 90.0, style, rng)
		if not await _brk(node):
			return
	# mezra süsleri: ambar, odun yığını, saman, çiçek, taş fenerler, bank
	for i in spots.size():
		var sp: Vector3 = spots[i]
		var q = sp * 1.35 + Vector3(sp.z, 0, -sp.x).normalized() * 6.0
		match i % 4:
			0:
				load("res://scripts/world/rural_bl.gd").put(b, "rural:npc_st_supply_stack", q.x, q.z, rng.randf() * 360.0)
			1:
				_cart(b, q.x, q.z, rng.randf() * 360.0)
			2:
				BuildFeatures._build(b, {"t": "lantern", "x": q.x, "y": q.z, "g": _ground(b, q.x, q.z), "yaw": 0.0}, rng)
			3:
				load("res://scripts/world/rural_bl.gd").put(b, "common:bench_red", q.x, q.z, rng.randf() * 360.0)
	# kuyu
	load("res://scripts/world/rural_bl.gd").put(b, "common:well_stone", 0, 0)
	# tarla + çit
	var fx = rng.randf_range(45, 60) * (1 if rng.randf() < 0.5 else -1)
	# tarla bir yolun/sokağın üstüne düşmesin: o taraf doluysa öbür tarafa, ikisi de doluysa tarla yok
	var pc = Vector2(float(p["x"]), float(p["y"]))
	if not Roadside._road_clear(pc + Vector2(fx, 0), 16.0):
		fx = -fx
	if Roadside._road_clear(pc + Vector2(fx, 0), 16.0):
		if not await _brk(node):
			return
		_hamlet_field(b, fx, rng)
		if not await _brk(node):
			return
	# köylüler
	var pts = _ring_pts(30, 6)
	for i in rng.randi_range(3, 5):
		_villager(node, b, ["walker", "walker", "sitter", "kid"][i % 4], spots[i % spots.size()] * 0.6, pts)


static func _hamlet_field(b: Builder, fx: float, rng: RandomNumberGenerator) -> void:
	_fence(b, fx, 0, 26, 20, rng)
	load("res://scripts/world/rural_bl.gd").bahce(b, fx, 0.0, 0.0, 21.0, 15.0)


# ------------------------------------------------------------------ han: büyük iki katlı yapı, tabela, banklar, ahır
static func _inn(b: Builder, node: Node3D, p: Dictionary, rng: RandomNumberGenerator, style: String) -> void:
	var yaw := float(p.get("yaw", 0.0))
	load("res://scripts/world/rural_bl.gd").poi(b, p, p["t"])
	var fo = Builder.rot(0, -8.5, yaw)
	var gy = _ground(b, fo.x, fo.y)
	b.interact(Vector3(fo.x, gy, fo.y), 5, "teahouse", "[F] %s: yemek ye (20 Ryō)" % p["name"])
	var io = Builder.rot(-6, -7, yaw)
	b.interact(Vector3(io.x, gy, io.y), 3.5, "inn_sleep", "[F] %s: odada uyu (30 Ryō, oyun kaydedilir)" % p["name"])
	_villager(node, b, "vendor", Vector3(fo.x, 0, fo.y - 1.5), [])
	for i in 2:
		_villager(node, b, "sitter", Vector3(-4 + i * 8, 0, -10), [])
	_villager(node, b, "walker", Vector3(8, 0, -12), _ring_pts(14, 5))


static func _cart(b: Builder, x: float, n: float, yaw: float) -> void:
	load("res://scripts/world/rural_bl.gd").put(b, "common:crates_barrels", x, n, yaw)


# ------------------------------------------------------------------ haydut kampı: çit, çadırlar, ateş, sandıklar, düşmanlar
static func _camp(b: Builder, node: Node3D, p: Dictionary, rng: RandomNumberGenerator) -> void:
	# kazık çitli kamp: kapı + gözcü kuleleri, bez çadırlar, ateş, ganimet, silah sehpaları (Haritadaki Haydut Kampı ile aynı kurucu)
	load("res://scripts/world/rural_bl.gd").poi(b, p, p["t"])
	if not is_instance_valid(node) or not node.is_inside_tree():
		return
	# uzaklığa göre güç: Konoha'dan uzak kamplar kaçak ninjalarla dolu
	var kv = Game.village("konoha")
	var far = Vector2(float(p["x"]), float(p["y"])).distance_to(Vector2(kv["x"], kv["y"]))
	var kind = "bandit" if far < 14000.0 else "rogue"
	for i in rng.randi_range(3, 6):
		var a = rng.randf() * TAU
		_enemy(node, b, kind if i % 3 else "bandit", i, Vector3(cos(a) * 8, 0, sin(a) * 8))


# ------------------------------------------------------------------ harabe: yıkık taş duvarlar, devrik sütunlar, tapınak kaidesi
static func _ruin(b: Builder, node: Node3D, p: Dictionary, rng: RandomNumberGenerator) -> void:
	load("res://scripts/world/rural_bl.gd").poi(b, p, p["t"])
	if rng.randf() < 0.5:
		for i in 2:
			_enemy(node, b, "rogue", i, Vector3(rng.randf_range(-6, 6), 0, rng.randf_range(-5, 5)))


# ------------------------------------------------------------------ tepe tapınağı: merdiven, ardışık torii, tapınak
static func _shrine(b: Builder, p: Dictionary, rng: RandomNumberGenerator) -> void:
	var yaw := float(p.get("yaw", 0.0))
	var gy = _ground(b, 0, 0)
	load("res://scripts/world/rural_bl.gd").poi(b, p, p["t"])
	var fo = Builder.rot(0, -6.0, yaw)
	for k in 3:
		var to = Builder.rot(0, -13.0 - k * 6.0, yaw)
		BuildFeatures._torii(b, to.x, to.y, _ground(b, to.x, to.y), yaw, 0.9)
	b.interact(Vector3(fo.x, gy, fo.y - 1.5), 4.0, "shrine", "[F] %s: dua et" % p["name"])


# ------------------------------------------------------------------ kaplıca: kayalarla çevrili sıcak havuz + buhar
static func _onsen(b: Builder, node: Node3D, p: Dictionary, rng: RandomNumberGenerator) -> void:
	var gy = _ground(b, 0, 0)
	load("res://scripts/world/rural_bl.gd").poi(b, p, p["t"])
	Steam.add(b.w(Vector3(0, gy + 0.6, 0)))
	b.interact(Vector3(0, gy, -10), 6.0, "onsen", "[F] %s: sıcak suya gir" % p["name"])
	_villager(node, b, "sitter", Vector3(14, 0, -5), [])


# ------------------------------------------------------------------ iskele: denize uzanan ahşap iskele, kayıklar, kulübe
static func _dock(b: Builder, node: Node3D, p: Dictionary, rng: RandomNumberGenerator, style: String) -> void:
	load("res://scripts/world/rural_bl.gd").poi(b, p, p["t"])
	_villager(node, b, "sitter", Vector3(0, 0, -3), [])
	_villager(node, b, "walker", Vector3(3, 0, -10), _ring_pts(10, 4))


# ------------------------------------------------------------------ sınır karakolu: yol üstünde kapı, kule, nöbetçiler
static func _checkpoint(b: Builder, node: Node3D, p: Dictionary, rng: RandomNumberGenerator, style: String) -> void:
	var gy = _ground(b, 0, 0)
	load("res://scripts/world/rural_bl.gd").poi(b, p, p["t"])
	for i in 2:
		_villager(node, b, "patrol", Vector3((-3 + i * 6), 0, -4), [Vector3(-4, 0, -4), Vector3(4, 0, -4), Vector3(0, 0, 6)])
	b.interact(Vector3(0, gy, -3), 4.0, "gate", "[F] Sınır nöbetçisiyle konuş")


static func _tower(b: Builder, node: Node3D, p: Dictionary, rng: RandomNumberGenerator) -> void:
	load("res://scripts/world/rural_bl.gd").poi(b, p, p["t"])
	_villager(node, b, "patrol", Vector3(4, 0, 2), _ring_pts(10, 4))


# ------------------------------------------------------------------ anıt: uzaktan görünen dev yapı (dev ağaç, taş muhafız, kızıl pagoda, büyük torii)
static func _monument(b: Builder, p: Dictionary, rng: RandomNumberGenerator) -> void:
	if not load("res://scripts/world/rural_bl.gd").poi(b, p, "monument"):   # büyük torii (hazır model)
		BuildFeatures._torii(b, 0, 0, _ground(b, 0, 0), float(p.get("yaw", 0.0)), 6.0)
