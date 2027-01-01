class_name GeninSquad
extends Node
## Genin takımı: takım sınavındaki iki arkadaş + jōnin hoca kalıcı takımın olur (profil "squad").
## Üçü de Friends kaydıdır (sq_m0 / sq_m1 / sq_sensei): bağ, sohbet, hediye, antrenman; rütbe atlar, evlenir, ölebilirler.
## Görevleri hoca alır: önce 2 D-rank, sonra D ya da C (seçersin). Uzun süre görev almazsan hoca seni bulur. Hoca bir buluşma yeri söyler;
## oraya gidince takım toplanır ve görev başlar, görev bitince dağılırlar (köyde kendi hayatlarına döner, Friends ziyaretleriyle görünürler).
## Chūnin Sınavı'na da bu iki arkadaşla girersin (Exams.spawn_teammates squad'dan okur). Chūnin olunca takım dağılır.
## Hocanın yanında [F]: "Bizimle gelin" / "Köyde bekleyin".

const RETURN_T := 45.0
const Uye := preload("res://scripts/actors/takim_uyesi.gd")
const Isi := preload("res://scripts/core/takim_isi.gd")
const TD := preload("res://scripts/core/takim_duzen.gd")
const BULUSMA := "Takım buluşması"
const ARA_GUN := 2.0        # bu kadar gün görev almazsan hoca seni köyde bulur
const FAR = 155.0
const LOST = 165.0
const MOVING_STEPS = ["escort", "chase", "babysit"]
const FIGHT_STEPS = ["kill", "defend", "boss", "stealth"]
const ELS := ["katon", "suiton", "fuuton", "doton", "raiton"]

var members: Array = []    # [{"node": Enemy, "key": "m0"|"m1"|"sensei", "down": float}]
var t := 0.0
var visiting = 0.0
var asked = false
var leaving = []
var objective = Vector3.INF
var meet_wait = 0.0
var calm_t = 0.0
var fight_at = Vector3.ZERO
var meet_checked = false
var waiting = false
var wait_t = 0.0
var waited_at = Vector3.INF
var waited_for = null
var crew = Isi.new()
var helping = false
var watch_line = 0.0
var watch_at = Vector3.ZERO
var brief_t = 0.0
var _sakin_t := 0.0
var _tod := -1.0


static func pr() -> Dictionary:
	return Game.profile


static func data() -> Dictionary:
	var p = pr()
	if p.is_empty():
		return {}
	var sq: Dictionary = p.get("squad", {})
	if not sq.is_empty() and not LazyFx.g("Friends").all().has("sq_sensei"):
		register_friends()   # eski kayıt: takım kalıcı dost olarak kaydolur
	return sq


static func _c(a) -> Color:
	return Color(float(a[0]), float(a[1]), float(a[2])) if a is Array and a.size() >= 3 else Color(0.3, 0.3, 0.3)


static func _a(c: Color) -> Array:
	return [snappedf(c.r, 0.01), snappedf(c.g, 0.01), snappedf(c.b, 0.01)]


## Takımı bir kez kur (Zil Testi başlarken ya da eski kayıtta Genin iken)
## Yetim başlangıcı (Amegakure): takımın iki üyesi zaten yanındaki yetim arkadaşlar (turuncu saçlı oğlan, mavi saçlı kız);
## genin takımına ayrıca iki yabancı eklenmez (2026-12-02 kullanıcı: "4 kişi oluyoruz saçma"). Sıra: lider oğlan, kız.
static func orphan_fids() -> Array:
	var out := []
	var o: Dictionary = pr().get("orphans", {})
	var F = LazyFx.g("Friends")
	for wkey in ["lead", "girl"]:
		var wid := String(o.get(wkey, ""))
		for id in F.all():
			var f = F.all()[id]
			if f is Dictionary and f.get("orphan_mate", false) and String(f.get("wid", "")) == wid and wid != "":
				out.append(String(id))
	return out


static func _orphan_mates(fids: Array) -> Array:
	var F = LazyFx.g("Friends")
	var mates := []
	for id in fids:
		var f: Dictionary = F.all()[id]
		var lk: Dictionary = F.look_of(f)
		mates.append({"name": String(f.get("name", "")).split(" ")[-1], "gender": String(lk.get("gender", "m")), "hair_style": String(lk.get("hair_style", "kısa")),
			"hair": _a(lk.get("hair", Color(0.3, 0.2, 0.12))), "top": _a(lk.get("top", Color(0.3, 0.3, 0.34))), "element": String(f.get("element", "suiton")),
			"medic": mates.size() == 1, "clan": ""})
	return mates


static func ensure_formed() -> Dictionary:
	var p = pr()
	if p.is_empty():
		return {}
	if p.has("squad"):
		var sq0: Dictionary = p["squad"]
		if bool(p.get("orphan_start", false)) and not sq0.get("orphan", false):
			var of0 := orphan_fids()
			if of0.size() == 2:   # eski kayıt: yetimin takımına iki yabancı eklenmişti -> yerlerine yetim arkadaşlar
				for k in ["m0", "m1"]:
					LazyFx.g("Friends").all().erase("sq_" + k)
				sq0["mates"] = _orphan_mates(of0)
				sq0["orphan"] = true
				sq0["ofid"] = of0
		return sq0
	# her oyunda farklı takım: isimler üretilir (Chūnin sınavı adaylarıyla aynı üretici), cinsiyet ve saç rastgele
	var rng = RandomNumberGenerator.new()
	rng.randomize()
	var hs_m = ["diken", "kısa", "kase", "dağınık", "geriye"]
	var hs_f = ["uzun", "atkuyruğu", "topuz", "kısa", "kase"]
	var names = []
	for i in 2:
		var fem = rng.randf() < 0.5
		names.append([ChuninExam.gen_name(fem, rng).split(" ")[-1], "f" if fem else "m", (hs_f if fem else hs_m)[rng.randi() % 5]])
	var hairs = [Color(0.3, 0.2, 0.12), Color(0.08, 0.08, 0.1), Color(0.95, 0.8, 0.25), Color(0.75, 0.25, 0.15), Color(0.9, 0.55, 0.7), Color(0.2, 0.3, 0.6), Color(0.85, 0.85, 0.88)]
	hairs.shuffle()
	var tops = [Color(0.3, 0.45, 0.35), Color(0.6, 0.25, 0.2), Color(0.2, 0.3, 0.55), Color(0.85, 0.55, 0.2), Color(0.45, 0.3, 0.55), Color(0.2, 0.2, 0.22)]
	tops.shuffle()
	# takım dengesi: arkadaşlar oyuncudan farklı doğalar taşır
	var mine: Array = p.get("elements", ["katon"])
	var others = ELS.filter(func(e): return not e in mine)
	others.shuffle()
	var mates = []
	var ofids: Array = orphan_fids() if bool(p.get("orphan_start", false)) else []
	# köyün gerçek klanları (dünya verisi Data.clans "villages"): her arkadaş bir ihtimalle klanlı doğar — Uchiha, Hyūga, Nara...
	var home = Progress.home()
	var vclans: Array = Data.clans.keys().filter(func(c): return c != "none" and home in (Data.clans[c] as Dictionary).get("villages", []) and not WorldPeople.clan_extinct(String(c), home))
	for i in 2:
		var nm: Array = names[i]
		var m = {"name": nm[0], "gender": nm[1], "hair_style": nm[2], "hair": _a(hairs[i]), "top": _a(tops[i]), "element": others[i % others.size()], "medic": i == 1, "clan": ""}
		if not vclans.is_empty() and rng.randf() < 0.4:
			var c: String = vclans[rng.randi() % vclans.size()]
			m["clan"] = c
			var el = String(ClanWorld.MAIN_EL.get(c, ""))
			if el != "":
				m["element"] = el
			var ch: Array = ClanWorld.LOOK.get(c, {}).get("hair", [])
			if not ch.is_empty():
				m["hair"] = _a(ch[rng.randi() % ch.size()])
		mates.append(m)
	var hi = Progress.home_info()
	var s_fem = rng.randf() < 0.35   # kanon: Kurenai gibi kadın jōnin hocalar da var
	var sensei = {"name": "%s-sensei" % ChuninExam.gen_name(s_fem, rng).split(" ")[-1], "gender": "f" if s_fem else "m", "hair": _a(hairs[2]),
		"hair_style": (hs_f if s_fem else ["diken", "kısa", "geriye", "dağınık"])[rng.randi() % 4], "element": ELS.pick_random()}
	p["squad"] = {"mates": mates, "sensei": sensei, "state": "active", "follow": true}
	if ofids.size() == 2:
		p["squad"]["mates"] = _orphan_mates(ofids)
		p["squad"]["orphan"] = true
		p["squad"]["ofid"] = ofids
	register_friends()
	return p["squad"]


