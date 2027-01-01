extends "res://tests/dbg_fps_uc.gd"
## On kişilik dövüşte kare süresinin payları: parçalar tek tek durdurulur, her birinin yanında taze normal ölçüm

var L: Array = []

func _m(sn := 1.6) -> float:   # ortalama kare süresi (ms)
	var t0 := Time.get_ticks_usec()
	var n := 0
	while Time.get_ticks_usec() - t0 < sn * 1000000.0:
		await get_tree().process_frame
		n += 1
	return (Time.get_ticks_usec() - t0) / 1000.0 / n


func _dene(ad: String, ac: Callable, kapa: Callable) -> void:
	var a: float = await _m()
	ac.call()
	await get_tree().create_timer(0.3).timeout
	var b: float = await _m()
	kapa.call()
	await get_tree().create_timer(0.3).timeout
	var c: float = await _m()
	var nrm := (a + c) * 0.5
	print("PAY %-22s normal %.1f FPS  kapali %.1f FPS  kazanc %.1f ms" % [ad, 1000.0 / nrm, 1000.0 / b, nrm - b])


func _ready() -> void:
	get_tree().create_timer(170.0, true, false, true).timeout.connect(func(): print("PAY bekci"); get_tree().quit())
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "top": Color(0.9, 0.45, 0.1), "bottom": Color(0.15, 0.17, 0.2), "skin": Color(0.95, 0.8, 0.66), "eye": Color(0.2, 0.4, 0.9), "age": "adult"}
	main._start_new_game()
	await get_tree().create_timer(2.0).timeout
	while main.loading != null:
		await get_tree().create_timer(0.3).timeout
	await get_tree().create_timer(6.0).timeout
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	Cheats.weather = "clear"
	Game.perf_uncap = true
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	main.world.env.time_of_day = 0.45
	var O: Vector3 = Game.konoha_bl.O
	var at: Vector3 = Missions.open_ground(O + Vector3(60, 0, 1100), 10.0)
	var pl = main.player
	pl.respawn(at + Vector3.UP * 0.5)
	pl.set("max_hp", 1e7)
	pl.set("hp", 1e7)
	await get_tree().create_timer(4.0).timeout
	print("PAY dusmansiz %.1f FPS" % (1000.0 / await _m(2.5)))
	for i in 10:
		var e := Enemy.new()
		var a = Enemy.archetype("rogue" if i % 2 == 0 else "bandit", i)
		a["respawn"] = false
		a["hp"] = 1e6
		e.setup(a)
		get_tree().current_scene.add_child(e)
		e.global_position = Missions.open_ground(at + Vector3(cos(i * 0.63), 0, sin(i * 0.63)) * 7.0, 4.0)
		e.target = pl
		L.append(e)
	await get_tree().create_timer(7.0).timeout
	var hep := func(f: Callable) -> void:
		for e in L:
			if is_instance_valid(e):
				f.call(e)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	print("PAY sinir max_fps ", Engine.max_fps, " vsync ", DisplayServer.window_get_vsync_mode(), " is parcacigi ", OS.get_processor_count())
	var canli := 0
	for e in L:
		var m = e.model
		if m._thr_live:
			canli += 1
		var kim := []
		for ch in m.find_children("*", "", true, false):
			if ch.get_script() != null and not (ch is SkeletonModifier3D) and (ch.has_method("_process") or ch.has_method("_physics_process")):
				kim.append(String(ch.name) + ":" + String(ch.get_script().resource_path).get_file())
		var mod: Array = m.skel.find_children("*", "SkeletonModifier3D", true, false)
		var kose := 0
		var ag := 0
		for mi in m.find_children("*", "MeshInstance3D", true, false):
			if mi.mesh != null and mi.is_visible_in_tree():
				ag += 1
				for s in mi.mesh.get_surface_count():
					kose += (mi.mesh as Mesh).surface_get_array_len(s) if mi.mesh is ArrayMesh else 0
		print("PAY MODEL %s canli %s engel %s lod %d kemik %d katman %d ag %d kose %d kim %s" % [e.name, m._thr_live, m._thr_block, m._lod, m.skel.get_bone_count(), mod.size(), ag, kose, ",".join(kim.slice(0, 6))])
	print("PAY is parcaciginda ", canli, " / ", L.size())
	var DG = load("res://scripts/actors/dangle.gd")
	await _dene("sarkan kumas", func(): DG.off = true, func(): DG.off = false)
	await _dene("animasyon", func(): hep.call(func(e): e.model.anim.process_mode = Node.PROCESS_MODE_DISABLED), func(): hep.call(func(e): e.model.anim.process_mode = Node.PROCESS_MODE_INHERIT))
	await _dene("iskelet", func(): hep.call(func(e): e.model.skel.process_mode = Node.PROCESS_MODE_DISABLED), func(): hep.call(func(e): e.model.skel.process_mode = Node.PROCESS_MODE_INHERIT))
	await _dene("model betigi", func(): hep.call(func(e): e.model.set_process(false)), func(): hep.call(func(e): e.model.set_process(true)))
	await _dene("model gorunmez", func(): hep.call(func(e): e.model.visible = false), func(): hep.call(func(e): e.model.visible = true))
	await _dene("tek cekirdek", func(): Game.settings["multicore"] = false, func(): Game.settings["multicore"] = true)
	await _dene("fizik/yapay zeka", func(): hep.call(func(e): e.set_physics_process(false)), func(): hep.call(func(e): e.set_physics_process(true)))
	hep.call(func(e): e.queue_free())
	await get_tree().create_timer(1.5).timeout
	print("PAY dusmanlar silindi %.1f FPS" % (1000.0 / await _m(2.5)))
	print("PAY bitti")
	get_tree().quit()


func _gunes(on: bool) -> void:
	for l in main.world.find_children("*", "DirectionalLight3D", true, false):
		l.shadow_enabled = on


func _gor(ad: String, on: bool) -> void:
	var n = main.world.get_node_or_null(ad)
	if n:
		n.visible = on
