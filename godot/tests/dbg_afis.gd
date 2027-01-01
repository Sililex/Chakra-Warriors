extends Node
## Discord afişi: Konoha manzaraları, arayüzsüz
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s, true).timeout
func _cati(p: Vector3) -> float:
	var h = main.player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 300.0, p - Vector3.UP * 20.0, 1))
	return h["position"].y if not h.is_empty() else Game.ground_height(p.x, p.z)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	get_tree().create_timer(100.0, true).timeout.connect(func(): get_tree().quit())
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	Hud.visible = false
	var pl = main.player
	pl.set_physics_process(false)
	var O: Vector3 = Game.konoha_bl.O
	var cam := Camera3D.new()
	cam.far = 9000.0
	get_tree().current_scene.add_child(cam)
	var lk: Dictionary = LazyFx.g("Outfits").uniform("jonin", "konoha")
	lk.erase("gender")
	(Game.profile["look"] as Dictionary).merge(lk, true)
	pl.rebuild_model()
	pl.global_position = O + Vector3(-12, 60, 72)
	cam.global_position = pl.global_position
	cam.make_current()
	await _w(7.0)
	var i := 0
	for q in [[Vector2(-12, 72), Vector3(-1.25, 1.75, 3.6), 0.728, 46.0], [Vector2(102, -94), Vector3(-1.5, 1.8, 3.8), 0.728, 50.0], [Vector2(102, -94), Vector3(1.6, 1.7, 3.6), 0.28, 50.0]]:
		var b := O + Vector3(q[0].x, 0, q[0].y)
		var y0 := _cati(b)
		var son := b
		var ust := -INF
		for k in range(1, 120):   # çatının kuzey korkuluğunun üstü
			var z := b - Vector3(0, 0, k * 0.1)
			var y := _cati(z)
			if y < y0 - 0.8:
				break
			if y > ust + 0.02 or (k > 30 and absf(y - ust) < 0.02 and z.z > son.z - 0.15):
				ust = y
				son = z
		son -= Vector3(0, 0, 0.1)
		son.y = _cati(son)
		Game.world.env.time_of_day = q[2]
		Game.world.env.weather = "açık"
		Game.world.env.weather_t = 999.0
		pl.global_position = son
		var hed: Vector3 = O + Vector3(0, 62, -700)
		pl.model.rotation.y = atan2(-(hed - son).x, -(hed - son).z)
		pl.model.play("idle", 0.0)
		cam.fov = q[3]
		cam.global_position = son + q[1]
		cam.look_at(hed)
		await _w(5.0)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("res://../_tmp/liste01/afis%d.png" % i)
		print("AFIS ", i, " ", son - O)
		i += 1
	get_tree().quit()
