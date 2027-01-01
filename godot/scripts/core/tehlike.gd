extends RefCounted
## Uzaktaki tanıdığa saldırı (2027-01-01 kullanıcı: "cinayete de müdahale eder"): ölüm artık bir satır haber değil, bir yerde olan bir olaydır.
## Görevdeki dost, o bölgede yaşayan bir kaçakla karşılaşır ve bir süre dayanır. Seni tanıyorsa yardım kuşu yollar: yetişirsen dövüş
## gerçekten oradadır, yetişemezsen ikisinin gücü belirler (kazanır, yaralı kurtulur ya da ölür). Oyuncu için olay doğurulmaz.
## Kayıt: profile["tehlike"] = [{id, kid (bingo), pos, t (bitiş), haber}]

const SURE := 420.0          # dayanma süresi (gerçek sn)
const UZAK := 5000.0         # görev köyden en çok bu kadar uzağa düşer

static var sahne := {}       # {k, dost, kacak, bitti}


static func liste() -> Array:
	if not Game.profile.has("tehlike"):
		Game.profile["tehlike"] = []
	return Game.profile["tehlike"]


static func kayit_bingo(kid: int) -> Dictionary:
	for e in Missions._bingo()["list"]:
		if int(e.get("id", -1)) == kid:
			return e
	return {}


## Dostun görevi hangi kaçağın bölgesine düşer: köyüne uygun uzaklıkta yaşayan, gücü ona denk biri. Yoksa olay da yok.
## oc >= 0: kaçak onu bulmadı, o kaçağın peşine düştü (Yas): uzaklık / denklik aranmaz
static func basla(id: String, oc := -1) -> bool:
	var f: Dictionary = Friends.all().get(id, {})
	if f.is_empty() or liste().any(func(k): return String(k["id"]) == id):
		return false
	var v: Dictionary = Game.village(String(f.get("village", Progress.home())))
	if v.is_empty():
		return false
	var c := Vector2(float(v["x"]), float(v["y"]))
	var aday: Array = LazyFx.g("KinDrama").katil_havuzu(f).filter(func(e):
		var h: Array = e.get("hide", [])
		return h.size() >= 2 and Vector2(float(h[0]), float(h[1])).distance_to(c) < UZAK and not liste().any(func(k): return int(k["kid"]) == int(e["id"])))
	if oc >= 0:
		aday = [kayit_bingo(oc)].filter(func(e): return String(e.get("status", "")) == "alive" and (e.get("hide", []) as Array).size() >= 2)
	aday.shuffle()
	for e in aday:
		var h: Array = e["hide"]
		var p: Vector3 = Game.from_map(Vector2(float(h[0]), float(h[1])))
		if Game.islak(p.x, p.z) or LazyFx.g("KinDrama").koy_ici(p):
			continue
		var bit := Time.get_unix_time_from_system() + SURE
		var k := {"id": id, "kid": int(e["id"]), "pos": [float(h[0]), float(h[1])], "t": bit, "haber": false, "oc": oc >= 0}
		liste().append(k)
		f["away"] = bit + 30.0
		f["olay_t"] = Time.get_unix_time_from_system()
		if oc < 0:
			Friends.log_event(f, "Görevde «%s» %s ile karşılaştı" % [e["alias"], e["name"]])
		return true
	return false


## Yardım kuşu: yalnız seni tanıyan ve sana güvenen biri yollar
static func _cagir(k: Dictionary) -> void:
	k["haber"] = true
	var f: Dictionary = Friends.all()[String(k["id"])]
	if int(f.get("bond", 0)) < 20 and not LazyFx.g("KinDrama").is_family(String(k["id"])):
		return
	var e := kayit_bingo(int(k["kid"]))
	var p: Vector3 = yeri(k)
	var m: float = p.distance_to(Game.player.global_position)
	var dk := maxi(1, int((float(k["t"]) - Time.get_unix_time_from_system()) / 60.0))
	Hud.dialog("Yardım kuşu", LazyFx.g("Lang").t("%s katilin karşısında: «%s» %s (%s-rank). En çok %d dakika dayanabilir. Yer: %d m uzakta." if k.get("oc", false) else "%s saldırıya uğradı! «%s» %s (%s-rank) karşısında en çok %d dakika dayanabilir. Yer: %d m uzakta.") % [f["name"], e.get("alias", "?"), e.get("name", "?"), e.get("rank", "C"), dk, int(m)], [
		{"label": "Yetişeceğim (haritada işaretle)", "cb": func():
			k["soz"] = true
			Game.profile["waypoint"] = [p.x, p.y, p.z, "Yardım çağrısı"]
			Game.profile["track"] = "waypoint"
			Hud.close_dialog()},
		{"label": "Yetişemem", "cb": func(): Hud.close_dialog()}])


