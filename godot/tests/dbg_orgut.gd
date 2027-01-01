extends Node
## Örgüt derinleştirme (liste 62). IS=kur | is | gonder | ajan | baskin | av | darbe | gun ; AMAC=yohei.. ; TUR=in,avci (boş = amacın hepsi)
var main: Node
var P; var S; var H
var kotu := 0

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _foto(ad: String) -> void:
	for i in 2: await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1920, 1080)
	im.save_jpg("D:/Naruto 3D Game/_tmp/orgut/og_%s.jpg" % ad, 0.9)

func _bak(ad: String, ok: bool, ek := "") -> void:
	if not ok: kotu += 1
	print("OG %s %s %s" % ["tamam" if ok else "KÖTÜ", ad, ek])

func _yazi() -> String:
	return String(Hud.last_dialog).replace("\n", " ").left(260) if Hud.dialog_open() else "-"

func _bas(i := 0) -> void:
	if Hud.dialog_open() and Hud.last_options.size() > i:
		var cb: Callable = Hud.last_options[i]["cb"]
		Hud.close_dialog()
		cb.call()
		await _w(0.4)

func _git(p: Vector3) -> void:
	var pl = Game.player
	p.y = maxf(p.y, Game.ground_height(p.x, p.z))
	pl.global_position = p + Vector3.UP * 0.6
	pl.velocity = Vector3.ZERO

func _yer(a: Array) -> Vector3:
	return Game.from_map(Vector2(float(a[0]), float(a[1])))

func _vur(uzak := 90.0) -> int:
	var n := 0
	for e in get_tree().get_nodes_in_group("fighters"):
		if e is Enemy and is_instance_valid(e) and not e.dead and String(e.team) == "enemy" and e.global_position.distance_to(Game.player.global_position) < uzak:
			e.take_hit({"dmg": float(e.max_hp) * 0.34, "attacker": Game.player, "dir": Vector3.FORWARD, "kind": "light"})
			n += 1
	return n

func _uyeler(n: int) -> void:
	var l: Array = P.candidates()
	if l.size() < n:   # yeni dünyada kaçak az: güçlü ninjalar gerçekten kaçar
		for p in WorldPeople.all().values():
			if l.size() >= n + 3: break
			if WorldPeople.alive(p) and not WorldPeople.is_rogue(p) and int(p["rank"]) >= 2 and int(p["level"]) >= 70 and String(p.get("kage", "")) == "" and String(p["village"]) != Progress.home():
				WorldPeople.defect(p, "test")
				l.append(p)
	for p in l.slice(0, n):
		p["porg"] = true
		(P.D()["members"] as Array).append(String(p["id"]))
	print("OG üyeler ", P.members().map(func(p): return [p["name"], p["level"], p["village"]]))

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "kısa", "rank": 3}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(1.5)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "": await Interiors.inst.exit()
	await _w(1.0)
	P = LazyFx.g("PlayerOrg"); S = LazyFx.g("OrgSefer"); H = LazyFx.g("OrgHayat")
	Game.profile["level"] = 180
	Game.profile["mastery"] = {"ninjutsu": 240.0, "taijutsu": 240.0, "kenjutsu": 240.0, "chakra": 240.0, "dayaniklilik": 240.0}
	Game.profile["story_done"] = true
	Game.profile["ryo"] = 90000
	Cheats.weather = "açık"
	MissionWork.test_auto = true
	Game.world.env.time_of_day = 0.42
	Game.player.max_hp = 90000.0; Game.player.hp = 90000.0
	var am := OS.get_environment("AMAC") if OS.get_environment("AMAC") != "" else "yohei"
	Orgs._defect_apply()
	Hud.close_dialog()
	await _w(1.0)
	P._create(am, "suna" if am == "kakumei" else "", "Kurogane", {"yohei": "kan", "kariudo": "gece", "kakurega": "orman", "kekkei": "altin", "joho": "mor", "kakumei": "kan"}[am])
	P.D()["funds"] = 40000
	_uyeler(5)
	await _w(1.0)
	var is_ := OS.get_environment("IS")
	match is_:
		"kur": await _kur()
		"is": await _is_hepsi()
		"gonder": await _gonder()
		"ajan": await _ajan()
		"baskin": await _baskin()
		"av": await _av()
		"darbe": await _darbe()
		"gun": await _gun()
	print("OG BITTI kötü=", kotu)
	get_tree().quit()

