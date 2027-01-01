extends Node
## Köy şenliği / müsabakası oyun içi denemesi. V=köyler  IS=foto,dans,nisan,yemek,odul,fisek,mac
var main: Node
var E

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _foto(ad: String) -> void:
	for i in 2: await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1600, 900)
	im.save_jpg("res://../_tmp/senlik/o_%s.jpg" % ad, 0.88)
	print("SEN foto ", ad)

func _cam(p: Vector3, b: Vector3, fov := 55.0) -> Camera3D:
	var c := Camera3D.new()
	add_child(c)
	c.fov = fov
	c.global_position = p
	c.look_at(b)
	c.current = true
	return c

func _fps(sn: float) -> float:
	var n := 0
	var t0 := Time.get_ticks_usec()
	while Time.get_ticks_usec() - t0 < sn * 1e6:
		await get_tree().process_frame
		n += 1
	return n / ((Time.get_ticks_usec() - t0) / 1e6)

func _isle(is_: String, hazir := 1.0) -> void:
	for it in E.noktalar:
		if String(it.get("is", "")) == is_:
			main.player.global_position = it["pos"] + Vector3.UP * 0.1
			await _w(hazir)
			var yakin: Dictionary = Interact.nearest(main.player.global_position)
			print("SEN nokta ", is_, " en yakin ", yakin.get("label", "?"))
			E.isle(it)
			return
	print("SEN nokta YOK ", is_, " ", E.noktalar.size())

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var IS := OS.get_environment("IS").split(",", false)
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "suiton", "village": OS.get_environment("EV") if OS.has_environment("EV") else "konoha", "hair_style": "kısa", "rank": 1}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null:
		await _w(0.3)
	await _w(6.0)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	Game.profile["active_mission"] = {}
	Game.profile["ryo"] = 2000
	Game.profile["rank"] = 2
	Game.profile["level"] = 45
	var pl = main.player
	LazyFx.g("MissionWork").test_auto = true
	E = LazyFx.g("KoyEtkinlik").I()
	var KE = LazyFx.g("KoyEtkinlik")
	for vid in OS.get_environment("V").split(",", false):
		var y: Array = KE.yer(vid)
		var mac := "mac" in IS
		KE.kayit()["gun"] = int(KE.TAKVIM[vid][0]) + 20 + (5 if mac else 0)
		Game.world.env.time_of_day = 0.42 if mac else (float(OS.get_environment("SAAT")) if OS.has_environment("SAAT") else 0.70)
		KE.kayit()["tod"] = Game.world.env.time_of_day
		var c := Vector3(y[0], y[1], y[2])
		if vid != "konoha":
			pl.respawn(c + Vector3(60, 4, 0))
			var rec: Dictionary = Game.world.find_child("VillageStream", true, false).request(vid)
			var t0 := Time.get_ticks_msec()
			while not bool(rec.get("done", false)) and Time.get_ticks_msec() - t0 < 60000:
				await _w(0.5)
		var d: Vector3 = Vector3(sin(float(y[3])), 0, cos(float(y[3])))
		pl.respawn(c + d * 34.0 + Vector3.UP * 2.0)
		var t1 := 0.0
		while E.kisiler.is_empty() and t1 < 20.0:
			await _w(0.25)
			t1 += 0.25
		print("SEN ", vid, " yer ", E.c, " olay ", KE.olay(vid), " tur ", E.tur, " kisi ", E.kisiler.size(), " ", E.kisiler.map(func(n): return n.get_meta("world_person", "-")), " nokta ", E.noktalar.map(func(n): return n["label"]))
		await _w(5.0)
		pl.global_position = c + d * 12.0 + Vector3.UP * 0.2
		pl.facing = atan2(d.x, d.z)
		await _w(1.5)
		print("SEN FPS oyuncu ", snappedf(await _fps(4.0), 0.1))
		await _foto("%s_oyuncu" % vid)
		if "genel" in IS:
			var ya := d.cross(Vector3.UP)
			var cg := _cam(c + d * 19 + ya * 9 + Vector3.UP * 7.5, c + Vector3.UP * 2.0)
			await _w(1.0)
			await _foto("%s_genel" % vid)
			Game.world.env.time_of_day = 0.8
			cg.global_position = c + d * 8.4 + ya * 1.6 + Vector3.UP * 1.7
			cg.look_at(c + Vector3.UP * 1.9)
			await _w(2.0)
			await _foto("%s_gece" % vid)
			cg.queue_free()
			pl.cam.current = true
			await _w(0.5)
			E._sok()
		if "foto" in IS:
			var yan := d.cross(Vector3.UP)
			var cm := _cam(c + d * 19 + yan * 9 + Vector3.UP * 7.5, c + Vector3.UP * 2.0)
			await _w(1.0)
			await _foto("%s_genel" % vid)
			cm.global_position = c + d * 8.4 + yan * 1.6 + Vector3.UP * 1.7
			cm.look_at(c + Vector3.UP * 1.9)
			await _w(0.6)
			await _foto("%s_halka1" % vid)
			await _w(0.9)
			await _foto("%s_halka2" % vid)
			cm.global_position = c + yan * 2.9 + d * 0.5 + Vector3.UP * 3.9
			cm.look_at(c - d * 0.3 + Vector3.UP * 3.35)
			cm.fov = 50
			await _w(0.4)
			await _foto("%s_davul1" % vid)
			for z in 4:
				await _w(0.17)
				await _foto("%s_davul%d" % [vid, z + 2])
			cm.fov = 55
			for i in [1, 3, 6]:
				var f: Transform3D = E._y[i]
				var on := -1.0 if i == 3 else 1.0
				cm.global_position = f * Vector3(1.6, 2.2, 5.2 * absf(on))
				cm.look_at(f * Vector3(0, 1.2, 0))
				await _w(0.5)
				await _foto("%s_tz%d" % [vid, i])
			cm.queue_free()
			pl.cam.current = true
		if "dans" in IS:
			await _isle("dans")
			await _w(7.0)
			await _foto("%s_dans1" % vid)
			await _w(6.0)
			await _foto("%s_dans2" % vid)
			while E.mesgul: await _w(0.3)
			await _w(0.6)
			await _foto("%s_dans3" % vid)
			print("SEN dans bitti jeton ", KE.kayit()["jeton"], " kilit ", pl.input_locked, " halka ", E.dansci.size())
		if "nisan" in IS:
			await _isle("nisan")
			await _w(5.0)
			await _foto("%s_nisan1" % vid)
			await _w(5.0)
			await _foto("%s_nisan2" % vid)
			while E.mesgul: await _w(0.3)
			print("SEN nisan bitti jeton ", KE.kayit()["jeton"])
		if "yemek" in IS:
			await _isle("yemek")
			await _w(12.0)
			await _foto("%s_yemek1" % vid)
			await _w(14.0)
			await _foto("%s_yemek2" % vid)
			while E.mesgul: await _w(0.3)
			print("SEN yemek bitti jeton ", KE.kayit()["jeton"], " poz ", E.st.size())
			await _w(0.5)
			await _foto("%s_yemek3" % vid)
		if "odul" in IS:
			KE.kayit()["jeton"] = 30
			await _isle("odul")
			await _w(1.0)
			await _foto("%s_odul" % vid)
			E._al("yuz_014", 8)
			print("SEN odul jeton ", KE.kayit()["jeton"], " canta ", Game.profile["gear"].size())
			Hud.close_dialog()
			await _w(1.5)
		if "fps" in IS:
			for tr in 2:
				print("SEN FPS hepsi ", snappedf(await _fps(3.0), 0.1))
				for n in E.kisiler: n.visible = false
				print("SEN FPS kisisiz ", snappedf(await _fps(3.0), 0.1))
				E.izleyen.visible = false
				print("SEN FPS izleyensiz ", snappedf(await _fps(3.0), 0.1))
				E.kok.visible = false
				print("SEN FPS alansiz ", snappedf(await _fps(3.0), 0.1))
				E.kok.visible = true
				E.izleyen.visible = true
				for n in E.kisiler: n.visible = true
			E._sok()
			E._t = 60.0
			await _w(1.0)
			print("SEN FPS olaysiz ", snappedf(await _fps(4.0), 0.1))
			E._t = 0.0
			pl.global_position = c + d * 34.0 + Vector3.UP * 0.5
			await _w(8.0)
		if "fisek" in IS:
			Game.world.env.time_of_day = 0.866
			pl.global_position = c + d * 13.0 + Vector3.UP * 0.2
			var cm2 := _cam(c + d * 30 + Vector3.UP * 3.0, c + Vector3.UP * 24.0, 72.0)
			for i in 7:
				await _w(1.6)
				await _foto("%s_fisek%d" % [vid, i])
			print("SEN FPS fisek ", snappedf(await _fps(5.0), 0.1))
			Game.world.env.time_of_day = 0.916
			var bk := 0.0
			while int(E.kayit().get("arma_gun", 0)) != int(E.kayit()["gun"]) and bk < 12.0:
				await _w(0.1)
				bk += 0.1
			print("SEN arma atildi ", snappedf(bk, 0.1))
			await _w(1.9)
			for i in 3:
				await _foto("%s_arma%d" % [vid, i])
				await _w(0.7)
			var fn: int = E._fisek_n
			await _w(6.0)
			print("SEN arma sonrasi yeni fisek ", E._fisek_n - fn)
			cm2.queue_free()
			pl.cam.current = true
			Game.world.env.time_of_day = 0.99
			await _w(4.0)
			print("SEN kapanis kisi ", E.kisiler.size(), " nokta ", E.noktalar.size(), " tur ", E.tur)
		if mac:
			await _foto("%s_mac0" % vid)
			var cm3 := _cam(c + d * 17 + d.cross(Vector3.UP) * 8 + Vector3.UP * 7.0, c)
			await _w(0.8)
			await _foto("%s_mac_genel" % vid)
			cm3.queue_free()
			pl.cam.current = true
			await _isle("kayit")
			await _w(0.8)
			await _foto("%s_mac_kayit" % vid)
			Hud.close_dialog()
			var L: Array = KE._katilan(vid, KE._sinif(), "")
			print("SEN katilan ", L.map(func(p): return [p["name"], p["rank"], p["level"]]))
			if L.size() >= 7:
				E._musabaka(L.slice(0, 7))
				var tur := 0
				while E.mesgul:
					await _w(1.0)
					pl.max_hp = 9000.0; pl.hp = 9000.0
					if tur in [8, 12, 25]:
						print("SEN bekle ", tur, " durdu ", Game.paused, " ", get_tree().paused, " pencere ", Hud.dialog_open(), " ui ", Game.ui_open, " olcek ", Engine.time_scale)
						await _foto("%s_mac_bekle%d" % [vid, tur])
					if tur == 40: break
					if tur < 3: await _foto("%s_mac_dovus%d" % [vid, tur])
					tur += 1
					for e in get_tree().get_nodes_in_group("fighters"):
						if e is Enemy and String(e.get_meta("faction", "")) == "duel" and tur > 1:
							print("SEN vur ", tur, " can ", snappedf(e.hp, 0.1), "/", snappedf(e.max_hp, 0.1), " oldu ", e.dead, " durum ", e.state, " uzak ", snappedf(e.global_position.distance_to(pl.global_position), 0.1), " ct ", e.get_node_or_null("ClanTrait") != null)
							e.take_hit({"dmg": e.max_hp * 0.3, "attacker": pl, "dir": Vector3.FORWARD, "kind": "light"})
				await _w(0.5)
				await _foto("%s_mac_son" % vid)
				print("SEN mac bitti ", KE.kayit()["sampiyon"], " ryo ", Game.profile["ryo"], " can ", pl.hp)
	print("SEN BITTI")
	get_tree().quit()
