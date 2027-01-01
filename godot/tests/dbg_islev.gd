extends Node
## Kullanıcı listesindeki işler oyun içinde (2026-12-24): BOLUM=yumruk,koylu,yilan,ejder,yokus,golge
##  yumruk: gerçek vuruş tuşuyla duvara / ağaca kombo, yıkılan var mı | koylu: ninjutsu iskeletsiz halka işliyor mu
##  yilan: çukurdan bilgeye yürünür mü (gerçek tuşlarla) | ejder: su ejderhasının bedeni görünüyor mu -> _tmp/islev/*.jpg
const VB := preload("res://scripts/world/village_blast.gd")
var main: Node
var pl
var sp: PhysicsDirectSpaceState3D
var kap := PhysicsShapeQueryParameters3D.new()
var top := PhysicsShapeQueryParameters3D.new()

func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _isin(a: Vector3, b: Vector3) -> Dictionary:
	return sp.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1, [pl.get_rid()]))

func _bos(p: Vector3) -> bool:
	kap.transform = Transform3D(Basis.IDENTITY, p + Vector3.UP * 1.05)
	return sp.intersect_shape(kap, 1).is_empty()

## x, z'de y civarındaki basılacak yer (yoksa NAN); su yüzü de basılır
func _yer(x: float, y: float, z: float) -> float:
	var o := _isin(Vector3(x, y + 1.35, z), Vector3(x, y - 3.2, z))
	var s := Game.water_level(x, z)
	var g := NAN
	if not o.is_empty():
		g = (o["position"] as Vector3).y
	else:
		var t := Game.terrain_height(x, z)
		if t < y + 1.35 and t > y - 3.2:
			g = t
	if s > -90.0 and s < y + 1.35 and s > y - 3.2 and (is_nan(g) or s > g):
		g = s
	return g

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/denetim")
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	await _w(2.0)
	for k in 12:
		Hud.close_dialog()
		if Interiors.inst == null or Interiors.inst.inside == "":
			break
		await Interiors.inst.exit()
		await _w(1.0)
	pl = Game.player
	sp = pl.get_world_3d().direct_space_state
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/islev")
	var c0 := CapsuleShape3D.new()
	c0.radius = 0.3
	c0.height = 1.45
	kap.shape = c0
	kap.collision_mask = 1
	kap.exclude = [pl.get_rid()]
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.42
	Game.profile["level"] = 90
	for m in ["ninjutsu", "suiton", "katon"]:
		Game.profile.get_or_add("mastery", {})[m] = 200.0
	for b in OS.get_environment("BOLUM").split(",", false):
		await call("_b_" + b)
	print("ISLEV BITTI")
	get_tree().quit()

