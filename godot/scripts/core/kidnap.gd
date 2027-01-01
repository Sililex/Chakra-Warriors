extends RefCounted
## Kaçırma (2026-11-30 Discord isteği: "insan kaçırabilelim"). Kanon: köyler birbirinin ninjasını kaçırır (Kumo'nun Hinata'yı
## kaçırma girişimi), kaçaklar fidye için insan kaçırır, Akatsuki jinchūriki'yi kaçırır.
## Akış: köylüyle / köyün ninjasıyla konuşurken "Kaçır" → sivil bayılır; ninja önce dövüşür (Crime.attack), canı tükenince ölmez,
## bayılır. Bağlı rehine peşinden yürür (kaçarsan / ışınlanırsan yanında). Gören olursa köy alarma geçer (Crime: saldırı suçu).
## Sığınağına (kaçak sığınağı ya da evin) girince rehine içeri alınır; örgüt masasından: fidye iste (köyü öder ya da kurtarma
## takımı gönderir), sorgula (bilgi → para / iz), ikna et (ninja yanına geçer), serbest bırak. Kaçırılanın köyü bunu unutmaz.
const RANSOM_WAIT := 300.0   # fidye cevabı (gerçek sn)

static var node: Villager = null
static var _t := 0.0


static func L():
	return LazyFx.g("Lang")


static func D() -> Dictionary:
	if not Game.profile.has("kidnap"):
		Game.profile["kidnap"] = {"carry": {}, "held": []}
	return Game.profile["kidnap"]


## Bu canavarın taşıyıcısı elinde rehine mi (yanında ya da sığınağında): köyde ikinci kopyası doğmasın
static func holds_host(bid: String, host_name: String) -> bool:
	var recs: Array = [D()["carry"]] + (D()["held"] as Array)
	for r in recs:
		if not r is Dictionary or r.is_empty():
			continue
		if String(r.get("beast", "")) == bid or (host_name != "" and String(r.get("name", "")).begins_with(host_name + " (")):   # eski kayıtta canavar yazmaz: ada bakılır
			return true
	return false


## REHİNE TEK BEDEN (2027-01-01: "kaçırdığım kişi çoğalıyor"): elindeki kişi kimse (dünya kaydı, tanıdık, klan nüfusu) o sürece
## köyde / Bingo'da / klan mahallesinde seçilmez. Anahtarlar: "w:dünya", "f:tanıdık", "c:klan üyesi"; birinden ötekiler bulunur.
static var _kim := {}
static var _kim_f := -1
static func kimler() -> Dictionary:
	if Game.profile.is_empty() or not Game.profile.has("kidnap"):
		return {}
	var f := Engine.get_process_frames()
	if f == _kim_f:
		return _kim
	_kim_f = f
	_kim = {}
	var F = LazyFx.g("Friends")
	for r in [D()["carry"]] + (D()["held"] as Array):
		if not r is Dictionary or r.is_empty():
			continue
		var w := String(r.get("wp", ""))
		var cf: Array = r.get("cf", [])
		var fid := String(r.get("fid", ""))
		if fid == "" and w != "":
			fid = String(WorldDay.friend_of(w))
		if fid == "" and cf.size() >= 3:
			fid = String(F.folk_friend(cf))
		if fid != "" and F.all().has(fid):
			var fr: Dictionary = F.all()[fid]
			if w == "":
				w = String(fr.get("wid", ""))
			if cf.size() < 3:
				cf = fr.get("folk", fr.get("cf", []))
		if w != "":
			_kim["w:" + w] = true
		if fid != "":
			_kim["f:" + fid] = true
		if cf.size() >= 3:
			_kim["c:" + String(cf[2])] = true
	return _kim


static func elinde(tur: String, id: String) -> bool:
	return id != "" and kimler().has(tur + ":" + id)


## Kişinin kaçırıldığı anda sahnede kalan öteki bedenleri (ziyaretçi, talimdeki hali) çekilir; sonra da ara ara bakılır
static func _tek_beden() -> void:
	if kimler().is_empty():
		return
	for g in ["talkers", "fighters"]:
		for n in Game.get_tree().get_nodes_in_group(g):
			if not is_instance_valid(n) or n == node or n is Player or n.is_queued_for_deletion():
				continue
			var cf = n.get_meta("clan_folk", [])
			if elinde("w", String(n.get_meta("world_person", ""))) or elinde("f", String(n.get_meta("friend_id", n.get_meta("slain_fid", "")))) \
					or (cf is Array and cf.size() >= 3 and elinde("c", String(cf[2]))):
				n.queue_free()


