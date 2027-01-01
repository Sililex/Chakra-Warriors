extends RefCounted
## Göz / hücre avı (2027-01-01): güce takmış biri köyünden birinin gözüne göz dikince iş arka planda bitmez. Avcı kurbanı köyün dışında
## sıkıştırır; haberi köye ulaşır, yetişirsen ikisi gerçekten oradadır. Gitmezsen eskisi gibi ikisinin gücü belirler (WorldAmbition).
## Başka köylerdeki avlar oyuncuyu beklemez. Kayıt: profile["goz_avi"] = {avci, kurban, tur, pos, t, haber}

const SURE := 420.0
static var sahne := {}


static func kayit() -> Dictionary:
	return Game.profile.get("goz_avi", {})


## true: av sahaya taşındı, sonucu sonra
static func basla(p: Dictionary, v: Dictionary, tur: String) -> bool:
	if not kayit().is_empty() or Game.player == null or Orgs.is_rogue() or String(v["village"]) != Progress.home() or String(p["id"]) == String(v["id"]):
		return false
	if not WorldPeople.uygun(p) or not WorldPeople.uygun(v) or Progress.home() != WorldDay.village_of(Game.player.global_position):
		return false   # oyuncu köyünde değilse haber ona yetişmez: olay kendi sonucuna gider
	var k: Vector3 = LazyFx.g("Kacis").kapi({"name": v["name"], "village": v["village"]})
	var vm: Dictionary = Game.village(String(v["village"]))
	var c: Vector3 = Game.from_map(Vector2(float(vm["x"]), float(vm["y"])))
	var u := (k - c) * Vector3(1, 0, 1)
	var q := Missions.open_ground(c + u.normalized() * (float(vm["r"]) + 260.0), 60.0)
	if Game.islak(q.x, q.z):
		return false
	var m: Vector2 = Game.to_map(q)
	Game.profile["goz_avi"] = {"avci": String(p["id"]), "kurban": String(v["id"]), "tur": tur, "pos": [m.x, m.y], "t": Time.get_unix_time_from_system() + SURE, "haber": false}
	return true


static func _yer(k: Dictionary) -> Vector3:
	var q: Vector3 = Game.from_map(Vector2(float(k["pos"][0]), float(k["pos"][1])))
	q.y = Game.ground_height(q.x, q.z)
	return q


static func _kapat() -> void:
	Game.profile.erase("goz_avi")
	var w = Game.profile.get("waypoint")
	if w is Array and w.size() > 3 and String(w[3]) == "Göz avı":
		Game.profile.erase("waypoint")


static func _haber(k: Dictionary, p: Dictionary, v: Dictionary) -> void:
	k["haber"] = true
	var q := _yer(k)
	var tani: String = WorldDay.friend_of(String(v["id"]))
	var L = LazyFx.g("Lang")
	Hud.dialog("Kapı nöbetçisi", (L.t("Tanıdığın %s köyün dışında sıkıştırıldı!") if tani != "" else L.t("Köyümüzden %s köyün dışında sıkıştırıldı!")) % v["name"] + " " \
		+ L.t({"hucre": "%s adlı biri onun hücrelerini istiyor.", "yakin": "En yakını %s ona kılıç çekmiş. Kimse nedenini bilmiyor."}.get(String(k["tur"]), "%s adlı biri onun gözlerini istiyor.")) % p["name"] + " " \
		+ L.t("Güç %d. Yer: %d m uzakta. Birkaç dakikan var.") % [int(p["level"]), int(q.distance_to(Game.player.global_position))], [
		{"label": "Yetişeceğim (haritada işaretle)", "cb": func():
			Game.profile["waypoint"] = [q.x, q.y, q.z, "Göz avı"]
			Game.profile["track"] = "waypoint"
			Hud.close_dialog()},
		{"label": "Yetişemem", "cb": func(): Hud.close_dialog()}])