func _resim(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/islev/%s.jpg" % ad, 0.9)

func _tus(a: String, sn: float) -> void:
	var e := InputEventAction.new()
	e.action = a
	e.pressed = true
	Input.parse_input_event(e)
	await _w(sn)
	var u := InputEventAction.new()
	u.action = a
	u.pressed = false
	Input.parse_input_event(u)

func _b_yumruk() -> void:
	var c := Vector3(-500, 0, 750)
	var top := 0
	for i in 40:
		if top >= 4:
			break
		var a := TAU * i / 40.0
		var q := c + Vector3(sin(a), 0, cos(a)) * (30.0 + 4.0 * i)
		q.y = Game.terrain_height(q.x, q.z) + 1.4
		var o := _isin(q, q + Vector3(sin(a), 0, cos(a)) * 25.0)
		if o.is_empty() or absf((o["normal"] as Vector3).y) > 0.3:
			continue
		var p: Vector3 = o["position"] + (o["normal"] as Vector3) * 1.0
		p.y = _yer(p.x, p.y, p.z)
		if is_nan(p.y) or not _bos(p):
			continue
		pl.respawn(p + Vector3.UP * 0.1)
		await _w(0.6)
		var n: Vector3 = o["normal"]
		pl.yaw = rad_to_deg(atan2(n.x, n.z))
		pl.facing = atan2(n.x, n.z)
		var n0: int = VB._down.size()
		var vur := 0
		for k in 10:
			await _tus("attack", 0.06)
			for j in 3:
				await _w(0.1)
				if String(pl.combat.action) == "attack":
					vur += 1
					break
		await _w(1.0)
		top += 1
		print("ISLEV yumruk %d %s: %d/10 vuruş çıktı, yıkılan bina %d" % [top, (o["collider"] as Node).name, vur, VB._down.size() - n0])
	await _resim("yumruk")

func _b_koylu() -> void:
	pl.respawn(Vector3(-500, Game.terrain_height(-500, 750) + 0.5, 750))
	await _w(8.0)
	var K = Combat.kalabalik
	print("ISLEV köylü: kalabalık %s ayakta %s" % [K != null, K.canli if K != null else -1])
	if K == null:
		return
	for id in OS.get_environment("LISTE").split(",", false) if OS.get_environment("LISTE") != "" else PackedStringArray(["katon_goukakyuu", "suiton_suiryuudan", "rasengan", "chidori"]):
		if not id in Game.profile["learned"]:
			Game.profile["learned"].append(id)
		var en := 1e9
		var kim := -1
		for i in K.EN:
			if K._ayakta(K.har[i]):
				var d: float = K.konum(i).distance_to(pl.global_position)
				if d < en:
					en = d
					kim = i
		if kim < 0:
			break
		var h: Vector3 = K.konum(kim) as Vector3
		K.hedef_tut(kim, 8.0)
		var yn := Vector3(0, 0, 1)
		for a in 16:
			var v := Vector3(sin(TAU * a / 16.0), 0, cos(TAU * a / 16.0))
			if _isin(h + Vector3.UP, h + Vector3.UP + v * 6.0).is_empty():
				yn = v
				break
		pl.respawn(h + yn * 5.0 + Vector3.UP * 0.2)
		await _w(0.5)
		pl.yaw = rad_to_deg(atan2(yn.x, yn.z))
		pl.facing = atan2(yn.x, yn.z)
		pl.max_chakra = 900.0
		pl.chakra = 900.0
		pl.combat.cooldowns.clear()
		pl.combat.lock_target = null
		var o0 := int(K.olc.get("olen", 0))
		pl.combat.begin_cast(id)
		await _w(1.2)
		await _resim("koylu_" + id)
		await _w(3.5)
		print("ISLEV köylü %s: hedef düştü %s, toplam düşen %d" % [id, not K._ayakta(K.har[kim]), int(K.olc.get("olen", 0)) - o0])

func _b_yilan() -> void:
	var a := Vector3(-5500, 0, -2030)
	pl.respawn(a + Vector3.UP * (Game.terrain_height(a.x, a.z) + 1.0))
	await _w(12.0)
	pl.respawn(a + Vector3.UP * (Game.terrain_height(a.x, a.z) + 0.6))
	await _w(2.0)
	pl.yaw = 0.0
	await _resim("yilan_0")
	Input.action_press("forward")
	var son: Vector3 = pl.global_position
	for k in 24:
		await _w(0.5)
		if k % 4 == 3:
			print("ISLEV yılan %s adım %.1f" % [pl.global_position.round(), son.distance_to(pl.global_position)])
			son = pl.global_position
		if k in [10, 20]:
			await _resim("yilan_%d" % k)
	Input.action_release("forward")
	print("ISLEV yılan bitiş %s salon %s" % [pl.global_position.round(), "İÇERİDE" if pl.global_position.z < -2080.0 else "GİREMEDİ"])
	await _resim("yilan_son")

func _b_ejder() -> void:
	var v: Dictionary = Game.village("kiri")
	var c := Vector3(float(v["x"]), 0, -float(v["y"]))
	pl.respawn(Vector3(c.x, Game.terrain_height(c.x, c.z) + 1.0, c.z))
	await _w(20.0)
	if not "suiton_suiryuudan" in Game.profile["learned"]:
		Game.profile["learned"].append("suiton_suiryuudan")
	for k in 2:
		pl.max_chakra = 900.0
		pl.chakra = 900.0
		pl.combat.cooldowns.clear()
		pl.combat.begin_cast("suiton_suiryuudan")
		for j in 6:
			await _w(0.45)
			await _resim("ejder_%d_%d" % [k, j])
		await _w(3.0)
	print("ISLEV ejder resimleri alındı")

## yokuş yukarı ve aşağı koşu: 18-32 derecelik açık bir yamaç bulunur, gerçek tuşlarla koşulur, yandan resim
func _b_yokus() -> void:
	seed(5)
	var kam := Camera3D.new()
	kam.fov = 40.0
	main.add_child(kam)
	var bul := 0
	for d in 4000:
		if bul >= 3:
			break
		var x := randf_range(-2600, 1800)
		var z := randf_range(-2600, 3200)
		var a := randf() * TAU
		var f := Vector3(sin(a), 0, cos(a))
		var h0 := Game.terrain_height(x, z)
		var h1 := Game.terrain_height(x + f.x * 14.0, z + f.z * 14.0)
		var h2 := Game.terrain_height(x + f.x * 28.0, z + f.z * 28.0)
		if h0 < 2.0 or h1 - h0 < 5.0 or h1 - h0 > 8.5 or h2 - h1 < 5.0 or h2 - h1 > 8.5 or Game.water_level(x, z) > h0:
			continue
		bul += 1
		pl.respawn(Vector3(x, h0 + 0.6, z))
		await _w(7.0)
		pl.respawn(Vector3(x, h0 + 0.6, z))
		await _w(1.0)
		for yon in 2:
			var g: Vector3 = f if yon == 0 else -f
			pl.yaw = rad_to_deg(atan2(-g.x, -g.z))
			Input.action_press("forward")
			await _w(1.3)
			var p: Vector3 = pl.global_position
			var ya := Vector3(g.z, 0, -g.x)
			kam.global_position = p + ya * 5.2 + g * 1.2 + Vector3.UP * 1.3
			kam.look_at(p + g * 1.2 + Vector3.UP * 0.9)
			kam.current = true
			await _w(0.12)
			await _resim("yokus_%d_%s" % [bul, "yukari" if yon == 0 else "asagi"])
			pl.cam.current = true
			var b0: Vector3 = pl.global_position
			await _w(0.6)
			Input.action_release("forward")
			print("ISLEV yokuş %d %s: yatay %.1f m, dikey %.1f m, hız %.1f" % [bul, "yukarı" if yon == 0 else "aşağı", Vector2(pl.global_position.x - b0.x, pl.global_position.z - b0.z).length(), pl.global_position.y - b0.y, pl.velocity.length()])
			await _w(0.8)
	kam.queue_free()
