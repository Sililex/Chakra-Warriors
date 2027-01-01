class_name Roadside
extends RefCounted
## Yol kenarı ve kırsal dolgu (WorldStream bölge kurarken çağırır).
## init(): yolların tamamı bir kez yürünür -> ~400 m'de bir yol kenarı noktası (tapınak, kamp ateşi, tezgâh, harabe kule,
## heykel, savaş alanı, dev ağaç, kaya oluşumu, mağara, kuyu-bank, saman, tabela), ~1.4 km'de bir çiftlik evi,
## 1 km'de bir mil taşı, nehir geçişlerinde köprü. Evlere / POI'lere giden toprak patikalar Game.roads'a "path" olarak eklenir
## (yol dokusu bunları da çizer, çimen çıkmaz). build_region(): o 1 km'lik bölgedeki noktaları + yol boyu süsleri kurar.

const REGION := 1024.0
const SLOT_STEP := 410.0
const FARM_STEP := 1400.0
const MILE := 1000.0
const ROADSIDE_KINDS := ["shrine", "campfire", "stall", "ruin_tower", "statue", "battlefield", "giant_tree", "rocks", "cave",
	"rest", "haystack", "jizo_row", "teahouse", "well", "torii"]

static var slots_by_region := {}   # Vector2i -> [slot]
static var _bridges: Array = []
## Bitki örtüsü dışlama: 64 m hücre -> [[x, y(harita), r]] (yapıların içine ağaç bitmesin; iş parçacığından salt okunur)
static var clear_grid := {}
const CLEAR_CELL := 64.0


static func _bridge_near(p: Vector2, r: float) -> bool:
	for q in _bridges:
		if q.distance_to(p) < r:
			return true
	return false


## Sonun Vadisi kanyonunda köprü yok (kanon: ninjalar suyun üstünde yürür; yol kıyıda biter)
static var _valley_rect := Rect2()
static func _in_valley(p: Vector2) -> bool:
	if _valley_rect.size == Vector2.ZERO:
		_valley_rect = Rect2(0, 0, 0.001, 0.001)
		for l in Game.world_info.get("landmarks", []):
			if l["id"] == "valley_end":
				var sp: Dictionary = l.get("spec", {})
				var hw = float(sp.get("half", 95.0)) + 80.0
				_valley_rect = Rect2(float(l["x"]) - hw, float(l["y"]) - float(l["r"]) * 1.25, hw * 2.0, float(l["r"]) * 1.25 + float(sp.get("fall_dy", 520.0)) + 500.0)
	return _valley_rect.has_point(p)


static func _add_clear(x: float, y: float, r: float) -> void:
	for cx in range(floori((x - r) / CLEAR_CELL), floori((x + r) / CLEAR_CELL) + 1):
		for cy in range(floori((y - r) / CLEAR_CELL), floori((y + r) / CLEAR_CELL) + 1):
			var k := Vector2i(cx, cy)
			if not clear_grid.has(k):
				clear_grid[k] = []
			clear_grid[k].append([x, y, r])


## Bu noktada bitki çıkabilir mi (harita koordinatı)
static func is_clear(x: float, y: float, pad := 0.0, scale := 1.0) -> bool:
	var lst = clear_grid.get(Vector2i(floori(x / CLEAR_CELL), floori(y / CLEAR_CELL)))
	if lst == null:
		return true
	for c in lst:
		var dx: float = x - c[0]
		var dy: float = y - c[1]
		var r: float = c[2] * scale + pad
		if dx * dx + dy * dy < r * r:
			return false
	return true
static var _inited := false


static func _key(x: float, y: float) -> Vector2i:
	return Vector2i(floori(x / REGION), floori(y / REGION))


const CLEAR_R := {"farm": 62.0, "teahouse": 16.0, "stall": 12.0, "campfire": 10.0, "giant_tree": 16.0, "battlefield": 18.0,
	"ruin_tower": 12.0, "cave": 14.0, "rocks": 10.0, "statue": 9.0, "rest": 11.0, "haystack": 11.0, "shrine": 10.0, "torii": 9.0,
	"jizo_row": 7.0, "well": 8.0, "bridge": 0.0, "milestone": 0.0, "deck": 0.0}
static func _add_slot(s: Dictionary) -> void:
	if not s["t"] in ["bridge", "deck"] and Game.terrain_height(float(s["x"]), -float(s["y"])) < 0.5:
		return   # su altında / kıyı çizgisinde yol kenarı yapısı yok
	if Game._man_icinde(float(s["x"]), -float(s["y"])) or load("res://scripts/world/parsel.gd").icinde(float(s["x"]), -float(s["y"])):
		return   # tasarlanmış bölgenin yol kenarı kendi planında
	var cr: float = CLEAR_R.get(s["t"], 10.0)
	if cr > 0.0:
		_add_clear(s["x"], s["y"], cr)
	var k := _key(s["x"], s["y"])
	if not slots_by_region.has(k):
		slots_by_region[k] = []
	slots_by_region[k].append(s)


