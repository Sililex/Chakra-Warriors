extends Node
## Kage makamının işleri (2026-12-25): işi biten sözcü çıkar + sıradaki girer, olayların her seçeneği, cephe, küskün klan, elçi, defter,
## 60 günlük akış, şapkayı devretme. TEST_ALANI=1 yeter. DIL=en -> İngilizce.
var main: Node
var II: Node
var no := 0

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1600, 900)
	im.save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/tokumu/ki_%02d_%s.jpg" % [no, ad]), 0.88)
	no += 1

func _kim() -> Array:
	return II.items.filter(func(i): return String(i["kind"]) in ["petition", "event_talk"]).map(func(i): return "%s:%s" % [i["kind"], i.get("who", i.get("eid"))])

func _bas(i: int) -> void:
	Hud.last_options[i]["cb"].call()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	if OS.get_environment("DIL") != "":
		Game.settings["lang"] = OS.get_environment("DIL"); LazyFx.g("Lang").apply(OS.get_environment("DIL"))
	II = Interiors.inst
	var pr: Dictionary = Game.profile
	pr["rank"] = 6
	pr["level"] = 220
	var pl = Game.player
	pl.rebuild_model()
	var K = Kage
	var k: Dictionary = K.st()
	var CP = LazyFx.g("ClanPolitics")
	var CI = LazyFx.g("ClanIssues")
	var WR = LazyFx.g("WorldRelations")
	var KO = LazyFx.g("KageOffice")
	var v := "konoha"
	k["funds"] = 200000
	k["events"] = []
	var cs: Array = CP.clans_of(v)
	print("KI klanlar ", cs)
	for c in cs.slice(0, 4):
		CI.issues(v, c).clear()
		CI.issues(v, c).append({"id": randi(), "t": "sehit", "since": Aging.clock(), "n": 3, "rep": CI._rep_of(v, c)})
	for t in 40:
		if (k["events"] as Array).size() < 2: K._gen_event()
	print("KI olaylar ", k["events"].map(func(e): return [e["type"], e.get("k", ""), e["son"]]))
	var yer: Vector3 = pl.global_position
	II.enter({"pos": yer, "out": yer, "room": "hokage", "kind": "enter", "vid": v})
	var t := 0.0
	while (II.inside == "" or II.busy) and t < 15.0: await _w(0.3); t += 0.3
	await _w(2.0)
	Hud.close_dialog()
	print("KI içeride ", _kim())
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.fov = 60
	var s: Vector3 = II.office_seat
	cam.global_position = s + Vector3(3.6, 2.6, 1.0)
	cam.look_at(s + Vector3(-0.6, 0.6, -0.0) + Vector3(0, 0, 8.0))
	cam.current = true
	await _w(0.6)
	await _foto("once")
	# 1) sözcü: karar ver -> çıkar, sıradaki girer
	for tur in 3:
		var sira: Array = II.items.filter(func(i): return String(i["kind"]) == ("petition" if tur < 2 else "event_talk"))
		if sira.is_empty(): print("KI sıra boş ", tur); break
		var it: Dictionary = sira[0]
		var npc = it.get("npc")
		var yr: Vector3 = it.get("orig_pos", it["pos"])
		print("KI tur %d kiminle %s npc %s" % [tur, it.get("who", it.get("eid")), npc != null])
		if String(it["kind"]) == "petition": CI.audience(it)
		else: KO.event_talk(int(it["eid"]), it)
		await _w(0.4)
		print("KI soru: ", Hud.last_dialog.replace("\n", " / ").substr(0, 260), " | ", Hud.last_options.map(func(o): return String(o["label"])))
		if tur == 0 or tur == 2:
			pl.cam.current = true; await _w(0.3); await _foto("soru%d" % tur); cam.current = true
		_bas(Hud.last_options.size() - 1 if tur == 1 else 0)
		await _w(0.4)
		print("KI cevap: ", Hud.last_dialog.replace("\n", " / ").substr(0, 200), "  noktalar ", _kim())
		Hud.close_dialog()
		await _w(1.6)
		await _foto("cikis%d" % tur)
		await _w(4.0)
		await _foto("giris%d" % tur)
		await _w(5.0)
		print("KI eski kişi duruyor mu ", is_instance_valid(npc), "  noktalar ", _kim())
		for i in II.items:
			if String(i["kind"]) in ["petition", "event_talk"] and Vector2(i.get("orig_pos", i["pos"]).x - yr.x, i.get("orig_pos", i["pos"]).z - yr.z).length() < 0.3:
				var n2 = i.get("npc")
				print("KI yeni gelen: ", i.get("who", i.get("eid")), " kişi ", n2 != null and is_instance_valid(n2), " yerine uzaklık ", (n2.global_position - yr).length() if n2 != null else -1.0)
		await _foto("sonra%d" % tur)
	# 2) olayların bütün seçenekleri
	for e0 in [["mektup", "devriye"], ["mektup", "sinav"], ["mektup", "parsomen"], ["festival", ""], ["afet", ""], ["baskin", ""], ["istila", ""]]:
		var ev := {"id": 1, "type": e0[0], "k": e0[1], "village": "suna", "v2": "iwa", "title": "Deneme olayı", "text": "", "son": 0}
		for op in KO.options(ev):
			if String(op[0]) == "kabul" and String(e0[0]) in ["baskin", "istila"]: continue
			for sq in k["squads"]: sq["status"] = "hazır"
			ev["id"] = randi()
			(k["events"] as Array).append(ev.duplicate())
			var f0 := int(k["funds"])
			var r0: int = K.relation("suna")
			var i0: int = K.relation("iwa")
			var out: String = K.resolve_event(int(ev["id"]), String(op[0]))
			print("KI olay %s/%s [%s] -> %s  (hazine %+d, suna %+d, iwa %+d)" % [e0[0], e0[1], op[1], out, int(k["funds"]) - f0, K.relation("suna") - r0, K.relation("iwa") - i0])
	# görevdekiler dönsün, raporlar
	for sq in k["squads"]:
		if sq["status"] == "görevde":
			K._finish_job(sq)
			print("KI rapor: ", KO._report_text(sq, sq.get("report", {})).replace("\n", " / "))
			sq.erase("report")
	# 3) süre dolması
	k["events"] = []
	for ty in ["mektup", "festival", "istila"]:
		k["events"].append({"id": randi(), "type": ty, "k": "sinav", "village": "suna", "title": ty, "text": "", "son": int(k["day"]) - 1})
	for sq in k["squads"]: sq["status"] = "hazır"
	K._olay_suresi()
	print("KI süre doldu, kalan olay ", k["events"].size(), "  ", k["log"].slice(0, 3))
	# 4) savaş: cephe
	WR.declare_war(v, "iwa")
	print("KI savaş ", WR.at_war(v, "iwa"))
	for sq in k["squads"]: sq["status"] = "hazır"
	KO.squad_talk(0)
	await _w(0.3)
	print("KI takım seçenekleri ", Hud.last_options.map(func(o): return String(o["label"])))
	await _foto("takim")
	Hud.close_dialog()
	if WR.at_war(v, "iwa"):
		for n in 3:
			K.cepheye(0, "iwa")
			K._finish_job(k["squads"][0])
			print("KI cephe: ", KO._report_text(k["squads"][0], k["squads"][0].get("report", {})).replace("\n", " / "))
			k["squads"][0]["status"] = "hazır"; k["squads"][0].erase("report")
	# 5) küskün klan
	var hangi := ""
	for sq in k["squads"]:
		for mm in sq["members"]:
			if mm.has("cid") and cs.has(String(mm["cid"])): hangi = String(mm["cid"])
	if hangi != "":
		var say := func() -> int:
			var n := 0
			for sq in k["squads"]:
				for mm in sq["members"]:
					if String(mm.get("cid", "")) == hangi: n += 1
			return n
		var n0: int = say.call()
		CP.change(v, hangi, -200, "deneme")
		CP._kus_bak(v, hangi, CP.rec(v, hangi))
		K._ensure_squads()
		print("KI küskün %s: takımlarda %d -> %d, pay %d" % [hangi, n0, say.call(), CP.pay(v, hangi)])
		CP.rec(v, hangi)["rel"] = 20
	# 6) istekler
	for ist in ["vergi", "asker", "baris"]:
		var ck: String = cs[1]
		CP.rec(v, ck)["istek_t"] = -1.0
		CP.rec(v, ck)["rel"] = 30
		print("KI istek ", ist, ": ", CP.istek(v, ck, ist))
	# 7) elçi
	var KS = LazyFx.g("KageSummit")
	for z in [["suna", "hediye"], ["kusa", "dostluk"], ["taki", "himaye"], ["kumo", "ticaret"]]:
		if z[1] == "himaye": WR.change("konoha", "taki", 200)
		KS.send_envoy(z[0], z[1])
		Hud.close_dialog()
	KS._envoy_what("suna"); print("KI elçi yolda: ", Hud.last_dialog); Hud.close_dialog()
	KS._envoy_what("ame"); print("KI ame seçenek: ", Hud.last_options.map(func(o): return String(o["label"]))); Hud.close_dialog()
	for e in KS._dk()["envoys"]:
		e["arrive"] = 0.0; e["back"] = 0.0
	KS._envoy_tick()
	print("KI elçi sonuç: ", k["log"].slice(0, 5))
	print("KI himaye ", WR.sway_of("taki"), "  ticaret+himaye geliri ", K.ticaret_geliri(), "  klan payı ", CP.paylar(v), "  günlük ", K.daily_income())
	# 8) defter sayfaları
	pl.cam.current = true
	for sek in ["koy", "diplomasi", "olay", "klan", "kayit"]:
		LazyFx.g("KageDesk").open(sek)
		await _w(0.5)
		await _foto("defter_" + sek)
		LazyFx.g("Menus").clear()
		ExamUI._resume()
	# 9) 60 gün akış
	var bas := {}
	for c in cs: bas[c] = int(CP.rec(v, c)["rel"])
	var olay := 0
	k["events"] = []
	var g0 := int(k["funds"])
	for gun in 60:
		for n in 4:
			for c in cs: CP._clan_tick(v, c)
		k["t"] = 1.0e6
		K._process(0.016)
		Hud.close_dialog()
		olay += (k["events"] as Array).size()
		if gun % 20 == 19: print("KI gün %d hazine %d olay %d takım %s" % [int(k["day"]), int(k["funds"]), (k["events"] as Array).size(), k["squads"].map(func(q): return [q["status"], q["power"], q["morale"]])])
	print("KI 60 günde bağlılık: ", cs.map(func(c): return "%s %d->%d (hedef %d)" % [c, bas[c], int(CP.rec(v, c)["rel"]), int(CP.hedef(v, c)[0])]))
	print("KI hazine ", g0, " -> ", int(k["funds"]))
	print("KI dertler ", CI.waiting(v).size())
	# 10) rakip aday
	print("KI rakip ", WorldDay.kage_candidate(v).get("name", "?"), " Güç ", WorldDay.kage_candidate(v).get("level", 0))
	# 11) şapkayı devret
	CP.devret_menu(v)
	await _w(0.3)
	print("KI devret: ", Hud.last_dialog, " | ", Hud.last_options.map(func(o): return String(o["label"])))
	await _foto("devret")
	_bas(0)
	await _w(0.6)
	print("KI son söz: ", Hud.last_dialog)
	Hud.close_dialog()
	await _w(6.0)
	print("KI artık Kage mi ", K.is_kage(), "  yeni ", K.kage_name(v), "  içeride ", II.inside)
	cam.global_position = s + Vector3(2.4, 2.2, 5.0)
	cam.look_at(s + Vector3(0, 0.8, 0))
	cam.current = true
	await _w(0.5)
	await _foto("yeni_kage")
	print("KI BITTI")
	get_tree().quit()
