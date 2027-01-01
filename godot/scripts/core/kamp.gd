extends Node
## Yabanda kamp + hayatta kalma becerileri (oyuncu isteği 2026-12-25: Kenshi tarzı; beceri menüden değil yaparak gelişir).
## · Kamp kur (Çanta > Kamp Takımı, ya da sefer görevi): odun topla → ateşi yak → çadırı kur → avlan / balık tut → pişir → sabaha kadar uyu.
## · Beş beceri: ateş, av, pişirme, kamp, iz. Her iş kendi becerisini geliştirir (profil "survival"); seviye 0..5.
## · Her şey dünyada gerçek nesne: dallar yerde yatar, ateş yanar ve söner (odunla beslenir), hayvan gerçek av, balık gerçek su kıyısında.
## · Kamp kayıtta durur (profil "kamp"); sen toplayana kadar yerinde kalır. Hareketler MissionWork'ün pozlarıyla (yeni poz sistemi yok).

const CK := preload("res://scripts/world/camp_kit.gd")
const WL := preload("res://scripts/world/wildlife.gd")
const AD := {"ates": "Ateş yakma", "av": "Avcılık ve balıkçılık", "pisir": "Yabanda yemek", "kamp": "Kamp kurma", "iz": "İz sürme ve yön bulma"}
const ESIK := [0, 6, 16, 32, 55, 85]   # seviye eşikleri (beceri puanı)
const ODUN := 3                        # ateş için gereken dal
const ATES_SN := 900.0                 # üç dal kaç oyun saniyesi yanar
const TEKNIK := {"av": "hayatta_kehaidachi", "iz": "hayatta_kusawana", "pisir": "hayatta_yasochiryo"}   # yabanda öğrenilen teknikler (seviye 3)

static var _i: Node
var kok: Node3D            # kampın sahnedeki kökü
var ates_dugum: Node3D
var cadir_dugum: Node3D
var noktalar: Array = []   # Interact kayıtları
var avlar: Array = []
var _t := 0.0
var _gece_olay := false


static func I() -> Node:
	if not is_instance_valid(_i):
		_i = load("res://scripts/core/kamp.gd").new()
		_i.name = "Kamp"
		Game.player.get_tree().current_scene.add_child(_i)
	return _i


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func W() -> MissionWork:
	return MissionWork.I()


# ------------------------------------------------------------------ beceri
static func beceri() -> Dictionary:
	if not Game.profile.has("survival"):
		Game.profile["survival"] = {}
	return Game.profile["survival"]


static func sv(k: String) -> int:
	var x := float(beceri().get(k, 0.0))
	var n := 0
	for i in range(1, ESIK.size()):
		if x >= ESIK[i]:
			n = i
	return n


static func kazan(k: String, m := 1.0) -> void:
	var o := sv(k)
	var kat := 1.1 if Buffs.has("tok") else 1.0
	beceri()[k] = float(beceri().get(k, 0.0)) + m * kat
	var y := sv(k)
	if y > o:
		Hud.banner(T("BECERİ GELİŞTİ"), "%s  %d / 5" % [T(AD[k]), y], Color(0.75, 0.95, 0.55))
		if y >= 3 and TEKNIK.has(k):
			Hud.msg(T("Yabanda öğrendiklerin birikiyor. Ateşin başında bir gece daha geçir; bunu kendi tekniğine çevirebilirsin."), Color(0.85, 0.95, 0.7), 6.0)


## Yabanda bir gece geçirince: becerisi 3 olan ve daha bilinmeyen teknik öğrenilir (hocası yok; yaban öğretir)
static func _teknik_kontrol() -> bool:
	for k in TEKNIK:
		var j: String = TEKNIK[k]
		if sv(k) >= 3 and Data.jutsu.has(j) and not j in Game.profile.get("learned", []):
			if Progress.learn(j):
				LazyFx.g("Journal").add(T("Yabanda geçen gecelerin sana %s tekniğini öğretti.") % String(Data.jutsu[j]["name"]), "milestone")
				return true
	return false


# ------------------------------------------------------------------ kurma
static func kayit() -> Dictionary:
	return Game.profile.get("kamp", {})


## Burada kamp kurulur mu: açık arazi, köy dışı, su dışı, dövüş yok. Boş metin = olur
static func engel(p: Vector3) -> String:
	if Interiors.inst != null and Interiors.inst.inside != "":
		return "Kamp açık havada kurulur."
	var m := Game.to_map(p)
	for v in Game.world_info["villages"]:
		if m.distance_to(Vector2(float(v["x"]), float(v["y"]))) < float(v.get("r", 200)) * 1.05:
			return "Köyün içinde kamp kurulmaz. Yabana çık."
	if Game.terrain_height(p.x, p.z) < Game.water_level(p.x, p.z) + 0.3:
		return "Burası ıslak. Kuru bir düzlük bul."
	for e in Game.player.get_tree().get_nodes_in_group("fighters"):
		if e is Enemy and e.team == "enemy" and not e.is_dead() and e.target == Game.player and e.global_position.distance_to(p) < 60.0:
			return "Peşinde düşman varken kamp kurulmaz."
	return ""


## Çantadan: Kamp Takımı
static func cantadan() -> void:
	var pl = Game.player
	if not kayit().is_empty():
		var kp := _yer()
		if kp.distance_to(pl.global_position) < 60.0:
			Hud.msg(T("Kampın zaten burada."), Color(1, 0.8, 0.5))
			return
		Hud.dialog(T("Kamp Takımı"), T("Başka bir yerde kurulu kampın var. Onu bırakıp burada yenisini kurayım mı?"), [
			{"label": T("Burada kur"), "cb": func():
				I().topla(false)
				I()._kur_oyuncu()},
			{"label": T("Vazgeç"), "cb": func(): pass}])
		return
	I()._kur_oyuncu()


