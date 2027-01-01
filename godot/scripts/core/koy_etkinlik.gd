extends ScenePoser
## Köy takvimi: her köyün kendi şenliği (akşam) ve kendi ninjaları arasında müsabakası (gündüz). On günlük döngü; gün köye göre değişir,
## oyuncuya göre değil: oyuncu gelmese de şenlik kurulur, müsabakanın birincisi belli olur ve kayda geçer.
##   Şenlik  : davul kulesi çevresinde dans (davula uyarak), nişan tezgâhı (kunai), yemek yarışı, köyün kendi yemekleri,
##             kazanılan jetonla ödül tezgâhı, gece havai fişek. Dans edenler köyün gerçek ninjaları (WorldDay "senlik").
##   Turnuva : köyün arenasında on altı kişi, dört tur (KoyTurnuva). Rakipler WorldPeople'daki gerçek kişiler, kendi güçleriyle.
## Yer: data/world/senlik_yer.json (köy başına ölçülmüş açık düz alan). Modeller: plan/blender/toren/senlik.py
const TAKVIM := {   # köy -> [döngünün kaçıncı günü, ad, söz, fişek renkleri]
	"konoha": [3, "Konoha Tōrō Matsuri", "Fenerler yakılınca bütün köy meydana iner.", ["ff7a3a", "ffd35a", "7ddc6a"]],
	"suna": [5, "Suna Kaze Matsuri", "Rüzgâr duruncaya kadar davul susmaz.", ["ffb03a", "ffe6a0", "e0603a"]],
	"kiri": [7, "Kiri Mizu Matsuri", "Sisin içinde yalnız fenerler görünür.", ["6ac8ff", "d8f4ff", "4a7cff"]],
	"kumo": [9, "Kumo Raiko Matsuri", "Davulcularımız gök gürültüsüyle yarışır.", ["ffe04a", "ffffff", "6ab4ff"]],
	"iwa": [1, "Iwa Ishi Matsuri", "Taş gibi durur, dağ gibi dans ederiz.", ["ff6a3a", "ffb878", "c8503a"]],
	"ame": [4, "Ame Kasa Matsuri", "Yağmur da davet edildi, her yıl gelir.", ["7a9cff", "c8d8ff", "b06aff"]],
	"kusa": [6, "Kusa Hotaru Matsuri", "Ateşböcekleri fenerlere imrenir bu gece.", ["b4f05a", "f0ffb0", "5ad08a"]],
	"taki": [8, "Taki Mizuoto Matsuri", "Şelale davula eşlik eder.", ["4ae0c8", "d0fff4", "4a9cff"]],
	"oto": [2, "Oto Neiro Matsuri", "Bu köyde kimse ritmi kaçırmaz.", ["b070ff", "ecd0ff", "ff6ab8"]],
	"yu": [0, "Yu Yukemuri Matsuri", "Önce dans, sonra kaplıca.", ["ff8aa0", "ffd8d0", "ffb85a"]],
	"shimo": [5, "Shimo Yukiakari Matsuri", "Kar ışığı yetmez, biz de ateş yakarız.", ["a0dcff", "ffffff", "6a8cff"]],
	"tani": [7, "Tani Yamabiko Matsuri", "Bir kere vurursun, vadi üç kere cevap verir.", ["6ae08c", "e8ffc0", "ffc05a"]],
	"nami": [1, "Nami Tairyō Matsuri", "Ağlar doldu, sofra açık.", ["5ab8ff", "ffe8b0", "ff7a5a"]],
	"tetsu": [9, "Tetsu Hagane Matsuri", "Kılıçlar kında, eller davulda.", ["ff5a4a", "ffffff", "ffc84a"]]}
const DONGU := 10
const KUR := 0.30; const AC := 0.665; const FISEK := 0.865; const KAPA := 0.985      # şenlik saatleri (gün oranı)
const MAC_AC := 0.34; const MAC_KAPA := 0.645
const R_DANS := 4.9; const R_DIREK := 8.6; const R_TEZGAH := 10.6
const R_SAHA := 33.0   # köy arenasının sahası (duvar en dar arenada ~35 m)
const BPM := 94.0
const DAVUL := "D.DDK.DK"   # yarım vuruşlar: D deri, K kasnak
const KOREO := ["right", "left", "right", "left", "right", "left", "forward", "back"]
const ODUL := [["yuz_014", 8], ["yuz_015", 8], ["yuz_012", 12], ["sirt_046", 16]]
const LEVHA := ["tanuki", "halka", "girdap"]
const HEDEF_GD := preload("res://scripts/actors/senlik_hedef.gd")
const FISEK_GD := preload("res://scripts/world/havai_fisek.gd")
const TRIBUN := preload("res://scripts/world/tribun.gd")
const IZ := preload("res://scripts/world/yer_izi.gd")
const MAC_KOY := ["konoha", "suna", "kiri", "kumo", "iwa", "ame", "kusa", "taki", "oto"]   # kendi ninjası olan köyler

static var _i: Node
static var _yerler := {}
static var _olcu := {}
var vid := ""               # kurulu alanın köyü
var tur := ""               # "senlik" / "musabaka"
var c := Vector3.ZERO
var yaw := 0.0
var kok: Node3D
var dansci: Array = []      # halkadaki kişiler (oyuncu dahil)
var kisiler: Array = []
var davulcu: Node3D
var noktalar: Array = []    # Interact kayıtları
var izleyen: Node3D
var vurus := 0.0
var koreo: Array = KOREO.duplicate()
var mesgul := false
var _t := 0.0
var _yarim := -1
var _fisek_t := 0.0
var _fisek_n := 0
var _y := {}
var _hazir := false
var hakem: Node3D
var arenada: Array = []     # turnuvadakiler: o sırada sokakta görünmezler
var _kare := 0


static func I() -> Node:
	if not is_instance_valid(_i):
		_i = load("res://scripts/core/koy_etkinlik.gd").new()
		_i.name = "KoyEtkinlik"
		Game.player.get_tree().current_scene.add_child(_i)
	return _i


static func nabiz() -> void:
	if Game.player != null and Game.world != null and not Game.profile.is_empty():
		I()


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func kayit() -> Dictionary:
	if not Game.profile.has("etkinlik"):
		Game.profile["etkinlik"] = {"gun": 1, "tod": 0.0, "jeton": 0, "sampiyon": {}, "duyuru": {}, "oynadi": {}, "bitti": 0}
	return Game.profile["etkinlik"]


## Köyde bugün ne var: "senlik" / "musabaka" / ""
static func olay(v: String, gun := -1) -> String:
	if not TAKVIM.has(v) or LazyFx.g("VillageFall").down(v) or LazyFx.g("VillageFall").siege(v):
		return ""
	var g := int(kayit()["gun"]) if gun < 0 else gun
	var f := posmod(g - int(TAKVIM[v][0]), DONGU)
	return "senlik" if f == 0 else ("musabaka" if f == 5 and v in MAC_KOY else "")


static func saat() -> float:
	return float(Game.world.env.time_of_day) if Game.world and Game.world.get("env") else 0.5


## Bu kişi bu akşam şenliğe gider mi (WorldDay.act_of sorar)
static func senlikte(p: Dictionary) -> bool:
	if Game.profile.is_empty() or not TAKVIM.has(String(p["village"])):
		return false
	if is_instance_valid(_i) and String(p["id"]) in _i.arenada:
		return true
	var s := saat()
	if s < AC - 0.02 or s > KAPA or olay(String(p["village"])) != "senlik":
		return false
	return absi(hash("%s|senlik%d" % [String(p["id"]), int(kayit()["gun"])])) % 100 < (30 if bool(p.get("grief", false)) else 65)


