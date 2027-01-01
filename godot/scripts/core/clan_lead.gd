extends RefCounted
## Oyuncunun klanı (2026-12-25): klan kurma, var olan klanın başına geçme, klan yönetimi, Kage'nin huzuru ve istekleri.
## Yeni bir klan sistemi değil: kişiler ClanFolk, bağlılık / konsey / darbe ClanPolitics kayıtlarında kalır; burası oyuncunun koltuğu.
##  · Klansız chūnin Kage'nin izniyle kendi klanını kurar (ad, arma, renk oyuncudan); iki hane ona katılır.
##  · Klanlı jōnin, klan içindeki sözü yeterse başa geçer: büyükler karar verir ya da şimdiki başla düello. Eski baş vekil olur.
##  · Baş: aidat, kasa, üyeyi işe gönderme, yetiştirme, yeni hane, toplantı. İşe giden gerçek kişidir: köyde görünmez, ölebilir.
##  · Kage başlardan vergi, asker, iş, barış ister; kabul de red de bağlılığı değiştirir. NPC klanlarına da aynı emirler gider (npc_order).
## Kayıt: profile["own_clan"] = {name, crest, col, vid, n}; ["clan_lead"] = {c, vid, cash, due, jobs, req, req_at, ...}; ["clan_say"][klan]
const OWN := "own_klan"
const COST := 20000
const SEASON := 600.0        # Aging.YEAR / 4
const SAY_HEAD := 40
const DUES := [0, 20, 40, 80]
const JOBS := {"D": {"n": 2, "need": 30.0, "t": 150.0, "pay": 600, "risk": 0.0}, "C": {"n": 3, "need": 90.0, "t": 240.0, "pay": 1600, "risk": 0.04},
	"B": {"n": 3, "need": 240.0, "t": 360.0, "pay": 4200, "risk": 0.12}}
const CRESTS := ["Üç Yaprak", "Dağ ve Ay", "Çift Dalga", "Çan", "Kırık Halka", "Tohum", "Merdiven", "Kanat",
	"Ay Pençesi", "Dikenli Çiçek", "Kamış Kapı", "İkiz Akıntı", "Kor Pervane", "Kırık Çakmaktaşı", "Yağmur Zambağı", "Fırtına Kancası", "Gece Nöbeti", "Kırağı Geçidi", "İkiz Diken", "Demir Düğüm", "Batık Güneş", "Yarık Tüy", "Yürek Ateşi", "Taş Çan", "Diken Taç", "Yarık Diş", "İğne Yağmuru", "Çatal Kuyruk", "Ejder", "Anka", "Grifon",
	"Şafak Balıkçılı", "Resif Yengeci", "Gelgit Vatozu", "Alacakaranlık Yarasası", "Engerek", "Rüzgâr Bambusu", "Kış Çamı", "Köpüren Dalga", "Fırtına Şimşeği", "Buz Sarkıtı", "Yıldız Kunai", "Demir Halka", "Bora Yayı", "Kanca Bıçak", "Savaş Miğferi", "Mürekkep Parşömeni", "Kâğıt Fener", "Güneş Kırığı", "Sis Süseni", "Yankı Davulu", "Irmak Kaplumbağası", "Kızıl Dikenler", "Yağmur Şemsiyesi", "Gök Sazanı", "Oni", "Kraken", "Pegasus"]   # son 50 arma: oyuncu XenoGilly çizdi
const COLS := [["Kiremit", Color(0.72, 0.3, 0.2)], ["Çivit", Color(0.22, 0.32, 0.58)], ["Çam", Color(0.2, 0.44, 0.32)], ["Hardal", Color(0.8, 0.62, 0.22)],
	["Erik", Color(0.45, 0.24, 0.42)], ["Kül", Color(0.5, 0.5, 0.52)], ["Turkuaz", Color(0.2, 0.58, 0.58)], ["Kar", Color(0.9, 0.9, 0.88)]]
static var form := false     # Kage izin verdi: Tab > Klan'da kuruluş sayfası açık
static var _f := {"name": "", "crest": 0, "col": 0}
static var _rank := 0
static var _davet := ""   # klan ekranında davet için seçili tanıdık
static var _yetis := ""   # klan ekranında yetiştirilmek üzere seçili üye
static var _t := 3.0
static var _pt := 60.0


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func CP():
	return LazyFx.g("ClanPolitics")


static func CF():
	return LazyFx.g("ClanFolk")


# ------------------------------------------------------------------ kimlik
static func own() -> Dictionary:
	return Game.profile.get("own_clan", {})


static func own_in(vid: String) -> bool:
	return String(own().get("vid", "")) == vid and vid != ""


static func mine() -> String:
	if Game.profile.is_empty() or Orgs.is_rogue():
		return ""
	var vid: String = Progress.home()
	if own_in(vid):
		return OWN
	var c := String(Game.profile.get("clan", ""))
	return c if c in CP().clans_of(vid) else ""


static func lead() -> Dictionary:
	return Game.profile.get("clan_lead", {})


static func leads(vid: String, c: String) -> bool:
	return c != "" and String(lead().get("c", "")) == c and String(lead().get("vid", "")) == vid and mine() == c and Progress.home() == vid


static func is_head() -> bool:
	return leads(Progress.home(), mine())


static func say(c: String) -> int:
	return int((Game.profile.get("clan_say", {}) as Dictionary).get(c, 0))


static func say_add(c: String, n: int) -> void:
	if not Game.profile.has("clan_say"):
		Game.profile["clan_say"] = {}
	Game.profile["clan_say"][c] = clampi(say(c) + n, 0, 100)


## Konuşmadan klan sayfasına geçiş (oyun durur, menü oyuncunun açtığı gibi açılır)
static func _page() -> void:
	var m = Game.get_tree().current_scene
	if m == null or not m.has_method("_toggle_panel"):
		return
	Hud.close_dialog()
	if Game.paused:
		Menus.ninja_menu(m, "clan")
	else:
		m._toggle_panel(func(): Menus.ninja_menu(m, "clan"))


static func color() -> Color:
	return COLS[clampi(int(own().get("col", 0)), 0, COLS.size() - 1)][1]


static func crest(i: int) -> Texture2D:
	return load("res://assets/ui/crests/crest_%d.png" % clampi(i, 0, CRESTS.size() - 1))