func _kur_oyuncu() -> void:
	var pl = Game.player
	var fd: Vector3 = pl.face_dir()
	var at: Vector3 = Missions.open_ground(pl.global_position + fd * 4.0, 14.0)
	var e := engel(at)
	if e != "":
		Hud.msg(T(e), Color(1, 0.75, 0.5))
		return
	kur(at, atan2(-fd.x, -fd.z))
	Hud.banner(T("KAMP YERİ"), T("Dal topla, ateşi yak, çadırı kur"), Color(0.95, 0.85, 0.6))


func kur(at: Vector3, yaw: float, sefer := "") -> void:
	var m := Game.to_map(at)
	Game.profile["kamp"] = {"at": [m.x, m.y], "yaw": yaw, "ates": 0.0, "cadir": 0, "dal": [], "sefer": sefer, "gece": 0}
	var dl := []
	for i in 6:   # yere düşmüş dallar: kampın çevresinde, 7-20 m
		var a := i * 1.05 + randf_range(-0.3, 0.3)
		var q: Vector3 = Missions.open_ground(at + Vector3(cos(a), 0, sin(a)) * randf_range(7.0, 20.0), 8.0)
		var qm := Game.to_map(q)
		dl.append([qm.x, qm.y])
	Game.profile["kamp"]["dal"] = dl
	_insa()


static func _yer() -> Vector3:
	var k := kayit()
	if k.is_empty():
		return Vector3.ZERO
	var p: Vector3 = Game.from_map(Vector2(float(k["at"][0]), float(k["at"][1])))
	p.y = Game.ground_height(p.x, p.z)
	return p


## Kaydı sahneye kurar (yükleme, geri dönme)
func _insa() -> void:
	_sok()
	var k := kayit()
	if k.is_empty():
		return
	if Game.islak(float(k["at"][0]), -float(k["at"][1])):   # eski kayıt: suyun dibine kurulmuş görev kampı kuru yere (gewdf.png)
		k["at"] = Missions._temiz([float(k["at"][0]), float(k["at"][1])])
		k["dal"] = (k["dal"] as Array).map(func(d): return Missions._temiz([float(d[0]), float(d[1])]) if Game.islak(float(d[0]), -float(d[1])) else d)
	var at := _yer()
	kok = Node3D.new()
	kok.name = "OyuncuKampi"
	get_tree().current_scene.add_child(kok)
	kok.global_position = at
	kok.rotation.y = float(k["yaw"])
	_esya("ates_yeri", Vector3.ZERO, 0.0)
	_esya("kutuk", Vector3(-1.75, 0, 0.55), 1.25)   # oturma kütükleri ateşe dönük
	_esya("kutuk", Vector3(1.75, 0, 0.4), -1.4)
	_esya("canta", Vector3(-2.3, 0, -1.6), 0.7)
	ates_dugum = Node3D.new()
	kok.add_child(ates_dugum)
	if _yaniyor():
		CK.fire_fx(ates_dugum, kok.global_position, 1.0)
	_cadir_kur()
	_nokta(at, 2.4, "ates", "[F] Ateş")
	_nokta(_l(0, -4.0), 2.8, "cadir", "[F] Çadır")
	_nokta(_l(-2.3, -1.6), 1.8, "canta", "[F] Kamp çantası")
	var i := 0
	for d in k["dal"]:
		var q: Vector3 = Game.from_map(Vector2(float(d[0]), float(d[1])))
		q.y = Game.ground_height(q.x, q.z)
		_dal(q, i)
		i += 1
	if OS.get_environment("KAMP_AVSIZ") == "":
		_av_koy(at)
	_balik_koy(at)
	_etiket()


func _l(x: float, z: float) -> Vector3:
	var p := kok.to_global(Vector3(x, 0, z))
	p.y = Game.ground_height(p.x, p.z)
	return p


func _sok() -> void:
	for it in noktalar:
		Interact.items.erase(it)
	noktalar.clear()
	for a in avlar:
		if is_instance_valid(a) and not a.dead:
			a.queue_free()
	avlar.clear()
	if is_instance_valid(kok):
		kok.queue_free()
	kok = null


func _nokta(p: Vector3, r: float, is_: String, et: String, node: Node3D = null) -> Dictionary:
	var it := {"pos": p + Vector3.UP * 0.4, "radius": r, "kind": "kamp", "is": is_, "label": T(et), "node": node if node != null else kok}
	Interact.add(it)
	noktalar.append(it)
	return it


func _sil(it: Dictionary) -> void:
	Interact.items.erase(it)
	noktalar.erase(it)


static func odun() -> int:
	return int(Game.profile["inventory"].get("odun", 0))


static func _yaniyor() -> bool:
	return float(kayit().get("ates", 0.0)) > Aging.clock()


## Yazılar kampın durumunu söyler
func _etiket() -> void:
	for it in noktalar:
		match String(it["is"]):
			"ates":
				if _yaniyor():
					it["label"] = T("[F] Ateşin başına otur")
				elif odun() < ODUN:
					it["label"] = T("[F] Ateş için dal lazım (%d/%d)") % [odun(), ODUN]
				else:
					it["label"] = T("[F] Ateşi yak")
			"cadir":
				it["label"] = T("[F] Çadırda sabaha kadar uyu") if int(kayit().get("cadir", 0)) > 0 else T("[F] Çadırı kur")