## Takımın jōnin hocasının adı (her oyunda üretilir; çan sınavı ve diyaloglar bunu kullanır)
static func sensei_name() -> String:
	var sq = ensure_formed()
	return String(sq.get("sensei", {}).get("name", Progress.home_info().get("s2", "Sensei")))


## Hocanın görünüşü (çan sınavındaki hoca da aynı kişi)
static func dress_sensei(L: Dictionary) -> void:
	var s: Dictionary = ensure_formed().get("sensei", {})
	if s.is_empty():
		return
	L["gender"] = String(s.get("gender", "m"))
	L["hair"] = _c(s["hair"])
	L["hair_style"] = s["hair_style"]


## Takım üyesinin Friends kimliği
static func fid(key: String) -> String:
	if key != "sensei":
		var sq: Dictionary = pr().get("squad", {}) if not pr().is_empty() else {}
		var of: Array = sq.get("ofid", [])
		if sq.get("orphan", false) and of.size() == 2:
			return String(of[int(key.substr(1))])   # yetim takımı: üyeler yetim arkadaşların kendi kaydı
	return "sq_sensei" if key == "sensei" else "sq_" + key


## Takımı Friends'e kalıcı karakter olarak kaydet (eski kayıtlar da ilk erişimde kaydolur)
static func register_friends() -> void:
	var p = pr()
	var sq: Dictionary = p.get("squad", {})
	if sq.is_empty():
		return
	var fs = LazyFx.g("Friends").all()
	for key in ["m0", "m1", "sensei"]:
		var id = fid(key)
		if fs.has(id):
			continue
		var a: Dictionary = sensei_arch(45) if key == "sensei" else mate_arch(int(key.substr(1)), 6)
		var lk: Dictionary = (a["look"] as Dictionary).duplicate()
		lk.erase("age")
		var female = String(lk.get("gender", "m")) == "f"
		var nm = _name_of_static(key)
		var rank = 2 if key == "sensei" else 0
		fs[id] = {"name": nm, "role": "teacher" if key == "sensei" else "spar", "ninja": true, "look": LazyFx.g("Friends")._ser(lk), "bond": 10 if key == "sensei" else 20,
			"village": Progress.home(), "party": false, "last_talk": 0.0, "element": String((sq["sensei"] if key == "sensei" else sq["mates"][int(key.substr(1))]).get("element", ELS[absi(hash(key)) % ELS.size()])),
			"clan": "" if key == "sensei" else String(sq["mates"][int(key.substr(1))].get("clan", "")),
			"eye": [0, 0] if key == "sensei" else [int(ClanWorld.EYE_KIND.get(String(sq["mates"][int(key.substr(1))].get("clan", "")), 0)), 1], "rank": rank, "family": LazyFx.g("Friends")._family("", female, rank), "status": "", "log": [], "news": "",
			"title": "Jōnin hocan" if key == "sensei" else "Takım arkadaşın", "squad_key": key}


## Ölen takım arkadaşı gözlü bir klandansa ve aranız iyiyse (yakınlık >= 30) yanında ölürken bir gözünü sana bırakır.
## Göz kavanoza konur; nakil hastanede (Eyes / EyeSurgery sistemi). Bir arkadaş yalnız bir kez.
func _bequeath_eye(id: String, node) -> void:
	var f: Dictionary = LazyFx.g("Friends").all().get(id, {})
	if f.is_empty() or f.get("eye_given", false):
		return
	var ek = int(ClanWorld.EYE_KIND.get(String(f.get("clan", "")), 0))
	if ek <= 0 or LazyFx.g("Friends").closeness(id) < 30:
		return
	var pl = Game.player
	if pl == null or (is_instance_valid(node) and node is Node3D and (node as Node3D).global_position.distance_to(pl.global_position) > 40.0):
		return
	var gid = {1: "goz_sharingan", 2: "goz_byakugan", 3: "goz_ketsuryugan"}.get(ek, "")
	if gid == "":
		return
	f["eye_given"] = true
	var lvl = clampi(1 + int(pr().get("level", 1)) / 25, 1, 3)
	LazyFx.g("Gear").grant(pr(), gid, "", null, null, {"lvl": lvl, "origin": "nakil", "from": String(f.get("name", ""))})
	Hud.dialog(String(f.get("name", "")), "Gözüm... al onu. Ben göremeyeceğim ama sen... benim yerime gör.", [])
	Hud.msg("%s gözünü sana bıraktı — Tab > Gözler > Saklanan Gözler; nakil hastanede." % String(f.get("name", "")), Color(1, 0.55, 0.55), 7.0)


static func _name_of_static(key: String) -> String:
	var sq = pr().get("squad", {})
	if key == "sensei":
		return String(sq["sensei"]["name"])
	return String(sq["mates"][int(key.substr(1))]["name"])


## Üye yaşıyor ve köyde mi (ölü / uzun görevde / kaçak değil)
static func alive_here(key: String) -> bool:
	var f: Dictionary = LazyFx.g("Friends").all().get(fid(key), {})
	return f.is_empty() or String(f.get("status", "")) == ""


## Görev bitti (ya da bırakıldı): takım dağılır, herkes kendi hayatına döner
func _mission_tick() -> void:
	var sq = data()
	if not sq.get("on_mission", false):
		return
	if not Missions.active().is_empty():
		return
	sq["on_mission"] = false
	sq["missions"] = int(sq.get("missions", 0)) + 1
	for key in ["m0", "m1", "sensei"]:
		if LazyFx.g("Friends").all().has(fid(key)):
			LazyFx.g("Friends").add_bond(fid(key), 4, true, true)   # birlikte görev: bağ güçlenir
	Hud.msg("Görev bitti, takım dağıldı. %s: \"İyi iş çıkardınız. Yeni bir iş olunca size haber veririm.\"" % String(sq["sensei"]["name"]), Color(0.6, 1.0, 0.7), 5.0)
	if int(sq["missions"]) == 2:
		Hud.msg("Hocan artık C-rank görevler alacak.", Color(1, 0.85, 0.5), 5.0)


## Sınav/Zil Testi için takım arkadaşı arketipi (i: 0 / 1)
static func mate_arch(i: int, level: int) -> Dictionary:
	var sq = ensure_formed()
	var m: Dictionary = sq["mates"][i % 2]
	var a = Enemy.archetype("genin_rival", i)
	a["no_clan"] = true
	var mclan = String(m.get("clan", ""))
	var hi = Progress.home_info()
	a["name"] = "%s (takım)" % m["name"]
	a["respawn"] = false
	a["hp"] = 220.0 + level * 14.0
	a["level"] = level
	a["power"] = 0.9 + level * 0.01
	a["xp"] = 0
	a["ryo"] = 0
	a["element"] = m["element"]
	var auto = Enemy.auto_jutsu("genin_rival", String(m["element"]), level)
	if mclan != "":
		# klanlı arkadaş: klanının teknikleri (oyuncuyla aynı veri) + doğasından bir teknik
		a.erase("no_clan")
		a["clan"] = mclan
		var js: Array = ClanWorld.clan_jutsu(mclan, level, 3)
		for x in auto.slice(0, 1):
			if not x in js:
				js.append(x)
		if not js.is_empty():
			a["jutsu"] = js
	elif not auto.is_empty():
		a["jutsu"] = auto
		a["auto_jutsu"] = auto.duplicate()
		a["auto_lv"] = level
	var L: Dictionary = a["look"]
	L["keep_hair"] = true   # takım arkadaşı: her çağrıda aynı saç
	L["gender"] = m["gender"]
	L["hair_style"] = m["hair_style"]
	L["hair"] = _c(m["hair"])
	L["top"] = _c(m["top"])
	L["band"] = hi["band"]
	L["village"] = Progress.home()
	L["age"] = Aging.player_stage()   # takım arkadaşları seninle aynı yaşta (Genin = genç)
	return a