# ------------------------------------------------------------------ kuruluş
static func found_why() -> String:
	if mine() != "":
		return T("Zaten bir klanın var.")
	if int(Game.profile.get("rank", 0)) < 2:
		return T("Klan kurmak için en az chūnin olmalısın.")
	if int((Game.profile.get("rep", {}) as Dictionary).get(Progress.home(), 0)) < 20:
		return T("Köy seni henüz yeterince tanımıyor. Biraz daha görev yap, sonra gel.")
	if int(Game.profile.get("ryo", 0)) < COST:
		return T("Kuruluş, evler ve kayıt için 20.000 Ryō gerekiyor.")
	return ""


static func found(nm: String, cr: int, co: int) -> String:
	var why := found_why()
	if why != "":
		return why
	nm = nm.strip_edges()
	if nm.length() < 2:
		return T("Klanına bir ad yaz.")
	for c in Data.clans:
		if ClanWorld.clan_name(String(c)).to_lower() == nm.to_lower():
			return T("Bu adda bir klan zaten var.")
	var vid: String = Progress.home()
	Progress.add_ryo(-COST)
	Game.profile["own_clan"] = {"name": nm, "crest": cr, "col": co, "vid": vid, "n": 9}
	var r: Dictionary = CF().rec(vid, OWN)
	_houses(vid, r, 2)
	CP().rec(vid, OWN)["rel"] = 25
	form = false
	_seat(vid, OWN)
	Game.profile["clan_say"][OWN] = 70
	_group(vid)
	LazyFx.g("Journal").add(T("%s klanını kurdum.") % nm, "milestone")
	Hud.banner(T("KLAN KURULDU"), T("%s klanı artık köyün kayıtlarında. İlk iki hane mahallene yerleşti.") % nm, Color(0.95, 0.82, 0.5))
	Game.save_soon()
	return ""


## Koltuğa oturma (kurucu ya da yeni baş)
static func _seat(vid: String, c: String) -> void:
	Game.profile["clan_lead"] = {"c": c, "vid": vid, "cash": 0, "due": Aging.clock() + SEASON, "jobs": [], "req": {}, "req_at": Aging.clock() + 180.0}
	if not Game.profile.has("clan_say"):
		Game.profile["clan_say"] = {}


## Yeni klanın evleri: köyde en çok evi olan birimden devralınır (kayıtta kalıcı; öbür mahalleler yerinden oynamaz)
static func _houses(vid: String, r: Dictionary, k: int) -> void:
	var best := ""
	var bn := 1
	for c in CF().clans(vid):
		if c == OWN:
			continue
		var n: int = CF().clan_doors(vid, c).size() + (1000 if CF().is_fam(c) else 0)
		if n > bn and CF().clan_doors(vid, c).size() > k:
			bn = n
			best = c
	if best == "":
		return
	var rn: Dictionary = CF().rec(vid, best)
	if not r.has("xd"):
		r["xd"] = []
	if not rn.has("ld"):
		rn["ld"] = {}
	var ds: Array = CF().clan_doors(vid, best)
	for q in ds.slice(ds.size() - k):
		r["xd"].append([q.x, q.y, q.z])
		rn["ld"]["%d_%d" % [roundi(q.x), roundi(q.z)]] = true


## Köy açıkken kurulan klanın sakinleri hemen görünür (mahalle grupları köye girişte bir kez kurulur)
static func _group(vid: String) -> void:
	if ClanWorld._groups.has(vid):
		var v: Dictionary = Game.village(vid)
		ClanWorld._groups[vid].append({"clan": OWN, "vid": vid, "spots": ClanWorld._resident_spots(v, OWN, 3), "nodes": []})


# ------------------------------------------------------------------ başa geçme
static func head_why(c: String) -> String:
	if int(Game.profile.get("rank", 0)) < 3:
		return T("Klan, başında en az bir jōnin görmek ister. Önce rütbeni al.")
	if say(c) < SAY_HEAD:
		return T("Klanda sözün henüz geçmiyor (%d / %d). Klan için iş yap, tanısınlar seni.") % [say(c), SAY_HEAD]
	return ""


static func become(vid: String, c: String) -> void:
	_seat(vid, c)
	LazyFx.g("Journal").add(T("%s klanının başına geçtim.") % CP().cn(c), "milestone")
	Hud.banner(T("KLAN BAŞI"), T("%s klanı artık senin sözünü dinliyor. Eski baş vekilin oldu.") % CP().cn(c), Color(0.95, 0.82, 0.5))
	Game.save_soon()


## Büyüklerin oyu: klandaki söz + güç farkı; büyük yoksa yetişkinler
static func vote(vid: String, c: String) -> Array:
	var h: Dictionary = CF().head(vid, c)
	var hl: float = float(CF().level_of(h)) if not h.is_empty() else 40.0
	var k: float = 0.2 + say(c) / 160.0 + clampf((float(Game.profile.get("level", 1)) - hl) / 200.0, -0.2, 0.25)
	var el: Array = CF().members(vid, c).filter(func(p): return p.get("el", false))
	var n: int = maxi(3, el.size())
	var yes := 0
	for i in n:
		if LazyFx.g("Zincir").inat(String(el[i].get("id", "")) if i < el.size() else c + str(i), "oy") < k:
			yes += 1
	return [yes, n]


static func _ask_head(r: Node, vid: String, c: String) -> void:
	var why := head_why(c)
	var who := String(r.display)
	if why != "":
		Hud.dialog(who, why, [])
		return
	Hud.dialog(who, T("Demek yerime göz diktin. Güzel, klanın başı istemesini de bilmeli. Nasıl olsun?"), [
		{"label": T("Büyükler karar versin"), "cb": func():
			var s: Dictionary = CP().rec(vid, c)
			if Aging.clock() < float(s.get("vote_at", 0.0)):
				Hud.dialog(who, T("Büyükler bu mevsim bir kez toplandı. Gelecek mevsim yine sor."), [])
				return
			s["vote_at"] = Aging.clock() + SEASON
			var v := vote(vid, c)
			if int(v[0]) * 2 > int(v[1]):
				Hud.dialog(who, T("Oylar sayıldı: %d büyükten %d'i senin adını söyledi. Klan senindir; ben de vekilin olurum.") % [v[1], v[0]], [])
				become(vid, c)
			else:
				say_add(c, -5)
				Hud.dialog(who, T("Oylar sayıldı: %d büyükten yalnız %d'i seni istedi. Daha vakti var.") % [v[1], v[0]], [])},
		{"label": T("Düelloda göstereyim"), "cb": func(): _challenge(r, vid, c)},
		{"label": T("Şimdi olmaz"), "cb": func(): pass}])


