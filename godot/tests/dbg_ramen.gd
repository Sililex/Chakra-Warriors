extends Node
## Ramenci: her dükkânın noktasından ramen ye; oyuncu kendi dükkânının taburesinde mi (uzaklık), bakışı tezgâha mı, kalkınca yürüyebiliyor mu + görüntü
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _cek(ad: String, p: Vector3, h: Vector3) -> void:
	var c := Camera3D.new()
	main.add_child(c)
	c.fov = 55.0
	c.look_at_from_position(p, h)
	c.make_current()
	await _w(0.35)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/ramen_%s.png" % ad)
	c.queue_free()

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	await _w(3.0)
	for k in 12:
		Hud.close_dialog()
		if Interiors.inst == null or Interiors.inst.inside == "":
			break
		await Interiors.inst.exit()
		await _w(1.5)
	print("RAMEN başlangıç içeride mi: '", Interiors.inst.inside if Interiors.inst else "", "'")
	Game.world.env.time_of_day = 0.42
	var pl = Game.player
	var n := 0
	for it in Interact.items:
		if String(it.get("kind", "")) != "ramen" or it.get("interior", false):
			continue
		n += 1
		var p: Vector3 = it["pos"]
		pl.global_position = p + Vector3.UP * 0.3
		pl.velocity = Vector3.ZERO
		await _w(2.0)
		print("RAMEN varış ", Vector2(pl.global_position.x - p.x, pl.global_position.z - p.z).length(), " tabureler ", (it["seats"] as Array).map(func(q): return "%.1f" % q.distance_to(p)))
		Progress.p()["ryo"] = 5000
		Progress._ramen(it)
		await _w(2.2)
		var g: Vector3 = pl.global_position
		var yk := 99.0
		for q in it["seats"]:
			yk = minf(yk, q.distance_to(g))
		print("RAMEN %d nokta %s uzaklık %.1f m, tabureye %.2f m, kalça %.2f, tezgâh %s" % [n, str(p.round()), Vector2(g.x - p.x, g.z - p.z).length(), yk, pl.model.position.y,
			str(pl.get_node("EatAnim").on_counter) if pl.get_node_or_null("EatAnim") else "yok"])
		var f := float(it["seat_face"])
		var on := -Vector3(sin(f), 0, cos(f))
		var ya := Vector3(on.z, 0, -on.x)
		if n <= 2:
			await _cek("%d_yan" % n, g - on * 1.6 + ya * 2.0 + Vector3.UP * 1.7, g + Vector3.UP * 0.9)
			await _cek("%d_arka" % n, g - on * 7.0 + ya * 2.5 + Vector3.UP * 2.6, g + Vector3.UP * 1.0)
		while pl.get_node_or_null("EatAnim"):
			await _w(0.3)
		await _w(0.6)
		Hud.close_dialog()
		await _w(0.5)
		Input.action_press("back")
		var b0: Vector3 = pl.global_position
		await _w(1.2)
		Input.action_release("back")
		print("RAMEN %d kalkınca yürüdü %.1f m" % [n, b0.distance_to(pl.global_position)])
		if n >= 3:
			break
	print("RAMEN BITTI ", n)
	get_tree().quit()
