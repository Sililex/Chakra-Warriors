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
	get_tree().create_timer(95.0).timeout.connect(func(): get_tree().quit())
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
	Game.profile["age"] = 24
	pl.rebuild_model()
	var cam := Camera3D.new()
	cam.fov = 42.0
	main.add_child(cam)
	cam.make_current()
	var Y = LazyFx.g("Yara")
	var b0: Vector3 = at
	# çimensiz görüş: kişiler yüksekte bir taban üstünde
	var tb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(40, 1, 40)
	cs.shape = bx
	tb.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = bx.size
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color(0.55, 0.52, 0.46)
	bm.material = mt
	mi.mesh = bm
	tb.add_child(mi)
	main.add_child(tb)
	tb.global_position = b0 + Vector3(0, 4.0, 0)
	at = b0 + Vector3(0, 4.52, 0)
	pl.global_position = at
	await _w(0.6)
	# 1) oyuncunun üstünde kan
	pl.max_hp = 1000.0
	var e := Enemy.new()
	e.setup(Enemy.archetype("rogue", 1))
	main.add_child(e)
	e.set_physics_process(false)
	e.global_position = at + Vector3(0, 0, -1.6)
	e.rotation.y = PI
	cam.look_at_from_position(at + Vector3(0.9, 1.3, -1.9), at + Vector3(0, 0.95, 0))
	for i in 9:
		pl.hp = 1000.0
		Y.vuruldu(pl, {"dmg": 120.0, "melee": true, "yara_tur": 1, "attacker": e}, 120.0)
		await _w(0.27)
	print("KAN oyuncu ", (Game.profile.get("kan_leke", []) as Array).map(func(x): return "%s:%d:%.2f" % [x["z"], x["k"], x["g"]]), " saldiran ", (e.model.look.get("kan_leke", []) as Array).size())
	e.visible = false
	cam.look_at_from_position(at + Vector3(0.9, 1.3, -1.9), at + Vector3(0, 0.95, 0))
	await _w(0.2)
	await _cek("g_on")
	cam.look_at_from_position(at + Vector3(-1.0, 1.3, 1.9), at + Vector3(0, 0.95, 0))
	await _w(0.1)
	await _cek("g_arka")
	e.visible = true
	cam.look_at_from_position(e.global_position + Vector3(0.7, 1.3, 1.9), e.global_position + Vector3(0, 0.95, 0))
	await _w(0.1)
	await _cek("g_vuran")
	# yıkanma
	for i in 8:
		pl.swimming = true
		Y.kan_tik(pl, i)
	pl.swimming = false
	print("KAN yikaninca kalan ", (Game.profile.get("kan_leke", []) as Array).size())
	# 2) kopma
	e.visible = true
	e.rotation.y = PI * 0.5
	e.max_hp = 500.0
	e.hp = 500.0
	for q in ["arm_l", "leg_r"]:
		var t0 := Time.get_ticks_usec()
		LazyFx.g("Limbs").hurt(e, q, "lost", {"dir": Vector3(1, 0, -0.3)})
		print("KAN kopma ms ", (Time.get_ticks_usec() - t0) / 1000.0, " parca ", FX.kan()._parcalar.size())
		e.set_physics_process(false)
		var pr: Node3D = FX.kan()._parcalar[-1][0] if not FX.kan()._parcalar.is_empty() else null
		cam.look_at_from_position(e.global_position + Vector3(0.6, 1.5, -2.6), e.global_position + Vector3(0.3, 1.0, 0))
		await _w(0.18)
		await _cek("k_%s_1" % q)
		await _w(1.6)
		var kb: Vector3 = LazyFx.g("Limbs")._bone_world(e, LazyFx.g("Limbs").LOWER[q])
		cam.look_at_from_position(kb + Vector3(-0.35, 0.25, -0.8), kb)
		await _cek("k_%s_kesit" % q)
		if pr:
			cam.look_at_from_position(pr.global_position + Vector3(0.5, 0.7, 0.6), pr.global_position)
			await _cek("k_%s_parca" % q)
	# 3) örgüt penceresi
	Hud.visible = true
	Game.settings["ui_scale"] = 1.5
	get_tree().root.content_scale_factor = 1.5
	LazyFx.g("OrgPanel").open("kur")
	await get_tree().create_timer(0.6, true).timeout
	await _cek("org")
	LazyFx.g("Menus").clear()
	get_tree().paused = false
	Game.settings["ui_scale"] = 1.0
	get_tree().root.content_scale_factor = 1.0
	# 4) Sekizō: yumruk yumruk
	e.queue_free()
	Game.set_meta("sandbox", true)
	pl.max_hp = 2000.0
	pl.hp = 2000.0
	pl.set_physics_process(true)
	pl.set_meta("gates", 8)
	pl.set_meta("gates_until", Game.now() + 60.0)
	Game.profile["learned"].append("sekizo")
	Game.profile["level"] = 200
	Game.profile["mastery"] = {}
	for k in Mastery.KEYS:
		Game.profile["mastery"][k] = 90.0
	pl.global_position = at
	await _w(0.4)
	for i in 6:
		var t1 := Time.get_ticks_msec()
		pl.combat.begin_cast("sekizo")
		var ok: bool = pl.combat.action == "cast"
		while pl.combat.action != "" and Time.get_ticks_msec() - t1 < 3000:
			await get_tree().process_frame
		print("KAN sekizo basis %d atildi %s mesgul ms %d adim %d bekleme %.2f hp %.0f hiz %s" % [i + 1, ok, Time.get_ticks_msec() - t1, int(pl.get_meta("sekizo_n", -1)), float(pl.combat.cooldowns.get("sekizo", 0.0)), pl.hp, pl.velocity])
		if i == 2:
			await _cek("sekizo")
		if i == 3:   # havada
			pl.velocity = Vector3.UP * 9.0
			pl.grounded = false
			await _w(0.25)
		await _w(0.08)
	get_tree().quit()
