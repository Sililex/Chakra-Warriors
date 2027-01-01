extends Node
## Jōnin dosyası (Tokumu) oyun içi denemesi. MANTIK=1: yalnız kurulum denetimi (bütün köyler, 200 dosya). YOL=tutuk|cift|kac  YANLIS=1: önce yanlış kişi
var main: Node
var V := OS.get_environment("V") if OS.has_environment("V") else "konoha"
var TK

func _process(_d: float) -> void:
	if Game.player != null and is_instance_valid(Game.player) and main != null and main.loading == null:
		Game.player.max_hp = 60000.0
		Game.player.hp = 60000.0

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _foto(ad: String) -> void:
	for i in 3: await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1600, 900)
	im.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/%s_%s.jpg" % [V, ad], 0.9)

func _sec(par: String) -> bool:
	## açık konuşmada yazısı par ile başlayan / içeren düğmeye basar
	for b in Hud.dialog_layer.find_children("*", "Button", true, false):
		var tx := ""
		if b is Button: tx = b.text
		for l in b.find_children("*", "Label", true, false): tx += " " + l.text
		if par in tx and b.visible:
			b.pressed.emit()
			return true
	print("TK DÜĞME YOK: ", par)
	return false

func _dugmeler() -> Array:
	var o := []
	for b in Hud.dialog_layer.find_children("*", "Button", true, false):
		var tx: String = b.text
		for l in b.find_children("*", "Label", true, false): tx += l.text
		if tx.strip_edges() != "": o.append(tx.strip_edges().substr(0, 60))
	return o

func _yazilar() -> String:
	var o := ""
	for l in Hud.dialog_layer.find_children("*", "Label", true, false):
		if l.text.length() > 30: o += l.text.replace("\n", " ") + " | "
	return o.substr(0, 420)

func _bekle_adim(eski: String, sn: float) -> bool:
	var t := 0.0
	while t < sn:
		await _w(0.25)
		t += 0.25
		if Missions.active().is_empty() or Missions._key() != eski: return true
	return false

func _git(p: Vector3) -> void:
	var pl = Game.player
	pl.global_position = Vector3(p.x, Game.ground_height(p.x, p.z) + 0.3, p.z)
	pl.velocity = Vector3.ZERO

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "suiton", "village": V, "hair_style": "kısa", "rank": 3}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	if Interiors.inst != null and Interiors.inst.inside != "":
		await Interiors.inst.exit()
		await _w(4.0)
	Game.profile["rank"] = 3
	Game.profile["level"] = 95
	TK = LazyFx.g("Tokumu")
	if OS.get_environment("MANTIK") == "1":
		await _mantik()
		get_tree().quit()
		return
	await _akis()
	print("TK BITTI")
	get_tree().quit()

func _kacak(vid: String) -> void:
	## örgüt başı olabilecek kaçak yoksa (yeni oyun) birini gerçekten kaçır
	if WorldPeople.all().values().filter(func(p): return TK._bas_olur(p)).size() < 3:
		for p in WorldPeople.all().values():
			if String(p["village"]) == vid and int(p["rank"]) >= 2 and WorldPeople.alive(p) and not WorldPeople.is_rogue(p) and String(p.get("kage", "")) == "":
				WorldPeople.defect(p, "Güç peşinde köyünden kaçtı")
				break

