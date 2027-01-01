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
	for _k in 40:   # soğuk açılışta eve yerleştirme gecikir: önce içeri girmesi beklenir
		if Interiors.inst and Interiors.inst.inside != "" and not Interiors.inst.busy:
			break
		await wait(0.25)
	for _k in 40:   # açılış sahnesi / kapı geçişi sürerken çıkış yok sayılır: gerçekten dışarı çıkana dek
		if not Interiors.inst or (Interiors.inst.inside == "" and not Interiors.inst.busy):
			break
		Interiors.inst.exit()
		await wait(0.5)
	ok("oyuncu dışarıda", not Interiors.inst or Interiors.inst.inside == "")
	await wait(1.0)
	Game.player.hp = 1e6
	# baskın: muhafız akıncıyı ele geçirir -> kimse yığılmaz, süre bitince dövüş sürer
	Kage.start_raid("iwa")
	var rn: Array = Kage.raid["nodes"]
	for k in range(1, rn.size()):
		rn[k].queue_free()
	var ra = rn[0]
	Game.player.global_position = Missions.open_ground(ra.global_position + Vector3(25, 0, 0), 20.0)   # 170 m'den uzakta ninjalar düşünmez
	ra.max_hp = 1e7
	ra.hp = 1e7
	await wait(3.0)
	print("mesafe=%.0f" % ra.global_position.distance_to(Game.player.global_position))
	Jutsu.j_shintenshin(Kage.raid["allies"][0], ra)
	await wait(2.0)
	var on := 0
	for d in Kage.raid["allies"]:
		if is_instance_valid(d) and d.target == ra:
			on += 1
	ok("ele geçirilen akıncıyı müttefik hedeflemez", on == 0 and ra.team == "player", "hedefleyen=%d taraf=%s müttefik=%d" % [on, ra.team, Kage.raid["allies"].size()])
	ok("ele geçirilme sürerken baskın bitmez", not Kage.raid.is_empty())
	await wait(11.0)
	Game.player.hp = 1e6
	var hp0: float = ra.hp
	var aimed := 0   # hedef değiştirdiği an boş görünebilir: 8 sn boyunca örneklenir
	var free := 0    # müttefik yeniden ele geçirebilir: yalnız kendi tarafındayken sayılır
	for _i in 32:
		await wait(0.25)
		if ra.team == "enemy":
			free += 1
			if ra.target != null:
				aimed += 1
	ok("süre bitince akıncı yine düşman ve dövüş sürer", free >= 8 and ra.hp < hp0 and aimed * 2 >= free, "hasar=%d durum=%s taraf=%s hedefli=%d/%d uzaklık=%d" % [int(hp0 - ra.hp), ra.state, ra.team, aimed, free, int(ra.global_position.distance_to(Game.player.global_position))])
	Kage.raid["t"] = 601.0
	await wait(1.0)
	# baskın: tek akıncı kaldı, savaşı kalıcı bıraktı -> baskın biter, kimse başında beklemez
	Kage.start_raid("iwa")
	var ns: Array = Kage.raid["nodes"]
	for k in range(1, ns.size()):
		ns[k].queue_free()
	await wait(1.0)
	var last = ns[0]
	last.team = "neutral"
	last.target = null
	await wait(2.0)
	ok("savaşı bırakan son akıncı baskını bitirir", Kage.raid.is_empty())
	ok("baskın bitince akıncı köyde kalmaz", not is_instance_valid(last))
	print("SONUC hata=", bad)
	get_tree().quit()