## Köydeki sıradaki olay: [kaç gün sonra, tür]
static func siradaki(v: String) -> Array:
	for k in DONGU:
		var o := olay(v, int(kayit()["gun"]) + k)
		if o != "":
			return [k, o]
	return []


static func yer(v: String) -> Array:
	if _yerler.is_empty():
		_yerler = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/senlik_yer.json"))
		_olcu = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/senlik.json"))
	return _yerler.get(v, [])


## Müsabaka köyün kendi arenasında (2026-12-25 kullanıcı: "turnuvalar köyün arenasında yapılıyor dimi?")
static func mac_yeri(v: String) -> Vector3:
	var p: Vector3 = ChuninExam.stadium_pos(v)
	p.y = Game.ground_height(p.x, p.z)
	return p


## Aynı arenada chūnin finali varken köy müsabakası yapılmaz
static func _arena_dolu(v: String) -> bool:
	return int(ChuninExam.stage) != 0 and String(ChuninExam.host) == v


static func koyum() -> String:
	if Interiors.inst != null and Interiors.inst.inside != "":
		return ""
	for v in TAKVIM:
		var q: Dictionary = Game.village(v)
		if not q.is_empty() and Game.to_map(Game.player.global_position).distance_to(Vector2(float(q["x"]), float(q["y"]))) < float(q.get("r", 200)) * 1.35:
			return v
	return ""


# ------------------------------------------------------------------ takvim
func _process(dt: float) -> void:
	if Game.player == null or not is_instance_valid(Game.player) or Game.world == null or Game.profile.is_empty():
		return
	if tur != "" and not Game.paused:
		_canli(dt)
	_t -= dt
	if _t > 0.0 or Game.paused:
		return
	_t = 0.7
	var k := kayit()
	var s := saat()
	if s < float(k["tod"]) - 0.25:
		_gun_bitti(int(k["gun"]))
		k["gun"] = int(k["gun"]) + 1
	k["tod"] = s
	var v := koyum()
	_duyur(v)
	if tur == "senlik":
		IZ.ekle(c, 12.6, IZ.BICIK, 7200.0)   # alanın otu biçilidir
	var o := olay(v) if v != "" else ""
	var acik: bool = (o == "senlik" and s > KUR and s < KAPA + 0.01) or (o == "musabaka" and s > 0.27 and (s < MAC_KAPA or mesgul) and not _arena_dolu(v))
	if tur != "" and not mesgul and (v != vid or o != tur or not acik):
		_kapat_noktalar()
		if v != vid or Game.player.global_position.distance_to(c) > (55.0 if tur == "senlik" else 120.0):
			_sok()
		elif not kisiler.is_empty():
			_dagit()
	elif tur == "" and acik and yer(v).size() >= 4:
		var y: Array = yer(v)
		if o == "musabaka":
			if Game.player.global_position.distance_to(mac_yeri(v)) < 230.0:
				_kur(v, o)
		else:
			var uz: float = Game.player.global_position.distance_to(Vector3(y[0], y[1], y[2]))
			if uz < 190.0 and uz > 24.0:
				_kur(v, o)
	elif not _hazir:
		return
	elif tur == "senlik" and kisiler.is_empty() and s > AC and s < KAPA - 0.01 and Game.player.global_position.distance_to(c) < 150.0:
		_halk()
	elif tur == "musabaka" and kisiler.is_empty() and s > MAC_AC and s < MAC_KAPA and Game.player.global_position.distance_to(c) < 200.0:
		_mac_halk()


func _duyur(v: String) -> void:
	if Hud.dialog_open() or Missions.quiet() or saat() < 0.26:
		return
	var ev := Progress.home()
	for w in ([ev] if v == ev or v == "" else [v, ev]):
		if Orgs.is_rogue() and w == ev:
			continue
		var g := int(kayit()["gun"])
		if int(kayit()["duyuru"].get(w, 0)) == g:
			continue
		var o := olay(w)
		var y := olay(w, g + 1)
		if o == "" and y == "":
			continue
		kayit()["duyuru"][w] = g
		var vn: String = WorldPeople.vname(w)
		if o == "senlik" and saat() < KAPA - 0.05:
			Hud.msg(T("Bu akşam %s meydanında şenlik var: %s.") % [vn, TAKVIM[w][1]], Color(1.0, 0.82, 0.5), 7.0)
		elif o == "musabaka" and saat() < MAC_KAPA - 0.05:
			Hud.msg(T("Bugün %s arenasında turnuva var. Hakem öğleden sonraya kadar ad yazıyor.") % vn, Color(1.0, 0.82, 0.5), 7.0)
		elif y == "senlik" and w == ev:
			Hud.msg(T("Yarın akşam %s: köy hazırlığa başladı.") % TAKVIM[w][1], Color(0.95, 0.88, 0.7), 6.0)
		elif y == "musabaka" and w == ev:
			Hud.msg(T("Yarın %s arenasında turnuva var.") % vn, Color(0.95, 0.88, 0.7), 6.0)


## Gün döndü: oyuncunun katılmadığı müsabakaların birincisi kişilerin kendi gücünden çıkar
func _gun_bitti(g: int) -> void:
	for v in TAKVIM:
		if olay(v, g) != "musabaka" or String(kayit()["oynadi"].get(v, "")) == str(g):
			continue
		var L := _katilan(v, -1, "")
		if L.size() < 2:
			continue
		while L.size() > 1:
			var w := []
			for i in range(0, L.size() - 1, 2):
				w.append(_kazanan(L[i], L[i + 1]))
			if L.size() % 2 == 1:
				w.append(L[-1])
			L = w
		_birinci(v, L[0])
		LazyFx.g("KoyTurnuva").zafer_yaz(v, String(L[0]["id"]))
		if v == Progress.home() and not Orgs.is_rogue():
			LazyFx.g("WorldNews").headline(T("Köy turnuvasını %s kazandı.") % String(L[0]["name"]), Color(1.0, 0.85, 0.55))


static func _kazanan(a: Dictionary, b: Dictionary) -> Dictionary:
	var f := (float(b["level"]) - float(a["level"])) / 14.0
	return a if randf() < 1.0 / (1.0 + pow(10.0, f)) else b


static func _birinci(v: String, p: Dictionary) -> void:
	kayit()["sampiyon"][v] = {"ad": String(p["name"]), "gun": int(kayit()["gun"])}
	var WP = WorldPeople
	p["level"] = mini(int(WP.RANK_LV[int(p["rank"])][1]) + 25, int(p["level"]) + 2)
	p["loyalty"] = mini(100, int(p.get("loyalty", 60)) + 6)
	WP.log_event(p, "Köy müsabakasında birinci oldu")


# ------------------------------------------------------------------ alan
static func _mesh_sahne(v: String, ad: String) -> PackedScene:
	return load("res://assets/world_bl/senlik/%s/sn_%s.glb" % [v, ad])


func _koy(sahne: PackedScene, xf: Transform3D, uzak := 70.0) -> Node3D:
	var n: Node3D = sahne.instantiate()
	kok.add_child(n)
	n.global_transform = xf
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		if String(mi.name).begins_with("yakin"):
			mi.visibility_range_end = uzak
			mi.visibility_range_end_margin = 4.0
		elif String(mi.name).begins_with("uzak"):
			mi.visibility_range_begin = uzak
			mi.visibility_range_end = 420.0
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n


