extends Node
## Canavarın iki hâli: AD=kurama,... LV=2,5  -> _tmp/pel/<ad>_<lv>_<açı>.jpg
var main: Node
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	await get_tree().create_timer(1.0).timeout
	Hud.close_dialog()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var p = main.player
	p.respawn(Game.TEST_BAHCE + Vector3(0, 0.3, 0))
	await get_tree().create_timer(1.5).timeout
	Hud.close_dialog()
	Hud.show_game_hud(false)
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/pel")
	var pl := StaticBody3D.new()   # otsuz düz zemin
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(300, 1, 300)
	cs.shape = bx
	pl.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = bx.size
	mi.mesh = bm
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color(0.42, 0.40, 0.36)
	mi.material_override = mt
	pl.add_child(mi)
	main.add_child(pl)
	var z: Vector3 = Game.TEST_BAHCE + Vector3(0, 6, 0)
	pl.global_position = z - Vector3(0, 0.5, 0)
	p.max_chakra = 99999.0
	p.chakra = 99999.0
	cam = Camera3D.new()
	cam.fov = 38
	main.add_child(cam)
	Game.world.env.attach_post(cam)
	cam.current = true
	pp = p
	var cl = p.combat.modes.cloak
	if OS.get_environment("YUZ") != "":
		await yuz(cl, z)
		get_tree().quit()
		return
	if OS.get_environment("FPSO") != "":
		await fpsolc(cl, z)
		get_tree().quit()
		return
	if OS.get_environment("SURE") != "":
		await sure(cl, z)
		get_tree().quit()
		return
	if OS.get_environment("NPC") != "":
		await npc(z)
		get_tree().quit()
		return
	if OS.get_environment("VID") != "":
		await vid(cl, z)
		get_tree().quit()
		return
	for ad in OS.get_environment("AD").split(","):
		cl.ride_id = ad
		cl.ride_life = 9999.0
		p.global_position = z
		p.velocity = Vector3.ZERO
		for lv in [1, 3, 5]:
			cl.set_level(lv)
			await bek(2.6 if lv == 5 else 1.8)
			p.yakin_until = 0.0
			await bek(0.5)
			await cek(ad, "%d_sakin" % lv, 2.6)
			if lv == 1:
				continue
			p.yakin_until = Game.now() + 30.0
			await bek(0.7)
			await cek(ad, "%d_dovus" % lv, 2.3)
			Input.action_press("forward")
			await bek(0.9)
			await cek(ad, "%d_kos" % lv, 1.75)
			Input.action_release("forward")
			await bek(0.4)
			print("PEL %s %d stil %s hiz %.1f parca %d" % [ad, lv, p.model.fstyle, p.model.yer_hiz, (cl.look_st["nodes"] as Array).size()])
		cl._ride_ending = true
		cl.set_level(0)
		cl._ride_ending = false
		cl.ride_id = ""
		await bek(0.2)
	print("PEL BITTI yuz gorunur ", p.model.get("face_mi").visible)
	get_tree().quit()


var cam: Camera3D
var pp


func bek(s: float) -> void:
	var t := 0.0
	while t < s:
		await get_tree().process_frame
		t += get_process_delta_time()
		_kam(_a)


var _a := 2.6
func _kam(a: float) -> void:
	var o: Vector3 = pp.model.global_position + Vector3.UP * 1.0
	cam.global_position = o + Basis(Vector3.UP, pp.facing + a) * Vector3(0, 0.5, 4.6)
	cam.look_at(o)


func cek(ad: String, n: String, a: float) -> void:
	_a = a
	await get_tree().process_frame
	_kam(a)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/pel/%s_%s.jpg" % [ad, n], 0.9)


var kn := 0
func kay(s: float) -> void:
	var t := 0.0
	while t < s:
		await get_tree().process_frame
		t += get_process_delta_time()
		_kam(_a)
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.resize(960, 540, Image.INTERPOLATE_BILINEAR)
		im.save_jpg("D:/Naruto 3D Game/_tmp/pelv/k_%04d.jpg" % kn, 0.88)
		kn += 1


func vid(cl, z: Vector3) -> void:
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/pelv")
	_a = 2.75
	for ad in OS.get_environment("AD").split(","):
		cl.ride_id = ad
		cl.ride_life = 9999.0
		pp.global_position = z
		for lv in [1, 2, 3, 4, 5]:
			if lv > BeastCloak.beast_tails(ad) and lv < 5:
				continue
			cl.set_level(lv)
			await kay(2.4 if lv == 5 else (1.6 if lv == 1 else 0.9))
		pp.yakin_until = 0.0
		await kay(1.0)
		_a = 2.0
		for k in 5:
			pp.combat.attack()
			if k == 1:
				print("PEL vurus tarzi ", pp.model.fstyle, " kayit ", pp.model.overlay.key_anim.get("ad", ""), " eylem ", pp.combat.action)
			await kay(0.42)
		await kay(0.5)
		_a = 1.75
		Input.action_press("forward")
		await kay(1.4)
		Input.action_release("forward")
		await kay(0.4)
		_a = 2.75
		cl._ride_ending = true
		cl.set_level(0)
		cl._ride_ending = false
		cl.ride_id = ""
	print("PEL VIDEO ", kn)


