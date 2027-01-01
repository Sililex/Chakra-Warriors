extends Node
## Iwahibiki uçtan uca: Kusa'da usta sözleşmeyi sunuyor mu, imza, çağırma, 3 teknik (isabet + görüntü), binme, yürüme, inme
var main: Node
var cam: Camera3D
const OUT := "D:/cw_hotfix/_tmp/iwa/"
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _shot(ad: String, at: Vector3, yon: Vector3, uzak: float, yuk: float) -> void:
	if cam == null:
		cam = Camera3D.new(); cam.far = 4000.0; cam.fov = 55.0
		get_tree().current_scene.add_child(cam)
	cam.global_position = at + yon.normalized() * uzak + Vector3.UP * yuk
	cam.global_position.y = maxf(cam.global_position.y, Game.ground_height(cam.global_position.x, cam.global_position.z) + 2.0)
	cam.look_at(at + Vector3.UP * 5.0)
	cam.current = true
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(OUT + ad + ".jpg", 0.85)
func _foe(at: Vector3) -> Enemy:
	var e := Enemy.new()
	e.setup(Enemy.archetype("rogue", 1))
	get_tree().current_scene.add_child(e)
	at.y = Game.ground_height(at.x, at.z)
	e.global_position = at
	e.max_hp = 1e6; e.hp = 1e6
	return e
