extends RefCounted
## Mülk (2026-12-25, oyuncu önerisi "Build Your Legacy: buy properties, hire NPCs, build your own reputation").
## Köylerdeki gerçek dükkânlar satın alınır (çay evi, eczane, terzi, parşömenci, silahçı, han): her oyun gününde o köyün hâline göre
## kazanır (savaş, alarm, yıkık bina, ünün, fiyatın). Para dükkânın kasasında birikir; işletmeci tutarsan sana gelir. Tanıdıklarını ya
## da köyün ninjalarını işletmeci / koruma yaparsın, gündüz dükkânın kapısında dururlar. Korumasız dükkâna hırsız ve haraççı dadanır:
## haraççı dükkânın gerçek kapısında bekler, gidip çözersin. Köyünden kaçarsan mallarına el konur; ölünce mirasçına kalır.
const GUN := 1200.0   # bir oyun günü (sn)
const TUR := {
	"teahouse": {"ad": "Dango ve Çay Evi", "bedel": 12000, "gelir": 620},
	"tailor": {"ad": "Terzi", "bedel": 16000, "gelir": 800},
	"pharmacy": {"ad": "Eczane", "bedel": 18000, "gelir": 900},
	"scrolls": {"ad": "Parşömenci", "bedel": 24000, "gelir": 1150},
	"weapon_shop": {"ad": "Silah Dükkânı", "bedel": 30000, "gelir": 1400},
	"inn": {"ad": "Han (Ryokan)", "bedel": 36000, "gelir": 1650},
}
const BUYUK := ["konoha", "suna", "kiri", "kumo", "iwa"]
const FIYAT := ["Ucuz", "Normal", "Pahalı"]
const KASA_GUN := 6.0   # kasa bu kadar günlük geliri tutar; dolunca fazlası boşa gider (uğra ya da işletmeci tut)
const ITIBAR_EN_AZ := 10
const BAG_EN_AZ := 25

static var _t := 0.0
static var _sahne := {}   # kapıdaki haraççılar: {"k", "foes", "asama"}


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func F():
	return LazyFx.g("Friends")


static func D() -> Dictionary:
	if not Game.profile.get("mulk") is Dictionary:
		Game.profile["mulk"] = {"dukkan": {}, "gun": int(Aging.clock() / GUN)}
	return Game.profile["mulk"]


static func hepsi() -> Dictionary:
	return D()["dukkan"]


static func anahtar(vid: String, tur: String) -> String:
	return vid + "|" + tur


static func ad(r: Dictionary) -> String:
	return "%s — %s" % [T(String(TUR[r["tur"]]["ad"])), WorldPeople.vname(String(r["vid"]))]


static func bedel(vid: String, tur: String) -> int:
	return int(round(int(TUR[tur]["bedel"]) * (1.0 if vid in BUYUK else 0.7) / 100.0)) * 100


static func gelir(r: Dictionary) -> float:
	return float(TUR[r["tur"]]["gelir"]) * (1.0 if String(r["vid"]) in BUYUK else 0.7)


## Mülkün ünü (Renown.fame): dükkân sahibi köyde tanınır
static func un() -> int:
	if Game.profile.is_empty() or not Game.profile.has("mulk"):
		return 0
	return mini(hepsi().size() * 3, 15)


