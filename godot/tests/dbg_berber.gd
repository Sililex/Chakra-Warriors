extends Node
## Berber: odaya gir, konuş, otur, saç değiştir (öteki yönlerden bak), kabul / vazgeç, kalk. Köy yüklenmeden: VID ile oda doğrudan açılır.
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _foto(ad: String) -> void:
	for i in 3: await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1600, 900)
	im.save_jpg("res://../_tmp/berber/oyun_%s.jpg" % ad, 0.88)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(75.0, true, false, true).timeout.connect(func(): print("BERBER bekci: sure doldu"); get_tree().quit())   # bekci
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "suiton", "village": "konoha", "hair_style": "kısa", "hair": Color(0.3, 0.3, 0.36), "top": Color(0.4, 0.42, 0.46), "skin": Color(0.95, 0.8, 0.68), "eye": Color(0.4, 0.5, 0.6)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null:
		await _w(0.3)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 1, 0))
	await _w(1.0)
	var B = LazyFx.g("Berber").I()
	var II = Interiors.inst
	for vid in OS.get_environment("VID").split(",", false):
		var it := {"pos": pl.global_position, "radius": 3.0, "kind": "enter", "label": "", "room": "berber", "alias": "berber", "vid": vid, "out": pl.global_position}
		await II.enter(it)
		await _w(1.6)
		print("BERBER ", vid, " icerde ", II.inside, " kisi ", II.npcs.map(func(n): return n.display if "display" in n else n.role), " nokta ", II.items.map(func(x): return [x["kind"], x["label"]]))
		var cam := Camera3D.new()
		main.add_child(cam)
		cam.fov = 70.0
		cam.global_position = II.L(-3.4, 2.4, 1.0)
		cam.look_at(II.L(1.6, 0.6, 5.6))
		cam.current = true
		Hud.show_game_hud(false)
		await _foto(vid + "_oda")
		cam.global_position = II.L(3.0, 1.35, 4.4)
		cam.look_at(II.L(1.35, 0.7, 2.9))
		cam.fov = 45.0
		await _foto(vid + "_musteri_yakin")
		cam.queue_free()
		pl.cam.current = true
		Hud.show_game_hud(true)
		var ko: Dictionary = {}
		for x in II.items:
			if x["kind"] == "berber": ko = x
		if vid != OS.get_environment("VID").split(",")[0]:
			await II.exit()
			await _w(0.6)
			continue
		pl.global_position = II.L(-1.9, 0.05, 5.2)
		await _w(0.4)
		Progress.interact(ko) if Progress.has_method("interact") else B.konus(ko)
		await _w(0.6)
		print("BERBER konusma ", Hud.last_dialog)
		await _foto("konusma")
		Hud.close_dialog()
		Game.profile["ryo"] = 500
		var s0 := String(Game.profile["look"]["hair_style"])
		await B.ac(ko)
		await _w(2.0)
		print("BERBER fare ", Input.mouse_mode, " (0 = gorunur)")
		print("BERBER oturdu ", pl.model.current, " kalca ", snappedf(B._bone(pl, "Hips").y - II.origin.y, 0.01), " bas ", snappedf(B.bas.y - II.origin.y, 0.01))
		await _foto("1_oturdu")
		var VF = preload("res://scripts/actors/vroid_face.gd")
		var hs: Array = VF.sets("HairSet").keys()
		hs.sort()
		Game.profile["look"]["hair_style"] = VF.hair_set(hs[7])
		Game.profile["look"]["hair"] = Color(0.75, 0.25, 0.15)
		var t0 := Time.get_ticks_msec()
		B._degis()
		print("BERBER sac degisimi ms ", Time.get_ticks_msec() - t0)
		await _w(0.25)
		await _foto("2_kesim")
		await _w(1.2)
		for b in [1, 3]:
			B.bakis = b
			B._kamera()
			await _w(0.3)
			await _foto("3_bakis_%d" % b)
		B.bakis = 0
		B._kamera()
		print("BERBER dugme ", B.tamam.text)
		await B.bitir(false)
		await _w(0.4)
		print("BERBER vazgec: sac geri ", String(Game.profile["look"]["hair_style"]) == s0, " para ", Game.profile["ryo"], " acik ", B.acik, " ui ", Game.ui_open, " kilit ", snappedf(float(pl.input_locked), 0.1))
		await B.ac(ko)
		await _w(0.4)
		Game.profile["look"]["hair_style"] = VF.hair_set(hs[12])
		B._degis()
		await _w(0.6)
		await B.bitir(true)
		await _w(0.5)
		print("BERBER kabul: sac yeni ", String(Game.profile["look"]["hair_style"]) == VF.hair_set(hs[12]), " para ", Game.profile["ryo"], " fizik ", pl.is_physics_processing(), " kam ", pl.cam.current, " berber yerinde ", ko["npc"].global_position.distance_to(II.L(-1.9, 0.05, 7.3)) < 0.6)
		await _foto("4_sonra")
		Game.profile["ryo"] = 10
		await B.ac(ko)
		print("BERBER parasiz ", Hud.last_dialog, " acik ", B.acik)
		Hud.close_dialog()
		await II.exit()
		await _w(0.6)
	await B.ac({"kendin": true})
	await _w(2.0)
	print("BERBER fare kendin ", Input.mouse_mode, " (0 = gorunur)")
	await _w(0.7)
	await _foto("5_kendin")
	Game.profile["look"]["hair"] = Color(0.9, 0.9, 0.92)
	B._degis()
	await _w(0.8)
	await _foto("6_kendin_kesti")
	await B.bitir(true)
	print("BERBER kendin bitti ", B.acik, " para ", Game.profile["ryo"])
	main._toggle_panel(func(): LazyFx.g("Menus").ninja_menu(main, "wardrobe")) if main.has_method("_toggle_panel") else null
	LazyFx.g("Menus")._eq_slot = "sac"
	LazyFx.g("Menus").ninja_menu(main, "wardrobe")
	await _w(0.8)
	await _foto("7_ekipman")
	print("BERBER bitti")
	get_tree().quit()
