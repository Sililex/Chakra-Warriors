extends "res://tests/dbg_kmod.gd"
## Ctrl: yerde tut-bırak süper zıplama (havada süre, yol, yerçekimi), havada ikinci sıçrayış, basılı tutunca konup yeniden güç toplama
func _ready() -> void:
	process_priority = 200
	await get_tree().process_frame
	main.shot_dir = "D:/Naruto 3D Game/_tmp/mod/oyun"
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "kumo", "element": "katon", "hair_style": "s1", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.3, 0.2), "pants": Color(0.15, 0.15, 0.17), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(3.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	main.world.env.time_of_day = 0.42
	cc = Camera3D.new()
	main.add_child(cc)
	cc.fov = 38.0
	cc.make_current()
	_k = [90.0, 7.0, 1.2, 1.0]
	for sn in [0.05, 0.4, 1.0]:
		await _bas()
		_tus("leap", true)
		await _w(sn)
		if sn > 0.9:
			await main.shot("ctrl_h_0")
		var guc: float = pl.leap_charge
		var o: Vector3 = pl.global_position
		_tus("leap", false)
		await get_tree().physics_frame
		await get_tree().physics_frame
		var v0: float = pl.velocity.y
		var t := 0.0
		var ust := 0.0
		var i := 1
		while t < 5.0 and (t < 0.1 or not pl.grounded):
			await get_tree().physics_frame
			t += 1.0 / Engine.physics_ticks_per_second
			ust = maxf(ust, pl.global_position.y - o.y)
			if sn > 0.9 and i < 7 and t > [0.0, 0.1, 0.4, 0.8, 1.2, 1.5, 1.68][i]:
				main.shot("ctrl_h_%d" % i)
				i += 1
		print("CT basis=%.2f guc=%.2f havada=%.2f sn yukseklik=%.1f yol=%.0f dal=%s yercekimi=%.0f" % [sn, guc, t, ust, o.distance_to(pl.global_position), pl.dal.ucus, 2.0 * v0 / maxf(t, 0.1)])
	# zıpla, havada yeniden bas ve basılı tut: konunca güç toplama kendiliğinden başlıyor mu
	await _bas()
	_tus("leap", true)
	await _w(0.5)
	_tus("leap", false)
	await _w(0.5)
	var v1: float = pl.velocity.y
	_tus("leap", true)
	await get_tree().physics_frame
	await get_tree().physics_frame
	print("CT durum jumps=%d leaping=%s ucus=%s kilit=%.2f duvar=%s yer=%s dovus=%s basili=%s" % [pl.jumps, pl.leaping, pl.dal.ucus, pl.input_locked, pl.wall_n, pl.grounded, pl.in_fight(), Input.is_action_pressed("leap")])
	print("CT havada_ikinci once=%.1f sonra=%.1f" % [v1, pl.velocity.y])
	var t2 := 0.0
	while t2 < 5.0 and not pl.grounded:
		await get_tree().physics_frame
		t2 += 1.0 / Engine.physics_ticks_per_second
	var t3 := 0.0
	while t3 < 1.5 and pl.leap_charge < 0.0:
		await get_tree().physics_frame
		t3 += 1.0 / Engine.physics_ticks_per_second
	await _w(0.8)
	var g2: float = pl.leap_charge
	_tus("leap", false)
	await _w(0.15)
	print("CT konunca_guc gecikme=%.2f guc=%.2f ucuyor=%s poz_kapandi=%s" % [t3, g2, not pl.grounded, not pl._leap_posed])
	# koşarken: hız korunuyor mu, konunca koşu sürüyor mu
	await _bas()
	_tus("forward", true)
	_tus("dash", true)
	await _w(0.8)
	var h0: float = Vector2(pl.velocity.x, pl.velocity.z).length()
	_tus("leap", true)
	await _w(0.45)
	var h1: float = Vector2(pl.velocity.x, pl.velocity.z).length()
	_tus("leap", false)
	await _w(0.2)
	var t4 := 0.0
	while t4 < 4.0 and not pl.grounded:
		await get_tree().physics_frame
		t4 += 1.0 / Engine.physics_ticks_per_second
	var az := 999.0
	for _i in 24:
		await get_tree().physics_frame
		az = minf(az, Vector2(pl.velocity.x, pl.velocity.z).length())
	print("CT kosu once=%.1f guc_toplarken=%.1f konunca_en_az=%.1f kilit=%.2f klip=%s" % [h0, h1, az, pl.input_locked, pl.model.current])
	get_tree().quit()

func _bas() -> void:
	pl.global_position = Game.TEST_BAHCE + Vector3.UP * 0.3
	pl.velocity = Vector3.ZERO
	pl.chakra = pl.max_chakra
	await _w(1.0)
