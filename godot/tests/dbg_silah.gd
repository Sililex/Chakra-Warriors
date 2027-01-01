extends Node
## Bütün silahların tutuşu: bahçede sekizer sekizer; bekleme önden + yandan, yürüme, savaş duruşu, kında arkadan.
## PARCA=a:b silah aralığı, WPN=virgüllü liste (yalnız onlar). Pafta -> _tmp/silah/<ETK>_NN.jpg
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
	var ids := []
	for k in Gear.ITEMS:
		var it: Dictionary = Gear.ITEMS[k]
		if it.has("weapon") and String(it.get("slot", "")) in ["sag", "sol", "el"]:
			ids.append(k)
	print("SILAH toplam ", ids.size())
	if OS.get_environment("WPN") != "":
		ids = Array(OS.get_environment("WPN").split(","))
	elif OS.get_environment("PARCA") != "":
		var ab := OS.get_environment("PARCA").split(":")
		ids = ids.slice(int(ab[0]), int(ab[1]))
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 4.7
	cam.near = 0.05
	add_child(cam)
	cam.make_current()
	var g: Vector3 = pl.global_position + Vector3(0, 0, 14)
	var etk := OS.get_environment("ETK")
	var cw := 230
	var ch := 300
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/silah"))
	var no := 0
	for b0 in range(0, ids.size(), 8):
		var grup: Array = ids.slice(b0, b0 + 8)
		var ms := []
		var kt := Time.get_ticks_msec()
		for i in grup.size():
			var m = CharacterModel.new()
			main.add_child(m)
			m.setup(_look(grup[i], "adult"))
			var p := g + Vector3((i % 4) * 2.15 + (i / 4) * 40.0, 0, 0)
			p.y = Game.ground_height(p.x, p.z)
			m.global_position = p
			m.rotation.y = 0.0
			m.play("idle", 0.0, 1.0, true)
			m.set_drawn(true, false)
			var lb := Label3D.new()
			lb.text = grup[i]
			lb.pixel_size = 0.0035
			lb.font_size = 48
			lb.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			lb.no_depth_test = true
			main.add_child(lb)
			lb.global_position = p + Vector3.UP * 2.35
			ms.append([m, p, lb])
		print("SILAH kurulum ms ", Time.get_ticks_msec() - kt)
		await _w(1.0)
		var pafta := Image.create(10 * cw, 4 * ch, false, Image.FORMAT_RGB8)
		var kol := 0
		for st in ["bekle", "yan", "yuru", "savas", "kin"]:
			for a in ms:
				match st:
					"yuru": a[0].play("walk", 0.1, 1.0, true)
					"savas":
						a[0].play("idle", 0.0, 1.0, true)
						a[0].fstyle = "temel"
						a[0].fight_on = true
					"kin":
						a[0].fight_on = false
						a[0].set_drawn(false, false)
			if st != "yan":
				await _w(0.55)
			for a in ms:
				a[0].rotation.y = {"yan": -PI * 0.45, "kin": PI * 0.88}.get(st, -0.25)
			for sr in (ms.size() + 3) / 4:
				var c: Vector3 = (ms[sr * 4][1] as Vector3) + Vector3(1.5 * 2.15, 1.18, 0)
				cam.global_position = c + Vector3(0, 0.25, -9.0)
				cam.look_at(c)
				await RenderingServer.frame_post_draw
				await RenderingServer.frame_post_draw
				var tam := get_viewport().get_texture().get_image()
				var mpx := tam.get_height() / 4.7   # metre başına piksel
				for i in range(sr * 4, mini(ms.size(), sr * 4 + 4)):
					var sx: float = cam.unproject_position((ms[i][1] as Vector3) + Vector3.UP * 1.18).x * tam.get_width() / get_viewport().get_visible_rect().size.x
					var h := int(2.7 * mpx)
					var w := h * cw / ch
					var im := Image.create(w, h, false, tam.get_format())
					im.blit_rect(tam, Rect2i(int(sx) - w / 2, (tam.get_height() - h) / 2, w, h), Vector2i.ZERO)
					im.resize(cw, ch, Image.INTERPOLATE_LANCZOS)
					im.convert(Image.FORMAT_RGB8)
					pafta.blit_rect(im, Rect2i(0, 0, cw, ch), Vector2i((i % 2) * 5 * cw + kol * cw, (i / 2) * ch))
			for a in ms:
				for w in a[0].weapons:
					var n: Node3D = w["node"]
					var sp := CharacterModel._z_span(n)
					var ab: AABB = (n as MeshInstance3D).mesh.get_aabb() if n is MeshInstance3D else SFProps._bounds(n)
					if st == "bekle":
						print("OLCU %s %s tur %s boy %.2f..%.2f en %.2f kal %.2f stil %s el_y %.2f" % [w["id"], w["side"], w["kind"], sp.x, sp.y, ab.size.y, ab.size.x, Gear.ITEMS.get(w["id"], {}).get("weapon", {}).get("style", "?"), (w["hand"] as Node3D).global_position.y - (a[1] as Vector3).y])
					elif st == "kin" and w["sheath"] != null:
						var z: Vector3 = n.transform.basis.orthonormalized().z
						print("KIN %s %s ebeveyn_kin %s z (%.2f %.2f %.2f) konum %s cocuk %d %s" % [w["id"], w["side"], n.get_parent() == w["sheath"], z.x, z.y, z.z, n.position.snapped(Vector3.ONE * 0.01), n.get_child_count(), n.get_class()])
			kol += 1
		pafta.save_jpg("res://../_tmp/silah/%s_%02d.jpg" % [etk, no], 0.9)
		print("SILAH pafta %d %s sn %.1f" % [no, grup, Time.get_ticks_msec() / 1000.0])
		no += 1
		for a in ms:
			a[0].queue_free()
			a[2].queue_free()
		await get_tree().process_frame
	print("SILAH BITTI")
	get_tree().quit()
