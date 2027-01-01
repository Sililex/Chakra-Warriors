extends Node
## Toplu Katon denemesi: ID=a,b,c her teknik için önce ölçüm atışı (görüntüsüz: en uzun kare), sonra iki açıdan kare çeken atışlar.
## CIK=klasör. Basar: KH <id> atis=.. hasar=.. fps=.. enuzun=.. | DUSMAN=1: aynı tekniği düşman oyuncuya atar.
var main: Node
var pl: Node3D
const AN := {"katon_onidoro": [0.5, 1.3, 1.9, 2.4, 3.0], "katon_goka_senpu": [0.6, 1.2, 1.8, 2.6, 3.4], "katon_hobaku_en": [0.4, 0.8, 1.2, 1.8, 2.6], "katon_bakufu_ranbu": [0.8, 1.4, 2.0, 2.6, 3.4], "kuchiyose_edo_tensei": [0.9, 1.6, 2.2, 2.8, 3.5], "kuchiyose_rashomon": [0.6, 1.2, 1.9, 2.7, 3.5], "kuchiyose_sanju_rashomon": [0.6, 1.2, 1.9, 2.7, 3.5], "kuchiyose_goju_rashomon": [0.6, 1.2, 1.9, 2.7, 3.5]}


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _e(k: String, v: String) -> String:
	return OS.get_environment(k) if OS.get_environment(k) != "" else v


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": _e("KLAN", "none"), "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	pl = main.player
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = float(_e("SAAT", "0.42"))
	var at := Vector3.ZERO
	var eb := 1e9
	for oz in [500.0, 700.0, 900.0, 1100.0, 1400.0]:   # açık alanların en düzü: yapan ile hedef arası da düz (eğimli kenarda duruş bozuk görünüyordu)
		var q: Vector3 = Missions.open_ground(pl.global_position + Vector3(0, 0, oz), 80.0)
		for i in 60:
			var a := q + Vector3(randf_range(-12, 12), 0, randf_range(-12, 12))
			a.y = Game.ground_height(a.x, a.z)
			var s := 0.0
			for k in 8:
				s = maxf(s, absf(Game.ground_height(a.x + sin(k * 0.785) * 2.5, a.z + cos(k * 0.785) * 2.5) - a.y))
			s += absf(Game.ground_height(a.x, a.z - 12.0) - a.y) * 0.3
			if s < eb:
				eb = s
				at = a
	print("KH yer ", at, " egim ", eb)
	at.y = Game.ground_height(at.x, at.z) + 0.3
	pl.respawn(at)
	await _w(4.0)
	for dn in 12:   # yapan ile hedef arasında ağaç / kaya olmasın (Endan ağaca çarpıp hasar 0 ölçülüyordu)
		var sp := pl.get_world_3d().direct_space_state
		var hh := {}
		for yx in [-1.0, 0.0, 1.0]:
			if hh.is_empty():
				hh = sp.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3(yx, 1.4, -0.8), at + Vector3(yx, 1.4, -16.0), 1))
		if hh.is_empty():
			break
		print("KH engel ", hh["position"], " kaydir")
		at += Vector3(7.0, 0, 0)
		at.y = Game.ground_height(at.x, at.z) + 0.3
		pl.respawn(at)
		await _w(1.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	Game.profile["mastery"] = {}
	for k in Mastery.KEYS:
		Game.profile["mastery"][k] = 60.0
	Mastery.refresh_level(Game.profile)
	pl.max_chakra = 99999.0
	if _e("ISIT", "") != "":   # oyundaki gibi: gölgelendiriciler önceden ısınır (menü / yükleme ekranı)
		var SW = load("res://scripts/combat/shader_warm.gd")
		SW.done = false
		SW.fast = true
		SW.start(main)
		var t0 := Time.get_ticks_msec()
		while SW.busy() and Time.get_ticks_msec() - t0 < 150000:
			await get_tree().process_frame
		SW.fast = false
		print("KH isitma ", Time.get_ticks_msec() - t0, " ms")
	var cam := Camera3D.new()
	cam.fov = 60.0
	main.add_child(cam)
	var fw := Vector3(0, 0, -1)
	var cik := _e("CIK", "../_tmp/katon/hepsi")
	DirAccess.make_dir_recursive_absolute(cik)
	for id in _e("ID", "").split(","):
		if not id in Game.profile["learned"]:
			Game.profile["learned"].append(id)
		var uz := 2.6 if id in ["katon_tenro", "katon_goka_tenro"] else float(_e("UZ", "12"))
		for tur in _e("TUR", "olc,yakin,arka,yan").split(","):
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
			var dp := at + fw * uz
			d.global_position = Vector3(dp.x, Game.ground_height(dp.x, dp.z), dp.z)
			pl.combat.lock_target = d
			pl.combat.cooldowns.clear()
			await _w(0.5)
			Hud.close_dialog()
			cam.current = tur != "olc"
			var p0: Vector3 = at
			if tur == "arka":
				cam.global_position = p0 + Vector3(2.4, 3.2, 5.5)
				cam.look_at(p0 + fw * uz * 0.7 + Vector3.UP * 1.8)
			elif tur == "yan":
				cam.global_position = p0 + fw * uz * 0.55 + Vector3(maxf(6.0, uz * 1.15), 3.2, 1.0)
				cam.look_at(p0 + fw * uz * 0.6 + Vector3.UP * 2.0)
			var hp0: float = d.hp
			if tur == "yakin":
				cam.global_position = p0 + Vector3(2.3, 1.5, -1.7)
				cam.look_at(p0 + Vector3(0, 0.95, -0.35))
			pl.combat.begin_cast(id)
			var ca = pl.get_node_or_null("CastAnim")
			var r: bool = ca != null and ca.jid == id and not ca.is_queued_for_deletion()
			var zor := false
			if not r and PathJutsu.get_pinst() and PathJutsu.get_pinst().has_method("p_" + id):   # şartı bu karakterde yok: görünüşü doğrudan dene
				ca = CastAnim.play(pl, id)
				ca._track = false
				var pd: WeakRef = weakref(d)
				get_tree().create_timer(ca.release_t).timeout.connect(func():
					if pd.get_ref() != null: PathJutsu.get_pinst().call("p_" + id, pl, pd.get_ref()))
				zor = true
			var t := 0.0
			var l: Array = []
			var son := Time.get_ticks_usec()
			var an: Array = AN.get(id, [0.45, 0.8, 1.15, 1.6, 2.3])
			if tur == "yakin" and ca != null:   # hazırlık ortası, son an, bırakış, bırakış sonrası, toparlanma
				var h: float = ca.release_t - ca.seal_end
				an = [ca.seal_end + h * 0.45, ca.release_t - 0.06, ca.release_t + 0.05, ca.release_t + 0.3, ca.total_t - 0.1]
			var i := 0
			while t < 3.8:
				await get_tree().process_frame
				t += get_process_delta_time()
				var n := Time.get_ticks_usec()
				l.append((n - son) / 1000.0)
				son = n
				if tur == "yakin" and _e("YURU", "") != "":
					pl.velocity = Vector3(0, pl.velocity.y, -3.0)
				if tur != "olc" and i < an.size() and t >= float(an[i]):
					Hud.close_dialog()   # ustalıkla açılan "Yeni Chakra Doğası" penceresi kareyi örtmesin
					await RenderingServer.frame_post_draw
					var im := get_viewport().get_texture().get_image()
					im.resize(960, 518)
					im.save_jpg("%s/%s_%s_%d.jpg" % [cik, id, tur, i], 0.9)
					i += 1
			l.sort()
			if tur == "olc":
				print("KH %s atis=%s zorla=%s hasar=%.0f fps=%.0f p99=%.1f enuzun=%.1f" % [id, str(r), str(zor), hp0 - d.hp, l.size() / 3.8, l[int(l.size() * 0.99)], l[-1]])
			d.queue_free()
			await _w(0.8)
	print("KH bitti")
	get_tree().quit()
