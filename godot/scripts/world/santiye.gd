extends RefCounted
## Dövüşte yıkılan köy binası YERİNDE onarılır, oyuncu köydeyken de (2026-12-25: Kage kulesi on dakika sonra hâlâ yıkıktı; onarım oyuncu köyden
## 350 m uzaklaşınca başlıyordu). Enkaz kalkar, iskele kurulur, binanın kendi modeli kat kat yükselir, köyün ustaları başında çalışır.
## İşlevli bina (Kage binası, hastane, akademi, dükkân) sıranın başındadır; aynı anda sınırlı ekip çalışır.

const VL = preload("res://scripts/world/village_life.gd")
const MC = preload("res://scripts/world/mesh_cut.gd")
const KATLAR = preload("res://scripts/world/katlar.gd")
const ENKAZ := 40.0    # yıkımdan sonra enkaz kaldırma
const EKIP := 6        # aynı anda süren şantiye (yıkım büyüdükçe artar)
const USTA := 4        # başında işçi görünen şantiye
static var hiz := 1.0          # yalnız testte hızlandırılır
static var _t := 0.0
static var _haber: Array = []    # yeni yıkılan işlevli binalar
static var _haber_n := 0
static var _son: Array = []      # biten binanın yükselen kopyası: köy karosu geri gelene kadar durur [düğüm, an]
static var _yer: Array = []      # köylü iş yerleri [kayıt, bina, kapanış anı, köy]


static func sure(g: Dictionary) -> float:
	return clampf(70.0 + float(g["h"]) * 2.2 + sqrt(maxf(1.0, float(g["w"]) * float(g["d"]))) * 1.6, 80.0, 200.0)


## Kalan süre (sn)
static func kalan(g: Dictionary, now: float) -> float:
	return maxf(0.0, ENKAZ - (now - float(g["t"]))) * (0.0 if g.has("san") else 1.0) + sure(g) * (1.0 - float(g.get("ilerleme", 0.0)))


## Binanın kapısı (varsa) hangi iş yerinin: ad ve öncelik buradan
static func tani(g: Dictionary) -> void:
	g["oda"] = ""
	for it in Interact.items:
		if String(it.get("kind", "")) == "enter" and String(it.get("room", "")) != "" and icinde(g, kapi_yeri(it), 3.5):
			g["oda"] = String(it["room"])
			g["kapi_vid"] = String(it.get("vid", ""))
			break


static func ad(g: Dictionary) -> String:
	var oda := String(g.get("oda", ""))
	var vid := String(g.get("kapi_vid", ""))
	if vid == "":
		vid = VillageFall.vid_at(g["pos"], 1.1)
	var vn := String(Game.village(vid).get("name", ""))
	match oda:
		"hokage", "kage":
			return (Lang.t("%s Köy Meclisi") % vn) if Progress.minor_leader(vid) else (Lang.t("%s Kulesi") % Progress.kage_title(vid))
		"hospital":
			return Lang.t("%s Hastanesi") % vn
		"academy":
			return Lang.t("%s Ninja Akademisi") % vn
	return Lang.t(String(Interiors.TITLES.get(oda, "Bir Ev")))


## Onarım sırası: önce Kage binası, hastane, akademi; sonra dükkân / görev yerleri; sonra evler
static func oncelik(g: Dictionary) -> float:
	return {"kage": 4.0, "hokage": 4.0, "hospital": 3.0, "academy": 2.0, "contract_hall": 2.0, "home_player": 2.0}.get(String(g.get("oda", "")), 1.0 if onemli(g) else 0.0)


static func onemli(g: Dictionary) -> bool:
	return String(g.get("oda", "")) != "" and String(g["oda"]) != "home"


## Nokta binanın taban izinde mi (pay: metre)
static func icinde(g: Dictionary, p: Vector3, pay := 1.0) -> bool:
	for f in g["feet"]:
		if float(f[7]) >= 1.0 and MC.in_foot(f, p.x, p.z, pay) and p.y < float(g["top"]) + 1.0 and p.y > (g["pos"] as Vector3).y - 6.0:
			return true
	return false


## Kapının bağlı olduğu bina: planlı köyde binanın kendi yeri, öbürlerinde kapının önü
static func kapi_yeri(it: Dictionary) -> Vector3:
	return it.get("bina", it.get("out", it["pos"]))


## Bu noktadaki kapının binası yıkıksa kaydı, değilse boş
static func yikik(down: Array, p: Vector3) -> Dictionary:
	for g in down:
		if not g["bridge"] and icinde(g, p, 3.5):
			return g
	return {}


static func yikildi(g: Dictionary) -> void:
	tani(g)
	_haber_n += 1
	if onemli(g):
		_haber.append(g)