static func _kimlik_yaz(rec: Dictionary, n: Node) -> void:
	if String(rec.get("wp", "")) == "":
		rec["wp"] = String(n.get_meta("world_person", ""))
	if String(rec.get("fid", "")) == "":
		rec["fid"] = String(n.get_meta("friend_id", n.get_meta("slain_fid", "")))
	if (rec.get("cf", []) as Array).is_empty() and n.has_meta("clan_folk"):
		rec["cf"] = (n.get_meta("clan_folk") as Array).duplicate()


## Konuşma seçeneği (Crime.attack_option ekler)
static func option(v: Node) -> Array:
	if Game.profile.is_empty() or v == null or not is_instance_valid(v) or not v is Node3D:
		return []
	if not (D()["carry"] as Dictionary).is_empty():
		return []   # bir kerede tek rehine
	var lk = v.get("look")
	if lk is Dictionary and String((lk as Dictionary).get("age", "adult")) == "child" or String(v.get("role") if v.get("role") != null else "") in ["kid", "child", "student"]:
		return []   # çocuk kaçırılmaz
	return [{"label": L().t("Kaçır"), "cb": func(): start(v)}]


static func _vid_of(v: Node) -> String:
	if v.has_meta("jinchuriki_of"):   # köyünden uzakta gezen taşıyıcı da kendi köyünün insanı
		return String(TailedBeasts.host_of(String(v.get_meta("jinchuriki_of"))).get("village", ""))
	var vid: String = LazyFx.g("VillageFall").vid_at((v as Node3D).global_position, 1.2)
	if vid == "":
		vid = LazyFx.g("VillageFall").vid_at((v as Node3D).global_position, 1.8)   # köyün kıyısındaki tarla / yol
	if vid == "" and v.get("vid") != null:
		vid = String(v.get("vid"))
	return vid


static func start(v: Node) -> void:
	if not is_instance_valid(v):
		return
	var ninja: bool = LazyFx.g("Friends").is_ninja(v) or v is ClanResident
	var rec := {"name": String(v.get("display")), "look": (v.get("look") as Dictionary).duplicate() if v.get("look") is Dictionary else {}, "vid": _vid_of(v),
		"ninja": ninja, "wp": String(v.get_meta("world_person", "")), "rank": 2 if ninja else 0, "beast": String(v.get_meta("jinchuriki_of", ""))}
	_kimlik_yaz(rec, v)
	if ninja:
		# ninja direnir: dövüş (köyün saldırı suçuyla aynı akış); canı tükenince bayılır, ölmez (Enemy.die → on_down)
		var c = LazyFx.g("Crime").inst()
		if c == null:
			return
		# işaret doğrudan dövüşe dönen kişiye (eskiden "yeni dövüşenlerin ilki" alınıyordu: yanındaki arkadaşı da dövüşe girince
		# işaret ona gidiyor, asıl kişi normal ölüyordu — 2026-11-30 kullanıcı: "kaçırdığım adam karşı koydu, öldü")
		var e: Enemy = c.attack(v)
		if e == null:
			return
		e.set_meta("kidnap", rec)
		Hud.msg(L().t("%s direniyor! Öldürmeden yere sermelisin.") % rec["name"], Color(1, 0.7, 0.4), 5.0)
		return
	# sivil: bayılır
	var at: Vector3 = (v as Node3D).global_position
	rec["gizli"] = not _gorundu(rec, at, v)
	(v as Node).queue_free()
	_take(rec, at)


## Kaçırılmak istenen ninja yere düştü (Enemy.die bunu çağırır): ölmez, bağlanır
static func on_down(e: Node) -> void:
	var rec: Dictionary = e.get_meta("kidnap")
	rec["look"] = (e.arch.get("look", rec["look"]) as Dictionary).duplicate() if e.get("arch") is Dictionary else rec["look"]
	_kimlik_yaz(rec, e)
	rec["level"] = int(e.get("level")) if e.get("level") != null else 30
	var gz: Array = Eyes.live_eyes(e) if e.has_meta("eyes") else []
	if not gz.is_empty():
		rec["goz"] = gz.map(func(g): return [int(g[0]), int(g[1])])
	var at: Vector3 = (e as Node3D).global_position
	var c = LazyFx.g("Crime").inst()
	var biliniyor := true
	for vc in c.victims if c != null else []:
		if vc["node"] == e:
			vc["kacirildi"] = true
			biliniyor = not vc.has("gizli")
	rec["gizli"] = not biliniyor and not _gorundu(rec, at, e)
	(e as Node).queue_free()
	_take(rec, at)


