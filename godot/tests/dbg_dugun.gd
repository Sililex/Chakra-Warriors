extends Node
## Kan sistemi çekimi (test bahçesi): darbe, kesik, duvar, göl
var main: Node
const D := "../_tmp/kan/"
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(D + ad + ".png")
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	get_tree().create_timer(250.0).timeout.connect(func(): get_tree().quit())
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var at: Vector3 = Game.TEST_BAHCE
	at.y = Game.ground_height(at.x, at.z) + 0.1
	pl.respawn(at)
	await _w(2.0)
	Hud.close_dialog()
	Hud.visible = false
	pl.set_physics_process(false)
	pl.global_position = at
	pl.rotation.y = 0.0
	Game.profile["age"] = 24
	pl.rebuild_model()
	var cam := Camera3D.new()
	cam.fov = 42.0
	main.add_child(cam)
	cam.make_current()
	var Y = LazyFx.g("Yara")
	var b0: Vector3 = at
	var F = LazyFx.g("Friends")
	var DD = LazyFx.g("DostDugun")
	Combat.quiet = true
	pl.set_physics_process(true)
	Engine.time_scale = 6.0
	Game.profile["ryo"] = 5000
	var ids: Array = []
	for i in 4:
		var id: String = F.add_person("Dost %d" % i, {"gender": "f" if i % 2 else "m"}, 1, "patrol", "konoha", pl.global_position, "x")
		Aging.set_years(F.all()[id], 26.0)
		F.all()[id]["bond"] = 60
		ids.append(id)
	if OS.get_environment("TUR") == "1":   # ikinci kişi kolay ikna olan biri olsun
		for z in 60:
			if LazyFx.g("Zincir").inat(ids[1], "dugun") < 0.3: break
			ids[1] = F.add_person("Gelin %d" % z, {"gender": "f"}, 1, "patrol", "konoha", pl.global_position, "x")
			Aging.set_years(F.all()[ids[1]], 26.0)
			F.all()[ids[1]]["bond"] = 60
	print("KAN nisan ", DD.nisan(ids[0], ids[1]), " ikinci kez ", DD.nisan(ids[0]))
	await _w(1.2)
	print("KAN davet ", Hud.last_dialog, " | ", Hud.last_options.map(func(o): return o["label"]))
	if not Hud.last_options.is_empty(): Hud.last_options[0]["cb"].call()
	for tur in [int(OS.get_environment("TUR"))]:
		var k: Dictionary = DD.kaydi(ids[0])
		if k.is_empty():
			F.all()[ids[0]]["family"] = []; F.all()[ids[1]]["family"] = []
			DD.nisan(ids[0], ids[1]); k = DD.kaydi(ids[0]); k["cevap"] = "gelecek"
		var mp: Vector2 = Game.to_map(at + Vector3(0, 0, -14))
		k["pos"] = [mp.x, mp.y]
		k["seen"] = true
		k["t"] = Time.get_unix_time_from_system() + 2.0
		F.all()[ids[0]]["bond"] = 60 if tur == 0 else 100
		F.all()[ids[0]]["love"] = 0 if tur == 0 else 100
		F.all()[ids[1]]["bond"] = F.all()[ids[0]]["bond"]
		F.all()[ids[1]]["love"] = F.all()[ids[0]]["love"]
		print("KAN ikna ", DD.ikna_sansi(ids[0]), " ", DD.ikna_sansi(ids[1]), " inat ", LazyFx.g("Zincir").inat(ids[0], "dugun"), " ", LazyFx.g("Zincir").inat(ids[1], "dugun"))
		DD.adim()
		var s = Wedding.cur
		print("KAN sahne ", is_instance_valid(s))
		if not is_instance_valid(s): break
		pl.respawn(s.P(2.0, 3.0, 0.2))
		cam.global_position = s.P(0.6, 11.5, 3.4)
		cam.look_at(s.P(0, -4.0, 1.0))
		cam.make_current()
		var gecen := 0.0
		var son := ""
		var n := 0
		while is_instance_valid(s) and not s.done and gecen < 75.0:
			Engine.time_scale = 4.0
			await _w(0.25)
			gecen += 0.25
			if int(gecen * 4) % 20 == 0: pass
			if Hud.dialog_open() and Hud.last_dialog != son:
				son = Hud.last_dialog
				print("KAN t %.1f soru: " % gecen, son)
				Hud.visible = true
				await _w(0.5)
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/kan/dugun_%d_%d.png" % [tur, n])
				n += 1
				var sec := 1 if "tiraz" in son else 0
				Hud.last_options[sec]["cb"].call()
		await RenderingServer.frame_post_draw
		print("KAN nisan kisiler ", F.all()[ids[1]].get("status"))
		get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/kan/dugun_%d_son.png" % tur)
		print("KAN tur ", tur, " bitti t %.1f" % gecen, " bag ", F.all()[ids[0]]["bond"], "/", F.all()[ids[1]]["bond"], " aile ", F.all()[ids[0]].get("family", []).size(), " kayit ", DD.nisanli(ids[0]), " log ", F.all()[ids[1]]["log"].slice(-3))
		if is_instance_valid(s): s.queue_free()
		await _w(0.5)
	get_tree().quit()