static func yeri(k: Dictionary) -> Vector3:
	var p: Vector3 = Game.from_map(Vector2(float(k["pos"][0]), float(k["pos"][1])))
	p.y = Game.ground_height(p.x, p.z)
	return p


static func _kapat(k: Dictionary) -> void:
	liste().erase(k)
	var w = Game.profile.get("waypoint")
	if w is Array and w.size() > 3 and String(w[3]) == "Yardım çağrısı":
		Game.profile.erase("waypoint")


static func gucu(f: Dictionary) -> float:
	return [25.0, 50.0, 95.0, 150.0][clampi(int(f.get("rank", 0)), 0, 3)] + float(f.get("idman", 0.0))


## Sensiz sonuç: iki tarafın gücü belirler. [kazanma, ölme] ihtimali
static func ihtimal(f: Dictionary, e: Dictionary) -> Array:
	var g := gucu(f)
	var oran := g / maxf(1.0, g + float(e.get("level", 50)))
	return [clampf(oran - 0.35, 0.04, 0.3), clampf(0.75 - oran, 0.15, 0.6)]


static func _sensiz(k: Dictionary) -> void:
	var id := String(k["id"])
	var f: Dictionary = Friends.all()[id]
	var e := kayit_bingo(int(k["kid"]))
	_kapat(k)
	f["away"] = 0.0
	if e.is_empty() or String(e.get("status", "")) != "alive":
		f["news"] = "Peşimdeki kaçak ortadan kaybolmuş. Şanslıydım."
		return
	var s := ihtimal(f, e)
	# zar yok: açık farkla güçlü olan kazanır, açık farkla zayıf olan ölür, arası yaralı döner
	var r := 1.0 if s[0] >= 0.23 else (0.0 if s[1] >= 0.33 else 0.5)
	if r < s[1]:
		LazyFx.g("KinDrama").slain_far(id, "İntikam peşinde öldü" if k.get("oc", false) else "Bir görevde öldü", e)
		return
	if r > 1.0 - s[0] and k.get("oc", false):   # intikamını aldı: kaçak gerçekten ölür
		e["status"] = "dead"
		e["tracked"] = false
		LazyFx.g("KinDrama").on_bingo_killed(e, false)
		Friends.log_event(f, "«%s» %s adlı katili öldürdü" % [e["alias"], e["name"]])
		f["news"] = "Bitti. Onu buldum. Rahatlarım sanıyordum."
		Hud.msg("Haber: %s intikamını aldı, «%s» %s öldü." % [f["name"], e["alias"], e["name"]], Color(0.85, 0.85, 0.95), 6.0)
		return
	if r > 1.0 - s[0]:
		Friends.log_event(f, "«%s» %s ile dövüştü ve onu kaçırttı" % [e["alias"], e["name"]])
		f["news"] = "Bir kaçakla karşılaştım. Uzun sürdü ama kaçan o oldu."
	else:
		Friends.injure(id, "Bir kaçağın elinden yaralı kurtuldu")
		f["news"] = "Kıl payı kurtuldum. O kaçağın yüzünü unutmayacağım."
	if k.get("soz", false):
		Friends.add_bond(id, -6)
		f["news"] = "Yetişeceğim demiştin. Tek başıma kaldım."


static func adim() -> void:
	if Game.player == null:
		return
	if not sahne.is_empty():
		_sahne_adim()
	if liste().is_empty():
		return
	var now := Time.get_unix_time_from_system()
	for k in liste().duplicate():
		if not sahne.is_empty() and is_same(sahne["k"], k):
			continue
		var f: Dictionary = Friends.all().get(String(k["id"]), {})
		if f.is_empty() or String(f.get("status", "")) != "":
			_kapat(k)
			continue
		if now >= float(k["t"]):
			_sensiz(k)
			continue
		var mesgul: bool = Missions.quiet(int(k["kid"])) or (Interiors.inst != null and Interiors.inst.inside != "")
		if not k["haber"] and not Missions.quiet() and not Hud.dialog_open() and Game.now() >= Game.player.fight_until:
			_cagir(k)
		if sahne.is_empty() and not mesgul and yeri(k).distance_to(Game.player.global_position) < 130.0:
			_kur(k)


