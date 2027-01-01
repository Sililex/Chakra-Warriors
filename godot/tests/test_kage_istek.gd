extends Node
## Kage masası görev talepleri (2026-12-23 Discord): S birikip listeyi tıkamıyor, D ve C hep var.
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true).timeout
func _yaz(ad: String, ok: bool, ek := "") -> void:
	print("KI ", "GECTI " if ok else "KALDI ", ad, " ", ek)
func _say(rq: Array) -> String:
	var o := {}
	for r in rq:
		o[r["rank"]] = int(o.get(r["rank"], 0)) + 1
	return str(o)
func _eski(rq: Array) -> void:
	while rq.size() < 5:
		var r = ["D", "C", "C", "B", "B", "A", "S"].pick_random()
		rq.append({"id": randi(), "rank": r, "diff": int(Kage.RANK_POWER[r] * randf_range(0.85, 1.2)), "pay": 1, "days": 1})
func _oyna(yeni: bool) -> Array:   # 60 gün: her hazır takıma %50 üstü şansı olan en iyi iş verilir
	var k = Kage.st()
	k["requests"] = []
	var bos := 0
	var zor := 0
	var enaz := 99
	for g in 60:
		k["day"] = int(k["day"]) + 1
		if yeni: Kage._gen_requests()
		else: _eski(k["requests"])
		enaz = mini(enaz, k["requests"].filter(func(r): return r["rank"] in ["D", "C"]).size())
		zor += k["requests"].filter(func(r): return r["rank"] == "S").size()
		var verildi := 0
		for sq in k["squads"]:
			var uy: Array = k["requests"].filter(func(r): return Kage.success_chance(sq, r) >= 0.5)
			if uy.is_empty():
				continue
			uy.sort_custom(func(a, b): return int(a["diff"]) > int(b["diff"]))
			k["requests"].erase(uy[0])
			verildi += 1
		if verildi == 0:
			bos += 1
	return [bos, zor / 60.0, enaz]
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.2, 0.3), "bottom": Color(0.1, 0.15, 0.3), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	Game.profile["rank"] = 6
	var k = Kage.st()
	Kage._ensure_squads()
	print("KI takim gucleri ", k["squads"].map(func(s): return s["power"]))
	var e := _oyna(false)
	var y := _oyna(true)
	print("KI eski: is verilemeyen gun %d/60, ortalama S %.1f, en az D+C %d" % e)
	_yaz("60 gun", y[0] == 0 and y[2] >= 4, "is verilemeyen gun %d/60, ortalama S %.1f, en az D+C %d" % y)
	# tikanmis eski kayit
	k["requests"] = []
	for i in 5:
		k["requests"].append({"id": randi(), "rank": "S", "title": "Savaş önleme müzakeresi", "client": "Daimyō Sarayı", "pay": 140000, "diff": 200, "days": 3})
	for g in 3:
		k["day"] = int(k["day"]) + 1
		Kage._gen_requests()
		print("KI tikali kayit gun ", g + 1, " ", _say(k["requests"]))
	_yaz("tikali eski kayit acildi", k["requests"].filter(func(r): return r["rank"] in ["D", "C"]).size() >= 4 and k["requests"].filter(func(r): return r["rank"] == "S" and not r.has("son")).is_empty())
	# lidere emir: konusurken gun donup istek dusse de emir gecerli
	var O = LazyFx.g("KageOffice")
	O.squad_talk(0)
	await _w(0.3)
	var op: Array = Hud.last_options
	_yaz("lider butun istekleri sunuyor", op.size() == k["requests"].size(), "%d secenek" % op.size())
	await _w(1.0)
	get_viewport().get_texture().get_image().save_png("res://../_tmp/discord23/lider.png")
	k["requests"] = []
	op[0]["cb"].call()
	_yaz("emir gecerli", k["squads"][0]["status"] == "görevde", String(k["squads"][0]["job"].get("title", "")))
	Hud.close_dialog()
	Kage._gen_requests()
	LazyFx.g("KageDesk").open("gorev")
	await _w(1.2)
	get_viewport().get_texture().get_image().save_png("res://../_tmp/discord23/masa.png")
	print("KI BITTI")
	get_tree().quit()