## Alan merkezine göre a açısı, r uzaklığı (zeminde); bak: merkeze dönük çerçeve
func _nk(a: float, r: float) -> Vector3:
	var p := c + Vector3(sin(yaw + a), 0, cos(yaw + a)) * r
	p.y = Game.ground_height(p.x, p.z)
	return p


func _xf(p: Vector3, yon: Vector3) -> Transform3D:
	var z := Vector3(yon.x, 0, yon.z).normalized()
	return Transform3D(Basis(Vector3.UP.cross(z).normalized(), Vector3.UP, z), p)


func _isikla(liste: Array, ad: String, xf: Transform3D) -> void:
	for f in _olcu.get(vid, {}).get(ad, {}).get("isik", []):
		liste.append([xf * Vector3(f[0], f[1], f[2]), 0, xf.origin, 1.0, null, 0])


func _kur(v: String, o: String) -> void:
	var y: Array = yer(v)
	vid = v
	tur = o
	_hazir = false
	c = Vector3(y[0], y[1], y[2])
	yaw = float(y[3])
	if o == "musabaka":
		c = mac_yeri(v)
		var q: Dictionary = Game.village(v)
		var orta := Game.from_map(Vector2(float(q["x"]), float(q["y"])))
		yaw = atan2(orta.x - c.x, orta.z - c.z)   # hakem köyün içine bakar
	c.y = Game.ground_height(c.x, c.z)
	kok = Node3D.new()
	kok.name = "Etkinlik"
	kok.top_level = true
	get_tree().current_scene.add_child(kok)
	kok.global_position = c
	var isik: Array = []
	if o == "senlik":
		var fy := _xf(c, _nk(0.0, 5.0) - c)
		_koy(_mesh_sahne(v, "yagura"), fy, 90.0)
		_isikla(isik, "yagura", fy)
		await get_tree().process_frame
		for i in 8:
			var a := TAU * (i + 0.5) / 8.0
			var d := _nk(a, R_DIREK)
			var dis := Vector3(d.x - c.x, 0, d.z - c.z).normalized()
			_koy(_mesh_sahne(v, "direk"), _xf(d, -dis))
			# tel +x boyunca uzanır; direk ucu eğimli zeminde alçak / yüksek kalırsa tel ona göre yatar
			var b := Basis(dis, Vector3.UP, dis.cross(Vector3.UP))
			var egim := atan2(d.y - c.y, R_DIREK - 1.9)
			var ft := Transform3D(Basis(dis.cross(Vector3.UP), egim) * b, c + Vector3.UP * (0.0 - sin(egim) * 1.9))
			_koy(_mesh_sahne(v, "tel"), ft, 80.0)
			_isikla(isik, "tel", ft)
			if i % 2 == 1:
				await get_tree().process_frame
		var tz := _tezgahlar(v)
		var sira := {1: "nisan", 2: tz[0], 3: "yemek_masa", 5: tz[1 % tz.size()], 6: tz[2 % tz.size()]}
		for i in sira:
			var a2 := TAU * int(i) / 8.0
			var p := _nk(a2, R_TEZGAH)
			var f2 := _xf(p, c - p)
			var ad: String = sira[i]
			if ad.begins_with("sk_"):
				_koy(load("res://assets/world_bl/sokak/%s/%s.glb" % [v, ad]), f2)
			else:
				_koy(_mesh_sahne(v, ad), f2)
				_isikla(isik, ad, f2)
				if ad == "yemek_masa":   # sofranın üstüne iki yandaki fenerlerin ışığı düşer
					for s in [-1.0, 1.0]:
						isik.append([f2 * Vector3(s * 1.5, 2.7, 0.9), 0, f2.origin, 1.0, null, 0])
			_y[int(i)] = f2
			await get_tree().process_frame
	else:
		for i in 8:   # köyün sancakları sahanın kenarında
			var p4 := _nk(TAU * (i + 0.5) / 8.0, R_SAHA - 1.0)
			_koy(_mesh_sahne(v, "sancak"), _xf(p4, c - p4), 160.0)
	Lights.kaydet("etkinlik", isik)
	_hazir = true


## Köyün kendi sokak tezgâhları (modeller sokak takımından)
static func _tezgahlar(v: String) -> Array:
	var o := []
	for f in ResourceLoader.list_directory("res://assets/world_bl/sokak/%s/" % v):
		var n := String(f).trim_suffix(".import").trim_suffix(".remap")
		if n.ends_with(".glb") and (n.contains("_tz_") or n in ["sk_ame_am_corba.glb", "sk_ame_am_semsiye.glb", "sk_ame_am_hurda.glb"]) and not o.has(n.trim_suffix(".glb")):
			o.append(n.trim_suffix(".glb"))
	o.sort()
	return o


func _sok() -> void:
	_dagit()
	if is_instance_valid(kok):
		kok.queue_free()
	kok = null
	Lights.sil("etkinlik")
	IZ.sil(c, IZ.BICIK)
	tur = ""
	vid = ""
	_y.clear()


func _dagit() -> void:
	_kapat_noktalar()
	for n in kisiler:
		if is_instance_valid(n):
			st.erase(n)
			n.queue_free()
	kisiler.clear()
	dansci.clear()
	davulcu = null
	if is_instance_valid(izleyen):
		izleyen.queue_free()
	izleyen = null
	if Combat.kalabalik != null:
		Combat.kalabalik.sahne_kapa()


func _kapat_noktalar() -> void:
	for it in noktalar:
		Interact.items.erase(it)
	noktalar.clear()


func _nokta(p: Vector3, r: float, is_: String, yazi: String, kind := "etkinlik", ek := {}) -> void:
	var it := {"pos": p, "radius": r, "kind": kind, "label": T(yazi), "is": is_}
	it.merge(ek)
	noktalar.append(it)
	Interact.add(it)


# ------------------------------------------------------------------ kişiler
func _kisi(p: Dictionary, at: Vector3, bak: Vector3, rol := "nurse") -> Villager:
	var v := Villager.new()
	v.role = rol
	v.set_meta("gecici", true)
	if not p.is_empty():
		var d: Dictionary = WorldDay.dress(p, "senlik")
		for k in d:
			v.set(k, d[k])
	get_tree().current_scene.add_child(v)
	v.global_position = at
	v.home = at
	v.goal = at
	v.stay = true
	v.fixed_face = true
	var y := bak - at
	v.stand_face = atan2(-y.x, -y.z)
	v.facing = v.stand_face
	v.set_physics_process(false)
	if v.model:
		v.model.rotation.y = v.facing
	if not p.is_empty():
		WorldDay.on_stage(p, v, "senlik")
	kisiler.append(v)
	return v


