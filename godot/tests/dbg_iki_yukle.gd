extends Node
## Çökme (2026-12-31 oyuncu, 5700 XT): bir kayıt oynanır, menüye dönülür, başka kayıt yüklenir, bir dakika sonra sessizce kapanıyordu
var main: Node
func w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "nara", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	var cs: Dictionary = main.creator_state.duplicate(true)
	main._start_new_game()
	await w(3.0)
	while main.loading != null: await w(0.3)
	await w(4.0)
	Game.save_game()
	print("SO birinci hazir")
	for tur in 3:
		main.to_main_menu()
		await w(3.0)
		if tur % 2 == 0:
			var c2 := cs.duplicate(true)
			c2["slot"] = 94; c2["village"] = "yu" if tur == 0 else "suna"; c2["clan"] = "none"
			main.creator_state = c2
			main._start_new_game()
		else:
			main.load_slot(int(cs["slot"]))
		await w(3.0)
		while main.loading != null: await w(0.3)
		Hud.close_dialog()
		var o: Vector3 = Game.player.global_position
		for i in 12:
			await w(1.5)
			if Interiors.inst.inside != "": await Interiors.inst.exit()
			o += Vector3(60, 0, 25)
			Game.player.global_position = Vector3(o.x, Game.ground_height(o.x, o.z) + 1.0, o.z)
		print("SO tur %d saglam, dugum %d yetim %d" % [tur, get_tree().get_node_count(), Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)])
	print("SO bitti")
	get_tree().quit()
