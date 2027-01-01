extends RefCounted
## Yara izi + kıyafet yırtılması (2027-01-01 oyuncu önerisi yeaaa.png: "yere düşen yarasına uygun kalıcı iz alabilsin").
## İz: yenilgide, son ağır darbenin türüne göre (kesik / yanık / yıldırım / ezik). Oyuncu, takım ve dünyadaki kişiler aynı kuralla alır.
## Yırtık: dövüşte yenen darbe kıyafeti yırtar / yakar; yalnız görünüş. Kendi evinde uyuyunca ya da terzide onarılır.
## Kayıt bölgeyle tutulur ("yanak_r"); yeri modele göre hesaplanır, böylece beden ya da kıyafet değişse de aynı yerde durur.
const SINIR := 5          # bir bedende en çok iz
const YIRTIK_SINIR := 10
const SANS := 0.40        # yenilgide iz kalma olasılığı
const YUZ := ["yanak_r", "yanak_l", "goz_r", "goz_l", "burun", "alin", "cene"]
const BEDEN := ["ustkol_r", "ustkol_l", "onkol_r", "onkol_l", "omuz_r", "omuz_l", "sirt", "uyluk_r", "uyluk_l", "baldir_r", "baldir_l"]
const TEN_ACIK := ["ustkol_r", "ustkol_l", "onkol_r", "onkol_l", "baldir_r", "baldir_l"]   # kıyafet burada yırtılınca ten; gövdede ve uylukta koyu içlik
const UCRET := 1500


static func ayar(ad: String) -> bool:
	return bool(Game.settings.get(ad, true))


## Darbenin bıraktığı iz türü
static func tur(info: Dictionary) -> int:
	if info.has("yara_tur"):
		return int(info["yara_tur"])
	var el := String(info.get("element", ""))
	if el in ["katon", "amaterasu", "enton", "bakuton", "yoton", "shakuton"] or bool(info.get("amaterasu", false)):
		return 2
	if el in ["raiton", "ranton"]:
		return 3
	if info.get("melee", false):
		var atk = info.get("attacker")
		if is_instance_valid(atk) and atk is Node3D:
			var st := String(LazyFx.g("Gear").weapon_of(atk).get("style", "fist"))
			if atk is Player and not bool(Game.profile.get("weapon_drawn", false)):
				st = "fist"
			return 4 if st in ["fist", "staff"] else 1
		return 4
	return 1


static func _yeni(bolgeler: Array, k: int, var_olan: Array) -> Dictionary:
	var bos := bolgeler.filter(func(b): return not var_olan.any(func(x): return String(x["z"]) == String(b)))
	if bos.is_empty():
		return {}
	return {"z": bos.pick_random(), "k": k, "a": snappedf(randf_range(-0.6, 0.6), 0.01), "b": snappedf(randf(), 0.01), "s": randi() % 1000}


## Yenilen kişinin görünüş kaydına iz ekler; eklendiyse döner
static func iz_ekle(lk: Dictionary, info: Dictionary, sans := SANS) -> Dictionary:
	var l: Array = lk.get("yaralar", [])
	if l.size() >= SINIR or randf() > sans:
		return {}
	var y := _yeni(YUZ if randf() < 0.45 else BEDEN, tur(info), l)
	if not y.is_empty():
		l.append(y)
		lk["yaralar"] = l
	return y


## Kendini yenileyen bedenler (jinchūriki, Uzumaki, Senju hücresi) kolay iz tutmaz
static func _sans_oyuncu() -> float:
	var pr: Dictionary = Game.profile
	var k := SANS
	if String(pr.get("beast", "")) != "" or String(pr.get("clan", "")) == "uzumaki" or Eyes.has_senju_dna(pr):
		k *= 0.35
	return k


static func oyuncu_dustu() -> void:
	var info := {"yara_tur": int(Game.get_meta("son_yara", 1))}
	var y := iz_ekle(Game.profile, info, _sans_oyuncu())
	if y.is_empty() or not ayar("yara_izi"):
		return
	Hud.msg(LazyFx.g("Lang").t("Bu yenilgiden sana kalıcı bir yara izi kaldı. Hastanede sildirebilirsin."), Color(1.0, 0.75, 0.6), 7.0)