# ---------------------------------------------------------------- kurma, sığınak, konuşma, toplantı, pano
func _iceri() -> void:
	for it in Interact.items:
		if String(it.get("room", "")) == "rogue_hideout":
			_git(it["pos"])
			await _w(0.6)
			Interiors.inst.enter(it)
			await _w(4.5)
			return
	_bak("sığınak kapısı", false)

func _kur() -> void:
	var hp: Vector3 = Orgs.hideout_pos()
	var ms: Array = P.members()
	_bak("ad", String(P.D()["name"]) == "Kurogane")
	for y in H.YAPI: H.yapi_kur(String(y))
	_bak("yapılar", (P.D()["yapi"] as Array).size() == 4, "kasa %d" % int(P.D()["funds"]))
	P.D()["anma"] = ["Tsuruga Kenshin", "Yotsuki Ami", "Hoshino Rei"]
	H.gorev_ver(ms[0], "nobetci"); H.gorev_ver(ms[1], "sifaci"); H.gorev_ver(ms[2], "egitmen")
	P.D()["sagkol"] = String(ms[3]["id"])
	ms[4]["hurt_t"] = Aging.clock() + 3000.0
	_git(hp + Vector3(0, 0, 6))
	await _w(7.0)
	var n: Node3D = Orgs._hideout_node
	_bak("sığınak düğümü", is_instance_valid(n))
	var og := []
	if is_instance_valid(n):
		for c in n.get_children():
			if String(c.name).begins_with("og_") or String(c.scene_file_path).contains("/og_"): og.append([String(c.scene_file_path).get_file(), snappedf(c.global_position.distance_to(hp), 0.1), snappedf(c.global_position.y - Game.ground_height(c.global_position.x, c.global_position.z), 0.01)])
	_bak("avluda sancak + 3 yapı", og.size() == 4, str(og))
	Hud.show_game_hud(false)
	Game.player.visible = false
	var kam := Camera3D.new(); add_child(kam); kam.fov = 60.0; kam.current = true
	var on: Vector3 = Orgs._hideout_node.global_transform.basis.z.normalized()
	for k in [["dis1", on * 34.0 + Vector3.UP * 9.0], ["dis2", on * 26.0 + on.cross(Vector3.UP) * 22.0 + Vector3.UP * 7.0], ["dis3", on * 26.0 - on.cross(Vector3.UP) * 22.0 + Vector3.UP * 7.0], ["dis4", on * 15.0 + Vector3.UP * 3.0]]:
		kam.global_position = hp + k[1]
		kam.global_position.y = maxf(kam.global_position.y, Game.ground_height(kam.global_position.x, kam.global_position.z) + 1.5)
		kam.look_at(hp + Vector3.UP * 3.0 + on * 6.0)
		await _w(1.2)
		await _foto(k[0])
	Game.player.visible = true
	kam.current = false
	Game.player.cam.current = true
	(P.D().get_or_add("rapor", []) as Array).append({"ad": "Kervan sözleşmesi", "ok": true, "kim": [String(ms[1]["name"])], "kasa": 1200, "lider": false})
	P.D()["karar"] = {"tur": "kavga", "a": String(ms[0]["id"]), "b": String(ms[1]["id"])}
	await _iceri()
	_bak("sağ kol karşıladı", Hud.dialog_open(), _yazi())
	await _foto("karsila")
	Hud.close_dialog()
	var I = Interiors.inst
	var kisiler: Array = I.npcs.filter(func(v): return is_instance_valid(v)).map(func(v): return String(v.display_override).split("\n")[0])
	_bak("üyeler içeride", P.members().all(func(p): return String(p["name"]) in kisiler), str(kisiler))
	_bak("[F] konuşma yerleri", Interact.items.filter(func(x): return x.get("kind", "") == "porg_uye").size() == 5)
	kam.current = true
	for k in [["ic_masa", 7.5, 3.2, 8.5, 0.0, 1.0, 14.0], ["ic_ranza", 6.2, 2.4, 9.0, 12.0, 0.8, 13.5], ["ic_anma", 1.8, 2.2, 36.6, 7.0, 1.3, 36.6], ["ic_kapi", 0.0, 2.6, 14.0, -1.6, 1.0, 4.0]]:
		kam.global_position = I.L(k[1], k[2], k[3])
		kam.look_at(I.L(k[4], k[5], k[6]))
		await _w(0.8)
		await _foto(k[0])
	kam.current = false
	Game.player.cam.current = true
	H.konus(String(ms[0]["id"]))
	await _w(0.6)
	_bak("üyeyle konuşma", Hud.dialog_open(), _yazi())
	await _foto("konus")
	Hud.close_dialog()
	# beş mesele, her birinin her seçeneği
	var meseleler := [{"tur": "kavga", "a": String(ms[0]["id"]), "b": String(ms[1]["id"])}, {"tur": "calinti", "a": String(ms[0]["id"]), "miktar": 3000}, {"tur": "aile", "a": String(ms[1]["id"]), "vid": String(ms[1]["village"])}, {"tur": "rakip", "ad": "Tetsu no Kiba", "miktar": 2500}, {"tur": "savas", "vid": "suna", "dusman": "iwa", "miktar": 8000}]
	for i in meseleler.size():
		for sec in 3:
			P.D()["karar"] = (meseleler[i] as Dictionary).duplicate()
			await H.toplanti()
			await _w(0.5)
			var ac: bool = Hud.dialog_open()
			var y0 := _yazi()
			if sec == 0: await _foto("toplanti%d" % i)
			if Hud.last_options.size() <= sec: Hud.close_dialog(); continue
			if meseleler[i]["tur"] == "calinti" and sec == 2: Hud.close_dialog(); continue   # atma ayrı
			await _bas(sec)
			_bak("mesele %s seçenek %d" % [meseleler[i]["tur"], sec], ac and not P.D().has("karar") and Hud.dialog_open(), (y0 + " => " if sec == 0 else "=> ") + _yazi())
			Hud.close_dialog()
	P.D().erase("baskin")
	Hud.show_game_hud(true)
	for t in ["genel", "uye", "gorev", "forma"]:
		LazyFx.g("OrgPanel").open(t)
		await _w(1.6)
		await _foto("pano_" + t)
		Menus.clear()
		ExamUI._resume()
		await _w(0.3)
	await Interiors.inst.exit()
	# ihanet
	var pz: Dictionary = P.members().filter(func(q): return H.huy(q) != "sadik")[0]
	pz["porg_bag"] = 5
	var f0 := int(P.D()["funds"])
	H.gun()
	_bak("küskün üye gitti", not pz.get("porg", false), "kasa %d -> %d hain %s baskın %s" % [f0, int(P.D()["funds"]), P.D().get("hain", "-"), str(P.D().get("baskin", {}))])
	P.D().erase("baskin")