static var _road_regions := {}
static func has_region(k: Vector2i) -> bool:
	if not _road_regions.has(k):
		_road_regions[k] = slots_by_region.has(k) or not Game.road_segments_near(Vector2((k.x + 0.5) * REGION, (k.y + 0.5) * REGION), REGION * 0.75).is_empty()
	return _road_regions[k]


## Köy içi mi (yol kenarı süsü köylerin içine girmesin; köye yakınsa fenerli yol)
static func _village_near(x: float, y: float) -> float:
	var best := 1e9
	for v in Game.world_info["villages"]:
		best = minf(best, Vector2(x - float(v["x"]), y - float(v["y"])).length() - float(v["r"]))
	return best


static func _near_poi(x: float, y: float, r: float) -> bool:
	for p in Game.pois:
		if absf(float(p["x"]) - x) < r and absf(float(p["y"]) - y) < r:
			return true
	return false


## Yol ağına patika ekle (Game.roads + ızgara): yol dokusu çizer, yol_at bulur, bitki üretimi kaçınır
static func add_path(pts: PackedVector2Array) -> void:
	if pts.size() < 2:
		return
	var ri: int = Game.roads.size()
	Game.roads.append({"a": "", "b": "", "kind": "path", "pts": pts})
	for si in range(pts.size() - 1):
		var a2 := pts[si]
		var b2 := pts[si + 1]
		var lo := Vector2(minf(a2.x, b2.x), minf(a2.y, b2.y)) - Vector2.ONE * 20.0
		var hi := Vector2(maxf(a2.x, b2.x), maxf(a2.y, b2.y)) + Vector2.ONE * 20.0
		for cx in range(floori(lo.x / Game.ROAD_CELL), floori(hi.x / Game.ROAD_CELL) + 1):
			for cy in range(floori(lo.y / Game.ROAD_CELL), floori(hi.y / Game.ROAD_CELL) + 1):
				var k := Vector2i(cx, cy)
				if not Game._road_grid.has(k):
					Game._road_grid[k] = []
				Game._road_grid[k].append([ri, si])


## Hafif kıvrımlı patika: a -> b arası 3 ara nokta
static func _wiggle_path(a: Vector2, b: Vector2, seed_v: int) -> PackedVector2Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_v
	var out := PackedVector2Array([a])
	var d := b - a
	var side := Vector2(-d.y, d.x).normalized()
	for i in range(1, 4):
		var t := i / 4.0
		out.append(a + d * t + side * rng.randf_range(-1.0, 1.0) * minf(d.length() * 0.06, 12.0))
	out.append(b)
	return out


## r metre içinde hiçbir yol (ana yol, sokak, patika) yok mu
static func _road_clear(m: Vector2, r: float) -> bool:
	for e in Game.road_segments_near(m, r):
		var pts: PackedVector2Array = Game.roads[e.x]["pts"]
		if Geometry2D.get_closest_point_to_segment(m, pts[e.y], pts[e.y + 1]).distance_to(m) < r + 3.0:
			return false
	return true


## Bir noktaya en yakın ana yol noktası
static func _nearest_road_point(m: Vector2, max_d: float) -> Vector2:
	var best := Vector2.INF
	var bd := max_d
	for e in Game.road_segments_near(m, max_d):
		var rl: Dictionary = Game.roads[e.x]
		if rl["kind"] == "path":
			continue
		var pts: PackedVector2Array = rl["pts"]
		var q := Geometry2D.get_closest_point_to_segment(m, pts[e.y], pts[e.y + 1])
		var d := q.distance_to(m)
		if d < bd:
			bd = d
			best = q
	return best