static func _challenge(r: Node, vid: String, c: String) -> void:
	if not is_instance_valid(r):
		return
	var h: Dictionary = CF().head(vid, c)
	r._duel(maxi(60, CF().level_of(h) if not h.is_empty() else 60), func(won: bool):
		if won:
			become(vid, c)
		else:
			say_add(c, -10)
			Hud.msg(T("Klanın önünde yenildin. Sözün biraz azaldı."), Color(1, 0.6, 0.5), 4.0))


## Kendi klanından biriyle konuşma (ClanResident.talk ekler)
static func folk_opts(r: Node) -> Array:
	if not r.has_meta("clan_folk"):
		return []
	var cf: Array = r.get_meta("clan_folk")
	var vid := String(cf[0])
	var c := String(cf[1])
	if c != mine() or vid != Progress.home() or c == "":
		return []
	var p: Dictionary = CF().rec(vid, c).get("m", {}).get(String(cf[2]), {})
	if p.is_empty() or CF().years(p) < 16.0:
		return []
	var ag := []
	if p.get("hd", false):
		ag = LazyFx.g("AnbuGizli").bas_secenek(r, vid, c)
	if is_head():
		if p.get("hd", false):
			return ag + [{"label": T("Klan işlerini konuşalım"), "cb": func(): _page()}]
		return []
	var out := ag
	if p.get("hd", false):
		out.append({"label": T("Klanın başına geçmek istiyorum"), "cb": func(): _ask_head(r, vid, c)})
	if p.get("hd", false) or p.get("el", false):
		out.append({"label": T("Klan için yapabileceğim bir iş var mı?"), "cb": func(): _errand(String(r.display), vid, c)})
	return out


# ------------------------------------------------------------------ görevler (klan işi / Kage'nin istediği iş)
const ERRANDS := [
	{"t": "Ambarın Yolu", "b": "Klanın kışlık pirinci her hafta aynı yolda eksiliyor. Arabacılar korkudan konuşmuyor.", "k": "kill", "n": 3, "x": "Yolu tutan haydutları dağıt (3)."},
	{"t": "Eski Sınır Taşları", "b": "Klanın eski topraklarını gösteren fenerler sönmüş. Çocuklar akşamları yolunu şaşırıyor.", "k": "lamp", "n": 3, "x": "Sınır fenerlerini yak (3)."},
	{"t": "Şifa Dolabı", "b": "Klanın ilaç dolabı boşaldı, yaşlılar da söylemeye utanıyor. Dışarıda taze ot var.", "k": "herb", "n": 6, "x": "İlaç dolabı için ot topla (6)."}]
const ORDERS := [
	{"t": "Sessiz Karakol", "b": "Sınırdaki küçük karakoldan üç gündür haber gelmiyor. Klanının başı olarak oraya senin gitmeni istiyorum.", "k": "kill", "n": 4, "x": "Karakolu basan çeteyi dağıt (4)."},
	{"t": "Yarım Kalan Köprü", "b": "Köprüyü onaran ustalar kaçtı. Halk, büyük bir adın gelip çekiç tuttuğunu görmeli.", "k": "plank", "n": 4, "x": "Köprünün eksik tahtalarını çak (4)."}]


static func _step(e: Dictionary, vid: String) -> Dictionary:
	var at = Missions._spot(vid, 160, 460)
	if String(e["k"]) == "kill":
		return {"kind": "kill", "at": at, "enemy": "bandit", "n": int(e["n"]), "camp": true, "text": e["x"]}
	var s := {"kind": "collect" if String(e["k"]) == "herb" else "points", "at": at, "n": int(e["n"]), "spread": 12, "work": e["k"],
		"label": {"lamp": "[F] Feneri yak", "herb": "[F] Ot topla", "plank": "[F] Tahtayı çak"}[String(e["k"])], "text": e["x"]}
	if String(e["k"]) == "herb":
		s["item"] = "herb"
	return s


static func _errand(who: String, vid: String, c: String) -> void:
	if not Missions.active().is_empty():
		Hud.dialog(who, T("Elindeki işi bitir, sonra konuşalım."), [])
		return
	var r: Dictionary = CP().rec(vid, c)
	if Aging.clock() < float(r.get("errand_at", 0.0)):
		Hud.dialog(who, T("Şimdilik her şey yolunda. Birkaç gün sonra yine uğra."), [])
		return
	var e: Dictionary = ERRANDS[int(r.get("errand_i", 0)) % ERRANDS.size()]
	Hud.dialog(who, T(String(e["b"])), [
		{"label": T("Ben hallederim"), "cb": func():
			r["errand_i"] = int(r.get("errand_i", 0)) + 1
			r["errand_at"] = Aging.clock() + 150.0
			Missions.accept({"title": e["t"], "rank": "C", "village": vid, "giver": who, "brief": e["b"], "hook": "ClanLead.done", "cl": ["say", vid, c], "steps": [_step(e, vid)]})},
		{"label": T("Şimdi olmaz"), "cb": func(): pass}])


static func done(m: Dictionary, ok: bool) -> void:
	var a: Array = m.get("cl", [])
	if a.size() < 3:
		return
	var vid := String(a[1])
	var c := String(a[2])
	if String(a[0]) == "say":
		say_add(c, 12 if ok else -4)
		if ok:
			CP().change(vid, c, 2)
			Hud.msg(T("%s klanında sözün arttı (%d / 100).") % [CP().cn(c), say(c)], Color(0.7, 0.95, 0.7), 4.0)
		return
	CP().change(vid, c, 14 if ok else -8)
	if ok:
		say_add(c, 5)
		Hud.msg(T("Kage'nin isteğini yerine getirdin (+14 bağlılık)."), Color(0.7, 0.95, 0.7), 4.0)


# ------------------------------------------------------------------ yönetim
static func ninjas_free(vid: String, c: String) -> Array:
	return CF().ninjas(vid, c).filter(func(p): return float(p.get("away", 0.0)) <= Aging.clock() and int(p["r"]) > 0)


