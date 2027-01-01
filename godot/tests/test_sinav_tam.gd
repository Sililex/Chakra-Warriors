extends Node
## Chūnin sınavı baştan sona, EXAM_HOST köyünde: yazılı -> bölge kapısı -> 4 kamp -> iki parşömen -> kulenin kapısına yürüme -> [F] -> ön eleme
## (iki maç) -> stadyum -> finaller -> jüri -> tören -> rütbe 2. Pencereler gerçek düğmeleriyle geçilir. Her aşamada görüntü: _tmp/sinav/foto/
var main: Node
var host := ""
var hata: Array = []
var cam: Camera3D
var _hp0 := -1.0


## Akış testi: oyuncunun canı her kare dolar; büyük kayıp nereden geldiyse yazılır (Kiri'de 1. kamptan sonra sebepsiz ölüyordu)
func _process(_dt: float) -> void:
	if main == null or not is_instance_valid(main) or main.get("player") == null or not is_instance_valid(main.player):
		return
	var pl = main.player
	if _hp0 > 0.0 and pl.hp < _hp0 - pl.max_hp * 0.25:
		var g: Vector3 = pl.global_position
		var ya := []
		for e in get_tree().get_nodes_in_group("fighters"):
			if is_instance_valid(e) and e != pl and e.global_position.distance_to(g) < 25.0:
				ya.append(String(e.get("display_name")) if e.get("display_name") != null else String(e.name))
		print("[%s] CAN KAYBI %.0f -> %.0f / %.0f, yer %s, zemin %.1f, düşüş hızı %.1f, sınav aşaması %s, yakındakiler %s" % [host, _hp0, pl.hp, pl.max_hp, g.round(), Game.ground_height(g.x, g.z), pl.last_air_vy, ChuninExam.stage, ya])
		var hb = pl.get_meta("hit_by") if pl.has_meta("hit_by") else null
		var v = hb.get_ref() if hb is WeakRef else null
		print("[%s]   son vuran %s, %.1f sn önce, kare %.2f sn" % [host, v.get("display_name") if v != null else "yok", Time.get_ticks_msec() / 1000.0 - float(pl.get_meta("hit_by_t", 0.0)), _dt])
	if pl.hp > 0.0:
		pl.hp = pl.max_hp
	_hp0 = pl.hp


## Yavaş karede birkaç fizik adımı birden işler: can her adımda da dolar
func _physics_process(_dt: float) -> void:
	if _hp0 > 0.0 and main != null and is_instance_valid(main) and main.get("player") != null and is_instance_valid(main.player) and main.player.hp > 0.0:
		main.player.hp = main.player.max_hp


func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout


func _bak(ok: bool, ne: String) -> void:
	print("[%s] %s %s" % [host, "TAMAM" if ok else "HATA ", ne])
	if not ok:
		hata.append(ne)


func _foto(ad: String, k := Vector3.INF, h := Vector3.INF) -> void:
	if k != Vector3.INF:
		cam.global_position = k
		cam.look_at(h)
		cam.make_current()
		await _w(0.6)
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1280, 720, Image.INTERPOLATE_BILINEAR)
	im.save_jpg("D:/Naruto 3D Game/_tmp/sinav/foto/%s_%s.jpg" % [host, ad], 0.88)
	if k != Vector3.INF:
		pl_kam()


func pl_kam() -> void:
	cam.current = false
	main.player.cam.make_current()


func _kes(e: Node, pl: Node) -> void:
	var n := 0
	while is_instance_valid(e) and not e.is_dead() and n < 60:
		pl.hp = pl.max_hp
		e.take_hit({"dmg": 5000.0, "attacker": pl, "kind": "light", "knock": 0.2, "dir": Vector3.FORWARD, "melee": true})
		n += 1
		await _w(0.12)


## Ekranda görünen, yazısı listedekilerden birini taşıyan düğmeye basar
func _dugme(yazi: Array) -> String:
	for b in get_tree().root.find_children("*", "Button", true, false):
		if b.is_visible_in_tree() and not b.disabled:
			for y in yazi:
				if String(b.text).contains(y):
					b.pressed.emit()
					return b.text
	return ""


