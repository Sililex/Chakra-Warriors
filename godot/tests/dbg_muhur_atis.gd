extends Node
## Gerçek tuşla jutsu: basıştan salınıma süre + vuruş sırasında basılan tuş + mühür dizisinin filmi (kareler _tmp/muhur/film_<ET>/). TEST_ALANI=1, EK="--fixed-fps 60"
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, false).timeout
func _tus(ad: String, bas: bool) -> void:
	var e := InputEventAction.new()
	e.action = ad
	e.pressed = bas
	Input.parse_input_event(e)
	if bas: Input.action_press(ad)
	else: Input.action_release(ad)
func _at(i: int, id: String, once := "") -> void:
	var pl = Game.player
	pl.chakra = pl.max_chakra
	if "cooldowns" in pl.combat: pl.combat.cooldowns.clear()
	Game.profile["slots"][i] = id
	if once != "":
		_tus(once, true)
		await get_tree().process_frame
		_tus(once, false)
		await _w(0.12)
		print("MA vuruş sürüyor: ", pl.combat.action)
	var t0 := Game.now()
	_tus("slot%d" % (i + 1), true)
	await get_tree().process_frame
	await get_tree().process_frame
	_tus("slot%d" % (i + 1), false)
	var bas := -1.0
	for k in 400:
		var ca = pl.get_node_or_null("CastAnim")
		if ca != null and ca.jid == id:
			if bas < 0.0: bas = Game.now() - t0
			if ca.released:
				print("MA %s%s: poz %.2f sn'de başladı, jutsu %.2f sn'de çıktı (mühür %d, plan %.2f)" % [id, " (vuruştan)" if once != "" else "", bas, Game.now() - t0, ca.seals.size(), ca.release_t])
				return
		await get_tree().process_frame
	print("MA %s ÇIKMADI, eylem=%s poz=%s chakra %.0f" % [id, pl.combat.action, bas, pl.chakra])
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var cins := OS.get_environment("CINS") if OS.get_environment("CINS") != "" else "m"
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": cins, "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.35, 0.22, 0.12), "top": Color(0.2, 0.25, 0.4), "bottom": Color(0.15, 0.15, 0.2), "pants": Color(0.15, 0.15, 0.2), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.3, 0.6), "age": "teen"}
	main._start_new_game()
	await _w(1.0)
	while main.loading != null: await _w(0.3)
	await _w(1.0)
	Hud.close_dialog()
	Hud.visible = false
	var pl = Game.player
	Game.profile["level"] = 60
	Game.profile["rank"] = 3
	pl.max_chakra = 900.0
	var jl: Array = Game.profile.get("jutsu", [])
	while Game.profile["slots"].size() < 6: Game.profile["slots"].append("")
	for id in ["katon_goukakyuu", "suiton_suiryuudan", "raiton_chidori", "rasengan", "shi_wan"]:
		if jl is Array and not id in jl: jl.append(id)
	Game.profile["mastery"] = {"ninjutsu": 60.0}
	pl.rebuild_model()
	await _w(0.6)
	for id in ["shi_wan", "rasengan", "raiton_chidori", "katon_goukakyuu", "suiton_suiryuudan"]:
		await _at(0, id)
		await _w(1.6)
	await _at(0, "shi_wan", "attack")
	await _w(1.6)
	await _at(0, "katon_goukakyuu", "attack")
	await _w(2.5)
	# film
	Game.profile["mastery"] = {"ninjutsu": 15.0}
	var cam := Camera3D.new()
	cam.fov = 34.0
	cam.near = 0.02
	main.add_child(cam)
	var kls := ProjectSettings.globalize_path("res://").path_join("../_tmp/muhur/film_%s" % OS.get_environment("ET"))
	DirAccess.make_dir_recursive_absolute(kls)
	var n := 0
	for tur in 2:
		var id: String = ["katon_goukakyuu", "suiton_suiryuudan"][tur]
		pl.chakra = pl.max_chakra
		Game.profile["slots"][0] = id
		var on: Vector3 = pl.face_dir()
		var yan: Vector3 = on.cross(Vector3.UP)
		cam.global_position = pl.global_position + (on * 1.0 + yan * [0.35, -0.6][tur]).normalized() * 1.75 + Vector3.UP * 1.35
		cam.look_at(pl.global_position + Vector3.UP * 1.08)
		cam.current = true
		await _w(0.2)
		_tus("slot1", true)
		await get_tree().process_frame
		_tus("slot1", false)
		var bitti := 0
		for k in 170:
			await RenderingServer.frame_post_draw
			cam.current = true
			if k < 10:
				on = pl.face_dir()
				yan = on.cross(Vector3.UP)
				cam.global_position = pl.global_position + (on * 1.0 + yan * [0.35, -0.6][tur]).normalized() * 1.75 + Vector3.UP * 1.35
				cam.look_at(pl.global_position + Vector3.UP * 1.08)
			var im: Image = get_viewport().get_texture().get_image()
			var h := im.get_height()
			im = im.get_region(Rect2i((im.get_width() - h) / 2, 0, h, h))
			im.resize(720, 720, Image.INTERPOLATE_BILINEAR)
			im.save_jpg(kls.path_join("k%04d.jpg" % n), 0.9)
			n += 1
			await get_tree().process_frame
			var ca = pl.get_node_or_null("CastAnim")
			if ca == null and k > 20: bitti += 1
			if bitti > 12: break
		await _w(2.0)
	print("MA film ", n, " kare")
	print("MA BITTI")
	get_tree().quit()