# ---------------------------------------------------------------- seferler: her tür baştan sona
func _oyna(sn: float) -> bool:
	var t0 := Time.get_ticks_msec()
	var onceki := ""
	var foto := {}
	while not Missions.active().is_empty() and Time.get_ticks_msec() - t0 < sn * 1000.0:
		var s: Dictionary = Missions._cur()
		var k: String = Missions._key()
		if k != onceki:
			print("OG   adım ", s.get("kind", ""), " | ", LazyFx.g("Lang").t(String(s.get("text", ""))).left(90))
			onceki = k
		if s.get("night", false): Game.world.env.time_of_day = 0.93
		match String(s.get("kind", "")):
			"goto":
				if Interiors.inst.inside != "": await Interiors.inst.exit(); await _w(1.0)
				_git(_yer(s["at"]))
				await _w(0.8)
			"kill", "defend":
				if s.has("at") and Game.player.global_position.distance_to(_yer(s["at"])) > 40.0:
					_git(_yer(s["at"]) + Vector3(0, 0, 8))
				await _w(1.2)
				if Interiors.inst.inside == "" and not foto.has(k + "in"):   # in içindeyse [F] ile girilir
					var agiz: Array = Interact.items.filter(func(x): return String(x.get("room", "")).begins_with("lair_") and (x["pos"] as Vector3).distance_to(Game.player.global_position) < 60.0)
					if not agiz.is_empty():
						foto[k + "in"] = true
						await Interiors.inst.enter(agiz[0])
						await _w(2.0)
						print("OG     ine girildi: ", Interiors.inst.inside)
				if not foto.has(k):
					foto[k] = true
					await _w(1.6)
					await _foto("is_%s_%d" % [String(S.aktif().get("is", {}).get("tur", "x")), foto.size()])
				_vur()
			"collect", "points", "stealth":
				var L: Array = Interact.items.filter(func(x): return String(x.get("qkey", "")) == Missions._key())
				if L.is_empty():
					if s.has("at"): _git(_yer(s["at"]) + Vector3(2, 0, 2))
					await _w(0.8)
				else:
					_git((L[0]["pos"] as Vector3) + Vector3(0.7, 0, 0.7))
					await _w(0.35)
					Missions.on_interact(L[0])
					await _w(0.3)
					var g := 0.0
					while MissionWork.I().busy_run and g < 20.0:
						await _w(0.2); g += 0.2
					if s.has("guards"): _vur(40.0)
			"talk":
				var id = s.get("npc_id", (s.get("npc", {}) as Dictionary).get("id", ""))
				var n = Missions.npcs.get(id)
				if n == null or not is_instance_valid(n):
					_git(_yer(s["at"]) + Vector3(0, 0, 3)); await _w(1.0)
				else:
					_git(n.global_position + Vector3(0, 0, 1.8)); await _w(0.5)
					n.talk(); await _w(0.6)
					if not foto.has(k):
						foto[k] = true
						print("OG     konuşma: ", _yazi())
						await _foto("is_%s_%d" % [String(S.aktif().get("is", {}).get("tur", "x")), foto.size()])
					for q in 3: await _bas(0)
					Hud.close_dialog()
			"escort":
				var e = Missions.npcs.get(s["npc_id"])
				if is_instance_valid(e) and e.path.size() > 0 and e.path_i < e.path.size():
					e.path_i = mini(e.path_i + maxi(1, int(e.path.size() / 9.0)), e.path.size())
					e.global_position = e.path[mini(e.path_i, e.path.size() - 1)]
					_git(e.global_position + Vector3(2.5, 0, 2))
					await _w(1.0)
					if Missions.st.get("amb", 0) == 1 and not foto.has("pusu"):
						foto["pusu"] = true
						await _w(1.2)
						await _foto("is_kervan_pusu")
					_vur(); await _w(0.4); _vur(); await _w(0.4); _vur()
				await _w(0.6)
		await _w(0.25)
	return Missions.active().is_empty()