static func _kur(k: Dictionary) -> void:
	var id := String(k["id"])
	var e := kayit_bingo(int(k["kid"]))
	if e.is_empty() or String(e.get("status", "")) != "alive":
		return   # kaçağı başka yerde öldürmüşsün: süre dolunca sağ döner
	var p: Vector3 = Missions.open_ground(yeri(k), 30.0)
	var me = Friends.inst()
	var n: Enemy = me._spawn(id, int(gucu(Friends.all()[id])))
	n.global_position = p + Vector3.UP * 0.1
	n.home = p
	# seni beklerken dövüşüyordu: geciktikçe daha yaralı bulursun
	var kalan := clampf((float(k["t"]) - Time.get_unix_time_from_system()) / SURE, 0.0, 1.0)
	n.hp = n.max_hp * lerpf(0.3, 0.9, kalan)
	var b: Enemy = null
	var ns = Missions._bb_spawned.get(int(e["id"]))
	if ns is Array and not ns.is_empty() and is_instance_valid(ns[0]):
		b = ns[0]   # kaçak zaten yakınlarda dolaşıyormuş: ikinci bedeni kurulmaz
	else:
		Missions._bb_spawn(e, Missions.open_ground(p + Vector3(7, 0, 0), 12.0))
		ns = Missions._bb_spawned.get(int(e["id"]))
		if not (ns is Array) or ns.is_empty() or not is_instance_valid(ns[0]):
			n.queue_free()
			return
		b = ns[0]
	b.target = n
	n.target = b
	sahne = {"k": k, "dost": n, "kacak": b, "t": Time.get_unix_time_from_system()}
	Hud.banner("YETİŞTİN", "%s hâlâ ayakta!" % Friends.all()[id]["name"], Color(1, 0.8, 0.5))


static func _sahne_adim() -> void:
	var k: Dictionary = sahne["k"]
	var id := String(k["id"])
	var f: Dictionary = Friends.all().get(id, {})
	var n = sahne["dost"]
	var b = sahne["kacak"]
	if f.is_empty() or String(f.get("status", "")) != "":
		sahne = {}
		_kapat(k)
		return
	var dost_ok: bool = is_instance_valid(n) and not n.is_dead()
	var kacak_ok: bool = is_instance_valid(b) and not b.is_dead()
	if sahne.has("kurtuldu"):
		if not dost_ok or Time.get_unix_time_from_system() - float(sahne["kurtuldu"]) > 20.0:
			if is_instance_valid(n):
				FX.smoke_puff(n.global_position + Vector3.UP, 0.8, 10)
				n.queue_free()
			sahne = {}
			f["away"] = 0.0
		return
	if is_instance_valid(n) and n.is_dead():
		sahne = {}
		_kapat(k)
		LazyFx.g("KinDrama").slain(id, n, [b] if is_instance_valid(b) else [], n.global_position, "Yardımına yetiştin ama kurtaramadın")
		return
	if not is_instance_valid(n) or (kacak_ok and n.global_position.distance_to(Game.player.global_position) > 320.0):
		if is_instance_valid(n):   # bırakıp gittin: dövüş sensiz sürer, sonucu süre dolunca güçler belirler
			n.queue_free()
		sahne = {}
		return
	if not kacak_ok:
		sahne["kurtuldu"] = Time.get_unix_time_from_system()
		_kapat(k)
		f["away"] = Time.get_unix_time_from_system() + 25.0
		Friends.add_bond(id, 25)
		f["loyalty"] = mini(100, int(f.get("loyalty", 50)) + 20)
		Friends.log_event(f, "Yardımına yetiştin, hayatını kurtardın")
		f["news"] = "O gün gelmeseydin burada olmazdım. Sana bir can borçluyum."
		Hud.banner("KURTARDIN", "%s sana hayatını borçlu." % f["name"], Color(0.7, 1, 0.75))
		Combat.popup_text(n.global_position + Vector3.UP * 2.1, LazyFx.g("Lang").t("Geldin... Gerçekten geldin."), Color(1, 0.95, 0.8))