static func dues(vid: String, c: String) -> int:
	var s := 0
	for p in CF().ninjas(vid, c):
		s += int(DUES[clampi(int(p["r"]), 0, 3)])
	for id in uyeler(vid, c):
		s += int(DUES[clampi(int(Friends.all()[id].get("rank", 0)), 0, 3)])
	return s


# ------------------------------------------------------------------ aileni ve dostlarını klanına al (2027-01-01 oyuncu isteği)
## Kurduğun klana katılmış tanıdıkların (ölen, kaçan, köy değiştiren sayılmaz). Kendi kan soyu / klan teknikleri değişmez.
static func uyeler(vid: String, c: String) -> Array:
	if c != OWN or Game.profile.is_empty():
		return []
	return Friends.all().keys().filter(func(id):
		var f: Dictionary = Friends.all()[id]
		return f.get("klan_uye", false) and String(f.get("status", "")) == "" and not f.get("rogue", false) and String(f.get("village", "")) == vid)


## Neden gelmez ("" = gelir). Ailen hep gelir; dost bağ 50, başka klandan olan bağ 75 ister
static func davet_neden(id: String) -> String:
	var f: Dictionary = Friends.all().get(id, {})
	if f.is_empty() or String(f.get("status", "")) != "" or f.get("rogue", false) or String(f.get("village", "")) != String(own().get("vid", "-")) or String(f.get("kage", "")) != "":
		return "-"
	if f.get("klan_uye", false):
		return "-"
	var bag := int(f.get("bond", 0))
	if LazyFx.g("KinDrama").is_family(id):
		return "" if bag >= 0 else T("aranız kötü")
	var gerek := 75 if not String(f.get("clan", "")) in ["", "none"] else 50
	return "" if bag >= gerek else T("bağ %d/%d") % [bag, gerek]


## Davet edilebilecekler: önce ailen, sonra bağı yüksek olan
static func davetliler() -> Array:
	var l: Array = Friends.all().keys().filter(func(id): return davet_neden(id) == "")
	l.sort_custom(func(a, b): return int(Friends.all()[a].get("bond", 0)) + (1000 if LazyFx.g("KinDrama").is_family(a) else 0) > int(Friends.all()[b].get("bond", 0)) + (1000 if LazyFx.g("KinDrama").is_family(b) else 0))
	return l


static func katil(id: String) -> String:
	if not is_head() or mine() != OWN or davet_neden(id) != "":
		return T("Şu an klanına katılamaz.")
	var f: Dictionary = Friends.all()[id]
	f["klan_uye"] = true
	var eski := String(f.get("clan", ""))
	if not LazyFx.g("KinDrama").is_family(id) and eski in CP().clans_of(Progress.home()):
		CP().change(Progress.home(), eski, -4)   # bir üyesini alman eski klanının gözünden kaçmaz
	Friends.log_event(f, T("%s klanına katıldı") % String(own()["name"]))
	f["news"] = T("Artık aynı armanın altındayız.")
	Friends.add_bond(id, 5)
	say_add(OWN, 2)
	Game.save_soon()
	return T("%s klanına katıldı.") % String(f["name"])


## Tanıdıkla konuşma seçeneği
static func dost_secenek(id: String) -> Array:
	if not is_head() or mine() != OWN:
		return []
	var n := davet_neden(id)
	if n == "-":
		return []
	if n != "":
		return [{"label": T("Klanıma katıl (henüz değil: %s)") % n, "cb": func(): Hud.msg(T("Ailen davetini geri çevirmez; dostların bağ 50, başka klandan olanlar bağ 75 ister."), Color(1, 0.8, 0.6), 5.0)}]
	return [{"label": T("Klanıma katıl"), "cb": func():
		var s := katil(id)
		Hud.dialog(String(Friends.all()[id]["name"]), T("Senin armanı taşımak mı? Onur duyarım."), [])
		Hud.msg(s, Color(0.95, 0.88, 0.7), 4.0)}]


static func _team(vid: String, c: String, rank: String) -> Array:
	var fr := ninjas_free(vid, c)
	fr.sort_custom(func(a, b): return int(a["r"]) < int(b["r"]) if rank == "D" else int(a["r"]) > int(b["r"]))
	return fr.slice(0, int(JOBS[rank]["n"]))


static func chance(team: Array, rank: String) -> float:
	var s := 0.0
	for p in team:
		s += float(CF().RANK_LV[int(p["r"])])
	return clampf(0.3 + 0.55 * s / float(JOBS[rank]["need"]), 0.1, 0.95)


static func send(vid: String, c: String, rank: String) -> String:
	var tm := _team(vid, c, rank)
	if tm.size() < int(JOBS[rank]["n"]):
		return T("Köyde yeterince boş ninjan yok.")
	var end: float = Aging.clock() + float(JOBS[rank]["t"])
	for p in tm:
		p["away"] = end
	lead()["jobs"].append({"k": "is", "rank": rank, "ids": tm.map(func(p): return String(p["id"])), "end": end, "p": chance(tm, rank)})
	return T("%s yola çıktı.") % ", ".join(tm.map(func(p): return String(p["g"])))


## "Üye yetiştir"in şu anki hâli: kim yetişir, kaça; olmuyorsa neden ve ne zaman (düğmenin altında durur)
static func raise_state(vid: String, c: String) -> String:
	var l := lead()
	var gun := Aging.YEAR / 365.0
	if Aging.clock() < float(l.get("raise_at", 0.0)):
		return T("Üye yetiştirme: bu mevsim birini yetiştirdin. %d gün sonra yine yapabilirsin.") % maxi(1, int(ceil((float(l["raise_at"]) - Aging.clock()) / gun)))
	var yakin := {}
	var kalan := INF
	for q in [[1, 14.0, 1500], [2, 19.0, 6000]]:
		for p in ninjas_free(vid, c):
			if int(p["r"]) != int(q[0]):
				continue
			var eksik: float = float(q[1]) - CF().years(p)
			if eksik <= 0.0:
				var ne: String = T("chūnin") if int(q[0]) == 1 else T("jōnin")
				if int(l["cash"]) < int(q[2]):
					return T("Üye yetiştirme: %s, %s olmaya hazır; kasada %d Ryō olmalı.") % [CF().pname(p, c), ne, int(q[2])]
				return T("Üye yetiştirme: %s, %s olmaya hazır (%d Ryō).") % [CF().pname(p, c), ne, int(q[2])]
			if eksik < kalan:
				kalan = eksik
				yakin = p
	if yakin.is_empty():
		return T("Üye yetiştirme: boşta genin ya da chūnin yok. Jōninler daha fazla yetişmez.")
	return T("Üye yetiştirme: hazır kimse yok. Genin 14, chūnin 19 yaşında yetişir. Sıradaki: %s (%d yaşında).") % [CF().pname(yakin, c), int(CF().years(yakin))]


