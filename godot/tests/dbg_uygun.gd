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
	for k in 20:
		if WorldPeople.data().get("init", false): break
		await _w(0.5)
	var l: Array = WorldPeople.all().values().filter(func(q): return String(q["village"]) == "konoha" and WorldPeople.uygun(q) and int(q["rank"]) >= 1)
	var ad := ["hapiste", "hastanede", "gorevde", "yaninda"]
	l = l.slice(0, 4)
	l[0]["jailed"] = {"at": "konoha", "t0": Time.get_unix_time_from_system(), "tries": 0}
	l[1]["hurt_t"] = Aging.clock() + 99999.0
	l[2]["run"] = "rX"
	var v := Villager.new()
	v.set_meta("world_person", String(l[3]["id"]))
	main.add_child(v)
	v.global_position = pl.global_position + Vector3(0, 0, -3)
	await _w(1.2)
	for k in 4: print("KAN ", ad[k], " uygun ", WorldPeople.uygun(l[k]))
	var R = load("res://scripts/core/world_relations.gd")
	var sec := 0
	for k in 300:
		for q in R._people("konoha", 0) + WorldPeople.team_people("konoha", true, {}, true):
			if q in l: sec += 1
	print("KAN 300 secimde uygunsuz kisi ", sec, " / uygun havuz ", R._people("konoha", 0).size())
	var t0 := Time.get_ticks_usec()
	R._people("konoha", 0)
	print("KAN secim suresi us ", Time.get_ticks_usec() - t0)
	get_tree().quit()
