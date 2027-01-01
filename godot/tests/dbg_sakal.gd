extends Node
## Kan sistemi çekimi (test bahçesi): darbe, kesik, duvar, göl
var main: Node
const D := "../_tmp/kan/"
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(D + ad + ".png")
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	get_tree().create_timer(95.0).timeout.connect(func(): get_tree().quit())
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var at: Vector3 = Game.TEST_BAHCE
	at.y = Game.ground_height(at.x, at.z) + 0.1
	pl.respawn(at)
	await _w(2.0)
	Hud.close_dialog()
	Hud.visible = false
	pl.set_physics_process(false)
	pl.global_position = at
	pl.rotation.y = 0.0
	Game.profile["age"] = 24
	pl.rebuild_model()
	var cam := Camera3D.new()
	cam.fov = 42.0
	main.add_child(cam)
	cam.make_current()
	var Y = LazyFx.g("Yara")
	var b0: Vector3 = at
	var S = CharacterModel.Sakal
	var k0: Vector3 = pl.global_position + Vector3(0, 0, 6)
	var kam := Camera3D.new()
	add_child(kam)
	kam.fov = 13.5
	var kisi := []
	var ks: Array = S.TUR.keys()
	ks.append_array(["cocuk", "maske", "eski"])
	for i in ks.size():
		var lk: Dictionary = {"gender": "m", "age": "adult", "hair": CharacterModel.SAC_RENK[(i * 3) % CharacterModel.SAC_RENK.size()], "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.3, 0.2, 0.1),
			"vr": CharacterModel.VroidFace.random_vr("s%d" % i, "m"), "hair_style": CharacterModel.VroidFace.random_hair("s%d" % i, "m"), "beard": ks[i], "village": "konoha"}
		if ks[i] == "cocuk": lk["beard"] = "uzun"; lk["age"] = "child"
		if ks[i] == "maske": lk["beard"] = "uzun"; lk["face_style"] = "cloth"
		if ks[i] == "eski": lk["beard"] = true; lk["face_mark"] = "kırışık"
		var m := CharacterModel.new()
		add_child(m)
		var t0 := Time.get_ticks_usec()
		m.setup(lk)
		m.global_position = k0 + Vector3(i % 6 * 0.42, 0, 0)
		m.play("idle")
		m.visible = false
		kisi.append(m)
		print("KAN ", ks[i], " -> ", lk["beard"], "/", m.look.get("beard"), " ag ", m.sakal_mi != null, " %.0f ms" % ((Time.get_ticks_usec() - t0) / 1000.0))
	kam.make_current()
	for g in 2:
		for i in kisi.size():
			kisi[i].visible = i / 6 == g
		for aci in [["on", PI], ["yan", PI + 0.95]]:
			for m in kisi:
				m.rotation.y = aci[1]
			await _w(0.5)
			var h: float = kisi[g * 6].skel.global_position.y + 1.62
			kam.global_position = Vector3(k0.x + 1.05, h - 0.02, k0.z + 5.9)
			kam.look_at(Vector3(k0.x + 1.05, h - 0.06, k0.z))
			kam.make_current()
			await _w(0.4)
			await _cek("sakal_%d_%s" % [g, aci[0]])
	# konuşan ağız: uzun sakal çeneyle iniyor mu
	for i in kisi.size():
		kisi[i].visible = ks[i] in ["uzun", "kisa", "biyik"]
		kisi[i].rotation.y = PI + 0.25
		kisi[i].global_position = k0 + Vector3(0.63 + 0.42 * ["uzun", "kisa", "biyik"].find(ks[i]), 0, 0)
	var fc = kisi[ks.find("uzun")].get_meta("face_ctl")
	print("KAN ifade bagli ", fc.sakal != null)
	for i in kisi.size():
		if kisi[i].sakal_mi != null:
			kisi[i].get_meta("face_ctl").set_process(false)
			kisi[i].face_mi.set_instance_shader_parameter("ifade", Vector4(0.8, 0, 0, 0))
			kisi[i].sakal_mi.set_instance_shader_parameter("ifade", Vector4(0.8, 0, 0, 0))
	await _w(0.2)
	await _cek("sakal_agiz")
	get_tree().quit()