# ------------------------------------------------------------------ parçalar
func _dal(q: Vector3, i: int) -> void:
	var n := Node3D.new()
	kok.add_child(n)
	n.global_position = q
	var b := MB.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = i * 77 + int(q.x)
	for k in 4:   # çatallı kuru dallar: gövde + yan sürgün, üst üste yığılı
		var a := rng.randf() * TAU
		var o := Vector3(rng.randf_range(-0.15, 0.15), 0.05 + 0.045 * k, rng.randf_range(-0.15, 0.15))
		var d := Vector3(cos(a), 0.06, sin(a))
		var L := rng.randf_range(0.45, 0.75)
		var c := Color(0.36, 0.27, 0.18).lightened(rng.randf() * 0.12)
		CK._rod(b, Transform3D(), o - d * L, o + d * L, rng.randf_range(0.02, 0.035), c, 6)
		var y := d.rotated(Vector3.UP, 0.6 if k % 2 else -0.7)
		CK._rod(b, Transform3D(), o + d * L * 0.25, o + d * L * 0.25 + y * L * 0.5 + Vector3.UP * 0.06, 0.014, c.darkened(0.1), 5)
	W()._part(n, b)
	_nokta(q, 1.9, "dal", "[F] Kuru dalları topla", n)["i"] = i


func _cadir_kur() -> void:
	var lv := int(kayit().get("cadir", 0))
	if lv <= 0:
		return
	cadir_dugum = _cadir_mesh(lv)


## Kamp eşyası (plan/blender/konoha2/kamp_takim.py → k2_kamp_*.glb): görünen ağ + çarpışma aynı dosyada; zemin eğimine oturur
func _esya(ad: String, yer: Vector3, yaw: float, ust: Node3D = null) -> Node3D:
	var n: Node3D = (load("res://assets/world_bl/konoha2/k2_kamp_%s.glb" % ad) as PackedScene).instantiate()
	(ust if ust != null else kok).add_child(n)
	n.position = yer
	n.rotation.y = yaw
	if kok.is_inside_tree() and yer != Vector3.ZERO:
		var g: Vector3 = kok.to_global(yer)
		n.position.y = Game.ground_height(g.x, g.z) - kok.global_position.y
	return n


## Barınak beceriyle büyür: 1 gergi bez, 2-3 mahya çadırı, 4-5 duvarlı büyük çadır (et askısı, sandık, fener)
func _cadir_mesh(lv: int) -> Node3D:
	var n := Node3D.new()
	kok.add_child(n)
	if lv <= 1:
		_esya("cadir_a", Vector3(0, 0, -3.4), 0.0, n)
	elif lv <= 3:
		_esya("cadir_b", Vector3(0, 0, -4.4), 0.0, n)
	else:
		_esya("cadir_c", Vector3(0, 0, -5.0), 0.0, n)
	return n


## Kampın açığında gerçek av: beceri arttıkça hayvan seni daha geç fark eder, izleri daha çok görürsün
func _av_koy(at: Vector3) -> void:
	var tur: Array = (WL.BY_BIOME.get(Game.biome_at(at.x, at.z), []) as Array).filter(func(x): return Prey.DEF.has(x))
	var tek: String = tur.pick_random() if not tur.is_empty() else "tavşan"
	var a0 := randf() * TAU
	for i in 2:
		var a := a0 + i * 2.2
		var q: Vector3 = Missions.open_ground(at + Vector3(cos(a), 0, sin(a)) * randf_range(55.0, 85.0), 14.0)
		q.y = Game.terrain_height(q.x, q.z)
		if q.y < Game.water_level(q.x, q.z) + 0.2:
			continue
		var p := Prey.new()
		p.kind = tek if i == 0 else ("tavşan" if randf() < 0.6 else tek)
		p.position = q
		p.on_dead = _av_oldu
		get_tree().current_scene.add_child(p)
		p.d = p.d.duplicate()
		for s in ["see", "hear"]:
			p.d[s] = float(p.d[s]) * (1.0 - 0.09 * sv("av"))
		avlar.append(p)
		_iz_koy(at, q, p)


## Her sabah: gece yeni hayvanlar geçmiştir (taze izler), rüzgâr yeni kuru dal düşürmüştür. Dünkü leş (alınmamış et) yerinde kalır.
func _sabah_yenile() -> void:
	for it in noktalar.duplicate():
		if String(it["is"]) == "iz":
			_sil(it)
			if is_instance_valid(it.get("node")) and it["node"] != kok:
				it["node"].queue_free()
	for a in avlar.duplicate():
		if is_instance_valid(a) and not a.dead:
			avlar.erase(a)
			a.queue_free()
	_av_koy(_yer())
	_dal_yenile()


func _dal_yenile() -> void:
	var dl: Array = kayit()["dal"]
	while dl.size() < 6:
		var ac := randf() * TAU
		var q: Vector3 = Missions.open_ground(_yer() + Vector3(cos(ac), 0, sin(ac)) * randf_range(8.0, 19.0), 8.0)
		q.y = Game.ground_height(q.x, q.z)
		var m := Game.to_map(q)
		dl.append([m.x, m.y])
		_dal(q, dl.size() - 1)