static func init() -> void:
	if _inited:
		return
	_inited = true
	var road_count := Game.roads.size()
	for ri in road_count:
		var rl: Dictionary = Game.roads[ri]
		if rl["kind"] != "road":
			continue
		var pts: PackedVector2Array = rl["pts"]
		_sea_bridges(pts)
		var cum := 0.0
		var next_slot := SLOT_STEP * 0.5 + float(hash(ri) % 200)
		var next_farm := FARM_STEP * 0.6 + float(hash(ri * 7) % 500)
		var next_mile := MILE
		for si in range(pts.size() - 1):
			var a := pts[si]
			var b := pts[si + 1]
			var L := a.distance_to(b)
			if L < 0.01:
				continue
			var dir := (b - a) / L
			var side := Vector2(-dir.y, dir.x)
			var yaw := rad_to_deg(atan2(dir.x, dir.y))
			# nehir geçişi -> köprü
			for rv in Game.rivers:
				for k in range(rv.size() - 1):
					var c1 := Vector2(rv[k][0], rv[k][1])
					var c2 := Vector2(rv[k + 1][0], rv[k + 1][1])
					var hit = Geometry2D.segment_intersects_segment(a, b, c1, c2)
					if hit != null and Game.terrain_height(hit.x, -hit.y) < 0.8 and not _bridge_near(hit, 80.0) and not _in_valley(hit):
						_bridges.append(hit)
						_add_slot({"t": "bridge", "x": hit.x, "y": hit.y, "yaw": yaw, "dx": dir.x, "dy": dir.y, "seed": hash(Vector2i(hit))})
			var t := 0.0
			while t < L:
				var here := cum + t
				var p := a + dir * t
				var vnear := _village_near(p.x, p.y)
				if here >= next_mile:
					next_mile += MILE
					if vnear > 60.0:
						var sd := 1.0 if (hash(int(here)) % 2) == 0 else -1.0
						var q := p + side * 7.5 * sd
						_add_slot({"t": "milestone", "x": q.x, "y": q.y, "yaw": yaw, "seed": int(here)})
				if here >= next_slot:
					var h := hash(Vector3i(ri, si, int(here)))
					next_slot += SLOT_STEP + float(h % 160) - 60.0
					if vnear > 120.0 and not _near_poi(p.x, p.y, 140.0):
						var sd := 1.0 if (h >> 3) % 2 == 0 else -1.0
						var q := p + side * (15.0 + float((h >> 5) % 8)) * sd
						var kind: String = ROADSIDE_KINDS[(h >> 8) % ROADSIDE_KINDS.size()]
						if _road_clear(q, float(CLEAR_R.get(kind, 10.0)) * 0.8):   # başka bir yol/sokak üstüne kurulmasın
							_add_slot({"t": kind, "x": q.x, "y": q.y, "yaw": yaw + (90.0 * sd), "seed": h})
				if here >= next_farm:
					var h2 := hash(Vector3i(ri, si, int(here) * 3))
					next_farm += FARM_STEP + float(h2 % 600) - 200.0
					if vnear > 250.0 and not _near_poi(p.x, p.y, 260.0):
						var sd2 := 1.0 if (h2 >> 2) % 2 == 0 else -1.0
						var fq := p + side * (55.0 + float((h2 >> 4) % 30)) * sd2
						var b_bio := Game.biome_at(fq.x, -fq.y)
						var fyaw := rad_to_deg(atan2(-side.x * sd2, -side.y * sd2))
						var gq := fq + Builder.rot(0.0, 22.0, fyaw)
						var gq2 := gq + Builder.rot(24.0, 0.0, fyaw)
						# çiftlik evi, bahçe/tarla ve ikinci tarla başka bir yolun üstüne düşmesin (yolun ortasında tarla olayı)
						if not b_bio in [0, 1, 8, 9, 11, 12, 13, 14, 15] and _road_clear(fq, 22.0) and _road_clear(gq, 18.0) and _road_clear(gq2, 16.0):
							_add_slot({"t": "farm", "x": fq.x, "y": fq.y, "yaw": rad_to_deg(atan2(-side.x * sd2, -side.y * sd2)), "seed": h2})
							add_path(_wiggle_path(p, fq, h2))
				t += 20.0
			cum += L
	# mevcut POI'ler: ağaç dışlama + en yakın yola patika; mezralarda evlere dallanan patikalar
	for p in Game.pois:
		_add_clear(float(p["x"]), float(p["y"]), {"hamlet": 75.0, "inn": 34.0, "camp": 30.0, "ruin": 26.0, "shrine": 18.0, "onsen": 24.0,
			"dock": 22.0, "checkpoint": 30.0, "tower": 14.0, "monument": 30.0}.get(p["t"], 20.0))
		if p["t"] in ["monument"]:
			continue
		var m := Vector2(float(p["x"]), float(p["y"]))
		var q := _nearest_road_point(m, 900.0)
		if q != Vector2.INF and q.distance_to(m) > 12.0:
			add_path(_wiggle_path(q, m, hash(p["id"])))
		if p["t"] == "hamlet":
			for s in LazyFx.g("PoiBuilder").hamlet_spots(p):
				add_path(PackedVector2Array([m, m + Vector2(s.x, s.z) * 0.82]))


# ------------------------------------------------------------------ bölge kurulumu
## Bölge kurulumunu küçük adımlara böler (ana iş parçacığında, karede bütçeyle çalıştırılır).
## Dönen iş: {steps: [Callable], i: 0, holder: {npcs, inter}}
static func make_job(node: Node3D, k: Vector2i) -> Dictionary:
	var holder := {"npcs": [], "inter": []}
	var b := Builder.new(node, 0.0, 0.0, 0.0, "YolKenari")
	b.defer_interact = holder["inter"]
	b.view_dist = 1400.0
	b.bl = true
	var steps: Array = []
	for s in slots_by_region.get(k, []):
		var parts := 3 if s["t"] == "farm" else 1
		for part in parts:
			steps.append(func():
				var rng := RandomNumberGenerator.new()
				rng.seed = int(s["seed"])
				_npc_out = holder["npcs"]
				_farm_part = part if parts > 1 else -1
				_slot(b, node, s, rng)
				_farm_part = -1
				_npc_out = null)
	var x0 := k.x * REGION
	var y0 := k.y * REGION
	for e in Game.road_segments_near(Vector2(x0 + REGION * 0.5, y0 + REGION * 0.5), REGION * 0.75):
		var rl: Dictionary = Game.roads[e.x]
		if rl["kind"] != "road":
			continue
		var pts: PackedVector2Array = rl["pts"]
		var L := pts[e.y].distance_to(pts[e.y + 1])
		var c0 := 0.0
		while c0 < L:   # uzun parçaları 120 m'lik adımlara böl
			var a0 := c0
			steps.append(func(): _along_segment(b, k, e, a0, a0 + 120.0))
			c0 += 120.0
	steps.append(func(): _wild(b, k))
	steps.append(func(): b.finish())
	return {"steps": steps, "i": 0, "holder": holder}