## Yerde baygın yatan kişiyi bağla (Bayilma): dövüşmeden kaçırılan ninjayla aynı kayıt
static func baygin(e: Node) -> void:
	if not (D()["carry"] as Dictionary).is_empty():
		return
	var wp := String(e.get_meta("world_person", ""))
	var vid := String(WorldPeople.get_p(wp).get("village", "")) if wp != "" else ""
	if vid == "":
		vid = String(e.get_meta("village_guard", e.get_meta("faction", "")))
		if Game.village(vid).is_empty():
			vid = ""   # köysüz kaçak: fidyeyi ödeyecek kimse yok
	e.set_meta("kidnap", {"name": String(e.display_name), "look": {}, "vid": vid, "ninja": float(e.level) >= 10, "wp": wp, "rank": 2, "beast": ""})
	e.remove_from_group("catchables")
	on_down(e)


## Kaçırma görüldü mü: görüldüyse suç hemen işlenir, görülmediyse kayıp dosyası açılır
static func _gorundu(rec: Dictionary, at: Vector3, kim: Node) -> bool:
	var C = LazyFx.g("Crime")
	var ne: String = L().t("%s kişisini kaçırdın") % rec["name"]
	if String(rec["vid"]) == "" or Orgs.is_rogue() or LazyFx.g("HaberAgi").tanik(at, kim):
		C.commit(C.ATTACK, ne, at, String(rec["vid"]))
		return true
	LazyFx.g("HaberAgi").dosya_ac(String(rec["vid"]), String(rec["name"]), C.ATTACK, ne, at, 0.15 if not bool(rec["ninja"]) else clampf(0.1 + int(rec.get("level", 40)) * 0.006, 0.2, 0.85))
	return false


## Soruşturma sana çıktı: rehine hâlâ elindeyse kurtarma takımı yola çıkar
static func soruldu(kim: String, vid: String) -> void:
	for r in [D()["carry"]] + (D()["held"] as Array):
		if r is Dictionary and not r.is_empty() and String(r.get("name", "")) == kim and String(r.get("vid", "")) == vid:
			r.erase("gizli")
			if r.has("since"):
				r["raid"] = Time.get_unix_time_from_system() + randf_range(60.0, 180.0)
			else:
				r["chase"] = randf_range(35.0, 70.0)


static func _take(rec: Dictionary, at: Vector3) -> void:
	D()["carry"] = rec
	# kaçırılanın köyü iz sürücü gönderir (köy yoksa / yabandaysa kimse fark etmez); ninja ise daha çabuk ve kalabalık
	if String(rec["vid"]) != "" and not rec.get("gizli", false):   # gören yoksa peşine düşen de olmaz (soruşturma açılana dek)
		rec["chase"] = randf_range(35.0, 70.0) if bool(rec["ninja"]) else randf_range(60.0, 110.0)
	Sfx.play("seal", at, 1.2, 0.6)
	Hud.banner(L().t("REHİNE"), L().t("%s bağlandı. Sığınağına ya da evine götür.") % String(rec["name"]), Color(0.9, 0.45, 0.3))
	_kim_f = -1
	_spawn(at)
	_tek_beden()
	_mark_home()


static func _mark_home() -> void:
	var h = Orgs.flags().get("hideout")
	var p: Vector3
	if h is Array and Orgs.is_rogue():
		p = Game.from_map(Vector2(float(h[0]), float(h[1])))
	else:
		var dp = HomeLife.door_pos()
		if dp == Vector3.INF:
			return
		p = dp
	Game.profile["waypoint"] = [p.x, Game.ground_height(p.x, p.z), p.z, L().t("Rehineyi götür")]
	Game.profile["track"] = "waypoint"


static func _spawn(at: Vector3) -> void:
	var rec: Dictionary = D()["carry"]
	if rec.is_empty() or Game.player == null:
		return
	var v := Villager.new()
	v.role = "walker"
	v.display_override = L().t("%s (rehine)") % String(rec["name"])
	var lk: Dictionary = (rec["look"] as Dictionary).duplicate()
	lk["whole"] = true
	v.look_extra = lk
	v.lines_override = [L().t("Bırak beni! Köyüm bunu yanına bırakmaz!"), L().t("...(iplerin arasından sana bakıyor)")]
	v.set_meta("captive", true)
	Game.get_tree().current_scene.add_child(v)
	at.y = Game.ground_height(at.x, at.z)
	v.global_position = at
	v.home = at
	v.speed = 5.5
	node = v