## Şu an yetişebilecek üyeler: [kişi, yeni rütbe, ücret]
static func raisable(vid: String, c: String) -> Array:
	var out := []
	for q in [[1, 14.0, 1500], [2, 19.0, 6000]]:
		for p in ninjas_free(vid, c):
			if int(p["r"]) == int(q[0]) and CF().years(p) >= float(q[1]):
				out.append([p, int(q[0]) + 1, int(q[2])])
	return out


## Seçilen üyeyi (kayıt numarası) bir rütbe yükseltir
static func raise(vid: String, c: String, id: String) -> String:
	var l := lead()
	if Aging.clock() < float(l.get("raise_at", 0.0)):
		return T("Bu mevsim bir üyeyi zaten yetiştirdin.")
	for x in raisable(vid, c):
		if String(x[0]["id"]) != id:
			continue
		if int(l["cash"]) < int(x[2]):
			return T("Kasada bunun için %d Ryō olmalı.") % int(x[2])
		l["cash"] = int(l["cash"]) - int(x[2])
		l["raise_at"] = Aging.clock() + SEASON
		x[0]["r"] = int(x[1])
		say_add(c, 3)
		return T("%s artık %s.") % [CF().pname(x[0], c), T("chūnin") if int(x[1]) == 2 else T("jōnin")]
	return T("Şu an yetiştirilecek üye yok.")


static func household(vid: String, c: String) -> String:
	var l := lead()
	if Aging.clock() < float(l.get("house_at", 0.0)):
		return T("Yeni gelenler daha yerleşiyor. Gelecek mevsim yine bak.")
	var r: Dictionary = CF().rec(vid, c)
	var alive := {}
	for p in CF().members(vid, c):
		alive[int(p["h"])] = true
	var ev: int = CF().clan_doors(vid, c).size()
	if ev > 0 and alive.size() >= ev * 3:
		return T("Mahallede yer kalmadı. Kage'den yeni ev iste.")
	if int(l["cash"]) < 3000:
		return T("Kasada bunun için %d Ryō olmalı.") % 3000
	l["cash"] = int(l["cash"]) - 3000
	l["house_at"] = Aging.clock() + SEASON * 0.5
	var rng := RandomNumberGenerator.new()
	var h := int(r["h"])
	r["h"] = h + 1
	var y := rng.randf_range(22.0, 38.0)
	var a: Dictionary = CF()._new(r, rng, c, h, y + 1.0, false, {})
	var b: Dictionary = CF()._new(r, rng, c, h, y, true, {})
	a["s"] = b["id"]
	b["s"] = a["id"]
	if rng.randf() < 0.6:
		CF()._new(r, rng, c, h, rng.randf_range(1.0, y - 19.0), rng.randf() < 0.5, {})["p"] = [String(a["id"]), String(b["id"])]
	return T("%s ve %s klanına katıldı.") % [String(a["g"]), String(b["g"])]


static func gather(vid: String, c: String) -> String:
	var l := lead()
	if Aging.clock() < float(l.get("gather_at", 0.0)):
		return T("Bu mevsimin toplantısı yapıldı.")
	if int(l["cash"]) < 1000:
		return T("Kasada bunun için %d Ryō olmalı.") % 1000
	l["cash"] = int(l["cash"]) - 1000
	l["gather_at"] = Aging.clock() + SEASON
	say_add(c, 12)
	return T("Bütün haneler aynı sofraya oturdu. Klanda sözün arttı.")


static func cash(n: int) -> String:
	var l := lead()
	if n > 0:
		if int(Game.profile.get("ryo", 0)) < n:
			return T("Yeterli Ryō yok.")
		Progress.add_ryo(-n)
		l["cash"] = int(l["cash"]) + n
		return T("Kasaya %d Ryō koydun.") % n
	if int(l["cash"]) < -n:
		return T("Kasada o kadar para yok.")
	l["cash"] = int(l["cash"]) + n
	Progress.add_ryo(-n)
	say_add(mine(), -4)
	return T("Kasadan %d Ryō aldın. Büyükler deftere baktı ama bir şey demedi.") % -n


# ------------------------------------------------------------------ zaman
static func tick(dt: float) -> void:
	_t -= dt
	if _t > 0.0 or Game.profile.is_empty() or Game.player == null or lead().is_empty() or not WorldPeople.data().get("init", false):
		return
	_t = 3.0
	if not is_head():
		return
	var l := lead()
	var vid := String(l["vid"])
	var c := String(l["c"])
	var now: float = Aging.clock()
	if not vid in Kage.GREAT:   # küçük köyde klan siyaseti dönmüyor: yalnız bu klan için döner
		_pt -= 3.0
		if _pt <= 0.0:
			_pt = float(CP().TICK)
			CP()._clan_tick(vid, c)
	if now >= float(l["due"]):
		l["due"] = now + SEASON
		var g := dues(vid, c)
		l["cash"] = int(l["cash"]) + g
		Hud.msg(T("%s klanının aidatı toplandı: +%d Ryō.") % [CP().cn(c), g], Color(0.95, 0.88, 0.7), 4.0)
	for j in (l["jobs"] as Array).duplicate():
		if now >= float(j["end"]):
			l["jobs"].erase(j)
			_back(vid, c, j)
	if c != OWN and say(c) <= 0:
		Game.profile.erase("clan_lead")
		Hud.banner(T("KLAN YENİ BAŞ SEÇTİ"), T("Büyükler sözünü artık dinlemiyor; eski baş yerine döndü."), Color(1, 0.6, 0.5))
		return
	if Kage.is_kage():
		return
	var q: Dictionary = l.get("req", {})
	if q.is_empty():
		if now >= float(l["req_at"]):
			l["req"] = _new_req(vid, c)
	elif now >= float(q["until"]):
		l["req"] = {}
		l["req_at"] = now + SEASON * 0.6
		CP().change(vid, c, -8)
		Hud.msg(T("Kage'nin isteğini yanıtsız bıraktın (−8 bağlılık)."), Color(1, 0.6, 0.5), 4.0)
	elif not q.get("told", false) and not Missions.quiet() and not Hud.dialog_open() and Game.now() > float(Game.player.fight_until):
		if LazyFx.g("VillageFall").vid_at(Game.player.global_position, 1.0) == vid and not (Interiors.inst != null and Interiors.inst.inside != ""):
			q["told"] = true
			LazyFx.g("ClanIssues").messenger(vid, c, T("%s klanının başı sensin, değil mi? Kage seni huzuruna çağırıyor.") % CP().cn(c), true)