## On düşman jinchūriki yan yana: gerçek kademe yolu (EnemyJin.set_level), sonra biri oyuncuyla dövüşür
func npc(z: Vector3) -> void:
	var H := []
	var B := ["shukaku", "matatabi", "isobu", "son_goku", "kokuo", "saiken", "chomei", "gyuki", "kurama", "jubi"]
	pp.global_position = z + Vector3(0, 0, 60)
	pp.max_hp = 1e7
	pp.hp = 1e7
	for i in 10:
		var e := Enemy.new()
		var ar = Enemy.archetype("rogue", 0)
		ar["respawn"] = false
		ar["beast"] = B[i]
		e.setup(ar)
		main.actors.add_child(e)
		e.global_position = z + Vector3((i % 5 - 2) * 2.6, 0.05, 0)
		if i >= 5:
			e.global_position.x += 40.0
		e.max_hp = 1e6
		e.hp = 1e6
		e.set_meta("jin_ok", true)
		e.set_process(false)
		e.set_physics_process(false)
		e.model.rotation.y = 0.0
		H.append(e)
	var f := FileAccess.open("D:/Naruto 3D Game/_tmp/pel/npc.txt", FileAccess.WRITE)
	for lv in [3, 5]:
		for e in H:
			LazyFx.g("EnemyJin").set_level(e, lv)
			var st := String(LazyFx.g("Modes").npc_style(e))
			e.model.fstyle = st.substr(6)
			e.model.fight_on = true
			f.store_line("%s %d tarz=%s parca=%d" % [e.arch["beast"], lv, st, (e.get_meta("jin_look")["nodes"] as Array).size()])
		await get_tree().create_timer(5.0).timeout
		for k in 2:
			var o: Vector3 = z + Vector3(40.0 * k, 1.1, 0)
			for yon in [-1.0, 1.0]:
				cam.fov = 32
				cam.global_position = o + Vector3(1.5, 0.8, 13.5 * yon)
				cam.look_at(o)
				await get_tree().create_timer(0.15).timeout
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/pel/npc_%d_%d_%s.jpg" % [lv, k, "a" if yon < 0 else "b"], 0.92)
	# gerçek dövüş: Gyūki taşıyıcısı kendi yapay zekâsıyla
	var g: Enemy = H[7]
	for e in H:
		if e != g:
			e.queue_free()
	pp.global_position = g.global_position + Vector3(0, 0, 7)
	g.set_process(true)
	g.set_physics_process(true)
	g.target = pp
	g.state = "chase"
	var gor := {}
	var hp0: float = pp.hp
	var t := 0.0
	while t < 9.0:
		await get_tree().process_frame
		t += get_process_delta_time()
		var ka := "%s | %s | %s" % [g.state, g.model.fstyle, g.model.overlay.key_anim.get("ad", "") if g.model.overlay.key_t >= 0.0 else "-"]
		gor[ka] = int(gor.get(ka, 0)) + 1
	f.store_line("DOVUS oyuncunun kaybettigi can %.0f" % (hp0 - pp.hp))
	for k in gor:
		f.store_line("  %s x%d" % [k, gor[k]])
	print("PEL NPC BITTI")