## Kage._process: rehine peşinden yürür; ev / sığınak içine girince içeri alınır
static func tick(dt: float) -> void:
	if Game.profile.is_empty() or Game.player == null or not Game.profile.has("kidnap"):
		return
	_ransoms(dt)
	var rec: Dictionary = D()["carry"]
	if rec.is_empty():
		return
	var pl = Game.player
	var II = Interiors.inst
	_team_tick()
	if II != null and II.inside != "":
		if II.inside in ["rogue_hideout", "home_player"]:
			_store()
		elif is_instance_valid(node):
			node.visible = false
		return
	if not is_instance_valid(node):
		_spawn(pl.global_position - pl.face_dir() * 2.5)
		return
	node.visible = true
	var back: Vector3 = pl.global_position - pl.face_dir() * 2.2
	if node.global_position.distance_to(pl.global_position) > 30.0:
		back.y = Game.ground_height(back.x, back.z)
		node.global_position = back   # ışınlanma / hızlı seyahat: rehine de gelir
		node.reset_physics_interpolation()
	node.goal = back
	node.wait = 0.0
	var gap: float = node.global_position.distance_to(back)
	node.speed = clampf(maxf(pl.velocity.length(), gap * 1.6), 2.0, 9.0)   # geride kalınca hızlanır
	if rec.has("chase") and team.is_empty():
		rec["chase"] = float(rec["chase"]) - dt
		if float(rec["chase"]) <= 0.0:
			rec.erase("chase")
			_trackers(rec)


static func _store() -> void:
	var rec: Dictionary = D()["carry"]
	rec["since"] = Time.get_unix_time_from_system()
	rec.erase("chase")
	var II = Interiors.inst
	var op: Vector3 = II.door.get("out", II.door.get("pos", Game.player.global_position)) if II != null else Game.player.global_position
	rec["at"] = [op.x, op.y, op.z]
	rec["kind"] = String(II.inside) if II != null else ""
	if String(rec["vid"]) != "" and not rec.get("gizli", false):
		rec["raid"] = Time.get_unix_time_from_system() + randf_range(240.0, 540.0) * (0.7 if bool(rec["ninja"]) else 1.0)
	for e in team:
		if is_instance_valid(e) and not e.is_dead():
			e.queue_free()   # sığınağa ulaştın: iz sürücüler izi kaybetti
	team.clear()
	(D()["held"] as Array).append(rec)
	D()["carry"] = {}
	if is_instance_valid(node):
		node.queue_free()
	node = null
	var wp = Game.profile.get("waypoint")
	if wp is Array and wp.size() > 3 and String(wp[3]) == L().t("Rehineyi götür"):
		Game.profile.erase("waypoint")
	Hud.msg(L().t("%s içeride, bağlı. Örgüt masasından ne yapacağına karar ver.") % String(rec["name"]), Color(0.9, 0.6, 0.4), 6.0)
	Game.save_soon()


static func _vn(vid: String) -> String:
	return LazyFx.g("WorldRelations").vn(vid) if vid != "" else L().t("yaban")


static func _captive(i: int) -> void:
	var held: Array = D()["held"]
	if i >= held.size():
		return
	var r: Dictionary = held[i]
	var nm := String(r["name"])
	var opts := []
	if not r.has("ransom") and String(r["vid"]) != "":
		opts.append({"label": L().t("Fidye iste (%s köyünden)") % _vn(String(r["vid"])), "cb": func(): _ransom_sor(r)})
	if not (r.get("goz", []) as Array).is_empty():
		opts.append({"label": L().t("Gözlerini al (başarı %%%d)") % int(_goz_sans() * 100.0), "tip": L().t("Bağlı ve baygın hastada ameliyat, savaş alanından çok daha güvenlidir."), "cb": func(): _gozler(r)})
	if bool(r["ninja"]) and Aging.clock() >= float(r.get("deney_t", 0.0)):
		opts.append({"label": L().t("Üzerinde deney yap"), "tip": L().t("Tıbbi ustalık kazandırır. Denek ölebilir; ustalığın yüksekse lanet mührünü kaldırabilir."), "cb": func(): _deney_sor(r)})
	if not r.get("asked", false):
		opts.append({"label": L().t("Sorgula"), "cb": func(): _interrogate(r)})
	if bool(r["ninja"]):
		opts.append({"label": L().t("Yanına geçmeye ikna et"), "cb": func(): _persuade(r)})
	opts.append({"label": L().t("Rehineyi serbest bırak"), "cb": func(): _release(r, true)})
	var st: String = L().t("Fidye mektubu yolda; köyünün cevabı bekleniyor.") if r.has("ransom") else L().t("İplerle bağlı, sana öfkeyle bakıyor.")
	Hud.dialog(L().t("%s (rehine)") % nm, st, opts)


## Fidye değeri: kişinin gücü, konumu (jinchūriki, klan başı, jōnin) ve köyünün zenginliği
static func _price(r: Dictionary) -> int:
	var v := 4000.0 if not bool(r["ninja"]) else 6000.0 + int(r.get("level", 40)) * 160.0
	if String(r.get("beast", "")) != "":
		v *= 4.0
	var p: Dictionary = WorldPeople.get_p(String(r.get("wp", "")))
	if not p.is_empty():
		v *= 1.0 + int(p.get("rank", 1)) * 0.2
		if String(p.get("clan", "")) != "":
			v *= 1.25
	if not (r.get("goz", []) as Array).is_empty():
		v *= 1.4
	v *= 1.3 if String(r["vid"]) in ["konoha", "suna", "kiri", "kumo", "iwa"] else 0.8
	return int(v / 100.0) * 100


