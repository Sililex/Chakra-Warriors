extends RefCounted
## Klan ve köy tarihi (2026-12-30 oyuncu önerisi yap8.png): her klana / köye özel, birden çok sonuçlu olaylar (data/tarih.json).
## Dünya saatiyle başlar, haberi HaberAgi ile yayılır. O klanın ya da köyün insanlarıyla konuşan ninja üç yoldan birini seçer, işini yapar;
## sonuç klan bağlılığına, klanlar arası ilişkiye, köyler arası ilişkiye, nüfusa ve üne yazılır. Kimse karışmazsa olay kendi sonucuna varır.
## Her oyunda her olay bir kez; hangisinin ne zaman çıkacağı ve nasıl biteceği o dünyanın kaydına bağlı.
const ILK := 2400.0      # oyunun ilk yılında olay yok
const ARA := 1500.0      # iki olay arası en az (dünya saati)
const OMUR := 3600.0     # karışılmayan olay bu sürede kendi biter

static var _veri: Array = []
static var _t := 0.0


static func L():
	return LazyFx.g("Lang")


static func veri() -> Array:
	if _veri.is_empty():
		_veri = JSON.parse_string(FileAccess.get_file_as_string("res://data/tarih.json"))
	return _veri


static func D() -> Dictionary:
	if not Game.profile.has("tarih"):
		Game.profile["tarih"] = {"acik": {}, "bitti": {}, "sonra": Aging.clock() + ILK * randf_range(0.6, 1.3)}
	return Game.profile["tarih"]


static func _olay(id: String) -> Dictionary:
	for o in veri():
		if String(o["id"]) == id:
			return o
	return {}


static func uygun(o: Dictionary) -> bool:
	var id := String(o["id"])
	var vid := String(o["vid"])
	if D()["acik"].has(id) or D()["bitti"].has(id) or Game.village(vid).is_empty() or LazyFx.g("VillageFall").down(vid) and vid != "uzushio":
		return false
	return String(o["clan"]) == "" or LazyFx.g("ClanFolk").count(vid, String(o["clan"])) > 0


static func tick(dt: float) -> void:
	_t -= dt
	if _t > 0.0 or Game.profile.is_empty():
		return
	_t = 7.0
	var d := D()
	for id in (d["acik"] as Dictionary).keys():
		if String(Missions.active().get("tarih", "")) != id and Aging.clock() > float(d["acik"][id]):
			_kendi(_olay(String(id)))
	if Aging.clock() < float(d["sonra"]) or (d["acik"] as Dictionary).size() >= 2:
		return
	d["sonra"] = Aging.clock() + ARA * randf_range(0.8, 1.6)
	var u := veri().filter(uygun)
	if not u.is_empty():
		baslat(u.pick_random())


static func baslat(o: Dictionary) -> void:
	D()["acik"][String(o["id"])] = Aging.clock() + OMUR
	LazyFx.g("WorldNews").headline("%s: %s" % [WorldPeople.vname(String(o["vid"])), L().t(String(o["b"]))], Color(0.95, 0.8, 0.45))


## Konuşma seçenekleri: olayın geçtiği köyün / klanın insanı
static func secenek(vid: String, clan: String, kim: String) -> Array:
	var out := []
	if Orgs.is_rogue() and vid == Progress.home():
		return out
	for id in D()["acik"]:
		var o := _olay(String(id))
		if o.is_empty() or (String(o["vid"]) != vid and not (String(o["vid"]) == "uzushio" and clan == "uzumaki")) or (clan != "" and String(o["clan"]) != "" and String(o["clan"]) != clan):
			continue
		out.append({"label": L().t("Klanın meselesi: %s" if clan != "" and String(o["clan"]) == clan else "Köyün meselesi: %s") % L().t(String(o["t"])), "cb": func(): _ac(o, kim)})
	return out


static func sans(o: Dictionary, y: Dictionary) -> float:
	var s := 0.75 - float(y["zor"]) * 0.8 + clampf(float(Missions.rep(String(o["vid"]))) / 500.0, -0.2, 0.25) + clampf(float(Game.profile.get("level", 1)) / 600.0, 0.0, 0.3)
	if String(o["clan"]) != "" and String(Game.profile.get("clan", "")) == String(o["clan"]):
		s += 0.12
	return clampf(s, 0.1, 0.95)