# ------------------------------------------------------------------ dükkânın içi: ilan / defter panosu
## Interiors.enter: dükkân odası kurulunca kapının yanına ilan panosu (boş yer ölçülerek)
static func oda(I: Node, tur: String) -> void:
	if not TUR.has(tur) or I.room == null:
		return
	var vid := _koy_of(I)
	if vid == "" or not String(I.door.get("vid", vid)) in ["", vid]:
		return
	await I.get_tree().physics_frame
	await I.get_tree().physics_frame
	if I.room == null:
		return
	var r: Dictionary = hepsi().get(anahtar(vid, tur), {})
	var yer := _bos_yer(I)
	if yer.is_empty():
		yer = {"x": 1.4, "d": 1.3, "a": 0.0, "bos": true}
	else:
		var n: Node3D = (load("res://assets/world_bl/interiors/f/f_board.glb") as PackedScene).instantiate()
		I.room.add_child(n)
		n.name = "MulkPano"
		n.global_position = I.L(float(yer["x"]), 0.0, float(yer["d"]))
		n.rotation.y = float(yer["a"])
		n.scale = Vector3(0.62, 0.86, 0.8)
		load("res://scripts/world/villages_bl.gd").vcol_fix(n)
	I.act(float(yer["x"]), float(yer["d"]), 1.5, "mulk", T("[F] Dükkânının defteri") if not r.is_empty() else T("[F] İlan: dükkân devren satılık"), {"vid": vid, "tur": tur})
	if not r.is_empty():
		Hud.msg(T("Hoş geldin, patron. Kasada %d Ryō var.") % int(r["kasa"]), Color(1, 0.88, 0.6), 4.0)


static func _koy_of(I: Node) -> String:
	var v := String(I._door_vid())
	return v if Game.village(v).size() > 0 else ""


## Ön duvarın dibinde ya da yan duvarda 1.2 x 1.2 m boş yer
static func _bos_yer(I: Node) -> Dictionary:
	var sp: PhysicsDirectSpaceState3D = I.room.get_world_3d().direct_space_state
	var o: Vector3 = I.L(0, 2.1, 1.6)
	var duv := {}
	for y in [[-1.0, Vector3.LEFT], [1.0, Vector3.RIGHT]]:
		var h := sp.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + (y[1] as Vector3) * 14.0, 1))
		duv[y[0]] = o.distance_to(h["position"]) if not h.is_empty() else 4.0
	var adaylar := []
	for x10 in range(17, 60, 3):
		for s in [1.0, -1.0]:
			if x10 * 0.1 < float(duv[s]) - 0.75:
				adaylar.append({"x": x10 * 0.1 * s, "d": 0.32, "a": PI})
	for d10 in range(12, 60, 4):
		for s in [1.0, -1.0]:
			adaylar.append({"x": (float(duv[s]) - 0.3) * s, "d": d10 * 0.1, "a": -s * PI * 0.5})
	var sh := BoxShape3D.new()
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = sh
	q.collision_mask = 1
	for a in adaylar:
		var yan: bool = absf(absf(float(a["a"])) - PI * 0.5) < 0.1
		sh.size = Vector3(0.24 if yan else 1.25, 1.1, 1.25 if yan else 0.24)
		q.transform = Transform3D(Basis.IDENTITY, I.L(a["x"], 0.75, a["d"]))
		if not sp.intersect_shape(q, 1).is_empty():
			continue
		sh.size = Vector3(0.8, 1.1, 0.8)   # önü de boş: başına geçilsin
		var on := Vector2(-signf(a["x"]) * 0.75, 0) if yan else Vector2(0, 0.75)
		q.transform = Transform3D(Basis.IDENTITY, I.L(a["x"] + on.x, 0.75, a["d"] + on.y))
		if sp.intersect_shape(q, 1).is_empty() and not I.items.any(func(it): return String(it.get("kind", "")) != "exit" and (it["pos"] as Vector3).distance_to(I.L(a["x"], 0, a["d"])) < 1.8):
			return a
	return {}


static func pano(it: Dictionary) -> void:
	LazyFx.g("MulkPanel").ac(String(it["vid"]), String(it["tur"]))


# ------------------------------------------------------------------ alma / satma
## "" = alınabilir, yoksa sebebi
static func neden_alinmaz(vid: String, tur: String) -> String:
	if Orgs.is_rogue() and String(Game.profile.get("village", "")) == vid:
		return T("Bu köyün kaçağısın: burada mal sahibi olamazsın.")
	if vid != Progress.home() and LazyFx.g("WorldRelations").at_war(vid, Progress.home()):
		return T("Köyün bu köyle savaşta: yabancıya dükkân satılmaz.")
	if Missions.rep(vid) < ITIBAR_EN_AZ:
		return T("Dükkân sahibi seni yeterince tanımıyor: bu köydeki itibarın %d olmalı (şu an %d).") % [ITIBAR_EN_AZ, Missions.rep(vid)]
	if int(Game.profile.get("ryo", 0)) < bedel(vid, tur):
		return T("Yeterli Ryō yok.")
	return ""