func _halk() -> void:
	var WD = WorldDay
	var n := 8 if Game.quality4() >= 2 else 6
	for i in n:
		var a := TAU * i / n
		var p := _nk(a, R_DANS)
		var kim: Dictionary = WD.cast(vid, "senlik", null, "senlik%d" % i) if i % 3 != 2 else {}
		var k := _kisi(kim, p, p + Vector3(cos(yaw + a), 0, -sin(yaw + a)), "nurse" if not kim.is_empty() else ["walker", "shopper"][i % 2])
		k.set_meta("aci", a)
		dansci.append(k)
		_pose(k, "odori")
	var ust := c + (_nk(0.0, 1.0) - c).normalized() * -0.82
	ust.y = c.y + 2.35
	davulcu = _kisi({}, ust, ust + (_nk(0.0, 5.0) - c), "worker")
	_pose(davulcu, "davul", {"anim": "idle"})
	var sat: Array = []   # tezgâhtarlar (ucuz kalabalıktan)
	for i in [1, 2, 5, 6]:
		var f: Transform3D = _y.get(i, Transform3D())
		if f != Transform3D():
			var q: Vector3 = f * (Vector3(1.3, 0, -0.95) if i == 1 else Vector3(0.3, 0, -0.35))
			q.y = Game.ground_height(q.x, q.z)
			sat.append([q, f.basis.z])
	var yk: Array = []   # çevrede izleyenler (ucuz kalabalık): tezgâh önleri açık kalır
	for i in 46:
		var a := TAU * i / 46.0 + randf_range(-0.05, 0.05)
		var dl := absf(wrapf(a - TAU * roundf(a / TAU * 8.0) / 8.0, -PI, PI))
		var dilim := int(roundf(a / TAU * 8.0)) % 8
		if dilim in [0, 1, 2, 3, 5, 6] and dl < (0.34 if dilim == 1 else 0.21):
			continue
		var q := _nk(a, randf_range(6.9, 8.0))
		yk.append([q, Vector3(c.x - q.x, 0, c.z - q.z).normalized()])
	izleyen = TRIBUN.ayakta(kok, c, vid, yk)
	TRIBUN.ayakta(izleyen, c, vid, sat, ["sat"])
	_nokta(_nk(0.0, 6.4), 2.6, "dans", "[F] Dansa katıl")
	_nokta((_y[1] as Transform3D) * Vector3(0, 0, 3.0), 2.6, "nisan", "[F] Nişan tezgâhı (30 Ryō)")
	_nokta((_y[3] as Transform3D) * Vector3(0, 0, -1.6), 2.4, "yemek", "[F] Yemek yarışı (40 Ryō)")
	_nokta((_y[6] as Transform3D) * Vector3(0, 0, 2.6), 2.4, "odul", "[F] Ödül tezgâhı")
	var SF = load("res://scripts/core/street_food.gd")
	for i in [2, 5]:
		var yem: String = SF.food_at(vid, i)
		if yem != "craft":
			var inf: Array = SF.info(yem)
			_nokta((_y[i] as Transform3D) * Vector3(0, 0, 2.6), 2.4, "", "[F] %s (%d Ryō)" % [inf[0], int(inf[2])], "street_food", {"food": yem, "vid": vid, "c": (_y[i] as Transform3D).origin})
	if Combat.kalabalik != null:
		Combat.kalabalik.sahne_ac(c, 11.5, 3600.0)
	Hud.banner(TAKVIM[vid][1], T(TAKVIM[vid][2]), Color(1.0, 0.8, 0.45))


## Her kare: davul, halka, fişek
func _canli(dt: float) -> void:
	if tur != "senlik" or kisiler.is_empty():
		if not st.is_empty():
			_apply_poses(dt)
		return
	_kare += 1
	vurus += dt * BPM / 60.0
	var pl: Vector3 = Game.player.global_position
	var uz := pl.distance_to(c)
	var y := int(vurus * 2.0)
	if y != _yarim:
		_yarim = y
		var h := DAVUL[y % DAVUL.length()]
		if h != "." and uz < 95.0:
			Sfx.play("taiko_don" if h == "D" else "taiko_ka", c + Vector3.UP * 3.4, randf_range(0.97, 1.03), 0.95 if y % 8 == 0 else 0.75)
	# halka: açılar eşit aralığa yumuşakça oturur (biri katılınca / ayrılınca yer açılır), hepsi birlikte yavaşça döner
	dansci = dansci.filter(func(n): return is_instance_valid(n))
	var N := dansci.size()
	for i in N:
		var n: Node3D = dansci[i]
		var ilk: Node3D = dansci[0]
		var a0: float = float(ilk.get_meta("aci"))
		var a: float = float(n.get_meta("aci")) + dt * 0.085
		if i > 0:
			a += wrapf(a0 + TAU * i / N - a, -PI, PI) * minf(1.0, dt * 0.8)
		n.set_meta("aci", a)
		var q := c + Vector3(sin(yaw + a), 0, cos(yaw + a)) * R_DANS
		if (_kare + i) % 6 == 0 or not n.has_meta("zem"):
			n.set_meta("zem", zemin_y(Vector3(q.x, n.global_position.y, q.z), 0.8))
		q.y = lerpf(n.global_position.y, float(n.get_meta("zem")), minf(1.0, dt * 9.0))
		n.global_position = q
		_face(n, atan2(-cos(yaw + a), sin(yaw + a)))
		if n == Game.player:
			n.velocity = Vector3.ZERO
	if uz < 130.0:
		_apply_poses(dt)
	var s := saat()
	if s > FISEK and s < FISEK + 0.06 and uz < 260.0 and int(kayit().get("arma_gun", 0)) != int(kayit()["gun"]):   # köy işareti gösteriyi bitirir
		_fisek_t -= dt
		if _fisek_t <= 0.0:
			_atis()
	elif s < FISEK:
		_fisek_n = 0


func _atis() -> void:
	_fisek_n += 1
	var rn: Array = (TAKVIM[vid][3] as Array).map(func(h): return Color(h))
	rn.shuffle()
	var turler := ["kure", "halka", "sogut", "citir", "kure"]
	var dis := (_nk(PI, 1.0) - c).normalized()   # kulenin arkasından
	var son: bool = saat() > FISEK + 0.05
	var nerden := c + dis * randf_range(26.0, 44.0) + dis.cross(Vector3.UP) * randf_range(-26.0, 26.0)
	nerden.y = Game.ground_height(nerden.x, nerden.z) + 4.0
	if son:
		kayit()["arma_gun"] = kayit()["gun"]
		nerden = c + dis * 40.0
		nerden.y = c.y + 4.0
		FISEK_GD.at(get_tree().current_scene, nerden, 62.0, "arma", rn[0], rn[1], vid)
		_fisek_t = 4.0
		return
	FISEK_GD.at(get_tree().current_scene, nerden, randf_range(46.0, 66.0), turler[randi() % turler.size()], rn[0], rn[1])
	_fisek_t = [2.6, 1.7, 0.5, 2.9][_fisek_n % 4]


# ------------------------------------------------------------------ pozlar
## Sağ el, sol el (sağa, yukarı, öne; göğse göre, erişkin boyu) + gövde (öne eğim, dönüş, baş)
const ADIM := {
	"right": [Vector3(0.30, 0.44, 0.26), Vector3(-0.30, -0.10, 0.30), 2.0, -16.0, -8.0],
	"left": [Vector3(0.30, -0.10, 0.30), Vector3(-0.30, 0.44, 0.26), 2.0, 16.0, -8.0],
	"forward": [Vector3(0.17, 0.02, 0.55), Vector3(-0.17, 0.02, 0.55), 12.0, 0.0, 2.0],
	"back": [Vector3(0.035, 0.12, 0.36), Vector3(-0.035, 0.12, 0.36), 0.0, 0.0, -4.0]}