static func _ac(o: Dictionary, kim: String) -> void:
	if not Missions.active().is_empty():
		Hud.dialog(kim, L().t(String(o["b"])) + "\n\n" + L().t("Elindeki işi bitir, sonra gel."), [])
		return
	var op := []
	for i in (o["yol"] as Array).size():
		var y: Dictionary = o["yol"][i]
		op.append({"label": L().t("%s (başarı %%%d)") % [L().t(String(y["l"])), int(sans(o, y) * 100.0)], "tip": L().t("Bu yolu seçersen öbürleri kapanır."), "cb": func(): _gorev(o, i, kim)})
	op.append({"label": L().t("Karışmam"), "tip": L().t("Dünya kendi yoluna gider."), "cb": func(): pass})
	Hud.dialog(kim, L().t(String(o["b"])), op)


static func _gorev(o: Dictionary, i: int, kim: String) -> void:
	var y: Dictionary = o["yol"][i]
	var vid := String(o["vid"])
	var ev := "konoha" if vid == "uzushio" else vid
	var M = Missions
	var yer = M._spot(vid, 300, 800)
	var zor: bool = float(y["zor"]) >= 0.4
	var ad := []
	match String(y["m"]):
		"iz":
			ad = [{"kind": "collect", "at": M._near_spot(yer, 60, 90), "item": "ipucu", "n": 3, "spread": 16, "work": "clue", "label": "[F] İzi incele", "clues": ["prints", "ash", "bag"],
					"finds": ["Ayak izleri taze. Birden çok kişi geçmiş.", "Yanık bir kâğıt: üstünde bu işin adı var.", "Köz hâlâ sıcak. Kamp yakında."], "text": "Geride kalan izleri incele (3)."},
				{"kind": "kill", "at": yer, "enemy": "rogue", "n": 4 if zor else 3, "camp": true, "text": "İzlerin gittiği yeri bas."}]
		"koru":
			ad = [{"kind": "kill", "at": M._spot(vid, 120, 320), "enemy": "rogue", "n": 6 if zor else 4, "text": "Gelen grubu durdur."}]
		"soz":
			ad = [{"kind": "talk", "at": M._inside(ev, 0.3, 0.7), "npc": M._npc("tarih_a", "Klan Yaşlısı" if String(o["clan"]) != "" else "Köy Yaşlısı", "civ"), "text": "Birinci tarafı dinle.",
					"say": "Bizi dinleyen ilk kişi sensin. Onlar da dinlerse, biz de susmayı biliriz."},
				{"kind": "talk", "at": M._inside(ev, 0.0, 0.3), "npc": M._npc("tarih_b", "Konsey Sözcüsü", "civ"), "text": "Öbür tarafı dinle ve sözünü söyle.",
					"say": "Kolay bir şey istemiyorsun. Ama kimse ikinci bir mezar kazmak istemiyor. Sözünü duydum."}]
		"kacir":
			var h: Dictionary = M._npc("rehine", "Yolcu", "civ")
			ad = [{"kind": "kill", "at": yer, "enemy": "rogue", "n": 4 if zor else 3, "camp": true, "hostage": h, "text": "Onu tutanları yen."},
				{"kind": "talk", "npc_id": "rehine", "text": "İplerini çöz.", "say": "Geldin... Beni bulacaklarını sanmıştım, seni değil."},
				{"kind": "talk", "at": M._inside(ev, 0.2, 0.6), "npc": M._npc("yakin", "Köy Yaşlısı", "civ"), "followers": true, "text": "Güvenli yere götür (seni takip ediyor).", "say": "Bundan sonrası bizde. Bu iyiliği unutmayız."}]
	M.accept({"title": String(o["t"]), "rank": "A" if zor else "B", "village": ev, "giver": kim, "brief": String(o["b"]), "hook": "Tarih.bitti", "tarih": String(o["id"]), "tarih_yol": i, "steps": ad})


