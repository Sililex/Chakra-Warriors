extends Node
## Klan dersinde öğrenilen Raiden, Sharingan açılınca silinmez (Discord 2026-12-31). Genel kural: öğretilen hiçbir teknik
## sonraki göz açılışında silinmez; Mangekyō listesinde yalnız Mangekyō isteyen teknik bulunur.
var main: Node
var bad := 0

func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout

func _ck(nm: String, ok: bool, extra := "") -> void:
	if not ok:
		bad += 1
	print("RL %s %s %s" % ["OK  " if ok else "HATA", nm, extra])

func _eyes(id: String, style := "") -> void:
	for s in ["sag_goz", "sol_goz"]:
		Gear.grant(Game.profile, id, s, null, null, {"lvl": 3, "origin": "dogustan"})
		if style != "":
			Gear.equipped(Game.profile, s)["ms_style"] = style

func _reset(pr: Dictionary) -> void:
	pr["learned"] = []
	for i in (pr["slots"] as Array).size():
		pr["slots"][i] = ""

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "uchiha", "element": "raiton", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	while main.get("loading") != null:
		await _w(0.5)
	await _w(2.0)
	Hud.close_dialog()
	var pr: Dictionary = Game.profile
	pr["level"] = 40
	pr["elements"] = ["raiton"]
	_eyes("goz_sharingan")
	var ey: Eyes = main.player.combat.modes.eyes
	# 1) bildirilen akış: ders -> V
	var cr := ClanResident.new()
	cr.clan = "uchiha"
	cr.display = "Test Uchiha"
	var got := false
	for i in 40:   # ders rastgele sırayla seçer
		_reset(pr)
		for jid in Data.jutsu:   # yalnız Raiden eksik olsun
			if not String(jid).begins_with("_") and jid != "raiden" and jid in ClanWorld.clan_jutsu_ids("uchiha"):
				pr["learned"].append(jid)
		pr["flags"]["clan_lesson_t"] = 0.0
		cr._lesson()
		if "raiden" in pr["learned"]:
			got = true
			break
	_ck("ders Raiden ogretti", got)
	_ck("yuvada", "raiden" in pr["slots"])
	if ey.active:
		ey.toggle()
	ey.toggle()
	await _w(0.5)
	_ck("Sharingan acik", ey.active)
	_ck("V sonrasi Raiden duruyor", "raiden" in pr["learned"] and "raiden" in pr["slots"])
	# 2) daha önce kaybeden oyuncu: V ile geri gelir
	ey.toggle()
	_reset(pr)
	ey.toggle()
	await _w(0.3)
	_ck("kaybeden oyuncuya geri geldi", "raiden" in pr["learned"])
	# 3) her göz durumunda: öğrenilebilen her teknik göz açılışında kalır
	for st in [["goz_sharingan", ""]] + Eyes.MS_STYLES.keys().map(func(k): return ["goz_mangekyo", k]):
		_eyes(st[0], st[1])
		_reset(pr)
		var ok_l := []
		for jid in Data.jutsu:
			if Data.jutsu[jid] is Dictionary and not String(jid).begins_with("_") and Eyes.ms_tracked(jid) or jid == "raiden":
				if Progress.learn(jid, false):
					ok_l.append(jid)
		Progress.clan_unlocks(false)
		var lost := ok_l.filter(func(j): return not j in pr["learned"])
		_ck("silinen yok %s %s" % st, lost.is_empty() and "raiden" in ok_l, "ogrenilen=%d silinen=%s" % [ok_l.size(), lost])
	# 4) Sharingan'sız Uchiha'ya göz tekniği öğretilmez
	for s in ["sag_goz", "sol_goz"]:
		pr["equip"][s] = 0
	var taught := []
	for i in 25:
		_reset(pr)
		pr["flags"]["clan_lesson_t"] = 0.0
		cr._lesson()
		taught.append_array(pr["learned"])
	_ck("gozsuz derste goz teknigi yok", not Progress.has_eye("sharingan") and taught.filter(func(j): return String(Data.jutsu[j].get("learn", "")).begins_with("eye:")).is_empty(), str(taught.size()))
	# 5) veri kuralı
	var wrong := []
	for k in Eyes.MS_STYLES:
		for j in Eyes.MS_STYLES[k]["jutsu"] + Eyes.MS_STYLES[k]["eyes"]:
			if not String(j).begins_with("@") and not String(Data.jutsu[j].get("learn", "")) in ["eye:mangekyo", "eye:ems"]:
				wrong.append(j)
	_ck("listede yalniz Mangekyo teknikleri", wrong.is_empty(), str(wrong))
	cr.free()
	print("RL BITTI hata=%d" % bad)
	get_tree().quit()
