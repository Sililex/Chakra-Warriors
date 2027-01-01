extends Node
## Kıyafetin eski (oyun tarifi) ve yeni (Blender, data/el_bl) hâli oyunun içinde yan yana: set başına tek resim.
## Üst sıra erkek, alt sıra kadın; sütunlar: önden eski|yeni, yandan eski|yeni, arkadan eski|yeni, koşu arkadan eski|yeni, omuz yakın eski|yeni
## Çalıştır: AD=appdata_kul bash _tmp/sinav/kos3.sh dbg_kiyafet_kiyas kiyas 600 TEST_ALANI=1 [IDS=a,b] [TEK=1 yalnız yeni]
## Çıktı: _tmp/kiyafet_bl/kiyas/<set>.jpg
var main: Node
var kam_yon := 0.0
const OUT := "D:/Naruto 3D Game/_tmp/kiyafet_bl/kiyas/"
const EN := 0.98
const BOY := 2.02


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "top": Color(0.32, 0.36, 0.42), "pants": Color(0.22, 0.24, 0.28), "skin": Color(0.9, 0.72, 0.58), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	Hud.show_game_hud(false)
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 0.3, 0))
	await _w(2.5)
	Hud.close_dialog()
	pl.input_locked = 99.0
	main.world.env.time_of_day = 0.42
	var cc := Camera3D.new()
	main.add_child(cc)
	cc.current = true
	main.world.env.time_of_day = 0.5
	await _w(3.0)
	var yer := Game.TEST_BAHCE + Vector3(30, 1500, 0)
	var en := Environment.new()
	en.background_mode = Environment.BG_COLOR
	en.background_color = Color(0.835, 0.855, 0.865)
	en.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	en.ambient_light_color = Color(0.62, 0.64, 0.7)
	en.ambient_light_energy = 0.6
	cc.environment = en
	cc.global_position = yer + Vector3(0, 1, 5)
	await _w(1.5)
	for dl in main.find_children("*", "DirectionalLight3D", true, false):
		if dl.visible:
			var sd: Vector3 = dl.global_transform.basis.z
			print("GUNES %s yon %s renk %s guc %.2f" % [dl.name, str(sd), str(dl.light_color), dl.light_energy])
			if dl.light_energy > 0.2 and kam_yon == 0.0:
				kam_yon = atan2(sd.x, sd.z) + deg_to_rad(40.0)
	Hud.visible = false
	DirAccess.make_dir_recursive_absolute(OUT)
	Cheats.weather = OS.get_environment("HAVA") if OS.get_environment("HAVA") != "" else "clear"   # fotografa yagmur girmesin
	var ids: Array = Array(OS.get_environment("IDS").split(",", false))
	if OS.get_environment("YENI") != "":   # önce sıfırdan modellenen hâli (_tmp/kiyafet_bl/yeni) oyuna aktar, sonra çek
		var tasi = load("res://tests/el_tasi.gd").new()
		for q in ids:
			for g in ["m", "f"]:
				print("TASI ", q, "_", g, " ", tasi._yaz(q + "_" + g, tasi.YENI))
		tasi.free()
	if ids.is_empty():
		for fn in DirAccess.get_files_at("res://data/el_bl"):
			var a := String(fn).trim_suffix(".remap")
			if a.ends_with("_m.res") or a.ends_with("_f.res"):
				var q := a.trim_prefix("t9_").trim_suffix(".res").left(-2)
				if not q in ids:
					ids.append(q)
	var par := OS.get_environment("PARCA").split("/", false)   # 0/2: listenin yarısı
	var SE = CharacterModel.SetEl
	var kd := Vector3(sin(kam_yon), 0, cos(kam_yon))
	var ks: Vector3 = Vector3.UP.cross(kd).normalized()
	cc.projection = Camera3D.PROJECTION_ORTHOGONAL
	cc.near = 0.05
	cc.far = 40.0
	var gor := [["idle", 0.0], ["idle", 90.0], ["idle", 180.0], ["run", 150.0]]
	var gv := OS.get_environment("GOR")   # GOR=walk:0:0.0,walk:150:0.5,...  (hareket:açı:başlangıç sn), dört tane
	if gv != "":
		gor.clear()
		for q in gv.split(",", false):
			var u := q.split(":")
			gor.append([u[0], float(u[1]), float(u[2]) if u.size() > 2 else 0.0])
	var ek_ad := OS.get_environment("GOR_AD")
	var no := -1
	for sid in ids:
		no += 1
		if par.size() == 2 and no % int(par[1]) != int(par[0]):
			continue
		var L := []
		for yeni in [0, 1]:
			OS.set_environment("EL_ESKI", "" if yeni else "1")
			for gi in 2:
				var g: String = ["m", "f"][gi]
				SE._cache.erase("%s|%s" % [sid, g])
				for k in gor.size():
					var lk := {"gender": g, "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "eye": Color(0.2, 0.2, 0.2), "skin": Color(0.9, 0.72, 0.58), "top": Color(0.32, 0.36, 0.42), "top2": Color(0.32, 0.36, 0.42), "pants": Color(0.22, 0.24, 0.28), "face_id": 0, "age": "adult"}
					Gear.preview_set_look(lk, sid)
					var m = CharacterModel.new()
					main.add_child(m)
					var sut = k * 2 + yeni
					m.global_position = yer + ks * ((sut - 3.5) * EN) + Vector3.UP * (BOY * (1 - gi))
					m.setup(lk)
					m.rotation.y = kam_yon + PI - deg_to_rad(float(gor[k][1]))
					L.append([m, gor[k][0], float(gor[k][2]) if gor[k].size() > 2 else 0.0])
				for _i in 40:
					if L[-1][0].anim != null and L[-1][0].built:
						break
					await get_tree().process_frame
		OS.set_environment("EL_ESKI", "")
		for e in L:
			e[0].play(e[1], 0.0, 1.0, true)
			if e[2] > 0.0 and e[0].anim:
				e[0].anim.seek(e[2], true)
		await _w(0.75 if gv == "" else 0.12)
		for e in L:
			e[0].set_process(false)
			if e[0].anim:
				e[0].anim.pause()
		cc.size = BOY * 2.0 + 0.1
		var c: Vector3 = yer + Vector3.UP * (BOY - 0.07)
		cc.global_position = c + kd * 12.0
		cc.look_at(c, Vector3.UP)
		for _i in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var im: Image = get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		im.save_jpg(OUT + sid + ek_ad + ".jpg", 0.93)
		# omuz / sırt yakın: her bedenin arka görünüşü (eski, yeni)
		for gi in 2:
			cc.size = 0.62
			var c2: Vector3 = yer + ks * (1.0 * EN) + Vector3.UP * (BOY * (1 - gi) + (1.36 if gi == 0 else 1.24))
			cc.size = 1.12
			cc.global_position = c2 + kd * 12.0 + Vector3.UP * 2.0
			cc.look_at(c2, Vector3.UP)
			for _i in 2:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			im = get_viewport().get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			im.save_jpg(OUT + sid + ek_ad + "_%s_y.jpg" % ["m", "f"][gi], 0.9)
		for e in L:
			e[0].queue_free()
		await get_tree().process_frame
		print("KIYAS ", sid)
	print("KIYAS BITTI")
	get_tree().quit()
