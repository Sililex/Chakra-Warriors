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
	pl.set_physics_process(true)
	await _w(3.0)
	var CP = LazyFx.g("ClanPolitics")
	var AMB = WorldAmbition
	print("KAN bas yasayan ", WorldPeople.all().values().filter(func(p): return WorldPeople.alive(p)).size())
	var t0 := Time.get_ticks_msec()
	var kageler := {}
	for v in Kage.GREAT: kageler[v] = Kage.kage_name(v)
	for i in 45:
		for m in 4:
			Game.profile["clock"] = Aging.clock() + 105.0
			AMB.ensure()
			for p in AMB.people():
				if Aging.clock() - float(p["amb"].get("adim_t", -1e9)) >= Aging.YEAR * 0.1:
					p["amb"]["adim_t"] = Aging.clock()
					AMB.step(p)
			AMB.kage_step()
		for v in ["konoha", "kiri", "suna"]:
			for c in CP.clans_of(v): CP._clan_tick(v, c)
		LazyFx.g("WorldRelations").turn()
		LazyFx.g("KageZincir").tur()
		for v in Kage.GREAT:
			if Kage.kage_name(v) != kageler[v]:
				print("KAN tur ", i, " savas ", LazyFx.g("WorldRelations").D()["war"].keys(), " ", kageler[v], " -> ", Kage.kage_name(v), " : ", Kage.reign(v).get("why"))
				kageler[v] = Kage.kage_name(v)
		if Time.get_ticks_msec() - t0 > 30000:
			print("KAN sure doldu tur ", i)
			break
		_wp()
		LazyFx.g("WorldKin").world_tick(105.0)
		if i % 3 == 0:
			WorldAkatsuki.world_tick()
			LazyFx.g("Capture").npc_tick()
			LazyFx.g("WorldAssault").world_tick()
		Game.profile["clock"] = Aging.clock() + 0.0
		var tb = _tb()
		if tb != null:
			tb._host_events()
			tb._host_train()
		LazyFx.g("Tokumu").nabiz()
		for v in Kage.GREAT:
			for c in CP.clans_of(v):
				LazyFx.g("ClanLead").npc_order(v, c)
		await get_tree().process_frame
	print("KAN guce takanlar ", AMB.people().map(func(p): return "%s g%d goz%s canavar:%s" % [p["name"], int(p["level"]), p.get("eye", []), AMB.beast_of(p)]))
	for p in AMB.people().slice(0, 4): print("KAN defter ", p["name"], ": ", (p.get("log", p.get("events", [])) as Array).slice(0, 5))
	for v in ["konoha", "kiri", "suna"]:
		print("KAN klan ", v, " ", CP.clans_of(v).map(func(c): return "%s %d%s d%d" % [c, int(CP.rec(v, c)["rel"]), " PLAN" if int(CP.rec(v, c)["plot"]) > 0 else "", LazyFx.g("ClanIssues").issues(v, c).size()]))
	print("KAN son yasayan ", WorldPeople.all().values().filter(func(p): return WorldPeople.alive(p)).size(), " savas ", LazyFx.g("WorldRelations").D()["war"].keys())
	print("KAN haber ", LazyFx.g("WorldNews").get("D") if false else "", " jin ", (_tb().beasts() as Dictionary).keys().map(func(k): return "%s:%s/%s" % [k, _tb().beasts()[k].get("state",""), _tb().beasts()[k].get("host",{}).get("village","")]))
	print("KAN evli ", WorldPeople.all().values().filter(func(p): return String(p.get("spouse","")) != "").size(), " kacak ", WorldPeople.all().values().filter(func(p): return WorldPeople.alive(p) and WorldPeople.is_rogue(p)).size(), " hapis ", WorldPeople.all().values().filter(func(p): return p.has("jailed")).size(), " org ", LazyFx.g("Tokumu").D()["orgs"].size(), " birikim ", Game.profile.get("zincir", {}))
	await _w(0.5)
	get_tree().quit()

func _ileri(sn: float) -> void:
	Game.profile["clock"] = Aging.clock() + sn


var _wpn
func _wp() -> void:
	if _wpn == null:
		_wpn = _bul(get_tree().root, "world_people.gd")
		print("KAN wp ", _wpn)
	if _wpn != null:
		_wpn.world_tick()

var _tbn
func _tb():
	if _tbn == null:
		_tbn = _bul(get_tree().root, "tailed_beasts.gd")
		print("KAN tb ", _tbn)
	return _tbn

func _bul(n: Node, f: String) -> Node:
	var sc = n.get_script()
	if sc != null and String(sc.resource_path).ends_with(f):
		return n
	for c in n.get_children():
		var r = _bul(c, f)
		if r != null:
			return r
	return null