## Kamptan ava uzanan taze izler: iz sürme becerisi arttıkça daha çok basamak görünür
func _iz_koy(at: Vector3, q: Vector3, p: Prey) -> void:
	var dv := q - at
	dv.y = 0.0
	var L := dv.length()
	var yon := dv / L
	var yan := yon.cross(Vector3.UP)
	var son := 0.45 + 0.1 * sv("iz")
	var b := MB.new()
	var u := 9.0
	while u < L * son:
		for s in [-1.0, 1.0]:
			var o: Vector3 = at + yon * (u + 0.35 * s) + yan * (0.14 * s + sin(u * 0.13) * 1.6)
			o.y = Game.ground_height(o.x, o.z) + 0.012
			var y := atan2(yon.x, yon.z)
			for t in [-1.0, 1.0]:   # çift tırnak / pati: iki damla
				b.add_xf("sphere", Transform3D(Basis(Vector3.UP, y) * Basis.from_scale(Vector3(0.05, 0.012, 0.11)), o + yan * 0.032 * t - kok.global_position), Color(0.13, 0.1, 0.07), 6)
		u += 2.6
	var n := Node3D.new()
	kok.add_child(n)
	n.global_transform = Transform3D(Basis(), kok.global_position)
	W()._part(n, b)
	var ilk := at + yon * 11.0
	ilk.y = Game.ground_height(ilk.x, ilk.z)
	_nokta(ilk, 2.2, "iz", "[F] İzi oku", n)["av"] = p


## 90 m içinde su varsa kıyıda olta yeri
func _balik_koy(at: Vector3) -> void:
	for r in [12.0, 20.0, 30.0, 42.0, 56.0, 72.0, 90.0]:
		for k in 20:
			var a := TAU * k / 20.0
			var d := Vector3(cos(a), 0, sin(a))
			var s: Vector3 = at + d * (r + 3.4)
			var wl := Game.water_level(s.x, s.z)
			if Game.terrain_height(s.x, s.z) > wl - 0.45:
				continue
			var kara: Vector3 = at + d * r   # sudan kampa doğru ilk kuru yer
			var j := 0
			while Game.terrain_height(kara.x, kara.z) < wl + 0.12 and j < 24:
				kara -= d * 0.5
				j += 1
			if j >= 24:
				continue
			kara.y = Game.ground_height(kara.x, kara.z)
			var su: Vector3 = kara + d * 4.6
			su.y = wl + 0.03
			if Game.terrain_height(su.x, su.z) > wl - 0.25:
				continue
			var n := Node3D.new()
			kok.add_child(n)
			n.global_position = su
			var it := _nokta(kara, 2.2, "balik", "[F] Oltayı at", n)
			it["kara"] = kara
			it["su"] = su
			it["yan"] = kara + d.cross(Vector3.UP) * 0.7
			return


# ------------------------------------------------------------------ [F]
func isle(it: Dictionary) -> void:
	var w := W()
	if w.busy_run or not is_instance_valid(kok):
		return
	match String(it["is"]):
		"ates":
			if _yaniyor():
				_ates_menu()
			elif odun() < ODUN:
				Hud.msg(T("Kuru dal topla: kampın çevresinde yerde duruyorlar (%d/%d).") % [odun(), ODUN], Color(1, 0.85, 0.6))
			else:
				_is(_ates_yak)
		"cadir":
			if int(kayit().get("cadir", 0)) <= 0:
				_is(_cadir_isi)
			else:
				_is(_uyu)
		"canta":
			_canta_menu()
		"dal":
			_is(_dal_topla.bind(it))
		"iz":
			_is(_iz_oku.bind(it))
		"et":
			_is(_et_al.bind(it))
		"balik":
			_is(_balik_tut.bind(it))


## Bir işi eliyle yap: oyuncu kilitlenir, bitince serbest
func _is(f: Callable) -> void:
	var w := W()
	var pl = Game.player
	w.busy_run = true
	w._lock(60.0)
	await f.call()
	if is_instance_valid(pl):
		w._clear_pose(pl)
		pl.model.play("idle", 0.25)
	w._release_player()
	w.busy_run = false
	_etiket()


func _dal_topla(it: Dictionary) -> void:
	var w := W()
	var pl = Game.player
	var n: Node3D = it["node"]
	var yer: Vector3 = n.global_position
	await w._stand_at(n, 0.7)
	w._pose(pl, "grab_low", {"sit": "seiza", "anim": "idle", "at": n.global_position, "lift": 0.0})
	await w._wait(0.6)
	w.st[pl]["pop"] = w.st[pl]["t"]
	Sfx.play("pickup", n.global_position, 0.8, 0.8)
	_sil(it)
	n.queue_free()
	await w._wait(0.45)
	Game.profile["inventory"]["odun"] = odun() + 1
	var dl: Array = kayit()["dal"]
	var kal := []
	for x in dl:
		var q: Vector3 = Game.from_map(Vector2(float(x[0]), float(x[1])))
		if Vector2(q.x - yer.x, q.z - yer.z).length() > 1.0:
			kal.append(x)
	kayit()["dal"] = kal
	Hud.float_text(T("+1 kuru dal (%d/%d)") % [odun(), ODUN], Color(0.8, 1, 0.7))
	kazan("kamp", 0.5)
	_sefer("dal")


## Çakmaktaşı: her vuruşta kıvılcım; beceri arttıkça daha az vuruşta tutuşur. Katon bilen küçük bir alevle yakar.
func _ates_yak() -> void:
	var w := W()
	var pl = Game.player
	await w._stand_at(kok, 1.15)
	var at := kok.global_position + Vector3.UP * 0.12
	var kat: bool = "katon" in Game.profile.get("elements", [])
	Game.profile["inventory"]["odun"] = maxi(0, odun() - ODUN)
	if kat and pl.chakra >= 6.0:
		pl.chakra -= 6.0
		w._pose(pl, "seal", {"anim": "idle", "sit": "seiza"})
		await w._wait(0.8)
	else:
		w._pose(pl, "grab_low", {"sit": "seiza", "anim": "idle", "at": at, "lift": 0.0})
		await w._wait(0.5)
		for i in maxi(1, 6 - sv("ates")):
			Sfx.play("clash", at, 1.7, 0.35)
			_kivilcim(at)
			await w._wait(0.55)
	kayit()["ates"] = Aging.clock() + ATES_SN * (1.0 + 0.15 * sv("ates"))
	CK.fire_fx(ates_dugum, kok.global_position, 1.0)
	Sfx.play("fire", at, 0.9, 0.6)
	kazan("ates", 3.0)
	Hud.msg(T("Ateş tutuştu."), Color(1, 0.85, 0.55))
	await w._wait(0.4)
	_sefer("ates")


