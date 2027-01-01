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
	get_tree().create_timer(62.0).timeout.connect(func(): get_tree().quit())
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.45
	Game.profile["age"] = 24
	Game.profile["level"] = 200
	pl.max_hp = 9000.0
	pl.hp = 9000.0
	Lang.apply("en")
	var C = LazyFx.g("Capture")
	var Z = LazyFx.g("KageZincir")
	pl.respawn(LazyFx.g("VillageFall").flag_pos("konoha") + Vector3(0, 1, 25))
	await _w(3.0)
	Z.iz("kacirma", "konoha", "kumo")
	LazyFx.g("WorldRelations").change("konoha", "kumo", -200)
	Kage._raid_t = 0.0
	Kage._raid_tick(0.1)
	print("KAN yiginak ", Z.D()["yigin"], " baskin ", Kage.raid.size())
	Kage._raid_t = 0.0
	Kage._raid_tick(0.1)
	print("KAN ikinci bakis baskin ", Kage.raid.keys(), " kim ", Kage.raid.get("from", "-"))
	await _w(5.0)
	await _cek("baskin")
	var dus: Array = get_tree().get_nodes_in_group("fighters").filter(func(n): return n is Enemy and n.team == "enemy" and not n.is_dead())
	print("KAN akinci ", dus.size(), " can ", int(pl.hp))
	for z in 12:
		if Kage.raid.is_empty(): break
		for n in get_tree().get_nodes_in_group("fighters"):
			if n is Enemy and n.team == "enemy" and not n.is_dead():
				n.take_hit({"dmg": n.max_hp * 30.0, "attacker": pl, "dir": Vector3.FORWARD, "kind": "heavy", "true": true})
		pl.hp = 9000.0
		await _w(1.0)
	print("KAN baskin bitti ", Kage.raid.is_empty(), " duman hesap ", Z.hesap("konoha", "kumo").get("ne", "-"))
	Kage.raid = {}
	for how in ["parmaklik", "talk"]:
		Orgs.flags()["rogue"] = true
		Game.profile["level"] = 60
		C.begin("konoha")
		await _w(0.5)
		C._to_prison()
		await _w(3.0)
		print("KAN hucre ", Interiors.inst.inside, " sakli esya ", (Game.profile.get("confiscated", {}) as Dictionary).keys())
		if how == "parmaklik": await _cek("hucre")
		var n := 0
		while C.D().get("in", false) and n < 20 and not pl.is_dead():
			n += 1
			if how == "talk": C._guard_try("talk")
			else: C.escape_try()
			await _w(0.15)
		print("KAN ", how, " deneme ", n, " hala iceride ", C.D().get("in", false), " birikim ", C.D().get("zb_gardiyan", 0), " bitkinlik ", C.D().get("fails", 0), " soz ", Lang.t(Hud.last_dialog), " oldu ", pl.is_dead())
		Hud.close_dialog()
		await _w(2.0)
		print("KAN disarida ", Interiors.inst.inside == "", " yerden %.1f" % (pl.global_position.y - Game.ground_height(pl.global_position.x, pl.global_position.z)))
		if pl.is_dead(): break
	get_tree().quit()
