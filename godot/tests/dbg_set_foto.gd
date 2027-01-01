extends Node
## Verilen kıyafetler oyunun içinde, düz fonda boy sırası. KIM=set_v_konoha_noragi_m,..  SUT=sütun  AD=çıktı adı  POZ=on,arka,kosu_on,kosu_arka,yuru
## ADIM=tasi: önce _tmp/kiyafet_bl/yeni'den aktarır, ilk kurulumda hesaplanan bilgilerle dosyaya yazar. YALNIZ=1: yalnız aktarır, fotoğraf çekmez
## Çalıştır: AD=.. bash _tmp/sinav/kos3.sh dbg_set_foto <etiket> 110 TEST_ALANI=1 KIM=.. AD_=..   Çıktı: _tmp/kiyafet_bl/kiyas/<AD_>_*.jpg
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
	var KL := OS.get_environment("KL") if OS.get_environment("KL") != "" else "yeni"   # modelin okunacağı klasör (ayakli: kendi dosyası üstünde ayakkabı takılanlar)
	var ids: Array = Array(OS.get_environment("KIM").split(",", false))
	if OS.get_environment("KIM_DOSYA") != "":
		ids = Array(FileAccess.get_file_as_string(OS.get_environment("KIM_DOSYA")).strip_edges().replace("\r", "").split("\n", false))
	ids = ids.filter(func(q): return FileAccess.file_exists(("D:/Naruto 3D Game/_tmp/kiyafet_bl/" + KL + "/%s.bin" if OS.get_environment("ADIM") == "tasi" else "res://data/el/t9_%s.res") % q))   # eksik dosya testi durdurmasın
	var SUT := maxi(1, int(OS.get_environment("SUT")) if OS.get_environment("SUT") != "" else 10)
	var SAT := ceili(float(ids.size()) / SUT)
	var AD_ := OS.get_environment("AD_")
	var tasi_mi := OS.get_environment("ADIM") == "tasi"
	if OS.get_environment("ADIM") == "tasi":
		var tasi = load("res://tests/el_tasi.gd").new()
		for q in ids:
			var ad := String(q)
			print("TASI ", ad, " ", tasi._yaz(ad, "D:/Naruto 3D Game/_tmp/kiyafet_bl/" + KL + "/"))
		tasi.free()
		for q in ids:   # açılışta birinin giydiği eski kopya değil, yeni dosya
			var g := String(q).right(1)
			var tm = load("res://scripts/core/mesh_arr.gd").load_lean("res://data/el_bl/t9_%s.res" % q)
			SE._cache["%s|%s" % [String(q).left(-2), g]] = [tm, tm.get_meta("dg", [])]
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
	for i in ids.size():
		var sid: String = String(ids[i]).left(-2)
		var g: String = String(ids[i]).right(1)
		var lk := {"gender": g, "hair_style": "kısa" if g == "m" else "uzun", "hair": Color(0.12, 0.1, 0.1), "eye": Color(0.2, 0.2, 0.2), "skin": Color(0.96, 0.8, 0.66)}
		lk.merge(CharacterModel.default_look(), false)
		Gear.preview_set_look(lk, sid)
		if OS.get_environment("BOYA") != "":
			lk["set_dye"] = Array(OS.get_environment("BOYA").split(","))
		var m = CharacterModel.new()
		main.add_child(m)
		m.global_position = yer + ks * ((i % SUT - (SUT - 1) * 0.5) * EN) + Vector3.UP * (BOY * (SAT - 1 - i / SUT))
		m.setup(lk)
		if tasi_mi:
			await get_tree().process_frame
			var ms: ArrayMesh = SE._cache["%s|%s" % [sid, g]][0]
			var kad = ms.get_meta("_kad") if ms.has_meta("_kad") else null   # uzaklık kademesi işareti oyundaki kopyaya ait: dosyaya girmez
			ms.remove_meta("_kad")
			print("YAZ ", ids[i], " ", load("res://scripts/core/mesh_arr.gd").save_lean(ms, "res://data/el_bl/t9_%s.res" % ids[i]))
			if kad != null:
				ms.set_meta("_kad", kad)
		if OS.get_environment("YALNIZ") != "":
			m.queue_free()
			SE._cache.erase("%s|%s" % [sid, g])
			continue
		L.append(m)
	await _w(1.0)
	var pozlar := OS.get_environment("POZ").split(",", false) if OS.get_environment("POZ") != "" else PackedStringArray(["on", "arka"])
	for t in [["on", "idle", 20.0, 0.3], ["arka", "idle", 200.0, 0.3], ["kosu_on", "run", 25.0, 0.1], ["kosu_arka", "run", 160.0, 0.35], ["yuru", "walk", 70.0, 0.4]]:
		if not t[0] in pozlar or L.is_empty():
			continue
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
		cc.size = maxf(BOY * SAT + 0.1, SUT * EN * 1440.0 / 2560.0)
		var c: Vector3 = yer + Vector3.UP * (BOY * SAT * 0.5 - 0.07)
		cc.global_position = c + kd * 12.0
		cc.look_at(c, Vector3.UP)
		await _cek("%s_%s" % [AD_, t[0]])
	print("FOTO BITTI ", ids.size())
	get_tree().quit()