static func sensei_arch(level: int) -> Dictionary:
	var sq = ensure_formed()
	var s: Dictionary = sq["sensei"]
	var hi = Progress.home_info()
	var a = Enemy.archetype("rogue", 0)
	a["no_clan"] = true
	a["name"] = "%s (hoca)" % s["name"]
	a["respawn"] = false
	a["hp"] = 900.0 + level * 30.0
	a["level"] = level
	a["power"] = 0.75   # jōnin hoca öğrencilerinin işini elinden almaz: destekler
	a["xp"] = 0
	a["ryo"] = 0
	a["guard"] = 0.55
	a["sub"] = 0.45
	a["aggr"] = 0.45
	a["element"] = s["element"]
	var arts = sensei_arts()
	var own = arts.filter(func(j): return String(Data.jutsu.get(j, {}).get("category", "")) == "ninjutsu")
	if not own.is_empty():
		a["jutsu"] = own.slice(maxi(0, own.size() - 4))   # savaşta kendi tekniklerini kullanır (öğrettikleri gözünün önünde)
	var L: Dictionary = a["look"]
	L["keep_hair"] = true   # takım arkadaşı: her çağrıda aynı saç
	L["gender"] = String(s.get("gender", "m"))
	L["hair"] = _c(s["hair"])
	L["hair_style"] = s["hair_style"]
	L["band_style"] = "head"
	L["band"] = hi["band"]
	L["village"] = Progress.home()
	LazyFx.g("Outfits").village_set(L, Progress.home())
	return a


## Chūnin olunca: hoca vedalaşır, takım dağılır
static func disband() -> void:
	var sq = data()
	if sq.is_empty() or sq.get("state", "") == "disbanded":
		return
	sq["state"] = "disbanded"
	var s = String(sq["sensei"]["name"])
	var a = String(sq["mates"][0]["name"])
	var b = String(sq["mates"][1]["name"])
	Hud.dialog(s, "Chūnin yeleğin yakışmış. Artık kendi takımını yönetecek, kendi kararlarını vereceksin. %s ve %s de kendi yollarına gidecek; ama takım bir kez kurulunca hiç bozulmaz. Bir gün yine aynı görevde buluşuruz." % [a, b], [])


## Köyden kaçınca takım bozulur: kaçağın peşinden gelmezler
static func on_defect() -> void:
	var sq = data()
	if sq.is_empty() or sq.get("state", "") != "active":
		return
	sq["state"] = "broken"
	Hud.msg("%s ve %s seni durdurmaya çalıştı ama yolunu seçtin. Artık bir takımın yok." % [sq["mates"][0]["name"], sq["mates"][1]["name"]], Color(1, 0.55, 0.5), 6.0)


## Affedilince hâlâ Genin'sen takımın geri döner
static func on_pardon() -> void:
	var sq = data()
	if sq.is_empty() or sq.get("state", "") != "broken":
		return
	if int(pr().get("rank", 0)) != 1:
		sq["state"] = "disbanded"
		return
	sq["state"] = "active"
	sq["follow"] = true
	Hud.dialog(String(sq["sensei"]["name"]), "Köyün kapısında %s ve %s bekliyordu; senden hiç vazgeçmediler. Takımın hâlâ burada. Hadi, bir görev bizi bekliyor." % [sq["mates"][0]["name"], sq["mates"][1]["name"]], [])


## Hocanın uğraması için geçen oyun günleri (uykuyla atlanan saatler dahil), kayıtta squad içinde
func _gun_say(step: float) -> void:
	if Game.world == null or Game.world.get("env") == null:
		return
	_sakin_t += step
	var tod := float(Game.world.env.time_of_day)
	if _tod >= 0.0:
		var d := fposmod(tod - _tod, 1.0)
		if d < 0.999:
			var sq: Dictionary = pr().get("squad", {})
			sq["bos_gun"] = float(sq.get("bos_gun", ARA_GUN)) + d
			sq["ugrama_gun"] = float(sq.get("ugrama_gun", ARA_GUN)) + d
	_tod = tod


func _gorev_bitti() -> void:
	pr()["squad"]["bos_gun"] = 0.0
	pr()["squad"]["ugrama_gun"] = 0.0


func _ugradi() -> void:
	pr()["squad"]["ugrama_gun"] = 0.0


func _ugrama_vakti() -> bool:
	var sq: Dictionary = pr().get("squad", {})
	return _sakin_t > 45.0 and float(sq.get("bos_gun", 0.0)) >= ARA_GUN and float(sq.get("ugrama_gun", 0.0)) >= ARA_GUN


static func _bizim_isaret() -> bool:
	var w = Game.profile.get("waypoint")
	return w is Array and w.size() > 3 and String(w[3]).begins_with(BULUSMA)


func _despawn_all() -> void:
	visiting = 0.0
	crew.stop()
	for m in members:
		var n = m.get("node")
		if n != null and is_instance_valid(n):
			n.queue_free()
	members.clear()


# ---- Choosing a mission ----

static func request_mission() -> void:
	var sq = data()
	if sq.is_empty() or not alive_here("sensei"):
		Hud.msg("Hocan şu an köyde değil.", Color(1, 0.7, 0.4))
		return
	var name_s = String(sq["sensei"]["name"])
	if not Missions.active().is_empty() or sq.has("pending"):
		Hud.dialog(name_s, "Önce elimizdeki işi bitirelim.", [])
		return
	offer(name_s, "")


static func offer(name_s, hello):
	var sq = data()
	var done = int(sq.get("missions", 0))
	var jobs = []
	for r in (["D"] if done < 2 else ["D", "C"]):
		for sp in LazyFx.g("MissionGen").specs(Progress.home(), [r], 3):
			var m = Missions._from_spec(Progress.home(), sp)
			if not m.is_empty():
				jobs.append(m)
				break
	if jobs.is_empty():
		Hud.dialog(name_s, "Bugün masada bize uygun bir iş yok. Yarın tekrar sor.", [])
		return
	var txt = hello + (Lang.t("Görev masasında bize iki iş var. Hangisini istersin?") if jobs.size() > 1 else Lang.t("Bize bir iş aldım."))
	var opts = []
	for m in jobs:
		var title = Lang.t(String(m["title"]))
		txt += "\n\n[%s-rank] %s: %s" % [m["rank"], title, Lang.t(String(m["brief"]))]
		opts.append({"label": "[%s-rank] %s" % [m["rank"], title], "cb": agree.bind(m)})
	opts.append({"label": "Bu sefer yokum", "cb": decline})
	Hud.dialog(name_s, txt, opts)


static func decline():
	var s = Engine.get_main_loop().current_scene.get_node_or_null("Actors/GeninSquad")
	if s != null and s.has_method("end_visit"): s.end_visit()
	Hud.msg("%s başını salladı: \"Peki. Ama takım seni bekler, unutma.\"" % sensei_name(), Color(0.85, 0.85, 0.9))


static func agree(m):
	var sq = data()
	m["squad"] = true
	var at = pick_meeting()
	sq["pending"] = m
	sq["meet"] = [at.x, at.y, at.z]
	sq["follow"] = true
	Game.profile["waypoint"] = [at.x, at.y, at.z, BULUSMA, "keep"]
	Game.profile["track"] = "waypoint"
	var s = Engine.get_main_loop().current_scene.get_node_or_null("Actors/GeninSquad")
	if s != null and s.has_method("start_meeting"): s.start_meeting()
	Hud.msg("%s: \"Güzel. İşaretlediğim yerde buluşalım.\"" % sensei_name(), Color(0.6, 1.0, 0.7), 5.0)