func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.9, 0.75, 0.2), "top": Color(0.9, 0.45, 0.1), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.4, 0.9)}
	main._start_new_game()
	await _w(6.0)
	while main.loading != null: await _w(0.5)
	Hud.close_dialog()
	if Interiors.inst.inside != "": Interiors.inst.abort()
	main.world.env.time_of_day = 0.45
	var pl: Player = main.player
	pl.max_hp = 1e9; pl.hp = 1e9; pl.max_chakra = 1e6; pl.chakra = 1e6
	var pr: Dictionary = Game.profile
	pr["level"] = 30; pr["rank"] = 2; pr["ryo"] = 5000
	# 1) usta
	var v: Dictionary = Game.village("kusa")
	await main.fast_travel("kusa")
	await _w(3.0)
	var salon: Array = Interact.items.filter(func(i): return String(i.get("room", "")) == "contract_hall" and String(i.get("vid", "")) == "kusa")
	print("IW kusa salon=", salon.size())
	Contracts.keeper_interact({"village": "kusa"})
	await _w(0.4)
	var btn := get_tree().root.find_children("*", "Button", true, false).filter(func(b): return b.is_visible_in_tree() and "Kurba" in b.text)
	print("IW usta secenegi=", btn.map(func(b): return b.text))
	if not btn.is_empty(): btn[0].pressed.emit()
	await _w(0.5)
	Hud.close_dialog()
	print("IW imzali=", Contracts.signed("taşkurbağa"), " ryo=", pr["ryo"], " aktif=", Contracts.active())
	Lang.apply("en"); print("IW en: ", Lang.t("Taş Kurbağa Sözleşmesi")); Lang.apply("tr")
	# 2) acik alan
	var ac: Vector3 = Missions.open_ground(Game.from_map(Vector2(float(v["x"]) + float(v["r"]) * 1.6, float(v["y"]))), 60.0)
	pl.respawn(ac + Vector3.UP * 0.5)
	await _w(3.0)
	Contracts.summon(pl, {"id": "kuchiyose", "cost": 40.0})
	await _w(0.9)
	var s: Summon = null
	for x in get_tree().get_nodes_in_group("summons"): if x.owner_f == pl: s = x
	print("IW cagri=", s != null, " ad=", s.def["name"] if s else "", " boy=", s.height if s else 0)
	if s == null:
		Game.delete_slot(95); get_tree().quit(); return
	s.max_hp = 1e7; s.hp = 1e7
	var f: Vector3 = s.face_dir()
	await _shot("1_cagri", s.global_position, f + f.cross(Vector3.UP) * 0.7, 34.0, 12.0)
	await _w(2.0)
	s.life = 1e6

	for art in [["davul", 20.0, [27, 38, 53]], ["tas", 30.0, [33, 50, 66]], ["gomul", 34.0, [18, 34, 52, 62]]]:
		f = s.face_dir()
		var foes: Array = []
		for k in 3:
			foes.append(_foe(s.global_position + f.rotated(Vector3.UP, (k - 1) * 0.25) * (float(art[1]) + k * 2.0)))
		s.tgt = foes[1]
		if art[0] == "tas":
			for e in foes: e.set_physics_process(false); e.set_process(false)
		s.cd = 1e6; s.special_cd = 1e6
		var bek := 0.0
		while s.bl.busy != "" and bek < 5.0: bek += 0.1; await _w(0.1)
		var h0: Array = foes.map(func(e): return e.hp)
		var hsum: float = s.hp
		var p0: Vector3 = s.global_position
		var ok: bool = s.bl.special(48.0, art[0])
		var t0 := Time.get_ticks_msec()
		var sonuc := ""
		for fr in art[2]:
			while (Time.get_ticks_msec() - t0) / 1000.0 < float(fr) / 30.0: await get_tree().process_frame
			if art[0] == "gomul" and int(fr) == 34:
				s.take_hit({"dmg": 500.0}); sonuc = " yeraltinda vurulamaz=%s" % (s.hp == hsum)
			await _shot("%s_%02d" % [art[0], fr], s.global_position + f * 8.0, f + f.cross(Vector3.UP) * 1.1, 48.0, 18.0)
		await _w(2.0)
		print("IW teknik %s basladi=%s hasar=%s yer degisimi=%.1f%s katman=%d" % [art[0], ok, foes.map(func(e): return snappedf(h0[foes.find(e)] - e.hp, 0.1)), s.global_position.distance_to(p0), sonuc, s.collision_layer])
		for e in foes: if is_instance_valid(e): e.queue_free()
		s.tgt = null
		await _w(0.6)
	# 3) binme
	pl.global_position = s.global_position + s.face_dir().cross(Vector3.UP) * (s.radius + 1.5) + Vector3.UP
	await _w(0.4)
	var ev := InputEventAction.new(); ev.action = "interact"; ev.pressed = true
	Input.parse_input_event(ev)
	await _w(0.6)
	print("IW bindi=", s.mounted, " binici yuksekligi=%.1f m" % (pl.global_position.y - s.global_position.y))
	f = s.face_dir()
	await _shot("b1_binis", s.global_position, f + f.cross(Vector3.UP), 30.0, 16.0)
	await _shot("b2_binici_yakin", pl.global_position - Vector3.UP * 4.5, f + f.cross(Vector3.UP), 6.0, 6.0)
	cam.current = false
	(pl.cam if "cam" in pl else get_viewport().get_camera_3d()).current = true
	var q0: Vector3 = s.global_position
	Input.action_press("forward")
	var kopma := 0.0
	for i in 90:
		await get_tree().process_frame
		kopma = maxf(kopma, pl.global_position.distance_to((s.parts["saddle"] as Node3D).global_position))
	await _w(1.5)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(OUT + "b3_oyuncu_gozu.jpg", 0.85)
	Input.action_release("forward")
	print("IW binerken yol=%.1f m, hareket=%s, biniciyle en buyuk aralik=%.2f m" % [s.global_position.distance_to(q0), s.bl.ap.current_animation, kopma])
	var foe := _foe(s.global_position + s.face_dir() * 20.0)
	s.cd = 0.0; s.special_cd = 0.0
	await _w(0.5)
	var hh: float = foe.hp
	var g := InputEventAction.new(); g.action = "guard"; g.pressed = true
	Input.parse_input_event(g)
	await _w(0.3)
	print("IW binerken teknik=", s.bl.busy, " bindi hala=", s.mounted)
	await _w(3.0)
	print("IW binerken teknik hasari=", snappedf(hh - foe.hp, 0.1))
	foe.queue_free()
	var ev2 := InputEventAction.new(); ev2.action = "interact"; ev2.pressed = true
	Input.parse_input_event(ev2)
	await _w(1.2)
	print("IW indi=", not s.mounted, " oyuncu yerden=%.1f m" % (pl.global_position.y - Game.ground_height(pl.global_position.x, pl.global_position.z)))
	s.dismiss()
	await _w(0.5)
	Game.delete_slot(95)
	print("IW BITTI")
	get_tree().quit()
