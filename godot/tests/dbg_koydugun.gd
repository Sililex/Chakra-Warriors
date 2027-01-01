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
	get_tree().create_timer(260.0).timeout.connect(func(): get_tree().quit())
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
	Engine.time_scale = 4.0
	Game.profile["ryo"] = 5000
	var ids: Array = []
	for i in 4:
		var id: String = F.add_person("Dost %d" % i, {"gender": "f" if i % 2 else "m"}, 1, "patrol", "konoha", pl.global_position, "x")
		Aging.set_years(F.all()[id], 26.0)
		F.all()[id]["bond"] = 60
		ids.append(id)
	print("KAN nisan ", DD.nisan(ids[0], ids[1]), " ikinci kez ", DD.nisan(ids[0]))
	await _w(1.2)
	print("KAN davet ", Hud.last_dialog, " | ", Hud.last_options.map(func(o): return o["label"]))
	if not Hud.last_options.is_empty(): Hud.last_options[0]["cb"].call()
	var k: Dictionary = DD.kaydi(ids[0])
	var p0: Vector3 = DD.yeri(k)
	pl.respawn(p0 + Vector3(30, 1, 30))
	for z in 40:
		await _w(1.0)
		if Interiors.inst.inside == "" and not (Game.world.has_method("yukleniyor") and Game.world.yukleniyor()): 
			if z > 24: break
	k["t"] = Time.get_unix_time_from_system() + 6.0
	DD.adim()
	var s = Wedding.cur
	print("KAN ilk yer ", p0, " secilen ", DD.yeri(k), " duz ", Wedding.is_flat(DD.yeri(k)), " sahne ", is_instance_valid(s))
	if is_instance_valid(s):
		pl.respawn(s.P(2.0, 3.0, 0.2))
		var n := 0
		for z in 14:
			await _w(3.0)
			if Hud.dialog_open(): Hud.close_dialog()
			cam.global_position = s.P(0.6, 13.5, 4.4) if n % 2 == 0 else s.P(9.0, 2.0, 7.0)
			cam.look_at(s.P(0, -4.0, 1.0))
			cam.make_current()
			await RenderingServer.frame_post_draw
			if z in [3, 8]:
				get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/kan/koydugun_%d.png" % n)
				n += 1
			if z == 8: pl.fight_until = Game.now() + 5.0
			if s.done: break
		print("KAN dovus sonrasi: bitti ", s.done, " hala nisanli ", DD.nisanli(ids[0]), " ertelendi sn ", int(float(k["t"]) - Time.get_unix_time_from_system()))
	# reddedilen / kabul edilen vazgecirme
	F.all()[ids[1]]["bond"] = -100
	var o: Array = DD.konusma(ids[1])
	o[1]["cb"].call()
	print("KAN vazgecirme (bag -100): ", Hud.last_dialog, " nisanli ", DD.nisanli(ids[1]), " secenek ", DD.konusma(ids[1]).size())
	get_tree().quit()