func _is_hepsi() -> void:
	var am := String(P.D()["goal"])
	var turler: Array = {"yohei": ["kervan", "savunma", "in"], "kakurega": ["kovalanan", "erzak", "izsilme"], "kekkei": ["kovalanan", "goz", "avci"], "joho": ["belge"], "kakumei": ["bildiri", "kuskun", "depo"], "kariudo": ["iz", "kapan"]}[am]
	if OS.get_environment("TUR") != "": turler = Array(OS.get_environment("TUR").split(","))
	if am == "kariudo": P.D()["hunt"] = String(S.av_adaylari()[0])   # panodaki "Av" seçicisi
	for tur in turler:
		var o := {}
		for d in 14:
			P.D().erase("isler")
			for x in S.isler():
				if String(x["tur"]) == tur: o = x
			if not o.is_empty(): break
			if tur == "kapan" and d == 0: print("OG kapan için iz yok, zorlanıyor")
		if o.is_empty():
			_bak("iş üretildi " + tur, false)
			continue
		print("OG === ", tur, " | ", S.adi(o), " | ", S.yazi(o), " | ", S.bolge(o), " | kasa ", o["kasa"], " ün ", o.get("un", "-"))
		var ids: Array = S.bosta().map(func(p): return String(p["id"])).slice(0, 2)
		var f0 := int(P.D()["funds"]); var u0: int = S.un(); var b0: int = S.bag(WorldPeople.get_p(ids[0])); var n0: int = P.members().size()
		var r: String = S.basina_gec(o, ids)
		_bak("yola çıkıldı", r == "", r)
		if r != "": continue
		await _w(2.0)
		var ek: Array = S._ekip.values().filter(func(e): return is_instance_valid(e))
		_bak("üyeler yanında", ek.size() == 2, str(ek.map(func(e): return snappedf(e.global_position.distance_to(Game.player.global_position), 0.1))))
		var ok: bool = await _oyna(120.0)
		await _w(1.6)
		_bak("bitti " + tur, ok and S.aktif().is_empty(), "kasa %d->%d ün %d->%d bağ %d->%d üye %d->%d kaynak %s" % [f0, int(P.D()["funds"]), u0, S.un(), b0, S.bag(WorldPeople.get_p(ids[0])), n0, P.members().size(), str({"destek": P.D().get("destek", 0), "depo": P.D().get("depo", 0), "iz": P.D().get("iz", []), "kapan": P.D().get("kapan", []), "haber": (P.D().get("haber", []) as Array).size(), "siginan": P.D().get("siginan", []), "icerden": P.D().get("icerden", "")})])
		_bak("ün arttı " + tur, S.un() > u0)
		print("OG son yazı: ", _yazi())
		if Hud.dialog_open(): await _foto("son_" + tur)
		Hud.close_dialog()
		if not Missions.active().is_empty(): Missions.abandon(); await _w(1.0)
		await _w(1.0)