## Darbe geçti: kıyafet yırtılabilir (oyuncu ve dünyadaki herkes aynı kural)
static func vuruldu(kim: Node3D, info: Dictionary, dmg: float) -> void:
	var oyuncu: bool = kim == Game.player
	var mh := maxf(1.0, float(kim.max_hp))
	if oyuncu:
		Game.set_meta("son_yara", tur(info))   # yalnız tür: saldıran bu arada silinebilir
	_kanat(kim, info, dmg / mh)
	if not ayar("yirtilma") or dmg < mh * 0.05 or randf() > clampf(dmg / mh * 3.0, 0.12, 0.8):
		return
	var m = kim.get("model")
	if m == null or not is_instance_valid(m) or not m is CharacterModel:
		return
	if not oyuncu:
		var c := kim.get_viewport().get_camera_3d()
		if c == null or c.global_position.distance_to(kim.global_position) > 45.0:
			return
	var k := tur(info)
	var l: Array = yirtiklar(m, oyuncu)
	if k == 4 and randf() < 0.6 or l.size() >= YIRTIK_SINIR:
		return   # yumruk bezi seyrek yırtar
	var y := _yeni(BEDEN + ["karin_r", "karin_l"], 2 if k in [2, 3] else 1, l)
	if y.is_empty():
		return
	l.append(y)
	if oyuncu:
		var t: Dictionary = Game.profile.get("yirtik", {})
		t[_takim_adi(m)] = l
		Game.profile["yirtik"] = t
	else:
		m.look["yirtik"] = l
	uygula(m)


# ------------------------------------------------------------------ üstteki kan
## Darbe yiyenin yarası kıyafetine / tenine kan işler; yakından kesenin de üstüne sıçrar. Kurur (koyulaşır); suda ve yağmurda yıkanır,
## evde uyuyunca çıkar. Oyuncu ve herkes aynı. Ayarlar > Kan kapalıysa yok.
const KAN_SINIR := 8
const GOVDE := ["gogus_r", "gogus_l", "karin_r", "karin_l", "sirt", "omuz_r", "omuz_l", "ustkol_r", "ustkol_l", "onkol_r", "onkol_l", "uyluk_r", "uyluk_l"]
static func _kanat(kim: Node3D, info: Dictionary, pay: float) -> void:
	if not ayar("blood") or pay < 0.03 or info.get("no_blood", false) or kim.is_in_group("no_blood") or String(info.get("element", "")) in ["katon", "raiton"]:
		return
	var k := tur(info)
	if randf() < (0.35 if k == 4 else 0.75):
		kan_ekle(kim, GOVDE, 0, clampf(0.45 + pay * 2.0, 0.5, 0.95))
	var atk = info.get("attacker")
	if k == 1 and info.get("melee", false) and is_instance_valid(atk) and atk is Node3D and atk.global_position.distance_to(kim.global_position) < 3.0 and randf() < 0.4:
		kan_ekle(atk, ["onkol_r", "onkol_l", "ustkol_r", "gogus_r", "gogus_l", "karin_r", "yanak_r", "yanak_l"], 1, 0.9)


static func kanlar(m, oyuncu: bool) -> Array:
	return Game.profile.get("kan_leke", []) if oyuncu else m.look.get("kan_leke", [])


static func kan_ekle(kim: Node3D, bolge: Array, tip: int, g: float) -> void:
	var m = kim.get("model")
	if m == null or not is_instance_valid(m) or not m is CharacterModel:
		return
	var oyuncu: bool = kim == Game.player
	if not oyuncu:
		var c := kim.get_viewport().get_camera_3d()
		if c == null or c.global_position.distance_to(kim.global_position) > 30.0:
			return
	if Time.get_ticks_msec() - int(m.get_meta("kan_ms", -999)) < 250:
		return
	m.set_meta("kan_ms", Time.get_ticks_msec())
	var l: Array = kanlar(m, oyuncu)
	var z: String = bolge.pick_random()
	for e in l:
		if String(e["z"]) == z and int(e["k"]) == tip:   # aynı yere yine gelirse büyür ve tazelenir
			e["g"] = minf(0.97, float(e["g"]) + 0.2)
			e["r"] = minf(1.6, float(e.get("r", 1.0)) + 0.2)
			e["t"] = Aging.clock()
			uygula(m)
			return
	if l.size() >= KAN_SINIR:
		l.pop_front()
	l.append({"z": z, "k": tip, "a": snappedf(randf_range(-0.6, 0.6), 0.01), "b": snappedf(randf(), 0.01), "g": g, "r": randf_range(0.8, 1.15), "t": Aging.clock()})
	if oyuncu: Game.profile["kan_leke"] = l
	else: m.look["kan_leke"] = l
	FX.kan()   # yıkanma / kuruma sayacı orada
	uygula(m)