static func _back(vid: String, c: String, j: Dictionary) -> void:
	var m: Dictionary = CF().rec(vid, c)["m"]
	var lost := []
	var risk: float = 0.08 if String(j["k"]) == "sinir" else float(JOBS[String(j["rank"])]["risk"])
	for id in j["ids"]:
		if not m.has(id) or m[id].get("d", false):
			continue
		m[id].erase("away")
		if LazyFx.g("Zincir").birik(lead(), "risk", risk):
			lost.append(CF().pname(m[id], c))
			CF().kill_one(vid, c, m[id], "görevde öldü")
	if not lost.is_empty():
		say_add(c, -6 * lost.size())
		LazyFx.g("Journal").add(T("%s görevden dönmedi.") % ", ".join(lost), "milestone")
	var dead: String = (" " + T("%s görevden dönmedi.") % ", ".join(lost)) if not lost.is_empty() else ""
	if String(j["k"]) == "sinir":
		CP().change(vid, c, 6)
		Hud.msg(T("Sınıra gönderdiğin ninjalar nöbetini bitirdi (+6 bağlılık).") + dead, Color(0.95, 0.88, 0.7), 5.0)
	elif not LazyFx.g("Zincir").birik(lead(), "acik", 1.0 - float(j["p"])):
		lead()["cash"] = int(lead()["cash"]) + int(JOBS[String(j["rank"])]["pay"])
		CP().change(vid, c, 1)
		Hud.msg(T("Klanın %s rütbe işi bitti: kasaya +%d Ryō.") % [String(j["rank"]), int(JOBS[String(j["rank"])]["pay"])] + dead, Color(0.7, 0.95, 0.7), 5.0)
	else:
		Hud.msg(T("Klanın %s rütbe işi başarısız oldu.") % String(j["rank"]) + dead, Color(1, 0.6, 0.5), 5.0)


# ------------------------------------------------------------------ Kage'nin huzuru
static func _new_req(vid: String, c: String) -> Dictionary:
	var ks := ["vergi", "is"]
	if ninjas_free(vid, c).size() >= 3:
		ks.append("asker")
	var foe := _foe(vid, c)
	if foe != "":
		ks.append("baris")
	var last := String(lead().get("last", ""))
	if ks.size() > 1:
		ks.erase(last)
	var k: String = ks.pick_random()
	lead()["last"] = k
	var n: int = CF().ninjas(vid, c).size()
	return {"k": k, "until": Aging.clock() + SEASON, "told": false, "n": {"vergi": 300 + 25 * n, "asker": clampi(int(n / 4.0), 1, 6), "is": randi() % ORDERS.size(), "baris": 0}[k], "foe": foe}


static func _foe(vid: String, c: String) -> String:
	var out := ""
	var low := 0
	for o in CP().clans_of(vid):
		if o != c and int(CP().tie(vid, c, o)) < low:
			low = int(CP().tie(vid, c, o))
			out = o
	return out


## Kage'nin makamındaki seçenekler (Progress._mission_board)
static func kage_opts(it: Dictionary) -> Array:
	if Kage.is_kage() or Orgs.is_rogue():
		return []
	if is_head():
		return [{"label": T("Klanım adına huzurundayım") + (" (!)" if not (lead().get("req", {}) as Dictionary).is_empty() else ""), "cb": func(): audience(it)}]
	if mine() == "" and int(Game.profile.get("rank", 0)) >= 1:
		return [{"label": T("Kendi klanımı kurmak istiyorum"), "cb": func(): _ask_found(it)}]
	return []


static func _who(it: Dictionary) -> String:
	return String(it.get("giver", Kage.kage_name(Progress.home())))


static func _ask_found(it: Dictionary) -> void:
	var why := found_why()
	if why != "":
		Hud.dialog(_who(it), why, [])
		return
	Hud.dialog(_who(it), T("Yeni bir klan, köyün sırtına ya yeni bir yük ya da yeni bir omuz olur. Hangisi olacağına sen karar vereceksin. İki hane seninle gelmeye razı; kuruluş 20.000 Ryō."), [
		{"label": T("Adını ve armasını yazayım"), "cb": func():
			form = true
			_page()},
		{"label": T("Biraz daha düşüneyim"), "cb": func(): pass}])


static func audience(it: Dictionary) -> void:
	var vid: String = Progress.home()
	var c := mine()
	var l := lead()
	var who := _who(it)
	var q: Dictionary = l.get("req", {})
	if not q.is_empty():
		var txt: String = {"vergi": T("Köyün surları onarım istiyor. Klanından %d Ryō katkı bekliyorum.") % int(q["n"]),
			"asker": T("Sınır nöbeti zayıf kaldı. Klanından %d ninjayı bir mevsimliğine istiyorum. Hepsi dönmeyebilir; bunu bilerek karar ver.") % int(q["n"]),
			"is": T(String(ORDERS[int(q["n"]) % ORDERS.size()]["b"])),
			"baris": T("%s klanıyla aranız kötü. İki klan aynı köyde sırt sırta dövüşecek; bu işi masada bitir. Ziyafeti senin klanın versin (1.500 Ryō).") % CP().cn(String(q["foe"]))}[String(q["k"])]
		Hud.dialog(who, txt, [
			{"label": T("Kabul ediyorum"), "cb": func(): Hud.dialog(who, accept(vid, c), [])},
			{"label": T("Klanım bunu yapmayacak"), "cb": func(): Hud.dialog(who, refuse(vid, c), [])},
			{"label": T("Biraz daha düşüneyim"), "cb": func(): pass}])
		return
	var rel := int(CP().rec(vid, c)["rel"])
	var hi: String = T("Klanın bu köyün direklerinden biri. Söyle, ne istiyorsun?") if rel >= 40 else (T("Dinliyorum. Kısa tut.") if rel >= 0 else T("Klanının bana ne kadar kızgın olduğunu biliyorum. Yine de geldin; konuş."))
	var op := [{"label": T("Klanıma ödenek istiyorum"), "cb": func(): Hud.dialog(who, ask(vid, c, "odenek"), [])}]
	if vid in Kage.GREAT:   # konsey yalnız büyük köylerde toplanır
		op.append({"label": T("Konseyde koltuk istiyorum"), "cb": func(): Hud.dialog(who, ask(vid, c, "koltuk"), [])})
	op.append({"label": T("Mahalleme yeni ev istiyorum"), "cb": func(): Hud.dialog(who, ask(vid, c, "ev"), [])})
	op.append({"label": T("Yalnız saygımı sunmaya geldim"), "cb": func(): pass})
	Hud.dialog(who, hi, op)


