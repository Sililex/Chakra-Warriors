extends Node
## Hotfix yürüme / koşu geri geldi mi: oyuncu gerçekten yürür / koşar / depar atar; oynayan klip ve hız yazılır
var main: Node
func _ready() -> void:
	await get_tree().process_frame
	Menus.clear()
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	await get_tree().create_timer(6.0).timeout
	for k in 20:
		if Interiors.inst == null or Interiors.inst.inside == "":
			break
		main._leave_interior()
		await get_tree().create_timer(0.5).timeout
	Hud.close_dialog()
	var pl = main.player
	var v = Game.village("konoha")
	var p: Vector3 = Missions.open_ground(Game.from_map(Vector2(float(v["x"]), float(v["y"]))) + Vector3(-160, 0, -160), 40.0)
	p.y = Game.ground_height(p.x, p.z) + 0.5
	pl.global_position = p
	await get_tree().create_timer(3.0).timeout
	for faz in [["yurume", 0.3, false], ["kosu", 1.0, false], ["depar", 1.0, true]]:
		Input.action_press("forward", faz[1])
		if faz[2]:
			Input.action_press("dash")
		for i in 6:
			await get_tree().create_timer(0.5).timeout
			var hv = Vector3(pl.velocity.x, 0, pl.velocity.z).length()
			print("LOCO %s hiz=%.1f klip=%s anim=%s ninja=%.2f" % [faz[0], hv, pl.model.current, pl.model.anim.current_animation, float(pl.model.overlay.weights.get("ninja_run", 0.0))])
		get_viewport().get_texture().get_image().save_png("res://../_tmp/loco_%s.png" % faz[0])
		Input.action_release("forward")
		Input.action_release("dash")
		await get_tree().create_timer(1.0).timeout
	print("LOCO BITTI")
	get_tree().quit()
