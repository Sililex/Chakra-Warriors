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
	Game.profile["rank"] = 2
	Game.profile["ryo"] = 50000
	Game.profile["clan"] = ""
	if not Game.profile.has("rep"): Game.profile["rep"] = {}
	Game.profile["rep"]["konoha"] = 50
	var CL = LazyFx.g("ClanLead")
	print("KAN klan kur '", CL.found("Testo", 2, 1), "' benim ", CL.mine(), " ", CL.own())
	var F = LazyFx.g("Friends")
	var ids := {}
	for x in [["Anne", 30, "", "anne"], ["Dost", 60, "", ""], ["Uchihali", 60, "uchiha", ""], ["Uzak", 10, "", ""]]:
		var id: String = F.add_person(String(x[0]) + " Kisi", {"gender": "f"}, 2, "patrol", "konoha", pl.global_position, "x")
		F.all()[id]["bond"] = x[1]
		F.all()[id]["clan"] = x[2]
		if x[3] != "": F.all()[id]["kin"] = x[3]
		ids[x[0]] = id
		print("KAN ", x[0], " neden '", CL.davet_neden(id), "'")
	print("KAN takim en fazla ", F.party_max(), " simdi ", F.party_ids(), " katil ", F.set_party(ids["Dost"], true), " uygun ", F.available(F.all()[ids["Dost"]]))
	var CFo = LazyFx.g("ClanFolk")
	print("KAN once sayi ", CFo.count("konoha", CL.OWN), " aidat ", CL.dues("konoha", CL.OWN), " guc ", CFo.power("konoha", CL.OWN))
	print("KAN ", CL.katil(ids["Anne"]), " | ", CL.katil(ids["Uzak"]), " | konusma ", CL.dost_secenek(ids["Dost"]).map(func(o): return o["label"]), CL.dost_secenek(ids["Uzak"]).map(func(o): return o["label"]))
	await _w(0.5)
	print("KAN sonra sayi ", CFo.count("konoha", CL.OWN), " aidat ", CL.dues("konoha", CL.OWN), " guc ", CFo.power("konoha", CL.OWN))
	await _w(5.0)
	Hud.visible = true
	main._toggle_panel(func(): Menus.ninja_menu(main, "clan"))
	await get_tree().create_timer(1.5, true).timeout
	for ad in ["once", "sonra"]:
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/kan/arma_%s.png" % ad)
		if ad == "once":
			for bt in get_tree().root.find_children("*", "Button", true, false):
				if bt.is_visible_in_tree() and "Invite to" in bt.text:
					bt.pressed.emit()
					break
			await get_tree().create_timer(0.6, true).timeout
			print("KAN dugmeyle uyeler ", CL.uyeler("konoha", CL.OWN).map(func(q): return F.all()[q]["name"]))
			var sag: Array = []
			for bt in get_tree().root.find_children("*", "Button", true, false):
				if bt.is_visible_in_tree() and bt.text in ["▶", "►", ">"]: sag.append(bt)
			print("KAN ok tusu ", sag.size())
			if not sag.is_empty(): 
				sag[1].pressed.emit()
				await get_tree().create_timer(0.8, true).timeout
				sag.clear()
				for bt in get_tree().root.find_children("*", "Button", true, false):
					if bt.is_visible_in_tree() and bt.text == "▶": sag.append(bt)
				sag[2].pressed.emit()
			await get_tree().create_timer(1.0, true).timeout
	print("KAN arma sonrasi ", CL.own())
	get_tree().quit()
