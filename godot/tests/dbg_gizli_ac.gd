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
	var ad := ["917", "918", "919", "920", "921", "922", "917", "919"]
	print("KAN takim sayisi ", VF.sets("HairSet").size(), " parca ", VF.cat_parts_hair("Back").size(), " ", VF.hair_set("901"))
	var renk := [Color(0.12, 0.1, 0.12), Color(0.85, 0.65, 0.25), Color(0.55, 0.12, 0.1), Color(0.2, 0.25, 0.5), Color(0.75, 0.75, 0.8), Color(0.35, 0.2, 0.1), Color(0.9, 0.5, 0.6), Color(0.15, 0.4, 0.4)]
	var kisi := []
	for i in 8:
		var gn := "f" if i in [1, 3, 4, 5] else "m"
		var lk: Dictionary = {"gender": gn, "age": "adult", "hair": renk[i], "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.3, 0.2, 0.1), "own_hair": true, "keep_hair": true,
			"vr": VF.random_vr("h%d" % i, gn), "hair_style": VF.hair_set(ad[i]), "village": "konoha", "band_style": "none"}
		var m := CharacterModel.new(); add_child(m)
		var t0 := Time.get_ticks_usec()
		m.setup(lk); m.play("idle")
		m.global_position = k0 + Vector3(i % 4 * 0.85, 0, 0)
		print("KAN ", ad[i], " %.0f ms " % ((Time.get_ticks_usec() - t0) / 1000.0), m.look["hair_style"])
		kisi.append(m)
	for i in [5, 6, 7]:
		kisi[i].look["band_style"] = "head"; var l2: Dictionary = kisi[i].look.duplicate(true); l2["band"] = Color(0.15, 0.25, 0.6); l2.erase("band_style")
		var m2 := CharacterModel.new(); add_child(m2); m2.setup(l2); m2.play("idle"); m2.global_position = kisi[i].global_position; kisi[i].queue_free(); kisi[i] = m2
	kam.make_current()
	var yakin := Vector3(k0.x + 1.27, k0.y + 1.4, k0.z + 5.2)
	for tur in 3:
		kam.global_position = yakin + Vector3(0, 0, 5000)
		await _w(4.0)
		var gizli := 0
		for m in kisi: gizli += 1 if m._culled else 0
		kam.global_position = yakin; kam.look_at(Vector3(k0.x + 1.27, k0.y + 1.25, k0.z))
		var kare := 0
		while kare < 200:
			await get_tree().process_frame
			kare += 1
			var acik := 0
			for m in kisi:
				var tam := true
				for mi in m.find_children("*", "MeshInstance3D", true, false):
					if mi.visibility_range_end > 0.0 and mi.visibility_range_end < 0.2: tam = false
				acik += 1 if tam else 0
			if acik == kisi.size(): break
		print("KAN tur ", tur, " uzakta gizli ", gizli, "/8, hepsi acilana kadar kare ", kare)
	get_tree().quit()
