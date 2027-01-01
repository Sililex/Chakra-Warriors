extends "res://tests/dbg_kmod.gd"
## Sekiz Kapı görünüşü + kademe komboları. G="3,6,7,8", VID=1: kombo 60 kare/sn; NPC=1: düşmanda aynı görünüş / kombo
func _ready() -> void:
	process_priority = 200
	await get_tree().process_frame
	main.shot_dir = "D:/Naruto 3D Game/_tmp/mod/oyun"
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "konoha", "element": "katon", "hair_style": "s1", "hair": Color(0.08, 0.08, 0.09), "top": Color(0.16, 0.36, 0.2), "pants": Color(0.16, 0.34, 0.2), "eye": Color(0.15, 0.15, 0.15)}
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
	for gs in OS.get_environment("G").split(","):
		var g := int(gs)
		pl.hp = pl.max_hp
		pl.global_position = Vector3(yer.x, Game.ground_height(yer.x, yer.z) + 0.05, yer.z)
		var cf: Vector3 = pl.cam_forward()
		pl.facing = atan2(-cf.x, -cf.z)
		_k = [25.0, 4.6, 1.5, 1.15]
		await _w(0.3)
		var t_once := await _gpu()
		M.gates = g
		M._gate_look(g)
		M._gate_burst(g)
		if vid:
			_n = 0
			for _i in 100:
				await get_tree().process_frame
				await _yaz(g)
		else:
			await _w(0.35)
			await main.shot("kp_%d_a1" % g)
			await _w(0.3 if g < 8 else 0.65)
			await main.shot("kp_%d_acilis" % g)
			print("KP goz %s %s" % [pl.model.eye_mat, pl.model.eye_mat.get_shader_parameter("kapi_ak") if pl.model.eye_mat else ""])
			await _w(1.6)
			await main.shot("kp_%d_on" % g)
			print("KP %d GPU ms once=%.2f acik=%.2f" % [g, t_once, await _gpu()])
			_k = [200.0, 4.6, 1.5, 1.15]
			await _w(0.2)
			await main.shot("kp_%d_arka" % g)
			_k = [12.0, 1.3, 1.15, 1.42]
			await _w(0.2)
			await main.shot("kp_%d_yuz" % g)
			_k = [80.0, 5.0, 1.4, 1.05]
			_tus("forward", true)
			_tus("dash", true)
			await _w(0.7)
			await main.shot("kp_%d_kosu" % g)
			_tus("forward", false)
			_tus("dash", false)
			await _w(0.4)
		pl.global_position = Vector3(yer.x, Game.ground_height(yer.x, yer.z) + 0.05, yer.z)
		await _kombo(g, vid)
	if OS.get_environment("NPC") != "":
		var e = _kukla(3.0)
		await _w(0.3)
		e.set_meta("gates", 6)
		e.set_meta("gates_until", Game.now() + 2.0)
		LazyFx.g("KapiGorunum").kur(e)
		await _w(0.6)
		var kg = LazyFx.g("KapiGorunum").bul(e)
		print("KP NPC stil=%s gorunum=%s parca=%d" % [LazyFx.g("Modes").npc_style(e), kg != null, (kg.st["nodes"] as Array).size() if kg else 0])
		await _w(2.6)
		print("KP NPC bitince gorunum=%s stil='%s'" % [LazyFx.g("KapiGorunum").bul(e) != null, LazyFx.g("Modes").npc_style(e)])
	M.gates = 0
	M._gate_look(0)
	await _w(1.2)
	print("KP kapaninca gorunum=%s goz=%s" % [LazyFx.g("KapiGorunum").bul(pl) != null, pl.model.eye_mat.get_shader_parameter("kapi_ak")])
	get_tree().quit()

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
	get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/mod/kv/kap%d_%03d.jpg" % [g, _n], 0.92)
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
			print("KP %d adim=%d stil=%s hasar=%.1f an=%.2f" % [g, C.step, C.style_id, v0 - e.hp, sn - ilk])
			if not vid:
				await main.shot("kp_%d_k%d" % [g, C.step])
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
