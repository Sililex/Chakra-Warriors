extends Node
## ANBU bağı: klan toplantısını dinleme (sessiz / yakalanarak), gece sızması (oda, belge, devriye, kopyalama), raporlar, klan sayfası
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _foto(ad: String) -> void:
	for i in 3: await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1600, 900)
	im.save_jpg("res://../_tmp/berber/anbu_%s.jpg" % ad, 0.88)

func _sec(i: int) -> void:
	var o: Array = Hud.last_options
	print("ANBU secenekler ", o.map(func(x): return x["label"]))
	if i < o.size():
		var cb: Callable = o[i]["cb"]
		Hud.close_dialog()
		cb.call()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(105.0, true, false, true).timeout.connect(func(): print("ANBU bekci: sure doldu"); get_tree().quit())
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "suiton", "village": "konoha", "hair_style": "kısa", "hair": Color(0.3, 0.3, 0.36), "top": Color(0.4, 0.42, 0.46), "skin": Color(0.95, 0.8, 0.68), "eye": Color(0.4, 0.5, 0.6)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null:
		await _w(0.3)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	var pl = main.player
	Game.profile["rank"] = 4
	Game.profile["flags"]["story_done"] = true
	Game.profile["active_mission"] = {}
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 1, 0))
	pl.set("max_hp", 90000.0)   # olumsuz: alarmda ölmesin
	pl.set("hp", 90000.0)
	await _w(1.0)
	var AG = LazyFx.g("AnbuGizli")
	var CP = LazyFx.g("ClanPolitics")
	var vid := Progress.home()
	var bah: Vector2 = Game.to_map(Game.TEST_BAHCE)
	print("ANBU hedefler ", AG.hedefler(vid), " | gorevler ", Orgs.anbu_world_missions().map(func(m): return m["title"]))
	var kl: Array = CP.clans_of(vid)
	var c: String = kl[0]
	print("ANBU klan ", c, " benim ", LazyFx.g("ClanLead").mine())
	var r: Dictionary = CP.rec(vid, c)
	r["rel"] = -45
	r["plot"] = 1
	r["plot_at"] = Aging.clock() + 9999.0
	for tur in OS.get_environment("TUR").split(",", false):
		var gz: bool = tur.begins_with("kulak")
		var m: Dictionary = AG.gozetim_gorevi(vid, c) if gz else AG.sizma_gorevi(vid, OS.get_environment("KOY") if OS.has_environment("KOY") else "suna")
		print("ANBU gorev ", m["title"], " | ", m["brief"])
		m["steps"][0]["at"] = [bah.x, bah.y]
		m["steps"][1]["at"] = [bah.x + 14.0, bah.y]
		m["steps"][2]["at"] = [bah.x, bah.y]
		pl.global_position = Game.TEST_BAHCE + Vector3(0, 0.3, 0)
		Missions.accept(m)
		await _w(1.2)
		var A = AG.I()
		print("ANBU adim ", Missions.active().get("step"), " tur ", A.tur, " saat ", snappedf(Game.world.env.time_of_day, 0.01))
		if gz:
			print("ANBU sozler ", A.sozler.map(func(s): return s[1]))
			var yakin := tur == "kulak2"
			var yer: Vector3 = A.orta + Vector3(-9.0 if not yakin else -2.5, 0.3, 0)
			yer.y = Game.ground_height(yer.x, yer.z) + 0.1
			pl.global_position = yer
			pl.set("lay_low", not yakin)
			var t := 0.0
			var fotolandi := false
			while A.tur == "kulak" and t < 45.0:
				await _w(0.5)
				t += 0.5
				pl.set("lay_low", not yakin)
				if t > 5.0 and not fotolandi:
					fotolandi = true
					var cam := Camera3D.new()
					main.add_child(cam)
					cam.global_position = A.orta + Vector3(2.6, 1.7, 3.4)
					cam.look_at(A.orta + Vector3(-1.0, 0.9, 0))
					cam.current = true
					await _foto(tur + "_grup")
					cam.queue_free()
					pl.cam.current = true
					await _foto(tur + "_oyuncu")
			print("ANBU dinleme bitti sn ", t, " fark ", snappedf(A.fark, 0.01), " dosya ", r.get("dosya", {}), " bayrak ", Missions.active().get("flags", {}), " adim ", Missions.active().get("step", "-"))
			pl.set("lay_low", false)
			pl.global_position = Game.TEST_BAHCE + Vector3(0, 0.3, 0)
			await _w(1.5)
			print("ANBU rapor: ", Hud.last_dialog)
			await _foto(tur + "_rapor")
			_sec(1 if not yakin else 0)
			await _w(0.8)
			print("ANBU sonuc watch ", r.get("watch"), " yalan ", r.get("yalan", false), " plot ", r.get("plot"), " rel ", r["rel"], " son ", Hud.last_dialog, " suphe ", Game.profile.get("anbu_suphe", 0))
			Hud.close_dialog()
			if not yakin:
				r["plot"] = 1
		else:
			var f := String(m["foe"])
			var rel0: int = WorldRelations.rel(vid, f)
			print("ANBU nobetci ", Missions.st["guards"].size(), " koni ", Missions.st["cones"].size())
			await Interiors.inst.enter({"pos": pl.global_position, "radius": 3.0, "kind": "enter", "label": "", "room": "hokage" if f == "konoha" else "kage", "vid": f, "out": pl.global_position})
			await _w(0.8)
			print("ANBU icerde ", Interiors.inst.inside, " evre ", A.evre, " kisi ", Interiors.inst.npcs.size(), " belge ", A.belge.get("pos", null), " koltuk ", Interiors.inst.office_seat)
			var bp: Vector3 = A.belge["pos"]
			Interiors.inst._teleport(Interiors.inst.office_stand + Vector3(-0.9, 0.05, -0.2), 0.0)
			pl.facing = 0.0
			print("ANBU yer0 ", pl.global_position, " koken ", Interiors.inst.origin, " ayakta ", Interiors.inst.office_stand)
			for q in 4:
				await _w(0.1)
				print("ANBU yer ", pl.global_position)
			await _foto(tur + "_belge")
			A.f(A.belge)
			await _w(0.3)
			print("ANBU belge konusma ", Hud.last_dialog)
			_sec(0 if tur != "sizma2" else 1)
			if tur != "sizma2":
				await _w(1.2)
				await _foto(tur + "_kopya")
				await _w(1.8)
				print("ANBU sayfa ", A.sayfa, " mesgul ", A.mesgul, " devriye_oldu ", A.devriye_oldu)
				if tur == "sizma":   # masanın arkasına saklan
					Interiors.inst._teleport(Interiors.inst.office_seat + Vector3(0.0, 0.1, 0.35), 180.0)
					pl.set("lay_low", true)
				var t2 := 0.0
				var ft := false
				while t2 < 22.0 and (A.devriye == null and t2 < 6.0 or A.devriye != null) and not Missions.st.get("alarm", false):
					await _w(0.4)
					t2 += 0.4
					pl.set("lay_low", tur == "sizma")
					if A.devriye != null and is_instance_valid(A.devriye) and int(t2 * 10.0) % 12 < 4:
						var AW = LazyFx.g("Awareness")
						var dv = A.devriye
						var dd: float = dv.global_position.distance_to(pl.global_position)
						print("ANBU algi t %.1f uzak %.1f gorus %s gizli %s oran %.2f on %.2f listede %s tespit %.2f gizlenme %.2f" % [t2, dd, AW._sees(dv, pl), Combat.hidden_from(dv, pl), AW.rate(dv, pl, dd, 17.6), (dv.face_dir() as Vector3).dot((pl.global_position - dv.global_position).normalized()), dv in Missions.st["guards"], float(Missions.st["detect"]), Combat.stealth_of(pl)])
					if A.devriye != null and t2 > 6.0 and not ft:
						ft = true
						await _foto(tur + "_devriye")
						var cm := Camera3D.new()
						main.add_child(cm)
						cm.fov = 75.0
						cm.global_position = Interiors.inst.office_seat + Vector3(2.6, 2.3, -0.6)
						cm.look_at(Interiors.inst.office_seat + Vector3(-0.6, 0.6, 4.0))
						cm.current = true
						await _foto(tur + "_devriye_genis")
						cm.queue_free()
						pl.cam.current = true
						print("ANBU devriye yer ", A.devriye.global_position - Interiors.inst.office_seat, " detect ", snappedf(float(Missions.st["detect"]), 0.01))
				print("ANBU devriye bitti sn ", snappedf(t2, 0.1), " alarm ", Missions.st.get("alarm"), " detect ", snappedf(float(Missions.st["detect"]), 0.01))
				pl.set("lay_low", false)
				if not Missions.st.get("alarm", false):
					Interiors.inst._teleport(Interiors.inst.office_stand + Vector3(-0.9, 0.05, -0.2), 0.0)
					await _w(0.3)
					A.f(A.belge)
					await _w(5.6)
				else:
					await _w(1.5)
					await _foto(tur + "_alarm")
			print("ANBU evre ", A.evre, " sayfa ", A.sayfa)
			A.evre = 2
			await Interiors.inst.exit()
			await _w(2.0)
			print("ANBU rapor: ", Hud.last_dialog)
			await _foto(tur + "_rapor")
			_sec(0)
			await _w(0.5)
			print("ANBU sizma sonuc iliski ", rel0, " -> ", WorldRelations.rel(vid, f), " istihbarat ", LazyFx.g("KageOrders").D()["intel"], " gorev ", Missions.active().size(), " bayrak ", m.get("flags", {}))
	Hud.close_dialog()
	r["watch"] = true
	Game.profile["clan"] = c
	Game.profile["anbu_suphe"] = 1
	main._toggle_panel(func(): LazyFx.g("Menus").ninja_menu(main, "clan"))
	await _w(0.8)
	await _foto("klan_sayfasi")
	main.resume()
	Game.profile["anbu_suphe"] = 2
	AG.suphe(1, "deneme")
	print("ANBU atilma rutbe ", Game.profile["rank"], " suphe ", Game.profile["anbu_suphe"])
	print("ANBU bitti")
	get_tree().quit()