# ---------------------------------------------------------------- takım yollama, iş başında bulma, yaralı sarma
func _gonder() -> void:
	var o: Dictionary = S.isler().filter(func(x): return not String(x["tur"]) in ["kervan"])[0]
	var ids: Array = S.bosta().map(func(p): return String(p["id"])).slice(0, 2)
	print("OG ", S.yolla(o, ids), " yargı ", S.yargi(S.oran(o, ids))[0])
	_bak("yolda", (P.D()["yolda"] as Array).size() == 1)
	var y: Dictionary = P.D()["yolda"][0]
	Game.profile["clock"] = float(y["t0"]) + (float(y["t1"]) - float(y["t0"])) * 0.5
	_git(_yer(o["yer"]) + Vector3(0, 0, 30))
	await _w(5.0)
	var biz: Array = S._ekip.values().filter(func(e): return is_instance_valid(e))
	_bak("takım iş başında", not S._sahne.is_empty() and biz.size() == 2, "düşman %d" % (S._sahne.get("onlar", []) as Array).size())
	for dv in S._sahne.get("onlar", []):   # güçlü takım 9 sn'de bitiriyordu: düşme / sarma adımı da görülsün
		if is_instance_valid(dv): dv.max_hp *= 60.0; dv.hp = dv.max_hp
	await _foto("gonder_dovus")
	await _w(4.0)
	_bak("takım hâlâ sahnede", S._ekip.values().filter(func(e): return is_instance_valid(e)).size() == 2)
	# üye düşsün
	var pid := String(ids[0])
	var e = S._ekip[pid]
	e.take_hit({"dmg": e.max_hp * 3.0, "attacker": null, "dir": Vector3.FORWARD})
	await _w(1.5)
	_bak("üye ölmedi, düştü", S._dusen.has(pid) and is_instance_valid(e) and not e.dead)
	_git(e.global_position + Vector3(1.2, 0, 1.2))
	await _w(1.0)
	await _foto("yarali")
	var it: Array = Interact.items.filter(func(x): return x.get("kind", "") == "porg_sar")
	_bak("[F] yarasını sar", it.size() == 1, String(it[0]["label"]) if it.size() > 0 else "")
	var b0: int = S.bag(WorldPeople.get_p(pid))
	S.sar(pid)
	await _w(0.6)
	_bak("sarıldı", WorldDay.hurt(WorldPeople.get_p(pid)) and S.bag(WorldPeople.get_p(pid)) > b0)
	for i in 14:
		_vur(); await _w(0.5)
		if S._sahne.is_empty(): break
	await _w(1.0)
	_bak("iş takımla bitti", (P.D()["yolda"] as Array).is_empty() and S._sahne.is_empty(), "rapor " + str(P.D().get("rapor", [])))
	# ikinci: üye sarılmazsa ölür, adı duvara
	var o2: Dictionary = S.isler()[0]
	var id2 := String(S.bosta()[0]["id"])
	S.yolla(o2, [id2])
	var y2: Dictionary = P.D()["yolda"][-1]
	Game.profile["clock"] = float(y2["t0"]) + (float(y2["t1"]) - float(y2["t0"])) * 0.5
	_git(_yer(o2["yer"]) + Vector3(0, 0, 30))
	await _w(4.0)
	if S._ekip.has(id2):
		S._ekip[id2].take_hit({"dmg": 1e6, "attacker": null, "dir": Vector3.FORWARD})
		await _w(1.5)
		if S._dusen.has(id2): S._dusen[id2]["t"] = 0.4
		await _w(2.0)
		_bak("sarılmayan öldü", not WorldPeople.alive(WorldPeople.get_p(id2)) and not (P.D().get("anma", []) as Array).is_empty(), str(P.D().get("anma", [])))
	else: _bak("ikinci takım sahnede", false)
	_git(Orgs.hideout_pos()); await _w(3.0)
	# uzaktan sonuç
	P.D()["yolda"] = []
	var o3: Dictionary = S.isler()[0]
	S.yolla(o3, S.bosta().map(func(p): return String(p["id"])).slice(0, 3))
	Game.profile["clock"] = float(P.D()["yolda"][0]["t1"]) + 1.0
	await _w(1.5)
	_bak("uzaktan döndü", (P.D()["yolda"] as Array).is_empty(), str(P.D().get("rapor", [])))

