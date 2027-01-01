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
	get_tree().create_timer(95.0).timeout.connect(func(): get_tree().quit())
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
	var T = LazyFx.g("Tehlike")
	var YS = LazyFx.g("Yas")
	var YO = LazyFx.g("YasamOlay")
	Combat.quiet = true
	Game.profile["rank"] = 2
	var id := {}
	for nm in ["Olen", "Es", "Yabanci"]:
		id[nm] = F.add_person(nm + " Kisi", {"gender": "f" if nm == "Es" else "m"}, 1, "patrol", "konoha", pl.global_position, "x")
		Aging.set_years(F.all()[id[nm]], 26.0)
		F.all()[id[nm]]["bond"] = 60
	F._wed(id["Olen"], id["Es"])
	YS._t = 0.0; YS.adim()
	var en: Dictionary = Missions._bb_new("C")
	Missions._bingo()["list"].append(en)
	LazyFx.g("KinDrama").slain_far(id["Olen"], "Bir görevde öldü", en)
	YS._t = 0.0; YS.adim()
	var es: Dictionary = F.all()[id["Es"]]
	print("KAN es yas ", es.get("yas"), " yabanci yas ", F.all()[id["Yabanci"]].get("yas"), " soz: ", es["news"])
	print("KAN hemen ister ", YS.ister(es))
	es["yas"]["t"] -= 300.0
	print("KAN 5 dk sonra ister ", YS.ister(es), " yeniden evlenir mi sarti ", es.get("grief"))
	var gor := {}
	for z in 400:
		var o: Dictionary = YO.sec(YO.dost(), YO.dost_kosul(id["Es"]))
		if not o.is_empty(): gor[o["ad"]] = int(gor.get(o["ad"], 0)) + 1
	print("KAN olay dagilimi ", gor)
	Hud.close_dialog()
	await _w(0.4)
	for z in 20:
		if Hud.dialog_open():
			if Hud.last_options.size() == 2: Hud.last_options[1]["cb"].call()
			Hud.close_dialog()
		await _w(0.25)
	pl.fight_until = 0.0
	YS.intikam(id["Es"])
	print("KAN soru: ", Hud.last_dialog, " ", Hud.last_options.map(func(o): return o["label"]))
	Hud.visible = true
	print("KAN cevapsiz soruldu ", es["yas"].get("soruldu"))
	Hud.last_options[0]["cb"].call()
	print("KAN birlikte: takimda ", es.get("party"), " izlenen ", en["tracked"])
	F.set_party(id["Es"], false)
	get_tree().quit()
