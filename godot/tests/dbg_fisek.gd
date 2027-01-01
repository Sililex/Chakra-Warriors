extends Node
## Havai fişek türleri, bahçede gece gökyüzünde
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "suiton", "village": "konoha", "hair_style": "kısa", "rank": 1}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null:
		await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	Game.world.env.time_of_day = 0.88
	var pl = main.player
	var y0: Vector3 = pl.global_position - Vector3(sin(pl.facing), 0, cos(pl.facing)) * 45.0
	var cam := Camera3D.new()
	add_child(cam)
	cam.fov = 70
	cam.far = 4000
	cam.global_position = pl.global_position + Vector3.UP * 1.7
	cam.look_at(y0 + Vector3.UP * 42.0)
	cam.current = true
	await _w(1.0)
	var F = load("res://scripts/world/havai_fisek.gd")
	var r := [["ff7a3a", "ffd35a"], ["ffe04a", "ffb03a"], ["6ac8ff", "ff6ab8"], ["b070ff", "ffffff"], ["ff7a3a", "7ddc6a"]]
	var i := 0
	for t in ["kure", "sogut", "halka", "citir", "arma"]:
		F.at(get_tree().current_scene, y0, 55.0, t, Color(r[i][0]), Color(r[i][1]), "konoha")
		await _w(1.35 + 0.1)
		for k in 4:
			await _w([0.05, 0.35, 0.6, 0.9][k])
			await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			im.resize(1280, 720)
			im.save_jpg("res://../_tmp/senlik/o_f_%s%d.jpg" % [t, k], 0.9)
		await _w(3.0)
		i += 1
	get_tree().quit()
