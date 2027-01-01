extends "res://tests/dbg_kmod.gd"
## Yamanaka / Uzumaki yeni teknikleri: IDS=..., oyuncu atar; NPC=1 ise düşman oyuncuya atar. Kare zamanları T=0.8,1.6,...
func _dus(at: Vector3, kan: String) -> Enemy:
	var e := Enemy.new()
	var ar = Enemy.archetype("rogue", 0)
	ar["level"] = int(OS.get_environment("LV")) if OS.get_environment("LV") != "" else 60
	ar["clan"] = kan
	ar["respawn"] = false
	e.setup(ar)
	main.actors.add_child(e)
	e.global_position = at
	return e
func _ready() -> void:
	process_priority = 900
	await get_tree().process_frame
	main.shot_dir = "D:/Naruto 3D Game/_tmp/mod/klans"
	var ids: Array = Array(OS.get_environment("IDS").split(","))
	var yam: bool = String(ids[0]).begins_with("shin")
	main.creator_state = {"slot": 3, "name": "Test", "gender": "f" if yam else "m", "clan": "yamanaka" if yam else "uzumaki", "skin": Color(0.95, 0.8, 0.7), "eye": Color(0.3, 0.6, 0.7), "village": "konoha", "element": "katon", "hair_style": "s1", "hair": Color(0.93, 0.85, 0.55) if yam else Color(0.75, 0.13, 0.10), "top": Color(0.35, 0.25, 0.5), "bottom": Color(0.2, 0.2, 0.25), "outfit": ""}
	main._start_new_game()
	pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(2.5)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	main.world.env.time_of_day = float(OS.get_environment("SAAT")) if OS.get_environment("SAAT") != "" else 0.42
	Game.profile["level"] = 100
	for n in main.world.find_children("*", "MultiMeshInstance3D", true, false):
		n.visible = false
	cc = Camera3D.new()
	main.add_child(cc)
	cc.fov = 58.0
	cc.make_current()
	pl.max_chakra = 9000.0
	pl.chakra = 9000.0
	pl.max_hp = 5000.0
	pl.hp = 5000.0
	var pj = LazyFx.g("PathJutsu").get_pinst()
	var npc: bool = OS.get_environment("NPC") == "1"
	for id in ids:
		var f: Vector3 = pl.face_dir()
		var at: Vector3 = Game.TEST_BAHCE + f * 9.0
		at.y = Game.ground_height(at.x, at.z) + 0.2
		var e := _dus(at, "yamanaka" if yam else "uzumaki")
		await _w(0.8)
		e.max_hp = 6000.0
		e.hp = 6000.0
		if npc:
			e.max_chakra = 5000.0
			e.chakra = 5000.0
		else:
			e.set_physics_process(true)
			e.set_meta("kukla", true)
			pj.st(e, "stun", 9.0)
		pl.hp = pl.max_hp
		var hc: float = pl.hp
		var he: float = e.hp
		var A: Node3D = e if npc else pl
		var B: Node3D = pl if npc else e
		var t0 := Time.get_ticks_usec()
		pj.call("p_" + id, A, B)
		print("SO %s atis karesi %.0f ms, stunlar %s" % [id, (Time.get_ticks_usec() - t0) / 1000.0, str(B.statuses)])
		var orta: Vector3 = (A.global_position + B.global_position) * 0.5
		var yan: Vector3 = (B.global_position - A.global_position).normalized()
		var sag: Vector3 = yan.cross(Vector3.UP)
		var kay: float = float(OS.get_environment("KU")) if OS.get_environment("KU") != "" else 15.0
		cc.global_position = B.global_position + sag * kay * 0.55 - yan * kay * 0.9 + Vector3.UP * kay * 0.32
		cc.look_at(B.global_position + Vector3.UP * (3.0 if id in ["shinkai_hokai", "kongo_fusa_haritsuke"] else 1.0))
		var bas := Time.get_ticks_msec()
		var i := 0
		for ts in OS.get_environment("T").split(","):
			while (Time.get_ticks_msec() - bas) / 1000.0 < float(ts):
				await get_tree().process_frame
			Engine.time_scale = 0.001
			await main.shot("%s_%s%d" % [id, "npc_" if npc else "", i])
			Engine.time_scale = 1.0
			bas = Time.get_ticks_msec() - int(float(ts) * 1000.0)
			i += 1
		await _w(1.5)
		print("SO %s bitti: atan can %.0f -> hedef can %.0f (once %.0f / %.0f) hedef durum %s atan durum %s fps %d" % [id, A.hp, B.hp, hc, he, str(B.statuses), str(A.statuses), Engine.get_frames_per_second()])
		e.queue_free()
		await _w(0.6)
		pl.hp = pl.max_hp
	get_tree().quit()