static func _ransom_sor(r: Dictionary) -> void:
	var o := []
	for k in [["Düşük", 0.6, 0.25], ["Değeri kadar", 1.0, 0.0], ["Yüksek", 1.7, -0.25]]:
		o.append({"label": L().t("%s: %d Ryō") % [L().t(String(k[0])), int(_price(r) * float(k[1]) / 100.0) * 100], "cb": func():
			r["fiyat"] = int(_price(r) * float(k[1]) / 100.0) * 100
			r["fiyat_s"] = float(k[2])
			_ransom(r)})
	Hud.dialog(L().t("Fidye"), L().t("Ne kadar isteyeceksin? Az istersen öder geçerler, çok istersen takım gönderirler."), o)


# ------------------------------------------------------------------ deney ve göz ameliyatı
static func _iryo() -> float:
	return float(LazyFx.g("Mastery").get_v(Game.profile, "iryo"))


static func _goz_sans() -> float:
	return clampf(0.5 + _iryo() * 0.006, 0.5, 0.98)   # savaş alanında %15'ten başlar; burada hasta bağlı, ışık ve alet var


static func _gozler(r: Dictionary) -> void:
	const ID := {1: "goz_sharingan", 2: "goz_byakugan", 3: "goz_ketsuryugan", 4: "goz_mangekyo", 5: "goz_ems", 6: "goz_rinnegan", 7: "goz_tenseigan", 8: "goz_jogan"}
	var alinan := 0
	for g in r.get("goz", []):
		if ID.has(int(g[0])) and LazyFx.g("Zincir").genel("goz_al", _goz_sans()):
			LazyFx.g("Gear").grant(Game.profile, ID[int(g[0])], "", null, null, {"origin": "nakil", "lvl": int(g[1])})
			alinan += 1
	LazyFx.g("Mastery").gain(Game.profile, "iryo", 1.6)
	r.erase("goz")
	r["kor"] = true
	var p: Dictionary = WorldPeople.get_p(String(r.get("wp", "")))
	if not p.is_empty():
		p["eye"] = [0, 0]
		WorldPeople.log_event(p, "Rehineyken gözleri alındı")
	Orgs.add_infamy(30)
	Hud.dialog(String(r["name"]), (L().t("Ameliyat bitti: %d göz kavanoza kondu.") % alinan) if alinan > 0 else L().t("Gözler çıkarılırken parçalandı."), [])
	Game.save_soon()


static func _deney_sor(r: Dictionary) -> void:
	var o := [{"label": L().t("Bedenini incele"), "tip": L().t("Az riskli: tıbbi ustalık."), "cb": func(): _deney(r, false)}]
	if _iryo() >= 50.0:
		o.append({"label": L().t("Juinjutsu dene"), "tip": L().t("Çok riskli: dayanırsa lanet mührü taşıyan, sana bağlı bir savaşçı olur."), "cb": func(): _deney(r, true)})
	o.append({"label": L().t("Vazgeç"), "cb": func(): pass})
	Hud.dialog(L().t("Deney"), L().t("Bundan geri dönüş yok. Duyulursa adın da temizlenmez."), o)