# ---- Places ----

static func village_info():
	return Game.village(Progress.home())


static func in_village(p):
	var v = village_info()
	return not v.is_empty() and Game.to_map(p).distance_to(Vector2(float(v["x"]), float(v["y"]))) < float(v.get("r", 300))

# Open sky, dry ground and no building or hollow rock around the point.

static func outdoors(q):
	if Game.world == null or not Game.world.is_inside_tree(): return true
	var g = Game.ground_height(q.x, q.z)
	if g > Game.terrain_height(q.x, q.z) + 0.3: return false
	var ray = PhysicsRayQueryParameters3D.create(Vector3(q.x, g + 250.0, q.z), Vector3(q.x, g - 0.5, q.z), 1)
	var h = Game.world.get_world_3d().direct_space_state.intersect_ray(ray)
	return h.is_empty() or h["position"].y < g + 1.0


static func flat_gap(a, b):
	return Vector2(a.x - b.x, a.z - b.z).length()

# Sometimes around the corner, sometimes across the village, sometimes at the gate.

static func pick_meeting():
	var pl = Game.player.global_position
	var roll = randf()
	if roll < 0.2:
		var q = gate_spot(pl)
		if q != null: return q
	if not in_village(pl) or roll > 0.75: return spot(null, 0.1, 0.8)
	if roll < 0.45: return spot(pl, 25.0, 70.0)
	return spot(pl, 70.0, 300.0)

# Around a point (distances in meters), or anywhere in the village (fractions of its size).

static func spot(from, near, far):
	var v = village_info()
	var c = Game.from_map(Vector2(float(v["x"]), float(v["y"])))
	var r = float(v.get("r", 300))
	for i in 80:
		var a = randf() * TAU
		var reach = randf_range(near, far) if from != null else r * randf_range(near, far)
		var p = (from if from != null else c) + Vector3(cos(a), 0, sin(a)) * reach
		if Vector2(p.x - c.x, p.z - c.z).length() > r * 0.88: continue
		var q = Missions.open_ground(p, 10.0)
		if flat_gap(q, p) < 35.0 and outdoors(q): return q
	return Exams.find_point(["training"])

# Just inside the village gate that is closest to the player.

static func gate_spot(pl):
	var v = village_info()
	var wall = Game.CRAG_WALLS.get(v.get("id", ""))
	var r = float(v.get("r", 300))
	if wall != null: r = r * float(wall[0]) - float(wall[1])
	var best = null
	for g in v.get("gates", []):
		var way = Vector2(sin(deg_to_rad(float(g))), cos(deg_to_rad(float(g))))
		var p = Game.from_map(Vector2(float(v["x"]), float(v["y"])) + way * (r - 24.0))
		var q = Missions.open_ground(p, 10.0)
		if flat_gap(q, p) > 30.0 or not outdoors(q): continue
		if best == null or q.distance_to(pl) < best.distance_to(pl): best = q
	return best

# A spot to walk in from, away from the camera when possible.

func entry(around, rmin, rmax):
	var cam = get_viewport().get_camera_3d()
	var pp = Game.player.global_position
	var best = around
	var score = -INF
	for i in 16:
		var a = TAU * i / 16.0 + randf() * 0.3
		var q = Missions.open_ground(around + Vector3(cos(a), 0, sin(a)) * randf_range(rmin, rmax), 6.0)
		if not outdoors(q): continue
		var s = randf() * 5.0 - absf(q.distance_to(around) - rmin) * 0.1
		if cam == null or not cam.is_position_in_frustum(q + Vector3.UP): s += 40.0
		elif not LazyFx.g("NpcNav").ray_clear(Game.player, pp + Vector3.UP, q): s += 30.0
		s += minf(q.distance_to(pp), 60.0) * 0.5
		if s > score:
			score = s
			best = q
	return best

# ---- Bodies ----

func make(key, at):
	var lv = int(pr().get("level", 1))
	var a
	if key == "sensei":
		var srk = int(LazyFx.g("Friends").all().get(fid("sensei"), {}).get("rank", 2))
		a = sensei_arch(clampi(lv + 25 + (srk - 2) * 10, 40, 95))
	else: a = mate_arch(int(key.substr(1)), maxi(5, lv - 1 + randi_range(0, 2)))
	var e = Uye.new()
	e.setup(a)
	e.team = "player"
	e.set_meta("teammate", true)
	e.set_meta("respawn", false)
	e.set_meta("friend_id", fid(key))
	get_tree().current_scene.add_child(e)
	var mc = String(a.get("clan", ""))
	if mc != "": ClanWorld.after_spawn_enemy(e, mc, int(a.get("level", 10)))
	if e.nameplate: e.nameplate.modulate = Color(0.55, 1.0, 0.6) if key != "sensei" else Color(0.6, 0.85, 1.0)
	e.global_position = at
	e.home = at
	e.wander_to = at
	return e


## Bu tanıdık şu an görevdeki takımda mı (bedenini bu takım yürütür; Friends.on_duty)
func holds(id: String) -> bool:
	if members.any(func(m): return fid(m["key"]) == id and alive(m["node"])):
		return true
	var sq: Dictionary = pr().get("squad", {})
	return sq.get("on_mission", false) and bool(sq.get("follow", true)) and int(pr().get("rank", 0)) == 1 and String(sq.get("state", "active")) == "active" \
		and not busy_elsewhere() and keys().any(func(k): return fid(k) == id)


func _spawn(key: String) -> Node:
	var pl = Game.player
	var q = pl.global_position - pl.face_dir() * 5.0 + Vector3(randf_range(-3, 3), 0, randf_range(-3, 3))
	q.y = Game.jutsu_floor_at(q).y
	FX.smoke_puff(q + Vector3.UP, 0.8, 10)
	return make(key, q)

# The village also shows the team living their own lives. Avoid seeing them twice.

func borrow(key):
	var f = LazyFx.g("Friends").all().get(fid(key), {})
	if f.is_empty(): return null
	var until = Time.get_unix_time_from_system() + 20.0
	if float(f.get("away", 0.0)) < until: f["away"] = until
	var at = null
	for n in get_tree().get_nodes_in_group("talkers"):
		if String(n.get_meta("friend_id", "")) == fid(key) and not n.is_queued_for_deletion() and not n.has_meta("talimde"):
			at = n.global_position
			n.queue_free()
	return at


func keys():
	var out = []
	var orphan = bool(pr().get("squad", {}).get("orphan", false))
	for k in ["m0", "m1", "sensei"]:
		if orphan and k != "sensei": continue
		if alive_here(k): out.append(k)
	return out


func member(key):
	for m in members:
		if m["key"] == key: return m
	var m = {"key": key, "node": null, "down": 0.0}
	members.append(m)
	return m


func alive(n):
	return n != null and is_instance_valid(n) and not n.is_dead()


func free_leaving():
	for l in leaving:
		if is_instance_valid(l["node"]): l["node"].queue_free()
	leaving.clear()


func walk_away(n, key = ""):
	if not alive(n): return
	n.unpose()
	var away = n.global_position - Game.player.global_position
	away.y = 0.0
	if away.length() < 1.0: away = Vector3.FORWARD
	n.speed = 6.0
	n.look_at_player = false
	n.go(Missions.open_ground(n.global_position + away.normalized().rotated(Vector3.UP, randf_range(-0.7, 0.7)) * 75.0, 8.0))
	leaving.append({"node": n, "key": key, "t": 60.0, "home": false})

# After a mission everyone travels back to where they live or work in the village.

func go_home(n, key):
	if not alive(n): return
	n.unpose()
	var at = LazyFx.g("Friends").where(fid(key))
	if at == Vector3.INF or not in_village(at):
		var v = village_info()
		at = Game.from_map(Vector2(float(v["x"]), float(v["y"])) + Vector2.from_angle(randf() * TAU) * float(v["r"]) * 0.3)
	at = Missions.open_ground(at, 10.0)
	if n.global_position.distance_to(at) < 40.0:
		walk_away(n, key)
		return
	n.look_at_player = false
	n.go(at, 3.0)
	leaving.append({"node": n, "key": key, "t": 900.0, "home": true})


