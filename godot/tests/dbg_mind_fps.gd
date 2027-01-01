extends Node
## Zihin dünyası FPS: dışarısı / koridor / koridor + Pein bedenleri; uzak görüş kısık ve açık. Ayrıca öğretmen, Rinnegan, çocuk kıyafeti denetimi
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _fps(nm: String) -> void:
	var t0 := Time.get_ticks_usec()
	var n := 0
	var dc := 0.0
	while Time.get_ticks_usec() - t0 < 4000000:
		await get_tree().process_frame
		n += 1
		dc = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
	print("MF %s fps=%.1f cizim=%d far=%.0f" % [nm, n / ((Time.get_ticks_usec() - t0) / 1e6), dc, main.player.cam.far])
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.9, 0.45, 0.12), "pants": Color(0.1, 0.15, 0.3), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2), "village": "konoha", "age": "adult"}
	main._start_new_game()
	await _w(6.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var pl = main.player
	for q0 in 60:   # oyun yeni karakteri birkaç saniye sonra evine sokar: önce o bitsin, sonra evden çık
		if main.loading == null and Interiors.inst.inside != "" and not Interiors.inst.busy:
			break
		await _w(0.25)
	await _w(1.0)
	if Interiors.inst.inside != "":
		Interiors.inst.abort()
	await _w(1.0)
	var kid := {"id": "k1", "name": "Uchiha Hiroko", "gender": "f", "clans": ["uchiha"], "born": 5, "look": {}}
	var a = str(KidLife.look(kid, "teen")); var same := 0
	for i in 20:
		randf()
		if str(KidLife.look(kid, "teen")) == a: same += 1
	var kid2 = JSON.parse_string(JSON.stringify(kid))
	var b1: Dictionary = KidLife.look(kid, "teen"); var b2: Dictionary = KidLife.look(kid2, "teen")
	var diff := []
	for k in b1:
		if str(b1[k]) != str(b2.get(k)): diff.append("%s %s/%s" % [k, b1[k], b2.get(k)])
	print("MK cocuk ayni=%d/20 kayittan_sonra_fark=%s" % [same, diff])
	Game.profile["jinchuriki"] = "chomei"
	await _fps("disarida")
	TailedBeasts.enter_mindscape()
	await _w(3.0)
	await _fps("koridor")
	var off := Time.get_ticks_msec()
	var es := []
	for i in 6:
		var e := Enemy.new()
		var ar = Enemy.archetype("rogue", 1)
		ar["respawn"] = false
		e.setup(ar)
		e.team = pl.team
		e.set_meta("teammate", true)
		main.actors.add_child(e)
		e.global_position = pl.global_position + Vector3(-5 + i * 2, 0, -6)
		e.home = e.global_position
		es.append(e)
	await _w(3.0)
	await _fps("koridor+6beden")
	for e in es: e.queue_free()
	TailedBeasts.exit_mindscape()
	await _w(2.0)
	await _fps("disarida2")
	# Pein bedeni: dusunce goz alinabilir mi
	Gear.grant(Game.profile, "goz_rinnegan", "", null, null, {"lvl": 3})
	var src = Enemy.archetype("rogue", 1)
	SixPaths.data()["bodies"] = [{"id": 1, "name": "Deneme", "level": 5, "arch": var_to_str(SixPaths._clean(src))}]
	SixPaths.data()["slots"] = {"tendo": 1}
	var pb = SixPaths._spawn("tendo", pl, pl.global_position + Vector3(2, 0, 0))
	await _w(1.0)
	print("MR beden gozu=%s alinamaz=%s" % [pb.get_meta("eyes"), pb.has_meta("eyes_taken")])
	pb.queue_free()
	print("MF BITTI")
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