static func tick(host: Node, down: Array, bitir: Callable) -> void:
	for e in _son.duplicate():
		if not is_instance_valid(e[0]) or (host._now - float(e[1]) > 0.6 and MC.idle()) or host._now - float(e[1]) > 12.0:
			if is_instance_valid(e[0]):
				e[0].queue_free()
			_son.erase(e)
	var dt: float = host._now - _t
	if absf(dt) < 0.5:
		return
	_t = host._now
	dt = clampf(dt, 0.0, 1.0) * hiz
	if down.is_empty() or Game.player == null:
		_ustalar([])
		return
	if VillageFall.yikim_suruyor():   # köy saldırı altında: usta çalışmaz, yıkılan geri kalkmaz
		_haber.clear()
		_haber_n = 0
		_ustalar([])
		return
	_duyur(host._now)
	var pp: Vector3 = Game.player.global_position
	var kavga: bool = Game.player.in_fight()
	var suren: Array = []
	var sira: Array = []
	for g in down:
		if g.has("san"):
			suren.append(g)
		elif host._now - float(g["t"]) > ENKAZ and g["root"].get_ref() != null:
			sira.append(g)
	for g in suren.duplicate():
		if (kavga and pp.distance_to(g["pos"]) < 60.0) or icinde(g, pp, 1.2):
			continue   # dövüş sürerken / üstünde biri varken usta çalışmaz
		g["ilerleme"] = minf(1.0, float(g["ilerleme"]) + dt / sure(g))
		_yuksel(g)
		if float(g["ilerleme"]) >= 1.0:
			_disari(g)
			suren.erase(g)
			if onemli(g) and pp.distance_to(g["pos"]) < 600.0:
				Hud.msg(Lang.t("%s yeniden ayakta.") % ad(g), Color(0.7, 1.0, 0.75), 4.0)
			kapat(g, true, host._now)
			bitir.call(g)
	if not sira.is_empty() and suren.size() < EKIP + down.size() / 12:
		sira.sort_custom(func(a, b): return float(a["t"]) - 1e5 * oncelik(a) < float(b["t"]) - 1e5 * oncelik(b))
		for g in sira:
			if not (kavga and pp.distance_to(g["pos"]) < 60.0) and not icinde(g, pp, 1.2):
				_basla(g, host)   # adımda bir şantiye: kurulum tek kareye yığılmasın
				suren.append(g)
				break
	_ustalar(suren)


static func _duyur(now: float) -> void:
	if _haber_n == 0:
		return
	if not _haber.is_empty():
		var g: Dictionary = _haber[0]
		for h in _haber:
			if float(h["h"]) > float(g["h"]):
				g = h
		var dk := maxi(1, ceili(kalan(g, now) / 60.0))
		if _haber_n > 1:
			Hud.msg(Lang.t("%s ve %d yapı daha yıkıldı. Ustalar yerinde onaracak: yaklaşık %d dakika.") % [ad(g), _haber_n - 1, dk], Color(1, 0.75, 0.5), 6.0)
		else:
			Hud.msg(Lang.t("%s yıkıldı. Ustalar yerinde onaracak: yaklaşık %d dakika.") % [ad(g), dk], Color(1, 0.75, 0.5), 6.0)
	_haber.clear()
	_haber_n = 0


## Enkaz kalkar, iskele kurulur, bina yükselmeye başlar
static func _basla(g: Dictionary, host: Node) -> void:
	var VR = LazyFx.g("VillageRuin")
	g["ilerleme"] = float(g.get("ilerleme", 0.0))
	g["san"] = {"adim": -1.0}
	var cs0 = g.get("rubble_cs")
	if cs0 != null and is_instance_valid(cs0):
		cs0.queue_free()
	g.erase("rubble_cs")
	if g.has("k2"):
		var yol := model_yolu(String(g["k2"]))
		if yol != "":
			g["san"]["yol"] = yol
			ResourceLoader.load_threaded_request(yol)
	# katı şekiller binayla birlikte yükselir (yarım duvar da duvardır)
	if not g["bridge"]:
		var body := StaticBody3D.new()
		host.get_tree().current_scene.add_child(body)
		var l: Array = []
		for s in g["shapes"]:
			if is_instance_valid(s):
				var c := CollisionShape3D.new()
				c.shape = s.shape
				l.append([c, s.global_transform])
				body.add_child(c)
		g["san"]["body"] = body
		g["san"]["cs"] = l
		_kati(g, 0.03)
	if not g["san"].has("yol") and not g["bridge"]:
		var pr: Array = []
		for wr in g["undo"]["cut"]:   # hazır modeli olmayan yapı (Hokage kulesi...): köy karosundan kendi üçgenleri
			var mi = wr.get_ref()
			if mi != null and is_instance_valid(mi) and mi.visibility_range_begin <= 1.0:
				pr.append(wr)
		if not pr.is_empty():
			var kk := Node3D.new()
			host.get_tree().current_scene.add_child(kk)
			kk.global_position = g["pos"]
			g["san"]["model"] = kk
			g["san"]["parca"] = pr
	if not g["san"].has("yol"):
		_iskele(g, host, AABB(Vector3(-float(g["w"]) * 0.5, 0, -float(g["d"]) * 0.5), Vector3(float(g["w"]), float(g["h"]), float(g["d"]))))