static func _g(x: float, n: float) -> float:
	return Game.terrain_height(x, -n)


## Dik yamaç mı (r yarıçapında en büyük eğim > lim): uçurum yüzüne ağaç / fener / dinlenme yeri kurulmasın (2026-11-27,
## Hokage Kayası yüzünde yol kenarı ağaçları ve uçurum kenarından taşan dinlenme yeri)
static func _steep(x: float, n: float, r := 4.0, lim := 0.55) -> bool:
	var h := _g(x, n)
	for o in [Vector2(r, 0), Vector2(-r, 0), Vector2(0, r), Vector2(0, -r), Vector2(r, r) * 0.7, Vector2(-r, r) * 0.7, Vector2(r, -r) * 0.7, Vector2(-r, -r) * 0.7]:
		if absf(_g(x + o.x, n + o.y) - h) / r > lim:
			return true
	return false


## Yol boyu süs: köy yakınında fenerler ve ağaç sıraları, kırda ağaç/çalı kümeleri, ara sıra çit ve taş
static func _along_segment(b: Builder, k: Vector2i, e: Vector2i, t_from := 0.0, t_to := 1e9) -> void:
	var x0 := k.x * REGION
	var y0 := k.y * REGION
	if true:
		var rl: Dictionary = Game.roads[e.x]
		if rl["kind"] != "road":
			return
		var pts: PackedVector2Array = rl["pts"]
		var a := pts[e.y]
		var bb := pts[e.y + 1]
		var L := a.distance_to(bb)
		if L < 1.0:
			return
		var dir := (bb - a) / L
		var side := Vector2(-dir.y, dir.x)
		var t := fmod(float(hash(e) % 23), 23.0)
		while t < t_from:
			t += 23.0
		while t < minf(L, t_to):
			var p := a + dir * t
			t += 23.0
			if p.x < x0 or p.x >= x0 + REGION or p.y < y0 or p.y >= y0 + REGION:
				continue
			var h := hash(Vector2i(int(p.x), int(p.y)))
			if not is_clear(p.x, p.y, 10.0) or _steep(p.x, p.y, 9.0):
				continue
			var vnear := _village_near(p.x, p.y)
			if vnear < 0.0:
				continue
			var bio := Game.biome_at(p.x, -p.y)
			if vnear < 700.0:
				# köye giden yol: ara sıra taş fener; ağaçlar sıra değil seyrek ve düzensiz (2026-11-27, kullanıcı: "ağaçlar random
				# dağılmamış, eskiden yol olduğu belli": iki yanda her 23 m'de karşılıklı ağaç dizisi vardı)
				for sd in [-1.0, 1.0]:
					var rng := RandomNumberGenerator.new()
					rng.seed = h + int(sd) * 7919
					if (h % 4) == 0 and sd > 0.0:
						var ql: Vector2 = p + side * 9.0 * sd
						if not _golde(ql):
							_stone_lantern(b, ql.x, ql.y)
					elif bio in [2, 6, 7, 4] and rng.randf() < 0.3:
						var q: Vector2 = p + side * rng.randf_range(11.0, 26.0) * sd + dir * rng.randf_range(-9.0, 9.0)
						if not _golde(q):   # gölün ortasından geçen set yolunun iki yanında suyun içinden ağaç çıkıyordu (Ame, 2026-12-24)
							b.tree(q.x, q.y, rng.randf_range(0.75, 1.2), rng, _g(q.x, q.y))
				continue
			if (h % 5) == 0 and bio in [2, 4, 6, 7, 10]:
				var sd2 := 1.0 if (h >> 4) % 2 == 0 else -1.0
				var q2 := p + side * (11.0 + float((h >> 6) % 6)) * sd2
				var rng2 := RandomNumberGenerator.new()
				rng2.seed = h
				if not _golde(q2):
					b.tree(q2.x, q2.y, rng2.randf_range(0.7, 1.2), rng2, _g(q2.x, q2.y))
			elif (h % 7) == 1:
				var sd3 := 1.0 if (h >> 5) % 2 == 0 else -1.0
				var q3 := p + side * 9.0 * sd3
				_rock(b, q3.x, q3.y, 0.5 + float(h % 10) * 0.08, bio)
			elif (h % 11) == 2 and bio in [6, 7, 2]:
				# kısa çit parçası
				var sd4 := 1.0 if (h >> 2) % 2 == 0 else -1.0
				var q4 := p + side * 8.0 * sd4
				var yaw := rad_to_deg(atan2(dir.x, dir.y))
				load("res://scripts/world/rural_bl.gd").put(b, "konoha:konoha_bamboo_fence", q4.x, q4.y, yaw + 90.0)


