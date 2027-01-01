extends "res://tests/dbg_kmod.gd"
## Lanetli mühürde kıyafetin içindeki ten: her set için 1. aşama, 2. aşama, kapanış. SETS, FORM, NPC=1
func _ready() -> void:
	process_priority = 200
	await get_tree().process_frame
	main.shot_dir = "D:/Naruto 3D Game/_tmp/mod/oyun"
	main.creator_state = {"slot": 3, "name": "Test", "gender": OS.get_environment("CIN") if OS.get_environment("CIN") != "" else "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "konoha", "element": "katon", "hair": Color(0.15, 0.13, 0.15), "eye": Color(0.2, 0.2, 0.25)}
	main._start_new_game()
	pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(3.0)
	var yy: Vector3 = pl.global_position + pl.cam_forward() * 11.0
	pl.global_position = Vector3(yy.x, Game.ground_height(yy.x, yy.z) + 0.05, yy.z)
	for _i in 60:
		if get_tree().root.find_child("Loading*", true, false) == null: break
		await _w(0.1)
	await _w(6.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	main.world.env.time_of_day = 0.42
	cc = Camera3D.new()
	main.add_child(cc)
	cc.fov = 38.0
	cc.make_current()
	pl.max_hp = 5000.0
	var pj = PathJutsu.get_pinst()
	var Y = LazyFx.g("YilanYoluV2B")
	Game.profile["juin_form"] = OS.get_environment("FORM") if OS.get_environment("FORM") != "" else "boynuz"
	_k = [25.0, 2.7, 1.2, 0.95]
	for q in main.find_children("*", "MultiMeshInstance3D", true, false):
		q.visible = false
	var n := 0
	for s in OS.get_environment("SETS").split(",", false):
		Game.profile["look"]["set_id"] = s
		pl.model.queue_free()
		pl.rebuild_model()
		await _w(0.8)
		var mi = null
		for q in pl.model.materials:
			if q is ShaderMaterial and q.has_meta("kiyafet"):
				mi = q.get_meta("kiyafet").get_ref()
		print("SO %s kiyafet=%s" % [s, mi])
		await _w(1.5)
		var bm = pl.model.body_mesh.get_surface_override_material(0)
		for k in 3:
			var t1 := Time.get_ticks_usec()
			if k == 0: CharacterModel.ten_yaz(bm, "sage_marks", 4)
			if k == 1: CharacterModel.ten_yaz(bm, "sage_marks", 5)
			if k == 2:
				CharacterModel.ten_yaz(bm, "sage_marks", 0)
				pl.model.set_skin_tint(Color(0.85, 0.25, 0.2), 0.7)
			print("SO ms %.1f konum=%s" % [(Time.get_ticks_usec() - t1) / 1000.0, mi.has_meta("ten_asil")])
			await _w(0.5)
			await main.shot("tk_%d_%d" % [n, k])
		pl.model.set_skin_tint(Color(0.85, 0.25, 0.2), 0.0)
		var e = _kukla(1.6)
		e.arch["set_id"] = s
		await _w(0.4)
		Y.juin_ni_no_dankai(pj, e, pl)
		await _w(2.6)
		e.apply_status("stun", 5.0)
		pl.model.visible = false
		var ek := _k
		_k = []
		cc.global_position = e.global_position + (pl.global_position - e.global_position).normalized().rotated(Vector3.UP, 0.4) * 2.7 + Vector3.UP * 1.2
		cc.look_at(e.global_position + Vector3.UP * 0.95)
		await _w(0.2)
		await main.shot("tk_%d_3" % n)
		pl.model.visible = true
		e.queue_free()
		_k = ek
		n += 1
	get_tree().quit()
