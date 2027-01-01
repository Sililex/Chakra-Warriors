extends Node
## Mod açıkken kıyafet / saç değişince modun görünüşü kalıyor mu (liste 54). TEST_ALANI=1. -> _tmp/tokumu/mod_gorunus.jpg
## satır = mod; sütun = mod açık, kıyafet değişti (0.2 sn), saç değişti (oyun duraklı), mod kapandı
var main: Node
var kareler: Array = []
var cam: Camera3D
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _cek() -> void:
	var pl = Game.player
	var h: Vector3 = pl.global_position + Vector3(0, 1.0, 0)
	cam.global_position = h + pl.model.global_transform.basis.z.normalized().rotated(Vector3.UP, 0.4) * 3.6 + Vector3(0, 0.3, 0)
	cam.look_at(h)
	cam.current = true
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	var k := mini(im.get_width(), im.get_height())
	im = im.get_region(Rect2i((im.get_width() - k) / 2, 0, k, k))
	im.resize(330, 330)
	im.convert(Image.FORMAT_RGB8)
	kareler.append(im)
func _parca(st: Dictionary) -> String:
	var pl = Game.player
	var n := 0
	for x in st.get("nodes", []):
		if is_instance_valid(x) and pl.model.is_ancestor_of(x): n += 1
	return "%d/%d" % [n, (st.get("nodes", []) as Array).size()]
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "uzumaki", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.75, 0.2, 0.12)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(1.5)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	var pr: Dictionary = Game.profile
	pr["rank"] = 4
	pr["level"] = 90
	var pl = Game.player
	cam = Camera3D.new()
	cam.fov = 34
	main.add_child(cam)
	pr["jinchuriki"] = "kurama"
	pl.rebuild_model()
	await _w(0.6)
	var hs: Array = CharacterModel.hair_styles_for("m").filter(func(h): return h != "kel")
	var md = pl.combat.modes
	for mod in (Array(OS.get_environment("MODLAR").split(",")) if OS.get_environment("MODLAR") != "" else ["ortu3", "ortu5", "chakra", "bag", "kcm", "sage"]):
		pl.max_chakra = 5000.0
		pl.chakra = 5000.0
		var st: Dictionary = {}
		match mod:
			"ortu3", "ortu5":
				md.cloak.level = int(mod.right(1))
				LazyFx.g("CloakLook").apply(pl.model, md.cloak.look_st, "kurama", md.cloak.level, false)
				st = md.cloak.look_st
			"chakra", "bag":
				var o = LazyFx.g("BijuModes")
				pr["jinchuriki"] = "matatabi"
				var bb: Dictionary = TailedBeasts.beasts().get_or_add("matatabi", {})
				bb["unbound"] = true
				bb["trust"] = 85.0
				if not TailedBeasts.bound("matatabi"): print("MG bağ yok: ", o.lock_reason(1))
				o.start(1 if mod == "chakra" else 2)
				st = o.look
			"kcm":
				var parts = LazyFx.g("NinjutsuFXC")._kcm_shroud(LazyFx.g("PathJutsu").get_pinst(), pl)
				st = {"nodes": parts}
				pl.add_look_hook("kcm", func(_nm, _om): st["nodes"].append_array(LazyFx.g("NinjutsuFXC")._kcm_shroud(LazyFx.g("PathJutsu").get_pinst(), pl)))
			"sage":
				pl.model.set_sage(1)
				pl.add_look_hook("sage", func(nm, _om): nm.set_sage(1))
		await _w(1.0)
		await _cek()
		var a := _parca(st)
		pr["look"]["set"] = ["konoha_jonin", "suna_jonin"][kareler.size() / 4 % 2]
		pl.rebuild_model()
		await _w(0.2)
		await _cek()
		var b := _parca(st)
		get_tree().paused = true
		pr["look"]["hair_style"] = hs[(kareler.size() * 3) % hs.size()]
		pl.rebuild_model()
		await _w(1.2)
		await _cek()
		var c := _parca(st)
		get_tree().paused = false
		match mod:
			"ortu3", "ortu5":
				md.cloak.level = 0
				LazyFx.g("CloakLook").clear(md.cloak.look_st)
			"chakra", "bag":
				LazyFx.g("BijuModes").stop()
				pr["jinchuriki"] = "kurama"
			"kcm":
				pl.remove_look_hook("kcm")
				for x in st["nodes"]:
					if is_instance_valid(x): x.queue_free()
				LazyFx.g("CloakLook").clear(pl.get_meta("kcm_strip"))
				pl.remove_meta("kcm_strip")
			"sage":
				pl.remove_look_hook("sage")
				pl.model.set_sage(0)
		await _w(0.5)
		await _cek()
		print("MG %s: mod açık %s, kıyafet değişti %s, saç değişti %s" % [mod, a, b, c])
	var W := Image.create(330 * 8, 330 * 3, false, Image.FORMAT_RGB8)
	for k in kareler.size():
		W.blit_rect(kareler[k], Rect2i(0, 0, 330, 330), Vector2i(330 * (k % 8), 330 * (k / 8)))
	W.save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/tokumu/mod_gorunus.jpg"), 0.9)
	print("MG BITTI")
	get_tree().quit()
