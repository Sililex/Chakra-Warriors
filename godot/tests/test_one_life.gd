extends Node
## Tek kişi tek hayat (Discord fix2.png): mezar taşında adı yazan kişi köyde eşiyle gezmez. Çıktı "OL ..." + ol_*.png
var main: Node
var bad := 0


func ck(nm: String, ok: bool, extra = "") -> void:
	if not ok:
		bad += 1
	print("OL %s %s %s" % ["TAMAM" if ok else "HATA", nm, str(extra)])


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _person(nm: String, fem: bool, clan: String) -> Dictionary:
	var p = WorldPeople.new_person("konoha", 1, clan)
	p["female"] = fem
	p["name"] = nm
	p["look"] = WorldPeople._make_look(p)
	Aging.set_years(p, 25.0)
	return p


func _wed(a: Dictionary, b: Dictionary) -> void:
	a["spouse"] = b["id"]
	b["spouse"] = a["id"]


## Mezarlıktaki çiftin tanışılmamış / tanışılmış hâli: kayıttaki tanıdık (wid isteğe bağlı)
func _friend(p: Dictionary, link: bool) -> String:
	var F = LazyFx.g("Friends")
	var id: String = F._make_friend(String(p["name"]), String(p["clan"]), WorldPeople.look_of(p), 20, "x")
	F.all()[id]["village"] = "konoha"
	F.all()[id]["look"]["gender"] = "f" if p["female"] else "m"
	if link:
		WorldDay.fill_from(F.all()[id], p)
	return id


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "top": Color(0.9, 0.45, 0.12), "eye": Color(0.2, 0.4, 0.9), "skin": Color(0.96, 0.8, 0.66), "age": "adult"}
	await main._start_new_game()
	await _w(8.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		Interiors.inst.exit()
		await _w(3.0)
	var F = LazyFx.g("Friends")
	var WK = LazyFx.g("WorldKin")
	var CF = LazyFx.g("ClanFolk")
	var pl = main.player
	# adlar benzersiz
	var seen := {}
	var dup := 0
	for p in WorldPeople.all().values():
		dup += int(seen.has(p["name"]))
		seen[p["name"]] = true
	ck("dunya adlari benzersiz", dup == 0, "%d kisi, %d tekrar" % [seen.size(), dup])

	# 1) ekrandaki hata: gezen evli çift, biri uzakta ölür
	var kanta := _person("Hyūga Kanta", false, "hyuga")
	var momo := _person("Hyūga Momo", true, "hyuga")
	_wed(kanta, momo)
	var fk := _friend(kanta, true)
	var fm := _friend(momo, true)
	var twin := _friend(momo, true)
	WK.start_walk(kanta, momo, "konoha", Missions.open_ground(pl.global_position + pl.face_dir() * 7.0, 10.0))
	for i in 60:
		await _w(0.25)
		if WorldDay.staged(String(kanta["id"])) != null and WorldDay.staged(String(momo["id"])) != null:
			break
	ck("once ikisi geziyor", WorldDay.staged(String(momo["id"])) != null)
	await main.shot("ol_1_once")
	LazyFx.g("KinDrama").slain_far(fm, "Bir görevde öldü")
	await _w(2.5)
	ck("dunya kaydi da oldu", not WorldPeople.alive(momo))
	ck("esi dul", String(kanta["spouse"]) == "" and kanta.get("widow", false) and kanta.get("grief", false))
	ck("gezen Momo sahneden cekildi", WorldDay.staged(String(momo["id"])) == null)
	ck("ikinci kayit da olu, tasi yok", F.all()[twin]["status"] == "öldü" and not twin in Graveyard.dead_of("konoha") and fm in Graveyard.dead_of("konoha"))
	var again := false
	for i in 300:
		for q in WK.couple_in("konoha"):
			again = again or String(q["id"]) == String(momo["id"])
	ck("300 gezi seciminde Momo yok", not again)
	ck("Kanta'nin aile kaydinda olu", (F.all()[fk]["family"] as Array).any(func(m): return m["name"] == "Hyūga Momo" and not m["alive"]), F.all()[fk]["family"])
	await main.shot("ol_2_sonra")

	# 2) eski kayıt: bağ yok, tanıdık çoktan gömülü, dünyadaki hâlâ evli
	var h2 := _person("Nara Testo", false, "nara")
	var w2 := _person("Nara Testa", true, "nara")
	_wed(h2, w2)
	var f2 := _friend(w2, false)
	F.all()[f2]["status"] = "öldü"
	F.all()[f2]["buried"] = true
	F.all()[f2]["died_t"] = 1.0
	F.all()[f2]["epitaph"] = "Huzur içinde uyu"
	await _w(1.5)
	ck("eski kayit: adindan bulundu", not WorldPeople.alive(w2) and String(h2["spouse"]) == "" and String(F.all()[f2]["wid"]) == String(w2["id"]))

	# 3) bağı belli ölünün adaşı ölmez, ad değiştirir
	var a3 := _person("Nara Adas", false, "nara")
	var b3 := _person("Nara Adas", false, "nara")
	var f3 := _friend(a3, true)
	LazyFx.g("KinDrama").died_far(f3, "Bir görevde öldü")
	await _w(1.5)
	ck("adas yasiyor, adi baska", not WorldPeople.alive(a3) and WorldPeople.alive(b3) and b3["name"] != "Nara Adas", b3["name"])

	# 4) yol takımı: tanışınca bağ kurulur, eski takım kaydı onarılır
	var AT = load("res://scripts/world/ambient_teams.gd")
	var p4 := _person("Deneme Yolcu", false, "")
	var person := {"name": p4["name"], "rank": 1, "look": p4["look"], "fid": "", "wid": p4["id"]}
	var f4: String = F.add_person(String(p4["name"]), WorldPeople.look_of(p4), 1, "patrol", "konoha", pl.global_position, "X takımı")
	Game.profile["vteams"] = Game.profile.get("vteams", {})
	Game.profile["vteams"]["zz"] = [{"people": [{"name": "?", "fid": f4, "wid": p4["id"]}]}]
	Game.profile.erase("team_wid_v1")
	await _w(1.5)
	ck("eski yol tanisikligi baglandi", F.all()[f4].get("wid", "") == p4["id"])
	ck("ikinci kayit acilmaz", AT._fid(person) == f4)
	Game.profile["vteams"].erase("zz")

	# 5) klan sakini
	var mem: Array = CF.members("konoha", "nara")
	var m5: Dictionary = mem.filter(func(m): return CF.years(m) > 20.0)[0]
	var f5: String = F._make_friend(CF.pname(m5, "nara"), "nara", {"gender": "f" if m5["f"] else "m"}, 10, "x")
	F.all()[f5]["village"] = "konoha"
	F.all()[f5]["cf"] = ["konoha", "nara", m5["id"]]
	LazyFx.g("KinDrama").died_far(f5, "Bir görevde öldü")
	await _w(1.5)
	ck("klan nufusunda da oldu", m5.get("d", false) and not CF.members("konoha", "nara").any(func(m): return m["id"] == m5["id"]))

	# 6) kayıttan dönünce de (JSON) tutar
	var js = JSON.parse_string(JSON.stringify(F.all()[fm]))
	ck("kayit alani yazilir", js["wdead"] == true and js["wid"] == momo["id"])

	# 7) mezarlık: adlı taş + yas tutan eş aynı taşın başında
	Hud.close_dialog()
	F.all()[fm]["buried"] = true
	F.all()[fm]["died_t"] = 2.0
	F.all()[fm]["epitaph"] = "Gölgesi köyü korumaya devam ediyor"
	for q in WorldPeople.all().values():
		if q["id"] != kanta["id"]:
			q["grief"] = false
	var gp: Vector3 = Graveyard.pos_of("konoha")
	pl.respawn(gp + Vector3(0, 1.0, 7.5))
	var fr: Node = null
	for n in get_tree().root.find_children("*", "", true, false):
		if n is Friends:
			fr = n
	fr._rebuild_grave("konoha")
	await _w(9.0)
	var gy = fr.graves.get("konoha")
	ck("mezarlik kuruldu", is_instance_valid(gy))
	if is_instance_valid(gy):
		var st = gy.stones.get(String(momo["id"]))
		ck("Momo'nun adli tasi", st is Vector3)
		var mo = WK.mourner
		ck("yas tutan Kanta o tasin basinda", is_instance_valid(mo) and is_instance_valid(mo.a) and mo.pa["id"] == kanta["id"] and mo.a.global_position.distance_to(gy.global_position + st) < 2.5)
		var labels: Array = gy.find_children("*", "Label3D", true, false).filter(func(l): return l.is_visible_in_tree() and "Hyūga Momo" in l.text)
		ck("tek tas", labels.size() == 1, labels.size())
		var cam := Camera3D.new()
		main.add_child(cam)
		var at: Vector3 = gy.global_position + st
		for k in 2:
			cam.global_position = at + Vector3(3.0 if k == 0 else -3.2, 2.0, 4.0)
			cam.look_at(at + Vector3.UP * 0.9)
			cam.current = true
			await _w(0.5)
			await main.shot("ol_3_mezar%d" % k)
		cam.current = false
		cam.queue_free()

	# 8) dirilme: iki kayıt birden, evlilik sürer, taş kalkar
	F.revive(fm)
	ck("dirildi", WorldPeople.alive(momo) and String(F.all()[fm]["status"]) == "" and String(kanta["spouse"]) == String(momo["id"]) and not kanta.has("widow"))
	F.all()[twin].erase("twin")
	F.all().erase(twin)
	await _w(8.0)
	ck("dirilince olu kalmadi", WorldPeople.alive(momo) and String(F.all()[fm]["status"]) == "")
	gy = fr.graves.get("konoha")
	ck("dirilenin tasi kalkti", is_instance_valid(gy) and not gy.stones.has(String(momo["id"])))

	# 9) oyuncunun elinden (gerçek dövüş ölümü): iki kayıt + öç
	var e = Enemy.new()
	e.setup(F.arch(F.all()[fm]))
	e.set_meta("friend_id", fm)
	main.add_child(e)
	e.global_position = pl.global_position + Vector3(4, 1, 0)
	await _w(0.5)
	e.die({"attacker": pl, "dmg": 10.0})
	await _w(1.6)
	ck("elinle oldurdun: dunya kaydi", not WorldPeople.alive(momo) and momo.get("slain_by_player", false) and String(kanta.get("vendetta", "")) == "Hyūga Momo")
	print("OL BITTI hata=%d" % bad)
	get_tree().quit()