func leaving_step(step):
	if leaving.is_empty(): return
	var pp = Game.player.global_position
	var fight = fighting(pp)
	for l in leaving.duplicate():
		var n = l["node"]
		l["t"] -= step
		if not alive(n):
			leaving.erase(l)
			continue
		borrow(l["key"])
		var d = n.global_position.distance_to(pp)
		if l["t"] <= 0.0 or (n.arrived() and not l.has("to")) or d > FAR:
			n.queue_free()
			leaving.erase(l)
			var f = LazyFx.g("Friends").all().get(fid(l["key"]), {}) if l["key"] != "" else {}
			if not f.is_empty() and float(f.get("away", 0.0)) < Time.get_unix_time_from_system() + 21.0: f["away"] = 0.0
		elif l["home"]:
			# Still a team: help out if a fight starts on the way back.
			if fight and d < 90.0:
				if not l.has("to"): l["to"] = n.goal
				n.speed = 20.0
				n.go(fight_at, 5.0)
				continue
			if l.has("to"):
				n.go(l["to"], 3.0)
				l.erase("to")
			n.speed = 9.0 if d > 110.0 else (13.0 if d > 60.0 else 16.0)


func recall_leaving(key):
	for l in leaving:
		if l["key"] == key and alive(l["node"]):
			leaving.erase(l)
			l["node"].look_at_player = true
			return l["node"]
	return null


func dismiss_walking(home = false):
	for m in members:
		if home: go_home(m["node"], m["key"])
		else: walk_away(m["node"], m["key"])
	members.clear()

# ---- Main loop ----

func busy_elsewhere():
	if Exams.cur != "" or int(ChuninExam.stage) != 0: return true
	return Interiors.inst != null and Interiors.inst.inside != "" and not String(Interiors.inst.inside).begins_with("lair_")


func _process(dt: float) -> void:
	if Game.paused or is_instance_valid(Ceremony.cur) or pr().is_empty() or Game.player == null or not is_instance_valid(Game.player): return   # tören sürerken takım yerinde kalır
	t -= dt
	if t > 0.0: return
	var step = 0.25 - t
	t = 0.25
	leaving_step(step)
	_gun_say(step)
	if waiting and (not pr().get("squad", {}).get("on_mission", false) or Missions.active().is_empty() or busy_elsewhere()): stop_waiting()
	var sq = pr().get("squad", {})
	if int(pr().get("rank", 0)) != 1 or sq.get("state", "active") != "active":
		if not members.is_empty(): _despawn_all()
		return
	if sq.is_empty():
		ensure_formed()
		sq = pr()["squad"]
	data()
	var was = bool(sq.get("on_mission", false))
	_mission_tick()
	if was and not sq.get("on_mission", false):
		_gorev_bitti()
		dismiss_walking(true)
		objective = Vector3.INF
		waited_at = Vector3.INF
	if busy_elsewhere():
		if not members.is_empty():
			if visiting > 0.0: _ugradi()
			_despawn_all()
		return
	if sq.get("on_mission", false):
		if bool(sq.get("follow", true)): mission_step(step)
		elif not members.is_empty(): _despawn_all()
	elif sq.has("meet"): meeting_step(sq, step)
	elif visiting > 0.0: visit_step(step)
	else:
		if not members.is_empty(): dismiss_walking()
		if can_visit(): begin_visit()
	for m in members:
		if alive(m["node"]): borrow(m["key"])

# ---- Sensei comes to you ----

func can_visit():
	if not _ugrama_vakti() or not alive_here("sensei"): return false
	for n in get_tree().get_nodes_in_group("talkers"):
		if n.has_meta("talimde"): return false   # sabah antrenmanı kurulu: hoca orada
	if Progress.story() < LazyFx.g("Journal").FREE or Orgs.is_rogue(): return false
	if not Missions.active().is_empty() or Hud.dialog_open() or Game.ui_open or Game._in_fight(): return false
	if Missions.quiet(): return false
	var tod = float(Game.world.env.time_of_day)
	return tod > 0.26 and tod < 0.78 and in_village(Game.player.global_position)


func begin_visit():
	var pp = Game.player.global_position
	var at = borrow("sensei")
	if at == null or at.distance_to(pp) > 110.0 or at.distance_to(pp) < 15.0 or not outdoors(at): at = entry(pp, 45.0, 65.0)
	var n = make("sensei", at)
	member("sensei")["node"] = n
	visiting = 90.0
	asked = false
	Hud.msg("%s seni arıyor." % sensei_name(), Color(0.6, 0.85, 1.0), 5.0)


func end_visit():
	if visiting <= 0.0: return
	visiting = 0.0
	dismiss_walking()


func visit_step(step):
	var n = member("sensei")["node"]
	visiting -= step
	if not alive(n) or visiting <= 0.0 or n.global_position.distance_to(Game.player.global_position) > 130.0 or not Missions.active().is_empty():
		_ugradi()
		visiting = maxf(visiting, 0.1)
		end_visit()
		return
	var pp = Game.player.global_position
	var d = n.global_position.distance_to(pp)
	if asked:
		if not Hud.dialog_open(): end_visit()
		return
	n.speed = 9.5 if d > 20.0 else 5.5
	n.go(pp, 2.8)
	if d < 4.5 and not Hud.dialog_open() and not Game.ui_open and not Game._in_fight():
		asked = true
		_ugradi()
		offer(sensei_name(), Lang.t("Demek buradaydın. Takım epeydir göreve çıkmadı.") + "\n\n")

# ---- Gathering ----

func start_meeting():
	visiting = 0.0
	meet_wait = 0.0
	meet_checked = true


func meeting_step(sq, step):
	var at = Vector3(float(sq["meet"][0]), float(sq["meet"][1]), float(sq["meet"][2]))
	var pp = Game.player.global_position
	if not Game.profile.get("waypoint") is Array and Missions.active().is_empty():   # işareti silinmiş kayıt: yeniden konur
		Game.profile["waypoint"] = [at.x, at.y, at.z, BULUSMA, "keep"]
		Game.profile["track"] = "waypoint"
	var d = flat_gap(pp, at)   # yükseklik sayılmaz: damdan gelen oyuncuda takım toplanmıyordu
	if d > 160.0:
		if not members.is_empty(): _despawn_all()
		meet_checked = false
		return
	# Points chosen from far away are checked again once the village has loaded.
	if not meet_checked and d < 90.0:
		meet_checked = true
		var q = Missions.open_ground(at, 10.0)
		if not outdoors(q): q = spot(at, 5.0, 45.0)
		if q.distance_to(at) > 1.5:
			at = q
			sq["meet"] = [q.x, q.y, q.z]
			if _bizim_isaret(): Game.profile["waypoint"] = [q.x, q.y, q.z, BULUSMA, "keep"]
	var i = 0
	var here = 0
	var list = keys()
	for k in list:
		var m = member(k)
		var spot = at + Vector3(cos(i * 2.1), 0, sin(i * 2.1)) * 2.4
		i += 1
		if not alive(m["node"]): m["node"] = recall_leaving(k)
		if not alive(m["node"]):
			var from = borrow(k)
			if from == null or from.distance_to(at) > 120.0 or from.distance_to(pp) > FAR or not outdoors(from): from = entry(at, 25.0, 45.0)
			m["node"] = make(k, from)
		var n = m["node"]
		n.look_at_player = true
		n.speed = 9.0 if n.global_position.distance_to(spot) > 15.0 else 5.0
		n.go(spot, 1.2)
		if n.global_position.distance_to(spot) < 5.0: here += 1
	if d > 12.0:
		meet_wait = 0.0
		return
	meet_wait += step
	if (here < list.size() and meet_wait < 20.0) or Hud.dialog_open() or Game.ui_open: return
	var job = sq["pending"]
	sq.erase("meet")
	sq.erase("pending")
	sq["on_mission"] = true
	sq["follow"] = true
	if _bizim_isaret(): Game.profile.erase("waypoint")
	Game.profile["track"] = "mission"
	objective = Vector3.INF
	Hud.dialog(sensei_name(), "Hepimiz buradayız. Görev: \"%s\". Yola çıkıyoruz — birbirinizi kollayın!" % String(job.get("title", "")), [])
	job["cw_sensei"] = helps(keys())
	Isi.enlarge(job, workers(job), 0)
	Missions.accept(job)

