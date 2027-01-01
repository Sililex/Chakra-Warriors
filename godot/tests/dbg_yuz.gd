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
	var me = F.inst()
	var L := {"gender": "m"}
	var yakin: String = F.add_person("Yakin Kisi", L, 1, "patrol", "konoha", pl.global_position, "x")
	var uzak: String = F.add_person("Uzak Kisi", L, 1, "patrol", "konoha", pl.global_position, "x")
	var takim: String = F.add_person("Takim Kisi", L, 0, "spar", "konoha", pl.global_position, "x")
	F.all()[takim]["squad_key"] = "m0"
	var v := Villager.new()
	v.set_meta("friend_id", yakin)
	main.add_child(v)
	v.global_position = pl.global_position + Vector3(0, 0, -3)
	for id in F.all().keys():
		if not id in [yakin, uzak, takim]: F.all().erase(id)
	await _w(0.3)
	print("KAN yaninda: yakin ", F.yaninda(yakin), " uzak ", F.yaninda(uzak))
	Combat.quiet = true
	pl.fight_until = 0.0
	F.all().erase(uzak); F.all().erase(takim)
	F.add_person("Uzak Kisi", L, 1, "patrol", "konoha", pl.global_position, "x")
	print("KAN anlatir ", me._yaninda_anlatir(yakin), " quiet ", Missions.quiet())
	var gor := {}
	var soz := {}
	for k in 3000:
		for id in F.all():
			var f: Dictionary = F.all()[id]
			if int(f["rank"]) != 1: gor[String(f["name"]) + " terfi"] = true
			for s in ["status"]:
				if String(f[s]) != "": gor[String(f["name"]) + " " + String(f[s])] = true
			if float(f.get("away", 0.0)) > 0.0: gor[String(f["name"]) + " gorev/yara"] = true
			if f.get("grief", false): gor[String(f["name"]) + " yas"] = true
			if v.bubble != null and String(v.bubble.text) != "": soz[String(v.bubble.text).left(40)] = true
			f["rank"] = 1; f["status"] = ""; f["rogue"] = false; f["away"] = 0.0; f["grief"] = false; f["olay_t"] = 0.0; f.erase("injury"); f["bond"] = 50
			f["family"] = [{"rel": "Karısı", "name": "Es", "alive": true}, {"rel": "Babası", "name": "Baba", "alive": true}]
			Aging.set_years(f, 30.0)
		Missions._bingo()["list"].clear()
		me._life_event()
		if k % 60 == 0: await get_tree().process_frame
	print("KAN olaylar ", gor.keys())
	print("KAN yuzune soylenen ", soz.keys())
	for vv in Game.world_info["villages"].slice(0, 5):
		var o0: Vector2 = Game.to_map(Vector3.ZERO)
		var bx: Vector2 = Game.to_map(Vector3(1, 0, 0)) - o0
		var bz: Vector2 = Game.to_map(Vector3(0, 0, 1)) - o0
		var d := Vector2(float(vv["x"]), float(vv["y"])) - o0
		var w := Vector3(d.dot(bx) / bx.length_squared(), 0, d.dot(bz) / bz.length_squared())
		print("KAN ", vv["id"], " ici ", LazyFx.g("KinDrama").koy_ici(w), " 2 km disi ", LazyFx.g("KinDrama").koy_ici(w + Vector3(2000, 0, 2000)))
	Game.profile["rank"] = 2
	for o in Progress.village_trainer_options("kumo"):
		if String(o["label"]).begins_with("Henüz"): o["cb"].call()
	await _w(1.0)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/kan/hoca2.png")
	get_tree().quit()
