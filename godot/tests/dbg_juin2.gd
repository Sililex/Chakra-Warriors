extends "res://tests/dbg_kmod.gd"
## Sekiz Kapı görünüşü + kademe komboları. G="3,6,7,8", VID=1: kombo 60 kare/sn; NPC=1: düşmanda aynı görünüş / kombo
func _ready() -> void:
	process_priority = 200
	await get_tree().process_frame
	main.shot_dir = "D:/Naruto 3D Game/_tmp/mod/oyun"
	main.creator_state = {"slot": 3, "name": "Test", "gender": OS.get_environment("CIN") if OS.get_environment("CIN") != "" else "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "konoha", "element": "katon", "hair_style": "s1", "hair": Color(0.08, 0.08, 0.09), "top": Color(0.16, 0.36, 0.2), "pants": Color(0.16, 0.34, 0.2), "eye": Color(0.15, 0.15, 0.15)}
	main._start_new_game()
	pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(3.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	main.world.env.time_of_day = 0.42
	cc = Camera3D.new()
	main.add_child(cc)
	cc.fov = 38.0
	cc.make_current()
	pl.max_hp = 5000.0
	var M = pl.combat.modes
	var vid := OS.get_environment("VID") != ""
	var yer: Vector3 = pl.global_position + pl.cam_forward() * 11.0
	process_mode = Node.PROCESS_MODE_ALWAYS
	for j in ["ten_no_juin", "juin_ni_no_dankai"]:
		if not j in Game.profile["learned"]:
			(Game.profile["learned"] as Array).append(j)
	var Ma = LazyFx.g("Mastery")
	for u in Ma.NAMES:
		if not Game.profile.has("mastery"):
			Game.profile["mastery"] = {}
		Game.profile["mastery"][u] = 90.0
	print("KP kilit='%s' ustalik='%s' guc=%s" % [LazyFx.g("Modes").lock_reason("juin_ni_no_dankai"), Ma.cast_check(Game.profile, Data.jutsu["juin_ni_no_dankai"]), Ma.power(Game.profile)])
	Game.profile["level"] = 200
	pl.max_chakra = 9000.0
	for f in OS.get_environment("F").split(",", false):
		var g: int = ["kanat", "boynuz", "kaya", "orumcek", "kemik"].find(f)
		pl.hp = pl.max_hp
		pl.chakra = pl.max_chakra
		pl.global_position = Vector3(yer.x, Game.ground_height(yer.x, yer.z) + 0.05, yer.z)
		var cf: Vector3 = pl.cam_forward()
		pl.facing = atan2(-cf.x, -cf.z)
		_k = [25.0, 4.8, 1.5, 1.15]
		await _w(0.3)
		var t_once := await _gpu()
		pl.combat.cooldowns.clear()
		var ch0: float = pl.chakra
		pl.combat.begin_cast("juin_ni_no_dankai")
		await get_tree().create_timer(0.4).timeout
		print("KP liste acik=%s duraklat=%s chakra_gitti=%.0f aksiyon='%s'" % [is_instance_valid(Game.get_meta("juin_secim_acik")) if Game.has_meta("juin_secim_acik") else false, get_tree().paused, ch0 - pl.chakra, pl.combat.action])
		if not vid:
			await main.shot("ju_liste")
		if g == 0 and not vid:   # vazgeç: bedel yok
			_tusk(KEY_ESCAPE)
			await get_tree().create_timer(0.3).timeout
			print("KP esc: duraklat=%s chakra_gitti=%.0f aksiyon='%s'" % [get_tree().paused, ch0 - pl.chakra, pl.combat.action])
			pl.combat.begin_cast("juin_ni_no_dankai")
			await get_tree().create_timer(0.3).timeout
		_tusk(KEY_1 + g)
		await get_tree().create_timer(0.1).timeout
		print("KP secim=%s duraklat=%s aksiyon='%s' chakra_gitti=%.0f" % [Game.profile.get("juin_form"), get_tree().paused, pl.combat.action, ch0 - pl.chakra])
		_n = 0
		for _i in 400:
			if pl.has_meta("juin_bicim"):
				break
			await get_tree().process_frame
			if vid:
				await _yaz(g)
		print("KP bicim=%s" % [pl.get_meta("juin_bicim", "YOK")])
		if vid:
			for _i in 150:
				await get_tree().process_frame
				await _yaz(g)
		else:
			await _w(0.5)
			await main.shot("ju_%d_a1" % g)
			await _w(0.45)
			await main.shot("ju_%d_a2" % g)
			await _w(1.6)
			if g == 0:
				pl.global_position.y += 6.0
				pl.start_flight("juin", {"drain": 0.0, "speed": 18.0, "dur": 20.0, "name": "Lanetli Mühür kanatları"})
				for uu in 3:
					await _w(0.35)
					print("KP ucuyor %s klip %s" % [pl.is_flying(), pl.get_meta("juin_par")[0].klip])
					await main.shot("ju_%d_ucus%d" % [g, uu])
				pl.stop_flight()
				await _w(1.5)
				pl.combat.action = "guard"
				await get_tree().create_timer(0.12).timeout
				print("KP siper klip %s" % pl.get_meta("juin_par")[0].klip)
				await main.shot("ju_%d_siper" % g)
				pl.combat.action = ""
				pl.stop_flight()
				await _w(1.0)
				pl.global_position = Vector3(yer.x, Game.ground_height(yer.x, yer.z) + 0.05, yer.z)
				await _w(0.8)
			await main.shot("ju_%d_on" % g)
			print("KP %s stil=%s GPU ms once=%.2f acik=%.2f" % [f, LazyFx.g("Modes").player_style(), t_once, await _gpu()])
			_k = [200.0, 4.8, 1.5, 1.15]
			await _w(0.2)
			await main.shot("ju_%d_arka" % g)
			_k = [20.0, 1.5, 1.15, 1.42]
			await _w(0.2)
			await main.shot("ju_%d_yuz" % g)
		if pl.is_flying():
			pl.stop_flight()
			await _w(0.8)
		pl.global_position = Vector3(yer.x, Game.ground_height(yer.x, yer.z) + 0.05, yer.z)
		await _kombo(g, vid)
		pl.combat.lock_target = null
		pl.set_meta("juin2_until", 0.0)
		LazyFx.g("Modes")._close("juin_ni_no_dankai") if OS.get_environment("KAPA") != "" else Buffs.remove("juin2")
		await _w(2.2)
		print("KP kapaninca meta=%s parca=%s stil='%s'" % [pl.has_meta("juin_bicim"), pl.has_meta("juin_par"), LazyFx.g("Modes").player_style()])
		pl.remove_meta("juin2_until")
		LazyFx.g("Modes").reset_state()
	if OS.get_environment("NPC") != "":
		var e = _kukla(3.0)
		await _w(0.3)
		if OS.get_environment("NPC") == "kaguya":
			e.arch["clan"] = "kaguya"
		LazyFx.g("YilanYoluV2B").juin_ni_no_dankai(PathJutsu.get_pinst(), e, pl)
		await _w(2.2)
		_k = [200.0, 5.5, 1.5, 1.15]
		await _w(0.2)
		await main.shot("ju_npc")
		print("KP NPC stil=%s parca=%d hazir=%s" % [LazyFx.g("Modes").npc_style(e), (e.get_meta("juin_par", []) as Array).size(), preload("res://scripts/combat/tai_styles.gd").has(LazyFx.g("Modes").npc_style(e))])
		pl.set_meta("juin1_until", 0.0)
		LazyFx.g("YilanYoluV2B").ten_no_juin(PathJutsu.get_pinst(), pl, null)
		_k = [25.0, 3.4, 1.5, 1.15]
		await _w(0.45)
		await main.shot("ju_1a")
		await _w(0.45)
		await main.shot("ju_1b")
	if OS.get_environment("NPC") == "kaguya":
		Buffs.add("juin1", 60.0, {})
		Game.profile["seishingan_left"] = 2
		var S = load("res://scripts/combat/fx/seishingan_fx.gd")
		pl.remove_meta("juin2_until")
		S.use(pl)
		await get_tree().create_timer(0.4).timeout
		print("KP hap: duraklat=%s kalan=%s" % [get_tree().paused, S.left()])
		_tusk(KEY_4)
		await _w(5.0)
		print("KP hap sonra: bicim=%s kalan=%s stil=%s" % [pl.get_meta("juin_bicim", "YOK"), S.left(), LazyFx.g("Modes").player_style()])
	get_tree().quit()

func _tusk(k: int) -> void:
	var e := InputEventKey.new()
	e.keycode = k
	e.physical_keycode = k
	e.pressed = true
	Input.parse_input_event(e)

var _n := 0
func _gpu() -> float:
	var v := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(v, true)
	var t := 0.0
	for i in 50:
		await get_tree().process_frame
		if i >= 10:
			t += RenderingServer.viewport_get_measured_render_time_gpu(v)
	return t / 40.0

func _yaz(g: int) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/mod/kv/ju%d_%03d.jpg" % [g, _n], 0.92)
	_n += 1

func _kombo(g: int, vid: bool) -> void:
	var e = _kukla(1.5)
	pl.combat.lock_target = e
	await _w(0.15)
	e.set_physics_process(false)
	_k = [78.0, 4.6, 1.45, 1.05]
	var C = pl.combat
	var gor := {}
	var bas := 0
	var sn := 0.0
	var ilk := -1.0
	while sn < 7.0:
		if bas % 8 == 0:
			_tus("attack", true)
		elif bas % 8 == 3:
			_tus("attack", false)
		bas += 1
		var v0: float = e.hp
		await get_tree().process_frame
		sn += get_process_delta_time()
		if C.action != "attack":
			e.global_position = e.global_position.lerp(pl.global_position + pl.face_dir() * 1.5, 0.2)
		if vid:
			await _yaz(g)
		if e.hp < v0 - 0.01 and not gor.has(C.step):
			gor[C.step] = true
			if ilk < 0.0:
				ilk = sn
			for w in pl.get_meta("juin_par", []):
				if "matkap" in w:
					print("KP matkap ad=%s t=%.2f mk=%.2f gor=%s boy=%s yer=%s el=%s" % [w.ov.key_anim.get("ad", "?"), w.ov.key_t, w.mk, w.matkap.is_visible_in_tree(), w.matkap.scale, w.matkap.global_position - pl.global_position, w.bicak[1].global_position - pl.global_position])
			print("KP %d adim=%d stil=%s hasar=%.1f an=%.2f" % [g, C.step, C.style_id, v0 - e.hp, sn - ilk])
			if not vid:
				await main.shot("ju_%d_k%d" % [g, C.step])
			if C.step >= C.son_adim():
				if vid:
					for _i in 40:
						await get_tree().process_frame
						await _yaz(g)
				break
	_tus("attack", false)
	print("KP %d vurus=%d/%d" % [g, gor.size(), C.son_adim() + 1])
	e.queue_free()
	await _w(0.6)