## Yoldan uzakta: bölge başına 1-3 küçük vahşi nokta (kaya oluşumu, terk edilmiş kulübe, kamp izi, dev kütük, tapınak kalıntısı)
static func _wild(b: Builder, k: Vector2i) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(Vector3i(k.x, k.y, 911))
	for i in rng.randi_range(1, 3):
		var x := (k.x + rng.randf()) * REGION
		var y := (k.y + rng.randf()) * REGION
		if _village_near(x, y) < 150.0 or Game.road_dist(x, -y) < 40.0 or Game.wet_at(x, -y) > 0.3:
			continue
		var g := _g(x, y)
		if g < 1.0:
			continue
		var bio := Game.biome_at(x, -y)
		if not _steep(x, y, 8.0, 0.3):
			load("res://scripts/world/rural_bl.gd").yaban(b, rng.randi() % 5, x, y, rng)


# ------------------------------------------------------------------ yol kenarı noktaları
static func _slot(b: Builder, node: Node3D, s: Dictionary, rng: RandomNumberGenerator) -> void:
	var x: float = s["x"]
	var n: float = s["y"]
	var yaw: float = s.get("yaw", 0.0)
	var g := _g(x, n)
	if s["t"] != "bridge" and s["t"] != "deck" and g < 0.6:
		return
	if not s["t"] in ["bridge", "deck", "farm"] and _steep(x, n, float(CLEAR_R.get(s["t"], 10.0)) * 0.8, 0.35):
		return   # dinlenme yeri / tapınak / kamp dik yamaca ya da uçurum kenarına taşmasın
	var f := {"x": x, "y": n, "g": g, "yaw": yaw}
	if load("res://scripts/world/rural_bl.gd").slot(b, node, s["t"], x, n, yaw, rng):
		return
	match s["t"]:
		"bridge":
			_bridge(b, s)
		"deck":
			_deck(b, s)
		"torii":
			LazyFx.g("BuildFeatures")._torii(b, x, n, g, yaw, 0.7)
			_stone_lantern(b, x + 3.0, n - 2.0)
			_stone_lantern(b, x - 3.0, n - 2.0)
		"farm":
			_farm(b, node, s, rng)


static var _farm_part := -1   # -1 hepsi; 0 evler, 1 süsler, 2 bahçe/tarla
static var _npc_out = null   # iş parçacığı kurulumunda NPC istekleri buraya toplanır
static func _villager(node: Node3D, b: Builder, role: String, p: Vector3) -> void:
	var wp := b.w(p)
	wp.y = Game.terrain_height(wp.x, wp.z) + 0.1
	if _npc_out != null:
		_npc_out.append([role, wp])


## Kurulum bittikten sonra ana iş parçacığında: NPC'leri karelere yayarak ekle
static func spawn_npcs_deferred(node: Node3D, reqs: Array) -> void:
	var i := 0
	for r in reqs:
		i += 1
		node.get_tree().create_timer(0.15 * i).timeout.connect(Combat.if_alive([node], func():
			if not is_instance_valid(node):
				return
			var vg = Villager.new()
			vg.role = r[0]
			node.add_child(vg)
			vg.global_position = r[1]
			vg.home = r[1]
			vg.goal = r[1]))


# ------------------------------------------------------------------ çiftlik evi: ev, ambar, sebze bahçesi, pirinç tarlası, çit, kuyu, çamaşır ipi, odun yığını
static func _farm(b: Builder, node: Node3D, s: Dictionary, rng: RandomNumberGenerator) -> void:
	var x: float = s["x"]
	var n: float = s["y"]
	var yaw: float = s["yaw"]
	var style := "wood"
	var bio := Game.biome_at(x, -n)
	if bio == 3 or bio == 13:
		style = "suna"
	elif bio == 8 or bio == 15:
		style = "snow"
	elif bio == 5 or bio == 9 or bio == 14:
		style = "iwa"
	var hw := rng.randf_range(8, 11)
	var hd := rng.randf_range(7, 9)
	var hf := rng.randi_range(1, 2)
	if _farm_part in [-1, 0]:
		b.house(x, n, hw, hd, hf, yaw, style, rng)
		var so := Builder.rot(11.0, 3.0, yaw)
		b.house(x + so.x, n + so.y, 6.0, 5.0, 1, yaw + 90.0, "wood", rng)   # ambar
	if _farm_part == 0:
		return
	var go := Builder.rot(0.0, 22.0, yaw)
	var gx := x + go.x
	var gn := n + go.y
	var paddy := bio in [6, 4, 10] or rng.randf() < 0.4
	if _farm_part == 2:
		_garden(b, node, rng, x, n, gx, gn, yaw, paddy)
		return
	var wo := Builder.rot(-8.0, -6.0, yaw)
	_well(b, x + wo.x, n + wo.y, _g(x + wo.x, n + wo.y))
	var lo := Builder.rot(0.0, -9.0, yaw)
	load("res://scripts/world/rural_bl.gd").put(b, "rural:laundry_line", x + lo.x, n + lo.y, yaw)
	var wpo := Builder.rot(6.5, -5.0, yaw)
	load("res://scripts/world/rural_bl.gd").put(b, "konoha:konoha_life_firewood", x + wpo.x, n + wpo.y, yaw)
	if _farm_part == -1:
		_garden(b, node, rng, x, n, gx, gn, yaw, paddy)