# ---- Sharing the work ----
# The sensei usually lets the genin work, and joins in now and then.

func helps(list):
	return "sensei" in list and (list.size() == 1 or randf() < 0.35)


func workers(job):
	var list = keys()
	return list.size() - (1 if "sensei" in list and not job.get("cw_sensei", false) else 0)

# The sensei speaks once everyone is there, then the work starts.

func brief(step):
	var job = Missions.active()
	if not crew.possible() or not Missions._cur().has("cw_own"): return false
	var s = Missions._cur()
	helping = bool(job.get("cw_sensei", false))
	var all = crew.left()
	var boss = member("sensei")["node"]
	var here = alive(boss) and flat(boss.global_position, objective) < 60.0
	if alive(boss) and not here and brief_t < 20.0:
		brief_t += step
		return false
	if here and (Hud.dialog_open() or Game.ui_open): return false
	brief_t = 0.0
	watch_at = Missions.open_ground(objective + (boss.global_position - objective).normalized() * 5.0, 6.0) if here else objective
	crew.begin(int(s["cw_all"]) - int(s["cw_own"]), not in_village(objective) and s.get("guard", {}).is_empty())
	watch_line = randf_range(14.0, 24.0)
	var txt = Lang.t("Geldik. Toplam %d tane gerekiyor, herkes payını yapacak. Seninki yaklaşık %d.") % [all, crew.mine]
	if String(s.get("work", "")) == "clue": txt = Lang.t("Geldik. Dağılıp arayın. Buralarda %d iz olmalı, yaklaşık %d tanesi senin.") % [all, crew.mine]
	if here: Hud.dialog(sensei_name(), txt + " " + (Lang.t("Bugün ben de yardım edeceğim.") if helping else Lang.t("İşi size bırakıyorum. Neler yapabildiğinizi görelim.")), [])
	else: Hud.msg("Toplam %d tane gerekiyor. Senin payın yaklaşık %d." % [all, crew.mine], Color(0.6, 0.85, 1.0), 6.0)
	return true

# True when this teammate is taken care of.

func share_work(n, i, key, kind, step):
	if key == "sensei" and not helping:
		supervise(n, step)
		return true
	if crew.tick(n, _name_of(key), step, key == "sensei"): return true
	return false

# Arms crossed in the middle of it all, keeping an eye on everyone.

func supervise(n, step):
	if flat(n.global_position, watch_at) > 3.0:
		n.unpose()
		n.speed = 6.0
		n.go(watch_at, 1.0)
		return
	if not n.posed:
		n.face(Game.player.global_position)
		n.pose("fold", {"anim": "fold"})
	watch_line -= step
	if watch_line > 0.0: return
	watch_line = randf_range(16.0, 28.0)
	Combat.popup_text(n.global_position + Vector3.UP * 2.1, ["Güzel. Devam edin.", "Yere dikkatli bakın.", "Acele etmeyin, düzgün yapın.", "Hiç fena değil."].pick_random(), Color(0.75, 0.88, 1.0))

# ---- On the road ----

func flat(a, b):
	return Vector2(a.x - b.x, a.z - b.z).length()


func mission_step(step):
	var pp = Game.player.global_position
	var lair = Interiors.inst != null and Interiors.inst.inside != ""
	var cur = Missions._cur()
	var kind = String(cur.get("kind", ""))
	var known = not cur.is_empty() and Missions.has_marker
	if known:
		var mark = Missions.target_marker
		if objective == Vector3.INF or kind in MOVING_STEPS or flat(objective, mark) > 25.0: objective = mark
	var near = known and flat(pp, objective) < 60.0
	var sneaking = kind == "tail" or (kind == "stealth" and not bool(Missions.st.get("alarm", false)))
	var fight = not lair and fighting(pp)
	wait_for_team(step, pp, kind, known and not lair, sneaking, fight)
	crew.sync()
	if known and near and not lair and not fight and not waiting and not crew.started and waited_at != Vector3.INF and flat(waited_at, objective) < 100.0: brief(step)
	var working = crew.busy() and not lair
	if working and not fight:
		var free = members.filter(func(x): return x["key"] != "sensei" and alive(x["node"]))
		crew.watch(step, _name_of(free.pick_random()["key"]) if not free.is_empty() else "")
	var i = 0
	for k in keys():
		var m = member(k)
		var n = m["node"]
		var idx = i
		i += 1
		if n != null and (not is_instance_valid(n) or n.is_dead()):
			fallen(m, n)
			continue
		if n == null:
			if float(m["down"]) > 0.0: m["down"] = float(m["down"]) - step
			elif LazyFx.g("Friends").make_room(fid(k)): m["node"] = _spawn(k)
			continue
		var d = n.global_position.distance_to(pp)
		if lair:
			crew.drop(n)
			if d > 60.0: n.place(floor_near(pp, idx))
			n.speed = 12.0
			n.go(pp + ring(idx, 3.5), 1.5)
			continue
		if fight: crew.drop(n)
		# The player went for a walk: they stay on the job, and carry on once in range again.
		if d > LOST and working and flat(n.global_position, objective) < 120.0: continue
		if d > LOST:
			crew.drop(n)
			catch_up(n, pp, idx)
			d = n.global_position.distance_to(pp)
		n.look_at_player = not near
		TD.adim(n, idx)
		if n.has_meta("dalda") or n.has_meta("dal_ucus"): continue
		if TD.duzen() != "serbest" and (fight or n.has_meta("takim_gizli") or not working):   # Tab > Takım düzeni emri: dizilişte kalır
			crew.drop(n)
			if n.posed: n.unpose()
			var yer: Vector3 = pp + TD.yer(idx, ring(idx, 3.5))
			n.home = yer
			n.speed = 20.0 if fight or d > 12.0 else 9.0
			if n.has_meta("takim_gizli"): n.wander_to = yer
			else: n.go(yer, 1.2)
		elif fight:
			n.speed = 20.0
			n.go(fight_at, 5.0)
		elif not known:
			if n.goal == Vector3.INF: n.go(n.global_position)
		elif working and share_work(n, idx, k, kind, step): pass
		else:
			if n.posed: n.unpose()
			if (working or near) and not sneaking: work(n, idx, k, kind, step)
			else: lead(n, idx, kind, pp, d)

# Arriving first: the mission holds until the team is there, never during a fight and never for long.

func wait_for_team(step, pp, kind, known, sneaking, fight):
	var job = [Missions.active().get("id", ""), Missions.active().get("title", "")]
	if job != waited_for:
		waited_for = job
		waited_at = Vector3.INF
	if waiting: wait_t += step
	var late = 0
	for m in members:
		var n = m["node"]
		if alive(n) and minf(flat(n.global_position, objective), flat(n.global_position, pp)) > (75.0 if sneaking else 45.0): late += 1
	var gap = flat(pp, objective) if known else INF
	if fight or not known or kind in MOVING_STEPS or kind == "tail":
		stop_waiting()
		return
	if waiting:
		if late == 0 or wait_t > 40.0:
			Hud.msg("Takımın geldi." if late == 0 else "Takımın gecikti. Onlarsız başla.", Color(0.6, 1.0, 0.7))
			waited_at = objective
			stop_waiting()
		elif gap > 70.0: stop_waiting()
		else: Hud.objective_progress("Takımın bekleniyor...")
		return
	if gap > 40.0 or (waited_at != Vector3.INF and flat(waited_at, objective) < 100.0): return
	if late == 0:
		waited_at = objective
		return
	waiting = true
	wait_t = 0.0
	hold_mission(true)
	Hud.msg("İlk sen geldin. Takımını bekle.", Color(0.6, 0.85, 1.0), 5.0)


func hold_mission(on):
	Missions.set_process(not on)
	for n in Missions.step_nodes:
		if is_instance_valid(n) and n is Pickup: n.set_process(not on)


