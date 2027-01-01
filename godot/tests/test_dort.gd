extends Node
## Oyundaki dört element jutsusu yeni görünüşüyle: TEST_ALANI=1, SHOT=klasör, TEK=kimlik,kimlik. Jutsu.execute ile gerçekten atılır.
var main: Node


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": ("uchiha" if OS.get_environment("SUS") != "" else "none"), "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	var pl: Node3D = main.player
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var at: Vector3 = Game.TEST_BAHCE
	at.y = Game.ground_height(at.x, at.z) + 0.3
	pl.respawn(at)
	await _w(3.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	if OS.get_environment("SUS") != "":   # Susanoo isteyen teknikler: Ebedi göz + tam kademe, Susanoo açık
		var sk: Array = Cheats.ms_style_keys()
		Cheats.give_eye(3, 2, sk.find("sasuke"))
		load("res://scripts/combat/susanoo.gd").config(Game.profile)["mastery"] = 99999.0
		pl.combat.modes.eyes._start_susanoo()
		await _w(1.5)
		print("AK susanoo=", pl.combat.modes.eyes.susanoo)
	var cam := Camera3D.new()
	cam.fov = 55.0
	main.add_child(cam)
	var sh := OS.get_environment("SHOT")
	var sira := 0
	for tek in OS.get_environment("TEK").split(","):
		var id: String = tek.get_slice("@", 0)   # kimlik@uzaklık: yakın dövüş teknikleri için
		var uz := float(tek.get_slice("@", 1)) if tek.contains("@") else 13.0
		sira += 1
		at.x += 90.0 if sira == 12 else 45.0   # 12. yer gölcük kıyısı: ot ve kutu görüşü kapatıyor
		at.y = Game.ground_height(at.x, at.z) + 0.3
		var kamlar := OS.get_environment("KAM").split(",")
		for kam in [kamlar[0]]:   # tek atış, bütün açılar aynı andan çekilir
			pl.respawn(at)
			pl.facing = 0.0
			pl.yaw = 0.0
			pl.max_chakra = 99999.0
			pl.chakra = 99999.0
			var sil: String = {"ryubikyaku": "kubikiribocho", "tenkoku": "kubikiribocho", "jikoku": "kubikiribocho", "dankoku": "kubikiribocho", "chakura_to_maichimonji": "chakra_bicak"}.get(id, OS.get_environment("SILAH"))
			if sil != "" and not sil in Gear.held_ids(Game.profile):   # silah şartlı teknik: gerçek silahı kuşansın
				Gear.grant(Game.profile, sil, String(Gear.item(sil).get("slot", "silah")))
				Gear.apply_look(Game.profile)
				pl.rebuild_model()
				await _w(0.6)
			var d
			if OS.get_environment("KISI") != "":   # gerçek bedenli hedef: durur, karşılık vermez
				d = Enemy.new()
				d.setup(Enemy.archetype("bandit", 0))
				get_tree().current_scene.add_child(d)
				d.max_hp = 1e9
				d.hp = 1e9
				d.set_physics_process(false)
			else:
				d = LazyFx.g("TrainingDummy").new()
				d.max_hp = 1e9
				d.hp = 1e9
				get_tree().current_scene.add_child(d)
			var dp := at + Vector3(0, 0, -uz)
			d.global_position = Vector3(dp.x, Game.ground_height(dp.x, dp.z), dp.z)
			if "facing" in d:
				d.facing = PI
			d.rotation.y = PI   # göz teması isteyen teknikler tutsun
			pl.combat.lock_target = d
			pl.combat.face_to(d)
			await _w(0.7)
			cam.current = true
			var p0: Vector3 = pl.global_position
			var bak := func(kk: String) -> void:
				if kk == "uzak":
					cam.global_position = p0 + Vector3(21.0, 7.0, -5.0)
					cam.look_at(p0 + Vector3(0, 5.0, -7.0))
				elif kk == "karsi":   # çağrının ön yüzü, yakın
					cam.global_position = p0 + Vector3(5.0, 3.2, -11.5)
					cam.look_at(p0 + Vector3(0, 1.8, -3.0))
				elif kk == "kapi":   # dev kapının ön yüzü
					cam.global_position = p0 + Vector3(17.0, 8.0, -52.0)
					cam.look_at(p0 + Vector3(0, 11.0, -12.0))
				elif kk == "gok":
					cam.global_position = p0 + Vector3(0, 3, 6)
					cam.look_at(p0 + Vector3(0, 520, -900))
				elif kk == "yuz":   # yüz / omuz yakın
					cam.global_position = p0 + Vector3(-1.15, 1.35, -1.25)
					cam.look_at(p0 + Vector3(0, 1.12, 0))
				elif kk == "hedef":   # hedefin ön / sol omuz yakını
					cam.global_position = d.global_position + Vector3(1.0, 1.75, 1.35)
					cam.look_at(d.global_position + Vector3(0.05, 1.2, 0))
				elif kk == "arka":
					cam.global_position = p0 + Vector3(1.6, 2.6, 4.4)
					cam.look_at(p0 + Vector3(0, 1.1, -7))
				elif uz <= 4.5:   # yakın dövüş: poz ve temas okunsun
					cam.global_position = p0 + Vector3(4.6, 1.9, -uz * 0.55 + 0.6)
					cam.look_at(p0 + Vector3(0, 1.1, -uz * 0.55))
				else:
					cam.global_position = p0 + Vector3(9.5, 3.2, -8.0)
					cam.look_at(p0 + Vector3(0, 1.5, -8.0))
			bak.call(kam)
			var f0 := Engine.get_frames_drawn()
			if id == "mugen_tsukuyomi":   # şartı (On Kuyruk + Rinnegan) test oyuncusunda yok: görünüş parçaları doğrudan
				var B = LazyFx.g("IntonV2B")
				var ayy: Node3D = B.ay(PathJutsu.get_pinst(), pl.global_position, 9.0)
				B.cepheler(PathJutsu.get_pinst(), pl.global_position)
				B.koza(PathJutsu.get_pinst(), d, 9.0)
				if OS.get_environment("AYBAK") != "":
					cam.global_position = pl.global_position + Vector3(0, 3, 6)
					cam.look_at(ayy.global_position)
			# tekniğin kendi şartı: ortak, ceset, mod, kanama
			if id == "hitokugutsu":
				Game.profile["kugutsu_bodies"] = ["Kaito", "Ren"]
			if id == "jujutsu_shiji_hyoketsu":
				d.set_meta("jashin_kan", Time.get_ticks_msec())
			if id == "daburu_nikudan_sensha":
				ClanJutsu.get_inst().decoy(pl, pl.global_position + Vector3(2.5, 0, 0.5), 6.0)
				await _w(0.5)
			elif id == "kodoku_no_jutsu":
				for qx in [-2.0, 2.0]:
					Enemy.fallen.append({"pos": d.global_position + Vector3(qx, 0, 0), "t": Time.get_ticks_msec() / 1000.0, "arch": "bandit", "team": "x"})
			elif id == "chodan_bakugeki":
				Jutsu.execute(pl, "cho_modo", d)
				await _w(1.2)
			elif id in ["gatsuga", "jujin_bunshin", "dainamikku_makingu", "inuzuka_sototoro", "gatenga", "garoga", "cho_garoga", "inuzuka_santoro", "ooiga_gatenga"]:
				if ClanMech.dog() == null:
					PathJutsu.get_pinst().p_ninken(pl, d)
					await _w(1.8)
				if ClanMech.dog() != null:
					ClanMech.dog().global_position = pl.global_position + Vector3(1.5, 0, 0.8)
					await _w(0.3)
				if id in ["garoga", "cho_garoga", "ooiga_gatenga"] and not pl.has_meta("inu_wolf"):
					Jutsu.execute(pl, "inuzuka_santoro" if id == "ooiga_gatenga" else "inuzuka_sototoro", d)
					await _w(1.2)
			elif id == "yuhi_hanabira":
				pl.statuses["bind"] = 5.0
			elif id == "hyuga_soke_no_juinjutsu":
				d.arch["clan"] = "hyuga"
			elif id == "bakujin_no_jutsu":
				get_tree().create_timer(0.8).timeout.connect(func(): d.set_meta("last_wound", Time.get_ticks_msec()))
			if id == "tenro_kai":   # önce kendi üstünde gerçek damga
				preload("res://scripts/combat/fx/katon_v2/katon_tenro.gd").brand(PathJutsu.get_pinst(), pl, pl)
				await get_tree().create_timer(0.8).timeout
			if id == "fuja_hoin":   # bastırılacak gerçek lanet mührü
				Buffs.add("juin1", 30.0, {"melee": 1.15})
			if id == "fuka_hoin":   # parşömene çekilecek ateş
				for qf in [0.7, 1.4]:
					get_tree().create_timer(qf).timeout.connect(func():
						if is_instance_valid(d):
							d.apply_status("burn", 3.0))
			if id in ["hiraijin_no_jutsu", "shindenshin_no_jin", "shindenshosen_jutsu"]:
				for qx in [-1.6, 1.6]:
					var al := Enemy.new()
					al.setup(Enemy.archetype("bandit", 0))
					al.team = pl.team
					get_tree().current_scene.add_child(al)
					al.set_physics_process(false)
					al.global_position = pl.global_position + Vector3(qx, 0, -1.8)
				await _w(0.8)
			if id == "kuchiyose_edo_tensei":   # oyuncuda DNA şartı var: aynı tekniği düşman tarafı yapar
				var ed := Enemy.new()
				ed.setup(Enemy.archetype("bandit", 0))
				ed.team = pl.team
				get_tree().current_scene.add_child(ed)
				ed.set_physics_process(false)
				ed.global_position = pl.global_position + Vector3(0, 0, -0.5)
				await _w(0.6)
				PathJutsu.get_pinst().p_kuchiyose_edo_tensei(ed, d)
			else:
				Jutsu.execute(pl, id, d)
			if id in ["kil_ucan_kus", "shi_tsu_hiko"]:   # gerçekten havalansın
				get_tree().create_timer(0.5).timeout.connect(func(): Input.action_press("jump"))
				get_tree().create_timer(1.1).timeout.connect(func(): Input.action_release("jump"))
			if id == "tekkosen":
				for vk in 3:
					get_tree().create_timer(0.8 + vk * 0.4).timeout.connect(func():
						var pj2 = PathJutsu.get_pinst()
						var h2: Vector3 = p0 + Vector3(0, 1.5, -12.0)
						pj2.shot(d, h2, (p0 + Vector3(1.5 - 1.5 * vk, 3.2, -2.4) - h2).normalized(), 26.0, pj2._senbon_node(), {"dmg": 1.0, "attacker": d}))
			if id in ["kuchiyose_rashomon", "kuchiyose_sanju_rashomon"]:   # kapıya gerçek atışlar gelsin
				for vk in 2:
					get_tree().create_timer(1.7 + vk * 0.5).timeout.connect(func():
						var pj2 = PathJutsu.get_pinst()
						var h2: Vector3 = p0 + Vector3(0, 9.0, -48.0)
						pj2.shot(d, h2, (p0 + Vector3(2.0 - 4.0 * vk, 7.0, -8.0) - h2).normalized(), 60.0, pj2._senbon_node(), {"dmg": 1.0, "attacker": d}))
			if id == "shiranui_kuchibari_kaeshi":   # duruşa gerçek atışlar gelsin
				for vk in 3:
					get_tree().create_timer(0.4 + vk * 0.45).timeout.connect(func():
						var pj2 = PathJutsu.get_pinst()
						var h2: Vector3 = d.global_position + Vector3(0, 1.3, 0)
						pj2.shot(d, h2, (pl.global_position + Vector3.UP * 1.3 - h2).normalized(), 26.0, pj2._senbon_node(), {"dmg": 1.0, "attacker": d}))
			if id == "ura_shisho_fuin":   # ölüm anının görünüşü
				get_tree().create_timer(1.5).timeout.connect(func(): LazyFx.g("SarutobiV2").ura_patla(PathJutsu.get_pinst(), pl, pl.global_position + Vector3.UP * 1.2, 8.0))
			if id == "kamizuru_mitsu_bunshin":   # klona vurulunca: dizler akar, mum ipleri gerilir
				get_tree().create_timer(1.1).timeout.connect(func():
					for q in get_tree().get_nodes_in_group("fighters"):
						if q is ShadowClone:
							q.queue_free())
			if id in ["suna_no_yoroi", "suika", "iburi_kemuri_tai", "hachi_no_yoroi"]:   # zırha gerçek darbe: çatlak yalnız vurulan yerde açılmalı
				for vk in 3:
					get_tree().create_timer(0.9 + vk * 0.5).timeout.connect(func(): pl.take_hit({"dmg": 6.0, "knock": 0.0, "kind": "light", "melee": id == "iburi_kemuri_tai", "attacker": d}))
			var t := 0.0
			var n := 0
			while t < float(OS.get_environment("SURE") if OS.get_environment("SURE") != "" else "2.0"):
				await get_tree().process_frame
				t += get_process_delta_time()
				if t >= n * 0.11:
					for kk in kamlar:
						bak.call(kk)
						await RenderingServer.frame_post_draw
						t += get_process_delta_time() if kk != kamlar[0] else 0.0
						var im := get_viewport().get_texture().get_image()
						if OS.get_environment("TAM") != "":   # küçültmeden: ekranın ortası piksel piksel (küçültülen görüntü kenar kusurunu gizliyordu)
							var tw := mini(1600, im.get_width())
							var th := mini(1000, im.get_height())
							im.get_region(Rect2i((im.get_width() - tw) / 2, (im.get_height() - th) / 2, tw, th)).save_png("%s/%s_%s_%02d.png" % [sh, id, kk, n])
						else:
							im.resize(1066, 600, Image.INTERPOLATE_BILINEAR)
							im.save_jpg("%s/%s_%s_%02d.jpg" % [sh, id, kk, n], 0.9)
					n += 1
			print("AK %s %s kare=%d hasar=%.0f" % [id, kam, Engine.get_frames_drawn() - f0, 1e9 - d.hp])
			d.queue_free()
			await _w(0.3)
	var gv := get_viewport()
	if OS.get_environment("SMAAFPS") != "":   # aynı görüntüde kapalı / açık art arda
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		Engine.max_fps = 0
		for tur in 3:
			for mod in [Viewport.SCREEN_SPACE_AA_DISABLED, Viewport.SCREEN_SPACE_AA_SMAA]:
				gv.screen_space_aa = mod
				await _w(1.5)
				var fk := Engine.get_frames_drawn()
				var zt := Time.get_ticks_usec()
				await _w(5.0)
				print("AK FPS smaa=%d %.1f" % [mod, (Engine.get_frames_drawn() - fk) * 1e6 / (Time.get_ticks_usec() - zt)])
	print("AK ayar msaa=%d ssaa=%d taa=%s olcek=%.2f kip=%d aa=%s boyut=%s yontem=%s" % [gv.msaa_3d, gv.screen_space_aa, gv.use_taa, gv.scaling_3d_scale, gv.scaling_3d_mode, Game.settings.get("aa"), gv.get_visible_rect().size, RenderingServer.get_current_rendering_method()])
	print("AK bitti")
	get_tree().quit()