## Sebze bahçesi (çitli) veya pirinç tarlası + çiftçiler
static func _garden(b: Builder, node: Node3D, rng: RandomNumberGenerator, x: float, n: float, gx: float, gn: float, yaw: float, paddy: bool) -> void:
	# tarlanın başında çiftçi evi ve kulübe: ekili yer sahipsiz durmaz
	var bio := Game.biome_at(gx, -gn)
	var st := "suna" if bio in [3, 13] else ("snow" if bio in [8, 15] else ("iwa" if bio in [5, 9, 14] else "wood"))
	var ho := Builder.rot(4.0 if paddy else -5.0, 16.5, yaw)
	b.house(gx + ho.x, gn + ho.y, 8.5, 7.0, 1, yaw + 180.0, st, rng)
	var hs := Builder.rot(19.0 if paddy else 6.5, 16.0, yaw)
	b.house(gx + hs.x, gn + hs.y, 6.0, 5.0, 1, yaw + 180.0, "wood" if st == "wood" else st, rng)
	if paddy:
		var f := {"t": "paddy", "x": gx, "y": gn, "g": _g(gx, gn), "yaw": yaw, "r": 22.0}
		LazyFx.g("BuildFeatures")._build(b, f, rng)
		var f2 := f.duplicate()
		var o3 := Builder.rot(24.0, 0.0, yaw)
		f2["x"] = gx + o3.x
		f2["y"] = gn + o3.y
		f2["g"] = _g(f2["x"], f2["y"])
		LazyFx.g("BuildFeatures")._build(b, f2, rng)
	else:
		load("res://scripts/world/rural_bl.gd").bahce(b, gx, gn, yaw, 17.0, 13.5)
		load("res://scripts/world/rural_bl.gd").cit(b, gx, gn, 22.0, 18.0)
	_villager(node, b, "walker", Vector3(gx, 0, gn))
	_villager(node, b, "sitter", Vector3(x + 2.0, 0, n - 5.0))


# ------------------------------------------------------------------ küçük yapı taşları
## harita noktası (doğu, kuzey) bir gölün içinde mi
static func _golde(q: Vector2) -> bool:
	return load("res://scripts/world/parsel.gd").golde(q.x, -q.y)


static func _stone_lantern(b: Builder, x: float, n: float) -> void:
	var g := _g(x, n)
	load("res://scripts/world/rural_bl.gd").put(b, "common:stone_toro", x, n)


static func _flowers(b: Builder, x: float, n: float) -> void:
	load("res://scripts/world/rural_bl.gd").cicek(b, x, n)


static func _rock(b: Builder, x: float, n: float, s: float, bio: int) -> void:
	load("res://scripts/world/rural_bl.gd").kaya(b, x, n, s)


static func _well(b: Builder, x: float, n: float, g: float) -> void:
	load("res://scripts/world/rural_bl.gd").put(b, "common:well_stone", x, n)