static func _req_end() -> void:
	lead()["req"] = {}
	lead()["req_at"] = Aging.clock() + SEASON * randf_range(0.5, 0.9)


static func accept(vid: String, c: String) -> String:
	var l := lead()
	var q: Dictionary = l["req"]
	match String(q["k"]):
		"vergi":
			if int(l["cash"]) < int(q["n"]):
				return T("Kasanda bu kadar para yok. Toplayınca yine gel.")
			l["cash"] = int(l["cash"]) - int(q["n"])
			CP().change(vid, c, 9)
		"asker":
			var fr := ninjas_free(vid, c)
			fr.sort_custom(func(a, b): return int(a["r"]) > int(b["r"]))
			if fr.size() < int(q["n"]):
				return T("Klanının boşta o kadar ninjası yok. Dönmelerini bekle, sonra yine gel.")
			var end: float = Aging.clock() + SEASON
			var tm := fr.slice(0, int(q["n"]))
			for p in tm:
				p["away"] = end
			l["jobs"].append({"k": "sinir", "rank": "C", "ids": tm.map(func(p): return String(p["id"])), "end": end, "p": 1.0})
			CP().change(vid, c, 8)
		"is":
			if not Missions.active().is_empty():
				return T("Elindeki işi bitir, sonra konuşalım.")
			var e: Dictionary = ORDERS[int(q["n"]) % ORDERS.size()]
			Missions.accept({"title": e["t"], "rank": "B", "village": vid, "giver": Kage.kage_name(vid), "brief": e["b"], "hook": "ClanLead.done", "cl": ["kage", vid, c], "steps": [_step(e, vid)]})
		"baris":
			if int(l["cash"]) < 1500:
				return T("Kasanda bu kadar para yok. Toplayınca yine gel.")
			l["cash"] = int(l["cash"]) - 1500
			CP().tie_add(vid, c, String(q["foe"]), 25)
			CP().change(vid, c, 7)
	_req_end()
	return T("Köy bunu unutmaz.")


static func refuse(vid: String, c: String) -> String:
	_req_end()
	CP().change(vid, c, -12)
	say_add(c, 3)
	return T("Açık sözlülüğünü not ettim. Klanının adı da deftere yazıldı.")


static func ask(vid: String, c: String, k: String) -> String:
	var l := lead()
	var r: Dictionary = CP().rec(vid, c)
	if Aging.clock() < float(l.get("ask_at", 0.0)):
		return T("Bu mevsim bir isteğini dinledim. Köyde tek klan seninki değil.")
	var rel := int(r["rel"])
	match k:
		"odenek":
			if rel < 10:
				return T("Bana sırtını dönen klana hazineyi açamam. Önce aramızı düzelt.")
			l["cash"] = int(l["cash"]) + 3000
			l["ask_at"] = Aging.clock() + SEASON
			return T("Hazineden 3.000 Ryō ayırdım. Hesabını isterim.")
		"koltuk":
			if r.get("seat", false):
				return T("Klanının zaten bir koltuğu var.")
			if rel < 25:
				return T("Konsey, güvendiklerimin masasıdır. Klanın henüz orada değil.")
			var t: String = CP().toggle_seat(vid, c)
			if r.get("seat", false):
				l["ask_at"] = Aging.clock() + SEASON
			return T(t) if not r.get("seat", false) else T("Koltuk senin klanının. Orada söylenen söz, orada kalır.")
	if rel < 15:
		return T("Bana sırtını dönen klana hazineyi açamam. Önce aramızı düzelt.")
	var got: Array = CF().extend_district(vid, c, 2)
	if got.is_empty() or int(got[1]) == 0:
		return T("Köyde şu an boş ev yok.")
	l["ask_at"] = Aging.clock() + SEASON
	CP().tie_add(vid, c, String(got[0]), -10)
	return T("%d ev senin mahallene geçti. %s ailesi bundan hoşlanmadı, bil.") % [int(got[1]), CP().cn(String(got[0]))]


## Yapay zekâ eşitliği: Kage aynı emirleri öbür klanlara da verir; bağlı klan yerine getirir, kırgın klan reddeder
static func npc_order(vid: String, c: String) -> void:
	if CP().player_kage_of(vid) or leads(vid, c) or not LazyFx.g("Zincir").birik(CP().rec(vid, c), "emir", 0.1):
		return
	if int(CP().rec(vid, c)["rel"]) < 0:
		CP().change(vid, c, -6)
		return
	CP().change(vid, c, 4)
	if LazyFx.g("Zincir").birik(CP().rec(vid, c), "sehit", 0.15):
		CF().kill(vid, c, 1, "sınır nöbetinde öldü")


