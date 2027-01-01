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
		await main.shot("tk_%d_0" % n)
		pl.hp = pl.max_hp
		var t0 := Time.get_ticks_usec()
		Y.ten_no_juin(pj, pl, null)
		print("SO acilis ms %.1f" % ((Time.get_ticks_usec() - t0) / 1000.0))
		await _w(1.6)
		await main.shot("tk_%d_1" % n)
		pl.remove_meta("juin1_until")
		Y.juin_ni_no_dankai(pj, pl, null)
		await _w(3.2)
		await main.shot("tk_%d_2" % n)
		if mi: print("SO acik: skin_now=%s desen=%s konum=%s" % [mi.material_override.get_shader_parameter("skin_now"), mi.material_override.get_shader_parameter("sage_marks"), mi.has_meta("ten_asil")])
		Buffs.remove("juin2")
		pl.set_meta("juin2_until", 0.0)
		await _w(2.0)
		await main.shot("tk_%d_3" % n)
		if mi and is_instance_valid(mi): print("SO kapali: skin_now=%s desen=%s konum=%s" % [mi.material_override.get_shader_parameter("skin_now"), mi.material_override.get_shader_parameter("sage_marks"), mi.has_meta("ten_asil")])
		pl.remove_meta("juin2_until")
		LazyFx.g("Modes").reset_state()
		n += 1
	get_tree().quit()
