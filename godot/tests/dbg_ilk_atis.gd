extends Node
## İlk atış maliyeti nerede: betik derleme / veri okuma / ilk atış / ikinci atış (ms). Menü hazırlığı yapılmış hâlde, çeşitli tekniklerle.
var main: Node
func _w(t: float) -> void: await get_tree().create_timer(t, true, false, true).timeout
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var SWM = preload("res://scripts/combat/shader_warm.gd")
	SWM.start(main)
	while SWM.busy(): await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.15, 0.2, 0.33), "top2": Color(0.15, 0.15, 0.17), "pants": Color(0.15, 0.15, 0.17), "top_style": "ceket", "pants_style": "ninja", "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	Hud.close_dialog()
	for i in 40:
		if Interiors.inst.inside == "" and not Interiors.inst.busy: break
		if not Interiors.inst.busy: Interiors.inst.exit()
		await _w(0.3)
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 0.5, 0))
	var KV = load("res://scripts/combat/fx/katon_v2/kayit.gd")
	var KO = load("res://scripts/combat/fx/katon_v2/ortak.gd")
	var d = preload("res://scripts/actors/dummy.gd").new()
	main.add_child(d)
	await _w(2.0)
	var L := Array(OS.get_environment("ILK").split(",", false))
	if L.is_empty():
		var hep: Array = Data.jutsu.keys().filter(func(k): return Data.jutsu[k] is Dictionary and String(Data.jutsu[k].get("element", "")) in ["katon", "suiton", "fuuton", "doton", "raiton"])
		hep.sort()
		for i in range(0, hep.size(), maxi(1, hep.size() / 26)): L.append(hep[i])
	if OS.get_environment("ILK_HAZIR") != "":
		var enk := 0.0
		for id in L: load("res://scripts/combat/fx/katon_alev.gd").hazirla(id)
		var b := Time.get_ticks_msec()
		while Time.get_ticks_msec() - b < 16000:
			var n := Time.get_ticks_usec()
			await get_tree().process_frame
			var su := (Time.get_ticks_usec() - n) / 1000.0
			if su > 30.0: print("IA   uzun kare %.0f an %d ms su an %s biten %d" % [su, Time.get_ticks_msec() - b, KV._su_an, KV._bitti.size()])
			enk = maxf(enk, su)
		print("IA hazirlik: biten ", KV._bitti.size(), "/", L.size(), " hazirlanirken en uzun kare ", int(enk))
	if OS.get_environment("ILK_HAZIR") == "2": get_tree().quit(); return
	var top := [0.0, 0.0, 0.0, 0.0]
	for id in L:
		pl.global_position = Game.TEST_BAHCE + Vector3(0, 0.5, 0)
		d.global_position = pl.global_position + Vector3(0, 0, -10)
		var t0 := Time.get_ticks_usec()
		var v2: bool = KV.var_mi(id)
		var t1 := Time.get_ticks_usec()
		if v2: KO.yukle(id)
		var t2 := Time.get_ticks_usec()
		await _w(0.1)
		var S := []
		for k in 2:
			pl.hp = pl.max_hp; pl.chakra = 99999.0
			Jutsu.execute(pl, id, d)
			var enk := 0.0
			var son := Time.get_ticks_usec()
			var bas := Time.get_ticks_msec()
			while Time.get_ticks_msec() - bas < 900:
				await get_tree().process_frame
				var n := Time.get_ticks_usec()
				enk = maxf(enk, (n - son) / 1000.0)
				son = n
			S.append(enk)
		print("IA %-34s v2 %s betik %5.1f veri %5.1f ilk kare %5.0f ikinci %5.0f" % [id, v2, (t1 - t0) / 1000.0, (t2 - t1) / 1000.0, S[0], S[1]])
		top[0] += (t1 - t0) / 1000.0; top[1] += (t2 - t1) / 1000.0; top[2] += S[0]; top[3] += S[1]
	print("IA ORT betik %.1f veri %.1f ilk %.1f ikinci %.1f" % top.map(func(x): return x / L.size()))
	get_tree().quit()