# ---------------------------------------------------------------- ajan
func _ajan() -> void:
	var pid := String(S.bosta()[0]["id"])
	H.ajan_yolla(pid, "suna")
	H.ajan_yolla(String(S.bosta()[1]["id"]), "kusa")
	for i in 3: H.gun()
	print("OG haberler ", (P.D().get("haber", []) as Array).map(func(x): return H.haber_yazi(x)))
	_bak("haber geldi", (P.D().get("haber", []) as Array).size() > 0)
	Orgs.village_pardon("kusa")
	var it: Array = []
	var v: Dictionary = Game.village("kusa")
	_git(Game.from_map(Vector2(v["x"], v["y"])))
	await _w(9.0)
	it = Interact.items.filter(func(x): return x.get("kind", "") == "porg_ajan")
	_bak("ajan köyde duruyor", it.size() == 1)
	if it.size() == 1:
		_git((it[0]["pos"] as Vector3) + Vector3(1.6, 0, 1.0))
		await _w(1.5)
		H.ajan_konus("kusa"); await _w(0.8)
		print("OG ajan: ", _yazi()); await _foto("ajan")
		await _bas(0); print("OG ajan bilgi: ", _yazi()); Hud.close_dialog()
	LazyFx.g("OrgPanel").open("gorev"); await _w(1.5); await _foto("pano_ajan"); Menus.clear(); ExamUI._resume()
	LazyFx.g("OrgPanel").open("genel"); await _w(1.5); await _foto("pano_haber"); Menus.clear(); ExamUI._resume()
	for x in (P.D()["haber"] as Array).duplicate():
		var f0 := int(P.D()["funds"])
		if String(x["tur"]) == "kacak": H.haber_kullan(x); print("OG iz sürüldü takip=", Game.profile.get("track"))
		else: H.haber_sat(x); _bak("haber satıldı", int(P.D()["funds"]) > f0)
	for i in 9: H.gun()
	_bak("ajan yakalandı", P.D()["ajan"]["suna"].get("yakalandi", false))
	var kr: Array = S.isler().filter(func(x): return String(x["tur"]) == "ajan_kurtar")
	_bak("kurtarma işi çıktı", kr.size() > 0)
	if kr.size() > 0:
		S.basina_gec(kr[0], S.bosta().map(func(p): return String(p["id"])).slice(0, 2)); await _w(2.0)
		var ok: bool = await _oyna(90.0); await _w(1.5)
		_bak("ajan kurtarıldı", ok and not (P.D()["ajan"] as Dictionary).has(String(kr[0]["vid"])), str(P.D()["ajan"]))

