extends Node
## Akanebi ateş topu çekimi (görünüş denemesi): TEST_ALANI=1, SHOT=klasör. Gerçek mermi, gerçek hedef; atış hareketi henüz yok.
const A := preload("res://scripts/combat/fx/akanebi_fx.gd")
var main: Node


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	var pl: Node3D = main.player
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var at: Vector3 = Game.TEST_BAHCE
	at.y = Game.ground_height(at.x, at.z) + 0.3
	pl.respawn(at)
	await _w(3.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	var cam := Camera3D.new()
	cam.fov = 55.0
	main.add_child(cam)
	var sh := OS.get_environment("SHOT")
	for kam in OS.get_environment("KAM").split(",") if OS.get_environment("KAM") != "" else ["arka", "yan", "takip"]:
		pl.respawn(at)
		pl.facing = 0.0
		pl.yaw = 0.0
		var d = LazyFx.g("TrainingDummy").new()
		d.max_hp = 1e9
		d.hp = 1e9
		get_tree().current_scene.add_child(d)
		var dp := at + Vector3(0, 0, -19)
		d.global_position = Vector3(dp.x, Game.ground_height(dp.x, dp.z), dp.z)
		await _w(0.6)
		cam.current = true
		var p0: Vector3 = pl.global_position
		var pr := Projectile.new()
		pr.shooter = pl
		pr.radius = 1.0
		pr.life = 5.0
		pr.info = {"dmg": 30.0, "element": "katon", "burn": 3.0, "knock": 9.0, "kind": "heavy"}
		var top = A.top_kur(0.85)
		pr.add_child(top)
		pr.on_hit = func(pos: Vector3, _h) -> void:
			var c = A.carpma_kur(1.25)
			get_tree().current_scene.add_child(c)
			c.global_position = Vector3(pos.x, Game.ground_height(pos.x, pos.z), pos.z)
			cam.set_meta("h", pos)
		get_tree().current_scene.add_child(pr)
		pr.global_position = p0 + Vector3(0, 1.45, -0.55)
		var h: Vector3 = pr.global_position
		cam.set_meta("h", h)
		var t := 0.0
		var n := 0
		var f0 := Engine.get_frames_drawn()
		while t < 2.6:
			if is_instance_valid(pr) and not pr.dead:
				pr.vel = Vector3(0, 2.1 if t < 0.42 else 0.0, -minf(22.0, 7.0 + t * 30.0))
				cam.set_meta("h", pr.global_position)
			h = cam.get_meta("h")
			match kam:
				"arka":
					cam.global_position = p0 + Vector3(1.5, 2.7, 4.6)
					cam.look_at(p0 + Vector3(0, 1.2, -9))
				"yan":
					cam.global_position = p0 + Vector3(15.0, 3.4, -8.5)
					cam.look_at(p0 + Vector3(0, 2.2, -10.5))
				"takip":
					cam.global_position = h + Vector3(5.2, 1.3, -1.6)
					cam.look_at(h + Vector3(0, 0.1, 0.9))
			await get_tree().process_frame
			var dt := get_process_delta_time()
			t += dt
			if sh != "" and t >= n * 0.1:
				get_viewport().get_texture().get_image().save_jpg("%s/%s_%02d.jpg" % [sh, kam, n], 0.9)
				n += 1
		print("AK %s %d %d hasar=%.0f" % [kam, f0, Engine.get_frames_drawn(), 1e9 - d.hp])
		d.queue_free()
		for c in get_tree().current_scene.get_children():
			if c is A.Carpma:
				c.queue_free()
	print("AK bitti")
	get_tree().quit()
