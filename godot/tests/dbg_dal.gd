extends Node
## Taijutsu / genjutsu teknikleri kendi dalına bağlı mı: şart, güç, hız, kazanç, atış (oyuncu + düşman)
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout

func _ust(t: float, g: float, n: float) -> void:
	Game.profile["mastery"] = {"ninjutsu": n, "taijutsu": t, "genjutsu": g, "chakra": 60.0, "dayaniklilik": 60.0}
	Mastery.refresh_level(Game.profile)
	main.player.apply_profile_stats()

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	await main._start_new_game()
	await _w(1.5)
	Hud.close_dialog()
	var pl = main.player
	var vs = Game.village("suna")
	pl.respawn(Game.from_map(Vector2(vs["x"] + float(vs["r"]) + 500, vs["y"])))
	await _w(1.5)
	Game.profile["rank"] = 4
	var tek := ["konoha_goriki_senpu", "omote_renge", "hirudora", "juken", "raiton_raigen_raikochu", "tsukuyomi", "katon_gokakyu"]
	for id in tek:
		if not Data.jutsu.has(id):
			print("DAL yok ", id)
			continue
		var j: Dictionary = Data.jutsu[id]
		var br := Mastery.branch_of(j)
		_ust(1.0, 1.0, 150.0)
		var a := "nin150: ogren='%s' atis='%s' guc=%.2f" % [Progress.can_learn(id), Mastery.cast_check(Game.profile, j), Stats.jutsu_mult(Game.profile, br)]
		_ust(100.0, 100.0, 1.0)
		print("DAL %s [%s] stamina=%s | %s | dal100: ogren='%s' atis='%s' guc=%.2f" % [id, br, str(Stats.is_taijutsu(j)), a, Progress.can_learn(id), Mastery.cast_check(Game.profile, j), Stats.jutsu_mult(Game.profile, br)])
	# hepsi: taijutsu 100 + ninjutsu 1 iken hiçbir taijutsu / genjutsu tekniği ninjutsuya takılmasın
	var takilan := []
	var say := {"taijutsu": 0, "genjutsu": 0}
	for id in Data.jutsu:
		if String(id).begins_with("_"):
			continue
		var b := Mastery.branch_of(Data.jutsu[id])
		if say.has(b):
			say[b] += 1
			if int(Data.jutsu[id]["level"]) <= 100 and Mastery.cast_check(Game.profile, Data.jutsu[id]) != "":
				takilan.append(id)
	print("DAL sayi ", say, " takilan ", takilan)
	# hız: gerçek atış, aynı teknik 1 ve 100 ustalıkta; düşman 5 ve 100 güçte
	for id in ["konoha_goriki_senpu", "omote_renge", "genjutsu_shibari"]:
		if not id in Game.profile["learned"]:
			Game.profile["learned"].append(id)
		var s := ""
		for u in [1.0, 100.0]:
			_ust(u, u, 60.0)
			pl.hp = pl.max_hp
			pl.chakra = pl.max_chakra
			pl.stamina = pl.max_stamina
			pl.combat.cooldowns.erase(id)
			var e := Enemy.new()
			e.setup(Enemy.archetype("rogue", 1))
			main.actors.add_child(e)
			e.global_position = pl.global_position + pl.face_dir() * 2.5
			e.max_hp = 1e6
			e.hp = 1e6
			e.level = 30
			e.set_physics_process(false)
			if "lock" in pl:
				pl.set("lock", e)
			await _w(0.3)
			var tg: float = Mastery.get_v(Game.profile, Mastery.branch_of(Data.jutsu[id]))
			var st0: float = pl.stamina
			var ck0: float = pl.chakra
			for d in 12:   # düşük ustalıkta tutmayabilir: tutana dek dene
				pl.combat.begin_cast(id)
				if pl.combat.action != "" or e.hp < 1e6:
					break
				await _w(0.2)
			var t0 := Time.get_ticks_msec()
			while pl.combat.action != "" and Time.get_ticks_msec() - t0 < 4000:
				await get_tree().process_frame
			var sure := (Time.get_ticks_msec() - t0) / 1000.0
			await _w(1.2)
			s += " | ust%d sure=%.2f hasar=%.0f stamina-%.0f chakra-%.0f dal+%.2f" % [u, sure, 1e6 - e.hp, st0 - pl.stamina, ck0 - pl.chakra, Mastery.get_v(Game.profile, Mastery.branch_of(Data.jutsu[id])) - tg]
			e.queue_free()
			await _w(0.4)
		for lv in [5, 100]:
			var x := Enemy.new()
			x.setup(Enemy.archetype("rogue", 1))
			main.actors.add_child(x)
			x.global_position = pl.global_position + Vector3(6, 1, 4)
			x.level = lv
			x.set_physics_process(false)
			var ca = CastAnim.play(x, id, -1.0)
			s += " | dusman%d cikis=%.2f" % [lv, ca.release_t]
			await _w(0.3)
			x.queue_free()
		print("DAL HIZ ", id, s)
	_ust(3.0, 3.0, 60.0)
	print("DAL ogren metni: ", Progress.reason_text(Progress.can_learn("konoha_goriki_senpu")), " / ", Progress.reason_text(Progress.can_learn("raiton_raigen_raikochu")), " / ", Mastery.sart_yazi(Data.jutsu["hirudora"]))
	Menus.ninja_menu(main, "jutsu")
	await _w(1.0)
	get_viewport().get_texture().get_image().save_png("res://../_tmp/dal_menu.png")
	print("DAL BITTI")
	get_tree().quit()
