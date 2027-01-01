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
	var VF = CharacterModel.VroidFace
	var k0: Vector3 = pl.global_position + Vector3(0, 0, 6)
	var kam := Camera3D.new(); add_child(kam); kam.fov = 22.0
	var ad := ["933", "933", "933", "933", "933", "933", "933", "933"]
	print("KAN takim sayisi ", VF.sets("HairSet").size(), " parca ", VF.cat_parts_hair("Back").size(), " ", VF.hair_set("901"))
	var renk := [Color(0.07, 0.08, 0.2), Color(0.75, 0.75, 0.8), Color(0.55, 0.12, 0.1), Color(0.85, 0.65, 0.25), Color(0.75, 0.75, 0.8), Color(0.35, 0.2, 0.1), Color(0.9, 0.5, 0.6), Color(0.15, 0.4, 0.4)]
	var kisi := []
	for i in 8:
		var gn := "f" if i in [0, 1, 2, 3, 5, 6] else "m"
		var lk: Dictionary = {"gender": gn, "age": "adult", "hair": renk[i], "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.3, 0.2, 0.1), "own_hair": true, "keep_hair": true,
			"sac2": "uc" if i in [0, 6] else ("tutam" if i == 3 else "yok"), "sac2_c": Color(0.75, 0.15, 0.2), "sac2_n": 4,
			"vr": VF.random_vr("h%d" % i, gn), "hair_style": VF.hair_set(ad[i]), "village": "konoha", "band_style": "none"}
		var m := CharacterModel.new(); add_child(m)
		var t0 := Time.get_ticks_usec()
		m.setup(lk); m.play("run" if i == 7 else "idle")
		m.global_position = k0 + Vector3(i % 4 * 0.85, 0, 0)
		print("KAN ", ad[i], " %.0f ms " % ((Time.get_ticks_usec() - t0) / 1000.0), m.look["hair_style"])
		kisi.append(m)
	for i in [5]:
		kisi[i].look["band_style"] = "head"; var l2: Dictionary = kisi[i].look.duplicate(true); l2["band"] = Color(0.15, 0.25, 0.6); l2.erase("band_style")
		var m2 := CharacterModel.new(); add_child(m2); m2.setup(l2); m2.play("idle"); m2.global_position = kisi[i].global_position; kisi[i].queue_free(); kisi[i] = m2
	kam.global_position = Vector3(k0.x + 1.27, k0.y + 1.4, k0.z + 5.2); kam.look_at(Vector3(k0.x + 1.27, k0.y + 1.25, k0.z)); kam.make_current()
	await _w(3.0)
	var say := 0
	for q in 400: say += 1 if VF.random_hair("x%d|1||" % q, "f").contains("/90") else 0
	print("KAN koylude yeni sac ", say, "/400 adli ", VF.random_hair("x1|1|Ad|", "f"))
	for g in 2:
		for i in 8: kisi[i].visible = i / 4 == g
		for a in [["on", PI], ["yan", PI * 0.5], ["arka", 0.0]]:
			for m in kisi: m.rotation.y = a[1]
			await _w(1.2)
			var h: float = k0.y + 1.42
			kam.global_position = Vector3(k0.x + 1.27, h + 0.15, k0.z + 4.0); kam.fov = 30.0
			kam.look_at(Vector3(k0.x + 1.27, h, k0.z)); kam.make_current()
			await _cek("hsac_%d_%s" % [g, a[0]])
	get_tree().quit()