func _make(n: Node3D, s: Dictionary) -> Dictionary:
	var k := String(s["k"])
	var fd := _fd(n)
	var sag := fd.cross(Vector3.UP).normalized()
	var sc: float = n.model.age_scale
	if k == "odori":
		var gok: bool = n != Game.player and saat() > FISEK and saat() < FISEK + 0.06
		_oyna(n, "walk", 0.3, 0.32)
		var no := int(floorf(vurus))
		var u := smoothstep(0.0, 0.55, fposmod(vurus, 1.0))
		var once: Array = ADIM[String(s.get("once", koreo[posmod(no - 1, koreo.size())]))]
		var sonra: Array = ADIM[String(s.get("simdi", koreo[posmod(no, koreo.size())]))]
		var guc := float(s.get("guc", 1.0))
		var o: Vector3 = _bone(n, "Chest")
		var yay := sin(u * PI) * 0.07   # eller düz çizgide değil yay çizerek geçer
		var rh: Vector3 = (once[0] as Vector3).lerp(sonra[0], u) + Vector3(yay, -yay * 1.4, yay)
		var lh: Vector3 = (once[1] as Vector3).lerp(sonra[1], u) + Vector3(-yay, -yay * 1.4, yay)
		if guc < 1.0:
			rh = Vector3(0.22, -0.32, 0.16).lerp(rh, guc)
			lh = Vector3(-0.22, -0.32, 0.16).lerp(lh, guc)
		var f := func(v: Vector3) -> Vector3: return o + (sag * v.x + Vector3.UP * v.y + fd * v.z) * sc
		var arms := _ik(n, "Right", f.call(rh))
		arms.append_array(_ik(n, "Left", f.call(lh)))
		var yalp := absf(sin(vurus * PI)) * 0.028 * sc
		if n != Game.player:
			n.model.position.y = yalp - 0.02
		return {"arms": arms, "fL": OPEN, "fR": OPEN, "spine": lerpf(once[2], sonra[2], u) * guc, "twist": lerpf(once[3], sonra[3], u) * guc,
			"neck": -24.0 if gok else lerpf(once[4], sonra[4], u)}
	if k == "davul":
		# iki tokmak: vurucu kol yarım vuruştan önce kalkar, vuruşta deriye iner
		var h := vurus * 2.0
		var arms2 := []
		var orta := Vector3(c.x, c.y + 3.32, c.z) + fd * -0.13
		for sd in [["Right", 1.0, 0], ["Left", -1.0, 1]]:
			var en := 9.0   # bu kolun en yakın vuruşuna uzaklık (yarım vuruş)
			for j in range(-2, 4):
				var hh := int(floorf(h)) + j
				if DAVUL[posmod(hh, DAVUL.length())] != "." and posmod(hh, 2) == int(sd[2]):
					var fark := hh - h
					if absf(fark) < absf(en):
						en = fark
			var kalk := clampf(1.0 - absf(absf(en) - 0.55) / 0.6, 0.0, 1.0) if absf(en) < 1.15 else 0.35
			if absf(en) < 0.12:
				kalk = 0.0
			var uc: Vector3 = orta + sag * float(sd[1]) * 0.16 + Vector3.UP * (kalk * 0.95) - fd * (0.04 + kalk * 0.34)
			var el: Vector3 = uc - fd * (0.34 - kalk * 0.1) + sag * float(sd[1]) * 0.1 - Vector3.UP * (0.08 + kalk * 0.12)
			arms2.append_array(_ik(n, String(sd[0]), el))
			var tk := _tokmak(n, s, String(sd[0]))
			var eh := _hand(n, String(sd[0]))
			var yn := (uc - eh).normalized()
			if absf(yn.dot(Vector3.UP)) < 0.98:
				tk.global_transform = Transform3D(Basis.looking_at(yn, Vector3.UP), eh)
		return {"arms": arms2, "fL": GRIP, "fR": GRIP, "spine": 4.0 + 5.0 * (1.0 - fposmod(vurus, 1.0)), "neck": 4.0, "twist": sin(vurus * PI) * 7.0}
	return super._make(n, s)


## Davul tokmağı (model +Y Blender = -Z Godot boyunca uzanır)
func _tokmak(k: Node3D, s: Dictionary, ad: String) -> Node3D:
	if not s.has("props"):
		s["props"] = {}
	if not s["props"].has(ad) or not is_instance_valid(s["props"][ad]):
		var n: Node3D = _mesh_sahne(vid, "tokmak").instantiate()
		for mi in n.find_children("uzak*", "MeshInstance3D", true, false):
			mi.free()
		_uc(k, ad + "Hand").add_child(n)   # ele bağlı: hızlı vuruşta elden kopmaz
		s["props"][ad] = n
	return s["props"][ad]


# ------------------------------------------------------------------ seçenekler
func isle(it: Dictionary) -> void:
	if mesgul:
		return
	if Missions.quiet():
		Hud.msg(T("Önce elindeki işi bitir."), Color(1, 0.8, 0.6))
		return
	var j := int(kayit()["jeton"])
	match String(it["is"]):
		"dans":
			_dans()
		"nisan":
			if _ode(30):
				_nisan()
		"yemek":
			if _ode(40):
				_yemek()
		"odul":
			var op := []
			var G = LazyFx.g("Gear")
			for o in ODUL:
				var pr: Dictionary = G.item(o[0])
				var var_mi: bool = (Game.profile["gear"] as Array).any(func(g): return String(g.get("id", "")) == String(o[0]))
				if pr.is_empty() or var_mi:
					continue
				var id := String(o[0])
				var bedel := int(o[1])
				op.append({"label": T("%s (%d jeton)") % [T(String(pr["name"])), bedel], "cb": func(): _al(id, bedel)})
			op.append({"label": T("5 jetonu 150 Ryō'ya çevir"), "cb": func(): _cevir()})
			op.append({"label": T("Vazgeç"), "cb": func(): pass})
			Hud.dialog(T("Ödül tezgâhı"), T("Şenlik jetonun: %d. Gelecek şenlikte de geçer.") % j, op)
		"kayit":
			_mac_kayit()


func _ode(r: int) -> bool:
	if int(Game.profile.get("ryo", 0)) < r:
		Hud.msg(T("Yeterli Ryō yok."), Color(1, 0.6, 0.5))
		return false
	Game.profile["ryo"] = int(Game.profile["ryo"]) - r
	return true


func _al(id: String, bedel: int) -> void:
	if int(kayit()["jeton"]) < bedel:
		Hud.msg(T("Jetonun yetmiyor."), Color(1, 0.6, 0.5))
		return
	kayit()["jeton"] = int(kayit()["jeton"]) - bedel
	LazyFx.g("Gear").grant(Game.profile, id)
	Sfx.play("coin", null, 1.0, 0.8)
	Hud.msg(T("Aldın: %s (Çanta)") % T(String(LazyFx.g("Gear").item(id)["name"])), Color(0.85, 1.0, 0.75), 5.0)
	Game.save_soon()


func _cevir() -> void:
	if int(kayit()["jeton"]) < 5:
		Hud.msg(T("Jetonun yetmiyor."), Color(1, 0.6, 0.5))
		return
	kayit()["jeton"] = int(kayit()["jeton"]) - 5
	Game.profile["ryo"] = int(Game.profile["ryo"]) + 150
	Sfx.play("coin", null, 1.0, 0.8)