static func _iskele(g: Dictionary, host: Node, ab: AABB) -> void:
	if g["bridge"]:
		return
	var b: Basis = g["basis"]
	var olc := b.get_scale()
	var orta := b * Vector3(ab.get_center().x, 0, ab.get_center().z)
	var gg := {"w": ab.size.x * olc.x, "d": ab.size.z * olc.z, "h": (ab.end.y) * olc.y, "basis": b, "pos": (g["pos"] as Vector3) + orta, "items": []}
	if g.has("rubble"):
		gg["rubble"] = g["rubble"]
	g.erase("rubble")
	LazyFx.g("VillageRuin")._site_begin(gg, host)
	g["san"]["iskele"] = gg["build"]["root"]
	g["san"]["on"] = [gg["pos"], gg["w"], gg["d"]]


static func model_yolu(ad_: String) -> String:
	var VR = LazyFx.g("VillageRuin")
	var yol := "%s%s.glb" % [VR.KOY_DIR.get(ad_.get_slice("_", 0), VR.K2_DIR), ad_]
	return yol if ResourceLoader.exists(yol) else ""


## Binanın çarpışmasız, yalnız yakın görüntülü kopyası: [düğüm, kutu]
static func govde(g: Dictionary, ps: PackedScene) -> Array:
	var n: Node3D = ps.instantiate()
	for c in n.find_children("*", "CollisionObject3D", true, false):
		c.free()
	var ab := AABB()
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		if String(mi.name).begins_with("uzak"):
			mi.free()
			continue
		if g.has("boya"):
			LazyFx.g("VillageRuin")._boya(mi, g)
		var a: AABB = mi.transform * mi.get_aabb()
		ab = a if ab.size == Vector3.ZERO else ab.merge(a)
	return [n, ab]


## Binanın kendi modeli yüklenince şantiyeye konur
static func _model(g: Dictionary) -> void:
	var sn: Dictionary = g["san"]
	var yol := String(sn["yol"])
	if ResourceLoader.load_threaded_get_status(yol) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		return
	var ps = ResourceLoader.load_threaded_get(yol)
	sn.erase("yol")
	var host: Node = WorldDamage
	if not ps is PackedScene:
		_iskele(g, host, AABB(Vector3(-float(g["w"]) * 0.5, 0, -float(g["d"]) * 0.5), Vector3(float(g["w"]), float(g["h"]), float(g["d"]))))
		return
	var gv := govde(g, ps)
	var n: Node3D = gv[0]
	var ab: AABB = gv[1]
	host.get_tree().current_scene.add_child(n)
	n.global_transform = Transform3D(g["basis"], g["pos"])
	sn["model"] = n
	sn["kat"] = KATLAR.kur(n, (g["pos"] as Vector3).y, ab.end.y * n.global_basis.get_scale().y, float(g["ilerleme"]))
	_iskele(g, host, ab)


## Köy karosundan binanın parçaları: adımda bir karo
static func _parca(g: Dictionary) -> void:
	var sn: Dictionary = g["san"]
	if sn.has("is"):
		var m = MC.ayikla_al(sn["is"])
		if m == null:
			return
		if m is ArrayMesh and is_instance_valid(sn["model"]):
			var kk: Node3D = sn["model"]
			var mi := MeshInstance3D.new()
			mi.mesh = m
			mi.visible = false   # bütün parçalar gelince katlara ayrılır
			kk.add_child(mi)
			mi.transform = Transform3D(Basis.IDENTITY, -kk.position) * (sn["is"]["xf"] as Transform3D)
		sn.erase("is")
	if (sn["parca"] as Array).is_empty():
		sn.erase("parca")
		if is_instance_valid(sn.get("model")):
			sn["kat"] = KATLAR.kur(sn["model"], (g["pos"] as Vector3).y, float(g["h"]), float(g["ilerleme"]))
		return
	var n = sn["parca"].pop_back().get_ref()
	if n != null and is_instance_valid(n):
		var jb: Dictionary = MC.ayikla_basla(n, int(g["undo"]["id"]))
		if not jb.is_empty():
			sn["is"] = jb