static func al(vid: String, tur: String) -> bool:
	if hepsi().has(anahtar(vid, tur)) or neden_alinmaz(vid, tur) != "":
		return false
	Progress.add_ryo(-bedel(vid, tur))
	var kp: Vector3 = _kapi_bul(vid, tur)
	var r := {"vid": vid, "tur": tur, "kasa": 0, "fiyat": 1, "yon": "", "kor": "", "toplam": 0, "defter": [], "dert": {}, "kapi": [kp.x, kp.y, kp.z] if kp != Vector3.INF else []}
	hepsi()[anahtar(vid, tur)] = r
	yaz(r, T("Dükkânı devraldın"), 0)
	Sfx.play("coin")
	Hud.banner(T("DÜKKÂN SENİN"), ad(r), Color(1, 0.85, 0.5))
	Game.save_soon()
	return true


static func sat(k: String) -> void:
	var r: Dictionary = hepsi().get(k, {})
	if r.is_empty():
		return
	_bosalt(r)
	Progress.add_ryo(int(bedel(String(r["vid"]), String(r["tur"])) * 0.7) + int(r["kasa"]))
	hepsi().erase(k)
	Sfx.play("coin")
	Game.save_soon()


static func kasa_al(r: Dictionary) -> void:
	if int(r["kasa"]) <= 0:
		return
	Progress.add_ryo(int(r["kasa"]))
	r["kasa"] = 0
	Sfx.play("coin")
	Game.save_soon()


static func yaz(r: Dictionary, metin: String, para: int) -> void:
	(r["defter"] as Array).push_front([int(Aging.clock() / GUN), metin, para])
	if (r["defter"] as Array).size() > 12:
		(r["defter"] as Array).resize(12)


## Dükkânın sokaktaki gerçek kapısı (köy yüklüyse); yoksa Vector3.INF
static func _kapi_bul(vid: String, tur: String) -> Vector3:
	if Interiors.inst != null and Interiors.inst.inside == tur and _koy_of(Interiors.inst) == vid:
		return Interiors.inst.door.get("out", Interiors.inst.door["pos"])
	for it in Interact.items:
		if String(it.get("room", "")) == tur and String(it.get("kind", "")) == "enter" and String(LazyFx.g("VillageFall").vid_at(it["pos"], 1.1)) == vid:
			return it.get("out", it["pos"])
	return Vector3.INF


static func kapi(r: Dictionary) -> Vector3:
	var k: Array = r.get("kapi", [])
	return Vector3(float(k[0]), float(k[1]), float(k[2])) if k.size() == 3 else Vector3.INF


# ------------------------------------------------------------------ eleman
static func guc(fid: String) -> int:
	var f: Dictionary = F().all().get(fid, {})
	var p: Dictionary = WorldPeople.get_p(String(f.get("wid", "")))
	if not p.is_empty():
		return int(p.get("level", 10))
	return maxi(int(f.get("pupil_lv", 0)), [16, 38, 70, 95][clampi(int(f.get("rank", 0)), 0, 3)])


static func ucret(fid: String, rol: String) -> int:
	return 60 + guc(fid) * 2 if rol == "kor" else 130