static func _deney(r: Dictionary, juin: bool) -> void:
	r["deney_t"] = Aging.clock() + 1200.0
	Orgs.add_infamy(50 if juin else 20)
	LazyFx.g("Mastery").gain(Game.profile, "iryo", 6.0 if juin else 3.0)
	var nm := String(r["name"])
	var p: Dictionary = WorldPeople.get_p(String(r.get("wp", "")))
	# kanon: Orochimaru'nun mührüne on kişiden biri dayanır; usta el ve güçlü beden bu ihtimali yükseltir
	var olum := clampf(0.7 - _iryo() * 0.004 - int(r.get("level", 40)) * 0.0015, 0.15, 0.8) if juin else clampf(0.12 - _iryo() * 0.001, 0.02, 0.12)
	if LazyFx.g("Zincir").genel("deney_juin" if juin else "deney", olum):
		(D()["held"] as Array).erase(r)
		if not p.is_empty() and WorldPeople.alive(p):
			p["slain_by_player"] = true
			WorldPeople._die(p, "Üzerinde yapılan deneyde öldü")
		Hud.dialog(nm, L().t("Bedeni dayanmadı. Deneğin öldü."), [])
		return
	if not juin:
		Hud.dialog(nm, L().t("Notların doldu: kasların, sinirlerin ve chakra yollarının nasıl bağlandığını artık daha iyi biliyorsun."), [])
		return
	(D()["held"] as Array).erase(r)
	if not p.is_empty():
		p["level"] = int(p["level"]) + 15
		p["loyalty"] = 90
		if Data.jutsu.has("ten_no_juin") and not "ten_no_juin" in p["jutsu"]:
			(p["jutsu"] as Array).append("ten_no_juin")
		if not WorldPeople.is_rogue(p):
			WorldPeople.defect(p, "lanet mührüyle efendisine bağlandı")
		if LazyFx.g("PlayerOrg").exists():
			p["porg"] = true
			(LazyFx.g("PlayerOrg").D()["members"] as Array).append(String(p["id"]))
	else:
		var id: String = LazyFx.g("Friends").add_person(nm, r["look"], 3, "patrol", String(r["vid"]), Game.player.global_position, L().t("Lanet mührü taşıyor"))
		LazyFx.g("Friends").all()[id]["bond"] = 45
	Hud.banner(L().t("JUINJUTSU TUTTU"), L().t("%s mühre dayandı. Artık gücünü senden alıyor ve sana bağlı.") % nm, Color(0.6, 0.35, 0.85))
	Game.save_soon()


static func _ransom(r: Dictionary) -> void:
	r["ransom"] = Time.get_unix_time_from_system() + RANSOM_WAIT
	Orgs.add_infamy(40)
	var vid := String(r["vid"])
	if vid != "" and vid != Progress.home() and not Orgs.is_rogue():
		LazyFx.g("WorldRelations").change(Progress.home(), vid, -10)
	Hud.dialog(L().t("%s (rehine)") % String(r["name"]), L().t("Fidye mektubu %s köyüne gönderildi: %d Ryō. Ya parayı öderler ya da onu almaya gelirler.") % [_vn(vid), int(r.get("fiyat", _price(r)))], [])


## Fidye cevapları: öderler ya da kurtarma takımı gönderirler (sığınağındaysan dövüş; değilsen rehine kurtarılır)
static func _ransoms(dt: float) -> void:
	_t -= dt
	if _t > 0.0:
		return
	_t = 5.0
	_tek_beden()
	var now := Time.get_unix_time_from_system()
	for r in (D()["held"] as Array).duplicate():
		if r.has("raid") and now >= float(r["raid"]) and team.is_empty():
			r.erase("raid")
			_rescue(r)
			continue
		if not r.has("ransom") or now < float(r["ransom"]):
			continue
		r.erase("ransom")
		var vid := String(r["vid"])
		if LazyFx.g("Zincir").inat(vid + String(r["name"]), "fidye") < (0.6 if not bool(r["ninja"]) else 0.45) + float(r.get("fiyat_s", 0.0)):
			Progress.add_ryo(int(r.get("fiyat", _price(r))))
			Hud.banner(L().t("FİDYE ÖDENDİ"), L().t("%s köyü %d Ryō ödedi; %s serbest bırakıldı.") % [_vn(vid), int(r.get("fiyat", _price(r))), String(r["name"])], Color(1, 0.85, 0.4))
			_release(r, false)
		else:
			r["raid"] = now   # ödemediler: hemen kurtarma takımı yola çıkar
			Hud.msg(L().t("%s köyü fidyeyi reddetti; bir takım yola çıktı.") % _vn(vid), Color(1, 0.5, 0.4), 6.0)


## Kurtarma: sığınağın başındaysan takım kapıya dayanır (dövüş); içeride oyalanırsan ya da uzaktaysan kapıyı kırıp rehineyi alırlar
static func _rescue(r: Dictionary) -> void:
	var vid := String(r["vid"])
	var at: Vector3 = Vector3(float(r["at"][0]), float(r["at"][1]), float(r["at"][2])) if r.has("at") else Vector3.INF
	var pl = Game.player
	var II = Interiors.inst
	var inside_here: bool = II != null and II.inside == String(r.get("kind", "")) and II.inside != ""
	var near: bool = inside_here or (at != Vector3.INF and pl != null and pl.global_position.distance_to(at) < 150.0)
	if not near:
		_freed(r, L().t("%s köyünün takımı sığınağına baskın yaptı; %s kurtarıldı.") % [_vn(vid), String(r["name"])])
		return
	Hud.banner(L().t("KURTARMA TAKIMI"), L().t("%s köyü rehineyi (%s) almaya geldi! Kapının önündeler.") % [_vn(vid), String(r["name"])], Color(1, 0.4, 0.35))
	Sfx.play("roar", null, 0.6, 0.5)
	_spawn_team(r, at, 4 if bool(r["ninja"]) else 3, "rescue")
	r["siege"] = Time.get_unix_time_from_system() + 90.0   # içeride kalırsan 90 sn sonra kapıyı kırarlar


