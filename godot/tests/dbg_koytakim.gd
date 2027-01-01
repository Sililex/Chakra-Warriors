extends Node
## Konoha + Suna takımları (y_koy.py) oyunun içinde: erkek üst sıra, kadın alt sıra. ADIM=tasi: _tmp/kiyafet_bl/yeni'den aktar + omuz bilgisini hesaplayıp dosyaya yaz
## Çalıştır: AD=appdata_kul bash _tmp/sinav/kos3.sh dbg_koytakim koytakim 110 TEST_ALANI=1 [ADIM=tasi]   Çıktı: _tmp/kiyafet_bl/kiyas/koytakim_*.jpg
var main: Node
const OUT := "D:/Naruto 3D Game/_tmp/kiyafet_bl/kiyas/"
const EN := 0.92
const BOY := 2.02


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _cek(ad: String) -> void:
	for _i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var im: Image = get_viewport().get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	im.save_jpg(OUT + ad + ".jpg", 0.93)
	print("CEKILDI ", ad)


func _ready() -> void:
	var SE = CharacterModel.SetEl
	var K4 := ["set_kogarashi", "set_kuretake", "set_shamal", "set_hakusa"]
	var ids: Array = K4 + K4
	if OS.get_environment("ADIM") == "tasi":
		var tasi = load("res://tests/el_tasi.gd").new()
		for i in 8:
			var ad := "%s_%s" % [ids[i], "m" if i < 4 else "f"]
			print("TASI ", ad, " ", tasi._yaz(ad, tasi.YENI))
		tasi.free()
		for i in 8:   # açılışta birinin giydiği eski kopya değil, yeni dosya
			var q: String = ids[i]
			var g: String = "m" if i < 4 else "f"
			var tm = load("res://scripts/core/mesh_arr.gd").load_lean("res://data/el_bl/t9_%s_%s.res" % [q, g])
			SE._cache["%s|%s" % [q, g]] = [tm, tm.get_meta("dg", [])]
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "top": Color(0.32, 0.36, 0.42), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	Hud.show_game_hud(false)
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 0.3, 0))
	await _w(2.0)
	Hud.close_dialog()
	pl.input_locked = 99.0
	print("OYUNCU seti: ", Gear.equipped(Game.profile, "set").get("id"), " look: ", Game.profile["look"].get("set_id"), " / start: ", Game.profile["look"].get("start_set"))
	var cc := Camera3D.new()
	main.add_child(cc)
	cc.current = true
	main.world.env.time_of_day = 0.5
	await _w(2.0)
	var yer := Game.TEST_BAHCE + Vector3(30, 1500, 0)
	var en := Environment.new()
	en.background_mode = Environment.BG_COLOR
	en.background_color = Color(0.835, 0.855, 0.865)
	en.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	en.ambient_light_color = Color(0.62, 0.64, 0.7)
	en.ambient_light_energy = 0.6
	cc.environment = en
	cc.global_position = yer + Vector3(0, 1, 5)
	await _w(1.0)
	var kam := 0.0
	for dl in main.find_children("*", "DirectionalLight3D", true, false):
		if dl.visible and dl.light_energy > 0.2:
			var sd: Vector3 = dl.global_transform.basis.z
			kam = atan2(sd.x, sd.z) + deg_to_rad(40.0)
			break
	Hud.visible = false
	Cheats.weather = "clear"
	cc.projection = Camera3D.PROJECTION_ORTHOGONAL
	cc.near = 0.05
	cc.far = 40.0
	var kd := Vector3(sin(kam), 0, cos(kam))
	var ks: Vector3 = Vector3.UP.cross(kd).normalized()
	var L := []
	for i in 8:
		var sid: String = ids[i]
		var g: String = "m" if i < 4 else "f"
		var lk := {"gender": g, "hair_style": "kısa" if g == "m" else "uzun", "hair": Color(0.12, 0.1, 0.1), "eye": Color(0.2, 0.2, 0.2), "skin": Color(0.96, 0.8, 0.66) if i % 4 != 2 else Color(0.68, 0.5, 0.36), "age": "adult"}
		lk.merge(CharacterModel.default_look(), false)
		if OS.get_environment("YAS") != "":
			lk["age"] = OS.get_environment("YAS")
		Gear.preview_set_look(lk, sid)
		if OS.get_environment("BOYA") != "":   # BOYA=ust,alt (hex): yaratma ekranındaki üst / alt rengi
			lk["set_dye"] = Array(OS.get_environment("BOYA").split(","))
		var m = CharacterModel.new()
		main.add_child(m)
		m.global_position = yer + ks * ((i % 4 - 1.5) * EN) + Vector3.UP * (BOY * (1 - i / 4))
		m.setup(lk)
		L.append(m)
		print("MODEL ", sid, " hazir ", SE.has(sid), " onbellek ", SE._cache.has("%s|%s" % [sid, g]))
	await _w(1.0)
	if OS.get_environment("ADIM") == "tasi":   # omuz örtüsü / renk ailesi ilk kurulumda hesaplandı: dosyada hazır dursun
		for i in 8:
			var sid: String = ids[i]
			var g: String = "m" if i < 4 else "f"
			var ms: ArrayMesh = SE._cache["%s|%s" % [sid, g]][0]
			var kad = ms.get_meta("_kad") if ms.has_meta("_kad") else null   # uzaklık kademesi işareti oyundaki kopyaya ait: dosyaya girmez
			ms.remove_meta("_kad")
			print("YAZ ", sid, " ", load("res://scripts/core/mesh_arr.gd").save_lean(ms, "res://data/el_bl/t9_%s_%s.res" % [sid, g]), " ", ms.get_meta_list())
			if kad != null:
				ms.set_meta("_kad", kad)
	for t in [["on", "idle", 0.0, 0.3], ["arka", "idle", 180.0, 0.3], ["kosu_on", "run", 25.0, 0.1], ["kosu_arka", "run", 160.0, 0.35], ["yuru", "walk", 70.0, 0.4]]:
		for m in L:
			m.set_process(true)
			m.rotation.y = kam + PI - deg_to_rad(float(t[2]))
			m.play(t[1], 0.0, 1.0, true)
			if m.anim:
				m.anim.seek(float(t[3]), true)
		await _w(0.15)
		for m in L:
			m.set_process(false)
			if m.anim:
				m.anim.pause()
		cc.size = BOY * 2.0 + 0.1
		var c: Vector3 = yer + Vector3.UP * (BOY - 0.07)
		cc.global_position = c + kd * 12.0
		cc.look_at(c, Vector3.UP)
		await _cek("koytakim_%s%s" % [OS.get_environment("YAS") + ("b_" if OS.get_environment("BOYA") != "" else ""), t[0]])
		if t[0] in ["on", "yuru"]:   # ayaklar yakın
			for k in 2:
				var c2: Vector3 = yer + Vector3.UP * (BOY * (1 - k) + 0.28)
				cc.size = 2.55
				cc.keep_aspect = Camera3D.KEEP_HEIGHT
				cc.size = 1.45
				c2 = yer - ks * 1.0 * EN + Vector3.UP * (BOY * (1 - k) + 0.40)
				cc.global_position = c2 + kd * 12.0 + Vector3.UP * 2.5
				cc.look_at(c2, Vector3.UP)
				await _cek("koytakim_%sayak_%s_%s" % [OS.get_environment("YAS") + ("b_" if OS.get_environment("BOYA") != "" else ""), t[0], ["m", "f"][k]])
	get_tree().quit()