## Oyuncunun üstündeki kan: suda hızlı, yağmurda yavaş çıkar; durdukça kurur (KanFx saniyede bir çağırır)
static func kan_tik(pl: Node3D, sn: int) -> void:
	var l: Array = Game.profile.get("kan_leke", [])
	if l.is_empty() or pl == null or not is_instance_valid(pl.get("model")):
		return
	var cik := 0.0
	if pl.get("swimming") == true:
		cik = 0.16
	elif Interiors.inst.inside == "" and Game.world.env.weather == "yağmur" and Game.world.env.overcast > 0.4:
		cik = 0.012
	for i in range(l.size() - 1, -1, -1):
		l[i]["g"] = float(l[i]["g"]) - cik
		if float(l[i]["g"]) < 0.08:
			l.remove_at(i)
	if cik > 0.0 or sn % 20 == 0:
		uygula(pl.model)


static func _takim_adi(m) -> String:
	return str(m.look.get("set_id", ""))


static func yirtiklar(m, oyuncu: bool) -> Array:
	return (Game.profile.get("yirtik", {}) as Dictionary).get(_takim_adi(m), []) if oyuncu else m.look.get("yirtik", [])


static func oyuncunun(m) -> bool:
	return Game.player != null and is_instance_valid(Game.player) and (m.get_parent() == Game.player)


static func onar() -> void:
	if (Game.profile.get("yirtik", {}) as Dictionary).is_empty() and (Game.profile.get("kan_leke", []) as Array).is_empty():
		return
	Game.profile.erase("yirtik")
	Game.profile.erase("kan_leke")
	if Game.player and is_instance_valid(Game.player):
		uygula(Game.player.model)


## [yer, boy yönü, yüzey normali]
static func _yer(m, z: String, y: Dictionary) -> Array:
	var sg := -1.0 if z.ends_with("_r") else 1.0
	var b: float = float(y["b"])
	var a: float = float(y["a"])
	var ad := z.trim_suffix("_r").trim_suffix("_l")
	if z in YUZ:
		if m.face_skin_mat == null:
			return []
		var er = m.face_skin_mat.get_shader_parameter("eye_c_r")
		var el = m.face_skin_mat.get_shader_parameter("eye_c_l")
		if not er is Vector3 or not el is Vector3:
			return []
		var o: Vector3 = (er + el) * 0.5
		var u: float = absf(el.x - er.x) * 0.5
		var g: Array = {"yanak": [Vector3(sg * u * 1.25, -u * 0.85, 0), Vector3(1, a * 0.7, 0), Vector3(sg * 0.6, 0, 0.8), u * 0.55],
			"goz": [Vector3(sg * u, -u * 0.05, 0), Vector3(sg * 0.12 + a * 0.2, 1, 0), Vector3(0, 0, 1), u * 1.05],
			"burun": [Vector3(0, -u * 0.55, 0), Vector3(1, a * 0.2, 0), Vector3(0, 0, 1), u * 0.62],
			"alin": [Vector3(a * u, u * 1.25, 0), Vector3(1, 0.5 + a, 0), Vector3(0, 0, 1), u * 0.6],
			"cene": [Vector3(a * u * 0.5, -u * 2.0, 0), Vector3(1, a, 0), Vector3(0, 0, 1), u * 0.35]}[ad]
		var n: Vector3 = (g[2] as Vector3).normalized()
		var d: Vector3 = g[1]
		return [o + g[0], (d - n * d.dot(n)).normalized(), n, g[3]]
	var S := "Right" if sg < 0.0 else "Left"
	var p0: Vector3
	var p1: Vector3
	var n1 := Vector3(0, 0, 1)
	match ad:
		"ustkol":
			p0 = m._bp(S + "UpperArm"); p1 = m._bp(S + "LowerArm"); n1 = Vector3(0, 0.6, 0.8)
		"onkol":
			p0 = m._bp(S + "LowerArm"); p1 = m._bp(S + "Hand"); n1 = Vector3(0, 0.8, 0.6)
		"omuz":
			p0 = m._bp(S + "UpperArm"); p1 = p0 + Vector3(sg * 0.05, 0.02, 0); n1 = Vector3(0, 0.8, 0.6)
		"sirt":
			p0 = m._bp("UpperChest") + Vector3(-0.07, 0.02, 0); p1 = p0 + Vector3(0.14, -0.12, 0); n1 = Vector3(0, 0, -1)
		"gogus":
			p0 = m._bp("UpperChest") + Vector3(sg * 0.035, 0.03, 0); p1 = p0 + Vector3(sg * 0.05, -0.05, 0); n1 = Vector3(sg * 0.15, 0, 1)
		"karin":
			p0 = m._bp("Spine") + Vector3(sg * 0.09, 0.02, 0); p1 = p0 + Vector3(0, 0.08, 0); n1 = Vector3(sg * 0.6, 0, 0.8)
		"uyluk":
			p0 = m._bp(S + "UpperLeg"); p1 = m._bp(S + "LowerLeg"); n1 = Vector3(sg * 0.7, 0, 0.7); b = 0.45 + b * 0.4
		"baldir":
			p0 = m._bp(S + "LowerLeg"); p1 = m._bp(S + "Foot"); b = 0.1 + b * 0.5
	n1 = n1.normalized()
	var ek := (p1 - p0).normalized()
	var yan := n1.cross(ek).normalized()
	var d1 := (yan * cos(a) + ek * sin(a)).normalized()   # iz uzvu verev keser
	d1 = (d1 - n1 * d1.dot(n1)).normalized()
	return [p0.lerp(p1, clampf(b, 0.15, 0.85)) + n1 * 0.055, d1, n1, 0.045]


