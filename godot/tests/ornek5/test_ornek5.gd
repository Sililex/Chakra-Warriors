extends Node
## Onay bekleyen beş element örneği (jutsulara bağlı DEĞİL, yalnız gösterim): TEST_ALANI=1, SHOT=klasör, TEK=kimlik,kimlik. Beş an; VIDEO=1 her kare.
var main: Node


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	var pl: Node3D = main.player
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var at: Vector3 = Game.TEST_BAHCE
	at.y = Game.ground_height(at.x, at.z) + 0.3
	pl.respawn(at)
	await _w(3.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	var cam := Camera3D.new()
	cam.fov = 55.0
	main.add_child(cam)
	var sh := OS.get_environment("SHOT")
	var an := {"katon_endan": [0.36, 0.52, 0.80, 0.98, 1.24], "suiton_suiryuudan": [0.38, 0.72, 1.22, 1.62, 2.12], "doton_doryuheki": [0.40, 0.56, 1.05, 1.68, 2.66], "raiton_kangekiha": [0.42, 0.52, 0.66, 0.80, 1.06], "futon_hata_ryu": [0.42, 0.56, 0.72, 0.96, 1.36]}
	var boy := {"katon_endan": 1.7, "suiton_suiryuudan": 2.7, "doton_doryuheki": 3.0, "raiton_kangekiha": 1.5, "futon_hata_ryu": 1.8}
	if not load("res://tests/ornek5/ornek5_fx.gd").can_instantiate():
		print("AK BETIK HATALI")
		get_tree().quit()
		return
	var video := OS.get_environment("VIDEO") == "1"
	if OS.get_environment("BLOOM") == "0":
		for w in get_tree().root.find_children("*", "WorldEnvironment", true, false):
			w.environment.glow_enabled = false
	for id in OS.get_environment("TEK").split(","):
		for kam in OS.get_environment("KAM").split(","):
			pl.respawn(at)
			pl.facing = 0.0
			pl.yaw = 0.0
			var d = LazyFx.g("TrainingDummy").new()
			d.max_hp = 1e9
			d.hp = 1e9
			get_tree().current_scene.add_child(d)
			var dp := at + Vector3(0, 0, -10)
			d.global_position = Vector3(dp.x, Game.ground_height(dp.x, dp.z), dp.z)
			await _w(0.5)
			cam.current = true
			var p0: Vector3 = pl.global_position
			if kam == "omuz":
				cam.global_position = p0 + Vector3(1.3, 2.3, 3.6)
				cam.look_at(p0 + Vector3(0, 1.2, -7))
			else:
				cam.global_position = p0 + (Vector3(6.6, 3.0, -10.2) if id == "doton_doryuheki" else Vector3(7.4, 2.7, -6.0))
				cam.look_at(p0 + (Vector3(0, 1.5, -3.6) if id == "doton_doryuheki" else Vector3(0, 1.7, -5.6)))
			CastAnim.play(pl, id, 0.45)
			var fx = load("res://tests/ornek5/ornek5_fx.gd").new()
			get_tree().current_scene.add_child(fx)
			fx.kur(id, p0, d.global_position, Game.ground_height)
			var n := 0
			var k := 0
			while fx.t < boy[id]:
				fx.ilerle(1.0 / 60.0)
				await RenderingServer.frame_post_draw
				var vid: bool = video and kam == "yan"
				if vid or (k < 5 and fx.t >= an[id][k]):
					var im := get_viewport().get_texture().get_image()
					im.resize(1280, 720, Image.INTERPOLATE_BILINEAR)
					im.save_jpg("%s/%s_%s_%03d.jpg" % [sh, id, kam, n if vid else k], 0.92)
					if fx.t >= an[id][mini(k, 4)]:
						k += 1
				n += 1
				await get_tree().process_frame
			print("AK %s %s kare=%d" % [id, kam, n])
			fx.queue_free()
			d.queue_free()
			await _w(0.4)
	print("AK bitti")
	get_tree().quit()