## Bu işe girebilecekler: {"fid"} tanıdığın ya da {"wid"} köyün ninjası
static func adaylar(vid: String, rol: String) -> Array:
	var out := []
	for fid in F().all():
		var f: Dictionary = F().all()[fid]
		if String(f.get("village", "")) != vid or String(f.get("status", "")) != "" or f.get("rogue", false) or f.has("dukkan") or f.get("party", false):
			continue
		if int(f.get("bond", 0)) < BAG_EN_AZ or String(f.get("squad_key", "")) == "sensei" or String(f.get("kage", "")) != "" or not F().available(f):
			continue
		if rol == "kor" and not f.get("ninja", true):
			continue
		out.append({"fid": fid, "ad": String(f["name"]), "guc": guc(fid), "ucret": ucret(fid, rol), "not": T("Tanıdığın")})
	var kisi: Array = WorldPeople.all().values().filter(func(p): return WorldPeople.alive(p) and not WorldPeople.is_rogue(p) and String(p.get("village", "")) == vid \
		and int(p.get("rank", 0)) <= 1 and String(p.get("kage", "")) == "" and WorldDay.friend_of(String(p["id"])) == "")
	var g := int(Aging.clock() / GUN)
	kisi.sort_custom(func(a, b): return hash("%s%d" % [a["id"], g]) < hash("%s%d" % [b["id"], g]))   # her gün başkaları iş arar
	for p in kisi.slice(0, 3):
		var u: int = 60 + int(p["level"]) * 2 if rol == "kor" else 130
		out.append({"wid": String(p["id"]), "ad": String(p["name"]), "guc": int(p["level"]), "ucret": u, "not": T("İş arıyor")})
	return out


static func ise_al(k: String, rol: String, a: Dictionary) -> void:
	var r: Dictionary = hepsi().get(k, {})
	if r.is_empty():
		return
	var fid := String(a.get("fid", ""))
	if fid == "":
		fid = _tanis(WorldPeople.get_p(String(a["wid"])))
	if fid == "":
		return
	cikar(k, rol)
	r[rol] = fid
	F().all()[fid]["dukkan"] = k + "|" + rol
	F().log_event(F().all()[fid], T("Dükkânında işe başladı: %s") % ad(r))
	yaz(r, T("%s işe başladı") % String(F().all()[fid]["name"]), 0)
	Game.save_soon()


static func cikar(k: String, rol: String) -> void:
	var r: Dictionary = hepsi().get(k, {})
	var fid := String(r.get(rol, ""))
	if fid == "":
		return
	if F().all().has(fid):
		F().all()[fid].erase("dukkan")
	r[rol] = ""


static func _bosalt(r: Dictionary) -> void:
	for rol in ["yon", "kor"]:
		cikar(anahtar(String(r["vid"]), String(r["tur"])), rol)


## Köyün gerçek ninjası işe girince tanıdığın olur (adı, klanı, gücü, ailesi dünya kaydından; WorldDay.meet ile aynı alanlar)
static func _tanis(p: Dictionary) -> String:
	if p.is_empty():
		return ""
	var fid: String = F()._make_friend(String(p["name"]), String(p["clan"]), WorldPeople.look_of(p), 15, T("Dükkânında çalışıyor"))
	var f: Dictionary = F().all()[fid]
	f["wid"] = String(p["id"])
	f["eye"] = (p.get("eye", [0, 0]) as Array).duplicate()
	f["rank"] = clampi(int(p["rank"]), 0, 3)
	f["element"] = String((p["els"] as Array)[0])
	f["village"] = String(p["village"])
	f["born_t"] = Aging.aclock() - Aging.person_years(p) * Aging.YEAR
	return fid


## Friends.job_of: gündüz dükkânının başında ("" = dükkânda değil)
static func isi(f: Dictionary) -> String:
	return "dükkân" if f.has("dukkan") and not HomeLife.night() else ""


## Friends._job_pos: kapının iki yanı (işletmeci sağda, koruma solda)
static func is_yeri(f: Dictionary) -> Vector3:
	var s := String(f.get("dukkan", "")).split("|")
	if s.size() < 3:
		return Vector3.INF
	var r: Dictionary = hepsi().get(s[0] + "|" + s[1], {})
	if r.is_empty():
		f.erase("dukkan")
		return Vector3.INF
	var q := kapi(r)
	if q == Vector3.INF:
		q = _kapi_bul(s[0], s[1])
	return q + Vector3(1.7 if s[2] == "yon" else -1.7, 0, 0.6) if q != Vector3.INF else q


# ------------------------------------------------------------------ gün
## Bugün neden kapalı ("" = açık)
static func kapali(r: Dictionary) -> String:
	var vid := String(r["vid"])
	if vid != Progress.home() and LazyFx.g("WorldRelations").at_war(vid, Progress.home()):
		return "Savaş var: yabancının dükkânı mühürlendi"
	if Orgs.blood_on(vid):
		return "Köy alarmda: sokaklar boş"
	var q := kapi(r)
	if q != Vector3.INF and not (LazyFx.g("VillageBlast").yikik(q) as Dictionary).is_empty():
		return "Bina yıkık, ustalar onarıyor"
	return ""