static func _yaz(mt: ShaderMaterial, on: String, L: Array) -> void:
	if L.is_empty() and mt.get_shader_parameter(on + "_n") == null:
		return
	var a := []
	var b := []
	var c := []
	for i in int({"yr": 6, "yt": 12, "kn": 8}[on]):
		var q: Array = L[i] if i < L.size() else [Vector4.ZERO, Vector4.ZERO, Vector4.ZERO]
		a.append(q[0]); b.append(q[1]); c.append(q[2])
	mt.set_shader_parameter(on + "_a", a)
	mt.set_shader_parameter(on + "_b", b)
	mt.set_shader_parameter(on + "_c", c)
	mt.set_shader_parameter(on + "_n", mini(L.size(), a.size()))


static func _v(q: Array, k: int, boy: float, en: float) -> Array:
	return [Vector4(q[0].x, q[0].y, q[0].z, boy), Vector4(q[1].x, q[1].y, q[1].z, k), Vector4(q[2].x, q[2].y, q[2].z, en)]


## Kişinin izlerini ve yırtıklarını modeline çizer (kurulumda, yeni iz / yırtıkta, ayar değişince)
static func uygula(m) -> void:
	if m == null or not is_instance_valid(m) or not m.look is Dictionary:
		return
	var oy := oyuncunun(m)
	var iz: Array = Game.profile.get("yaralar", []) if oy else m.look.get("yaralar", [])
	var yt: Array = yirtiklar(m, oy)
	if not ayar("yara_izi"): iz = []
	if not ayar("yirtilma"): yt = []
	var kn: Array = kanlar(m, oy) if ayar("blood") else []
	if iz.is_empty() and yt.is_empty() and kn.is_empty() and not m.has_meta("yarali"):
		return   # olağan yol: hiçbir malzemeye dokunulmaz
	m.set_meta("yarali", true)
	var yuz := []
	var ten := []
	for y in iz:
		var q := _yer(m, String(y["z"]), y)
		if q.is_empty(): continue
		var k: int = int(y["k"])
		var yz: bool = String(y["z"]) in YUZ
		var boy: float = float(q[3]) * (0.75 if k == 2 and yz else 1.0)
		(yuz if yz else ten).append(_v(q, k, boy, 0.0013 if yz else 0.0026))
	var bez := []
	for y in yt:
		var q := _yer(m, String(y["z"]), y)
		if q.is_empty(): continue
		var k: int = int(y["k"])
		bez.append(_v(q, k, 0.036 if k == 2 else 0.058, 0.0095 + (1.0 if String(y["z"]) in TEN_ACIK else 0.0)))
	var kan := []
	var kan_y := []
	for y in kn:
		var z := String(y["z"])
		var q := _yer(m, z, y)
		if q.is_empty(): continue
		var yz: bool = z in YUZ
		var sg := -1.0 if z.ends_with("_r") else 1.0
		var as_ := Vector3(sg, 0, 0) if z.begins_with("onkol") or z.begins_with("ustkol") else Vector3.DOWN   # dinlenme duruşunda kollar yana açık: aşağısı el yönü
		as_ = (as_ - (q[2] as Vector3) * as_.dot(q[2])).normalized()
		var kuru := clampf((Aging.clock() - float(y.get("t", 0.0))) / 240.0, 0.0, 0.95)
		var R: float = (float(q[3]) * 1.5 if yz else (0.050 if z.begins_with("gogus") or z.begins_with("karin") or z == "sirt" else 0.036)) * float(y.get("r", 1.0)) * (1.6 if int(y["k"]) == 1 and not yz else 1.0)
		(kan_y if yz else kan).append([Vector4(q[0].x, q[0].y, q[0].z, R), Vector4(as_.x, as_.y, as_.z, int(y["k"]) + kuru), Vector4(q[2].x, q[2].y, q[2].z, float(y["g"]))])
	if m.face_skin_mat:
		_yaz(m.face_skin_mat, "yr", yuz)
		_yaz(m.face_skin_mat, "kn", kan_y)
	for mt in m.materials:
		if mt is ShaderMaterial and mt != m.face_skin_mat and mt.has_meta("kiyafet") and mt.shader.resource_path.get_file() in ["toon.gdshader", "toon_palette.gdshader"]:
			_yaz(mt, "yr", ten)
			_yaz(mt, "kn", kan)
			var w = mt.get_meta("kiyafet")
			var mi = w.get_ref() if w is WeakRef else null
			if mi != null and is_instance_valid(mi) and mi.material_override is ShaderMaterial:
				var km := CharacterModel.kiyafet_ozel(mi, not ten.is_empty() or not bez.is_empty() or not kan.is_empty())
				if km != null:
					_yaz(km, "yr", ten)
					_yaz(km, "yt", bez)
					_yaz(km, "kn", kan)