# ------------------------------------------------------------------ deniz / göl köprüsü
## Yol suya giriyorsa (deniz kanalı, göl, geniş haliç): su altında kalan her kesimin üstüne uzun ahşap-taş köprü.
## Yol 6 m aralıkla örneklenir; arazi su seviyesinin altındaki ardışık örnekler bir koşu. Köprü 24 m'lik parçalara (slot)
## bölünür (uzak parçalar kurulmaz, akış sistemi yakındakileri kurar); uçlarda karaya rampa, ortada 5 m yükseklik.
const DECK_TOP := 8.0
const DECK_W := 14.0
static var _decks := {}   # 64 m hücre -> [merkez, yön, uzunluk, h0, h1] (trafik / NPC köprü üstünden geçsin)
const DECK_PIECE := 24.0
static func _sea_bridges(pts: PackedVector2Array) -> void:
	var samples: Array = []   # [nokta, yön]
	for si in range(pts.size() - 1):
		var a := pts[si]
		var b := pts[si + 1]
		var L := a.distance_to(b)
		if L < 0.01:
			continue
		var dir := (b - a) / L
		var t := 0.0
		while t < L:
			samples.append([a + dir * t, dir])
			t += 6.0
	var i := 0
	while i < samples.size():
		if _g(samples[i][0].x, samples[i][0].y) >= 0.4:
			i += 1
			continue
		var j := i
		while j + 1 < samples.size() and _g(samples[j + 1][0].x, samples[j + 1][0].y) < 0.4:
			j += 1
		# koşu: i..j su altında; bir örnek kara tarafına taşarak kıyıya bağlan
		var i0 := maxi(0, i - 1)
		var j0 := mini(samples.size() - 1, j + 1)
		var p0: Vector2 = samples[i0][0]
		var p1: Vector2 = samples[j0][0]
		var run := 6.0 * float(j0 - i0)
		var mid := (p0 + p1) * 0.5
		# aynı izi paylaşan yollar (ör. Konoha -> Valley of the End / Ölüm Ormanı / Yu) uzun su geçişinde üst üste köprü kuruyordu:
		# uzun geçişte de denetle, yarıçap köprü boyuyla büyür
		if run >= 18.0 and not _bridge_near(mid, maxf(90.0, run * 0.5)) and not _in_valley(mid):
			_bridges.append(mid)
			var h0 := maxf(_g(p0.x, p0.y), 0.6) + 0.15
			var h1 := maxf(_g(p1.x, p1.y), 0.6) + 0.15
			# köprü ekseni: örnekleri izle (yol kıvrılsa da parçalar yolu takip eder)
			var acc := 0.0
			var k := i0
			while k < j0:
				var k2 := mini(j0, k + int(DECK_PIECE / 6.0))
				var qa: Vector2 = samples[k][0]
				var qb: Vector2 = samples[k2][0]
				var sa := acc
				var sb := acc + 6.0 * float(k2 - k)
				var ha := minf(minf(DECK_TOP, h0 + sa * 0.14), h1 + (run - sa) * 0.14)
				var hb := minf(minf(DECK_TOP, h0 + sb * 0.14), h1 + (run - sb) * 0.14)
				var dd := qb - qa
				var ln := dd.length()
				if ln > 0.5:
					dd /= ln
					var dc := (qa + qb) * 0.5
					var dkey := Vector2i(floori(dc.x / 64.0), floori(dc.y / 64.0))
					if not _decks.has(dkey):
						_decks[dkey] = []
					_decks[dkey].append([dc, dd, ln, ha, hb])
					_add_slot({"t": "deck", "x": (qa.x + qb.x) * 0.5, "y": (qa.y + qb.y) * 0.5, "yaw": rad_to_deg(atan2(dd.x, dd.y)),
						"len": ln, "h0": ha, "h1": hb, "pier": sa > 4.0 and ha > 2.0, "lamp": int(sa / DECK_PIECE) % 3 == 1, "seed": hash(Vector2i(qa))})
				acc = sb
				k = k2
		i = j + 1


## Köprü güvertesinin yüksekliği (harita noktası); köprü yoksa -INF
static func deck_y(m: Vector2) -> float:
	var k := Vector2i(floori(m.x / 64.0), floori(m.y / 64.0))
	for dx in [-1, 0, 1]:
		for dy in [-1, 0, 1]:
			for d in _decks.get(k + Vector2i(dx, dy), []):
				var rel: Vector2 = m - d[0]
				var along: float = rel.dot(d[1])
				if absf(along) <= float(d[2]) * 0.5 + 0.5 and absf(rel.dot(Vector2(-d[1].y, d[1].x))) < DECK_W * 0.5:
					return lerpf(float(d[3]), float(d[4]), clampf(along / float(d[2]) + 0.5, 0.0, 1.0))
	return -INF


