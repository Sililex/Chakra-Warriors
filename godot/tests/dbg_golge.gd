extends Node
## Kagemane: oyuncu düşmana atar (uzama, dolma, bağ, birlikte yürüme, bırakma), sonra düşman oyuncuya atar; görüntü -> _tmp/golge/<ad>.jpg
var main: Node
var cam: Camera3D


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _kare(ad: String, yer: Vector3, bak: Vector3) -> void:
	cam.global_position = yer
	cam.look_at(bak)
	cam.current = true
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/golge/%s.jpg" % ad), 0.92)


func _golge() -> Node:
	for n in get_tree().current_scene.get_children():
		if n.get_script() and String(n.get_script().resource_path).ends_with("kagemane_golge.gd"):
			return n
	return null


func _ready() -> void:
	await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://").path_join("../_tmp/golge"))
	main.creator_state = {"top": Color(0.2, 0.3, 0.5), "pants": Color(0.15, 0.15, 0.2), "slot": 3, "name": "Test", "gender": "m", "clan": "nara", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "skin": Color(0.95, 0.8, 0.68), "eye": Color(0.2, 0.15, 0.1)}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	Game.world.env.time_of_day = 0.4
	var c0: Vector3 = Exams.find_point(["training"], "konoha")
	pl.respawn(c0 + Vector3(70, 1, 0))
	await _w(5.0)
	Hud.close_dialog()
	Game.profile["level"] = 90
	for k in ["ninjutsu"]:
		Game.profile.get_or_add("mastery", {})[k] = 200.0
	if not "kagemane" in Game.profile["learned"]:
		Game.profile["learned"].append("kagemane")
	cam = Camera3D.new()
	cam.fov = 55.0
	main.add_child(cam)
	Hud.visible = false
	var p0: Vector3 = pl.global_position
	var e = Enemy.new()
	e.setup(Enemy.archetype("rogue", 1))
	get_tree().current_scene.add_child(e)
	e.global_position = Game.jutsu_floor_at(p0 + Vector3(0, 1, -11))
	await _w(1.0)
	e.set_physics_process(false)
	pl.max_chakra = 400.0
	pl.chakra = 400.0
	pl.facing = 0.0
	e.facing = PI
	pl.combat.lock_target = e
	var r = pl.combat.begin_cast("kagemane")
	print("GL cast %s" % str(r))
	var g: Node = null
	var t0 := Time.get_ticks_msec()
	while g == null and Time.get_ticks_msec() - t0 < 6000:
		await get_tree().process_frame
		g = _golge()
	print("GL gölge doğdu=%s %.2f sn" % [g != null, (Time.get_ticks_msec() - t0) / 1000.0])
	if g == null:
		get_tree().quit()
		return
	await _w(0.32)
	await _kare("1_gol", pl.global_position + Vector3(1.4, 1.5, -2.2), pl.global_position + Vector3(0, 0.1, -0.2))
	await _w(0.2)
	await _kare("2_uzama", pl.global_position + Vector3(4.5, 4.2, 5.0), pl.global_position + Vector3(0, 0.3, -4.5))
	print("GL uzama aşama %s boy %.1f" % [g.asama, g.uzun])
	while is_instance_valid(g) and g.asama != "bag" and Time.get_ticks_msec() - t0 < 12000:
		await get_tree().process_frame
	print("GL bağ=%s bind=%s" % [g.asama if is_instance_valid(g) else "yok", e.has_status("bind")])
	await _w(0.2)
	await _kare("3_dolma", e.global_position + Vector3(2.4, 3.2, 3.4), e.global_position + Vector3(0, 0.3, 0.6))
	await _w(0.6)
	var o: Vector3 = (pl.global_position + e.global_position) * 0.5
	await _kare("4_bag", o + Vector3(9.5, 4.2, 0), o + Vector3(0, 0.5, 0))
	e.set_physics_process(true)
	var pe: Vector3 = e.global_position
	var pp: Vector3 = pl.global_position
	for i in 60:
		pl.global_position += Vector3(0, 0, -0.03)
		pl.model.play("walk", 0.1)
		await get_tree().process_frame
		if i == 40:
			o = (pl.global_position + e.global_position) * 0.5
			await _kare("5_yuru", o + Vector3(7.5, 3.6, 0), o + Vector3(0, 0.6, 0))
	print("GL oyuncu %.2f m, hedef %.2f m yürüdü (yön %s)" % [pp.distance_to(pl.global_position), pe.distance_to(e.global_position), str((e.global_position - pe).snapped(Vector3.ONE * 0.01))])
	print("GL chakra %.0f, bind %s, FPS %d" % [pl.chakra, e.has_status("bind"), Engine.get_frames_per_second()])
	pl.chakra = 1.0
	await _w(0.35)
	await _kare("6_cekil", o + Vector3(7.5, 3.6, 0), o + Vector3(0, 0.6, 0))
	await _w(1.0)
	print("GL bitti mi=%s bind=%s ayar=%s" % [not is_instance_valid(g), e.has_status("bind"), e.has_meta("kagemane_hold")])
	# atan vurulunca gölge çekilir
	await _w(3.5)
	pl.chakra = 300.0
	pl.combat.lock_target = e
	pl.combat.begin_cast("kagemane")
	t0 = Time.get_ticks_msec()
	while not e.has_meta("kagemane_hold") and Time.get_ticks_msec() - t0 < 8000:
		await get_tree().process_frame
	var ikinci: bool = e.has_meta("kagemane_hold")
	print("GL ikinci atış: uzaklık %.1f, menzil %.1f, düşman hali %s, oyuncu hali %s, chakra %.0f" % [pl.global_position.distance_to(e.global_position), Jutsu.shadow_reach(), e.state, pl.combat.action, pl.chakra])
	await _w(0.6)
	pl.take_hit({"damage": 5.0, "attacker": e, "hitstun": 0.6, "dir": Vector3(0, 0, 1)})
	await _w(0.3)
	print("GL darbe: bağlıydı=%s, vurulunca hal=%s, bağ sürüyor=%s" % [ikinci, pl.combat.action, e.has_meta("kagemane_hold")])
	# yapay zekâ: aynı teknik oyuncuya
	await _w(3.5)
	pl.chakra = 300.0
	var eski: float = e.get("chakra") if e.get("chakra") != null else -1.0
	e.facing = atan2(-(pl.global_position - e.global_position).x, -(pl.global_position - e.global_position).z)
	e.state = "idle"
	e.global_position = Game.jutsu_floor_at(pl.global_position + Vector3(0, 1, -9))
	print("GL düşman atıyor: uzaklık %.1f, menzil %.1f, düşman hali %s, oyuncu hali %s" % [pl.global_position.distance_to(e.global_position), Jutsu.shadow_reach(), e.state, pl.combat.action])
	Jutsu.execute(e, "kagemane", pl)
	t0 = Time.get_ticks_msec()
	var bagli := -1.0
	var kopan := -1.0
	var foto := false
	while Time.get_ticks_msec() - t0 < 12000:
		await get_tree().process_frame
		var s := (Time.get_ticks_msec() - t0) / 1000.0
		if bagli < 0.0 and pl.has_status("bind"):
			bagli = s
		if bagli >= 0.0 and s > bagli + 0.8 and not foto:
			foto = true
			o = (pl.global_position + e.global_position) * 0.5
			await _kare("7_dusman_atti", o + Vector3(7.5, 3.6, 0), o + Vector3(0, 0.6, 0))
		if bagli >= 0.0 and kopan < 0.0 and not pl.has_status("bind"):
			kopan = s
			break
	print("GL düşman attı: bağlandı %.1f sn, çözüldü %.1f sn, düşman chakra %.0f -> %.0f" % [bagli, kopan, eski, float(e.get("chakra")) if e.get("chakra") != null else -1.0])
	print("GL bitti")
	get_tree().quit()