static func bitti(m: Dictionary, ok: bool) -> void:
	var o := _olay(String(m.get("tarih", "")))
	if o.is_empty() or not D()["acik"].has(String(o["id"])):
		return
	if not ok:
		D()["acik"][String(o["id"])] = Aging.clock() + 300.0
		Hud.msg(L().t("Denedin, ama olmadı. Olay artık sensiz yürüyecek."), Color(1, 0.7, 0.55), 6.0)
		return
	var y: Dictionary = o["yol"][clampi(int(m.get("tarih_yol", 0)), 0, 2)]
	var tam: bool = LazyFx.g("Zincir").inat(String(o["id"]), "tarih") < sans(o, y)
	var s: String = L().t(String(y["s"]))
	if not tam:
		s = L().t("Yarım kaldı: %s Yine de kimse tam istediğini almadı.") % s
	_etki(o, y["e"], 1.0 if tam else 0.4, true)
	_kapat(o, String(y["s"]), String(Game.profile.get("name", "")))
	Hud.banner(L().t("TARİH YAZILDI"), s, Color(0.95, 0.8, 0.45))
	LazyFx.g("Journal").add("%s: %s" % [L().t(String(o["t"])), s], "milestone")
	LazyFx.g("HaberAgi").soylenti("gorev_iyi", true)


## Kimse karışmadı: köyün / klanın kendi hâli sonucu belirler (bağlılık yüksekse yumuşak sonuç daha olası)
static func _kendi(o: Dictionary) -> void:
	if o.is_empty():
		return
	var bag := 0.0
	if String(o["clan"]) != "":
		bag = float(LazyFx.g("ClanPolitics").rec(String(o["vid"]), String(o["clan"]))["rel"]) / 100.0
	var a: Dictionary = o["npc"][0]
	var b: Dictionary = o["npc"][1]
	var wb: float = float(b["w"]) * (1.0 + maxf(bag, -0.8))
	var n: Dictionary = b if randf() * (float(a["w"]) + wb) < wb else a
	_etki(o, n["e"], 1.0, false)
	_kapat(o, String(n["s"]), "")
	LazyFx.g("WorldNews").headline("%s: %s" % [WorldPeople.vname(String(o["vid"])), L().t(String(n["s"]))], Color(0.95, 0.8, 0.45))


static func _kapat(o: Dictionary, sonuc: String, kim: String) -> void:
	D()["acik"].erase(String(o["id"]))
	D()["bitti"][String(o["id"])] = {"s": sonuc, "kim": kim, "t": Aging.clock()}
	Game.save_soon()


static func _etki(o: Dictionary, e: Dictionary, k: float, ben: bool) -> void:
	var CP = LazyFx.g("ClanPolitics")
	var vid := String(o["vid"])
	var c := String(o["clan"])
	if c != "":
		if e.has("klan"):
			CP.change(vid, c, int(float(e["klan"]) * k), String(o["t"]))
		if e.has("plan") and k >= 1.0:
			CP.rec(vid, c)["plot"] = 0
		if e.has("nufus"):
			LazyFx.g("ClanFolk").kill(vid, c, int(ceil(LazyFx.g("ClanFolk").count(vid, c) * float(e["nufus"]))), String(o["t"]))
		for b in e.get("bag", []):
			if LazyFx.g("ClanFolk").count(vid, String(b[0])) > 0:
				CP.tie_add(vid, c, String(b[0]), int(float(b[1]) * k))
	for r in e.get("koy", []):
		LazyFx.g("WorldRelations").change(String(r[0]), String(r[1]), int(float(r[2]) * k))
	if int(e.get("kacak", 0)) > 0:   # olay yüzünden köyü terk eden gerçek bir ninja
		var ad := WorldPeople.all().values().filter(func(p): return String(p["village"]) == vid and WorldPeople.alive(p) and not WorldPeople.is_rogue(p) and not p.get("missing", false) and (c == "" or String(p.get("clan", "")) == c))
		if not ad.is_empty():
			WorldPeople.defect(ad.pick_random(), String(o["t"]))
	if not ben:
		return
	if e.has("un"):
		Missions._rep(String(e.get("yer", vid)), int(float(e["un"]) * k))
	if e.has("kotu"):
		Orgs.add_infamy(int(e["kotu"]))
	if e.has("ryo"):
		Progress.add_ryo(int(float(e["ryo"]) * k))
	if e.has("dost") and k >= 1.0 and c != "":
		(Game.profile.get_or_add("flags", {}) as Dictionary)["klan_dostu_" + c] = true


## Köylünün ağzından: burada olup biten eski olay ("" = yok)
static func ani(vid: String) -> String:
	var l := []
	for id in D()["bitti"]:
		var o := _olay(String(id))
		if String(o.get("vid", "")) == vid:
			l.append(L().t("Burada hâlâ %s konuşulur. %s") % [L().t(String(o["t"])), L().t(String(D()["bitti"][id]["s"]))])
	return "" if l.is_empty() else String(l.pick_random())
