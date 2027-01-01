extends Node
## Ölçüm: jutsu atarken karakter nişangâha mı dönüyor, yandaki düşmana mı? (kilitsiz)
## A: kameranın baktığı yönde 15 m; B: karakterin önünde, kameraya 70° yanda 7 m.
var main: Node


func _yon(pl, v: Vector3) -> float:
	var a := atan2(-v.x, -v.z)
	return absf(rad_to_deg(wrapf(pl.facing - a, -PI, PI)))


func _dusman(at: Vector3) -> Enemy:
	var e = Enemy.new()
	var a = Enemy.archetype("rogue", 0)
	a["hp"] = 999999.0
	e.setup(a)
	get_tree().current_scene.add_child(e)
	e.global_position = at
	e.home = at
	e.set_physics_process(false)
	e.set_process(false)
	return e


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	Hud.show_game_hud(false)
	await get_tree().create_timer(3.0).timeout
	var pl = main.player
	Game.profile["level"] = 40
	pl.chakra = 9999.0
	pl.max_chakra = 9999.0
	await get_tree().create_timer(0.5).timeout
	var cf: Vector3 = pl.cam_forward()
	var yan: Vector3 = cf.rotated(Vector3.UP, deg_to_rad(70.0))
	var A = _dusman(pl.global_position + cf * 15.0)
	var B = _dusman(pl.global_position + yan * 7.0)
	for tur in 2:
		pl.combat.lock_target = null
		pl.facing = atan2(-yan.x, -yan.z)   # karakter B'ye dönük, kamera A'ya bakıyor
		pl.combat.cooldowns.clear()
		pl.chakra = 9999.0
		await get_tree().create_timer(0.3).timeout
		pl.combat.begin_cast("bone_bullets")
		var en_a := 999.0
		var en_b := 999.0
		for k in 20:
			await get_tree().create_timer(0.05).timeout
			var ca: float = _yon(pl, A.global_position - pl.global_position) if is_instance_valid(A) else -1.0
			var cb: float = _yon(pl, B.global_position - pl.global_position)
			var cc: float = _yon(pl, pl.cam_forward())
			print("YON tur=%d t=%.2f A=%.0f B=%.0f kamera=%.0f eylem=%s" % [tur, k * 0.05 + 0.05, ca, cb, cc, pl.combat.action])
		print("YON_OZET tur=%d (0: A var, 1: A yok) son: A farki=%.0f B farki=%.0f kamera farki=%.0f" % [tur, _yon(pl, A.global_position - pl.global_position) if is_instance_valid(A) else -1.0, _yon(pl, B.global_position - pl.global_position), _yon(pl, pl.cam_forward())])
		if tur == 0:
			A.queue_free()
		await get_tree().create_timer(1.0).timeout
	print("YON TEST OK")
	get_tree().quit()