func _mantik() -> void:
	var say := {"kur": 0, "yok": 0, "dosya": 0, "olmadi": 0}
	var kalan3 := {}; var kalan4 := {}; var saclar := {}; var tekli := {}
	for vid in TK.BUYUK:
		print("TK ", vid, " kisi ", TK._kisiler(vid).size(), " dusuk sadakat ", TK._kisiler(vid).filter(func(p): return int(p.get("loyalty", 60)) < 60).size(), " kacak ", WorldPeople.all().values().filter(func(p): return TK._bas_olur(p)).size())
		_kacak(vid)
		for p in TK._kisiler(vid): saclar[TK.sac(p)] = int(saclar.get(TK.sac(p), 0)) + 1
		for i in 40:
			TK.D()["orgs"].clear()
			var o: Dictionary = TK.kur(vid)
			if o.is_empty(): say["yok"] += 1; continue
			say["kur"] += 1
			if not TK.dosya_kur(o): say["olmadi"] += 1; continue
			say["dosya"] += 1
			var d: Dictionary = o["taslak"]
			var L: Array = d["sup"].map(func(id): return WorldPeople.get_p(id))
			for s in d["delil"]: L = L.filter(func(p): return TK.uyar(p, s[0], s[1]))
			kalan3[L.size()] = int(kalan3.get(L.size(), 0)) + 1
			var s1: Array = d["soz"][0]
			L = L.filter(func(p): return TK.uyar(p, s1[0], s1[1]))
			var ok: bool = L.size() == 1 and String(L[0]["id"]) == String(o["kos"])
			var y: Array = d["soz"][1]
			var cel: bool = not TK.uyar(WorldPeople.get_p(String(o["kos"])), y[0], y[1])
			kalan4[[L.size(), ok, cel]] = int(kalan4.get([L.size(), ok, cel], 0)) + 1
	print("TK say ", say, "\nTK uc delilden sonra kalan ", kalan3, "\nTK dogru sozle kalan [kac, dogru, yalan celisiyor] ", kalan4, "\nTK sac ", saclar)
	# 60 gün dünya: örgütler kurulur, iş yapar, başka jōninler çözer
	TK.D()["orgs"].clear()
	Game.profile["rank"] = 1
	var ol0 := WorldPeople.all().values().filter(func(p): return not WorldPeople.alive(p)).size()
	var top := {}
	for g in 120:
		Game.profile["clock"] = float(Game.profile.get("clock", 0.0)) + WorldDay.DAY
		TK.nabiz()
		for o in TK.D()["orgs"]: top[o["id"]] = [o["ad"], o["vid"], o["tur"], o["guc"], (o["olay"] as Array).size()]
		if g % 20 == 0: await get_tree().process_frame
	print("TK 120 gun: kurulan ", top.size(), " suren ", (TK.D()["orgs"] as Array).size(), " olen ", WorldPeople.all().values().filter(func(p): return not WorldPeople.alive(p)).size() - ol0, " hapiste ", WorldPeople.all().values().filter(func(p): return p.has("jailed")).size())
	for k in top: print("TK   ", top[k])