# ------------------------------------------------------------------ Tab > Klan sayfası
static func form_card(main: Node) -> Control:
	var U = LazyFx.g("UI")
	var card = U.card(U.ACCENT)
	var row = U.hbox(18)
	card.add_child(row)
	var again := func(): Menus.ninja_menu(main, "clan")
	row.add_child(_crest_rect(int(_f["crest"]), COLS[int(_f["col"])][1], 150))
	var v = U.vbox(10)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(v)
	v.add_child(U.label(T("Klanını kur"), 26, U.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
	var ed := LineEdit.new()
	ed.text = String(_f["name"])
	ed.placeholder_text = T("Klanının adı")
	ed.max_length = 14
	ed.custom_minimum_size = Vector2(320, 44)
	ed.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	ed.add_theme_font_size_override("font_size", 18)
	ed.text_changed.connect(func(t): _f["name"] = t)
	v.add_child(ed)
	v.add_child(Menus._arrow_row("Arma", CRESTS.map(func(x): return T(x)), int(_f["crest"]), func(i):
		_f["crest"] = i
		again.call()))
	v.add_child(Menus._arrow_row("Renk", COLS.map(func(x): return T(String(x[0]))), int(_f["col"]), func(i):
		_f["col"] = i
		again.call()))
	var b = U.button(T("Klanı kur (20.000 Ryō)"), func():
		var w := found(String(_f["name"]), int(_f["crest"]), int(_f["col"]))
		if w != "":
			Hud.msg(w, Color(1, 0.6, 0.5), 4.0)
		else:
			again.call(), 300)
	b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	v.add_child(b)
	return card


static func _crest_rect(i: int, col: Color, px: int) -> TextureRect:
	var t := TextureRect.new()
	t.texture = crest(i)
	t.modulate = col
	t.custom_minimum_size = Vector2(px, px)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return t


static func lead_card(main: Node, vid: String, c: String) -> Control:
	var U = LazyFx.g("UI")
	var l := lead()
	var card = U.card(U.GOLD)
	var row = U.hbox(18)
	card.add_child(row)
	if c == OWN:
		row.add_child(_crest_rect(int(own()["crest"]), color(), 110))
	var v = U.vbox(9)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(v)
	var act := func(t: String):
		Hud.msg(t, Color(0.95, 0.88, 0.7), 4.0)
		Menus.ninja_menu(main, "clan")
	v.add_child(U.label(T("Klan yönetimi"), 22, U.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
	v.add_child(U.label(T("Kasa: %d Ryō   •   Mevsimlik aidat: %d Ryō   •   Klanda sözün: %d / 100") % [int(l["cash"]), dues(vid, c), say(c)], 15, U.TEXT))
	var fr := ninjas_free(vid, c).size()
	v.add_child(U.label(T("Boşta ninja: %d") % fr, 14, U.MUTED))
	if c == OWN:   # arma ve renk sonradan da değişir (2027-01-01 oyuncu: "can't change crest")
		v.add_child(Menus._arrow_row("Arma", CRESTS.map(func(x): return T(x)), int(own()["crest"]), func(i):
			own()["crest"] = i
			Game.save_soon()
			Menus.ninja_menu(main, "clan")))
		v.add_child(Menus._arrow_row("Renk", COLS.map(func(x): return T(String(x[0]))), int(own()["col"]), func(i):
			own()["col"] = i
			Game.save_soon()
			Menus.ninja_menu(main, "clan")))
		var uy := uyeler(vid, c)
		if not uy.is_empty():
			var ul = U.label(T("Ailen ve dostların: %s") % ", ".join(uy.map(func(x): return String(Friends.all()[x]["name"]))), 14, U.TEXT)
			ul.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			v.add_child(ul)
		var dv := davetliler()
		if dv.is_empty():
			v.add_child(U.label(T("Klana davet: uygun kimse yok. Ailen hep gelir; dostların bağ 50, başka klandan olanlar bağ 75 ister."), 14, U.MUTED))
		else:
			var di := maxi(0, dv.find(_davet))
			_davet = String(dv[di])
			v.add_child(Menus._arrow_row("Davet", dv.map(func(x): return String(Friends.all()[x]["name"]) + (" (%s)" % T("ailen") if LazyFx.g("KinDrama").is_family(x) else "")), di, func(i): _davet = String(dv[i])))
			var db = U.button(T("Klana davet et"), func(): act.call(katil(_davet)), 210)
			db.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
			v.add_child(db)
	for j in l["jobs"]:
		var kn: String = T("Sınır nöbeti") if String(j["k"]) == "sinir" else T("%s rütbe iş") % String(j["rank"])
		v.add_child(U.label("%s: %s" % [kn, T("%d ninja, %d gün kaldı") % [(j["ids"] as Array).size(), maxi(1, int(ceil((float(j["end"]) - Aging.clock()) / (Aging.YEAR / 365.0))))]], 14, U.TEXT))
	var ks: Array = JOBS.keys()
	v.add_child(Menus._arrow_row("İş", ks.map(func(k): return T("%s rütbe: %d ninja, %d Ryō, başarı %%%d") % [k, int(JOBS[k]["n"]), int(JOBS[k]["pay"]), int(round(chance(_team(vid, c, k), k) * 100.0))]), _rank, func(i): _rank = i))
	var a = U.hbox(10)
	v.add_child(a)
	a.add_child(U.button(T("Ninja gönder"), func(): act.call(send(vid, c, ks[_rank])), 190))
	a.add_child(U.button(T("Yeni hane al (3.000)"), func(): act.call(household(vid, c)), 230))
	var ad: Array = raisable(vid, c)
	if ad.is_empty() or Aging.clock() < float(l.get("raise_at", 0.0)):
		v.add_child(U.label(raise_state(vid, c), 14, U.MUTED))
	else:
		var sec := 0
		for k in ad.size():
			if String(ad[k][0]["id"]) == _yetis:
				sec = k
		var kim := String(ad[sec][0]["id"])
		v.add_child(Menus._arrow_row("Yetiştir", ad.map(func(x): return T("%s (%d yaşında): %s, %d Ryō") % [CF().pname(x[0], c), int(CF().years(x[0])), T("chūnin") if int(x[1]) == 2 else T("jōnin"), int(x[2])]), sec, func(i):
			_yetis = String(ad[i][0]["id"])
			Menus.ninja_menu(main, "clan")))
		var yb = U.button(T("Üye yetiştir"), func(): act.call(raise(vid, c, kim)), 190)
		yb.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		v.add_child(yb)
	var b = U.hbox(10)
	v.add_child(b)
	b.add_child(U.button(T("Toplantı yap (1.000)"), func(): act.call(gather(vid, c)), 230))
	b.add_child(U.button(T("Kasaya 1.000 koy"), func(): act.call(cash(1000)), 190))
	b.add_child(U.button(T("Kasadan 1.000 al"), func(): act.call(cash(-1000)), 190))
	var q: Dictionary = l.get("req", {})
	if not q.is_empty() and not Kage.is_kage():
		v.add_child(U.label(T("Kage seni huzurunda bekliyor. Makamına gidip klanın adına konuş."), 15, Color(1, 0.8, 0.45)))
	return card
