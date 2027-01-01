extends Node
## Konoha kapısı önündeki nehir: su çarkı ve kıyı; dört bakış
var main: Node
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "eye": Color(0.3, 0.2, 0.1), "village": "konoha", "element": "katon", "hair_style": "s1", "hair": Color(0.08, 0.08, 0.1), "top": Color(0.3, 0.3, 0.5), "bottom": Color(0.2, 0.2, 0.25), "outfit": ""}
	main._start_new_game()
	var pl = main.player
	var w := Vector3(-408.8, 4.8, 1212.6)
	pl.respawn(Vector3(-422, Game.ground_height(-422, 1190) + 0.5, 1190))
	await get_tree().create_timer(9.0).timeout
	Hud.close_dialog()
	Hud.show_game_hud(false)
	main.world.env.time_of_day = 0.42
	var c := Camera3D.new()
	main.add_child(c)
	c.fov = 60.0
	c.make_current()
	var i := 0
	for q in [[Vector3(26, 7, 6), w + Vector3.UP * 1.5], [Vector3(6, 4.5, 12), w + Vector3.UP * 1.5], [Vector3(-8, 6, -9), w + Vector3.UP], [Vector3(45, 14, -30), w + Vector3(20, 0, 0)]]:
		c.global_position = w + q[0]
		c.look_at(q[1])
		await get_tree().create_timer(2.0).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/vadi/cark_%d.jpg" % i, 0.9)
		i += 1
	get_tree().quit()
