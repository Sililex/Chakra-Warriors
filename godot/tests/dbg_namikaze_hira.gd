extends Node
## Namikaze: aile Güç 16'da kunaiyi, 28'de ışınlanmayı öğretir; eski kayıt eksik kunaiyi alır; at -> işaret -> ışınlan
var main: Node
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "namikaze", "element": "fuuton", "village": "konoha", "hair_style": "diken", "hair": Color(0.9, 0.8, 0.3), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	var pl = main.player
	await get_tree().create_timer(1.5).timeout
	Hud.close_dialog()
	var pr = Game.profile
	var L: Array = pr["learned"]
	print("NAMI basta guc=%d kunai=%s isinlan=%s" % [pr["level"], "hiraishin_kunai" in L, "hiraishin_no_jutsu" in L])
	for g in [15, 16, 27, 28]:
		pr["level"] = g
		Progress.clan_unlocks(false)
		print("NAMI guc=%d kunai=%s isinlan=%s" % [g, "hiraishin_kunai" in L, "hiraishin_no_jutsu" in L])
	L.erase("hiraishin_kunai")   # eski kayıt
	Progress.clan_unlocks(false)
	print("NAMI eski kayit kunai=%s" % ("hiraishin_kunai" in L))
	pr["mastery"] = {"chakra": 150.0, "dayaniklilik": 100.0, "hiz": 100.0, "ninjutsu": 150.0, "taijutsu": 100.0, "genjutsu": 50.0}
	Mastery.refresh_level(pr)
	for i in 40:
		if Interiors.inst.inside == "":
			break
		Interiors.inst.exit()
		await get_tree().create_timer(0.25).timeout
	await get_tree().create_timer(4.0).timeout
	pl.max_chakra = 500.0
	pl.chakra = 500.0
	print("NAMI isaretsiz: '%s'" % LazyFx.g("CanonRules").block(pl, "hiraishin_no_jutsu"))
	var a: Array = []
	for k in 4:   # dört yöne, 14 m ilerideki yere nişan
		var x := Vector3(sin(k * TAU / 4.0), 0, cos(k * TAU / 4.0))
		var hd: Vector3 = Game.jutsu_floor_at(pl.global_position + x * 14.0 + Vector3.UP)
		for i in 14:
			var ar: Array = pl.aim_ray()
			var w: Vector3 = (hd - ar[0]).normalized()
			pl.yaw += rad_to_deg(wrapf(atan2(-w.x, -w.z) - atan2(-ar[1].x, -ar[1].z), -PI, PI))
			pl.pitch += rad_to_deg(asin(clampf(w.y, -1, 1)) - asin(clampf(ar[1].y, -1, 1)))
			await get_tree().process_frame
			await get_tree().process_frame
		pl.chakra = 500.0
		pl.combat.cooldowns.clear()
		var c0: float = pl.chakra
		var o0: String = pl.combat.action
		pl.combat.begin_cast("hiraishin_kunai")
		print("NAMI durum once='%s' sonra='%s' rutbe=%s agac=%s" % [o0, pl.combat.action, pr.get("rank"), get_tree().paused])
		await get_tree().create_timer(3.0).timeout
		a = pl.get_meta("hira_marks", [])
		print("NAMI atis %d: chakra %.0f -> %.0f isaret=%d" % [k, c0, pl.chakra, a.size()])
		if not a.is_empty():
			break
	print("NAMI isaret=%d icerisi='%s'" % [a.size(), Interiors.inst.inside])
	if not a.is_empty():
		var m: Vector3 = a[-1]["pos"]
		var once: float = pl.global_position.distance_to(m)
		pl.chakra = 500.0
		print("NAMI isaretli: '%s'" % LazyFx.g("CanonRules").block(pl, "hiraishin_no_jutsu"))
		pl.combat.begin_cast("hiraishin_no_jutsu")
		await get_tree().create_timer(2.5).timeout
		print("NAMI isarete uzaklik once=%.1f sonra=%.1f" % [once, pl.global_position.distance_to(m)])
	print("NAMI BITTI")
	get_tree().quit()
