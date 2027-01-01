extends RefCounted
## Karakterin hayat dökümü (2026-12-31 oyuncu isteği: "Ironman'in sonunda kaç kişi öldürdüğün, kaç saat yaşadığın").
## Sayaçlar profile["ist"] içinde birikir, mirasçıya geçer; Ironman bitince SonEkran gösterir.
static var _son := Vector3.INF
static var _t := 0.0
static var _vuran := {}   # son vuran: {ad, guc, jid, t}


static func d() -> Dictionary:
	if Game.profile.is_empty():
		return {}
	if not Game.profile.get("ist") is Dictionary:
		Game.profile["ist"] = {}
	return Game.profile["ist"]


static func arti(k: String, v := 1.0) -> void:
	var i := d()
	i[k] = float(i.get(k, 0.0)) + v


static func vurdu(dmg: float) -> void:
	var i := d()
	var h := minf(dmg, 1e6)
	i["verdi"] = float(i.get("verdi", 0.0)) + h
	i["en_sert"] = maxf(float(i.get("en_sert", 0.0)), h)


static func yedi(info: Dictionary, dmg: float) -> void:
	arti("yedi", minf(dmg, 1e6))
	var a = info.get("attacker")
	if a != null and is_instance_valid(a) and a is Node3D and a != Game.player:
		_vuran = {"ad": String(a.get("display_name")) if a.get("display_name") != null else "", "guc": int(a.get("level")) if a.get("level") != null else 0,
			"jid": "" if info.get("melee", false) or not a.has_meta("jid") else String(a.get_meta("jid")), "t": Game.now()}


static func atis(jid: String) -> void:
	arti("atis")
	var i := d()
	if not i.get("teknik") is Dictionary:
		i["teknik"] = {}
	i["teknik"][jid] = int(i["teknik"].get(jid, 0)) + 1


static func oldurdu(e: Node) -> void:
	arti("oldurme")
	var i := d()
	if e.has_meta("kage_of"):
		arti("kage")
	if e.has_meta("bingo_id"):
		arti("bingo")
	if e is Enemy and int((e.arch as Dictionary).get("akatsuki", -1)) >= 0:
		arti("akatsuki")
	var g := int(Combat.power_of(e))
	if g > int(i.get("rakip_guc", 0)):
		i["rakip_guc"] = g
		i["rakip_ad"] = String(e.get("display_name")) if e.get("display_name") != null else ""


## Her kare (Game): yürünen yol, en yüksek nokta, görülen köyler
static func adim(dt: float) -> void:
	_t += dt
	if _t < 0.5 or not is_instance_valid(Game.player):
		return
	_t = 0.0
	var p: Vector3 = Game.player.global_position
	var i := d()
	if _son != Vector3.INF:
		var y := Vector2(p.x - _son.x, p.z - _son.z).length()
		if y > 0.3 and y < 60.0:   # daha uzunu ışınlanma / yolculuk
			i["yol"] = float(i.get("yol", 0.0)) + y
	_son = p
	if p.y > 1000.0 or (Interiors.inst and Interiors.inst.inside != ""):
		return   # zihin dünyası, odalar
	if not i.get("koyler") is Dictionary:
		i["koyler"] = {}
	var m := Game.to_map(p)
	for v in Game.world_info.get("villages", []):
		if not i["koyler"].has(v["id"]) and m.distance_to(Vector2(v["x"], v["y"])) < float(v["r"]):
			i["koyler"][v["id"]] = true


## Kişi adındaki unvan ("Hōzuki Kaçak Ninja") seçili dile
static func _ad(s: String) -> String:
	var c := Lang.t(s)
	return c if c != s else s.replace("Kaçak Ninja", Lang.t("Kaçak Ninja"))


static func sure(s: float) -> String:
	var dk := int(s / 60.0)
	return Lang.t("%d sa %d dk") % [int(dk / 60.0), dk % 60] if dk >= 60 else Lang.t("%d dk") % dk


static func sayi(v: float) -> String:   # 1234567 -> 1.234.567
	var s := str(int(v))
	var o := ""
	for k in s.length():
		if k > 0 and (s.length() - k) % 3 == 0:
			o += "," if Lang.is_en() else "."
		o += s[k]
	return o