func _jeton(n: int, baslik: String, alt: String) -> void:
	kayit()["jeton"] = int(kayit()["jeton"]) + n
	Hud.banner(T(baslik), alt + "  ·  " + T("+%d jeton") % n, Color(1.0, 0.85, 0.5))
	if n > 0:
		Sfx.play("coin", null, 1.1, 0.8)
	Game.save_soon()


func _basla() -> void:
	mesgul = true
	Game.set_meta("etkinlik_suruyor", true)


func _bitti() -> void:
	mesgul = false
	Game.remove_meta("etkinlik_suruyor")


# ------------------------------------------------------------------ dans
func _dans() -> void:
	_basla()
	var pl = Game.player
	_lock(5.0)
	var a := atan2(pl.global_position.x - c.x, pl.global_position.z - c.z) - yaw
	# halkadaki yer: açısına en yakın iki kişinin arası
	var yr := dansci.size()
	var en := 9.0
	for i in dansci.size():
		var f: float = wrapf(a - float(dansci[i].get_meta("aci")), 0.0, TAU)
		if f < en:
			en = f
			yr = i + 1
	pl.set_meta("aci", a)
	dansci.insert(yr, pl)
	_pose(pl, "odori", {"guc": 0.0, "once": "back", "simdi": "back"})
	var cam := Camera3D.new()
	get_tree().current_scene.add_child(cam)
	cam.fov = 54.0
	cam.global_transform = pl.cam.global_transform if pl.cam != null else Transform3D()
	cam.current = true
	var S = load("res://scripts/ui/ritim_serit.gd").ac()
	Hud.banner(T("DANS"), T("Davulla birlikte: ok halkaya gelince o yöne bas [%s %s %s %s]") % [Keys.name("left"), Keys.name("right"), Keys.name("forward"), Keys.name("back")], Color(1.0, 0.82, 0.5))
	const N := 32
	var ilk := int(ceilf(vurus)) + 6
	ilk += posmod(-ilk, koreo.size())   # adımların başından girer
	var dizi := []
	for tr in 4:
		var K: Array = KOREO.duplicate()
		if tr > 0:   # her tur adımlar ikişer ikişer yer değiştirir: çevrendekilere bak
			var cift := [K.slice(0, 2), K.slice(2, 4), K.slice(4, 6), K.slice(6, 8)]
			cift.shuffle()
			K = []
			for q in cift:
				K.append_array(q)
		dizi.append_array(K)
	for i in N:
		S.nota.append([dizi[i], ilk + i, -1.0])
	var puan := 0.0
	var tam := 0
	var sira := 0
	var guc := 0.0
	var iptal := false
	var son_no := -1
	while vurus < ilk + N + 0.6 and not iptal:
		await get_tree().process_frame
		if not is_instance_valid(kok) or pl.hp <= 0.0:
			iptal = true
			break
		var dt := get_process_delta_time()
		_lock(1.0)
		S.simdi = vurus
		if vurus > ilk - 1:
			var no := int(floorf(vurus))
			if no != son_no:   # halka da yeni sırayla döner
				son_no = no
				var kk := clampi(no - ilk, 0, N - 1)
				for z in koreo.size():
					koreo[posmod(no + z, koreo.size())] = dizi[mini(N - 1, kk + z)]
		var bas := ""
		for y in ["left", "right", "forward", "back"]:
			if Input.is_action_just_pressed(y):
				bas = y
		if MissionWork.test_auto and sira < N and absf(vurus - (ilk + sira)) < 0.06:
			bas = dizi[sira] if randf() < 0.9 else ""
		if sira < N:
			var fark := (vurus - (ilk + sira)) * 60.0 / BPM
			var ver := -1.0
			if bas != "" and fark > -0.32:
				ver = 0.0
				if bas == String(dizi[sira]):
					ver = 1.0 if absf(fark) < 0.09 else (0.6 if absf(fark) < 0.17 else 0.0)
			elif fark > 0.18:
				ver = 0.0
			if ver >= 0.0:
				S.nota[sira][2] = ver
				S.soyle("Tam!" if ver >= 1.0 else ("İyi" if ver > 0.0 else "Kaçtı"), Color(0.7, 1.0, 0.65) if ver >= 1.0 else (Color(1.0, 0.9, 0.6) if ver > 0.0 else Color(1.0, 0.55, 0.5)))
				puan += ver
				tam += 1 if ver >= 1.0 else 0
				guc = clampf(guc + (0.5 if ver > 0.0 else -0.55), 0.15, 1.0)
				if ver > 0.0:
					Sfx.play("taiko_ka", pl.global_position, 1.5, 0.25)
				sira += 1
		var s: Dictionary = st.get(pl, {})
		if not s.is_empty():
			s.erase("once")
			s.erase("simdi")
			s["guc"] = lerpf(float(s["guc"]), guc if vurus > ilk - 1 else 0.6, minf(1.0, dt * 5.0))
		var pa := yaw + float(pl.get_meta("aci"))
		# kamera halkanın dış kenarında, oyuncunun önünde: yüzü, arkasından gelenler ve kule birlikte görünür
		var hed := c + Vector3(sin(pa + 0.52), 0, cos(pa + 0.52)) * 6.35
		hed.y = pl.global_position.y + 1.75
		cam.global_position = cam.global_position.lerp(hed, 1.0 - exp(-dt * 2.6))
		cam.look_at(pl.global_position.lerp(c, 0.16) + Vector3.UP * 1.15)
		kamera_ac(cam)
	S.kapat()
	kamera_kapa()
	if Combat.kalabalik != null:
		Combat.kalabalik.sahne_ac(c, 11.5, 3600.0)
	dansci.erase(pl)
	_clear_pose(pl)
	_release_player()
	cam.queue_free()
	if pl.cam != null:
		pl.cam.current = true
	pl.global_position = _nk(float(pl.get_meta("aci")), 6.3) + Vector3.UP * 0.05
	koreo = KOREO.duplicate()
	_bitti()
	if iptal:
		return
	var o := puan / N
	var F = LazyFx.g("Friends")
	var dost := []
	for n in dansci:   # yan yana dans ettiğin dostlarla bağ
		if is_instance_valid(n) and n.has_meta("friend_id") and F.all().has(String(n.get_meta("friend_id"))):
			F.add_bond(String(n.get_meta("friend_id")), 2 if o > 0.6 else 1, true)
			dost.append(String(F.all()[String(n.get_meta("friend_id"))]["name"]))
	if o > 0.75:
		for n in dansci.slice(0, 3):
			_say(n, T(["Bir tur daha!", "Bunu nerede öğrendin sen?", "Davulcu bile sana baktı!"].pick_random()), 3.0)
	_jeton(int(round(o * 7.0)), "DANS BİTTİ", T("Uyum %%%d") % int(o * 100) + ("  ·  " + ", ".join(dost) if not dost.is_empty() else ""))