## Ayar değişti: sahnedeki herkes yeniden çizilir
static func hepsi() -> void:
	for n in Game.get_tree().get_nodes_in_group("fighters"):
		if is_instance_valid(n) and n.get("model") is CharacterModel:
			uygula(n.model)


## Hastane: izleri sildirme
static func hastane(ol: Array) -> void:
	var l: Array = Game.profile.get("yaralar", [])
	if l.is_empty():
		return
	var L = LazyFx.g("Lang")
	ol.append({"label": L.t("Son yara izini sildir (%d Ryō)") % UCRET, "cb": func(): _sil(false)})
	if l.size() > 1:
		ol.append({"label": L.t("Bütün yara izlerini sildir (%d Ryō)") % (UCRET * l.size()), "cb": func(): _sil(true)})


static func _sil(hep: bool) -> void:
	var l: Array = Game.profile.get("yaralar", [])
	if l.is_empty():
		return
	var u := UCRET * (l.size() if hep else 1)
	var L = LazyFx.g("Lang")
	if int(Game.profile.get("ryo", 0)) < u:
		Hud.msg(L.t("Yeterli Ryō yok."), Color(1, 0.6, 0.5))
		return
	Progress.add_ryo(-u)
	if hep: l.clear()
	else: l.pop_back()
	Game.profile["yaralar"] = l
	uygula(Game.player.model)
	Hud.msg(L.t("Tıbbi ninja şifa chakrasıyla dokuyu yeniledi. İz kalmadı."), Color(0.7, 1.0, 0.75), 5.0)


## Bayılan / düşen kişi: izi dünyadaki kaydına yazılır, sonraki karşılaşmada da üstündedir
static func kisi_dustu(e: Node, info: Dictionary) -> void:
	var kayit: Dictionary = {}
	if e.has_meta("friend_id"):
		kayit = LazyFx.g("Friends").all().get(String(e.get_meta("friend_id")), {})
	if kayit.is_empty() and e.has_meta("world_person"):
		kayit = WorldPeople.all().get(String(e.get_meta("world_person")), {})
	if kayit.is_empty() and e.get("arch") is Dictionary and e.arch.has("world_person"):
		kayit = WorldPeople.all().get(String(e.arch["world_person"]), {})
	if kayit.is_empty() or not kayit.get("look") is Dictionary:
		return
	var y := iz_ekle(kayit["look"], info)
	if not y.is_empty() and e.get("model") is CharacterModel:
		e.model.look["yaralar"] = kayit["look"]["yaralar"]
		uygula(e.model)
