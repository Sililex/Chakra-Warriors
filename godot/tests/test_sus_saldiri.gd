extends Node
## Susanoo silah saldırıları: her silah için sol tık kombosu (3 vuruş) ve sağ tık; vuruş anlarında yandan / önden çekim. LIST "kademe,silah;..." VER: etiket, TIERS: "1,2,3,4,5", CFG: zırh,yüz,silah,renk (ör. "0,0,kilic,0")
var main: Node
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "uchiha", "element": "katon", "hair_style": "dağınık", "hair": Color(0.08, 0.08, 0.1), "top": Color(0.15, 0.2, 0.33), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	Hud.show_game_hud(false)
	var pl = main.player
	var pr = Game.profile
	Gear.grant(pr, "goz_ems", "sag_goz", null, null, {"lvl": 3, "origin": "dogustan"})
	Gear.grant(pr, "goz_ems", "sol_goz", null, null, {"lvl": 3, "origin": "dogustan"})
	Gear.apply_look(pr)
	pl.rebuild_model()
	pl.chakra = 9999999
	pl.max_chakra = 9999999
	Susanoo.config(pr)["mastery"] = 99999.0
	var v = Game.village("suna")
	pl.respawn(Game.TEST_BAHCE if OS.get_environment("TEST_ALANI") != "" else Game.from_map(Vector2(v["x"], v["y"] + float(v["r"]) + 500)))
	await get_tree().create_timer(2.5).timeout
	Hud.close_dialog()
	if OS.get_environment("TOD") != "":
		main.world.env.time_of_day = float(OS.get_environment("TOD"))
	var eyes = pl.combat.modes.eyes
	eyes.toggle()
	await get_tree().create_timer(0.4).timeout
	var ver = OS.get_environment("VER")
	var cc = Camera3D.new()
	main.add_child(cc)
	cc.fov = 45.0
	cc.far = 4000.0
	cc.current = true
	for item in OS.get_environment("LIST").split(";"):
		var q = item.split(",")
		var t = int(q[0])
		var wp = String(q[1])
		Susanoo.config(pr).merge({"color": Susanoo.COLORS[int(q[2]) if q.size() > 2 else 0], "armor": 0, "face": 0, "weapon": wp, "wings": false}, true)
		Susanoo.config(pr)["tier_pref"] = t
		eyes._start_susanoo()
		await get_tree().create_timer(1.0).timeout
		var sn = eyes.susanoo_node
		var h = Susanoo.TIER_HEIGHT[t]
		var f = pl.face_dir()
		var r = f.cross(Vector3.UP).normalized()
		var g = pl.global_position
		pl.set_physics_process(false)
		cc.make_current()
		cc.global_position = g - r * h * 1.9 + f * h * 0.9 + Vector3.UP * h * 0.75
		cc.look_at(g + f * h * 0.7 + Vector3.UP * h * 0.3)
		for k in 3:
			sn.swipe(pl, f)
			await get_tree().create_timer(0.42).timeout
			await main.shot("s_%s_t%d_%s_sol%d" % [ver, t, wp, k])
			await get_tree().create_timer(0.5).timeout
		await get_tree().create_timer(0.6).timeout
		sn.special(pl, f)
		for k in 3:
			await get_tree().create_timer(0.35).timeout
			await main.shot("s_%s_t%d_%s_sag%d" % [ver, t, wp, k])
		await get_tree().create_timer(1.2).timeout
		pl.set_physics_process(true)
		eyes._end_susanoo()
		await get_tree().create_timer(0.35).timeout
	get_tree().quit()
