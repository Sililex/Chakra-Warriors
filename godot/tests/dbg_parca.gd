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
	for id in LazyFx.g("BeastModels").INFO:
		if not id in OS.get_environment("PARCA").split(","): continue
		var b = load("res://scripts/actors/tailed_beast.gd").new()
		b.setup(id)
		main.add_child(b)
		b.global_position = pl.global_position + Vector3(0, 0, -75)
		b.set_physics_process(false)
		await _w(0.25)
		var c = pl.combat
		c.lock_target = b
		var P: PackedVector3Array = b.rig.parcalar()
		var adlar := []
		var secildi := 0
		var vurdu := 0
		for i in P.size():
			adlar.append(b.rig.parca_ad(i))
			# kamerayı parçaya çevir: kilit geçiyor mu
			for k in 6:
				var d: Vector3 = b.rig.parcalar()[i] - pl.aim_ray()[0]
				var a: Vector3 = pl.aim_ray()[1]
				pl.yaw += rad_to_deg(wrapf(atan2(-d.x, -d.z) - atan2(-a.x, -a.z), -PI, PI))
				pl.pitch = clampf(pl.pitch + rad_to_deg(asin(d.normalized().y) - asin(a.y)), -70, 60)
				await get_tree().process_frame
				await get_tree().process_frame
			if b.parca_sirasi(pl) == i: secildi += 1
			# küçük mermi nişan alınan parçaya: değiyor mu
			var h0: float = b.hp
			var s: Vector3 = pl.global_position + Vector3.UP * 1.4
			var dir: Vector3 = (Combat.nisan(b, 0.5, pl) - s).normalized()
			var t := 0.0
			while t < 260.0:
				t += 0.5
				if b.hit_test(s + dir * t, 0.15):
					vurdu += 1
					break
		if id in ["isobu", "gyuki"]:
			pl.yaw = 0.0
			pl.pitch = 12.0
			await _w(0.2)
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("../_tmp/kan/parca_%s.png" % id)
		# yakın dövüş: en yakın gövde yerinin 2 m önünde yumruk
		b._yk.clear()
		var y0: Vector3 = b.yakin_yer(pl)
		var e: Vector3 = pl.global_position
		var yon := Vector3(y0.x - e.x, 0, y0.z - e.z).normalized()
		pl.global_position = Vector3(y0.x, 0, y0.z) - yon * (b.rig.govde_pay() * 0.5 + 2.4)
		pl.global_position.y = Game.ground_height(pl.global_position.x, pl.global_position.z)
		await _w(0.15)
		var h1: float = b.hp
		for k in 3:
			c.attack()
			await _w(0.3)
		var us := Time.get_ticks_usec()
		b.rig._sy_kare = -1
		b._yk.clear()
		b.yakin_yer(pl)
		us = Time.get_ticks_usec() - us
		print("KAN ", id, " parca ", P.size(), " ", adlar, " secilen ", secildi, " mermi ", vurdu, " yumruk ", int(h1 - b.hp), " can ", int(b.max_hp), " bosluk %.1f" % Combat.hedef_bosluk(pl, b), " us ", us, " yer_y %.1f" % (y0.y - b.global_position.y))
		pl.global_position = e
		c.lock_target = null
		b.queue_free()
		await get_tree().process_frame
	get_tree().quit()