func _yazilar() -> Array:
	var o := []
	for b in get_tree().root.find_children("*", "Button", true, false):
		if b.is_visible_in_tree() and String(b.text) != "":
			o.append(b.text)
	return o.slice(0, 14)


## Basılan yer: arazi ya da üstündeki merdiven / döşeme
func _zemin(p: Vector3) -> Vector3:
	var g := Game.terrain_height(p.x, p.z)
	var r := PhysicsRayQueryParameters3D.create(Vector3(p.x, g + 6.0, p.z), Vector3(p.x, g - 1.0, p.z), 1)
	var v: Dictionary = main.player.get_world_3d().direct_space_state.intersect_ray(r)
	return Vector3(p.x, maxf(g, v["position"].y if not v.is_empty() else g) + 0.05, p.z)


## Gövde (x, z) noktasında bir şeyin içinde mi: baş hizasından küçük küre
func _gomulu(p: Vector3) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	var s := SphereShape3D.new()
	s.radius = 0.3
	q.shape = s
	q.transform.origin = p + Vector3.UP * 1.2
	q.collision_mask = 1
	return not main.player.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()


func _ready() -> void:
	await get_tree().process_frame
	host = OS.get_environment("EXAM_HOST") if OS.get_environment("EXAM_HOST") != "" else "konoha"
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/sinav/foto")
	main.creator_state = {"slot": 97, "name": "Sinav", "gender": "m", "clan": "none", "element": "katon", "village": host, "hair_style": "diken", "hair": Color(0.2, 0.2, 0.2),
		"top": Color(0.15, 0.2, 0.33), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	while main.loading != null:
		await _w(0.3)
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
		await _w(1.0)
	cam = Camera3D.new()
	cam.fov = 62.0
	cam.far = 9000.0
	main.add_child(cam)
	var pr: Dictionary = Game.profile
	pr["mastery"] = {"chakra": 17.0, "dayaniklilik": 6.6, "hiz": 3.8, "kenjutsu": 11.4, "ninjutsu": 21.2, "taijutsu": 46.6}
	pr["level"] = 36
	pr["rank"] = 1
	var pl: Player = main.player
	WorldDay.auto = false
	main.world.env.time_of_day = 0.42
	Cheats.weather = "clear"
	# --- 1. yazılı
	ChuninExam.host = host
	ChuninExam.st = {"written": 0, "forest_days": 0.0, "prelim_wins": 0, "final_wins": 0, "jutsu": {}, "kawarimi": 0, "hp_lost": 0.0, "invasion": false, "mates_alive": 2}
	ChuninExam.stage = 1
	ChuninExam._written_done({"correct": 7, "caught": 0, "q10": "kabul"})
	await _w(0.6)
	var kapi_y := _yazilar()
	Hud.close_dialog()
	ChuninExam._forest()
	await _w(0.5)
	_bak(ChuninExam.stage == 2, "bölgeye girildi (kapı penceresi düğmeleri: %s)" % str(kapi_y))
	var t0 := Time.get_ticks_msec()
	while main.world and not load("res://scripts/world/parsel.gd").ben.hazir(260.0) and Time.get_ticks_msec() - t0 < 25000:
		pl.hp = pl.max_hp
		await _w(0.3)
	print("[%s] bölge %.1f sn'de kuruldu" % [host, (Time.get_ticks_msec() - t0) / 1000.0])
	var c: Vector3 = ChuninExam.st["tower"]
	c.y = Game.ground_height(c.x, c.z)
	var vm := Game.village(host)
	var kd := Vector2(c.x - float(vm["x"]), -c.z - float(vm["y"])).length() - float(vm["r"])
	_bak(kd > 0.0, "%s: merkez köyün %d m dışında" % [ChuninExam.area_name(), int(kd)])
	_bak(not _gomulu(pl.global_position), "başlangıç noktası boşta %s, kuleye %d m" % [pl.global_position.round(), int(Vector2(pl.global_position.x - c.x, pl.global_position.z - c.z).length())])
	_bak(ChuninExam.team.size() == 2 and ChuninExam.st["camps"].size() == 4, "takım 2, kamp 4")
	var g := pl.global_position
	var yon := (Vector3(c.x, g.y, c.z) - g).normalized()
	await _foto("1_giris", g - yon * 9.0 + Vector3.UP * 5.0, g + yon * 30.0 + Vector3.UP * 4.0)
	# --- 2. dört kamp
	var need := String(ChuninExam.st["need"])
	for k in 4:
		var cp: Dictionary = ChuninExam.st["camps"][k]
		var p := Missions.open_ground(Vector3(cp["pos"][0] + 9.0, 0, cp["pos"][2]), 14.0)
		p.y = Game.ground_height(p.x, p.z)
		pl.respawn(p + Vector3.UP * 0.5)
		t0 = Time.get_ticks_msec()
		while not load("res://scripts/world/parsel.gd").ben.hazir(150.0) and Time.get_ticks_msec() - t0 < 12000:
			pl.hp = pl.max_hp
			await _w(0.3)
		await _w(1.5)
		pl.hp = pl.max_hp
		var rv: Array = ChuninExam.rivals.filter(func(r): return is_instance_valid(r) and not r.is_dead() and Vector2(r.global_position.x - cp["pos"][0], r.global_position.z - cp["pos"][2]).length() < 70.0)
		var dus := rv.filter(func(r): return r.global_position.y < Game.terrain_height(r.global_position.x, r.global_position.z) - 3.0)
		_bak(rv.size() >= 3 and dus.is_empty(), "kamp %d: %d rakip, düşen %d, yer %s" % [k + 1, rv.size(), dus.size(), p.round()])
		if rv.size() < 3:
			for r in ChuninExam.rivals:
				if is_instance_valid(r):
					print("[%s]   rakip %s ölü %s kampa %.0f m, yer %s, zemin %.1f" % [host, r.display_name, r.is_dead(), Vector2(r.global_position.x - cp["pos"][0], r.global_position.z - cp["pos"][2]).length(), r.global_position.round(), Game.ground_height(r.global_position.x, r.global_position.z)])
		if k == 0:
			await _foto("2_kamp", p + Vector3(12, 9, 14), p + Vector3(-9, 1, 0))
		for r in rv:
			await _kes(r, pl)
		await _w(0.5)
		if k == 0:
			_bak(int(pr["inventory"].get("scroll_" + need, 0)) > 0, "taşıyıcı kesilince parşömen alındı")
	# --- 3. kulenin kapısına yürüme
	var on: Vector3 = ChuninExam.tower_door() + (ChuninExam._kapi_yon() * Vector3(1, 0, 1)).normalized() * 34.0
	pl.respawn(Vector3(on.x, Game.ground_height(on.x, on.z) + 0.5, on.z))   # kulenin önü
	await _w(2.5)
	var kapi := {}
	for it in Interact.items:
		if String(it.get("kind", "")) == "fod_tower" and Vector2(it["pos"].x - c.x, it["pos"].z - c.z).length() < 80.0:
			kapi = it
	_bak(not kapi.is_empty(), "kule kapısının [F] noktası var")
	var kp: Vector3 = kapi.get("pos", c + Vector3(0, 0, 16))
	var dis := Vector3(kp.x - c.x, 0, kp.z - c.z).normalized()
	if dis.length() < 0.5:
		dis = Vector3(0, 0, 1)
	var engel := 0
	var q := kp + dis * 30.0
	q = _zemin(q)
	for i in 60:   # 30 m'den kapıya, yarım metre adımla: gövde çarpmadan geçiyor mu
		var h := kp + dis * (30.0 - (i + 1) * 0.5)
		if h.distance_to(kp) < float(kapi.get("radius", 5.0)) * 0.6:
			break
		var ad := Vector3(h.x - q.x, 0, h.z - q.z)
		if pl.test_move(Transform3D(Basis(), q + Vector3.UP * 0.6), ad):
			engel += 1
		q = _zemin(h)
	_bak(engel == 0, "kapıya yürüyüş yolu açık (takılan adım %d)" % engel)
	await _foto("3_kule", kp + dis * 58.0 + Vector3(18, 14, 0), c + Vector3.UP * 20.0)
	pl.respawn(q + Vector3.UP * 0.3)
	await _w(1.5)
	_bak(ChuninExam.stage in [2, 3], "kapı önünde sınav sürüyor (aşama %d)" % ChuninExam.stage)
	await _foto("4_kapi", kp + dis * 11.0 + Vector3(3, 3.4, 0), kp + Vector3.UP * 3.0)
	if ChuninExam.stage == 2:
		var yak := Interact.nearest(pl.global_position)
		_bak(String(yak.get("kind", "")) == "fod_tower", "kapıda çıkan yazı: %s" % String(yak.get("label", "")))
		Progress.interact(yak if not yak.is_empty() else kapi)
	await _w(4.0)
	_bak(ChuninExam.stage == 3 and Interiors.inst.inside == "chunin_hall", "kuleye girildi, ön eleme salonu (aşama %d, içerisi %s)" % [ChuninExam.stage, Interiors.inst.inside])
	await _foto("5_salon")
	# --- 4. ön elemeler
	print("[%s] pencere: %s" % [host, _yazilar()])
	print("[%s] basılan: %s" % [host, _dugme(["Eşleşmeleri"])])
	await _w(1.0)
	print("[%s] basılan: %s" % [host, _dugme(["Arenaya", "Devam", "Tamam"])])
	for i in 2:
		t0 = Time.get_ticks_msec()
		while not ChuninExam._duel_live() and Time.get_ticks_msec() - t0 < 14000:
			await _w(0.3)
		_bak(ChuninExam._duel_live(), "ön eleme maçı %d başladı" % (i + 1))
		await _w(1.0)
		if i == 0:
			await _foto("6_on_eleme")
		await _kes(ChuninExam.st.get("duel"), pl)
		await _w(1.0)
	t0 = Time.get_ticks_msec()
	while (ChuninExam.stage != 4 or Interiors.inst.inside != "") and Time.get_ticks_msec() - t0 < 14000:
		await _w(0.3)
	await _w(1.5)
	_bak(ChuninExam.stage == 4 and Interiors.inst.inside == "", "ön elemeler geçildi, dışarı çıkıldı")
	_bak(not _gomulu(pl.global_position), "kuleden çıkış noktası boşta %s" % pl.global_position.round())
	await _foto("7_cikis")
	Hud.close_dialog()
	# --- 5. stadyum
	var sp := ChuninExam.stadium_pos()
	pl.respawn(sp + Vector3(0, 1.0, 20))
	await _w(5.0)
	_bak(ChuninExam.stage == 5, "stadyumda finaller açıldı (aşama %d)" % ChuninExam.stage)
	print("[%s] basılan: %s" % [host, _dugme(["Arenaya", "Devam", "Tamam"])])
	for i in 2:
		t0 = Time.get_ticks_msec()
		while not ChuninExam._duel_live() and Time.get_ticks_msec() - t0 < 14000:
			await _w(0.3)
		_bak(ChuninExam._duel_live(), "final maçı %d başladı" % (i + 1))
		await _w(1.0)
		if i == 0:
			await _foto("8_final", sp + Vector3(20, 15, 26), sp + Vector3.UP * 2.0)
		await _kes(ChuninExam.st.get("duel"), pl)
		await _w(1.0)
	# --- 6. jüri, tören, rütbe
	var bas := ""
	t0 = Time.get_ticks_msec()
	while bas == "" and Time.get_ticks_msec() - t0 < 12000:
		await _w(0.5)
		if ChuninExam.stage == 0:
			await _foto("9_juri")
			bas = _dugme(["Devam", "Tamam"])
	_bak(bas != "", "jüri kararı ekranı (%s)" % bas)
	t0 = Time.get_ticks_msec()
	var cek := false
	while int(pr.get("rank", 0)) < 2 and Time.get_ticks_msec() - t0 < 45000:
		await _w(0.5)
	await _w(1.0)
	await _foto("10_toren")
	_bak(int(pr.get("rank", 0)) == 2, "rütbe: %s" % ["Akademi", "Genin", "Chūnin", "Jōnin", "Kage"][clampi(int(pr.get("rank", 0)), 0, 4)])
	_bak(pr.get("active_mission", {}).is_empty(), "görev listesi temiz")
	print("[%s] SONUC %s" % [host, "HEPSİ TAMAM" if hata.is_empty() else "HATALAR: " + " | ".join(hata)])
	Game.delete_slot(97)
	Game.profile = {}
	get_tree().quit()
