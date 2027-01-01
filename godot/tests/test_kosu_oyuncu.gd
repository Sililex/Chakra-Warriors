extends Node
## Oyuncu kontrolünde koşu: ileri tuşu basılı, oyunun kendi kamerası + yan kamera; ayak / diz yönü
var main: Node
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	await get_tree().create_timer(2.0).timeout
	Hud.close_dialog()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 0.3, 0))
	await get_tree().create_timer(3.0).timeout
	Hud.close_dialog()
	Hud.show_game_hud(false)
	Input.action_press("forward")
	await get_tree().create_timer(1.5).timeout
	for f in 3:
		await get_tree().create_timer(0.11).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("../_tmp/kosu/oyun_%d.png" % f)
	var cam = Camera3D.new()
	main.add_child(cam)
	Game.world.env.attach_post(cam)
	for f in 4:
		var p: Vector3 = pl.global_position
		var fd: Vector3 = pl.model.global_basis.z   # model ileri
		var yan: Vector3 = Vector3.UP.cross(pl.velocity.normalized())
		cam.global_position = p + yan * 4.0 + Vector3.UP * 1.0
		cam.look_at(p + Vector3.UP * 0.9, Vector3.UP)
		cam.current = true
		await get_tree().create_timer(0.09).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("../_tmp/kosu/yan_%d.png" % f)
		print("KOSU anim=", pl.model.current, " hiz=", pl.velocity, " model_z=", fd)
	Input.action_release("forward")
	get_tree().quit()
