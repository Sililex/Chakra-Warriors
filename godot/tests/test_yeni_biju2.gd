extends Node
## Yeni Shukaku / Matatabi: tam dönüşümde her teknik (görüntü + gerçek hasar), Susanoo zırhı, yabani canavara vuruş. ID=..., TEST_ALANI=1
var main: Node
var pl

func _process(_dt: float) -> void:
	if pl:
		pl.chakra = pl.max_chakra
		pl.hp = pl.max_hp

func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "uchiha", "element": "katon", "hair_style": "dağınık", "hair": Color(0.08, 0.08, 0.1), "top": Color(0.15, 0.2, 0.33), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	Hud.show_game_hud(false)
	pl = main.player
	var id := OS.get_environment("ID")
	var pr = Game.profile
	for g in ["sag_goz", "sol_goz"]:
		Gear.grant(pr, "goz_ems", g, null, null, {"lvl": 3, "origin": "dogustan"})
	Gear.apply_look(pr)
	pl.rebuild_model()
	pl.max_chakra = 9999999
	Susanoo.config(pr)["mastery"] = 99999.0
	Game.world.env.time_of_day = 0.45
	Game.world.env.weather_t = 9999.0
	Game.world.env.region_weather = "açık"
	pl.respawn(Game.from_map(Vector2(-29952, 29696)))
	await _w(3.0)
	Hud.close_dialog()
	TailedBeasts.make_jinchuriki(id)
	TailedBeasts.beasts()[id]["trust"] = 100.0
	var cl: BeastCloak = pl.combat.modes.cloak
	cl.set_level(6)
	await _w(1.2)
	await main.shot("y2_%s_0oyuncu" % id)
	var h: float = cl.rig.height_m
	var home: Vector3 = pl.global_position
	var cc := Camera3D.new()
	main.add_child(cc)
	cc.fov = 50.0
	cc.far = 6000.0
	var l = BijuuArts.techs(id)
	print("Y2 %s boy=%.1f teknik=%d" % [id, h, l.size()])
	for i in (range(-2, l.size()) if OS.get_environment("KISIM") != "2" else []):
		pl.global_position = home
		pl.facing = 0.0
		var f := Enemy.new()
		f.setup(Enemy.archetype("rogue", 1))
		main.actors.add_child(f)
		f.global_position = home + Vector3(0, 0, -(h * 0.5 if i == -2 else h * 1.2))
		f.global_position.y = Game.ground_height(f.global_position.x, f.global_position.z)
		f.home = f.global_position
		f.max_hp = 1e7
		f.hp = 1e7
		f.set_physics_process(false)
		pl.combat.lock_target = f
		cl.tech_cd.clear()
		cl.bomb_cd = 0.0
		cc.global_position = home + Vector3(h * 2.0, h * 0.8, -h * 1.1)
		cc.look_at(home + Vector3(0, h * 0.4, -h * 0.35))
		cc.make_current()
		await _w(0.15)
		var key: String = "pence" if i == -2 else ("bijudama" if i == -1 else String(l[i]["key"]))
		if i == -2: cl._giant_swipe()
		elif i == -1: cl._bomb()
		else: cl._tech(i)
		await _w(0.55)
		await main.shot("y2_%s_1%s_a" % [id, key])
		var an: String = cl.rig.bl_ap.current_animation
		var mp: Vector3 = cl.rig.to_local(cl.rig.mouth_pos())
		await _w(0.6)
		await main.shot("y2_%s_1%s_b" % [id, key])
		await _w(2.2)
		print("Y2 %s hareket=%s hasar=%d agiz=%s" % [key, an, 1e7 - f.hp, mp])
		f.queue_free()
	pl.global_position = home
	var eyes = pl.combat.modes.eyes
	eyes.toggle()
	await _w(0.4)
	eyes._start_susanoo()
	await _w(1.5)
	print("Y2 zirh=", cl.rig.get_node_or_null("BeastSus") != null)
	pl.set_process(false)
	pl.set_physics_process(false)
	cc.make_current()
	for s in [["on", Vector3(1.2, 0.8, -2.6)], ["yan", Vector3(3.0, 0.6, 0)], ["arka", Vector3(1.2, 1.0, 2.6)]]:
		cc.global_position = home + s[1] * h
		cc.look_at(home + Vector3.UP * h * 0.45)
		await _w(0.25)
		await main.shot("y2_%s_2zirh_%s" % [id, s[0]])
	pl.set_process(true)
	pl.set_physics_process(true)
	cl.set_level(0)
	eyes._end_susanoo()
	await _w(1.0)
	# yabani: vücuda vuruş + mühür noktaları
	var b = TailedBeast.new()
	b.setup(id)
	get_tree().current_scene.add_child(b)
	var p := home + Vector3(0, 0, -b.height * 0.9)
	p.y = Game.ground_height(p.x, p.z)
	b.global_position = p
	b.home = p
	b.set_physics_process(false)
	await _w(0.6)
	for n in ["head", "chest", "hips"]:
		var nd: Node3D = b.rig.get(n)
		var h0: float = b.hp
		Combat.hit_sphere(pl, nd.global_position, b.height * 0.08, {"dmg": 100.0, "kind": "light"})
		print("Y2 vurus %s hasar=%.0f yer=%s" % [n, h0 - b.hp, b.to_local(nd.global_position)])
	b.take_hit({"dmg": 1e9, "attacker": pl})
	await _w(2.5)
	pl.set_process(false)
	pl.set_physics_process(false)
	print("Y2 boyun_egdi=", b.subdued, " muhur=", b.rig.weak_points.map(func(q): return b.to_local(q.global_position)))
	for s in [["yan", Vector3(1.7, 0.5, 0)], ["on", Vector3(0.9, 0.5, -1.5)]]:
		cc.global_position = p + s[1].rotated(Vector3.UP, b.rig.global_rotation.y) * b.height
		cc.look_at(p + Vector3.UP * b.height * 0.25)
		cc.make_current()
		await _w(0.2)
		await main.shot("y2_%s_3diz_%s" % [id, s[0]])
	print("Y2 BITTI")
	get_tree().quit()
