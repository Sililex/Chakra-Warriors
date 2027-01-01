extends Node
## Kan sistemi çekimi (test bahçesi): darbe, kesik, duvar, göl
var main: Node
const D := "../_tmp/kan/"
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(D + ad + ".png")
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	get_tree().create_timer(105.0).timeout.connect(func(): get_tree().quit())
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var at: Vector3 = Game.TEST_BAHCE
	at.y = Game.ground_height(at.x, at.z) + 0.1
	pl.respawn(at)
	await _w(2.0)
	Hud.close_dialog()
	Hud.visible = false
	pl.set_physics_process(false)
	pl.global_position = at
	pl.rotation.y = 0.0
	# duvar: hedefin 1,6 m arkasında
	var b := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(5, 3, 0.3)
	cs.shape = bx
	b.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = bx.size
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color(0.72, 0.68, 0.6)
	bm.material = mt
	mi.mesh = bm
	b.add_child(mi)
	main.add_child(b)
	b.global_position = at + Vector3(6, 1.5, -1.6)
	var cam := Camera3D.new()
	cam.fov = 50.0
	main.add_child(cam)
	cam.make_current()
	# 1) yandan sıçrama kareleri
	cam.look_at_from_position(at + Vector3(2.2, 1.7, -0.8), at + Vector3(0, 1.05, -0.8))
	await _w(0.5)
	FX.kan().set_process(false)
	FX.blood(pl.global_position + Vector3.UP * 1.1, Vector3(0, 0, -1), 1.0)
	var m: MeshInstance3D = FX.kan()._canli[0][0]
	for k in [1, 3, 6, 10, 16, 26]:
		m.mesh = FX.kan()._canli[0][1][k]
		await _w(0.05)
		await _cek("s%02d" % k)
	FX.kan().set_process(true)
	await _w(1.2)
	cam.look_at_from_position(at + Vector3(1.8, 1.9, 0.8), at + Vector3(0, 0, -1.1))
	await _w(0.2)
	await _cek("yer")
	# 2) duvar
	for i in 2:
		FX.blood(at + Vector3(6, 1.2, 0), Vector3(0, 0, -1), 0.9)
		await _w(0.5)
	cam.look_at_from_position(at + Vector3(7.6, 1.6, 2.2), at + Vector3(6, 0.8, -1.3))
	await _w(1.2)
	await _cek("duvar")
	# 3) gerçek vuruş + ceset gölü
	var e := Enemy.new()
	e.setup(Enemy.archetype("bandit", 0))
	main.add_child(e)
	e.global_position = at + Vector3(-5, 0.1, -2)
	await _w(1.5)
	for i in 6:
		if not e.is_dead():
			e.take_hit({"dmg": e.max_hp * 0.3, "kind": "heavy" if i % 2 else "light", "weapon_style": "blade", "dir": Vector3(0.4, 0, -1).normalized(), "attacker": pl})
			await _w(0.12)
			if i == 1:
				cam.look_at_from_position(e.global_position + Vector3(2.6, 1.5, 1.6), e.global_position + Vector3.UP * 0.8)
				await _cek("vurus")
			await _w(0.45)
	print("KAN olu ", e.is_dead())
	var ep: Vector3 = e.global_position
	await _w(7.0)
	ep = e.global_position if is_instance_valid(e) else ep
	cam.make_current()
	cam.look_at_from_position(ep + Vector3(1.6, 3.4, 1.8), ep)
	await _w(0.3)
	await _cek("ceset")
	# 4) yük: 20 sıçrama aynı anda, iki kez (ilki ısınma)
	for tur in 2:
		var t0 := Time.get_ticks_usec()
		for i in 20:
			FX.blood(ep + Vector3(randf() * 4, 1.1, randf() * 4), Vector3(randf() - 0.5, 0, randf() - 0.5), 1.0)
		var us := Time.get_ticks_usec() - t0
		var en := 0.0
		for i in 50:
			await get_tree().process_frame
			en = maxf(en, get_process_delta_time())
		print("KAN 20 sicrama us %d en uzun kare ms %.1f leke %d" % [us, en * 1000.0, FX.kan()._leke.size()])
		await _w(0.5)
	get_tree().quit()
