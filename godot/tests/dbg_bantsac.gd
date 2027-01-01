extends Node
## Bantsız / bantlı saç karşılaştırması: SAC=virgüllü stil listesi (boş: hepsi), PARCA=a:b, TAKIS=takılış. Pafta -> _tmp/bant/<ETK>_NN.jpg
## Hücre sırası: bantsız ön-çapraz, bantlı ön-çapraz, bantsız arka-yan, bantlı arka-yan
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout


func _look(id: String, age: String) -> Dictionary:
	var pr = {"rank": 3, "gear": [], "equip": {}, "look": {"gender": "m", "age": age, "hair_style": "kısa", "hair": Color(0.2, 0.15, 0.1), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8), "village": "konoha"}}
	for g in ["uzun_gomlek", "ninja_pant", "sandalet"]:
		Gear.grant(pr, g, Gear.item(g)["slot"])
	var it = Gear.item(id)
	var slot: String = it["slot"]
	if slot == "el":
		slot = "sag"
	Gear.grant(pr, id, slot)
	if String(it.get("weapon", {}).get("style", "")) == "dual" or id == "kiba":
		Gear.grant(pr, id, "sol")
	Gear.apply_look(pr)
	return pr["look"]


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.15, 0.2, 0.3)}
	main._start_new_game()
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(3.0)
	while main.loading != null:
		await _w(0.5)
	await _w(1.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.42
	pl.set_physics_process(false)
	pl.visible = false
	var ids: Array = CharacterModel.HAIR_STYLES.keys()
	if OS.get_environment("SAC") != "":
		ids = Array(OS.get_environment("SAC").split(","))
	elif OS.get_environment("PARCA") != "":
		var ab := OS.get_environment("PARCA").split(":")
		ids = ids.slice(int(ab[0]), int(ab[1]))
	var tl := OS.get_environment("TAKISLAR") != ""   # TAKISLAR=1: saç yerine bütün takılış biçimleri (aynı saçla)
	if tl:
		ids = Array(CharacterModel.BAND_WEARS)
	var kf := OS.get_environment("KAFALIK") != ""   # KAFALIK=liste: alna sarılan kafalıklar
	if kf:
		ids = Array(OS.get_environment("KAFALIK").split(","))
		tl = true
	var takis := OS.get_environment("TAKIS") if OS.get_environment("TAKIS") != "" else "alin"
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 0.5
	cam.near = 0.05
	add_child(cam)
	cam.make_current()
	var g: Vector3 = pl.global_position + Vector3(0, 0, 14)
	var etk := OS.get_environment("ETK")
	var ka := maxi(int(OS.get_environment("KAT")), 1)
	var cw := 200 * ka
	var ch := 220 * ka
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/bant"))
	var no := 0
	for b0 in range(0, ids.size(), 12):
		var grup: Array = ids.slice(b0, b0 + 12)
		var ms := []
		for i in grup.size():
			for bn in 2:
				var ge: String = String(CharacterModel.HAIR_GENDER.get(grup[i], "m")) if not tl else ("m" if i % 2 == 0 else "f")
				var lk: Dictionary = _look("kunai", "adult").duplicate(true)
				lk["gender"] = ge
				lk["hair_style"] = grup[i] if not tl else ("s13" if i % 2 == 0 else "f2")
				lk["own_hair"] = true
				lk["hair"] = Color(0.75, 0.2, 0.12)
				lk["head_style"] = null
				lk["weapon_r"] = null
				lk["weapon_l"] = null
				lk["village"] = "konoha"
				lk["band"] = Color(0.15, 0.2, 0.5) if bn == 1 else null
				lk["band_style"] = "head" if bn == 1 else "none"
				lk["band_wear"] = grup[i] if tl and not kf else takis
				if kf:
					lk["band"] = null
					lk["band_style"] = "none"
					lk["head_style"] = grup[i] if bn == 1 else null
					lk["headgear"] = Color(0.15, 0.2, 0.5)
				var m = CharacterModel.new()
				main.add_child(m)
				m.setup(lk)
				var p := g + Vector3((i * 2 + bn) * 1.6, 0, 0)
				p.y = Game.ground_height(p.x, p.z)
				m.global_position = p
				m.play("idle", 0.0, 1.0, true)
				ms.append([m, p])
			await get_tree().process_frame
		await _w(1.2)
		var pafta := Image.create(12 * cw, ceili(grup.size() / 3.0) * ch, false, Image.FORMAT_RGB8)
		for ac in 2:
			for a in ms:
				a[0].rotation.y = -0.55 if ac == 0 else PI * 0.72
			await _w(0.25)
			for i in ms.size():
				var hb: int = ms[i][0].skel.find_bone("Head")
				var hp: Vector3 = ms[i][0].skel.global_transform * ms[i][0].skel.get_bone_global_pose(hb).origin
				var c: Vector3 = hp + Vector3.UP * 0.12
				cam.global_position = c + Vector3(0, 0.22, -3.0)
				cam.look_at(c)
				await RenderingServer.frame_post_draw
				var im := get_viewport().get_texture().get_image()
				var h := im.get_height()
				var w := h * cw / ch
				im = im.get_region(Rect2i((im.get_width() - w) / 2, 0, w, h))
				im.resize(cw, ch, Image.INTERPOLATE_BILINEAR)
				im.convert(Image.FORMAT_RGB8)
				var hc: int = i / 2   # saç sırası
				pafta.blit_rect(im, Rect2i(0, 0, cw, ch), Vector2i((hc % 3) * 4 * cw + (ac * 2 + i % 2) * cw, (hc / 3) * ch))
		pafta.save_jpg("res://../_tmp/bant/%s_%02d.jpg" % [etk, no], 0.9)
		print("BANT pafta %d %s sn %.1f" % [no, grup, Time.get_ticks_msec() / 1000.0])
		no += 1
		for a in ms:
			a[0].queue_free()
		await get_tree().process_frame
	print("BANT BITTI")
	get_tree().quit()