static func _yuksel(g: Dictionary) -> void:
	var sn: Dictionary = g["san"]
	if sn.has("parca") or sn.has("is"):
		_parca(g)
	if sn.has("yol"):
		_model(g)
	var p := maxf(0.03, float(g["ilerleme"]))
	var n = sn.get("kat")
	if n != null and is_instance_valid(n):
		n.oran(p)
	if p - float(sn["adim"]) >= 0.02 or p >= 1.0:
		_kati(g, p)


static func _kati(g: Dictionary, p: float) -> void:
	var sn: Dictionary = g["san"]
	sn["adim"] = p
	var y0: float = (g["pos"] as Vector3).y
	for e in sn.get("cs", []):
		if is_instance_valid(e[0]):
			var t: Transform3D = e[1]
			(e[0] as CollisionShape3D).global_transform = Transform3D(t.basis * Basis.from_scale(Vector3(1, p, 1)), Vector3(t.origin.x, y0 + (t.origin.y - y0) * p, t.origin.z))


## Bitiş: içeride kalan dövüşçü duvarın içinde kalmasın
static func _disari(g: Dictionary) -> void:
	var c: Vector3 = g["pos"]
	for f in Game.get_tree().get_nodes_in_group("fighters"):
		if f == Game.player or not f is Node3D or not icinde(g, f.global_position, 0.4):
			continue
		var y: Vector3 = f.global_position - c
		y.y = 0.0
		y = y.normalized() if y.length() > 0.1 else Vector3.BACK
		var q: Vector3 = f.global_position
		for k in 60:
			q += y
			if not icinde(g, q, 1.5):
				break
		q.y = Game.ground_height(q.x, q.z) + 0.3
		f.global_position = q


## Şantiyeyi kaldır. yumusak: yükselen kopya, köy karosu geri gelene kadar durur
static func kapat(g: Dictionary, yumusak := false, now := 0.0) -> void:
	if not g.has("san"):
		return
	var sn: Dictionary = g["san"]
	if sn.has("is"):
		WorkerThreadPool.wait_for_task_completion(sn["is"]["task"])
	for k in ["iskele", "body"]:
		var n = sn.get(k)
		if n != null and is_instance_valid(n):
			n.queue_free()
	var m = sn.get("model")
	if m != null and is_instance_valid(m):
		if yumusak:
			_son.append([m, now])
		else:
			m.queue_free()
	g.erase("san")
	g["ilerleme"] = 0.0


## Köyün ustaları süren şantiyelerin başında (VillageLife "repair" iş yeri)
static var ek: Array = []   # yeniden kurulan köyün şantiyeleri (village_blast.gd)
static func _ustalar(suren0: Array) -> void:
	var suren: Array = suren0 + ek
	var now := Time.get_ticks_msec()
	for e in _yer:
		if e[1] != null and not (e[1] in suren):
			e[0]["off"] = true
			e[1] = null
			e[2] = now
	for g in suren:
		if not g["san"].has("on") or _yer.any(func(e): return e[1] is Dictionary and is_same(e[1], g)):
			continue
		var vid := VillageFall.vid_at(g["pos"], 1.1)
		if not VL.sites.has(vid):
			continue
		var bos = null
		var n := 0
		for e in _yer:
			if e[3] == vid and (VL.sites[vid] as Array).any(func(s): return is_same(s, e[0])):
				n += 1
				if e[1] == null and now - int(e[2]) > 3000:
					bos = e
		if bos == null:
			if n >= USTA:
				continue
			var sd := {"type": "repair", "pos": Vector3.ZERO, "off": true, "acil": true}
			(VL.sites[vid] as Array).append(sd)
			bos = [sd, null, 0, vid]
			_yer.append(bos)
		var on: Array = g["san"]["on"]
		var yaw := Basis(Vector3.UP, (g["basis"] as Basis).get_euler().y)
		var s: Dictionary = bos[0]
		var iyi := Vector3.ZERO
		var fark := 1e9
		for y in [Vector3(0, 0, 1), Vector3(0, 0, -1), Vector3(1, 0, 0), Vector3(-1, 0, 0)]:   # en düz, açık cephe
			var q: Vector3 = (on[0] as Vector3) + yaw * (y * ((float(on[2]) if y.z != 0.0 else float(on[1])) * 0.5 + 2.2))
			var gy := Game.ground_height(q.x, q.z)
			if absf(gy - (on[0] as Vector3).y) < fark - 0.05:
				fark = absf(gy - (on[0] as Vector3).y)
				iyi = Vector3(q.x, gy, q.z)
		s["pos"] = iyi
		s["house"] = on[0]
		s["w"] = minf(float(on[1]), 16.0)
		s["off"] = false
		bos[1] = g
