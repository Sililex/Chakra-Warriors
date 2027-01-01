extends Node
## Yeni arayüz + gece ışıkları, oyuncunun kendi ayarında: gündüz HUD, dövüş HUD'u, menüler, gece sokakta yürüyüş (ışık seçimi sabit mi),
## zifiri, Konoha mezarlığı. BOLUM=hud,menu,gece,zifiri,mezar  -> _tmp/arayuz/*.jpg
var main: Node


func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout


func _kare(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/arayuz/%s.jpg" % ad), 0.92)
	print("ARA kare ", ad, " FPS ", Engine.get_frames_per_second())


func _tus(a: String) -> void:
	for b in [true, false]:
		var e := InputEventAction.new()
		e.action = a
		e.pressed = b
		Input.parse_input_event(e)
		await _w(0.06)


func _tik(yazi: String) -> bool:
	for b in get_tree().root.find_children("*", "Button", true, false):
		if b.is_visible_in_tree() and not b.disabled and String(b.text).strip_edges().begins_with(yazi):
			b.pressed.emit()
			return true
	print("ARA dugme yok: ", yazi)
	return false


func _yer(x: float, z: float) -> Vector3:
	return Vector3(x, Game.ground_height(x, z) + 0.4, z)


func _fare(d: int, p: Vector2, bas: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = d
	e.pressed = bas
	e.position = p
	e.global_position = p
	get_viewport().push_input(e, true)


func _kaydir(p: Vector2, r: Vector2) -> void:
	var e := InputEventMouseMotion.new()
	e.position = p
	e.global_position = p
	e.relative = r
	e.velocity = r * 60.0
	e.button_mask = MOUSE_BUTTON_MASK_LEFT
	get_viewport().push_input(e, true)


func _isik() -> String:
	var L = get_tree().root.find_children("*", "", true, false).filter(func(n): return n.get_script() != null and String(n.get_script().resource_path).ends_with("world/lights.gd"))
	if L.is_empty():
		return "yok"
	var s := []
	for tur in 2:
		for q in L[0]._havuz[tur]:
			if q[0].light_energy > 0.05 and q[0].visible:
				s.append("%s%.0f,%.0f=%.1f" % ["f" if tur == 0 else "p", q[0].global_position.x, q[0].global_position.z, q[0].light_energy])
	s.sort()
	return "%d: %s" % [s.size(), " ".join(PackedStringArray(s.slice(0, 14)))]


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://").path_join("../_tmp/arayuz"))
	var B := Array(OS.get_environment("BOLUM").split(",")) if OS.get_environment("BOLUM") != "" else ["hud", "menu", "gece", "zifiri", "mezar"]
	main.creator_state = {"slot": 98, "name": "Hiro", "gender": "m", "clan": "uchiha", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.12, 0.1, 0.12),
		"top": Color(0.15, 0.2, 0.33), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	while main.loading != null:
		await _w(0.3)
	await _w(1.5)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	var pr: Dictionary = Game.profile
	pr["level"] = 60
	pr["rank"] = 2
	pr["ryo"] = 48250
	pr["mastery"] = {"ninjutsu": 60.0, "taijutsu": 40.0, "katon": 50.0, "chakra": 30.0}
	for id in ["katon_gokakyu", "katon_hosenka", "raiton_chidori", "doton_doryuheki", "kage_bunshin", "kagemane"]:
		if Data.jutsu.has(id) and not id in pr["learned"]:
			pr["learned"].append(id)
	for i in 6:
		var ids := (pr["learned"] as Array).filter(func(x): return Data.jutsu.has(x))
		if i < ids.size() and pr.has("slots"):
			pr["slots"][i] = ids[ids.size() - 1 - i]
	pl.respawn(_yer(-500.0, 970.0))
	pl.yaw = 0.0
	await _w(6.0)
	Hud.close_dialog()
	if "hud" in B:
		await _kare("1_hud_gunduz")
		var e = Enemy.new()
		var a = Enemy.archetype("bandit", 0)
		a["level"] = 40
		e.setup(a)
		get_tree().current_scene.add_child(e)
		e.global_position = _yer(-500.0, 961.0)
		Hud.boss_bar(e)
		pl.take_hit({"dmg": pl.max_hp * 0.35, "attacker": e, "kind": "light", "knock": 0.0, "dir": Vector3.FORWARD})
		await _tus("slot1")
		Hud.msg("Hap henüz hazır değil.", Color(1, 0.8, 0.5), 5.0)
		await _w(1.2)
		await _kare("2_hud_dovus")
		Hud.boss_bar(null)
		e.queue_free()
		await _w(1.0)
	if "menu" in B:
		var M = load("res://scripts/ui/menus.gd")
		for q in [["wardrobe", "3_menu_ekipman"], ["jutsu", "3_menu_jutsu"], ["relations", "3_menu_iliski"]]:
			M.ninja_menu(main, q[0])
			await _w(1.2)
			await _kare(q[1])
		M.pause(main)
		await _w(1.0)
		await _kare("4_esc")
		M.settings(func(): M.pause(main))
		await _w(1.0)
		await _kare("5_ayar")
		M.region_map(main)
		await _w(3.0)
		await _kare("5_harita")
		var H: Control = null
		for n in get_tree().root.find_children("*", "Control", true, false):
			if n.get_script() != null and String(n.get_script().resource_path).ends_with("map_view.gd"):
				H = n
		var m0: Vector2 = H.mer
		var o := H.get_global_transform_with_canvas() * (H.size * 0.5)
		_fare(MOUSE_BUTTON_LEFT, o, true)
		for k in 12:
			_kaydir(o + Vector2(-50, -20) * (k + 1), Vector2(-50, -20))
			await get_tree().process_frame
		_fare(MOUSE_BUTTON_LEFT, o + Vector2(-600, -240), false)
		await _w(2.5)
		print("ARA harita sürükleme: ", m0, " -> ", H.mer, " işaret ", Game.profile.get("waypoint"))
		await _kare("5_harita_kaydi")
		for k in 5:
			_fare(MOUSE_BUTTON_WHEEL_DOWN, o, true)
			_fare(MOUSE_BUTTON_WHEEL_DOWN, o, false)
		await _w(3.0)
		print("ARA harita ölçek ", H.olcek)
		await _kare("5_harita_orta")
		for k in 5:
			_fare(MOUSE_BUTTON_WHEEL_DOWN, o, true)
			_fare(MOUSE_BUTTON_WHEEL_DOWN, o, false)
		await _w(4.0)
		await _kare("5_harita_uzak")
		_fare(MOUSE_BUTTON_LEFT, o, true)
		_fare(MOUSE_BUTTON_LEFT, o, false)
		await _w(0.5)
		print("ARA harita işareti: ", Game.profile.get("waypoint"))
		M.world_map(main)
		await _w(2.0)
		await _kare("5_harita_dunya")
		Game.profile.erase("waypoint")
		Hud.shop("Silah Dükkânı", ["kunai", "shuriken", "set_genin", "set_shinobi", "set_suna"])
		await _w(1.0)
		await _kare("5_dukkan")
		for q in []:
			await _tus(q[0])
			await _w(1.2)
			if q[1] != "":
				await _kare(q[1])
		for k in 4:
			if not Game.ui_open and not Game.paused:
				break
			await _tus("ui_cancel")
			await _w(0.5)
		Hud.dialog("Hokage", "Köyün kuzey kapısında iki gündür iz var. Bir takım alıp bakmanı istiyorum.", [{"label": "Kabul et", "cb": func(): pass}, {"label": "Şimdi olmaz", "cb": func(): pass}])
		await _w(0.8)
		await _kare("6_konusma")
		Hud.close_dialog()
	if "gece" in B:
		Game.world.env.time_of_day = 0.93
		await _w(4.0)
		print("ARA ayar ", preload("res://scripts/world/lights.gd").kademe())
		for k in 6:
			pl.respawn(_yer(-500.0, 986.0 - k * 1.5))
			await _w(1.6)
			print("ARA yuru %d %s" % [k, _isik()])
			if k in [0, 3]:
				await _kare("7_gece_%d" % k)
		for k in [0, 1, 3]:
			Game.settings["night_lights"] = k
			await _w(2.0)
			await _kare("8_gece_ayar%d" % k)
		Game.settings["night_lights"] = 2
		pl.respawn(_yer(-506.0, 968.0))
		await _w(2.0)
		await _kare("9_gece_duvar")
	if "zifiri" in B:
		Game.world.env.time_of_day = 0.93
		Game.settings["dark_night"] = true
		pl.respawn(_yer(-500.0, 970.0))
		await _w(3.0)
		await _kare("10_zifiri")
		Game.settings["dark_night"] = false
	if "mezar" in B:
		Game.world.env.time_of_day = 0.42
		pl.respawn(_yer(-1100.0, 437.0))
		await _w(9.0)
		print("ARA mezarlik yer ", LazyFx.g("Graveyard").pos_of("konoha"), " zemin ", Game.ground_height(-1100.0, 415.5))
		await _kare("11_mezarlik")
		for it in Interact.items:
			if String(it.get("kind", "")) == "graveyard":
				print("ARA mezarlik noktasi ", it["pos"])
	print("ARA BITTI")
	Game.delete_slot(98)
	Game.profile = {}
	get_tree().quit()