func _kivilcim(at: Vector3) -> void:
	var n := Node3D.new()
	add_child(n)
	n.global_position = at
	var b := MB.new()
	for i in 9:
		var a := randf() * TAU
		var d := Vector3(cos(a), randf_range(0.4, 1.6), sin(a)).normalized()
		CK._rod(b, Transform3D(), d * 0.06, d * randf_range(0.14, 0.3), 0.004, Color(1.0, 0.8, 0.4), 4)
	var mi := MeshInstance3D.new()
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(2.6, 1.7, 0.7)
	mi.mesh = b.build(m)
	n.add_child(mi)
	var tw := n.create_tween()
	tw.tween_property(n, "scale", Vector3.ONE * 1.6, 0.16)
	tw.tween_callback(n.queue_free)


## Çadır: dört kazık çakılır, bez kalkar
func _cadir_isi() -> void:
	var w := W()
	var pl = Game.player
	var lv := clampi(sv("kamp"), 1, 5)
	var y := _cadir_mesh(lv)
	y.scale = Vector3(1, 0.04, 1)
	for k in 3:
		var q := _l([-1.7, 1.7, 0.0][k], [-3.0, -3.0, -2.7][k])
		await w._go_w(pl, q, 2.6, false, 0.15)
		w._look_at(pl, _l(0, -4.6))
		w._pose(pl, "grab_low", {"sit": "seiza", "anim": "idle", "at": q + pl.face_dir() * 0.5, "lift": 0.0})
		await w._wait(0.35)
		for i in 2:
			Sfx.play("block", q, 0.8, 0.5)
			await w._wait(0.28)
		w._clear_pose(pl)
		var tw := y.create_tween()
		tw.tween_property(y, "scale:y", [0.35, 0.7, 1.0][k], 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	await w._wait(0.4)
	cadir_dugum = y
	kayit()["cadir"] = lv
	kazan("kamp", 3.0)
	Hud.msg(T(["Gergi bez kuruldu: başını örter, o kadar.", "Çadır hazır.", "Sağlam bir çadır kurdun."][0 if lv <= 1 else (1 if lv <= 3 else 2)]), Color(0.85, 0.95, 0.7))
	_sefer("cadir")


func _iz_oku(it: Dictionary) -> void:
	var w := W()
	var pl = Game.player
	w._pose(pl, "examine", {"anim": "idle", "sit": "seiza", "at": it["pos"]})
	await w._wait(1.5)
	_sil(it)
	var p = it.get("av")
	kazan("iz", 2.0)
	if is_instance_valid(p) and not p.dead:
		var d: Vector3 = p.global_position - pl.global_position
		var yon: String = ["kuzey", "kuzeydoğu", "doğu", "güneydoğu", "güney", "güneybatı", "batı", "kuzeybatı"][posmod(int(round(atan2(d.x, -d.z) / (TAU / 8.0))), 8)]
		var tx := T("%s izi, taze. %s yönüne gitmiş.") % [T(p.display), T(yon).capitalize()]
		if sv("iz") >= 2:
			tx += " " + T("Yaklaşık %d adım ötede.") % int(d.length() * 1.3)
		Hud.msg(tx, Color(0.85, 0.95, 0.75), 6.0)
		if sv("iz") >= 3 and Missions.active().is_empty():
			Game.profile["waypoint"] = [p.global_position.x, p.global_position.y, p.global_position.z, T("Taze iz: %s") % T(p.display)]
			Game.profile["track"] = "waypoint"
	else:
		Hud.msg(T("İz eskimiş; hayvan çoktan gitmiş."), Color(0.8, 0.8, 0.8))
	_sefer("iz")


func _av_oldu(p: Prey) -> void:
	kazan("av", 3.0)
	_nokta(p.global_position, 2.6, "et", "[F] Avı temizle, etini al", p)
	Hud.msg(T("%s yere serildi. Etini al, ateşte pişir.") % T(p.display), Color(0.8, 1, 0.8))


func _et_al(it: Dictionary) -> void:
	var w := W()
	var pl = Game.player
	var p: Prey = it["node"]
	if not is_instance_valid(p):
		_sil(it)
		return
	await w._stand_at(p, 0.8)
	w._pose(pl, "cut", {"anim": "idle", "sit": "seiza", "at": p.global_position + Vector3.UP * 0.2})
	for i in 3:
		await w._wait(0.6)
		Sfx.play("slash", p.global_position, 0.7, 0.3)
	_sil(it)
	var n: int = {"geyik": 3, "domuz": 3, "tavşan": 1}.get(p.kind, 1) + (1 if sv("av") >= 3 else 0)
	Game.profile["inventory"]["cig_et"] = int(Game.profile["inventory"].get("cig_et", 0)) + n
	Hud.float_text(T("+%d çiğ et") % n, Color(1, 0.8, 0.7))
	avlar.erase(p)
	var tw := p.create_tween()   # leş görüş dışına çıkınca değil, üstü toprakla örtülerek kalkar
	tw.tween_interval(3.0)
	tw.tween_property(p, "position:y", p.position.y - 1.2, 2.0)
	tw.tween_callback(p.queue_free)
	_sefer("av")


func _balik_tut(it: Dictionary) -> void:
	var w := W()
	var kara: Vector3 = it["kara"]
	var eski: Dictionary = w.job_d
	var spot := Node3D.new()
	kok.add_child(spot)
	spot.global_position = it["su"]
	w.job_d = {"cast_at": kara, "start": kara, "basket": it["yan"], "fish_n": 0}
	var ji := {"node": spot, "silent": false, "pos": it["pos"], "radius": 0.01, "kind": "kamp", "is": "yok"}
	await w._act_fish(ji)
	w.job_d = eski
	Interact.items.erase(ji)   # kaçırınca kendi kaydını yeniden ekliyor: bizim nokta zaten duruyor
	if not ji["silent"]:
		Game.profile["inventory"]["cig_balik"] = int(Game.profile["inventory"].get("cig_balik", 0)) + 1
		kazan("av", 2.0)
		_sefer("balik")
	if is_instance_valid(spot):
		spot.queue_free()


# ------------------------------------------------------------------ ateş başı
func _ates_menu() -> void:
	var inv: Dictionary = Game.profile["inventory"]
	var cig := int(inv.get("cig_et", 0)) + int(inv.get("cig_balik", 0))
	var o := []
	if cig > 0:
		o.append({"label": T("Yemek pişir (çiğ: %d)") % cig, "cb": func(): _is(_pisir)})
	if int(inv.get("izgara", 0)) > 0:
		o.append({"label": T("Izgara ye (%d)") % int(inv["izgara"]), "cb": func(): _is(_ye)})
	if odun() > 0:
		o.append({"label": T("Ateşe dal at (%d)") % odun(), "cb": func():
			inv["odun"] = odun() - 1
			kayit()["ates"] = float(kayit()["ates"]) + ATES_SN / ODUN
			kazan("ates", 0.5)
			Sfx.play("fire", kok.global_position, 1.1, 0.5)})
	o.append({"label": T("Biraz otur, ısın"), "cb": func(): _is(_otur)})
	o.append({"label": T("Kalk"), "cb": func(): pass})
	var kal := int((float(kayit()["ates"]) - Aging.clock()) / 60.0)
	Hud.dialog(T("Kamp ateşi"), T("Çıtırdayan dallar, sıcak bir ışık. Ateş %d dakika daha yanar.") % maxi(1, kal), o)


func _pisir() -> void:
	var w := W()
	var pl = Game.player
	await w._stand_at(kok, 1.2)
	var inv: Dictionary = Game.profile["inventory"]
	var tur := "cig_et" if int(inv.get("cig_et", 0)) > 0 else "cig_balik"
	# şişe geçirilmiş et alevin üstünde: elde tutulur, çevrilir
	var n := Node3D.new()
	add_child(n)
	var b := MB.new()
	CK._rod(b, Transform3D(), Vector3(0, 0, 0.75), Vector3(0, 0, -0.45), 0.012, Color(0.5, 0.38, 0.24), 5)
	for k in 3:
		b.add("sphere", Vector3(0, 0, -0.36 + k * 0.15), Vector3(0.13, 0.12, 0.14) if tur == "cig_et" else Vector3(0.09, 0.14, 0.17), Color(0.72, 0.33, 0.28) if tur == "cig_et" else Color(0.6, 0.62, 0.62), Vector3.ZERO, 8)
	var mi := W()._part(n, b)
	w._pose(pl, "grab_low", {"sit": "seiza", "anim": "idle", "at": kok.global_position + Vector3.UP * 0.55 + (pl.global_position - kok.global_position).normalized() * 0.6, "lift": 0.0})
	var t := 0.0
	var sure := 4.2 - 0.35 * sv("pisir")
	while t < sure:
		t += get_process_delta_time()
		n.global_position = kok.global_position + Vector3.UP * (0.72 + 0.02 * sin(t * 2.0))
		var bak: Vector3 = kok.global_position - pl.global_position
		n.rotation = Vector3(0, atan2(-bak.x, -bak.z), t * 1.6)
		if is_instance_valid(mi):
			mi.transparency = 0.0
		await get_tree().process_frame
	n.queue_free()
	inv[tur] = int(inv.get(tur, 0)) - 1
	if randf() < 0.3 - 0.1 * sv("pisir"):
		Hud.msg(T("Yandı! Ateşe fazla yakın tuttun."), Color(1, 0.6, 0.45))
		kazan("pisir", 1.5)
		return
	inv["izgara"] = int(inv.get("izgara", 0)) + 1
	kazan("pisir", 3.0)
	Sfx.play("pickup", kok.global_position, 1.0, 0.7)
	Hud.float_text(T("+1 ızgara"), Color(1, 0.85, 0.6))
	_sefer("pisir")


func _ye() -> void:
	var w := W()
	var pl = Game.player
	await w._stand_at(kok, 1.5)
	w._pose(pl, "rest", {"anim": "idle", "sit": "agura"})
	await w._wait(1.6)
	izgara_ye()
	await w._wait(0.6)


## Izgara: çantadan da yenir (can + tok karın; pişirme becerisiyle daha doyurucu)
static func izgara_ye() -> void:
	var inv: Dictionary = Game.profile["inventory"]
	if int(inv.get("izgara", 0)) <= 0:
		return
	inv["izgara"] = int(inv["izgara"]) - 1
	var pl = Game.player
	pl.hp = minf(pl.max_hp, pl.hp + pl.max_hp * (0.2 + 0.03 * sv("pisir")))
	LazyFx.g("MealInvite").fed()
	Sfx.play("heal", pl.global_position, 0.9, 0.6)
	Hud.msg(T("Karnın doydu."), Color(0.8, 1, 0.75))


func _otur() -> void:
	var w := W()
	var pl = Game.player
	await w._stand_at(kok, 1.7)
	w._pose(pl, "rest", {"anim": "idle", "sit": "agura"})
	for i in 6:
		await w._wait(1.0)
		pl.hp = minf(pl.max_hp, pl.hp + pl.max_hp * 0.02)
		pl.chakra = minf(pl.max_chakra, pl.chakra + pl.max_chakra * 0.02)


# ------------------------------------------------------------------ gece
func _uyu() -> void:
	var w := W()
	var pl = Game.player
	var lv := int(kayit()["cadir"])
	for e in get_tree().get_nodes_in_group("fighters"):
		if e is Enemy and e.team == "enemy" and not e.is_dead() and e.global_position.distance_to(pl.global_position) < 45.0:
			Hud.msg(T("Yakında düşman varken gözünü kapatamazsın."), Color(1, 0.7, 0.5))
			return
	var yanik := _yaniyor()
	var yat := _l(0, -4.4 if lv <= 3 else -5.0)
	await w._go_w(pl, _l(0, -2.6), 2.2, false, 0.2)
	var in_ = Interiors.inst
	pl.global_position = yat + Vector3.UP * 0.12
	pl.facing = kok.rotation.y
	pl.model.current = "getup"
	pl.model.anim.play(CharacterModel.ANIM["getup"], 0.3, -1.4, true)
	await w._wait(1.8)
	if in_ != null:
		await in_._fade(1.0, 0.9)
	# ateş yanmıyorsa ya da kamp acemiyse gece bir hayvan kampı basar
	var baskin := not _gece_olay and randf() < (0.15 if yanik else 0.55) - 0.05 * sv("kamp")
	if not _gece_olay and String(kayit().get("sefer", "")) != "" and int(kayit().get("gece", 0)) == 0:
		baskin = true   # sefer: ilk gece mutlaka bir şey olur
	if Game.world:
		Game.world.env.time_of_day = 0.99 if baskin else 0.27
	if not baskin:
		LazyFx.g("MealInvite").uyudu()
	if not baskin:
		pl.hp = minf(pl.max_hp, pl.hp + pl.max_hp * (0.4 + 0.12 * lv))
		pl.chakra = pl.max_chakra
		Buffs.add("dinlenmis", 300.0 + 120.0 * lv, {"melee": 1.03 + 0.01 * lv})
		kayit()["gece"] = int(kayit().get("gece", 0)) + 1
		_sabah_yenile()
		kayit()["ates"] = 0.0
		_gece_olay = false
	await w._wait(0.6)
	if in_ != null:
		in_._fade(0.0, 0.9)
	pl.model.play("getup", 0.1, 1.0, true)
	await w._wait(1.6)
	await w._go_w(pl, _l(0, -2.0), 2.4, false, 0.2)
	if baskin:
		_gece_olay = true
		_baskin()
		return
	_ates_sondur()
	kazan("kamp", 4.0)
	kazan("iz", 1.0)
	if not _teknik_kontrol():
		Hud.banner(T("GÜN DOĞDU"), T("Yabanda bir gece daha"), Color(1.0, 0.85, 0.6))
	Game.save_soon()
	_sefer("gece")


func _ates_sondur() -> void:
	for c in ates_dugum.get_children():
		c.queue_free()


## Gece baskını: yaban domuzları kampa dalar (kaçak ya da haydut değil: gürültüye ve yemek kokusuna gelirler)
func _baskin() -> void:
	Hud.banner(T("GECE YARISI"), T("Çalılıkta bir hırıltı var!"), Color(1, 0.6, 0.45))
	Sfx.play("growl", kok.global_position, 0.8, 0.9)
	var a0 := randf() * TAU
	var kalan := [2]
	for i in 2:
		var q: Vector3 = Missions.open_ground(kok.global_position + Vector3(cos(a0 + i * 0.8), 0, sin(a0 + i * 0.8)) * 17.0, 8.0)
		q.y = Game.terrain_height(q.x, q.z)
		var p := Prey.new()
		p.kind = "domuz"
		p.position = q
		p.on_dead = func(x):
			_av_oldu(x)
			kalan[0] -= 1
			if kalan[0] <= 0:
				Hud.msg(T("Ortalık sakinleşti. Çadıra dönüp sabaha kadar uyuyabilirsin."), Color(0.8, 1, 0.8), 5.0)
		get_tree().current_scene.add_child(p)
		p.charge_t = 0.0
		avlar.append(p)


# ------------------------------------------------------------------ çanta
func _canta_menu() -> void:
	var tx := T("Yabandaki becerilerin yaptıkça gelişir:")
	for k in AD:
		var s := sv(k)
		tx += "\n%s  %s" % ["●".repeat(s) + "○".repeat(5 - s), T(AD[k])]
	var inv: Dictionary = Game.profile["inventory"]
	tx += "\n\n" + T("Dal %d   Çiğ et %d   Çiğ balık %d   Izgara %d") % [odun(), int(inv.get("cig_et", 0)), int(inv.get("cig_balik", 0)), int(inv.get("izgara", 0))]
	var o := []
	if String(kayit().get("sefer", "")) == "":
		o.append({"label": T("Kampı topla"), "cb": func(): topla(true)})
	o.append({"label": T("Kapat"), "cb": func(): pass})
	Hud.dialog(T("Kamp çantası"), tx, o)


func topla(yazi: bool) -> void:
	_sok()
	Game.profile.erase("kamp")
	if yazi:
		Sfx.play("pickup", Game.player.global_position, 0.8, 0.8)
		Hud.msg(T("Kampı topladın, ateşin közünü toprakla örttün."), Color(0.85, 0.95, 0.7))


# ------------------------------------------------------------------ sefer görevi bağlantısı (Missions "points" + work "kamp")
## Sefer adımı başladı: kamp yoksa kurulur
func sefer_basla(c: Vector3, id: String) -> Vector3:
	if kayit().is_empty() or String(kayit().get("sefer", "")) != id:
		_sok()
		Game.profile.erase("kamp")
		var q: Vector3 = Missions.open_ground(c, 24.0)
		var pl = Game.player
		var d: Vector3 = q - pl.global_position
		kur(q, atan2(-d.x, -d.z), id)
	elif not is_instance_valid(kok):
		_insa()
	return _yer()


## Yapılan iş görevin beklediği işse sayaç ilerler
func _sefer(is_: String) -> void:
	var m := Missions.active()
	if m.is_empty():
		return
	var s: Dictionary = Missions._cur()
	if String(s.get("work", "")) == "kamp" and is_ in (s.get("is", []) as Array):
		Missions.work_done({"qkey": Missions._key()})


## Sıra oyuncunun: çadırı ateşten önce kurar, eti dal toplarken alırsa o iş sırası gelince sayılır (eskiden yapılmış işin adımı bir daha
## bitmiyordu, sefer kilitleniyordu: 2026-12-27 Suna bildirimi). Av / dal kalmadıysa yenisi gelir; çölde balık da olmadığı için şart.
func _sefer_denkle() -> void:
	var m := Missions.active()
	if m.is_empty() or W().busy_run or String(kayit().get("sefer", "")) != String(m.get("id", "")):
		return
	var s: Dictionary = Missions._cur()
	if String(s.get("work", "")) != "kamp":
		return
	var inv: Dictionary = Game.profile["inventory"]
	var cig := int(inv.get("cig_et", 0)) + int(inv.get("cig_balik", 0))
	var is_: Array = s.get("is", [])
	var kalan := int(s.get("n", 1)) - int(Missions.st.get("n", 0))
	if ("cadir" in is_ and int(kayit().get("cadir", 0)) > 0) or ("ates" in is_ and _yaniyor()) or ("pisir" in is_ and cig <= 0 and int(inv.get("izgara", 0)) > 0) \
			or ("dal" in is_ and (_yaniyor() or odun() >= maxi(ODUN, kalan))) or ("av" in is_ and cig >= kalan):
		for i in kalan:
			_sefer(String(is_[0]))
		return
	var var_ := func(ad: String) -> bool: return noktalar.any(func(x): return String(x["is"]) == ad)
	if ("av" in is_ or "pisir" in is_) and cig <= 0 and not var_.call("et") and not var_.call("balik") \
			and not avlar.any(func(a): return is_instance_valid(a) and not a.dead):
		_av_koy(_yer())
		Hud.msg(T("Kampın yakınından yeni hayvanlar geçti: taze izlere bak."), Color(0.85, 0.95, 0.75), 5.0)
	if ("dal" in is_ or "ates" in is_ or "pisir" in is_) and not _yaniyor() and odun() < ODUN and not var_.call("dal"):
		_dal_yenile()


func _process(dt: float) -> void:
	_t -= dt
	if _t > 0.0 or Game.player == null or Game.profile.is_empty():
		return
	_t = 1.0
	var k := kayit()
	if k.is_empty():
		if is_instance_valid(kok):
			_sok()
		return
	var uzak: float = _yer().distance_to(Game.player.global_position)
	if is_instance_valid(kok):
		if uzak > 420.0:
			_sok()   # uzaktayken sahnede durmaz; kayıt durur, dönünce aynı yerde kurulur
			return
		if float(k["ates"]) > 0.0 and not _yaniyor():
			k["ates"] = 0.0
			_ates_sondur()
			Hud.msg(T("Kamp ateşi söndü."), Color(0.8, 0.8, 0.8))
			_etiket()
		if String(k.get("sefer", "")) != "" and String(Missions.active().get("id", "")) != String(k["sefer"]):
			k["sefer"] = ""   # sefer bitti: kamp senin, istediğinde topla
		_sefer_denkle()
	elif uzak < 300.0:
		_insa()


## Sefer kuralı: iş bitmeden köye dönülmez. Önce uyarı, 25 sn içinde çıkmazsan görev yanar. Son adım (rapor) serbest.
static var _uyari := -1.0
static func _sefer_bak(dt: float) -> void:
	var m := Missions.active()
	if int(m.get("sefer", 0)) <= 0 or int(m.get("step", 0)) < 2 or int(m.get("step", 0)) >= (m.get("steps", []) as Array).size() - 1:
		_uyari = -1.0
		return
	var v: Dictionary = Game.village(String(m.get("village", Progress.home())))
	var ic: bool = Game.to_map(Game.player.global_position).distance_to(Vector2(float(v.get("x", 0)), float(v.get("y", 0)))) < float(v.get("r", 200)) * 0.95
	if not ic:
		_uyari = -1.0
		return
	if _uyari < 0.0:
		_uyari = 25.0
		Hud.msg(T("Sefer bitmeden köye döndün. 25 saniye içinde çıkmazsan görev başarısız sayılır."), Color(1, 0.65, 0.45), 6.0)
	_uyari -= dt
	if _uyari <= 0.0:
		_uyari = -1.0
		Missions.fail(T("Sefer bitmeden köye döndün."))


## Ana döngü (Kin saati çağırır): kayıtlı kamp varsa düğüm yaşar
static func nabiz(dt := 0.0) -> void:
	if Game.player != null and not Game.profile.is_empty():
		_sefer_bak(dt)
	if not kayit().is_empty() and not is_instance_valid(_i) and Game.player != null:
		I()
