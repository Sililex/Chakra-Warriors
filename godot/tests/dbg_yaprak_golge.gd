extends Node
## Yaprak kamerada açılınca gölgesi yerinde kalıyor mu: ormanda oyuncu + oyun kamerası, 4 yön -> _tmp/kenar/golge_<n>.jpg
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.85, 0.4, 0.1), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	Hud.visible = false
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	var k := 0
	for q in [Vector2(400, 860), Vector2(620, 300), Vector2(-700, -420)]:
		pl.global_position = Vector3(q.x, Game.terrain_height(q.x, q.y) + 1.0, q.y)
		await _w(9.0)
		Hud.close_dialog()
		for a in [0.0, 120.0]:
			pl.yaw = a
			pl.pitch = -50.0
			await _w(0.8)
			get_viewport().get_texture().get_image().save_jpg("res://../_tmp/kenar/golge_%d.jpg" % k, 0.92)
			k += 1
	print("GOLGE BITTI ", k)
	get_tree().quit()