# ------------------------------------------------------------------ nişan
func _nisan() -> void:
	_basla()
	var inv: Dictionary = Game.profile["inventory"]
	inv["kunai"] = maxi(1, int(inv.get("kunai", 0)))
	inv["shuriken"] = maxi(1, int(inv.get("shuriken", 0)))
	var f: Transform3D = _y[1]
	const N := 14
	var isabet := 0
	var yz: Vector3 = f.origin - Game.player.global_position
	Game.player.facing = atan2(-yz.x, -yz.z)
	Game.player.yaw = rad_to_deg(Game.player.facing)   # bakış tezgâha döner
	Hud.banner(T("NİŞAN TEZGÂHI"), T("%d levha, kunai ya da shuriken [R at, T değiştir]") % N, Color(1, 0.8, 0.4))
	await get_tree().create_timer(1.4).timeout
	var canli := []
	var cikan := 0
	var bek := 0.0
	var bosta := 0.0
	while (cikan < N or not canli.is_empty()) and bosta < 5.0:
		await get_tree().process_frame
		var dt := get_process_delta_time()
		if not is_instance_valid(kok):
			break
		bosta = bosta + dt if Game.player.global_position.distance_to(f.origin) > 14.0 else 0.0
		bek -= dt
		if bek <= 0.0 and cikan < N and canli.size() < (1 if cikan < 4 else 2):
			var raf := randi() % 3
			var h = HEDEF_GD.new()
			h.koy = vid
			h.ad = LEVHA[randi() % 3]
			var x := randf_range(-1.75, 1.75)
			kok.add_child(h)
			h.global_transform = Transform3D(f.basis, f * Vector3(x, [0.95, 1.5, 2.05][raf], -(0.15 + raf * 0.28)))
			if cikan >= 7:   # sonlara doğru raf boyunca kayarlar
				h.kay = f.basis.x * (-signf(x)) * randf_range(0.6, 1.1)
				h.sinir = 1.7
			h.vis.scale.y = 0.05
			h.create_tween().tween_property(h.vis, "scale:y", 1.0, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			canli.append([h, 0.0])
			cikan += 1
			bek = randf_range(0.5, 1.1)
			Sfx.play("pop", h.global_position, 1.2, 0.5)
		for e in canli.duplicate():
			e[1] = float(e[1]) + dt
			var n = e[0]
			if MissionWork.test_auto and float(e[1]) > 0.7 and not n.has_meta("downed"):
				n.take_hit({"dmg": 5.0, "tool": "kunai", "attacker": Game.player, "dir": Vector3.FORWARD})
			if n.has_meta("downed"):
				isabet += 1
				Hud.float_text(T("İsabet!"), Color(0.7, 1, 0.6))
				canli.erase(e)
				get_tree().create_timer(0.7).timeout.connect(func(): if is_instance_valid(n): n.queue_free())
			elif float(e[1]) > 3.2 - 0.08 * cikan:
				canli.erase(e)
				n.queue_free()
		Hud.objective_progress(T("Levha %d / %d   isabet %d") % [cikan, N, isabet])
	for e in canli:
		if is_instance_valid(e[0]):
			e[0].queue_free()
	Hud.objective_progress("")
	_bitti()
	LazyFx.g("Mastery").gain(Game.profile, "shurikenjutsu", 0.6 * isabet / N)
	_jeton(int(round(7.0 * isabet / N)), "NİŞAN TEZGÂHI", T("%d / %d isabet") % [isabet, N])


# ------------------------------------------------------------------ yemek yarışı
func _yemek() -> void:
	_basla()
	var pl = Game.player
	var f: Transform3D = _y[3]
	var WD = WorldDay
	var rakip := []
	for i in 2:
		var p: Vector3 = f * Vector3(-1.1 if i == 0 else 1.1, 0, -0.78)
		p.y = zemin_y(p) + 0.1
		var kim: Dictionary = WD.cast(vid, "senlik", null, "yemek%d" % i)
		var k := _kisi(kim, p, p + f.basis.z, "nurse" if not kim.is_empty() else "walker")
		var h := absi(hash(String(kim.get("id", str(i)))))
		var hz := 1.7 + 0.9 * float(h % 100) / 100.0
		if String(kim.get("clan", "")) == "akimichi":
			hz *= 1.45   # kanon: Akimichi sofrada yenilmez
		rakip.append({"n": k, "hiz": hz, "lokma": 0.0, "dur": 0.0, "ad": String(kim.get("name", T("Köylü")))})
	_lock(5.0)
	var yp: Vector3 = f * Vector3(0, 0, -0.78)
	yp.y = zemin_y(yp) + 0.1
	pl.global_position = yp
	_face(pl, atan2(-f.basis.z.x, -f.basis.z.z))
	for x in [pl, rakip[0]["n"], rakip[1]["n"]]:
		_pose(x, "eat", {"anim": "idle", "sit": "seiza", "off": randf()})
	var cam := Camera3D.new()
	get_tree().current_scene.add_child(cam)
	cam.fov = 40.0
	cam.global_position = f * Vector3(0.9, 1.7, 3.3)
	cam.look_at(f * Vector3(0, 0.75, -0.6))
	cam.current = true
	Hud.banner(T("YEMEK YARIŞI"), T("%s ve %s'ye sırayla bas; çok hızlı yersen boğazında kalır. Çay iç: %s") % [Keys.name("left"), Keys.name("right"), Keys.name("jump")], Color(1, 0.8, 0.45))
	await _wait(2.2)
	const SURE := 35.0
	const KASE := 9.0
	var t := 0.0
	var lok := 0.0
	var tik := 0.0
	var oks := 0.0
	var son := ""
	var oto := 0.0
	var kase := [[], [], []]
	while t < SURE and is_instance_valid(kok):
		await get_tree().process_frame
		var dt := get_process_delta_time()
		t += dt
		_lock(1.0)
		oks = maxf(0.0, oks - dt)
		tik = maxf(0.0, tik - dt * 0.16)
		var b := "left" if Input.is_action_just_pressed("left") else ("right" if Input.is_action_just_pressed("right") else "")
		if MissionWork.test_auto:
			oto -= dt
			if oto <= 0.0 and tik < 0.8:
				oto = 0.24
				b = "left" if son == "right" else "right"
		if Input.is_action_just_pressed("jump") or (MissionWork.test_auto and tik > 0.8):
			if tik > 0.15 and oks <= 0.0:
				tik = maxf(0.0, tik - 0.55)
				oks = 0.5   # çayı içerken yiyemez
				Sfx.play("water", pl.global_position, 1.4, 0.3)
		elif b != "" and b != son and oks <= 0.0:
			son = b
			lok += 1.0
			tik += 0.105
			st[pl]["t"] = float(st[pl]["t"]) + 0.5
			if int(lok) % 3 == 0:
				Sfx.play("bite", pl.global_position, 1.5, 0.25)
			if tik >= 1.0:
				oks = 2.0
				tik = 0.45
				Hud.float_text(T("Boğazında kaldı!"), Color(1, 0.6, 0.5))
				_say(pl, "...!", 1.4)
		for r in rakip:
			r["dur"] = maxf(0.0, float(r["dur"]) - dt)
			if float(r["dur"]) <= 0.0 and is_instance_valid(r["n"]):
				r["lokma"] = float(r["lokma"]) + float(r["hiz"]) * dt
				if st.has(r["n"]):
					st[r["n"]]["t"] = float(st[r["n"]]["t"]) + dt * 1.6
				if randf() < dt * 0.05 * float(r["hiz"]):
					r["dur"] = 1.8
					_say(r["n"], "...!", 1.2)
		var say := [float(rakip[0]["lokma"]), lok, float(rakip[1]["lokma"])]
		for i in 3:   # biten kaseler önünde kule olur
			while kase[i].size() < int(say[i] / KASE):
				var m: Node3D = _mesh_sahne(vid, "kase").instantiate()
				kok.add_child(m)
				var q: int = kase[i].size()
				m.global_transform = Transform3D(Basis(Vector3.UP, randf() * TAU), f * Vector3([-1.1, 0.0, 1.1][i] + 0.34 + 0.2 * (q / 8), 0.395 + 0.034 * (q % 8), -0.12))
				kase[i].append(m)
				Sfx.play("clink", m.global_position, randf_range(1.1, 1.3), 0.4)
		Hud.objective_progress(T("Kase %d   (%s %d, %s %d)   boğaz %%%d   %d sn") % [int(lok / KASE), String(rakip[0]["ad"]).get_slice(" ", 0), int(say[0] / KASE), String(rakip[1]["ad"]).get_slice(" ", 0), int(say[2] / KASE), int(tik * 100), int(SURE - t)])
	Hud.objective_progress("")
	var sira := 1 + int(float(rakip[0]["lokma"]) > lok) + int(float(rakip[1]["lokma"]) > lok)
	for x in [pl, rakip[0]["n"], rakip[1]["n"]]:
		if is_instance_valid(x):
			_clear_pose(x)
	if sira == 1:
		_pose(pl, "cheer", {"anim": "idle", "sit": "seiza"})
	else:
		var b1 := 0 if float(rakip[0]["lokma"]) > float(rakip[1]["lokma"]) else 1
		_pose(rakip[b1]["n"], "cheer", {"anim": "idle", "sit": "seiza"})
		_say(rakip[b1]["n"], T("Bir kase daha var mı?"), 2.4)
	await _wait(2.4)
	_clear_pose(pl)
	for r in rakip:
		if is_instance_valid(r["n"]):
			kisiler.erase(r["n"])
			st.erase(r["n"])
			r["n"].queue_free()
	for L in kase:
		for m in L:
			if is_instance_valid(m):
				m.queue_free()
	_release_player()
	pl.global_position = (f * Vector3(0, 0, -2.1)) + Vector3.UP * 0.1
	pl.global_position.y = maxf(pl.global_position.y, zemin_y(pl.global_position) + 0.05)
	cam.queue_free()
	if pl.cam != null:
		pl.cam.current = true
	pl.hp = minf(pl.max_hp, pl.hp + pl.max_hp * 0.25)
	_bitti()
	_jeton([7, 4, 1][sira - 1], "YEMEK YARIŞI", T("%d. oldun, %d kase") % [sira, int(lok / KASE)])


# ------------------------------------------------------------------ müsabaka
## Köyün bu rütbedeki en uygun sekizi (rütbe -1: köyün en kalabalık rütbesi); haric: katılmayan kişi
static func _katilan(v: String, rutbe: int, haric: String, n := 8) -> Array:
	var WD = WorldDay
	var by := {}
	for p in WorldPeople.all().values():
		if String(p["village"]) != v or not WorldPeople.alive(p) or WorldPeople.is_rogue(p) or String(p["id"]) == haric or WD.away(p) or WD.hurt(p):
			continue
		var r := int(p["rank"])
		if not by.has(r):
			by[r] = []
		by[r].append(p)
	if rutbe < 0:
		for r in by:
			if rutbe < 0 or by[r].size() > by[rutbe].size():
				rutbe = r
	var L: Array = (by.get(rutbe, []) as Array).duplicate()
	var g := int(kayit()["gun"])
	L.sort_custom(func(a, b): return hash("%s%d" % [String(a["id"]), g]) < hash("%s%d" % [String(b["id"]), g]))
	if L.size() < n:   # az kişi varsa öteki rütbelerden gücü bu sınıfa en yakın olanlar tamamlar
		var lr: Array = WorldPeople.RANK_LV[clampi(rutbe, 0, WorldPeople.RANK_LV.size() - 1)]
		var uz := func(p): return maxf(float(lr[0]) - float(p["level"]), float(p["level"]) - float(lr[1]))
		var ek: Array = []
		for r in by:
			if r != rutbe:
				ek.append_array(by[r])
		ek.sort_custom(func(a, b): return uz.call(a) < uz.call(b))
		L.append_array(ek)
	return L.slice(0, n)


## Oyuncunun rütbesinin WorldPeople karşılığı (öğrenci ve genin aynı sınıfta)
static func _sinif() -> int:
	return clampi(int(Game.profile.get("rank", 0)) - 1, 0, 3)


func _mac_halk() -> void:
	var WP = WorldPeople
	var hk := {}
	for p in WP.all().values():   # hakem: köyün bir jōnini
		if String(p["village"]) == vid and WP.alive(p) and int(p["rank"]) >= 2 and not WP.is_rogue(p) and WorldDay.staged(String(p["id"])) == null:
			hk = p
			break
	hakem = _kisi(hk, _nk(0.0, 0.0), _nk(0.0, 6.0))
	izleyen = TRIBUN.kur(kok, c, R_SAHA + 2.0, 82.0, vid)   # tribünler dolu (arenanın kendi basamakları)
	if Combat.kalabalik != null:
		Combat.kalabalik.sahne_ac(c, R_SAHA + 2.0, 3600.0)
	_nokta(_nk(0.0, 1.4), 3.4, "kayit", "[F] Köy turnuvası")


func _mac_kayit() -> void:
	var KT = LazyFx.g("KoyTurnuva")
	var g := str(kayit()["gun"])
	var sm: Dictionary = kayit()["sampiyon"].get(vid, {})
	var son: String = ("\n\n" + T("Son birinci: %s.") % String(sm["ad"])) if not sm.is_empty() else ""
	var liste := {"label": T("Şampiyonlar"), "cb": func(): Hud.dialog(T("Şampiyonlar"), KT.sampiyonlar(vid), [{"label": T("Geri"), "cb": func(): _mac_kayit()}])}
	if String(kayit()["oynadi"].get(vid, "")) == g:
		Hud.dialog(T("Hakem"), T("Bugünkü turnuva bitti. On gün sonra yine buradayız.") + son, [liste])
		return
	var ev := Progress.home()
	if Orgs.is_rogue() or (vid != ev and WorldRelations.at_war(vid, ev)):
		Hud.dialog(T("Hakem"), T("Senin adını bu listeye yazamam. Tribünde yer var, orada otur."), [liste])
		return
	var L := _katilan(vid, _sinif(), "", 15)
	if L.size() < 7:
		Hud.dialog(T("Hakem"), T("Köyde yeterince ninja yok, çoğu görevde. Bugün iptal."), [liste])
		return
	var n := 15 if L.size() >= 15 else 7
	var od: String = KT.gun_odulu(vid, int(kayit()["gun"]), _sinif())
	var ac := func(katil: bool):
		var K = KT.new()
		K.name = "KoyTurnuva"
		K.E = self
		K.odul = od
		add_child(K)
		K.baslat(vid, _katilan(vid, _sinif(), "", n + 1).slice(0, n if katil else n + 1), katil)
	var op := [{"label": T("Adımı yaz"), "cb": func(): ac.call(true)}]
	if L.size() >= n and _katilan(vid, _sinif(), "", n + 1).size() == n + 1:
		op.append({"label": T("Yalnız izleyeceğim"), "cb": func(): ac.call(false)})
	op.append(liste)
	op.append({"label": T("Vazgeç"), "cb": func(): pass})
	Hud.dialog(T("Hakem"), T("%d kişi, hepsi bu köyün ninjası. İlk turlar takımla ya da dörtlü, yarı final ve final teke tek. Canı dörtte bire inen pes eder, öldürmek yok. Kendine bahis yatırabilirsin. Birincinin ödülü: %s.") % [n + 1, T(String(LazyFx.g("Gear").item(od).get("name", "-")))] + son, op)