## Bir günün hesabı
static func gun(k: String) -> void:
	var r: Dictionary = hepsi()[k]
	var vid := String(r["vid"])
	for rol in ["yon", "kor"]:   # ölen, kaçan, köyden ayrılan eleman işi bırakır
		var fid := String(r[rol])
		if fid == "":
			continue
		var f: Dictionary = F().all().get(fid, {})
		if f.is_empty() or String(f.get("status", "")) != "" or String(f.get("village", vid)) != vid:
			yaz(r, T("%s artık çalışmıyor") % String(f.get("name", "?")), 0)
			cikar(k, rol)
	var nd := kapali(r)
	if nd != "":
		yaz(r, T(nd), 0)
		return
	var g := gelir(r) * randf_range(0.82, 1.18)
	var un_k: float = LazyFx.g("Renown").fame() / 100.0
	match int(r["fiyat"]):
		0:   # ucuz: kalabalık, köy memnun
			g *= 0.82
			Missions._rep(vid, 1)
		1:
			g *= 1.0 + un_k * 0.25
		2:   # pahalı: yalnız saygı duyulan sahibin dükkânı bu fiyata dolar
			g *= 0.62 + clampf(Missions.rep(vid) / 100.0, 0.0, 1.0) * 0.45 + un_k * 0.5
			if LazyFx.g("Zincir").birik(r, "pahali", 0.5):
				Missions._rep(vid, -1)
	var yon := String(r["yon"])
	var kor := String(r["kor"])
	if yon != "":
		g *= 1.15 + clampf(int(F().all()[yon].get("bond", 0)) / 100.0, 0.0, 1.0) * 0.2   # seni seven daha iyi çalışır
	if not (r["dert"] as Dictionary).is_empty():   # haraççı dadanmış: kazancın çoğu onlara
		g *= 0.35
	var masraf := 0
	for rol in ["yon", "kor"]:
		if String(r[rol]) != "" and F().available(F().all()[r[rol]]):
			masraf += ucret(String(r[rol]), rol)
	var net := int(g) - masraf
	r["toplam"] = int(r["toplam"]) + net
	yaz(r, T("Günün kazancı") if (r["dert"] as Dictionary).is_empty() else T("Günün kazancı (haraççılar payını aldı)"), net)
	if yon != "" and F().available(F().all()[yon]):
		Progress.add_ryo(net + int(r["kasa"]))
		r["kasa"] = 0
		D()["gelen"] = int(D().get("gelen", 0)) + net
	else:
		r["kasa"] = clampi(int(r["kasa"]) + net, 0, int(gelir(r) * KASA_GUN))
	_bela(k, r, kor)


## Hırsız ya da haraççı: korumasız dükkânda sık, korumalıda seyrek (korumanın gücü köyün belalısına yeterse iş orada biter)
static func _bela(k: String, r: Dictionary, kor: String) -> void:
	if not (r["dert"] as Dictionary).is_empty() or not LazyFx.g("Zincir").birik(r, "bela", 0.13 if kor == "" else 0.07):
		return
	var lv := randi_range(12, 34) + (10 if String(r["vid"]) in BUYUK else 0)
	var f: Dictionary = F().all().get(kor, {})
	if kor != "" and F().available(f):
		var fark := guc(kor) - lv
		if fark >= 0:
			yaz(r, T("%s kapıdaki belalıları kovdu") % String(f["name"]), 0)
			F().add_bond(kor, 1)
			return
		F().injure(kor, T("Dükkânını korurken"))
		yaz(r, T("%s dükkânı korurken yaralandı") % String(f["name"]), 0)
	if lv < 24:   # zayıfı gizlice çalar, güçlüsü haraca bağlar
		var c := int(maxf(int(r["kasa"]) * 0.5, gelir(r) * 0.5))
		r["kasa"] = maxi(0, int(r["kasa"]) - c)
		yaz(r, T("Gece hırsız girdi"), -c)
		Hud.msg(T("%s: gece hırsız girmiş, %d Ryō gitmiş. Koruma tutarsan zor girerler.") % [ad(r), c], Color(1, 0.65, 0.5), 7.0)
	else:
		r["dert"] = {"lv": lv, "n": 2 if lv < 26 else 3}
		yaz(r, T("Haraççılar dükkâna dadandı"), 0)
		Hud.msg(T("%s: haraççılar kapına dadanmış, kazancının çoğunu alıyorlar. Gidip yüzleşmen gerek.") % ad(r), Color(1, 0.6, 0.45), 8.0)