static var team: Array = []
static var team_kind := ""
static var team_rec: Dictionary = {}


## Takım: kaçırılanın köyünün ninjaları (klanlıysa klanından), gerçek dövüşçüler
static func _spawn_team(r: Dictionary, near: Vector3, n: int, kind: String) -> void:
	var vid := String(r["vid"]) if String(r["vid"]) != "" else "konoha"
	var pl = Game.player
	var from: Vector3 = near
	var vc: Dictionary = Game.village(vid)
	var dir := Vector3.FORWARD
	if not vc.is_empty():
		dir = Game.from_map(Vector2(float(vc["x"]), float(vc["y"]))) - near
		dir.y = 0.0
		dir = dir.normalized() if dir.length() > 1.0 else Vector3.FORWARD
	team.clear()
	team_kind = kind
	team_rec = r
	for k in n:
		var a: Dictionary = Orgs._village_arch(vid, k, "jonin" if k == 0 else "chunin")
		LazyFx.g("Stats").npc_ninja(a, clampi(int(r.get("level", 45)) + randi_range(-5, 12) + (10 if k == 0 else 0), 25, 150))
		a["respawn"] = false
		a["name"] = (L().t("İz Sürücü (%s)") if kind == "chase" else L().t("Kurtarma Takımı (%s)")) % _vn(vid)
		var e := Enemy.new()
		e.setup(a)
		Game.get_tree().current_scene.add_child(e)
		var q: Vector3 = Missions.open_ground(from + dir * (45.0 if kind == "chase" else 30.0) + dir.cross(Vector3.UP) * (k - n * 0.5) * 3.0, 12.0)
		e.global_position = q
		e.home = q
		e.team = "enemy"
		e.set_meta("faction", vid)
		e.set_meta("rescuer", true)
		e.target = pl
		e.state = "chase"
		team.append(e)


## İz sürücüler: geldiğin köyün yönünden yetişirler
static func _trackers(rec: Dictionary) -> void:
	var pl = Game.player
	if pl == null:
		return
	Hud.banner(L().t("İZ SÜRÜCÜLER"), L().t("%s köyünün iz sürücüleri peşinde! Rehineyi (%s) geri almak istiyorlar.") % [_vn(String(rec["vid"])), String(rec["name"])], Color(1, 0.5, 0.35))
	_spawn_team(rec, pl.global_position, 3 if bool(rec["ninja"]) else 2, "chase")


## Takımın durumu: yenildiler mi, rehineyi kaptılar mı, kapıyı kırdılar mı
static func _team_tick() -> void:
	if team.is_empty():
		return
	var alive: Array = team.filter(func(e): return not Combat.out(e))
	if alive.is_empty():
		team.clear()
		Hud.msg(L().t("Takımı durdurdun; %s hâlâ elinde.") % String(team_rec.get("name", "")), Color(0.9, 0.7, 0.4), 5.0)
		team_rec.erase("siege")
		return
	var pl = Game.player
	if team_kind == "chase" and is_instance_valid(node) and pl != null:
		# rehineye yetişen kurtarıcı onu kapıp kaçar (sen uzaktaysan)
		for e in alive:
			if e.global_position.distance_to(node.global_position) < 2.5 and pl.global_position.distance_to(node.global_position) > 7.0:
				var rec: Dictionary = D()["carry"]
				D()["carry"] = {}
				node.queue_free()
				node = null
				for x in alive:
					x.target = null
					x.state = "idle"
					x.home = x.global_position + (x.global_position - pl.global_position).normalized() * 80.0
				team.clear()
				_freed(rec, L().t("İz sürücüler rehineyi (%s) kaptı ve köyüne götürdü.") % String(rec["name"]))
				return
	if team_kind == "rescue" and team_rec.has("siege"):
		var II = Interiors.inst
		var inside: bool = II != null and II.inside == String(team_rec.get("kind", ""))
		if inside and Time.get_unix_time_from_system() > float(team_rec["siege"]):
			for e in alive:
				e.queue_free()
			team.clear()
			_freed(team_rec, L().t("Kurtarma takımı kapıyı kırdı; sen içerideyken rehineyi (%s) alıp gittiler.") % String(team_rec["name"]))
			return
		if not inside and pl != null and team_rec.has("at"):
			var at := Vector3(float(team_rec["at"][0]), float(team_rec["at"][1]), float(team_rec["at"][2]))
			if pl.global_position.distance_to(at) > 200.0:
				for e in alive:
					e.queue_free()
				team.clear()
				_freed(team_rec, L().t("Sığınağını bırakıp gittin; kurtarma takımı rehineyi (%s) aldı.") % String(team_rec["name"]))


