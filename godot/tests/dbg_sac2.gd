extends Node
## İki renkli saç: altı desen x ön / yan / arka; kayda yazılıp geri okunan renk; yaşlıda ağarma.
## AD=appdata_kul bash _tmp/sinav/kos3.sh dbg_sac2 sac2 90 TEST_ALANI=1   Çıktı: _tmp/sac2/*.jpg
var main: Node
const OUT := "D:/Naruto 3D Game/_tmp/sac2/"


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _cek(ad: String) -> void:
	for _i in 3:
		await RenderingServer.frame_post_draw
	var im: Image = get_viewport().get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	im.save_jpg(OUT + ad + ".jpg", 0.93)
	print("CEKILDI ", ad)


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "top": Color(0.3, 0.3, 0.35), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2),
		"sac2": "tutam", "sac2_c": Color(0.9, 0.9, 0.92), "sac2_n": 3, "sac2_k": false}
	main._start_new_game()
	Hud.show_game_hud(false)
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 0.3, 0))
	await _w(2.0)
	Hud.close_dialog()
	print("OYUNCU sac2 ", CharacterModel.SAC2_KEYS.map(func(k): return Game.profile["look"].get(k)))
	print("KAYIT ", Game.save_game())
	var d = Game._slot_data(95)
	print("OKUNAN ", CharacterModel.SAC2_KEYS.map(func(k): return [typeof(d["look"].get(k)), d["look"].get(k)]) if d is Dictionary else "YOK", " renk ", CharacterModel.sac2_renk(d["look"]) if d is Dictionary else "")
	var VF = preload("res://scripts/actors/vroid_face.gd")
	var hs: Array = VF.sets("HairSet").keys()
	hs.sort()
	var cc := Camera3D.new()
	main.add_child(cc)
	cc.current = true
	main.world.env.time_of_day = 0.5
	var en := Environment.new()
	en.background_mode = Environment.BG_COLOR
	en.background_color = Color(0.835, 0.855, 0.865)
	en.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	en.ambient_light_color = Color(0.62, 0.64, 0.7)
	en.ambient_light_energy = 0.6
	cc.environment = en
	cc.projection = Camera3D.PROJECTION_ORTHOGONAL
	cc.size = 1.5
	cc.near = 0.05
	cc.far = 40.0
	Hud.visible = false
	var yer := Game.TEST_BAHCE + Vector3(30, 1500, 0)
	var ds: Array = CharacterModel.SAC2.keys().slice(1)
	for tur in 2:   # kısa saçlı erkek, uzun saçlı kadın
		var L := []
		for i in ds.size() * 3:
			var lk := {"gender": "m" if tur == 0 else "f", "hair_style": VF.hair_set(hs[(3 if tur == 0 else 11) + i / 3 % 3]), "keep_hair": true, "own_hair": true, "hair": Color(0.2, 0.13, 0.09), "eye": Color(0.2, 0.2, 0.2), "skin": Color(0.96, 0.8, 0.66),
				"sac2": ds[i / 3], "sac2_c": Color(0.9, 0.9, 0.92) if tur == 0 else Color(0.2, 0.62, 0.62), "sac2_n": 3, "sac2_k": i / 3 % 2 == 1}
			lk.merge(CharacterModel.default_look(), false)
			var m = CharacterModel.new()
			main.add_child(m)
			m.global_position = yer + Vector3((i % 9 - 4) * 0.29, (0.5 - i / 9) * 0.62 - 1.55, 0)
			m.setup(lk)
			m.rotation.y = [0.0, PI * 0.5, PI][i % 3]
			L.append(m)
		cc.global_position = yer + Vector3(0, 0, 6)
		cc.look_at(yer)
		await _w(1.5)
		await _cek("desen_%d" % tur)
		for m in L:
			m.queue_free()
	# yaş: aynı kişi 25 / 50 / 80
	for i in 3:
		var lk := {"gender": "m", "hair_style": VF.hair_set(hs[5]), "keep_hair": true, "own_hair": true, "hair": Color(0.2, 0.13, 0.09), "skin": Color(0.96, 0.8, 0.66), "sac2": "yarim", "sac2_c": Color(0.75, 0.25, 0.15), "sac2_n": 3, "years": [25.0, 50.0, 80.0][i], "age_seed": "a"}
		lk.merge(CharacterModel.default_look(), false)
		var m = CharacterModel.new()
		main.add_child(m)
		m.global_position = yer + Vector3((i - 1) * 0.6, -1.55, 0)
		m.setup(lk)
	await _w(1.5)
	await _cek("yas")
	print("SAC2 BITTI")
	get_tree().quit()