static func _deck(b: Builder, s: Dictionary) -> void:
	var x: float = s["x"]
	var n: float = s["y"]
	var yaw: float = s["yaw"]
	var L: float = s["len"] + 0.4
	var h0: float = s["h0"]
	var h1: float = s["h1"]
	var hm := (h0 + h1) * 0.5
	var wood := Color(0.52, 0.36, 0.23)
	var stone := Color(0.55, 0.53, 0.5)
	var d := Vector2(sin(deg_to_rad(yaw)), cos(deg_to_rad(yaw)))   # yerel (x, n) ilerleme yönü
	# rampa: eğik kutunun çarpışması düz kalıyordu (kademeli, kesik kesik) -> 2 m'lik düz dilimler, her biri kendi
	# yüksekliğinde (basamak ~0.28 m: yürürken fark edilmez); düz kesimde tek parça
	var slices := 1 if absf(h1 - h0) < 0.05 else maxi(1, int(ceil(L / 2.0)))
	var sl := L / slices
	for k in slices:
		var t := (k + 0.5) / slices
		var hh := lerpf(h0, h1, t)
		var c := Vector2(x, n) + d * (t - 0.5) * L
		b.box(Vector3(c.x, hh - 0.3, c.y), Vector3(DECK_W, 0.6, sl + 0.05), wood, yaw, true)   # tahta güverte (yürünür)
		b.box(Vector3(c.x, hh - 0.9, c.y), Vector3(DECK_W + 1.0, 0.7, sl + 0.05), stone.darkened(0.15), yaw, false)   # taş kiriş
		for k2 in 3:   # güverte tahta çizgileri
			var lo2 := Builder.rot((k2 - 1) * DECK_W * 0.3, 0, yaw)
			b.box(Vector3(c.x + lo2.x, hh + 0.01, c.y + lo2.y), Vector3(0.12, 0.02, sl + 0.05), wood.darkened(0.25), yaw, false)
		for sx in [-1.0, 1.0]:
			var ro := Builder.rot((DECK_W * 0.5 - 0.35) * sx, 0, yaw)
			b.box(Vector3(c.x + ro.x, hh + 0.55, c.y + ro.y), Vector3(0.25, 1.1, sl + 0.05), wood.darkened(0.2), yaw, true)   # korkuluk (düşmesin)
			b.box(Vector3(c.x + ro.x, hh + 1.15, c.y + ro.y), Vector3(0.35, 0.12, sl + 0.05), Color(0.78, 0.22, 0.16), yaw, false)
	if s.get("pier", false):
		# su içine inen taş ayaklar
		for sx in [-1.0, 1.0]:
			var po := Builder.rot(DECK_W * 0.36 * sx, 0, yaw)
			var gb := _g(x + po.x, n + po.y)
			var top := hm - 1.2
			var bot := minf(gb, -0.5) - 1.0
			b.box(Vector3(x + po.x, (top + bot) * 0.5, n + po.y), Vector3(2.6, top - bot, 3.2), stone, yaw, false)
			b.box(Vector3(x + po.x, -0.2, n + po.y), Vector3(3.6, 1.2, 4.2), stone.darkened(0.2), yaw, false)   # su hizasında taş başlık
	if s.get("lamp", false):
		for sx in [-1.0, 1.0]:
			var lo := Builder.rot((DECK_W * 0.5 - 0.35) * sx, 0, yaw)
			b.box(Vector3(x + lo.x, hm + 1.9, n + lo.y), Vector3(0.18, 1.5, 0.18), wood.darkened(0.3), yaw, false)
			b.box(Vector3(x + lo.x, hm + 2.8, n + lo.y), Vector3(0.45, 0.5, 0.45), Color(1.0, 0.85, 0.5), 0, false)
			Lights.add(b.w(Vector3(x + lo.x, hm + 2.8, n + lo.y)))


# ------------------------------------------------------------------ köprü (nehir geçişi)
static func _bridge(b: Builder, s: Dictionary) -> void:
	var x: float = s["x"]
	var n: float = s["y"]
	var d := Vector2(s["dx"], s["dy"])
	# iki yakayı bul: yükseklik su seviyesinin üstüne çıkana kadar yürü
	var half_a := 8.0
	var half_b := 8.0
	while half_a < 90.0 and _g(x - d.x * half_a, n - d.y * half_a) < 1.2:
		half_a += 4.0
	while half_b < 90.0 and _g(x + d.x * half_b, n + d.y * half_b) < 1.2:
		half_b += 4.0
	var L := half_a + half_b + 8.0
	var cx := x + d.x * (half_b - half_a) * 0.5
	var cn := n + d.y * (half_b - half_a) * 0.5
	var deck := maxf(maxf(_g(x - d.x * half_a, n - d.y * half_a), _g(x + d.x * half_b, n + d.y * half_b)), 1.5) + 0.6
	var yaw: float = s["yaw"]
	var wood := Color(0.55, 0.38, 0.24)
	var segs := int(L / 4.0) + 1
	for kk in segs:
		var t := (kk + 0.5) / segs
		var lift := sin(t * PI) * 2.5
		var o := Vector2(d.x, d.y) * (t - 0.5) * L
		var tilt := rad_to_deg(atan(2.5 * PI * cos(t * PI) / L))
		b.box(Vector3(cx + o.x, deck + lift, cn + o.y), Vector3(9.0, 0.5, L / segs + 0.6), wood, yaw, true, Vector3(tilt, 0, 0))
		for sx in [-1.0, 1.0]:
			var ro := Builder.rot(4.3 * sx, 0, yaw)
			b.box(Vector3(cx + o.x + ro.x, deck + lift + 0.9, cn + o.y + ro.y), Vector3(0.18, 1.4, 0.18), Color(0.82, 0.2, 0.15), yaw, false)
			b.box(Vector3(cx + o.x + ro.x, deck + lift + 1.55, cn + o.y + ro.y), Vector3(0.12, 0.12, L / segs + 0.4), Color(0.82, 0.2, 0.15), yaw, false, Vector3(tilt, 0, 0))
	for kk in 4:
		var o2 := Vector2(d.x, d.y) * (kk / 3.0 - 0.5) * L * 0.75
		b.box(Vector3(cx + o2.x, deck - 4.0, cn + o2.y), Vector3(7.0, 8.0, 1.2), wood.darkened(0.25), yaw, false)