## Rehine kurtuldu: köyüne döner (haber, günlük, köy rahatlar)
static func _freed(r: Dictionary, why: String) -> void:
	(D()["held"] as Array).erase(r)
	r.erase("siege")
	var vid := String(r["vid"])
	Hud.banner(L().t("REHİNE KURTARILDI"), why, Color(1, 0.5, 0.4))
	LazyFx.g("Journal").add(why, "event")
	LazyFx.g("WorldNews").headline(L().t("%s kurtarıldı ve %s köyüne döndü.") % [String(r["name"]), _vn(vid)], Color(0.7, 0.9, 1.0))
	Game.save_soon()


static func _interrogate(r: Dictionary) -> void:
	r["asked"] = true
	var nm := String(r["name"])
	var vid := String(r["vid"])
	if not bool(r["ninja"]):
		var g := randi_range(300, 1200)
		Progress.add_ryo(g)
		Hud.dialog(nm, L().t("(titreyerek) Evimin altında bir sandık var... Al, yeter ki beni bırak! (+%d Ryō)") % g, [])
		return
	var g2 := randi_range(2000, 6000)
	Progress.add_ryo(g2)
	if vid != "":
		Missions._rep(vid, -3)
	Hud.dialog(nm, L().t("...Konuşmayacağım. (Saatler sonra) %s köyünün devriye saatlerini ve gizli bir ikmal deposunu anlattı. Depodan %d Ryō değerinde mal aldın.") % [_vn(vid), g2], [])
	LazyFx.g("Journal").add(L().t("Rehineyi (%s) sorguladın; %s köyünün sırlarını öğrendin.") % [nm, _vn(vid)], "event")


static func _persuade(r: Dictionary) -> void:
	var nm := String(r["name"])
	var ch := 0.25 + float(Game.profile.get("level", 1)) / 600.0
	var p: Dictionary = WorldPeople.get_p(String(r.get("wp", "")))
	if not p.is_empty() and int(p.get("loyalty", 50)) < 45:
		ch += 0.35
	if LazyFx.g("Zincir").inat(nm, "katil") > clampf(ch, 0.05, 0.85):
		Hud.dialog(nm, L().t("Köyüme ihanet edeceğimi mi sandın? Asla."), [])
		return
	(D()["held"] as Array).erase(r)
	var vid := String(r["vid"])
	if not p.is_empty():
		if not WorldPeople.is_rogue(p):
			WorldPeople.defect(p, "rehineyken kendisini kaçıranın yanına geçti")
		if LazyFx.g("PlayerOrg").exists():
			p["porg"] = true
			(LazyFx.g("PlayerOrg").D()["members"] as Array).append(String(p["id"]))
	else:
		var lk: Dictionary = r["look"]
		var id: String = LazyFx.g("Friends").add_person(nm, lk, int(r.get("rank", 2)), "patrol", vid, Game.player.global_position, L().t("Eski rehinen"))
		LazyFx.g("Friends").all()[id]["bond"] = 30
	Hud.dialog(nm, L().t("...Köyüm beni kurtarmaya bile gelmedi. Peki. Seninleyim."), [])


## Yoldaki rehineyle konuşma: sığınağa varmadan da bırakılabilir (2026-12-31 bagz.png: kurtulmanın yolu yoktu)
static func yolda(v: Node3D) -> void:
	var r: Dictionary = D()["carry"]
	if r.is_empty():
		return
	Hud.dialog(L().t("%s (rehine)") % String(r["name"]), L().t("Bırak beni! Köyüm bunu yanına bırakmaz!"), [
		{"label": L().t("Rehineyi serbest bırak"), "cb": func():
			D()["carry"] = {}
			node = null
			var wp = Game.profile.get("waypoint")
			if wp is Array and wp.size() > 3 and String(wp[3]) == L().t("Rehineyi götür"):
				Game.profile.erase("waypoint")
				Game.profile["track"] = ""
			_release(r, true)
			Game.save_soon()
			if is_instance_valid(v):
				v.remove_meta("captive")
				await MissionWork.I().walk_off(v)
				if is_instance_valid(v):
					v.queue_free()},
		{"label": L().t("Rehineyi götür"), "cb": func(): _mark_home()}])


static func _release(r: Dictionary, by_hand: bool) -> void:
	(D()["held"] as Array).erase(r)
	if by_hand:
		var vid := String(r["vid"])
		if vid != "" and vid != Progress.home() and not Orgs.is_rogue():
			LazyFx.g("WorldRelations").change(Progress.home(), vid, 3)
		Hud.dialog(String(r["name"]), L().t("Beni... bırakıyor musun? Bunu unutmayacağım."), [])