func _akis() -> void:
	var pl = Game.player
	pl.max_hp = 60000.0; pl.hp = 60000.0
	_kacak(V)
	TK.D()["orgs"].clear()
	var o: Dictionary = TK.kur(V)
	await _w(1.0)
	print("TK org ", o["ad"], " ", o["tur"], " lider ", WorldPeople.get_p(o["lider"])["name"], " kostebek ", WorldPeople.get_p(o["kos"])["name"], " olay ", o["olay"])
	Hud.close_dialog()
	var L: Array = Missions.board_missions(V)
	print("TK pano ", L.map(func(m): return [m["rank"], m["title"]]))
	Missions.open_board({"pos": Missions._vpos(V)})
	await _w(1.0)
	await _foto("pano")
	Hud.close_dialog()
	await _w(0.3)
	# 1) olay yeri
	var m1: Dictionary = L.filter(func(m): return m.has("tokumu"))[0]
	Missions.accept(m1)
	await _w(1.5)
	print("TK gorev ", Missions.active()["title"], " adim ", Missions._cur()["text"])
	for i in 3:
		var it := {}
		for x in Interact.items:
			if x.get("kind", "") == "quest" and x.get("qkey", "") == Missions._key(): it = x; break
		if it.is_empty(): print("TK iz yok ", i); break
		_git(it["pos"] + Vector3(0.9, 0, 0.6))
		await _w(1.0)
		var e0 := Missions._key()
		if i == 0: await _foto("iz")
		Missions.on_interact(it)
		var t := 0.0
		await _w(0.4)
		while MissionWork.I().busy_run and t < 20.0:
			await _w(0.25); t += 0.25
		print("TK iz ", i, " sn ", t, " : ", Missions.st.get("n"))
		await _w(1.0)
	await _bekle_adim("x", 0.5)
	await _w(2.0)
	print("TK olay yeri bitti ", Missions.active().is_empty(), " dosya ", TK.acik(o), " | ", _yazilar())
	TK.ac()
	await _w(3.5)
	await _foto("dosya1")
	print("TK dosya dugmeler ", _dugmeler())
	# 2) tanıklar
	_sec("itness")
	await _w(1.5)
	for i in 2:
		if Missions.active().is_empty(): print("TK tanik gorevi yok"); break
		var s: Dictionary = Missions._cur()
		var n = Missions.npcs.get(s["npc"]["id"])
		_git(n.global_position + Vector3(1.6, 0, 0.4))
		await _w(1.2)
		var e1 := Missions._key()
		Missions.on_quest_talk(n)
		await _w(0.8)
		if i == 0: await _foto("tanik")
		print("TK tanik ", n.display, " : ", _yazilar())
		_bas(0)
		await _w(0.6)
		_bas(0)
		await _bekle_adim(e1, 10.0)
		await _w(0.6)
	await _w(1.5)
	print("TK tanik bitti ", TK._g(o, "tanik"), " | ", _yazilar())
	TK.defter(o)
	TK.ac()
	await _w(2.0)
	await _foto("dosya2")
	# 3) yalancıyı yüzüne vur
	var yi := 1
	TK.yuzune_vur(o, yi)
	await _w(0.8)
	print("TK yalanci: ", _yazilar())
	await _foto("yalanci")
	Hud.close_dialog()
	await _w(0.5)
	# 4) kurye
	Game.world.env.time_of_day = 0.93
	Missions.accept(TK.gorev(o, "kurye"))
	await _w(1.0)
	_git(Missions._w(Missions._cur()["at"]))
	var e2 := Missions._key()
	await _bekle_adim(e2, 6.0)
	print("TK kurye adim ", Missions._cur().get("text", ""))
	await _w(1.5)
	var t2 := 0.0
	var foto := false
	while not Missions.active().is_empty() and t2 < 150.0:
		var sus = Missions.st.get("suspect")
		if sus == null or not is_instance_valid(sus): break
		var to: Vector3 = (Missions.st["dest"] - sus.global_position).normalized()
		_git(sus.global_position - to * 34.0)
		pl.lay_low = true
		if t2 > 6.0 and not foto:
			foto = true
			await _foto("kurye")
		await _w(0.4); t2 += 0.4
	pl.lay_low = false
	await _w(2.0)
	print("TK kurye bitti sn ", snappedf(t2, 0.1), " yuva ", o["dosya"]["yuva"], " | ", _yazilar())
	Hud.close_dialog()
	# 5) yüzleşme
	if OS.get_environment("YANLIS") == "1":
		for id in o["dosya"]["sup"]:
			if id != o["kos"]:
				await _yuzles(o, id)
				print("TK YANLIS hak ", o["dosya"]["hak"], " yuva ", o["dosya"]["yuva"], " | ", _yazilar())
				await _foto("yanlis")
				Hud.close_dialog()
				break
	await _yuzles(o, String(o["kos"]))
	print("TK itiraf | ", _yazilar(), " ", _dugmeler())
	await _foto("itiraf")
	var yol := OS.get_environment("YOL") if OS.has_environment("YOL") else "tutuk"
	if yol == "dovus":
		WorldPeople.get_p(o["kos"])["loyalty"] = 5
		seed(4)
	_bas({"tutuk": 0, "dovus": 0, "cift": 1, "kac": 2}[yol])
	await _w(2.5)
	print("TK karar ", yol, " son ", o["dosya"]["son"], " yuva ", o["dosya"]["yuva"], " kostebek durum ", WorldPeople.get_p(o["kos"]).get("status"), " hapis ", WorldPeople.get_p(o["kos"]).has("jailed"), " | ", _yazilar())
	for e in get_tree().get_nodes_in_group("fighters"):
		if e is Enemy and e.has_meta("ct_duel"):
			await _foto("direnis")
			for k in 12:
				if not is_instance_valid(e) or e.dead: break
				e.take_hit({"dmg": e.max_hp * 0.2, "attacker": pl, "dir": Vector3.FORWARD, "kind": "light"})
				await _w(0.5)
			await _w(3.0)
			print("TK direnis sonrasi hapis ", WorldPeople.get_p(o["kos"]).has("jailed"), " durum ", WorldPeople.get_p(o["kos"]).get("status"))
	Hud.close_dialog()
	await _w(0.5)
	TK.ac()
	await _w(1.5)
	await _foto("dosya3")
	Hud.close_dialog()
	# 6) baskın
	Game.world.env.time_of_day = 0.93
	Missions.accept(TK.gorev(o, "baskin"))
	await _w(1.0)
	_git(Missions._w(Missions._cur()["at"]))
	await _bekle_adim(Missions._key(), 8.0)
	print("TK baskin adim ", Missions._cur().get("text", ""), " n ", Missions._cur().get("n"))
	await _w(3.0)
	var at: Array = Missions._cur()["at"]
	var kapi := {}
	for x in Interact.items:
		if String(x.get("room", "")).begins_with("lair_"): kapi = x
	if not kapi.is_empty():
		var dis: Vector3 = (Vector3(kapi["out"]) - Vector3(kapi["pos"])) * Vector3(1, 0, 1)
		_git(Vector3(kapi["pos"]) + dis.normalized() * 15.0)
		pl.facing = atan2(dis.x, dis.z)
		pl.yaw = rad_to_deg(pl.facing)
	await _w(3.0)
	await _foto("yuva")
	print("TK yuva turu ", Missions.st.get("lair"), " kapi ", kapi.get("room", "YOK"), " baslik ", kapi.get("title", ""))
	if not kapi.is_empty():
		await Interiors.inst.enter(kapi)
		await _w(3.0)
		var dl: Array = get_tree().get_nodes_in_group("fighters").filter(func(e): return e is Enemy and not e.dead and e.global_position.distance_to(pl.global_position) < 90.0)
		print("TK icerde ", dl.map(func(e): return [e.display_name if "display_name" in e else e.name, e.get("level"), int(e.max_hp), e.team]))
		print("TK adim n ", Missions._cur().get("n"), " n0 ", Missions._cur().get("n0"), " kume ", get_tree().get_nodes_in_group("fighters").filter(func(e): return e is Enemy and e.get_meta("q", "") == Missions._key()).map(func(e): return [e.display_name, e.dead, e.global_position.distance_to(pl.global_position)]))
		if not dl.is_empty():
			pl.global_position = dl[0].global_position + Vector3(0, 0.3, 11)
			pl.facing = PI
			pl.yaw = 180.0
			await _w(1.0)
			await _foto("yuva_ic")
	var e4 := Missions._key()
	var ld: String = o["lider"]
	for k in 60:
		if Missions.active().is_empty() or Missions._key() != e4: break
		for e in get_tree().get_nodes_in_group("fighters"):
			if e is Enemy and not e.dead and e.get_meta("q", "") == e4:
				pl.hp = pl.max_hp
				e.take_hit({"dmg": e.max_hp * 0.4, "attacker": pl, "dir": Vector3.FORWARD, "kind": "heavy"})
		await _w(0.5)
	print("TK yuva dustu, adim ", Missions._cur().get("text", ""), " lider durum ", WorldPeople.get_p(ld).get("status"))
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
		await _w(2.0)
	if not Missions.active().is_empty():
		_git(Missions._w(Missions._cur()["at"]))
		await _w(3.0)
	print("TK son ", _yazilar(), " ", _dugmeler())
	await _foto("son")
	var ry := int(Game.profile["ryo"])
	_bas(1)
	await _w(1.0)
	print("TK defter satildi ryo ", int(Game.profile["ryo"]) - ry, " orglar ", TK.D()["orgs"].size(), " cozulen ", TK.D()["cozulen"], " kok ", TK.D()["kok"])

func _bas(i: int) -> void:
	var L := []
	for b in Hud.dialog_layer.find_children("*", "Button", true, false):
		if b.visible: L.append(b)
	if i < L.size(): L[i].pressed.emit()
	else: print("TK BUTON YOK ", i, " ", L.size())

func _yuzles(o: Dictionary, id: String) -> void:
	Missions.accept(TK.gorev(o, "yuzles", id))
	await _w(1.5)
	var n = Missions.npcs.get("supheli")
	_git(n.global_position + Vector3(1.6, 0, 0.4))
	await _w(1.2)
	var e := Missions._key()
	Missions.on_quest_talk(n)
	await _w(0.8)
	print("TK yuzles ", n.display, " ", _yazilar())
	await _foto("yuzles")
	_bas(0)
	await _w(0.6)
	print("TK cevap ", _yazilar())
	_bas(0)
	await _bekle_adim(e, 10.0)
	await _w(1.2)
