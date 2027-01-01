extends Node
## Menülerin hızı: ana menü, karakter yaratıcı, oyun içi sekmeler, haritalar. Açılış süresi (çağrı + ilk karelerin en uzunu) ve açıkken FPS.
var main: Node
var vrid: RID


func _bekle(s: float) -> void:
	await get_tree().create_timer(s, true).timeout


func _olc(sn: float) -> String:
	Engine.max_fps = 0
	if DisplayServer.window_get_vsync_mode() != DisplayServer.VSYNC_DISABLED:
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var t0 := Time.get_ticks_usec()
	var son := t0
	var ks: Array = []
	var gpu := 0.0
	var cpu := 0.0
	while Time.get_ticks_usec() - t0 < int(sn * 1000000.0):
		await get_tree().process_frame
		var s := Time.get_ticks_usec()
		ks.append((s - son) / 1000.0)
		son = s
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(vrid)
		cpu += RenderingServer.viewport_get_measured_render_time_cpu(vrid)
	var n := maxf(1.0, ks.size())
	var en: float = ks.max()
	ks.sort()
	return "fps=%.0f orta=%.1f kötü%%5=%.1f en_uzun=%.0f kart=%.1f çizim=%.1f çağrı=%d üçgen=%.1fM" % [n / ((son - t0) / 1000000.0), ks[ks.size() / 2],
		ks[int(ks.size() * 0.95)], en, gpu / n, cpu / n, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
		Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000000.0]


func _ac(ad: String, is_: Callable, ac_sn := 2.0) -> void:
	var t0 := Time.get_ticks_usec()
	is_.call()
	var c := (Time.get_ticks_usec() - t0) / 1000.0
	var en := 0.0
	var son := Time.get_ticks_usec()
	for i in 25:
		await get_tree().process_frame
		var s := Time.get_ticks_usec()
		en = maxf(en, (s - son) / 1000.0)
		son = s
	print("MENU %s açılış=%.0f ms, sonraki en uzun kare=%.0f ms | %s" % [ad, c, en, await _olc(ac_sn)])
	if OS.get_environment("OUT") != "":
		get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/menu_" + ad + ".png")


## kamera ağır ağır dönerken art arda kareler: yaprak / gölge / ince çizgi titremesi gözle denetlenir (1:1 kesit)
func _titreme() -> void:
	WorldDay.auto = false
	main.world.env.time_of_day = 0.42
	await _bekle(1.5)
	for y in [20.0, 200.0]:
		var ks: Array = []
		for i in 16:
			main.player.yaw = y + i * 0.12
			await RenderingServer.frame_post_draw
			if i >= 10:
				ks.append(get_viewport().get_texture().get_image())
		for i in ks.size():
			(ks[i] as Image).save_png(OS.get_environment("OUT") + "/titreme_%d_%d.png" % [int(y), i])


func _gir() -> void:
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.1),
		"top": Color(0.15, 0.2, 0.33), "top2": Color(0.15, 0.15, 0.17), "pants": Color(0.15, 0.15, 0.17), "top_style": "ceket", "pants_style": "ninja", "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	await main._start_new_game()
	await _bekle(8.0)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		Interiors.inst.exit()
		await _bekle(2.0)


func _betik(ad: String) -> void:
	var pf := {}
	Engine.set_meta("pf", pf)
	var kf := Engine.get_process_frames()
	var ff := Engine.get_physics_frames()
	var o := await _olc(4.0)
	Engine.remove_meta("pf")
	kf = Engine.get_process_frames() - kf
	ff = Engine.get_physics_frames() - ff
	var ps := pf.keys()
	ps.sort_custom(func(a, b): return pf[a] > pf[b])
	var kisi := 0
	var yakin := 0
	var gorunen := 0
	var turler := {}
	var cp := get_viewport().get_camera_3d().global_position
	for n in get_tree().root.find_children("*", "CharacterBody3D", true, false):
		kisi += 1
		var u: float = cp.distance_to((n as Node3D).global_position)
		if u < 90.0:
			yakin += 1
		var sc := (n.get_script() as Script).resource_path.get_file() if n.get_script() else "?"
		turler[sc] = int(turler.get(sc, 0)) + 1
	print("BETIK %s | %s | %d kare %d fizik | kişi=%d yakın=%d %s | yer=%s" % [ad, o, kf, ff, kisi, yakin, turler, Game.player.global_position.round()])
	for q in ps.slice(0, 16):
		print("BETIK    %-24s %.3f ms/kare" % [q, pf[q] / 1000.0 / kf])


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	print("MENU acilis_sn=%.1f" % (Time.get_ticks_msec() / 1000.0))
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, true)
	DisplayServer.window_set_size(Vector2i(2560, 1440))
	Game.perf_uncap = true
	vrid = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vrid, true)
	if OS.get_environment("BETIK") != "":   # normal yoldan giriş + betik dökümü (_tmp/instr.py sarılıyken)
		main.to_main_menu()
		await _bekle(2.0)
		main.start_creator(3)
		await _bekle(1.0)
		await _gir()
		for k in 5:
			await _betik("giriş+%d sn" % (k * 12))
			await _bekle(8.0)
		get_tree().quit()
		return
	await _ac("ana", func(): main.to_main_menu(), 6.0)
	await _ac("ana_sonra", func(): pass, 6.0)
	main._menu_view(false)
	await _ac("ana_kisa_gorus", func(): pass, 4.0)
	await _ac("kayit_sec", func(): Menus.slot_select(main, true))
	await _ac("yaratici", func(): main.start_creator(3), 4.0)
	await _gir()
	await _ac("oyun", func(): pass)
	for tur in ["1", "2"]:   # ikinci açılış: önbellek dolu
		for s in ["inv", "wardrobe", "jutsu", "skills", "missions", "relations", "family", "modes", "eyes", "paths", "team", "clan", "beasts", "summons"]:
			await _ac(s + tur, func(): Menus.ninja_menu(main, s), 0.6)
		await _ac("bolge_harita" + tur, func(): Menus.region_map(main), 0.6)
		await _ac("dunya_harita" + tur, func(): Menus.world_map(main), 0.6)
		await _ac("durdur" + tur, func(): Menus.pause(main), 0.6)
		await _ac("ayarlar" + tur, func(): Menus.settings(func(): Menus.pause(main)), 0.6)
		await _ac("kontroller" + tur, func(): Menus.controls(func(): Menus.pause(main)), 0.6)
	await _ac("oyuna_donus", func(): main.resume())
	await _titreme()
	get_tree().quit()