func stop_waiting():
	if not waiting: return
	waiting = false
	hold_mission(false)
	Hud.objective_progress("")


func _exit_tree():
	stop_waiting()


func _input(e):
	if not waiting or Game.paused or Game.ui_open or not e.is_action_pressed("interact"): return
	var pp = Game.player.global_position
	if Missions.talk_target_near(pp, 4.0) == null and Interact.nearest(pp).get("kind", "") != "quest": return
	get_viewport().set_input_as_handled()
	Hud.msg("Başlamadan önce takımını bekle.", Color(1.0, 0.85, 0.5))

# At the objective everyone minds the mission, not the player. The sensei takes the front.

func work(n, i, key, kind, step):
	n.post_t -= step
	var moving = kind in MOVING_STEPS
	if n.post_t <= 0.0:
		n.post_t = randf_range(9.0, 18.0)
		var r = 5.0 if key == "sensei" else randf_range(7.0, 13.0)
		if moving: r = 4.5 + i
		n.post = Vector3.FORWARD.rotated(Vector3.UP, TAU * i / 3.0 + randf_range(-0.8, 0.8)) * r
	var left = flat(n.global_position, objective + n.post)
	n.speed = (23.0 if waiting else 17.0) if left > 22.0 else (7.0 if left > 9.0 or moving else 2.8)
	n.go(objective + n.post, 1.5)

# Remembers the last enemy involved, so the team keeps closing in between two targets.

func fighting(pp):
	if calm_t > 0.0: calm_t -= 0.25
	var foe = Isi.foe_near(pp, FAR)
	if foe != null:
		calm_t = 3.0
		fight_at = foe
	return calm_t > 0.0


func ring(i, r):
	return Vector3(cos(i * 2.1 + 2.4), 0, sin(i * 2.1 + 2.4)) * r


func floor_near(pp, i):
	var q = pp + ring(i, 2.5)
	q.y = Game.jutsu_floor_at(q).y
	return q


func lead(n, i, kind, pp, d):
	var stay = 60.0 if kind in FIGHT_STEPS or kind == "tail" else 14.0
	var ahead = flat(pp, objective) - flat(n.global_position, objective)
	n.go(objective + ring(i, 5.0), stay)
	# Travel together, but never wait forever or leave the player behind.
	if ahead > 0.0 and d > FAR - 10.0:
		n.hold = true
		return
	n.speed = 23.0 if waiting else 11.0 if ahead > 90.0 else (17.0 if ahead > -15.0 else 23.0)

# Out of the game's simulation range: rejoin at a distance and keep walking.

func catch_up(n, pp, i):
	var v = n.global_position - pp
	v.y = 0.0
	if v.length() < 1.0: v = Vector3.BACK
	v = v.normalized().rotated(Vector3.UP, (i - 1) * 0.05)
	for far in [148.0, 135.0, 120.0, 100.0]:
		for turn in [0.0, 0.3, -0.3, 0.8, -0.8, 1.5, -1.5]:
			var q = Missions.open_ground(pp + v.rotated(Vector3.UP, turn) * far, 4.0)
			var d = q.distance_to(pp)
			if d > 80.0 and d < 156.0:
				n.place(q)
				return
	n.place(floor_near(pp, i))


func fallen(m, n):
	var id = fid(m["key"])
	var f = LazyFx.g("Friends").all().get(id, {})
	m["node"] = null
	if not f.is_empty() and LazyFx.g("Zincir").birik(f, "olum", 0.03 if m["key"] == "sensei" else 0.05):
		if is_instance_valid(n): _bequeath_eye(id, n)
		LazyFx.g("KinDrama").slain(id, n, [], Game.player.global_position, "Takım görevinde senin yanında öldü")
		m["down"] = 1000000000.0
	else:
		m["down"] = RETURN_T
		Hud.msg("%s yaralandı ve geri çekildi. Biraz sonra yanına döner." % _name_of(m["key"]), Color(1, 0.75, 0.5))


func _name_of(key: String) -> String:
	var sq = data()
	if key == "sensei":
		return String(sq["sensei"]["name"])
	return String(sq["mates"][int(key.substr(1))]["name"])


## Hocanın / arkadaşın yanında [F]: takımı yanına al ya da köyde beklet
func _unhandled_input(ev: InputEvent) -> void:
	if not ev.is_action_pressed("interact") or Game.player == null or Game.paused:
		return
	var p = pr()
	var sq: Dictionary = p.get("squad", {})
	if sq.is_empty() or sq.get("state", "") != "active" or int(p.get("rank", 0)) != 1:
		return
	for m in members:
		var n = m.get("node")
		if n != null and is_instance_valid(n) and not n.is_dead() and n.global_position.distance_to(Game.player.global_position) < 3.0:
			get_viewport().set_input_as_handled()
			_talk(m["key"])
			return


func _talk(key: String) -> void:
	if visiting > 0.0 and key == "sensei":
		asked = true
		_ugradi()
		offer(sensei_name(), "")
		return
	var sq: Dictionary = data()
	var who = _name_of(key)
	var lines = ["Bugün hangi göreve gidiyoruz?", "Seninle aynı takımda olmak iyi. Arkanı ben kollarım.", "Chūnin Sınavı'na birlikte gireceğiz, unutma!",
		"Dün gece yeni bir mühür dizisi çalıştım; görmelisin."]
	var txt = lines.pick_random() if key != "sensei" else "Takımın hocası olarak yanınızdayım; ama işi siz bitirin. Ben yalnız işler kötüye giderse araya girerim."
	var extra: Array = []
	# takımın tıbbi ninjası (eski kayıtlarda ikinci arkadaş): sahada göz nakli yapabilir (kanon: Rin -> Kakashi)
	var mates: Array = sq.get("mates", [])
	if mates.size() > 1 and not mates.any(func(m): return bool(m.get("medic", false))):
		mates[1]["medic"] = true
	if key != "sensei" and bool(mates[int(key.substr(1))].get("medic", false)):
		var mf: Dictionary = LazyFx.g("Friends").all().get(fid(key), {})
		EyeSurgery.medic_lv = float(mf.get("pupil_lv", mf.get("level", maxf(5.0, float(pr().get("level", 10)) - 1.0))))
		var eo = EyeSurgery.options("medic")
		if not eo.is_empty():
			extra.append({"label": "Kavanozdaki gözü bana tak (sahada nakil)", "cb": func():
				Hud.dialog(who, "Tıbbi ninjutsum yeter... ama düşman yokken yapalım. Hangi göz, hangi yuva?", eo)})
	if key == "sensei":
		extra.append({"label": "Bana bir teknik öğretir misin?", "cb": func(): _lesson_menu()})
		extra.append({"label": "Görev var mı, hocam?", "cb": func(): request_mission()})
	var fd = fid(key)
	if LazyFx.g("Friends").all().has(fd):
		var nd = null
		for mm in members:
			if mm["key"] == key:
				nd = mm.get("node")
		var seen := {}   # hoca aynı zamanda tanıdık: aynı seçenek iki kez yazılmasın
		for o in extra:
			seen[o["label"]] = true
		for o in LazyFx.g("Friends")._friend_opts(fd, nd):
			if not seen.has(o["label"]):
				extra.append(o)
	Hud.dialog(who, txt, extra + [
		{"label": "Takım: köyde bekleyin (tek başıma gideceğim)", "cb": func():
			sq["follow"] = false
			for k in keys():   # dost takımında da olan üye köyde kalır
				if LazyFx.g("Friends").all().has(fid(k)):
					LazyFx.g("Friends").all()[fid(k)]["party"] = false
			stop_waiting()
			_despawn_all()
			Hud.msg("Takımın köyde bekliyor. Tekrar çağırmak için: Tab > Görevler > Takımı çağır.", Color(0.7, 0.9, 1.0))},
		{"label": "Devam edelim", "cb": func(): pass}])


## Görevler sekmesinden takımı yeniden çağır
static func recall() -> void:
	var sq = data()
	if sq.is_empty():
		return
	request_mission()   # takım artık hep peşinde değil: hocaya haber gönder, görev varsa buluşma yeri söyler