## Ekranda gösterilecek her şey (kayıt silinmeden önce alınır; dile çevrilmiş hazır yazılar)
static func ozet() -> Dictionary:
	var pr: Dictionary = Game.profile
	var i := d()
	var st: Dictionary = pr.get("stats", {})
	var o := {"ad": String(pr.get("name", "")), "lakap": LazyFx.g("Epithet").text(), "look": (pr.get("look", {}) as Dictionary).duplicate(true),
		"rutbe": Lang.t(Orgs.rank_title()), "koy": String(Game.village(String(pr.get("village", "konoha"))).get("name", "")), "klan": "" if String(pr.get("clan", "")) in ["", "none"] else String(pr["clan"]).capitalize(),
		"guc": int(pr.get("level", 1)), "yas": int(Aging.player_years()), "sure": sure(float(pr.get("oynama_s", 0.0)))}
	o["olum"] = Lang.t("Savaşta düştü.")
	if not _vuran.is_empty() and Game.now() - float(_vuran["t"]) < 20.0 and _vuran["ad"] != "":
		o["olum"] = Lang.t("Son darbe: %s") % _ad(_vuran["ad"])
		if int(_vuran["guc"]) > 0:
			o["olum"] += "  (%s %d)" % [Lang.t("Güç"), int(_vuran["guc"])]
		if Data.jutsu.has(_vuran["jid"]):
			o["olum"] += "  •  " + String(Data.jutsu[_vuran["jid"]].get("name", ""))
	var md: Dictionary = pr.get("missions_done", {})
	var gor := {}
	var top := 0
	for r in ["D", "C", "B", "A", "S"]:
		gor[r] = maxi(int(i.get("gorev_" + r, 0)), int(md.get(r, 0)))   # eski kayıtta sayaç yoktu
		top += int(gor[r])
	var tk: Dictionary = i.get("teknik", {}) if int(i.get("nesil", 0)) > 0 else pr.get("jcast", {})
	var ids: Array = tk.keys().filter(func(k): return Data.jutsu.has(k))
	ids.sort_custom(func(a, b): return int(tk[a]) > int(tk[b]))
	var atis_n := 0
	for k in tk:
		atis_n += int(tk[k])
	var dost := 0
	var cocuk := 0
	var es := ""
	for id in Friends.all():
		var f: Dictionary = Friends.all()[id]
		if String(f.get("status", "")) == "öldü":
			continue
		if f.get("child", false):
			cocuk += 1
		elif int(f.get("bond", 0)) >= 25:
			dost += 1
		if id == Friends.spouse_id():
			es = String(f.get("name", ""))
	var bol: Array = []
	bol.append(["DÖVÜŞ", [["Yendiğin düşman", sayi(maxf(float(i.get("oldurme", 0)), float(st.get("kills", 0))))],
		["En güçlü rakibin", "%s  (%s %d)" % [_ad(i["rakip_ad"]), Lang.t("Güç"), int(i["rakip_guc"])] if String(i.get("rakip_ad", "")) != "" else ""],
		["Devirdiğin Kage", sayi(i.get("kage", 0))], ["Bingo Kitabı avı", sayi(maxf(float(i.get("bingo", 0)), float(st.get("bingo_caught", 0))))], ["Yendiğin Akatsuki", sayi(i.get("akatsuki", 0))],
		["Verdiğin hasar", sayi(i.get("verdi", 0))], ["Yediğin hasar", sayi(i.get("yedi", 0))], ["En sert vuruşun", sayi(i.get("en_sert", 0))]]])
	var tek: Array = [["Bildiğin teknik", sayi((pr.get("learned", []) as Array).size())], ["Attığın teknik", sayi(atis_n)]]
	for k in mini(3, ids.size()):
		tek.append([["En sevdiğin teknik", "İkinci tekniğin", "Üçüncü tekniğin"][k], "%s  ×%s" % [String(Data.jutsu[ids[k]].get("name", "")), sayi(tk[ids[k]])]])
	bol.append(["JUTSU", tek])
	bol.append(["GÖREVLER", [["Tamamlanan görev", sayi(top)], ["D / C / B / A / S", "%d / %d / %d / %d / %d" % [gor["D"], gor["C"], gor["B"], gor["A"], gor["S"]]],
		["Başarısız görev", sayi(i.get("gorev_kotu", 0))], ["Kazandığın Ryō", sayi(i.get("kazanc", 0))], ["Harcadığın Ryō", sayi(i.get("harcama", 0))]]])
	bol.append(["HAYAT", [["Katettiğin yol", "%.1f km" % (float(i.get("yol", 0.0)) / 1000.0)], ["Gördüğün köy", sayi((i.get("koyler", {}) as Dictionary).size())],
		["Yakın dost", sayi(dost)], ["Eşin", es], ["Çocuğun", sayi(cocuk)], ["Süren nesil", sayi(1 + int(i.get("nesil", 0)))]]])
	for b in bol:   # boş kalan satır yazılmaz ("0" öldürme, görev, yol kalır)
		b[1] = (b[1] as Array).filter(func(s): return s[1] != "" and not (s[1] == "0" and s[0] in ["Devirdiğin Kage", "Bingo Kitabı avı", "Yendiğin Akatsuki", "Çocuğun", "Başarısız görev"]))
	o["bolum"] = bol
	var an: Array = LazyFx.g("Journal").entries().filter(func(j): return String(j.get("kind", "")) in ["milestone", "bingo", "rival"])
	o["anilar"] = an.slice(-5).map(func(j): return "%s %d  •  %s" % [Lang.t("Güç"), int(j.get("lv", 1)), Lang.t(String(j.get("text", "")))])
	return o
