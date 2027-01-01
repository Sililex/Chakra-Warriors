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
	var DD = LazyFx.g("DostDugun")
	Combat.quiet = true
	pl.set_physics_process(true)
	pl.hp = 99999.0
	var id: String = F.add_person("Uzak Dost", {"gender": "m"}, 1, "patrol", "konoha", pl.global_position, "x")
	F.all()[id]["bond"] = 50
	Aging.set_years(F.all()[id], 24.0)
	var B: Array = Missions._bingo()["list"]
	B.clear()
	print("KAN kacak yokken ", T.basla(id))
	var vv: Dictionary = Game.village("konoha")
	var en: Dictionary = Missions._bb_new("C")
	en["hide"] = [float(vv["x"]) + 9000.0, float(vv["y"])]
	B.append(en)
	print("KAN kacak cok uzakta ", T.basla(id))
	for m in [1500.0, 2000.0, 2500.0, 3000.0]:
		for s2 in [-1.0, 1.0]:
			if T.liste().is_empty():
				en["hide"] = [float(vv["x"]) + m * s2, float(vv["y"])]
				T.basla(id)
	print("KAN kacak bolgede ", T.liste())
	# sensiz sonuclar
	var say := {"oldu": 0, "yarali": 0, "sag": 0}
	for i in 200:
		var k0: Dictionary = {"id": id, "kid": int(en["id"]), "pos": [0, 0], "t": 0, "haber": true}
		T._sensiz(k0)
		var f0: Dictionary = F.all()[id]
		say["oldu" if f0["status"] != "" else ("yarali" if f0.has("injury") else "sag")] += 1
		f0["status"] = ""; f0.erase("injury"); f0["away"] = 0.0; en.erase("kin_victim"); en["status"] = "alive"
	print("KAN sensiz 200 ", say, " Guc ", en["level"])
	# vazgecirme ihtimali
	F.all()[id]["bond"] = -100
	print("KAN ikna bag -100 ", DD.ikna_sansi(id), " gonul ", F.all()[id].get("love"))
	F.all()[id]["bond"] = 50
	for tur in 2:
		T.liste().clear()
		var mp: Vector2 = Game.to_map(pl.global_position + Vector3(25, 0, 0))
		var k := {"id": id, "kid": int(en["id"]), "pos": [mp.x, mp.y], "t": Time.get_unix_time_from_system() + 200.0, "haber": false}
		T.liste().append(k)
		await _w(1.5)
		print("KAN tur ", tur, " kus: ", Hud.last_dialog, " sahne ", not T.sahne.is_empty())
		Hud.close_dialog()
		if T.sahne.is_empty(): break
		var n = T.sahne["dost"]
		var b = T.sahne["kacak"]
		cam.global_position = n.global_position + Vector3(4, 3, 9)
		cam.look_at(n.global_position + Vector3.UP)
		cam.make_current()
		for sn in (6 if tur == 0 else 1):
			await _w(2.0)
			if not is_instance_valid(n) or n.is_dead(): break
			print("KAN sn ", (sn + 1) * 2, " dost ", int(n.hp), "/", int(n.max_hp), " kacak ", int(b.hp) if is_instance_valid(b) else -1)
		print("KAN dost can ", int(n.hp), "/", int(n.max_hp), " hedefi kacak ", n.target == b, " kacagin hedefi dost ", b.target == n)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/kan/tehlike_%d.png" % tur)
		if tur == 0:
			pass
			if not b.is_dead(): b.hp = 0.0; b.die({"src": pl})
			await _w(2.0)
			print("KAN kurtardin: bag ", F.all()[id]["bond"], " log ", F.all()[id]["log"][-1], " kayit ", T.liste().size(), " kacak ", en["status"])
			T.sahne["kurtuldu"] = 0.0
			await _w(1.5)
			print("KAN sahne kapandi ", T.sahne.is_empty(), " durum '", F.all()[id].get("status", ""), "'")
			en = Missions._bb_new("C")
			B.append(en)
		else:
			n.hp = 1.0
			for z in 20:
				await _w(0.5)
				if F.all()[id].get("status", "") != "": break
				if z == 10 and is_instance_valid(n) and not n.is_dead(): n.hp = 0.0; n.die({"src": b})
			print("KAN kurtaramadin: durum ", F.all()[id]["status"], " katil ", F.all()[id].get("killer_name"), " log ", F.all()[id]["log"][-1])
	F.all()[id]["status"] = ""
	Game.profile["rank"] = 2
	Game.profile["ryo"] = 50000
	Game.profile["clan"] = ""
	if not Game.profile.has("rep"): Game.profile["rep"] = {}
	Game.profile["rep"]["konoha"] = 50
	var CL = LazyFx.g("ClanLead")
	print("KAN klan kur '", CL.found("Testo", 2, 1), "' benim ", CL.mine(), " ", CL.own())
	Hud.visible = true
	main._toggle_panel(func(): Menus.ninja_menu(main, "clan"))
	await get_tree().create_timer(1.5, true).timeout
	for ad in ["once", "sonra"]:
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/kan/arma_%s.png" % ad)
		if ad == "once":
			var sag: Array = []
			for bt in get_tree().root.find_children("*", "Button", true, false):
				if bt.is_visible_in_tree() and bt.text in ["▶", "►", ">"]: sag.append(bt)
			print("KAN ok tusu ", sag.size())
			if not sag.is_empty(): sag[0].pressed.emit()
			await get_tree().create_timer(1.0, true).timeout
	print("KAN arma sonrasi ", CL.own())
	get_tree().quit()
