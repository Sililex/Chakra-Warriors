extends Node
## Sallanan kumaş denetimi: kıyafetler yan yana gerçekten koşar / durur (dbg_set_foto'nun koşan hali). KIM, AD_, SUT KIM=set_v_konoha_noragi_m,..  SUT=sütun  AD=çıktı adı  POZ=on,arka,kosu_on,kosu_arka,yuru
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
	# koşu: hepsi aynı yöne gerçekten yol alır, kamera birlikte gider; sonra durur, sonra arkadan
	var hiz := 6.5
	var kare := 0
	var olc := OS.get_environment("OLC") != ""   # yalnız ölçüm: tek kare çekilir
	for t in [["on", kd, "run", [0.5]]] if olc else [["yan", ks, "run", [0.25, 0.9, 1.3]], ["dur", ks, "idle", [0.12, 0.8]], ["arka", -kd, "run", [0.9, 1.2]], ["on", kd, "run", [0.9]], ["dur2", kd, "idle", [0.15, 1.2]]]:
		var yon: Vector3 = t[1]
		for m in L:
			m.set_process(true)
			m.rotation.y = atan2(-yon.x, -yon.z)
			m.play(t[2], 0.12, 1.0, true)
		var gec := 0.0
		for an in t[3]:
			while gec < float(an):
				await get_tree().process_frame
				var dt := get_process_delta_time()
				gec += dt
				kare += 1
				if t[2] == "run":
					for m in L:
						m.global_position += yon * hiz * dt
			var or_ := Vector3.ZERO
			for m in L:
				or_ += m.global_position
			or_ /= L.size()
			cc.size = maxf(BOY * SAT + 0.1, SUT * EN * 1440.0 / 2560.0)
			var c: Vector3 = or_ + Vector3.UP * (BOY * 0.5 - 0.07)
			cc.global_position = c + kd * 5.5   # oyuncunun kamera uzaklığı: kumaşın hesap sıklığı buna bağlı
			cc.look_at(c, Vector3.UP)
			await RenderingServer.frame_post_draw
			var im: Image = get_viewport().get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			im.save_jpg(OUT + "%s_%s_%d.jpg" % [AD_, t[0], roundi(float(an) * 100.0)], 0.9)
	if OS.get_environment("OLC") != "":   # aynı kalabalık, kumaş fiziği kapalı / açık: FPS
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		Game.perf_uncap = true
		Engine.max_fps = 0
		var DG = load("res://scripts/actors/dangle.gd")
		var hep := L.map(func(q): return q._dangles.duplicate())
		for q in L:
			if q.anim.has_animation("run"):
				q.anim.play("run")
		for tur in 2:
			for kap in ["hepsi kapalı", "kıyafet kapalı", "hepsi açık"]:
				DG.off = kap == "hepsi kapalı"
				for q in L.size():
					L[q]._dangles = hep[q].filter(func(d): return kap != "kıyafet kapalı" or d.ext_root < 0)
				await get_tree().create_timer(0.7).timeout
				var t1 := Time.get_ticks_usec()
				var kn := 0
				while Time.get_ticks_usec() - t1 < 2500000:
					await get_tree().process_frame
					kn += 1
				print("SALFPS ", kap, " kişi ", L.size(), " fps ", snappedf(kn * 1000000.0 / (Time.get_ticks_usec() - t1), 0.1))
	for i in L.size():
		var n := 0
		var ek := 0.0
		for d in L[i]._dangles:
			if is_instance_valid(d) and d.ext_root >= 0:
				n += d.chains.size()
				var t0 := Time.get_ticks_usec()
				for _k in 50:
					d.step(0.016, [])
				ek += (Time.get_ticks_usec() - t0) / 50.0
		print("SALLA ", ids[i], " zincir ", n, " adım us ", roundi(ek), " kemik ", L[i].skel.get_bone_count())
	print("FOTO BITTI ", ids.size())
	get_tree().quit()
