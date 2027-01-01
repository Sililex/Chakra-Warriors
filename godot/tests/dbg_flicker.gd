extends Node
## Yaprak / çimen yanıp sönmesi: Konoha ağacına ve çimene sabit kamera, art arda 8 kare; pikselin parlaklığı kareler arası
## 0,3'ten fazla oynuyorsa "yanıp sönen". Kontur ekran efekti açık / kapalı ayrı sayılır.
var main: Node


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _flick(tag: String) -> void:
	var ims: Array = []
	for i in 8:
		await _w(0.2)
		var im := get_viewport().get_texture().get_image()
		im.resize(640, 345, Image.INTERPOLATE_BILINEAR)
		ims.append(im)
	var n := 0
	var mask := Image.create(640, 345, false, Image.FORMAT_RGB8)
	for y in 345:
		for x in 640:
			var lo := 9.0
			var hi := -9.0
			for im in ims:
				var l: float = (im as Image).get_pixel(x, y).get_luminance()
				lo = minf(lo, l)
				hi = maxf(hi, l)
			if hi - lo > 0.3:
				n += 1
				mask.set_pixel(x, y, Color(1, 0, 0))
			else:
				mask.set_pixel(x, y, (ims[0] as Image).get_pixel(x, y) * 0.5)
	mask.save_png("../_tmp/flick_%s.png" % tag)
	(ims[0] as Image).save_png("../_tmp/flick_%s_kare.png" % tag)
	print("FL %s yanıp sönen piksel %d (%.2f%%)" % [tag, n, 100.0 * n / (640.0 * 345.0)])


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	while main.get("loading") != null:
		await _w(0.5)
	await _w(3.0)
	await main.fast_travel("konoha")
	await _w(8.0)
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.45
	await _w(4.0)
	var tree: Node3D = null
	for n in get_tree().root.find_children("*", "Node3D", true, false):
		if String(n.get_meta("kb_nm", "")).begins_with("flora_broadleaf") and (n as Node3D).global_position.distance_to(Game.player.global_position) < 250.0:
			tree = n
			break
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.fov = 60
	cam.current = true
	var post = Game.world.env.post
	if is_instance_valid(post):
		post.get_parent().remove_child(post)
		cam.add_child(post)
		post.position = Vector3(0, 0, -0.5)
	Game.player.visible = false
	print("FL ağaç ", tree.name if tree else "yok", " oyuncu ", Game.player.global_position)
	if tree:
		var c := tree.global_position + Vector3(0, 6, 0)
		cam.global_position = c + Vector3(13, -3.5, 9)
		cam.look_at(c)
		await _w(2.0)
		post.visible = true
		await _flick("agac_kontur")
		post.visible = false
		await _flick("agac_konturyok")
	if tree:
		var sd: Vector3 = -Game.world.env.sun.global_transform.basis.z
		var g := tree.global_position + Vector3(sd.x, 0, sd.z).normalized() * 6.0
		g.y = Game.terrain_height(g.x, g.z)
		cam.global_position = g + Vector3(7, 5, 7)
		cam.look_at(g)
		post.visible = true
		await _w(1.5)
		await _flick("golge_kontur")
		post.visible = false
		await _flick("golge_konturyok")
	var p := Game.player.global_position
	if tree:
		p = tree.global_position + Vector3(10, 0, 6)
	p.y = Game.terrain_height(p.x, p.z)
	cam.global_position = p + Vector3(0, 1.3, 0)
	var q := p + Vector3(5, 0, 4)
	q.y = Game.terrain_height(q.x, q.z)
	cam.look_at(q)
	post.visible = true
	await _w(1.5)
	await _flick("cimen_kontur")
	post.visible = false
	await _flick("cimen_konturyok")
	get_tree().quit()
