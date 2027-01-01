extends Node
## Sōtō Kaenken uçtan uca: Tenrō jutsusuyla çağır (damgalı kaçak av olur), çağrı görüntüsü (4 açı), 3 teknik + temel ısırık (isabet + hasar + görüntü)
var main: Node
var cam: Camera3D
const OUT := "D:/Naruto 3D Game/_tmp/kaenken_oyun/"


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _shot(ad: String, at: Vector3, yon: Vector3, uzak: float, yuk: float, bak := 3.0) -> void:
	if cam == null:
		cam = Camera3D.new(); cam.far = 4000.0; cam.fov = 55.0
		get_tree().current_scene.add_child(cam)
	cam.global_position = at + yon.normalized() * uzak + Vector3.UP * yuk
	cam.global_position.y = maxf(cam.global_position.y, Game.ground_height(cam.global_position.x, cam.global_position.z) + 2.0)
	cam.look_at(at + Vector3.UP * bak)
	cam.current = true
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(OUT + ad + ".jpg", 0.88)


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
	main.creator_state = {"slot": 94, "name": "Test", "gender": "m", "clan": "tenro", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.2, 0.15, 0.1), "top": Color(0.3, 0.3, 0.32), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await _w(6.0)
	while main.loading != null: await _w(0.5)
	Hud.close_dialog()
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	await _w(1.0)
	main.world.env.time_of_day = 0.45
	WorldDay.auto = false
	var pl: Player = main.player
	pl.max_hp = 1e9; pl.hp = 1e9; pl.max_chakra = 1e6; pl.chakra = 1e6
	# düz açık alan
	var at := Vector3.ZERO
	var eb := 1e9
	for oz in [500.0, 800.0, 1100.0]:
		var q: Vector3 = Missions.open_ground(pl.global_position + Vector3(0, 0, oz), 90.0)
		for i in 40:
			var a := q + Vector3(randf_range(-15, 15), 0, randf_range(-15, 15))
			a.y = Game.ground_height(a.x, a.z)
			var sl := 0.0
			for k in 8:
				sl = maxf(sl, absf(Game.ground_height(a.x + sin(k * 0.785) * 14.0, a.z + cos(k * 0.785) * 14.0) - a.y))
			sl += absf(Game.ground_height(a.x, a.z - 30.0) - a.y) * 0.3
			if sl < eb:
				eb = sl
				at = a
	at.y = Game.ground_height(at.x, at.z) + 0.3
	pl.respawn(at)
	await _w(5.0)
	print("KA yer: oyuncu y=%.1f zemin=%.1f ic=%s" % [pl.global_position.y, Game.ground_height(at.x, at.z), Interiors.inst.inside if Interiors.inst else ""])
	Hud.close_dialog()
	Hud.show_game_hud(false)
	pl.facing = 0.0
	# Tenrō damgalı kaçak (kanon: köpek damgalıyı izler) + damgasız yakın düşman
	var kacak := _foe(at + Vector3(14.0, 0, -40.0))
	kacak.set_meta("tenro", {"by": pl})
	var yakin := _foe(at + Vector3(-4.0, 0, -14.0))
	PathJutsu.get_pinst().call("p_kuchiyose_sototo_kaenken", pl, yakin)
	await _w(0.6)
	var s: Summon = null
	for x in get_tree().get_nodes_in_group("summons"): if x.owner_f == pl: s = x
	print("KA cagri=", s != null, " blender=", s != null and s.bl != null, " ad=", s.def["name"] if s else "", " boy=", s.height if s else 0, " av_damgali=", s != null and s.tgt == kacak)
	if s == null or s.bl == null:
		Game.delete_slot(94); get_tree().quit(); return
	await _w(0.4)
	var f: Vector3 = s.face_dir()
	await _shot("0_cikis", s.global_position, f + f.cross(Vector3.UP) * 0.8, 26.0, 8.0)
	await _w(1.6)
	kacak.queue_free(); yakin.queue_free()
	s.max_hp = 1e7; s.hp = 1e7; s.life = 1e6
	s.cd = 1e6; s.special_cd = 1e6; s.tgt = null
	await _w(1.0)
	f = s.face_dir()
	var sd: Vector3 = f.cross(Vector3.UP)
	await _shot("1_on", s.global_position, f + sd * 0.25, 17.0, 3.0)
	await _shot("2_yan", s.global_position, sd, 20.0, 4.0)
	await _shot("3_arka_ust", s.global_position, -f - sd * 0.6, 20.0, 12.0)
	await _shot("4_yakin_bas", s.global_position + f * 3.5, f - sd * 0.5, 7.5, 2.5, 4.5)

	for art in [["kaen_hi", 15.0, [24, 40, 60, 84]], ["kaen_kami", 7.5, [13, 22, 52]], ["kaen_tsui", 34.0, [30, 62, 76, 88]], ["", 6.5, [11, 16]]]:
		var bek := 0.0
		while s.bl.busy != "" and bek < 5.0: bek += 0.1; await _w(0.1)
		s.def["speed"] = 0.0   # test: çağrı hedefe yürümesin; düşmanlar tekniğin kendi menzilinde dursun (oyunda RANGE seçer)
		f = s.face_dir()
		sd = f.cross(Vector3.UP)
		var foes: Array = []
		for k in 3:
			var fe := _foe(s.global_position + f.rotated(Vector3.UP, (k - 1) * 0.22) * (float(art[1]) + k * 1.5))
			fe.set_physics_process(false); fe.set_process(false)
			foes.append(fe)
		s.tgt = foes[1]
		var h0: Array = foes.map(func(e): return e.hp)
		var p0: Vector3 = s.global_position
		var ok := true
		Combat.dbg_hits = []
		if art[0] == "":
			s.bl.attack(40.0)
		else:
			ok = s.bl.special(40.0, art[0])
		var t0 := Time.get_ticks_msec()
		var ad: String = art[0] if art[0] != "" else "isirik"
		for fr in art[2]:
			# makine yavaşsa duvar saati değil klibin kendi karesi beklenir (art arda iki klip: kaen_tsui önce sk_koku 60 kare, sonra sk_totsu)
			var want: float = float(fr) / 30.0
			var clip0: String = s.bl.ap.current_animation
			var ws := Time.get_ticks_msec()
			while Time.get_ticks_msec() - ws < 60000:
				var ca: String = s.bl.ap.current_animation
				var tt: float = s.bl.ap.current_animation_position + (2.0 if ca == "sk_totsu" and art[0] == "kaen_tsui" else 0.0)
				if ca == "" or tt >= want or (ca != clip0 and art[0] != "kaen_tsui"):
					break
				await get_tree().process_frame
			var c: Vector3 = s.global_position + f * (7.0 if art[0] == "kaen_hi" else 3.0)
			var fxn: Array = get_tree().current_scene.get_children().filter(func(n): return n is Node3D and n.name.begins_with("fx_"))
			print("KA kare %s %d: ciz=%d fps=%.0f busy=%s klip=%s t=%.2f fx=%s" % [ad, fr, Engine.get_frames_drawn(), Engine.get_frames_per_second(), s.bl.busy, s.bl.ap.current_animation, s.bl.ap.current_animation_position, fxn.map(func(n): return n.name + "@%.1f" % n.global_position.y)])
			if art[0] == "kaen_hi":
				await _shot("%s_%02d" % [ad, fr], c, sd + f * 0.15, 30.0, 10.0)
			else:
				await _shot("%s_%02d" % [ad, fr], c, sd - f * 0.4, 24.0, 7.0)
		await _w(2.5)
		for h in Combat.dbg_hits:
			if h[4] == s: print("KA vurus %s merkez=%s r=%.1f %s | dusman=%s" % [ad, str(h[0]), h[1], h[3], str(foes.map(func(e): return e.global_position if is_instance_valid(e) else Vector3.ZERO))])
		Combat.dbg_hits = null
		print("KA teknik %s basladi=%s hasar=%s yer degisimi=%.1f m" % [ad, ok, foes.map(func(e): return snappedf(h0[foes.find(e)] - e.hp, 0.1) if is_instance_valid(e) else -1), s.global_position.distance_to(p0)])
		for e in foes: if is_instance_valid(e): e.queue_free()
		s.tgt = null
		await _w(0.8)
	print("KA bitti")
	Game.delete_slot(94)
	get_tree().quit()
