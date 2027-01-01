extends Node
## Katon çekimi (bütün Katon'lar için ortak araç): tekniği oyunun kendi dünyasında gerçek atışla (begin_cast) yollar.
## ID=katon_goukakyuu  KAM=oyuncu,yan,yakin,on (her biri ayrı atış)  SAAT=0.42  UZ=14 (hedef uzaklığı)  SN=3.6 (atış başına çekim)
## Film kipi (--write-movie + --fixed-fps 60) : "KC kam <ad> <ilk kare> <son kare>" basar. Ölçüm: OLC=1 -> boşta ve atışta kare süreleri.
var main: Node
var pl: Node3D
var d: Node3D


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _e(k: String, v: String) -> String:
	return OS.get_environment(k) if OS.get_environment(k) != "" else v


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	pl = main.player
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = float(_e("SAAT", "0.42"))
	var at: Vector3 = Missions.open_ground(pl.global_position + Vector3(0, 0, float(_e("OFFZ", "700"))), 80.0)
	if Game.test_alani():   # test bahçesi: dümdüz, köysüz (game.gd _test_bahcesi)
		at = Game.TEST_BAHCE
	if _e("YAMAC", "") != "":   # YAMAC=1: yakında yamaç altı bul (Iwa Nadare gibi yamaç isteyen teknikler)
		var bul := false
		for r in range(20, 1500, 20):
			for q in 24:
				var p: Vector3 = at + Vector3(cos(q * TAU / 24.0), 0, sin(q * TAU / 24.0)) * float(r)
				var h0 := Game.terrain_height(p.x, p.z)
				if absf(Game.terrain_height(p.x, p.z - 8.0) - h0) > 1.0 or absf(Game.terrain_height(p.x + 4.0, p.z) - h0) > 1.0:
					continue   # ayak altı ve öndeki 8 m düz olsun
				var u := 0.0
				for k in 16:
					u = maxf(u, Game.terrain_height(p.x + cos(k * TAU / 16.0) * 18.0, p.z + sin(k * TAU / 16.0) * 18.0) - h0)
				if u > 6.0:
					at = p
					bul = true
					break
			if bul:
				break
		print("KC yamac %s %s" % [bul, at])
	at.y = Game.ground_height(at.x, at.z) + 0.3
	pl.respawn(at)
	await _w(4.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	var ids: PackedStringArray = _e("ID", "katon_goukakyuu").split(",")   # ID=a,b,c: sırayla hepsi (tek oturum)
	for i0 in ids:
		if not i0 in Game.profile["learned"]:
			Game.profile["learned"].append(i0)
	var id := ids[0]
	Game.profile["mastery"] = {}
	for k in Mastery.KEYS:
		Game.profile["mastery"][k] = 60.0
	Mastery.refresh_level(Game.profile)
	pl.max_chakra = 9999.0
	if _e("USTA", "") != "":   # USTA=1: ustalık denetimi yok (S rütbe mühür bozulmasın)
		Game.set_meta("sandbox", true)
	if _e("BUFF", "") != "":   # BUFF=raiton_chakura_modo: mod şartlı teknikler
		Buffs.add(_e("BUFF", ""), 999.0, {})
	if _e("SILAH", "") != "":   # SILAH=yagura_sopa: silah şartlı teknikler
		Gear.grant(Game.profile, _e("SILAH", ""), String(Gear.item(_e("SILAH", "")).get("slot", "silah")))
		Gear.apply_look(Game.profile)
		pl.rebuild_model()
	var cam := Camera3D.new()
	cam.fov = 55.0
	main.add_child(cam)
	var fw := Vector3(0, 0, -1)
	var isler := []
	for i1 in ids:
		for k1 in _e("KAM", "oyuncu,yan,yakin").split(","):
			isler.append([i1, k1])
	for is_ in isler:
		id = is_[0]
		var kam: String = is_[1]
		for sv in SavasSuyu.hepsi:   # önceki teknikten kalan su sonrakini etkilemesin
			if is_instance_valid(sv):
				sv.hacim = 0.0
		pl.respawn(at)
		pl.facing = 0.0
		pl.yaw = 0.0
		pl.chakra = pl.max_chakra
		d = LazyFx.g("TrainingDummy").new()
		d.max_hp = 1e9
		d.hp = 1e9
		get_tree().current_scene.add_child(d)
		var dp := at + fw * float(_e("UZ", "14"))
		d.global_position = Vector3(dp.x, Game.ground_height(dp.x, dp.z), dp.z)
		pl.combat.lock_target = d
		pl.combat.cooldowns.clear()
		await _w(0.6)
		Hud.close_dialog()
		cam.current = kam != "oyuncu"
		if OS.get_environment("OLC") != "":
			await _olc("bosta", 2.0)
		var f0 := Engine.get_frames_drawn()
		var hp0: float = d.hp
		var ch0: float = pl.chakra
		var r = null
		if OS.get_environment("YOG") != "":   # YOG=sn: tuşu o kadar basılı tut (yoğurma, CLAUDE.md 26)
			var sl: Array = Game.profile.get("slots", [])
			while sl.size() < 1:
				sl.append("")
			sl[0] = id
			Game.profile["slots"] = sl
			Input.action_press("slot1")
			pl.combat._cast_slot = 0
			pl.combat.begin_cast(id)
			var yb := float(OS.get_environment("YOG"))
			for q in 16:
				get_tree().create_timer(q * 0.25).timeout.connect(func(): print("KC iz t=%.2f eylem=%s ct=%.2f yog=%.2f ch=%.0f bas=%s" % [q * 0.25, pl.combat.action, pl.combat.t, pl.combat._yog, pl.chakra, Input.is_action_pressed("slot1")]))
			get_tree().create_timer(yb + 0.05).timeout.connect(func():
				Input.action_release("slot1")
				print("KC yogurma=%.2f harcanan=%.0f" % [float(pl.get_meta("yogurma", 1.0)), ch0 - pl.chakra]))
		else:
			if OS.get_environment("MSART") != "":   # MSART=1: Mangekyō sanatını doğrudan çağır (göz şartı olmadan)
				Callable(MsArts, "m_" + id).call(pl, d)
			elif OS.get_environment("YOLDAN") != "":   # YOLDAN=1: yol tekniğini doğrudan çağır (canavar modu şartı olmadan)
				Callable(MsArts._pj(), "p_" + id).call(pl, d)
			else:
				r = pl.combat.begin_cast(id)
			if _e("YUKSEL", "") != "":   # YUKSEL=sn: atıştan 1 sn sonra o kadar Space basılı (uçuş tekniklerinde yüksel)
				get_tree().create_timer(1.0).timeout.connect(func(): Input.action_press("jump"))
				get_tree().create_timer(1.0 + float(_e("YUKSEL", "1"))).timeout.connect(func(): Input.action_release("jump"))
			if OS.get_environment("ID2") != "":   # ID2: 5 sn sonra ikinci teknik (etkileşim: su + ateş)
				get_tree().create_timer(5.0).timeout.connect(func():
					for sv in SavasSuyu.hepsi:
						print("KC once hacim=%.0f" % sv.hacim)
					for ss in get_tree().get_nodes_in_group("savas_sisi"):
						print("KC sis kume=%d" % ss.kumeler.size())
					get_tree().create_timer(4.0).timeout.connect(func():
						for ss in get_tree().get_nodes_in_group("savas_sisi"):
							print("KC sis sonra kume=%d yog=%s" % [ss.kumeler.size(), str(ss.kumeler.map(func(k): return snappedf(k.y, 0.1)))]))
					pl.combat.cooldowns.clear()
					pl.chakra = pl.max_chakra
					pl.combat.action = ""
					pl.combat.begin_cast(OS.get_environment("ID2")))
		if OS.get_environment("OLC") != "":
			await _olc("atis_" + kam, float(_e("SN", "3.6")))
		else:
			var t := 0.0
			while t < float(_e("SN", "3.6")):
				var p0: Vector3 = pl.global_position
				var dm := (d.global_position - p0).length()
				match kam:
					"yan":
						cam.global_position = p0 + fw * dm * 0.5 + Vector3(dm * 1.15, 3.0, 2.0)
						cam.look_at(p0 + fw * dm * 0.55 + Vector3.UP * 3.0)
					"yakin":   # mermiyi yandan izler, çarpınca hedefte kalır
						var h: Vector3 = p0 + fw * 4.0 + Vector3.UP * 2.6
						for pr in get_tree().get_nodes_in_group("projectiles"):
							if is_instance_valid(pr) and pr.shooter == pl:
								h = pr.global_position
								cam.set_meta("h", h)
						h = cam.get_meta("h", h)
						cam.global_position = h + Vector3(9.5, 1.0, -3.5)
						cam.look_at(h)
					"yakin2":   # yapanın sağ arkasından yakın: elden çıkış ve gövde biçimi okunur
						cam.global_position = p0 + Vector3(float(_e("KX", "7.5")), 3.2, 5.0)
						cam.look_at(p0 + fw * 4.5 + Vector3.UP * 1.5)
					"govde":   # yapanın önünden yakın: beden değişimi (şişme, büyüme) okunur
						cam.global_position = p0 + fw * 3.0 + fw.cross(Vector3.UP) * 1.2 + Vector3.UP * 3.0   # otun üstünden
						cam.look_at(p0 + Vector3.UP * 1.05)
					"arka":   # yapanın arkasından yakın: sırttaki parçalar (kanat) okunur
						cam.global_position = p0 - fw * 3.8 + fw.cross(Vector3.UP) * 1.6 + Vector3.UP * 2.4
						cam.look_at(p0 + Vector3.UP * 1.5)
					"on":
						cam.global_position = d.global_position + Vector3(4.0, 2.2, -8.0)
						cam.look_at(p0 + fw * dm * 0.5 + Vector3.UP * 2.5)
				if _e("KEMIK", "") != "" and int(t / 0.3) != int((t + get_process_delta_time()) / 0.3):   # KEMIK=ad: kemik ölçeği (beden değişimi ölçümü)
					var sk3: Skeleton3D = pl.model.skel
					var bi3 := sk3.find_bone(_e("KEMIK", ""))
					pl.model.overlay.probe_all = true   # katman sonrası poz (dışarıdan okunan katmansızdır)
					var pp = pl.model.overlay.probe_pose.get(bi3)
					print("KC kemik t=%.2f genis=%s grow=%s" % [t, str(pp.basis.get_scale()) if pp != null else "-", str(pl.model.overlay.grow.get(_e("KEMIK", ""), "-"))])
				await get_tree().process_frame
				t += get_process_delta_time()
				if OS.get_environment("SHOT") != "" and int(t / float(_e("SHOTDT", "0.12"))) != int((t - get_process_delta_time()) / float(_e("SHOTDT", "0.12"))):   # SHOT=klasör: 0,12 sn'de bir kare
					get_viewport().get_texture().get_image().save_jpg("%s/%s_%s_%02d.jpg" % [OS.get_environment("SHOT"), id, kam, int(t / float(_e("SHOTDT", "0.12")))], 0.85)
		print("KC kam %s %d %d atis=%s hasar=%.0f" % [kam, f0, Engine.get_frames_drawn(), str(r), hp0 - d.hp])
		for sv in SavasSuyu.hepsi:
			if is_instance_valid(sv):
				print("KC savas_suyu hacim=%.0f r=%.1f islak_mi=%s" % [sv.hacim, sv.r, str(d.has_status("wet")) if d.has_method("has_status") else "-"])
		cam.remove_meta("h") if cam.has_meta("h") else null
		d.queue_free()
		await _w(1.2)
	print("KC bitti")
	get_tree().quit()


func _olc(ad: String, sn: float) -> void:
	var l: Array = []
	var t0 := Time.get_ticks_usec()
	var son := t0
	while Time.get_ticks_usec() - t0 < sn * 1e6:
		await get_tree().process_frame
		var n := Time.get_ticks_usec()
		l.append((n - son) / 1000.0)
		son = n
	l.sort()
	print("KC olcum %s kare %d ort %.1f ms (%.0f FPS) p99 %.1f en uzun %.1f" % [ad, l.size(), sn * 1000.0 / l.size(), l.size() / sn, l[int(l.size() * 0.99)], l[-1]])