# ------------------------------------------------------------------ hocadan teknik öğrenme
## Hocanın kendi teknikleri (klan / kekkei genkai / göz / yasak / yol / imza DEĞİL): kendi doğasından ninjutsu (C..S) +
## bir genel teknik (taijutsu / genjutsu / akademi eğitmen dalı). Takım kurulunca bir kez seçilir, kayıtta sabit kalır.
const NOT_TEACH := ["clan", "kg", "eye", "kinjutsu", "quest", "sage", "path", "beast", "weapon", "contract", "locked"]


static func _teachable(jid: String) -> bool:
	var j = Data.jutsu.get(jid)
	if not j is Dictionary or jid.begins_with("_") or jid in Enemy.SIGNATURE or jid.begins_with("bashosen"):
		return false
	var lp = String(j.get("learn", "")).split(":")[0]
	if lp in NOT_TEACH or String(j.get("blood", "")) != "" or String(j.get("need", "")) != "" or String(j.get("virtual", "")) != "":
		return false
	return true


static func sensei_arts() -> Array:
	var sq = ensure_formed()
	if sq.is_empty():
		return []
	var s: Dictionary = sq["sensei"]
	if s.has("arts"):
		return s["arts"]
	var el = String(s["element"])
	# jōnin iki doğa taşır: kendi doğası + öğrencisinin doğası (yoksa öğretebileceği hiçbir şey öğrenciye uymazdı)
	var mine: Array = pr().get("elements", [])
	var el2 = String(mine[0]) if not mine.is_empty() and String(mine[0]) != el else ""
	var by_rank = {}
	var by2 = {}
	var general = []
	for jid in Data.jutsu:
		if not _teachable(jid):
			continue
		var j: Dictionary = Data.jutsu[jid]
		var lp = String(j.get("learn", ""))
		var r = int(Enemy.RANK_I.get(String(j.get("canon_rank", "")), -1))
		var jel = String(j.get("element", ""))
		if jel != "" and jel in [el, el2] and String(j.get("category", "")) == "ninjutsu" and (j.get("elements", []) as Array).size() <= 1 and r >= 2 and r <= 5:
			var bucket: Dictionary = by_rank if jel == el else by2
			if not bucket.has(r):
				bucket[r] = []
			bucket[r].append(jid)
		elif String(j.get("element", "")) == "" and lp in ["trainer:taijutsu", "trainer:genjutsu", "trainer:jonin"] and r >= 2 and r <= 4:
			general.append(jid)
	var out = []
	for r in [2, 3, 3, 4, 5]:   # C, iki B, A, S: yolun başından jōnin sırrına
		var pool: Array = (by_rank.get(r, []) as Array).filter(func(x): return not x in out)
		if not pool.is_empty():
			out.append(pool.pick_random())
	for r in [2, 3, 4]:   # öğrencinin doğasından C, B, A
		var pool2: Array = (by2.get(r, []) as Array).filter(func(x): return not x in out)
		if not pool2.is_empty():
			out.append(pool2.pick_random())
	if not general.is_empty():
		out.append(general.pick_random())
	out.sort_custom(func(a, b): return int(Data.jutsu[a].get("level", 1)) < int(Data.jutsu[b].get("level", 1)))
	s["arts"] = out
	return out


## Ders hakkı: takım kurulurken 1 + bitirilen her görev 1 (hoca emeği görür)
static func lessons_left() -> int:
	var sq = data()
	return 1 + Progress.genin_missions() - int(sq.get("lessons", 0))


func _sensei_node() -> Node:
	for m in members:
		if m["key"] == "sensei" and m["node"] != null and is_instance_valid(m["node"]) and not m["node"].is_dead():
			return m["node"]
	return null


func _lesson_menu() -> void:
	var sq: Dictionary = data()
	var who = String(sq["sensei"]["name"])
	var learned: Array = pr().get("learned", [])
	var opts = []
	var locked = []
	for jid in sensei_arts():
		if jid in learned:
			continue
		var j: Dictionary = Data.jutsu[jid]
		if Progress.element_block(jid) != "":
			continue   # doğana uymayan teknik hiç önerilmez (hoca senin doğana göre öğretir)
		var why = Progress.can_learn(jid)
		if why == "":
			opts.append({"label": "%s [%s]" % [String(j["name"]), String(j.get("canon_rank", "?"))], "tip": String(j.get("desc", "")), "cb": func(): _teach(jid)})
		else:
			locked.append("%s — %s" % [String(j["name"]).split(" (")[0], Progress.reason_text(why)])
	if opts.is_empty() and locked.is_empty():
		Hud.dialog(who, LazyFx.g("Lang").t("Bildiğim her şeyi sana öğrettim. Gerisi senin yolun; kendi tekniğini kendin bul."), [])
		return
	var L = LazyFx.g("Lang")
	var txt: String = L.t("Klanımın ya da kanımın sırları değil, kendi emeğimle edindiğim teknikler bunlar. Hangisini göstermemi istersin?")
	if lessons_left() <= 0:
		txt = L.t("Önce bir görev daha bitirelim. Sahada ne öğrendiğini görmeden yeni teknik vermem.")
		opts.clear()
	if not locked.is_empty():
		txt += "

" + L.t("Henüz hazır değilsin:") + "
" + "
".join(locked.slice(0, 5)) + (("
" + L.t("... ve %d teknik daha")) % (locked.size() - 5) if locked.size() > 5 else "")
	opts.append({"label": L.t("Sonra"), "cb": func(): pass})
	Hud.dialog(who, txt, opts)


## Ders: hoca açık alana döner, mühürleri yavaşça yapıp tekniği gösterir; sonra öğrenci dener ve öğrenir
func _teach(jid: String) -> void:
	var sq: Dictionary = data()
	var who = String(sq["sensei"]["name"])
	var j: Dictionary = Data.jutsu[jid]
	var e = _sensei_node()
	sq["lessons"] = int(sq.get("lessons", 0)) + 1
	var jn = String(j["name"]).split(" (")[0]
	var seals: Array = j.get("seals", [])
	Hud.dialog(who, "İyi izle. %s%s" % [jn, (" — mühürler: " + " - ".join(seals)) if not seals.is_empty() else ""], [])
	if e != null and Game.player:
		# gösteri: oyuncudan uzağa, boş tarafa doğru (kimseye zarar vermeden)
		var away = (e.global_position - Game.player.global_position)
		away.y = 0
		if away.length() < 0.5:
			away = -Game.player.face_dir()
		away = away.normalized()
		var mark = LazyFx.g("TrainingDummy").new()   # hoca bir kukla diker ve tekniği ona gösterir
		mark.position = e.global_position + away * 10.0
		get_tree().current_scene.add_child(mark)
		FX.smoke_puff(mark.global_position + Vector3.UP, 0.7, 8)
		e.set_physics_process(false)
		e.facing = atan2(-away.x, -away.z)
		e.model.rotation = Vector3(0, e.facing, 0)
		CastAnim.play(e, jid, 1.2)   # yavaş, gösterir gibi mühür
		e.model.overlay.set_pose("seal", 1.0)
		await get_tree().create_timer(1.25).timeout
		if is_instance_valid(e):
			e.model.overlay.set_pose("seal", 0.0)
			Jutsu.execute(e, jid, mark)
		await get_tree().create_timer(2.0).timeout
		if is_instance_valid(e):
			e.set_physics_process(true)
		await get_tree().create_timer(1.5).timeout
		if is_instance_valid(mark):
			FX.smoke_puff(mark.global_position + Vector3.UP, 0.7, 8)
			mark.queue_free()
	else:
		await get_tree().create_timer(0.8).timeout
	if LazyFx.g("JutsuCalisma").ogret(jid):
		LazyFx.g("Journal").add("%s bana %s tekniğini öğretti." % [who, jn], "milestone")
		Hud.dialog(who, "Şimdi sen dene. İlk denemede olmazsa üzülme; ben de yüz kere yaktım ellerimi. Çalıştıkça ustalaşırsın.", [])