# ---------------------------------------------------------------- baskın
func _baskin() -> void:
	P.D()["un"] = 80
	P.D()["kin"] = 7
	var hp: Vector3 = Orgs.hideout_pos()
	_git(hp + Vector3(0, 0, 4)); await _w(5.0)
	H._baskin_dogur()
	_bak("baskın haberi", P.D().has("baskin"), str(P.D().get("baskin", {})))
	Hud.close_dialog()
	Game.profile["clock"] = float(P.D()["baskin"]["t"]) + 1.0
	await _w(5.0)
	_bak("kapıda dövüş", not H._baskin.is_empty(), "düşman %d biz %d" % [(H._baskin.get("nodes", []) as Array).size(), (H._baskin.get("biz", []) as Array).size()])
	await _foto("baskin")
	await _w(3.0)
	_bak("üyeler sahnede kaldı", (H._baskin.get("biz", []) as Array).filter(func(e): return is_instance_valid(e)).size() >= 3)
	for i in 20:
		_vur(150.0); await _w(0.5)
		if H._baskin.is_empty(): break
	_bak("baskın püskürtüldü", H._baskin.is_empty() and not P.D().has("baskin"), "ün %d" % S.un())
	P.D()["baskin"] = {"vid": "", "ad": "Tetsu no Kiba", "t": Aging.clock() - 1.0, "n": 5}
	var v: Dictionary = Game.village("kusa")
	_git(Game.from_map(Vector2(v["x"], v["y"] + 600))); await _w(3.0)
	_bak("uzaktan baskın sonucu", not P.D().has("baskin"), "kasa %d" % int(P.D()["funds"]))

# ---------------------------------------------------------------- canavar avı
func _av() -> void:
	var fb: Array = S.av_adaylari()
	print("OG avlanabilen ", fb)
	var bid: String = OS.get_environment("CANAVAR") if OS.get_environment("CANAVAR") != "" else String(fb[0])
	P.D()["hunt"] = bid
	P.D()["iz"] = [bid]; P.D()["kapan"] = [bid]
	var bw: Vector3 = TailedBeasts.where_is(bid)
	var bm := Game.to_map(bw)
	P.D()["kapan_yer"] = [bm.x, bm.y]
	P.D().erase("isler")
	var o: Array = S.isler().filter(func(x): return String(x["tur"]) == "av")
	_bak("av işi çıktı", o.size() == 1, S.yazi(o[0]) if o.size() > 0 else str(S.isler()))
	if o.is_empty(): return
	S.basina_gec(o[0], S.bosta().map(func(p): return String(p["id"])).slice(0, 3))
	_git(bw + Vector3(0, 0, 45)); await _w(9.0)
	var b = TailedBeasts.spawned.get(bid)
	_bak("canavar ininde", is_instance_valid(b))
	if not is_instance_valid(b): return
	Game.player.max_hp = 900000.0; Game.player.hp = 900000.0
	b.take_hit({"dmg": 50.0, "attacker": Game.player, "dir": Vector3.FORWARD})
	await _w(3.0)
	var fx = LazyFx.g("OrgFx")._inst
	_bak("zincirler", is_instance_valid(fx) and fx.mm.visible_instance_count > 20, str(fx.mm.visible_instance_count if is_instance_valid(fx) else 0))
	await _foto("av1"); await _w(2.0); await _foto("av2")
	Hud.show_game_hud(false)
	var kam := Camera3D.new(); add_child(kam); kam.current = true
	kam.global_position = b.global_position + Vector3(40, 26, 40); kam.look_at(b.global_position + Vector3.UP * float(b.height) * 0.4)
	await _w(0.6); await _foto("av3")
	kam.current = false; Game.player.cam.current = true; Hud.show_game_hud(true)
	for i in 30:
		if b.subdued: break
		b.take_hit({"dmg": b.max_hp * 0.1, "attacker": Game.player, "dir": Vector3.FORWARD}); await _w(0.4)
	_bak("canavar yere serildi", b.subdued)
	var l: Array = Interact.items.filter(func(x): return String(x.get("kind", "")).contains("beast") or String(x.get("label", "")).contains("ühür"))
	print("OG mühür seçenekleri ", l.map(func(x): return [x.get("kind"), x.get("label")]))
	TailedBeasts._finish_seal(b, "jar")
	await _w(3.0)
	_bak("av bitti", S.aktif().is_empty(), "ün %d kasa %d durum %s" % [S.un(), int(P.D()["funds"]), TailedBeasts.beast_state(bid)])

