extends Node
## Oyuncu evi (KOY): aile sofrası evin kendi masasında mı; görüntü
var main: Node

func _ready() -> void:
	var koy := OS.get_environment("KOY")
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": koy, "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await get_tree().create_timer(4.0).timeout
	while main.loading != null:
		await get_tree().create_timer(0.5).timeout
	await get_tree().create_timer(6.0).timeout
	Hud.close_dialog()
	var I = Interiors.inst
	var h = HomeLife.cur
	print("SO %s oda %s W %.2f D %.2f sofra %s kisi %d" % [koy, I.inside, h.W, h.D, h._table(), h.folk.size()])
	for n in h.folk + ([h.sp] if is_instance_valid(h.sp) else []):
		var q: Vector3 = n.global_position - I.origin
		print("SO   %s x %.2f d %.2f" % [n.name, q.x, -q.z])
	h._lay_table()
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.fov = 70.0
	cam.global_position = I.L(-2.6, 2.5, 1.6)
	cam.look_at(I.L(0.2, 0.3, 4.6))
	cam.make_current()
	await get_tree().create_timer(1.0).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://../_tmp/liste30/ev_%s.png" % koy)
	print("SO bitti")
	get_tree().quit()
