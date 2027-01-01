extends Node
## Chikushōdō: Pain'in 8 hayvanı (Blender, kanon) tek tek çağrılır; bekleme ve teknik karesi çekilir (_tmp/pain_oyun/)
var main: Node
const M := [["rin_dog", 5.5], ["rin_rhino", 5.0], ["rin_ox", 5.5], ["rin_panda", 5.0], ["rin_chameleon", 4.2], ["rin_centipede", 3.0], ["rin_crab", 4.0], ["rin_bird", 7.0]]
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.9, 0.45, 0.12), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	await main._start_new_game()
	await get_tree().create_timer(2.0).timeout
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var at := Vector3.ZERO
	var eb := 1e9
	for oz in [500.0, 700.0, 900.0, 1100.0]:
		var q: Vector3 = Missions.open_ground(pl.global_position + Vector3(0, 0, oz), 80.0)
		for i in 40:
			var a := q + Vector3(randf_range(-12, 12), 0, randf_range(-12, 12))
			a.y = Game.ground_height(a.x, a.z)
			var sl := 0.0
			for k in 8:
				sl = maxf(sl, absf(Game.ground_height(a.x + sin(k * 0.785) * 6.0, a.z + cos(k * 0.785) * 6.0) - a.y))
			sl += absf(Game.ground_height(a.x, a.z - 22.0) - a.y) * 0.3
			if sl < eb:
				eb = sl
				at = a
	at.y = Game.ground_height(at.x, at.z) + 0.3
	pl.respawn(at)
	await get_tree().create_timer(5.0).timeout
	Hud.close_dialog()
	Hud.show_game_hud(false)
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/pain_oyun")
	var cam = Camera3D.new()
	main.add_child(cam)
	cam.far = 3000.0
	cam.current = true
	var only := OS.get_environment("PAIN_ONLY")
	for e in M:
		if only != "" and not String(e[0]).contains(only):
			continue
		var fd: Vector3 = pl.face_dir()
		var h := float(e[1])
		var d: Dictionary = (Contracts.DEFS["köpek"]["tiers"][2] as Dictionary).duplicate(true)
		d["name"] = String(e[0]); d["h"] = h; d["hp"] = 9000.0; d["mount"] = false; d["split"] = OS.get_environment("PAIN_BOL") != "" and e[0] == "rin_dog"; d["model"] = e[0]; d["fly"] = false; d["lines"] = ["..."]
		var s = Summon.new()
		s.contract = "köpek"; s.tier = 2; s.def = d; s.owner_f = pl; s.team = pl.team
		get_tree().current_scene.add_child(s)
		var sp: Vector3 = Game.jutsu_floor_at(pl.global_position + fd * 22.0)
		s.global_position = sp
		s.life = 60.0
		await get_tree().create_timer(3.0).timeout
		var c: Vector3 = s.global_position + Vector3.UP * h * 0.5
		var sf: Vector3 = s.face_dir()
		var side := sf.cross(Vector3.UP)
		cam.global_position = c + (sf * 0.75 + side * 0.65 + Vector3.UP * 0.25).normalized() * h * 2.6
		cam.look_at(c)
		await get_tree().create_timer(0.3).timeout
		get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/pain_oyun/%s_a.png" % e[0])
		cam.global_position = c + (side * 1.0 + Vector3.UP * 0.15).normalized() * h * 2.8
		cam.look_at(c)
		await get_tree().create_timer(0.2).timeout
		get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/pain_oyun/%s_c.png" % e[0])
		s.bl._play("sk_ozel", [])
		await get_tree().create_timer(0.55).timeout
		cam.global_position = c + (sf * 0.6 - side * 0.8 + Vector3.UP * 0.3).normalized() * h * 2.8
		cam.look_at(c)
		await get_tree().create_timer(0.15).timeout
		get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/pain_oyun/%s_b.png" % e[0])
		if d["split"]:   # kanon bölünme: darbe -> yaradan et kopar, yeni köpek ondan büyür
			await get_tree().create_timer(1.0).timeout
			cam.global_position = c + (sf * 0.3 + side * 1.0 + Vector3.UP * 0.35).normalized() * h * 3.4
			cam.look_at(c + side * h * 0.4)
			s.take_hit({"dmg": 60.0, "dir": -side, "kind": "heavy"})
			for k in [0.12, 0.3, 0.5, 0.8, 1.3]:
				await get_tree().create_timer(k - (0.0 if k == 0.12 else [0.12, 0.3, 0.5, 0.8][[0.3, 0.5, 0.8, 1.3].find(k)])).timeout
				get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/pain_oyun/bol_%d.png" % int(k * 100))
			for q in get_tree().current_scene.get_children():
				if q is Summon and q != s:
					q.queue_free()
		print("PAIN %s boy=%.2f" % [e[0], s.height])
		s.queue_free()
		await get_tree().create_timer(0.5).timeout
	get_tree().quit()
