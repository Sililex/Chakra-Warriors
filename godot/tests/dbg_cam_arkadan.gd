extends Node
## Ölçüm: "Arkadan kilitli" kamera tarzı. Düşman karakterin 100° yanında: kamera ve karakter ona dönüyor mu?
var main: Node


func _fark(a: float, v: Vector3) -> float:
	return absf(rad_to_deg(wrapf(a - atan2(-v.x, -v.z), -PI, PI)))


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await get_tree().create_timer(3.5).timeout
	var pl = main.player
	Game.settings["cam_style"] = 1
	var cf: Vector3 = pl.cam_forward()
	var yan: Vector3 = cf.rotated(Vector3.UP, deg_to_rad(100.0))
	var e = Enemy.new()
	var a = Enemy.archetype("rogue", 0)
	a["hp"] = 999999.0
	e.setup(a)
	get_tree().current_scene.add_child(e)
	e.global_position = pl.global_position + yan * 8.0
	e.set_physics_process(false)
	e.set_process(false)
	pl.combat.lock_target = e
	for k in 12:
		await get_tree().create_timer(0.1).timeout
		var d: Vector3 = e.global_position - pl.global_position
		print("CAM t=%.1f kamera_farki=%.0f karakter_farki=%.0f pitch=%.1f dy=%.2f" % [k * 0.1 + 0.1, _fark(deg_to_rad(pl.yaw), d), _fark(pl.facing, d), pl.pitch, d.y])
	# kilit kalkınca, dövüş yok: koşarken kamera arkaya döner mi
	pl.combat.lock_target = null
	pl.fight_until = 0.0
	e.queue_free()
	pl.facing = deg_to_rad(pl.yaw) + PI * 0.5
	pl._cam_mouse_ms = -100000
	for k in 15:
		pl.velocity = Vector3(-sin(pl.facing), 0, -cos(pl.facing)) * 6.0
		await get_tree().create_timer(0.1).timeout
	print("CAM_KOSU kamera-karakter farki=%.0f" % absf(rad_to_deg(wrapf(deg_to_rad(pl.yaw) - pl.facing, -PI, PI))))
	Game.settings["cam_style"] = 0
	print("CAM TEST OK")
	get_tree().quit()
