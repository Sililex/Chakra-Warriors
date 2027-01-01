extends Node
## Takılışa göre saç: BW_WEARS (virgüllü; "yok" = bantsız), BW_HAIR saç biçimi; önden + yandan yakın çekim -> _tmp/shots/bw/
var main: Node
var OUT := (ProjectSettings.globalize_path("res://").trim_suffix("/").get_base_dir() + "/_tmp/shots/bw/")
func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "hair": Color(0.05, 0.05, 0.06), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.2), "village": "konoha"}
	main._start_new_game()
	Game.world.env.time_of_day = 0.45
	await get_tree().create_timer(4.0).timeout
	Hud.visible = false
	var pl = main.player
	var cam = Camera3D.new()
	get_tree().current_scene.add_child(cam)
	cam.current = true
	cam.fov = 30.0
	var wears = OS.get_environment("BW_WEARS").split(",") if OS.get_environment("BW_WEARS") != "" else PackedStringArray(["yok", "alin", "sakura", "zabuza", "kakashi"])
	var hairs = OS.get_environment("BW_HAIR").split(",") if OS.get_environment("BW_HAIR") != "" else PackedStringArray(["diken"])
	if OS.get_environment("BW_HAIR") == "ALL":
		hairs = PackedStringArray(CharacterModel.hair_styles_for("m"))
		print("BW hairs ", hairs)
	var base = pl.global_position + Vector3(0, 0, -6.0)
	var k = 0
	for hs in hairs:
		for w in wears:
			var lk = CharacterModel.default_look()
			lk["gender"] = "m"
			lk["hair_style"] = hs
			lk["hair"] = Color(0.05, 0.05, 0.06)
			lk["own_hair"] = true
			if OS.get_environment("BW_VIL") != "":
				var vv: PackedStringArray = OS.get_environment("BW_VIL").split(",")
				lk["village"] = vv[k % vv.size()].trim_suffix("_k")
				lk["band_style"] = "slashed" if vv[k % vv.size()].ends_with("_k") else "head"
			if w.begins_with("hs:"):
				lk["band"] = null
				lk["band_style"] = "none"
				lk["head_style"] = w.substr(3)
				lk["headgear"] = Color(0.6, 0.12, 0.1)
			elif w == "yok":
				lk["band"] = null
				lk["band_style"] = "none"
			else:
				lk["band"] = Color(0.6, 0.12, 0.1) if w == "sakura" else Color(0.15, 0.2, 0.45)
				if OS.get_environment("BW_VIL") == "":
					lk["band_style"] = "head"
				lk["band_wear"] = w
				if w in ["kol", "kusak", "boyun"]:
					lk["sleeves"] = false   # kolu / göğsü örten üst giysi bandı saklamasın
			var cm = CharacterModel.new()
			get_tree().current_scene.add_child(cm)
			cm.setup(lk)
			var at = base + Vector3((k % 6) * 3.0, 0, 0)   # sıra uzayınca kamera binanın içine giriyordu
			at.y = Game.ground_height(at.x, at.z)
			cm.global_position = at
			for f in 30:   # gölgelendirici derlemesi bitmeden çekilen kareler siyah / gri çıkıyordu
				await get_tree().process_frame
			var v = 0
			for d in ([Vector3(0, 0, -1)] if OS.get_environment("BW_V") == "1" else ([Vector3(0, 0, -1), Vector3(0.7, 0, -0.7), Vector3(0, 0, 1)] if OS.get_environment("BW_V") == "3" else [Vector3(0, 0, -1), Vector3(0.7, 0, -0.7)])):
				var tg = at + Vector3(0, {"bel": 1.05, "kol": 1.3, "kusak": 1.3, "boyun": 1.45}.get(w, 1.62), 0)
				var far: float = 1.3 if not w in ["bel", "kol", "kusak"] else 1.9
				var dd = (cm.global_transform.basis * d).normalized()
				cam.global_position = tg + dd * far + Vector3(0, 0.08, 0)
				cam.look_at(tg)
				for f2 in 8:
					await get_tree().process_frame
				var img = get_viewport().get_texture().get_image()
				img.resize(img.get_width() / 3, img.get_height() / 3)
				img.save_png(OUT + "%s_%s_%d.png" % [hs, w.replace(":", "_"), v])
				v += 1
			cm.queue_free()
			k += 1
	print("BW bitti")
	get_tree().quit()
