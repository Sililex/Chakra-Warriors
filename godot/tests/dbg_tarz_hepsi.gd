extends Node
## Darbe tepkisi: bahçede bir düşmana baş / karın / omuz / bacak hizasından gerçek vuruş isabeti; karelerden tek pafta + sayılar
var main: Node
var e: Enemy
var _egim := 0.0
var _f := Vector3.FORWARD
func _w(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.15, 0.2, 0.3)}
	main._start_new_game()
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(3.0)
	while main.loading != null:
		await _w(0.5)
	await _w(2.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	if OS.has_environment("YAS"):
		var yy := float(OS.get_environment("YAS"))
		Aging.set_years(Game.profile, yy)
		pl.model.refresh_years(yy)
		pl.model.apply_age(Aging.stage(yy))
	print("TARZ BEDEN yas %.0f evre %s boy %.2f" % [Aging.player_years(), Aging.stage(Aging.player_years()), pl.model.age_scale])
	Combat.quiet = true
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.42
	e = Enemy.new()
	var a = Enemy.archetype("rogue", 0)
	a.merge({"hp": 99999.0, "level": 20, "guard": 0.0, "sub": 0.0, "jutsu": [], "tools": false}, true)
	e.setup(a)
	get_tree().current_scene.add_child(e)
	var g: Vector3 = pl.global_position
	e.global_position = g + pl.face_dir() * 1.3
	await _w(1.5)
	e.set_process(false)
	var cam := Camera3D.new()
	cam.fov = 38.0
	add_child(cam)
	cam.make_current()
	pl.set_physics_process(true)
	var pafta := Image.create(9 * 260, 9 * 290, false, Image.FORMAT_RGB8)
	var sayfa := 0
	var sira := 0
	var C = pl.combat
	var hepsi: Array = (JSON.parse_string(FileAccess.get_file_as_string("res://data/anim/tai_styles.json")) as Dictionary).keys()
	hepsi.sort()
	var bas := int(OS.get_environment("BAS"))
	if OS.has_environment("SEC"):
		hepsi = OS.get_environment("SEC").split(",")
		bas = 0
	for sid in hepsi.slice(bas, bas + int(OS.get_environment("ADET"))):
		for tur in ["ritim"]:
			C.action = ""
			C.combo_reset = 0.0
			C.branch = ""
			e.state = "idle"
			e.stun_meter = 0.0
			e.stun_armor_ms = 0
			e.sub_inv = 0.0
			e.skill = 0.0
			e.velocity = Vector3.ZERO
			e.hp = e.max_hp
			e.attack_cd = 99.0
			e.ranged_cd = 99.0
			pl.global_position = Vector3(g.x, Game.ground_height(g.x, g.z), g.z)
			pl.velocity = Vector3.ZERO
			pl.facing = 0.0
			pl.model.rotation.y = 0.0
			var f: Vector3 = pl.face_dir()
			e.global_position = pl.global_position + f * 1.4
			C.lock_target = e
			await _w(0.35)
			Hud.close_dialog()
			var wid := String(sid)
			C.dbg_wid = wid
			var hp0: float = e.hp
			var t0 := Time.get_ticks_msec()
			var son := -1
			var temiz := 0
			var n := 0
			var kare := 0
			var dustu := false
			var hava := false
			var yuk := 0.0
			var enyak := 9.0
			var bsay := 0
			C.attack()
			while (Time.get_ticks_msec() - t0) < 5200:
				await get_tree().process_frame
				e.attack_cd = 99.0
				e.ranged_cd = 99.0
				dustu = dustu or e.state == "knockdown"
				yuk = maxf(yuk, e.global_position.y - Game.ground_height(e.global_position.x, e.global_position.z))
				var kimlik: int = C.step + 100 * C.bstep + (1000 if C.branch != "" else 0)
				if OS.has_environment("SEC") and (e.hp < float(get_meta("ohp", 1e9)) or e.state != get_meta("ost", "")):
					print("IZ %s adim %d t %.2f can -%.1f durum %s %.2f degdi %s zirh %d sub %.2f uzak %.2f oy_yuz %.0f stun %.1f" % [wid, C.step, C.t, float(get_meta("ohp", e.hp)) - e.hp, e.state, e.state_t, C.landed, maxi(0, e.stun_armor_ms - Time.get_ticks_msec()), e.sub_inv, e.global_position.distance_to(pl.global_position), rad_to_deg(pl.face_dir().angle_to((e.global_position - pl.global_position) * Vector3(1, 0, 1))), e.stun_meter])
				set_meta("ohp", e.hp)
				set_meta("ost", e.state)
				if C.action == "attack" and kimlik != son:
					son = kimlik
					n += 1
					bsay = 0
					if C.zincir > 0:
						temiz += 1
				if C.action != "attack" and n > 0:
					print("TARZ bitti adim %d t %.2f tampon %s basis %d degdi %s kilit %s mesafe %.2f" % [C.step, C.t, C.buffered, C._bas_n, C.landed, bsay, e.global_position.distance_to(pl.global_position)])
					break
				var cc: Dictionary = C._combo(C.step)
				var z := 0.4
				if cc.get("keys") is Dictionary:
					z = float(cc["keys"].get("chain", 0.4)) / float(cc.get("key_spd", 1.0))
				if tur == "spam":
					if bsay < 5 and C.t > 0.05 * bsay:
						bsay += 1
						C.attack()
				elif bsay == 0 and C.t >= z - 0.1:
					bsay = 1
					C.attack()
				if tur == "hava" and C.landed and C.branch == "" and C.step == 1:
					C._zipla_ms = Time.get_ticks_msec()
				if C.branch != "":
					hava = true
				if OS.has_environment("SEC") and C.action == "attack" and C.t >= float(cc["hit"]) - 0.075 and C.t <= float(cc["hit"]) + 0.13:
					var kp: Vector3 = Combat.contact_pt(pl.model, cc.get("keys"))
					var fd: Vector3 = ((e.global_position - pl.global_position) * Vector3(1, 0, 1)).normalized()
					var dl: Vector3 = kp - e.global_position
					print("  UZ %s %d t %.3f/%.3f z%d ileri %.2f yan %.2f y %.2f | rakip r %.2f h %.2f uzak %.2f vurdu %s degdi %s cst %.2f bosluk %.2f onceki %s hiz %.1f rt %.2f" % [wid.substr(6), C.step, C.t, float(cc["hit"]), C.zincir, dl.dot(fd), dl.dot(fd.cross(Vector3.UP)), dl.y, e.radius, e.height, e.global_position.distance_to(pl.global_position), C.did_hit, C.landed, Combat.contact_stand(pl.model, cc.get("keys"), pl.radius), e.global_position.distance_to(pl.global_position) - e.radius - pl.radius, C.onceki_landed, Vector2(pl.velocity.x, pl.velocity.z).length(), pl.model.overlay.rt_now.z])
				if C.action == "attack" and C.t >= float(cc["hit"]) - 0.02 and C.branch == "":
					enyak = minf(enyak, e.global_position.distance_to(pl.global_position))
				var yan := f.cross(Vector3.UP)
				var or2: Vector3 = (pl.global_position + e.global_position) * 0.5
				cam.make_current()
				cam.global_position = or2 + yan * 4.8 + Vector3.UP * 1.3
				cam.look_at(or2 + Vector3.UP * 0.9)
				if tur == "ritim" and kare < 9 and C.t >= float(cc["hit"]) - 0.015 and son != get_meta("cekilen", -2):
					set_meta("cekilen", son)
					var cst: float = Combat.contact_stand(pl.model, cc.get("keys"), pl.radius)
					print("ADIM %s %d mesafe %.2f istenen %.2f kok %.2f hiz %.1f uzuv %s" % [wid, C.step, e.global_position.distance_to(pl.global_position), cst + pl.radius + e.radius, pl.model.overlay.rt_now.z, pl.velocity.dot(pl.face_dir()), cc["keys"].get("eff", "")])
					await RenderingServer.frame_post_draw
					var im := get_viewport().get_texture().get_image()
					im.convert(Image.FORMAT_RGB8)
					var s := im.get_height()
					im = im.get_region(Rect2i((im.get_width() - int(s * 0.9)) / 2, 0, int(s * 0.9), s))
					im.resize(260, 290)
					pafta.blit_rect(im, Rect2i(0, 0, 260, 290), Vector2i(kare * 260, sira * 290))
					kare += 1
			print("TARZ %s %s tarz '%s' vurus %d temiz %d hasar %.0f sure %.2f dustu %s hava %s yukseklik %.1f vurus ani en yakin %.2f" % [wid, tur, C.style_id, n, temiz, hp0 - e.hp, (Time.get_ticks_msec() - t0) / 1000.0, dustu, hava, yuk, enyak])
			set_meta("cekilen", -2)
			var bek := 0
			while (e.state == "knockdown" or e.state == "hitstun") and bek < 25:
				bek += 1
				await _w(0.1)
		sira += 1
		if sira == 9:
			pafta.save_jpg("D:/Naruto 3D Game/_tmp/tepki/%s_%d.jpg" % [OS.get_environment("ETK"), sayfa], 0.9)
			sayfa += 1
			sira = 0
			pafta.fill(Color.BLACK)
	if sira > 0:
		pafta.save_jpg("D:/Naruto 3D Game/_tmp/tepki/%s_%d.jpg" % [OS.get_environment("ETK"), sayfa], 0.9)
	print("TARZ HEPSI BITTI")
	get_tree().quit()
