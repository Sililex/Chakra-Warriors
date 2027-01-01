extends Node
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "kiri", "element": "suiton", "hair_style": "s1"}
	main._start_new_game()
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(3.0)
	Hud.close_dialog()
	pl.set("god", true)
	var BM = LazyFx.g("BijuModes")
	var cam := Camera3D.new()
	cam.fov = 30
	main.add_child(cam)
	var no := 0
	for b in Array(OS.get_environment("BIDS").split(",")):
		for hs in Array(OS.get_environment("SAC").split(",")):
			BM.stop()
			await _w(0.3)
			Game.profile["jinchuriki"] = "" if b == "jubi" else b
			Game.profile["jubi_jinchuriki"] = b == "jubi"
			Game.profile["look"]["hair_style"] = hs
			pl.rebuild_model() if pl.has_method("rebuild_model") else pl.model.build(Game.profile["look"])
			await _w(1.0)
			pl.max_chakra = 5000.0
			pl.chakra = 5000.0
			BM.start(1)
			await _w(2.2)
			Hud.visible = false
			for a in [0, 1]:
				var hp: Vector3 = pl.model.skel.global_transform * pl.model.skel.get_bone_global_pose(pl.model.skel.find_bone("Head")).origin + Vector3.UP * 0.15
				var y: float = pl.model.global_rotation.y + [PI + 0.25, PI * 0.5][a]
				cam.global_position = hp + Vector3(sin(y), 0.12, cos(y)) * 1.7
				cam.look_at(hp)
				cam.current = true
				await get_tree().process_frame
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/liste30/an_%d.jpg" % no, 0.9)
				no += 1
	print("SO BITTI ", no)
	get_tree().quit()
