extends Node
## Zihin / beden ele geçirme teknikleri süre bitince (yapan ölse, silinse de) kişiyi KENDİ tarafına döndürür;
## baskında taraf değiştiren / savaşı bırakan akıncının başına müttefikler vurmadan yığılmaz.
var main: Node
var bad := 0


func ok(n: String, c: bool, extra := "") -> void:
	print(("OK   " if c else "HATA "), n, " ", extra)
	if not c:
		bad += 1


func mk(team: String, off: Vector3) -> Enemy:
	var e: Enemy = Kage._ninja_of("konoha" if team == "player" else "iwa", 0, 25, team)
	get_tree().current_scene.add_child(e)
	e.global_position = Missions.open_ground(Game.player.global_position + off, 20.0)
	e.home = e.global_position
	e.max_hp = 1e6
	e.hp = 1e6
	return e


func wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "s2", "hair": Color(0.1, 0.1, 0.12), "eye": Color(0.2, 0.15, 0.1), "skin": Color(0.9, 0.75, 0.62), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.2)}
	main._start_new_game()
	await wait(4.0)
	Progress.set_story(Journal.FREE)
	for _k in 40:   # açılış sahnesi / kapı geçişi sürerken çıkış yok sayılır: gerçekten dışarı çıkana dek
		if not Interiors.inst or (Interiors.inst.inside == "" and not Interiors.inst.busy):
			break
		Interiors.inst.exit()
		await wait(0.5)
	ok("oyuncu dışarıda", not Interiors.inst or Interiors.inst.inside == "")
	await wait(1.0)
	Game.player.hp = 1e6
	# [ad, süre, çağrı]
	var pj = PathJutsu.get_pinst()
	var cj = LazyFx.g("ClanJutsu").get_inst()
	var T := [
		["Shintenshin", 13.0, func(c, t): Jutsu.j_shintenshin(c, t)],
		["Zihin kuklası", 16.0, func(c, t): cj.c_shinten_kugutsu_juin_no_jutsu(c, t)],
		["Gamadaira", 7.0, func(c, t): load("res://scripts/combat/fx/final_fx_2.gd").gamadaira_kageayatsuri(pj, c, t)],
		["Shinten Bunshin", 3.0, func(c, t): load("res://scripts/combat/fx/final_fx_3.gd").shinten_bunshin_no_jutsu(pj, c, t)],
		["Kukla ipi", 8.0, func(c, t): load("res://scripts/combat/fx/jutsu_p6_fx.gd")._take(pj, c, t)],
		["Kutu", 33.0, func(c, t): TenroClanFX._box_swallow(pj, c, t, true)],
		["Kotoamatsukami", 47.0, func(c, t): load("res://scripts/combat/fx/dojutsu_fx_a.gd").kotoamatsukami(pj, c, t)],
		["Ketsuryugan", 5.0, func(c, t): load("res://scripts/combat/fx/chinoike_fx_b.gd").genjutsu_ketsuryugan(pj, c, t)],
		["Shinran Enbu", 6.0, func(c, t): pj.p_shinran_enbu_no_jutsu(c, t)],
		["Kemuri Hyoi", 8.0, func(c, t): pj.p_kemuri_hyoi(c, t)],
		["Shinranshin", 8.0, func(c, t): cj.c_shinranshin_no_jutsu(c, t)],
	]
	var runs := []
	var extra := []
	Engine.time_scale = 3.0   # yalnız süre bekleniyor
	var watch := []
	var i := 0
	for x in T:
		for side in ["player", "enemy"]:
			for gone in [false, true]:
				var o = Vector3(30.0 + (i % 6) * 45.0, 0, 30.0 + (i / 6) * 45.0)
				i += 1
				var c = mk(side, o)
				var t = mk("enemy" if side == "player" else "player", o + Vector3(3, 0, 0))
				for q in [c, t]:
					q.set_physics_process(false)
				print("yer ", x[0], " açık zemin uzaklığı=%.1f" % c.global_position.distance_to(t.global_position))
				t.global_position = c.global_position + Vector3(3, 0, 0)   # açık zemin araması hedefi menzil dışına atmasın
				var was = t.team
				c.look_at(t.global_position)
				c.facing = atan2(-(t.global_position - c.global_position).x, -(t.global_position - c.global_position).z)
				t.facing = c.facing + PI
				t.look_at(c.global_position)
				t.level = 5
				var fr = mk(t.team, o + Vector3(6, 0, 0))   # yanında dostu: beyin yıkama ancak saldıracağı biri varsa olur
				fr.set_physics_process(false)
				fr.global_position = c.global_position + Vector3(6, 0, 0)
				extra.append(fr)
				t.power = 0.5
				var seen := {}
				watch.append([t, seen])
				x[2].call(c, t)
				runs.append([x[0] + (" / yapan bizden" if side == "player" else " / yapan akıncı") + (" / yapan silindi" if gone else ""), t, was, seen, x[1]])
				if gone:
					get_tree().create_timer(1.0).timeout.connect(c.queue_free)
	var t_end: float = 49.0
	while t_end > 0.0:
		await get_tree().process_frame
		t_end -= get_process_delta_time()
		for w in watch:
			if is_instance_valid(w[0]):
				w[1][w[0].team] = true
	for r in runs:
		ok(r[0], is_instance_valid(r[1]) and r[1].team == r[2] and r[3].size() > 1 and not r[1].has_meta("sway"), "önce=%s görülen=%s sonra=%s" % [r[2], r[3].keys(), r[1].team if is_instance_valid(r[1]) else "?"])
		if is_instance_valid(r[1]):
			r[1].queue_free()
	for q in extra:
		if is_instance_valid(q):
			q.queue_free()
	# oyuncunun kendi Shintenshin'i: erken bırakma, süre bitişi, bedenin silinmesi
	var pl = Game.player
	for how in ["erken", "süre", "silindi"]:
		var b = mk("enemy", Vector3(12, 0, 0))
		b.set_physics_process(false)
		var col = b.nameplate.modulate if b.nameplate else Color.WHITE
		Jutsu.j_shintenshin(pl, b)
		await wait(1.0)
		ok("oyuncu Shintenshin başladı / " + how, b.team == "player" and pl.has_meta("shintenshin_t") and pl.input_locked > 0.0)
		if how == "erken":
			Jutsu.shintenshin_release(pl, b)
		elif how == "silindi":
			b.queue_free()
		await wait(0.5 if how == "erken" else 12.0)
		ok("oyuncu serbest / " + how, not pl.has_meta("shintenshin_t") and pl.input_locked <= 0.0, "kilit=%.2f" % pl.input_locked)
		if how != "silindi":
			ok("beden kendi tarafında / " + how, b.team == "enemy" and not b.has_meta("sway") and not b.has_meta("possessed_by") and (b.nameplate == null or b.nameplate.modulate == col))
			b.queue_free()
	# üst üste binen iki teknik ve etki sürerken kalıcı taraf değişimi
	var a = mk("enemy", Vector3(30, 0, 0))
	a.set_physics_process(false)
	Combat.sway(a, "player", 1.0)
	Combat.sway(a, "kargasa", 2.0)
	await wait(1.4)
	ok("ilki bitince ikincisi sürer", a.team == "kargasa" and Combat.true_team(a) == "enemy")
	await wait(1.0)
	ok("ikisi de bitince aslına döner", a.team == "enemy" and not a.has_meta("sway"))
	Combat.sway(a, "player", 1.0)
	a.team = "neutral"
	await wait(1.4)
	ok("teslim olan teslim kalır", a.team == "neutral")
	a.queue_free()
	print("SONUC hata=", bad)
	get_tree().quit()
