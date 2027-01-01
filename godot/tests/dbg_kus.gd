extends "res://tests/dbg_kmod.gd"
## Binilen kil kuşu / ejder: gidiş yönü, yaratık yönü (gaga - kuyruk), ayak altı
func _ready() -> void:
	process_priority = 900
	await get_tree().process_frame
	main.shot_dir = "D:/Naruto 3D Game/_tmp/mod/kus"
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "eye": Color(0.3, 0.2, 0.1), "village": "iwa", "element": "doton", "hair_style": "s1", "hair": Color(0.08, 0.08, 0.1), "top": Color(0.3, 0.3, 0.5), "bottom": Color(0.2, 0.2, 0.25), "outfit": ""}
	main._start_new_game()
	pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(2.5)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	main.world.env.time_of_day = 0.42
	for n in main.world.find_children("*", "MultiMeshInstance3D", true, false):
		n.visible = false
	cc = Camera3D.new()
	main.add_child(cc)
	cc.fov = 50.0
	pl.max_chakra = 9000.0
	pl.chakra = 9000.0
	var pj = LazyFx.g("PathJutsu").get_pinst()
	for id in OS.get_environment("IDS").split(","):
		pj.call("p_" + id, pl, null)
		await _w(1.6)
		await main.shot(id + "_oyun0")
		Input.action_press("forward")
		await _w(1.6)
		var a: Vector3 = pl.global_position
		await _w(0.4)
		var git: Vector3 = (pl.global_position - a).normalized()
		await main.shot(id + "_oyun")
		for e in main.find_children("*", "Skeleton3D", true, false):
			var k: Node = e.get_parent()
			while k != null and not k.has_method("binek_izle"):
				k = k.get_parent()
			if k == null:
				continue
			var ad := []
			for b in e.get_bone_count():
				ad.append("%s %s" % [e.get_bone_name(b), str((e.get_bone_global_pose(b).origin * 100.0).round() / 100.0)])
			print("SO %s gidis %s  yaratik-ileri.gidis %.2f  model+Z.gidis %.2f yuz.gidis %.2f" % [id, git, k.ileri().dot(git), pl.model.global_basis.z.normalized().dot(git), pl.face_dir().dot(git)])
		cc.make_current()
		for q in [[85.0, 9.0, 1.0, 0.5], [150.0, 9.0, 3.5, 0.5], [60.0, 3.2, -0.3, 0.2]]:
			_k = [q[0], q[1], q[2], q[3]]
			await _w(0.2)
			await main.shot("%s_%d_%d" % [id, int(q[0]), int(q[1])])
		pl.get_viewport().get_camera_3d()
		cc.current = false
		if main.has_method("restore_cam"):
			main.restore_cam()
		Input.action_release("forward")
		pl.stop_flight()
		await _w(2.5)
	get_tree().quit()