static func tick(dt: float) -> void:
	_t -= dt
	if _t > 0.0 or Game.profile.is_empty() or not Game.profile.has("mulk") or Game.player == null or not is_instance_valid(Game.player):
		return
	_t = 0.4
	var d := D()
	if (d["dukkan"] as Dictionary).is_empty():
		d["gun"] = int(Aging.clock() / GUN)
		return
	for k in hepsi().keys():   # köy yok edildi ya da kaçak oldun: mal gider
		var r: Dictionary = hepsi()[k]
		var why := ""
		if LazyFx.g("VillageFall").down(String(r["vid"])):
			why = "%s: köyle birlikte yok oldu."
		elif Orgs.is_rogue() and String(r["vid"]) == String(Game.profile.get("village", "")):
			why = "%s: köyünden kaçtığın için mallarına el kondu."
		if why != "":
			_bosalt(r)
			hepsi().erase(k)
			Hud.msg(T(why) % ad(r), Color(1, 0.6, 0.5), 8.0)
	var g := int(Aging.clock() / GUN)
	if g > int(d.get("gun", g)):
		var n := mini(g - int(d["gun"]), 3)
		d["gun"] = g
		d["gelen"] = 0
		for i in n:
			for k in hepsi().keys():
				gun(k)
		if int(d["gelen"]) != 0:
			Hud.msg(T("Dükkânlarından bugün gelen: %d Ryō.") % int(d["gelen"]), Color(1, 0.88, 0.55), 6.0)
		Game.save_soon()
	elif g < int(d.get("gun", g)):
		d["gun"] = g   # yeni nesil: takvim değişti
	_kapi_sahnesi()


# ------------------------------------------------------------------ haraççılar kapıda
static func _kapi_sahnesi() -> void:
	var pl = Game.player
	if not _sahne.is_empty():
		_sahne_yurut(pl)
		return
	if (Interiors.inst != null and Interiors.inst.inside != "") or Missions.quiet() or pl.is_dead():
		return
	for k in hepsi():
		var r: Dictionary = hepsi()[k]
		if (r["dert"] as Dictionary).is_empty():
			continue
		var q := kapi(r)
		if q == Vector3.INF:
			q = _kapi_bul(String(r["vid"]), String(r["tur"]))
			if q == Vector3.INF:
				continue
			r["kapi"] = [q.x, q.y, q.z]
		if pl.global_position.distance_to(q) < 48.0:
			_sahne_kur(k, r, q)
			return


static func _sahne_kur(k: String, r: Dictionary, q: Vector3) -> void:
	var foes := []
	var lv := int(r["dert"]["lv"])
	for i in int(r["dert"]["n"]):
		var a: Dictionary = Enemy.archetype("bandit", i)
		a["respawn"] = false
		a["name"] = T("Haraççı")
		LazyFx.g("Stats").npc_ninja(a, lv, 0.8)
		var e := Enemy.new()
		e.setup(a)
		e.set_meta("no_stealth", true)
		Game.get_tree().current_scene.add_child(e)
		var p: Vector3 = Missions.open_ground(q + Vector3(-1.4 + i * 1.4, 0, 0).rotated(Vector3.UP, randf() * 0.6), 8.0)
		e.global_position = p
		e.home = p
		e.set_physics_process(false)   # konuşulana kadar kapıda dikilir
		e.model.play("idle", 0.2)
		foes.append(e)
	_sahne = {"k": k, "foes": foes, "asama": "bekle", "q": q}


