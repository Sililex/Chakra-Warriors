extends Node
## 2026-12-23 Discord: kaçak dost ramencide, Kage affı, chūnin terfisi, bağış sınırı, ortak iş ödülü
var main: Node


func _yaz(ad: String, ok: bool, ek := "") -> void:
	print("KA %s %s %s" % ["GECTI" if ok else "KALDI", ad, ek])


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "shiranui", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	while main.loading != null:
		await get_tree().process_frame
	await get_tree().create_timer(2.0).timeout
	Hud.close_dialog()
	Interiors.inst.exit()
	await get_tree().create_timer(2.5).timeout
	print("KA icerisi [", Interiors.inst.inside, "] konum ", Game.to_map(Game.player.global_position))
	print("KA hafif acilis ", Game.hafif_acilis, " isaret ", FileAccess.file_exists("user://yukleme_yarim.txt"), " isitma bitti ", load("res://scripts/combat/shader_warm.gd").done)
	var rg := RandomNumberGenerator.new()
	rg.seed = 5
	var fark := 0
	var nokta := []
	for i in 6000:
		var v0: Dictionary = Game.world_info["villages"][rg.randi() % Game.world_info["villages"].size()]
		nokta.append(Vector2(float(v0["x"]) + rg.randf_range(-1.3, 1.3) * float(v0["r"]), -(float(v0["y"]) + rg.randf_range(-1.3, 1.3) * float(v0["r"]))))
	var t0 := Time.get_ticks_usec()
	var eski := nokta.map(func(q): return _eski_biome(q.x, q.y))
	var t1 := Time.get_ticks_usec()
	var yeni := nokta.map(func(q): return Game.biome_at(q.x, q.y))
	var t2 := Time.get_ticks_usec()
	for i in nokta.size():
		if eski[i] != yeni[i]:
			fark += 1
	_yaz("arazi sorgusu ayni sonuc", fark == 0, "fark %d, eski/yeni sure %.1f kat" % [fark, float(t1 - t0) / maxf(1.0, t2 - t1)])
	var F = LazyFx.g("Friends")
	var RB = LazyFx.g("RogueBonds")
	var ps: Array = WorldPeople.all().values().filter(func(q): return String(q["village"]) == "konoha" and WorldDay._free(q) and WorldDay.friend_of(String(q["id"])) == "" and not WorldDay.away(q))
	print("KA konoha kisi ", ps.size())
	# 1) dünyadan tanıdık kaçar: köydeki kaydı da kaçak olur
	var p: Dictionary = ps[0]
	var fs: Dictionary = F.all()
	fs["t1"] = _dost(p)
	F.inst()._defect("t1")
	_yaz("kacan dost koyde yasamaz", not WorldDay._free(p) and WorldPeople.is_rogue(p))
	_yaz("kacan dost cizik bantli", F.is_rogue(fs["t1"]) and String(p["look"].get("band_style", "")) == "slashed")
	# 2) Kage affı
	fs["t1"]["bond"] = 50
	_yaz("Kage degilken 50 guvenle af yok", RB.pardon_opts("t1").is_empty())
	var o: Array = []
	Kage.st()
	Game.profile["rank"] = 6
	if true:
		o = RB.pardon_opts("t1") if Kage.is_kage() else []
	print("KA kage mi ", Kage.is_kage(), " secenek ", o.map(func(x): return x["label"]))
	if o.is_empty():
		RB._pardon("t1")
	else:
		o[0]["cb"].call()
	Hud.close_dialog()
	var f1: Dictionary = fs["t1"]
	_yaz("af: dost kacak degil", not F.is_rogue(f1) and String(f1["status"]) == "", str([f1["rogue"], f1["status"], f1["look"].get("band_style", "")]))
	_yaz("af: koyde yeniden yasar", WorldDay._free(p))
	_yaz("af: Bingo kapandi", F.bingo_status("t1") == "pardoned", F.bingo_status("t1"))
	# 3) görev yoluyla af + ortak iş: sonuç gerçekten yazılıyor mu
	fs["t2"] = _dost(ps[1])
	F.inst()._defect("t2")
	Missions._call_hook("RogueBonds.pardon_done", {"fid": "t2"}, true)
	await get_tree().process_frame
	_yaz("af gorevi sonucu yazildi", not F.is_rogue(fs["t2"]))
	fs["t3"] = _dost(ps[2])
	F.inst()._defect("t3")
	var r0 := int(Game.profile["ryo"])
	Missions._call_hook("RogueBonds.job_done", {"fid": "t3", "rogue_job": "soygun", "title": "Kervan Soygunu"}, true)
	await get_tree().process_frame
	Hud.close_dialog()
	_yaz("ortak is parasi geldi", int(Game.profile["ryo"]) > r0, "+%d" % (int(Game.profile["ryo"]) - r0))
	# 4) dünyada kendi kaçan kişi: dost kaydı da kaçak
	fs["t4"] = _dost(ps[3])
	WorldPeople.defect(ps[3], "deneme")
	_yaz("dunyada kacan tanidik dost kaydinda da kacak", String(fs["t4"]["status"]) == "kaçak")
	# 5) kaçak tanıdık köyde görünmez, yemek köy dışında
	fs["t5"] = _dost(ps[4])
	fs["t5"].erase("wid")
	fs["t5"]["rogue"] = true
	fs["t5"]["home"] = [Game.player.global_position.x, Game.player.global_position.y, Game.player.global_position.z]
	for j in ["nöbet", "antrenman", "evde"]:
		fs["t5"]["job"] = j
		var w: Vector3 = F.where("t5")
		_yaz("kacak tanidik koyde degil: " + j, w == Vector3.INF or LazyFx.g("Crime")._village_at(w) == "")
	F.begin_activity("t5", "meal")
	var d: Dictionary = F.inst().act.get("dest", {})
	print("KA yemek hedefi ", d.get("name", "-"), " ", d.get("type", "-"), " uzaklik ", d["pos"].distance_to(Game.player.global_position) if d.has("pos") else -1.0)
	_yaz("kacakla yemek koy disinda", d.is_empty() or LazyFx.g("Crime")._village_at(d["pos"]) == "", str(d.get("name", "yer yok")))
	F.inst().act = {}
	# 6) terfi
	fs["t6"] = _dost(ps[5])
	fs["t6"].merge({"pupil": true, "pupil_lv": 70.0, "rank": 0}, true)
	Hud.close_dialog()
	await get_tree().create_timer(2.5).timeout
	print("KA tik ", F.inst()._active(), " ", F.inst()._wt, " dur ", get_tree().paused, " dost ", F.all().has("t6"), " ayni ", is_same(F.all(), fs))
	_yaz("70 Guc ogrenci Chunin", int(fs["t6"]["rank"]) == 1)
	# 7) eski kayıt: dost kaçak, dünya kaydı köyde kalmış
	fs["t7"] = _dost(ps[6])
	fs["t7"]["status"] = "kaçak"
	fs["t7"]["rogue"] = true
	await get_tree().create_timer(2.5).timeout
	_yaz("eski kayit duzeldi", not WorldDay._free(ps[6]))
	# 8) bağış
	var KI = LazyFx.g("KageInvest")
	Game.profile["ryo"] = 50000
	KI._deposit("x", 15000)
	_yaz("gunde 15 bin bagis", KI.deposit_left() == 0, "kalan %d cep %d" % [KI.deposit_left(), int(Game.profile["ryo"])])
	Hud.close_dialog()
	print("KA BITTI")
	get_tree().quit()


func _dost(p: Dictionary) -> Dictionary:
	return {"name": String(p["name"]), "role": "patrol", "ninja": true, "look": (p["look"] as Dictionary).duplicate(true), "bond": 20, "village": "konoha", "party": false,
		"last_talk": 0.0, "element": "katon", "clan": String(p["clan"]), "eye": [0, 0], "rank": 1, "family": [], "status": "", "log": [], "news": "",
		"title": "Konoha ninjası", "wid": String(p["id"])}


func _eski_biome(x: float, z: float) -> int:
	var m := Vector2(x, -z)
	for v in Game.world_info["villages"]:
		if m.distance_squared_to(Vector2(v["x"], v["y"])) < pow(float(v["r"]) * 0.95, 2.0):
			return int(v.get("ground", 11))
	var px := clampi(int((x - Game.x0) / Game.res), 0, Game.hw - 1)
	var pz := clampi(int((z + Game.y1) / Game.res), 0, Game.hh - 1)
	return int(Game.biome_bytes[(pz * Game.hw + px) * 4])
