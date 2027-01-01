extends Node
## Suna doğrudan planından kuruluyor mu: süre, donma, kapılar, işlev noktaları
var main: Node
var uzun := 0.0
var son := 0
var agir := 0


func _process(_d: float) -> void:
	var t := Time.get_ticks_msec()
	if son > 0:
		uzun = maxf(uzun, t - son)
		if t - son > 100:
			agir += 1
	son = t


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	while main.get("loading") != null:
		await _w(0.5)
	Hud.close_dialog()
	var pl = main.player
	for _i in 40:   # yeni oyun karakterin evinde başlar: önce dışarı çık
		if Interiors.inst.inside == "":
			break
		Hud.close_dialog()
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(0.5)
	print("CIKIS ic='%s'" % Interiors.inst.inside)
	var v: Dictionary = Game.village("suna")
	var c := Vector3(float(v["x"]), 0, -float(v["y"]))
	var VS = main.find_child("VillageStream", true, false)
	pl.global_position = Vector3(c.x, Game.terrain_height(c.x, c.z + 60.0) + 0.6, c.z + 60.0)
	pl.velocity = Vector3.ZERO
	var t0 := Time.get_ticks_msec()
	uzun = 0.0
	agir = 0
	while not (VS.built.has("suna") and VS.built["suna"]["done"]) and Time.get_ticks_msec() - t0 < 120000:
		await get_tree().process_frame
	print("SUNAK ic=%s" % Interiors.inst.inside)
	print("SUNAK kuruldu %d ms, en uzun kare %d ms, 100 ms ustu kare %d" % [Time.get_ticks_msec() - t0, uzun, agir])
	await _w(12.0)
	for it in Interact.items:
		var p: Vector3 = it["pos"]
		if Vector2(p.x - c.x, p.z - c.z).length() < 1150.0:
			print("SUNAK nokta %s/%s | %s | %d,%d zeminden %.1f" % [it.get("kind", ""), it.get("room", ""), it.get("label", ""), p.x - c.x, p.z - c.z, p.y - Game.terrain_height(p.x, p.z)])
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.fov = 65
	cam.current = true
	var i := 0
	for s in [[Vector3(6, 9, 120), Vector3(0, 14, -60)], [Vector3(90, 60, 190), Vector3(0, 8, 0)], [Vector3(14, 3, 215), Vector3(4, 4, 150)]]:
		cam.global_position = Vector3(c.x, Game.terrain_height(c.x, c.z), c.z) + s[0]
		cam.look_at(Vector3(c.x, Game.terrain_height(c.x, c.z), c.z) + s[1])
		await _w(4.0)
		print("SUNAK fps %d" % Engine.get_frames_per_second())
		get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/kopru/suna_%d.png" % i)
		i += 1
	get_tree().quit()
