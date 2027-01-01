extends Node
## Makam camlarından gerçekten o köy mü görünüyor: her köyde gerçek kapıdan girer, beş yönün çekimini ve odadan bakışı kaydeder.
## V=suna,kiri,... -> _tmp/tokumu/cam_<köy>_v.jpg (beş yön) + cam_<köy>_ic1/2.jpg ; "CM ..." satırları
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.1, 0.1, 0.12), "eye_r": {"kind": 0}, "eye_l": {"kind": 0}}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.5)
	await _w(2.0)
	Hud.close_dialog()
	var I = Interiors.inst
	if I.inside != "": await I.exit()
	WorldDay.auto = false
	Cheats.weather = "açık"   # manzara fotoğrafı açık havada
	Game.profile["rank"] = 6
	var KS = LazyFx.g("KageSummit")
	var cam := Camera3D.new(); cam.fov = 75.0; main.add_child(cam)
	for host in Array((OS.get_environment("V") if OS.get_environment("V") != "" else "suna,kiri,kumo,iwa,konoha").split(",")):
		main.world.env.time_of_day = 0.45
		var v: Dictionary = Game.village(host)
		var ic: Vector3 = Game.from_map(Vector2(v["x"], v["y"]))
		ic.y = Game.ground_height(ic.x, ic.z) + 2.0
		cam.current = false
		main.player.respawn(ic)
		var rec: Dictionary = Game.world.find_child("VillageStream", true, false).request(host)
		for i in 120:
			if bool(rec.get("done", false)): break
			await _w(0.5)
		var dr: Dictionary = {}
		for i in 25:
			await _w(1.0)
			dr = KS.host_door(host)
			if not dr.is_empty(): break
		if dr.is_empty(): print("CM KÖTÜ ", host, " kapı yok"); continue
		var out: Vector3 = dr.get("out", dr["pos"])
		main.player.respawn(out + Vector3.UP * 0.5)
		await _w(5.0)
		print("CM ", host, " kapı ", (dr["pos"] as Vector3).snapped(Vector3.ONE * 0.1), " dış ", out.snapped(Vector3.ONE * 0.1), " anahtarlar ", dr.keys(), " bina ", str(dr.get("node", dr.get("bina", "-"))).left(60))
		# dışarıdan bina: kapı yönünü görmek için
		var od := (out - (dr["pos"] as Vector3)); od.y = 0.0
		od = od.normalized() if od.length() > 0.2 else Vector3(0, 0, 1)
		cam.global_position = out + od * 60.0 + Vector3.UP * 40.0
		cam.look_at(out - od * 20.0 + Vector3.UP * 20.0)
		cam.current = true
		await _w(1.0)
		await _foto("cam_%s_dis" % host)
		cam.current = false
		await I.enter(dr)
		await _w(1.5)
		var n: int = I._views.size()
		if n == 0: print("CM KÖTÜ ", host, " çekim yok"); await I.exit(); continue
		var s := Image.create(5 * 512, 512, false, Image.FORMAT_RGB8)
		for i in n:
			var im: Image = (I._views[i]["vp"] as SubViewport).get_texture().get_image()
			im.convert(Image.FORMAT_RGB8); im.resize(512, 512)
			s.blit_rect(im, Rect2i(0, 0, 512, 512), Vector2i(i * 512, 0))
		s.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/cam_%s_v.jpg" % host, 0.85)
		print("CM ", host, " çekim yeri ", (I._views[0]["cam"] as Camera3D).global_position.snapped(Vector3.ONE * 0.1), " yakın ", I._views[0]["cam"].near)
		if OS.get_environment("KES") != "":   # odanın içinden geçen yabancı görüntüler
			var om: Vector3 = I.office_stand + Vector3.UP * 1.5
			print("CM oda y ", I.origin.y, " ", om)
			var goz := get_viewport().get_camera_3d()
			print("CM çevre sis ", goz.get_world_3d().environment.fog_enabled if goz.get_world_3d().environment else "-", " ", goz.environment)
			for g in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
				if not g.is_visible_in_tree() or I.room.is_ancestor_of(g): continue
				var ab: AABB = (g as GeometryInstance3D).global_transform * (g as GeometryInstance3D).get_aabb()
				if ab.grow(12.0).has_point(om) and ab.size.length() > 3.0:
					print("CM kesen ", g.get_path(), " ", g.get_class(), " boy ", ab.size.snapped(Vector3.ONE), " merkez ", ab.get_center().snapped(Vector3.ONE))
			for g in get_tree().root.find_children("*", "FogVolume", true, false): print("CM sis hacmi ", g.get_path(), " ", g.global_position, " ", g.size)
		var koltuk: Vector3 = I.office_seat
		var dur: Vector3 = I.office_stand
		cam.global_position = dur + Vector3.UP * 1.7
		cam.look_at(koltuk + Vector3.UP * 1.9)
		cam.current = true
		await _w(0.8); await _foto("cam_%s_ic1" % host)
		var y := (koltuk - dur); y.y = 0.0; y = y.normalized()
		cam.global_position = koltuk + y * 0.6 + Vector3.UP * 1.7
		cam.look_at(cam.global_position + y.cross(Vector3.UP) * 4.0 + y * 3.0)
		await _w(0.4); await _foto("cam_%s_ic2" % host)
		var m: Vector3 = koltuk; var yn := -y   # gösterilecek kare: önceki makam sayfasının açısı, arayüzsüz
		Hud.show_game_hud(false)
		cam.fov = 70.0
		cam.global_position = m + yn * 9.0 + Vector3(2.6, 3.0, 0)
		cam.look_at(m + Vector3.UP * 1.1)
		await _w(3.5); await _foto("cam_%s_gen" % host, 1600)
		cam.fov = 75.0
		Hud.show_game_hud(true)
		if OS.get_environment("KES") != "":
			var ev: Environment = main.world.env.env
			print("CM sis ", ev.fog_enabled, " yoğ ", ev.fog_density, " tavan ", ev.fog_height, " yoğ_yük ", ev.fog_height_density, " gök ", ev.fog_sky_affect, " hava ", ev.fog_aerial_perspective, " mod ", ev.fog_mode, " hacim ", ev.volumetric_fog_enabled, " renk ", ev.fog_light_color, " kamera y ", cam.global_position.y)
			cam.global_position = dur + Vector3.UP * 1.7
			cam.look_at(koltuk + Vector3.UP * 1.9)
			await _foto("kes_0")
			ev.fog_enabled = false; await _w(0.2); await _foto("kes_sis"); ev.fog_enabled = true
			for e in I._views: print("CM çekim durumu ", (e["vp"] as SubViewport).render_target_update_mode, " ", (e["vp"] as SubViewport).size)
			for pm in I.room.get_children():
				if pm is MeshInstance3D and pm.material_override is StandardMaterial3D and (pm.material_override as StandardMaterial3D).albedo_texture is ViewportTexture: print("CM perde ", (pm as MeshInstance3D).global_position, " ", pm.mesh.size)
			var im2: Image = (I._views[2]["vp"] as SubViewport).get_texture().get_image(); im2.convert(Image.FORMAT_RGB8); im2.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/kes_v2.jpg", 0.9)
		cam.current = false
		await I.exit()
		await _w(1.0)
	print("CM BITTI")
	get_tree().quit()
func _foto(ad: String, gn := 1280) -> void:
	for i in 2: await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image(); im.resize(gn, gn * 9 / 16, Image.INTERPOLATE_LANCZOS)
	im.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/%s.jpg" % ad, 0.88)
