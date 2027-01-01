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
	Combat.quiet = true
	pl.hp = 99999.0
	var id: String = F.add_person("Yol Dostu", {"gender": "m"}, 1, "spar", "konoha", pl.global_position, "x")
	Game.profile["rank"] = maxi(1, int(Game.profile.get("rank", 0)))
	F.all()[id]["party"] = true
	F.all()[id]["bond"] = 70
	var KD = LazyFx.g("KinDrama")
	for r in 4:
		var e0: Dictionary = KD.katil({"rank": r, "name": "x"})
		print("KAN kurban rutbe ", r, " katil ", e0["rank"], " Guc ", e0["level"])
	await _w(4.0)
	var nd = null
	for m in me.members:
		if String(m["id"]) == id: nd = m["node"]
	print("KAN dost yaninda ", is_instance_valid(nd))
	if is_instance_valid(nd):
		print("KAN koyde saldiri ", KD.saldiri(id, nd))
		pl.respawn(pl.global_position + Vector3(900, 2, 0))
		await _w(3.0)
		for m in me.members:
			if String(m["id"]) == id: nd = m["node"]
		print("KAN koy disi ", not LazyFx.g("GeninSquad").in_village(pl.global_position), " quiet ", Missions.quiet())
		Missions._bingo()["list"].clear()
		print("KAN sebepsiz saldiri ", KD.saldiri(id, nd))
		var mm: Vector2 = Game.to_map(nd.global_position)
		for dn in [[500, "kiri"], [2000, "konoha"], [2000, "kiri"], [6000, "konoha"]]:
			Missions._bingo()["list"].clear()
			var en: Dictionary = Missions._bb_new("C")
			en["hide"] = [mm.x + dn[0], mm.y]; en["village"] = dn[1]
			Missions._bingo()["list"].append(en)
			var sbb: Array = KD.sebepli(F.all()[id], nd.global_position)
			print("KAN ", dn, " sebep ", sbb[1] if not sbb.is_empty() else "yok")
		Missions._bingo()["list"][0]["hide"] = [mm.x + 400, mm.y]
		var ok = KD.saldiri(id, nd)
		print("KAN disarida saldiri ", ok)
		if ok:
			var b = Missions._bb_spawned.values()[-1][0]
			for k in 8:
				await _w(1.5)
				if not is_instance_valid(b) or not is_instance_valid(nd): break
				print("KAN t ", k, " kacak-dost %.1f m" % b.global_position.distance_to(nd.global_position), " hedef dost ", b.target == nd, " dost can ", int(nd.hp), " durum ", F.all()[id].get("status"))
	get_tree().quit()
