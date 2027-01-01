extends Node
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "eye": Color(0.3, 0.2, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.68)}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Lang.apply("en")
	var pl = Game.player
	pl.max_hp = 90000.0
	pl.hp = 90000.0
	pl.chakra = pl.max_chakra
	for id in OS.get_environment("PARCA").split(","):
		var b = load("res://scripts/actors/tailed_beast.gd").new()
		b.setup(id)
		main.add_child(b)
		b.global_position = pl.global_position + Vector3(0, 0, -70)
		await _w(0.3)
		var c = pl.combat
		c.lock_target = b
		var kare := 0
		var t0 := Time.get_ticks_usec()
		for hedef in [0, 4, 6]:
			pl.chakra = pl.max_chakra
			pl.global_position = b.global_position + (b.rig.head.global_position - b.global_position) * Vector3(1, 0, 1) + (b.rig.head.global_position - b.global_position).slide(Vector3.UP).normalized() * 45.0
			pl.global_position.y = Game.ground_height(pl.global_position.x, pl.global_position.z)
			pl.velocity = Vector3.ZERO
			for k in 8:
				var d: Vector3 = b.rig.parcalar()[hedef] - pl.aim_ray()[0]
				var a: Vector3 = pl.aim_ray()[1]
				pl.yaw += rad_to_deg(wrapf(atan2(-d.x, -d.z) - atan2(-a.x, -a.z), -PI, PI))
				pl.pitch = clampf(pl.pitch + rad_to_deg(asin(d.normalized().y) - asin(a.y)), -70, 60)
				await get_tree().process_frame
				await get_tree().process_frame
			var ad: String = b.rig.parca_ad(b.parca_sirasi(pl))
			var vur := [0.0]
			var hp0: float = b.hp
			c.action = ""
			c.chakra_dash()
			var en := 1e9
			var g := 0.0
			var iz := []
			while g < 1.8:
				if kare % 9 == 0: iz.append("%.2f %s d%.0f b%.0f v%.0f y%.0f %s" % [g, c.action, Combat.nisan(b, 0.5, pl).distance_to(pl.global_position), Combat.hedef_bosluk(pl, b), pl.velocity.length(), pl.global_position.y, pl.hp])
				await get_tree().process_frame
				g += get_process_delta_time()
				kare += 1
				en = minf(en, Combat.nisan(b, 0.5, pl).distance_to(pl.global_position))
				if c.action == "attack" and g > 1.0 and en < 20.0: break
			if hedef == 0:
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("../_tmp/kan/atil_%s.png" % id)
			print("KAN iz ", " | ".join(iz))
			print("KAN ", id, " hedef ", b.rig.parca_ad(hedef), " secilen ", ad, " en yakin %.1f" % en, " bosluk %.1f" % Combat.hedef_bosluk(pl, b), " hasar ", int(hp0 - b.hp), " eylem ", c.action, " yukseklik %.1f" % (pl.global_position.y - Game.ground_height(pl.global_position.x, pl.global_position.z)))
		print("KAN fps ", Engine.get_frames_per_second())
		c.lock_target = null
		b.queue_free()
		await _w(0.2)
	get_tree().quit()