static func adim() -> void:
	if Game.player == null:
		return
	if not sahne.is_empty():
		_sahne()
		return
	var k := kayit()
	if k.is_empty():
		return
	var p: Dictionary = WorldPeople.get_p(String(k["avci"]))
	var v: Dictionary = WorldPeople.get_p(String(k["kurban"]))
	if p.is_empty() or v.is_empty() or not WorldPeople.alive(p) or not WorldPeople.alive(v) or not p.has("amb"):
		_kapat()
		return
	if Time.get_unix_time_from_system() >= float(k["t"]):
		_kapat()
		WorldAmbition.av_sonuc(p, v, String(k["tur"]))
		return
	if Missions.quiet():
		return
	if not k["haber"] and not Hud.dialog_open() and Game.now() >= Game.player.fight_until:
		_haber(k, p, v)
	if (Interiors.inst == null or Interiors.inst.inside == "") and _yer(k).distance_to(Game.player.global_position) < 130.0:
		_kur(k, p, v)


static func _kur(k: Dictionary, p: Dictionary, v: Dictionary) -> void:
	var q := _yer(k)
	var a: Enemy = Kage._real_ninja(p, "enemy")
	var b: Enemy = Kage._real_ninja(v, "player")
	for e in [a, b]:
		e.set_meta("respawn", false)
		Game.get_tree().current_scene.add_child(e)
		e.home = q
	a.global_position = q + Vector3(4, 0.1, 0)
	b.global_position = q + Vector3(-4, 0.1, 0)
	b.hp = b.max_hp * lerpf(0.35, 0.9, clampf((float(k["t"]) - Time.get_unix_time_from_system()) / SURE, 0.0, 1.0))
	a.target = b
	b.target = a
	sahne = {"a": a, "b": b, "bos": 0.0}
	Hud.banner("YETİŞTİN", LazyFx.g("Lang").t("%s hâlâ ayakta!") % v["name"], Color(1, 0.8, 0.5))


static func _sil(e) -> void:
	if is_instance_valid(e) and not e.is_dead():
		FX.smoke_puff(e.global_position + Vector3.UP, 0.8, 10)
		e.queue_free()


static func _sahne() -> void:
	var k := kayit()
	var a = sahne["a"]
	var b = sahne["b"]
	if k.is_empty():
		_sil(a)
		_sil(b)
		sahne = {}
		return
	var p: Dictionary = WorldPeople.get_p(String(k["avci"]))
	var v: Dictionary = WorldPeople.get_p(String(k["kurban"]))
	if is_instance_valid(b) and not b.is_dead() and b.global_position.distance_to(Game.player.global_position) > 320.0:
		_sil(a)   # bırakıp gittin: sonucu süre dolunca güçleri belirler
		_sil(b)
		sahne = {}
		return
	if not is_instance_valid(b) or b.is_dead():   # kurtaramadın: avcı istediğini alır
		_sil(a)
		sahne = {}
		_kapat()
		if WorldPeople.alive(p):
			WorldAmbition.av_sonuc(p, v, String(k["tur"]), true)
		elif WorldPeople.alive(v):
			WorldPeople._die(v, "Köyün dışında öldürüldü")
		return
	if is_instance_valid(a) and not a.is_dead():
		return
	sahne = {}
	_kapat()
	if WorldPeople.alive(p):
		WorldPeople._die(p, "Av peşindeyken öldürüldü")
	WorldPeople.log_event(v, "Hayatına kastedilmişti; %s yetişti" % String(Game.profile.get("name", "bir ninja")))
	Missions._rep(Progress.home(), 25)
	var fid: String = WorldDay.friend_of(String(v["id"]))
	if fid != "":
		Friends.add_bond(fid, 25)
		Friends.log_event(Friends.all()[fid], "Yardımına yetiştin, hayatını kurtardın")
	Hud.banner("KURTARDIN", LazyFx.g("Lang").t("%s sana hayatını borçlu.") % v["name"], Color(0.7, 1, 0.75))
	Combat.popup_text(b.global_position + Vector3.UP * 2.1, LazyFx.g("Lang").t("Geldin... Gerçekten geldin."), Color(1, 0.95, 0.8))
	Game.get_tree().create_timer(12.0).timeout.connect(func(): _sil(b) if is_instance_valid(b) else null)