## Kademe açılırken takılma: her canavarın her kademesi kaç ms (ilk açılış ve ikinci açılış)
func sure(cl, z: Vector3) -> void:
	pp.global_position = z
	var f := FileAccess.open("D:/Naruto 3D Game/_tmp/pel/sure.txt", FileAccess.WRITE)
	for tur in 2:
		for ad in ["kurama", "jubi"]:
			cl.ride_id = ad
			cl.ride_life = 9999.0
			var sat := "%d %s" % [tur, ad]
			for lv in [1, 2, 5]:
				if tur == 0 and ad == "kurama" and lv == 1:   # ilk açılışın payları
					var tk := []
					var q := Time.get_ticks_usec()
					for c in pp.model.skel.get_children():
						if c is MeshInstance3D and c.skin != null and c.mesh != null:
							LazyFx.g("CloakLook")._rest_mesh(c.mesh)
					tk.append(["beden kopyasi", (Time.get_ticks_usec() - q) / 1000.0])
					q = Time.get_ticks_usec()
					LazyFx.g("Pelerin")
					for a in ["ortu", "kuyruk", "beden", "kati", "patla", "damla"]:
						load("res://shaders/pelerin_%s.gdshader" % a)
					tk.append(["boyalar", (Time.get_ticks_usec() - q) / 1000.0])
					q = Time.get_ticks_usec()
					load("res://scripts/combat/temel_bm.gd").measured("tai_mod_o1_ac_kurama")
					tk.append(["hareket", (Time.get_ticks_usec() - q) / 1000.0])
					f.store_line(str(tk))
				var t0 := Time.get_ticks_usec()
				cl.set_level(lv)
				var ms := (Time.get_ticks_usec() - t0) / 1000.0
				var en := 0.0
				for k in 40:
					var a := Time.get_ticks_usec()
					await get_tree().process_frame
					en = maxf(en, (Time.get_ticks_usec() - a) / 1000.0)
				sat += " | %d: kod %.0f ms, en uzun kare %.0f" % [lv, ms, en]
			f.store_line(sat)
			cl._ride_ending = true
			cl.set_level(0)
			cl._ride_ending = false
			await bek(0.3)
	var m = pp.model
	for ad in ["kurama"]:
		for lv in [1, 5]:
			var st := {}
			var t1 := Time.get_ticks_usec()
			LazyFx.g("CloakLook").apply(m, st, ad, lv, false)
			f.store_line("yalniz gorunus %s %d: %.0f ms" % [ad, lv, (Time.get_ticks_usec() - t1) / 1000.0])
			LazyFx.g("CloakLook").clear(st)
	print("PEL SURE")


## Yüz yakın plan: 1. hâl
func yuz(cl, z: Vector3) -> void:
	pp.global_position = z
	var m = pp.model
	var f := FileAccess.open("D:/Naruto 3D Game/_tmp/pel/yuz.txt", FileAccess.WRITE)
	for c in m.find_children("*", "MeshInstance3D", true, false):
		if c.visible:
			var mt = c.material_override if c.material_override else (c.get_active_material(0) if c.mesh and c.mesh.get_surface_count() else null)
			f.store_line("%s | ust=%s | skin=%s | blend=%d | yuzey=%d | %s | face=%s" % [c.name, c.get_parent().name, c.skin != null, c.get_blend_shape_count(), c.mesh.get_surface_count() if c.mesh else 0,
				(mt.shader.resource_path if mt is ShaderMaterial and mt.shader else str(mt)), c == m.get("face_mi")])
	f.flush()
	for ad in OS.get_environment("AD").split(","):
		cl.ride_id = ad
		cl.ride_life = 9999.0
		for lv in [1, 4]:
			cl.set_level(lv)
			pp.yakin_until = 0.0
			await bek(1.9)
			for a in [PI - 0.25, PI - 1.1]:
				var kb: Vector3 = (m.skel.global_transform * m.skel.get_bone_global_pose(m.skel.find_bone("Head"))).origin + Vector3.UP * 0.08
				cam.fov = 30
				cam.global_position = kb + Basis(Vector3.UP, pp.facing + a) * Vector3(0, 0.02, 1.15)
				cam.look_at(kb)
				await RenderingServer.frame_post_draw
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/pel/yuz_%s_%d_%d.jpg" % [ad, lv, int(a * 10)], 0.92)
		cl._ride_ending = true
		cl.set_level(0)
		cl._ride_ending = false
		await bek(0.2)
	print("PEL YUZ")


## FPS: modsuz / 1. hâl / 2. hâl (oyuncu çözünürlüğü, dikey eşitleme kapalı)
func fpsolc(cl, z: Vector3) -> void:
	pp.global_position = z
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var vp := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var f := FileAccess.open("D:/Naruto 3D Game/_tmp/pel/fps.txt", FileAccess.WRITE)
	f.store_line(str(get_viewport().get_visible_rect().size) + " " + str(DisplayServer.window_get_size()))
	cl.ride_id = "kurama"
	cl.ride_life = 9999.0
	for lv in [0, 1, 4, 5, 0]:
		cl._ride_ending = lv == 0
		cl.set_level(lv)
		cl._ride_ending = false
		await bek(3.0)
		var t := Time.get_ticks_usec()
		var n := 0
		var g := 0.0
		var c := 0.0
		while Time.get_ticks_usec() - t < 4000000:
			await get_tree().process_frame
			n += 1
			g += RenderingServer.viewport_get_measured_render_time_gpu(vp)
			c += RenderingServer.viewport_get_measured_render_time_cpu(vp)
		f.store_line("kademe %d: %.0f FPS | kart %.2f ms | cizim islemci %.2f ms | cizim %d" % [lv, n / 4.0, g / n, c / n, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))])
		f.flush()
