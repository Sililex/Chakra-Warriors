extends "res://tests/dbg_fps_uc.gd"
## Öğle / akşam / gece ve ortam gölgesi, gölge, ışık kapalıyken kart süresi (ana cadde + köy dışı)


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "top": Color(0.9, 0.45, 0.12), "eye": Color(0.2, 0.4, 0.9), "skin": Color(0.96, 0.8, 0.66)}
	await main._start_new_game()
	await get_tree().create_timer(2.0).timeout
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		Interiors.inst.exit()
		await get_tree().create_timer(2.0).timeout
	Game.perf_uncap = true
	Cheats.weather = "clear"
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var O: Vector3 = Game.konoha_bl.O
	for sp in [["ana cadde", Vector3(0, 0, 330), 0.0], ["köy dışı", Vector3(0, 0, 1050), 180.0]]:
		var at: Vector3 = Missions.open_ground(O + sp[1], 6.0)
		at.y = Game.terrain_height(at.x, at.z) + 1.0
		main.player.respawn(at)
		main.player.yaw = sp[2]
		for sa in [["öğle", 0.45], ["akşam", 0.76], ["gece", 0.95]]:
			main.world.env.time_of_day = sa[1]
			await get_tree().create_timer(2.5).timeout
			print("GECE ", sp[0], " ", sa[0], " ", await _olc(1.2))
		var isik := main.find_children("*", "OmniLight3D", true, false).filter(func(q): return q.is_visible_in_tree())
		print("GECE ışık ", isik.size(), " gölgeli ", isik.filter(func(q): return q.shadow_enabled).size())
		for q in isik:
			q.visible = false
		await get_tree().create_timer(0.3).timeout
		print("GECE ", sp[0], " gece ışıksız ", await _olc(1.0))
		for q in isik:
			if is_instance_valid(q):
				q.visible = true
		var ee: Environment = main.world.env.env
		ee.ssao_enabled = false
		await get_tree().create_timer(0.3).timeout
		print("GECE ", sp[0], " gece ortam gölgesiz ", await _olc(1.0))
		ee.ssao_enabled = true
	get_tree().quit()
