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
	var M = LazyFx.g("Mastery")
	# 1) Dokugiri: siradaki ustalikta muhur zari
	if not Game.profile.has("mastery"): Game.profile["mastery"] = {}
	var mm: Dictionary = Game.profile["mastery"]
	var j: Dictionary = Data.jutsu["dokugiri"]
	for v in [1.0, 2.0, 3.0, 5.0, 8.0]:
		mm["iryo"] = v; mm["ninjutsu"] = v
		var kiyas: Dictionary = j.duplicate(); kiyas["id"] = "baska"
		print("KAN dokugiri ustalik ", v, " -> [", M.cast_check(Game.profile, j), "]  baska teknik [", M.cast_check(Game.profile, kiyas), "]")
	# 2) kukla: manken yakin, idman rakibi uzak
	var dm := TrainingDummy.new(); main.add_child(dm); dm.global_position = at + Vector3(3, 0, -3)
	var a: Dictionary = Enemy.archetype("genin_rival", 0); a["respawn"] = false; a["xp"] = 0
	var e := Enemy.new(); e.setup(a); e.set_meta("spar", true); e.set_meta("spare", true); e.set_meta("faction", "duel")
	main.add_child(e); e.global_position = at + Vector3(0, 0, -12); e.home = e.global_position; e.target = pl
	e.set_meta("eyes", {"kind": 1, "lvl": 3}); e.add_to_group("dojutsu_bearers")
	await _w(0.3)
	var k: Array = ClanConstruct.spawn(pl, "puppet", 1, {"tier": 2, "dmg_k": 1.0})
	await _w(1.5)
	var h = k[0].tgt if is_instance_valid(k[0]) else null
	print("KAN kukla hedefi: ", "rakip" if h == e else ("manken" if h == dm else str(h)), "  dusman mi ", Combat.hostile(k[0], e))
	# 3) tek agir darbe
	for q in 60:
		e.take_hit({"dmg": e.max_hp, "attacker": pl, "dir": Vector3.FORWARD, "kind": "heavy", "knock": 0.0})
		if q % 10 == 9: await _w(0.1)
	print("KAN idman rakibi agir darbe sonrasi olu ", e.is_dead(), " can %.0f/%.0f" % [e.hp, e.max_hp])
	# 4) pes eden rakipte goz secenegi
	e.dead = true
	pl.global_position = e.global_position + Vector3(1.5, 0, 0)
	await _w(0.6)
	var EY = null
	for c in pl.find_children("*", "", true, false):
		if "steal_target" in c: EY = c
	if EY == null:
		for pr2 in pl.get_property_list():
			var v2 = pl.get(pr2["name"])
			if v2 is Object and is_instance_valid(v2) and "steal_target" in v2: EY = v2
	print("KAN goz nesnesi ", EY != null, " dostca rakipten goz secenegi ", EY != null and EY.steal_target != null)
	for q in ["spar", "faction"]: e.remove_meta(q)
	await _w(0.6)
	print("KAN ayni ceset gercek dusman olsa goz secenegi ", EY != null and EY.steal_target != null)
	get_tree().quit()
