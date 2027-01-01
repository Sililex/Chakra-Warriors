extends Node
## Kule salonu: görüntüler + yürüyerek merdivenden balkona ve kursüye çıkma
var main: Node


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	while main.get("loading") != null:
		await _w(0.5)
	Hud.close_dialog()
	Hud.close_dialog()
	for _i in 40:   # yeni oyun karakterin evinde başlar: önce dışarı çık
		if Interiors.inst.inside == "":
			break
		Hud.close_dialog()
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(0.5)
	print("CIKIS ic='%s'" % Interiors.inst.inside)
	var pl = main.player
	var f: Vector3 = pl.global_position
	while Interiors.inst.busy:   # evden çıkış kararması bitmeden giriş yok sayılır
		await _w(0.3)
	Interiors.inst.enter({"pos": f, "out": f, "room": "chunin_hall", "kind": "enter"})
	await _w(0.5)
	while Interiors.inst.busy:
		await _w(0.3)
	print("SALON ic=%s" % Interiors.inst.inside)
	await _w(5.0)
	Hud.close_dialog()
	var o: Vector3 = Interiors.inst.origin
	print("SALON giris yerel=%s" % [pl.global_position - o])
	for y in [["merdiven", Vector3(-20.5, 0.1, -0.7), 5.0], ["kursu", Vector3(4, 0.1, -36), 2.5]]:
		pl.global_position = o + y[1]
		pl.velocity = Vector3.ZERO
		pl.set("yaw", 0.0)
		pl.set("cam_yaw", 0.0)
		await _w(0.6)
		Input.action_press("forward")
		await _w(y[2])
		Input.action_release("forward")
		await _w(0.4)
		print("SALON %s sonu yerel=%s" % [y[0], pl.global_position - o])
	pl.global_position = o + Vector3(0, 0.1, -20)
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.fov = 62
	cam.current = true
	var i := 0
	for s in [[Vector3(-19, 12.5, -20), Vector3(3, 2, -46)], [Vector3(0, 2.2, -14), Vector3(0, 6, -50)], [Vector3(8, 5, -44), Vector3(-6, 4, -4)], [Vector3(3, 5, -36), Vector3(0, 7, -49)]]:
		cam.global_position = o + s[0]
		cam.look_at(o + s[1])
		await _w(1.2)
		print("SALON fps %d" % Engine.get_frames_per_second())
		get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/kopru/salon_%d.png" % i)
		i += 1
	get_tree().quit()