# ---------------------------------------------------------------- darbe
func _darbe() -> void:
	P.D()["destek"] = 70
	var kis: Array = WorldPeople.all().values().filter(func(p): return String(p["village"]) == "suna" and WorldPeople.alive(p) and not WorldPeople.is_rogue(p) and int(p["rank"]) >= 3 and String(p.get("kage", "")) == "")
	P.D()["icerden"] = String(kis[0]["id"]) if kis.size() > 0 else ""
	var o: Dictionary = S.darbe_isi()
	o["id"] = "darbe"
	S.basina_gec(o, S.bosta().map(func(p): return String(p["id"])).slice(0, 3))
	_git(_yer(o["yer"]) + Vector3(0, 0, 30)); await _w(9.0)
	_bak("makam önünde savaş", not S._darbe.is_empty(), "muhafız %d" % (S._darbe.get("muhafiz", []) as Array).size())
	await _w(2.0); await _foto("darbe1"); await _w(3.0); await _foto("darbe2")
	var eski := String(Kage.kage_name("suna"))
	for i in 30:
		if S._darbe.is_empty(): break
		_vur(120.0); await _w(0.5)
	await _w(1.0)
	_bak("Kage diz çöktü, makam sorusu", Hud.dialog_open(), _yazi() + " | " + str(Hud.last_options.map(func(x): return x["label"])))
	await _foto("tahta")
	var son := OS.get_environment("SON") == "evlat"
	await _bas(Hud.last_options.size() - 1 if son else 0)
	await _w(1.0)
	_bak("yeni Kage", String(Kage.kage_name("suna")) != eski, "%s -> %s kukla %d ilişki %d" % [eski, Kage.kage_name("suna"), P.puppets().size(), int(LazyFx.g("WorldRelations").rel(Progress.home(), "suna"))])
	await _foto("darbe_son")
	LazyFx.g("OrgPanel").open("gorev"); await _w(1.5); await _foto("pano_hedef"); Menus.clear(); ExamUI._resume()

# ---------------------------------------------------------------- 60 gün: ekonomi, karar sıklığı, ayrılma
func _gun() -> void:
	for am in P.GOALS:
		P.D()["goal"] = am
		P.D()["target"] = "suna" if am == "kakumei" else ""
		P.D()["funds"] = 10000; P.D()["un"] = 0; P.D()["yolda"] = []; P.D().erase("isler"); P.D().erase("baskin"); P.D()["haber"] = []
		while P.members().size() < 5:
			var n0: int = P.members().size()
			_uyeler(1)
			if P.members().size() == n0: break
		for p in P.members(): p["porg_bag"] = 55; p.erase("hurt_t")
		var say := {"karar": 0, "ayrılan": 0, "ölen": 0, "iş": 0, "tamam": 0}
		var n1: int = P.members().size()
		for g in 60:
			for o in S.isler().duplicate():
				if String(o["tur"]) in ["av", "darbe", "kuskun", "iz", "kapan"]: continue
				var bos: Array = S.bosta().map(func(p): return String(p["id"]))
				if bos.size() < 2: break
				if S.oran(o, bos.slice(0, 3)) >= 1.15: S.yolla(o, bos.slice(0, 3)); say["iş"] += 1
			Game.profile["clock"] = Aging.clock() + 300.0
			S._yolda_tick(0.5)
			say["tamam"] += (P.D().get("rapor", []) as Array).filter(func(r): return r["ok"]).size()
			P.D()["rapor"] = []
			H.gun()
			if P.D().has("karar"): say["karar"] += 1; P.D().erase("karar"); P.D()["karar_t"] = Aging.clock() + 900.0
			P.D().erase("baskin")
		print("OG 60 gün ", am, " üye ", n1, "->", P.members().size(), " kasa ", P.D()["funds"], " ün ", S.un(), " rütbe ", S.RK[S.rutbe()], " günlük ücret ", H.ucret(), " ", say, " bağlar ", P.members().map(func(p): return S.bag(p)))
		await get_tree().process_frame
