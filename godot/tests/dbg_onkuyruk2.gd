extends Node
## On Kuyruk modelinin oyundaki görünüşü ve hareketleri: _tmp/onk/<ad>.png
var main: Node
var cam: Camera3D
func w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(960, 540)
	im.save_png("D:/Naruto 3D Game/_tmp/onk/%s.png" % ad)
func _ready() -> void:
	await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/onk")
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "nara", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await w(2.0)
	while main.loading != null: await w(0.2)
	var p = Game.player
	p.respawn(Game.TEST_BAHCE + Vector3(0, 0.3, 0))
	await w(1.5)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	WorldDay.auto = false
	main.world.env.time_of_day = 0.42
	var o: Vector3 = Game.TEST_BAHCE + Vector3(0, 0, -200)
	o.y = Game.ground_height(o.x, o.z)
	cam = Camera3D.new()
	cam.fov = 45
	cam.far = 6000
	main.add_child(cam)
	main.world.env.attach_post(cam)
	cam.current = true
	p.max_hp = 1e7
	p.hp = 1e7
	p.global_position = o + Vector3(0, 1, 170)
	cam.global_position = o + Vector3(230, 120, 380)
	cam.look_at(o + Vector3(0, 60, 60))
	await w(1.5)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var olc := func(ad: String):
		var n0 := Engine.get_frames_drawn()
		var t0 := Time.get_ticks_usec()
		var en := 0.0
		var son := t0
		while Time.get_ticks_usec() - t0 < 4000000:
			await get_tree().process_frame
			en = maxf(en, (Time.get_ticks_usec() - son) / 1000.0)
			son = Time.get_ticks_usec()
		print("SO fps %s ort %.1f en uzun kare %.1f ms" % [ad, (Engine.get_frames_drawn() - n0) / 4.0, en])
	await olc.call("canavarsiz")
	var b = load("res://scripts/actors/tailed_beast.gd").new()
	b.setup("jubi")
	main.actors.add_child(b)
	b.global_position = o
	b.home = o
	await w(1.0)
	await olc.call("canavarla")
	print("SO parca ", b.rig.colliders.size(), " zayif nokta ", b.rig.weak_points.size(), " vurulur ", b.hit_test(o + Vector3(0, 40, -20), 1.0))
	b.take_hit({"dmg": 500.0, "attacker": p, "kind": "heavy"})
	var gor := {}
	var hp0: float = p.hp
	var t := 0.0
	var ara := 0.0
	while t < 14.0:
		await get_tree().process_frame
		t += get_process_delta_time()
		ara += get_process_delta_time()
		var a := String(b.rig.bl_ap.current_animation)
		if not gor.has(a):
			gor[a] = 1
		if ara > 2.0:
			ara = 0.0
			cam.global_position = b.global_position + Vector3(230, 120, 330)
			cam.look_at(b.global_position.lerp(p.global_position, 0.4) + Vector3(0, 60, 0))
			await foto("dov_%02d" % int(t))
	print("SO dovus hareketleri ", gor.keys(), " oyuncuya hasar ", int(hp0 - p.hp), " canavar yeri ", (b.global_position - o).round())
	b.set_process(false)
	b.set_physics_process(false)
	var A = load("res://scripts/combat/bijuu_arts.gd")
	for k in ["jubi_bijudama", "biju_hoko", "shinju_ne", "jubi_gowan", "tenpenchii"]:
		A.use(b, "jubi", k, {"tgt": p, "from": b.rig.mouth_pos(), "aim": p.global_position, "s": b.rig.design_scale(), "dmg": 40.0})
		for i in 3:
			await w(1.1)
			await foto("sk_%s_%d" % [k, i])
	await olc.call("teknikler sirasinda")
	b.subdued = false
	print("SO bitti")
	get_tree().quit()