static func _diri() -> Array:
	return (_sahne["foes"] as Array).filter(func(e): return is_instance_valid(e) and not e.dead)


static func _sahne_sil() -> void:
	for e in _sahne.get("foes", []):
		if is_instance_valid(e) and not e.dead:
			e.queue_free()
	_sahne = {}


static func _sahne_yurut(pl) -> void:
	var r: Dictionary = hepsi().get(String(_sahne["k"]), {})
	if r.is_empty() or pl.is_dead() or pl.global_position.distance_to(_sahne["q"]) > 90.0:
		_sahne_sil()   # dert sürer: dönünce yine kapıdalar
		return
	match String(_sahne["asama"]):
		"bekle":
			for e in _diri():
				var v: Vector3 = pl.global_position - e.global_position
				e.model.rotation.y = lerp_angle(e.model.rotation.y, atan2(v.x, v.z), 0.5)
			if _diri().size() < (_sahne["foes"] as Array).size() or _diri().any(func(e): return e.hp < e.max_hp):
				_kavga(pl)   # konuşmadan vurdun
			elif pl.global_position.distance_to(_sahne["q"]) < 6.5 and not Hud.dialog_open():
				_sahne["asama"] = "konus"
				_konus(r)
		"konus":
			if not Hud.dialog_open():
				_kavga(pl)   # cevap vermeden döndün
		"kavga":
			if _diri().is_empty():
				r["dert"] = {}
				yaz(r, T("Haraççıları kapıdan kovdun"), 0)
				Missions._rep(String(r["vid"]), 4)
				if String(r["yon"]) != "":
					F().add_bond(String(r["yon"]), 4)
				Hud.banner(T("DÜKKÂNIN TEMİZ"), T("%s: haraççılar bir daha uğramaz. Sokak seni alkışlıyor.") % ad(r), Color(0.7, 0.95, 0.6))
				_sahne = {}
				Game.save_soon()


static func _konus(r: Dictionary) -> void:
	var pay := int(gelir(r) * 3.0)
	var ops := [{"label": T("Defolun. Bu dükkân benim."), "cb": func(): _kavga(Game.player)}]
	if maxi(LazyFx.g("Renown").fame(), LazyFx.g("Renown").infamy()) >= 45:
		ops.append({"label": T("Karşınızda kimin durduğunu biliyor musunuz?"), "cb": func():
			if maxi(LazyFx.g("Renown").fame(), LazyFx.g("Renown").infamy()) >= 30 + int((r["dert"] as Dictionary).get("lv", 20)):
				Hud.msg(T("Seni tanıdılar. Tek kelime etmeden dağıldılar."), Color(0.8, 0.95, 0.7), 5.0)
				r["dert"] = {}
				yaz(r, T("Haraççılar adını duyunca kaçtı"), 0)
				_sahne_sil()
				Game.save_soon()
			else:
				Hud.msg(T("\"Kim olursan ol, burada parayı biz toplarız!\""), Color(1, 0.65, 0.5), 4.0)
				_kavga(Game.player)})
	if int(Game.profile.get("ryo", 0)) >= pay:
		ops.append({"label": T("Alın şunu, bir daha gelmeyin (%d Ryō)") % pay, "cb": func():
			Progress.add_ryo(-pay)
			yaz(r, T("Haraççılara para verdin"), -pay)
			r["dert"] = {}
			Missions._rep(String(r["vid"]), -2)
			Hud.msg(T("Parayı sayıp gittiler. Sokaktakiler başını çevirdi."), Color(0.9, 0.8, 0.6), 5.0)
			_sahne_sil()
			Game.save_soon()})
	Hud.dialog(T("Haraççı"), T("Demek sahibi sensin. Bu sokakta dükkân işletmenin bedeli var, ya öde ya kapat."), ops)


static func _kavga(pl) -> void:
	if _sahne.is_empty() or String(_sahne["asama"]) == "kavga":
		return
	_sahne["asama"] = "kavga"
	for e in _diri():
		e.set_physics_process(true)
		e.target = pl
