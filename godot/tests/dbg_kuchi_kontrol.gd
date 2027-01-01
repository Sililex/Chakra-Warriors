extends Node
## Kuchiyose açıkları: Rashōmon tek / üçlü / beşli önden (iblis yüzü), Edo Tensei tabutu (beden yuvası atanmış), ilk atış takılmaları.
## KK="id,id" (boş: hepsi). Görüntü: _tmp/kuchi_kontrol/
var main: Node
var pl
var cam: Camera3D
const OUT := "D:/Naruto 3D Game/_tmp/kuchi_kontrol/"
const HEPSI := ["kuchiyose_rashomon", "kuchiyose_sanju_rashomon", "kuchiyose_goju_rashomon", "kuchiyose_edo_tensei", "kuchiyose_yatai_kuzushi_no_jutsu", "tesso_kusari", "chikushodo", "kuchiyose_doton_tsuiga_no_jutsu"]


func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	pl = main.player
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var at := Vector3.ZERO
	var eb := 1e9
	for oz in [500.0, 700.0, 900.0, 1100.0]:
		var q: Vector3 = Missions.open_ground(pl.global_position + Vector3(0, 0, oz), 80.0)
		for i in 40:
			var a := q + Vector3(randf_range(-12, 12), 0, randf_range(-12, 12))
			a.y = Game.ground_height(a.x, a.z)
			var sl := 0.0
			for k in 8:
				sl = maxf(sl, absf(Game.ground_height(a.x + sin(k * 0.785) * 8.0, a.z + cos(k * 0.785) * 8.0) - a.y))
			sl += absf(Game.ground_height(a.x, a.z - 22.0) - a.y) * 0.3
			if sl < eb:
				eb = sl
				at = a
	at.y = Game.ground_height(at.x, at.z) + 0.3
	pl.respawn(at)
	await _w(5.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	Game.profile["mastery"] = {}
	for k in Mastery.KEYS:
		Game.profile["mastery"][k] = 60.0
	Mastery.refresh_level(Game.profile)
	pl.max_chakra = 99999.0
	cam = Camera3D.new()
	cam.fov = 60.0
	cam.far = 3000.0
	main.add_child(cam)
	DirAccess.make_dir_recursive_absolute(OUT)
	var ids: Array = HEPSI if OS.get_environment("KK") == "" else Array(OS.get_environment("KK").split(","))
	var fw := Vector3(0, 0, -1)
	for id in ids:
		if not id in Game.profile["learned"]:
			Game.profile["learned"].append(id)
		pl.respawn(at)
		pl.facing = 0.0
		pl.yaw = 0.0
		pl.max_hp = 1e7
		pl.hp = 1e7
		pl.chakra = pl.max_chakra
		var d = LazyFx.g("TrainingDummy").new()
		d.max_hp = 1e9
		d.hp = 1e9
		get_tree().current_scene.add_child(d)
		var dp: Vector3 = at + fw * 20.0
		d.global_position = Vector3(dp.x, Game.ground_height(dp.x, dp.z), dp.z)
		pl.combat.lock_target = d
		pl.combat.cooldowns.clear()
		if id == "kuchiyose_edo_tensei":   # beden yuvası: güçlü bir rakibin DNA'sı tabuta atanır ve kurbanla kabı bağlanır
			var ET = LazyFx.g("EdoTensei")
			var e := Enemy.new()
			e.setup(Enemy.archetype("rogue", 3))
			main.actors.add_child(e)
			e.global_position = at + Vector3(30, 0, 30)
			await _w(0.3)
			ET.add_dna(e)
			var dna: Array = ET.data()["dna"]
			print("KK edo dna=%d yuva=%s" % [dna.size(), str(ET.assigned())])
			if not dna.is_empty():
				ET.assign(0, int(dna[-1]["id"]))
				ET.bind(int(dna[-1]["id"]))
			e.queue_free()
		await _w(0.5)
		Hud.close_dialog()
		cam.current = true
		var g: Vector3 = at + fw * 5.0
		if id == "kuchiyose_edo_tensei":
			cam.global_position = at + fw * 13.0 + Vector3(4.0, 3.0, 0)
			cam.look_at(at + fw * 4.0 + Vector3.UP * 1.4)
		elif id.contains("rashomon"):   # iblis yüzü hedefe bakar: hedefin yanından geriye
			cam.global_position = at + fw * (24.0 if id != "kuchiyose_rashomon" else 19.0) + Vector3(5.0, 5.0, 0)
			cam.look_at(g + fw * (1.5 if id != "kuchiyose_rashomon" else 0.0) + Vector3.UP * 6.0)
		else:
			cam.global_position = at + Vector3(14.0, 7.0, -4.0)
			cam.look_at(at + fw * 8.0 + Vector3.UP * 2.0)
		pl.combat.begin_cast(id)
		var ca = pl.get_node_or_null("CastAnim")
		var r: bool = ca != null and ca.jid == id and not ca.is_queued_for_deletion()
		if not r and PathJutsu.get_pinst() and PathJutsu.get_pinst().has_method("p_" + id):   # şart bu karakterde yok: işleyişi doğrudan dene
			ca = CastAnim.play(pl, id)
			ca._track = false
			var pd: WeakRef = weakref(d)
			get_tree().create_timer(ca.release_t).timeout.connect(func():
				if pd.get_ref() != null: PathJutsu.get_pinst().call("p_" + id, pl, pd.get_ref()))
		var rel: float = ca.release_t if ca != null else 0.6
		var an := [rel + 0.15, rel + 0.5, rel + 1.0, rel + 1.8, rel + 3.0]
		var t := 0.0
		var son := Time.get_ticks_usec()
		var mx := 0.0
		var mx_t := 0.0
		var i := 0
		while t < rel + 3.4:
			await get_tree().process_frame
			var n := Time.get_ticks_usec()
			var dt := (n - son) / 1000.0
			if dt > mx:
				mx = dt
				mx_t = t
			son = n
			t += get_process_delta_time()
			if i < an.size() and t >= float(an[i]):
				Hud.close_dialog()
				await RenderingServer.frame_post_draw
				var im := get_viewport().get_texture().get_image()
				im.resize(1280, 690)
				im.save_jpg("%s%s_%d.jpg" % [OUT, id, i], 0.9)
				i += 1
				son = Time.get_ticks_usec()
		print("KK %s atis=%s en_uzun_kare=%.0f ms (t=%.2f)" % [id, str(r), mx, mx_t])
		d.queue_free()
		for s in get_tree().current_scene.get_children():
			if s is Summon:
				s.queue_free()
		await _w(1.5)
	print("KK bitti")
	get_tree().quit()
