extends RefCounted
## Sunagakure KURUCUSU (yerleşim kararı suna_yerlesim.gd'de; köy onunla kurulur). 2026-12-19, suna.png: Blender yapıları (plan/blender/suna2 -> assets/world_bl/suna2), kıvrımlı sokak ağı
## (data/world/suna_yol.json, zemin boyasıyla aynı: Game.roads), yüksek köprüler, teller, sokak eşyası, kanyon duvarı.
## villages_bl.reskin eski görünüşü sildikten sonra çağırır. Oyun noktaları yeni binaların kapısına / boş yere taşınır.
## Koordinat: köy merkezine göre x doğu, z güney.
## ölçü tablosu / oda tablosu / klasör: köyün kendi dosyası değiştirir (kiri_bl.gd)
var O2 = preload("res://scripts/world/s2_olcu.gd")
const DIR := "res://assets/world_bl/suna2/"
const CELL := 96.0
const NEAR := 165.0
const SK_YAKIN := 115.0     # sokak takımının ayrıntılı modeli
var vid := "suna"
var dizin := DIR
var kage_ad := "s2_kazekage"
var kage_z := -66.0
var kage_x := 0.0
var kage_yon := 0.0
var ev_ad := "s2_kerpic_c"
var oda_simdi := ""
var uzun: Array = []
var pano := Vector3(11.2, 0, -63.0)
var ODA := {"kage": "s2_kazekage", "academy": "s2_akademi", "hospital": "s2_hastane", "home_player": "s2_ev_oyuncu", "inn": "s2_han", "teahouse": "s2_lokanta",
	"bbq": "s2_lokanta", "ramen": "s2_lokanta", "pharmacy": "s2_eczane", "weapon_shop": "s2_silahci", "tailor": "s2_terzi", "gamble": "s2_gazino",
	"scrolls": "s2_arsiv", "library": "s2_arsiv", "secret_hq": "s2_karakol", "contract_hall": "s2_kuchi", "puppet": "s2_kukla"}
const MERDIVEN_BOS := {"s2_ince_kule": [3.2, 4.6]}   # halka yolda merdiven başı (önden ölçülen açı): köprü ve korkuluk yok
const YM_R := 1060   # sokak uzaklık haritası: ±1060 m, 2 m ızgara
const YM_N := 1061

static var son = null
static var uc := {}        # köprü / korkuluk / tel parçası -> bağlı olduğu yerler (yıkım: ucu gidince o da gider)

var C := Vector3.ZERO
var root: Node3D
var ym := PackedFloat32Array()
var yollar: Array = []     # [noktalar, yarı genişlik, tür]
var grid := {}             # 24 m -> [dikdörtgen]
var rects: Array = []
var binalar: Array = []    # {nm, xf, boya, p, yaw}
var _m := {}
var _g := {}
var _bodies := {}
var ix := {}   # 36 m hücre -> bina sıraları
var rng := RandomNumberGenerator.new()
var sayim := {}
var duz := false
var tezgahlar: Array = []   # tezgâh önleri: sokak yemeği / pazar noktaları buraya gelir


static func var_mi() -> bool:
	return OS.get_environment("SUNA_ESKI") == "" and ResourceLoader.exists(DIR + "s2_kazekage.glb")


func gy(x: float, z: float) -> float:
	if x * x + z * z < 960400.0 and duz:   # köy tabanı düz (build ölçer)
		return C.y
	return Game.terrain_height(C.x + x, C.z + z)


# ------------------------------------------------------------------ modeller
func _model(nm: String) -> Dictionary:
	if _m.has(nm):
		return _m[nm]
	var d := {"y": null, "u": null, "sh": [], "hep": []}
	if ResourceLoader.exists(dizin + nm + ".glb"):
		var n: Node3D = (load(dizin + nm + ".glb") as PackedScene).instantiate()
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			if String(mi.name).begins_with("uzak"):
				d["u"] = mi.mesh
			else:
				d["y"] = mi.mesh
			d["hep"].append([String(mi.name), mi.mesh])
		for cs in n.find_children("*", "CollisionShape3D", true, false):
			var xf: Transform3D = cs.transform
			var q: Node = cs.get_parent()
			while q != n and q is Node3D:
				xf = (q as Node3D).transform * xf
				q = q.get_parent()
			d["sh"].append([cs.shape, xf])
		n.free()
	_m[nm] = d
	return d


func _ekle(nm: String, uzak: bool, mesh: Mesh, xf: Transform3D, cus: Color) -> void:
	if mesh == null:
		return
	var k := [Vector2i(floori(xf.origin.x / CELL), floori(xf.origin.z / CELL)), nm, uzak]
	if not _g.has(k):
		_g[k] = {"mesh": mesh, "xf": [], "cus": []}
	_g[k]["xf"].append(xf)
	_g[k]["cus"].append(cus)


func _sekil(sh: Shape3D, xf: Transform3D, sahip: Vector3, yapi := [], alt := false) -> void:
	var ck := Vector2i(floori(xf.origin.x / CELL), floori(xf.origin.z / CELL))
	if not _bodies.has(ck):
		_bodies[ck] = StaticBody3D.new()
	var c := CollisionShape3D.new()
	c.shape = sh
	c.set_meta("bina", C * Vector3(1, 0, 1) + sahip)
	if not yapi.is_empty():
		c.set_meta("yapi", yapi)   # [ad, yön, boya, yer]: vuruşla yıkılınca kendi yıkık modeli gelir, yüksek kule de yıkılır (village_blast.gd)
	if alt:
		c.set_meta("altyapi", true)   # merdiven, köprü, korkuluk: yıkılmaz (village_blast.gd)
	(_bodies[ck] as StaticBody3D).add_child(c)
	c.transform = xf


## Köy ağacının gövdesi: çarpışma + Ctrl ile ağaçtan ağaca iniş noktası (branch_leap "agac_govde" grubunu tarar; tepe = dal çatalı).
## 2026-12-21 kullanıcı: "Kusagakure'de hiçbir yere Ctrl atamıyorum": köy ağaçlarında gövde yoktu, yalnız harita ormanında vardı.
## Ölçü harita ormanıyla aynı (manzara.gd): yarıçap = boy * 0.028, tepe = boyun %55'i.
func _govde(o: Vector3, mesh: Mesh, s: float) -> void:
	var ck := "govde_%d_%d" % [floori(o.x / CELL), floori(o.z / CELL)]
	if not _bodies.has(ck):
		var b := StaticBody3D.new()
		b.add_to_group("agac_govde")
		_bodies[ck] = b
	var bb: AABB = mesh.get_aabb()
	if bb.size.y * s < 4.5:
		return   # çalı / sazlık / ot öbeği: gövdesi yok, içinden geçilir
	var cy := CylinderShape3D.new()
	cy.radius = clampf(bb.size.y * 0.028, 0.18, 1.6) * s
	cy.height = bb.size.y * 0.55 * s
	var c := CollisionShape3D.new()
	c.shape = cy
	(_bodies[ck] as StaticBody3D).add_child(c)
	c.position = o + Vector3(0, cy.height * 0.5 - 0.5, 0)


var _isik := []   # modellerin fenerleri ve yanan pencereleri (lights.gd)
## model + çarpışması; y: zemin yüksekliği
func _koy(nm: String, xf: Transform3D, cus := Color(0, 0, 0, 1), carp := true) -> void:
	var d := _model(nm)
	Lights.model(nm, Transform3D(xf.basis, C * Vector3(1, 0, 1) + xf.origin), _isik)
	_ekle(nm, false, d["y"], xf, cus)
	if d["u"] != null:
		_ekle(nm, true, d["u"], xf, cus)
	if carp:
		var yp := [nm, xf.basis, cus, C * Vector3(1, 0, 1) + xf.origin] if LazyFx.g("VillageRuin")._has_ruin(nm) else []
		for s in d["sh"]:
			_sekil(s[0], xf * (s[1] as Transform3D), xf.origin, yp, LazyFx.g("VillageBlast").altyapi(nm))


# ------------------------------------------------------------------ yer bulma
func _rect(x: float, z: float, yaw: float, f: Array, pay := 0.0) -> Dictionary:
	var u := Vector2(cos(yaw), -sin(yaw))
	var v := Vector2(sin(yaw), cos(yaw))
	var c := Vector2(x, z) + u * ((float(f[0]) + float(f[1])) * 0.5) + v * ((float(f[3]) - float(f[2])) * 0.5)
	return {"c": c, "u": u, "v": v, "hx": maxf(0.1, (float(f[1]) - float(f[0])) * 0.5 + pay), "hz": maxf(0.1, (float(f[3]) + float(f[2])) * 0.5 + pay), "tur": "bina"}


static func _carp(a: Dictionary, b: Dictionary) -> bool:
	var d: Vector2 = b["c"] - a["c"]
	var enc: float = a["hx"] + a["hz"] + b["hx"] + b["hz"]
	if d.length_squared() > enc * enc:   # köşegenleri bile değmez
		return false
	for e in [a["u"], a["v"], b["u"], b["v"]]:
		var ra: float = a["hx"] * absf((a["u"] as Vector2).dot(e)) + a["hz"] * absf((a["v"] as Vector2).dot(e))
		var rb: float = b["hx"] * absf((b["u"] as Vector2).dot(e)) + b["hz"] * absf((b["v"] as Vector2).dot(e))
		if absf(d.dot(e)) >= ra + rb:
			return false
	return true


func _hucre(r: Dictionary) -> Array:
	var ex: float = r["hx"] * absf(r["u"].x) + r["hz"] * absf(r["v"].x)
	var ez: float = r["hx"] * absf(r["u"].y) + r["hz"] * absf(r["v"].y)
	var out: Array = []
	for i in range(floori((r["c"].x - ex) / 24.0), floori((r["c"].x + ex) / 24.0) + 1):
		for j in range(floori((r["c"].y - ez) / 24.0), floori((r["c"].y + ez) / 24.0) + 1):
			out.append(Vector2i(i, j))
	return out


func _bos(r: Dictionary, haric: Array = []) -> bool:
	for k in _hucre(r):
		for q in grid.get(k, []):
			if not q["tur"] in haric and _carp(r, q):
				return false
	return true


func _isaret(r: Dictionary, tur: String) -> void:
	r["tur"] = tur
	rects.append(r)
	for k in _hucre(r):
		if not grid.has(k):
			grid[k] = []
		grid[k].append(r)


func _ic(p: Vector2, tur: Array, pay := 0.0) -> bool:
	for q in grid.get(Vector2i(floori(p.x / 24.0), floori(p.y / 24.0)), []):
		if q["tur"] in tur:
			var d: Vector2 = p - q["c"]
			if absf(d.dot(q["u"])) < float(q["hx"]) + pay and absf(d.dot(q["v"])) < float(q["hz"]) + pay:
				return true
	return false


## sokak: > 0 sokağın içi (kenardan içeri metre), < 0 dışı
func yol(x: float, z: float) -> float:
	var fx := (x + YM_R) * 0.5
	var fz := (z + YM_R) * 0.5
	var i := floori(fx)
	var j := floori(fz)
	if i < 0 or j < 0 or i >= YM_N - 1 or j >= YM_N - 1:
		return -9.0
	var o := j * YM_N + i
	return lerpf(lerpf(ym[o], ym[o + 1], fx - i), lerpf(ym[o + YM_N], ym[o + YM_N + 1], fx - i), fz - j)


func _yol_kur() -> bool:
	var c2 := Vector2(C.x, -C.z)
	for rl in Game.roads:
		var pts: PackedVector2Array = rl["pts"]
		var hw: float = {"road": 7.2, "street": 8.1, "path": 2.4, "lane": 4.2}.get(String(rl["kind"]), 7.2)
		var run := PackedVector2Array()
		for p in pts:
			var q := Vector2(p.x - c2.x, -(p.y - c2.y))
			if q.length() < 1500.0:
				run.append(q)
		if run.size() >= 2:
			yollar.append([run, hw, String(rl["kind"])])
	# ızgara yatay bantlara bölünür, bantlar arka planda yan yana hesaplanır
	var n := clampi(OS.get_processor_count() - 1, 1, 8)
	var bant: Array = []
	bant.resize(n)
	var kilit := Mutex.new()
	var g := WorkerThreadPool.add_group_task(_yol_bandi.bind(n, yollar, bant, kilit), n, -1, true)
	while not WorkerThreadPool.is_group_task_completed(g):
		await Engine.get_main_loop().process_frame
	WorkerThreadPool.wait_for_group_task_completion(g)
	for b in bant:
		ym.append_array(b)
	return await _nefes()


## yol haritasının i. bandı (iş parçacığında): yalnız sokağın dokunduğu hücreler gezilir
static func _yol_bandi(i: int, n: int, yl: Array, bant: Array, kilit: Mutex) -> void:
	var z0 := YM_N * i / n
	var z1 := YM_N * (i + 1) / n
	var m := PackedFloat32Array()
	m.resize((z1 - z0) * YM_N)
	m.fill(-9.0)
	for y in yl:
		var run: PackedVector2Array = y[0]
		var hw: float = y[1]
		var pad := hw + 9.0
		for k in run.size() - 1:
			var a := run[k]
			var ab := run[k + 1] - a
			var l2 := maxf(ab.length_squared(), 0.001)
			for zi in range(maxi(z0, int((minf(a.y, a.y + ab.y) - pad + YM_R) * 0.5)), mini(z1 - 1, int((maxf(a.y, a.y + ab.y) + pad + YM_R) * 0.5) + 1) + 1):
				var t0 := 0.0
				var t1 := 1.0
				if absf(ab.y) > 0.01:   # parçanın bu satıra yetişen bölümü
					var u0 := (zi * 2 - YM_R - pad - 1.0 - a.y) / ab.y
					var u1 := (zi * 2 - YM_R + pad + 1.0 - a.y) / ab.y
					t0 = clampf(minf(u0, u1), 0.0, 1.0)
					t1 = clampf(maxf(u0, u1), 0.0, 1.0)
				var xa := a.x + ab.x * t0
				var xb := a.x + ab.x * t1
				var o0 := (zi - z0) * YM_N
				for xi in range(maxi(0, int((minf(xa, xb) - pad + YM_R) * 0.5)), mini(YM_N - 1, int((maxf(xa, xb) + pad + YM_R) * 0.5) + 1) + 1):
					var q := Vector2(xi * 2 - YM_R, zi * 2 - YM_R) - a
					var v := hw - (q - ab * clampf(q.dot(ab) / l2, 0.0, 1.0)).length()
					if v > m[o0 + xi]:
						m[o0 + xi] = v
	kilit.lock()
	bant[i] = m
	kilit.unlock()


func _yolsuz(r: Dictionary, pay := 0.0) -> bool:
	var nx := maxi(2, ceili(float(r["hx"]) / 2.5))
	var nz := maxi(2, ceili(float(r["hz"]) / 2.5))
	for i in range(-nx, nx + 1):
		for j in range(-nz, nz + 1):
			var p: Vector2 = r["c"] + r["u"] * (float(r["hx"]) * i / nx) + r["v"] * (float(r["hz"]) * j / nz)
			if yol(p.x, p.y) > pay:
				return false
	return true


func _duz(r: Dictionary, y: float, tol := 0.8) -> bool:
	for s in [[-1, -1], [1, -1], [-1, 1], [1, 1], [0, 0]]:
		var p: Vector2 = r["c"] + r["u"] * float(r["hx"]) * s[0] + r["v"] * float(r["hz"]) * s[1]
		if absf(gy(p.x, p.y) - y) > tol:
			return false
	return true


## en yakın sokağın yönü (kapı oraya bakar)
func _yol_yon(x: float, z: float) -> float:
	var best := -99.0
	var a0 := 0.0
	for d in [8.0, 13.0, 18.0, 26.0]:
		for i in 16:
			var a := TAU * i / 16.0
			var v := yol(x + sin(a) * d, z + cos(a) * d)
			if v > best + 0.5:
				best = v
				a0 = a
		if best > 0.0:
			break
	return a0


func _bina(nm: String, x: float, z: float, yaw: float, r: Dictionary, renk := true) -> Dictionary:
	_isaret(r, "bina")
	var y := gy(x, z)
	var xf := Transform3D(Basis(Vector3.UP, yaw), Vector3(x, y, z))
	var b := boya(x, z) if renk else Color(0, 0, 0, 1)
	_koy(nm, xf, b)
	var e := {"nm": nm, "xf": xf, "boya": b, "n": 0, "m": null, "kop": []}
	binalar.append(e)
	return e


func _dene(nm: String, x: float, z: float, yaw: float, pay := 0.35, ypay := -0.1) -> bool:
	if Vector2(x, z).length() > 965.0:
		return false
	var r := _rect(x, z, yaw, O2.FP[nm], pay)
	return _bos(r) and _yolsuz(r, ypay) and _duz(r, gy(x, z))


# ------------------------------------------------------------------ yerleşim (suna_yerlesim.gd doldurur: ne, nereye, hangi yöne)
func boya(_x: float, _z: float) -> Color:
	return Color(0, 0, 0, 1)


func _slot(_nm: String, _p: Vector2) -> Array:
	return []


func _kopruler() -> void:
	pass


func _tezgahlar() -> void:
	pass


func _cepheler() -> bool:
	return true


func _dolgu() -> bool:
	return true


func _sokak_ustu() -> void:
	pass


func _esyalar() -> bool:
	return true


func _arsalar() -> bool:
	return true


func _agaclar() -> void:
	pass


# ------------------------------------------------------------------ kurulum
var _t_dilim := 0
## köy kareler boyunca kurulur: dilim dolunca bir kare nefes (yükleme ekranındaysa dilim uzun). false: köy bu arada silindi
var _olu := false
func _nefes() -> bool:
	if _olu:
		return false
	if Time.get_ticks_msec() - _t_dilim < _dilim_ms:
		return true
	await Engine.get_main_loop().process_frame
	_t_dilim = Time.get_ticks_msec()
	if not is_instance_valid(root) or not root.is_inside_tree():
		_olu = true
		return false
	_dilim_ms = BuildSites.dilim(vid)
	return true


var _dilim_ms := 9


func build(node: Node3D, v: Dictionary, doors: Array) -> void:
	var t0 := Time.get_ticks_msec()
	_t_dilim = t0
	uc.clear()
	rng.seed = 40719
	C = Vector3(float(v["x"]), 0.0, -float(v["y"]))
	C.y = Game.terrain_height(C.x, C.z)
	duz = true
	for i in 400:
		var a := Vector2.from_angle(i * 2.39996) * 980.0 * sqrt(i / 400.0)
		if absf(Game.terrain_height(C.x + a.x, C.z + a.y) - C.y) > 0.05:
			duz = false
	if not duz:
		print("SUNA taban düz değil")
	_eski_sil(node)
	root = Node3D.new()
	root.name = "SunaBL"
	node.add_child(root)
	root.global_position = Vector3(C.x, 0.0, C.z)
	_on_iste()
	if not await _yol_kur():
		return
	if not await _on_bekle():
		return
	var t1 := Time.get_ticks_msec()
	_buyukler(v)
	await _kapilar(doors)
	if not await _nefes():
		return
	_noktalar_ayir()
	await _kopruler()
	await _tezgahlar()
	if not await _nefes():
		return
	_tezgah_noktalari()
	if not await _cepheler():
		return
	if not await _dolgu():
		return
	var t2 := Time.get_ticks_msec()
	await _sokak_ustu()
	if not await _esyalar():
		return
	await _agaclar()
	if not await _arsalar():
		return
	if not await _teller():
		return
	await _kanyon(v)
	if not await _nefes():
		return
	var t3 := Time.get_ticks_msec()
	_noktalar(node)
	if not await _bas():
		return
	if not await _isik_obekle():
		return
	_gece_kur()
	await _kisiler(node)
	if not await _nefes():
		return
	_on.clear()
	if OS.get_environment("S2D") != "":
		denetle()
	son = self
	print("SUNA BL: %d bina, %s | yol %d, yerleşim %d, eşya %d, çizim %d ms" % [binalar.size(), sayim, t1 - t0, t2 - t1, t3 - t2, Time.get_ticks_msec() - t3])


# ------------------------------------------------------------------ ön yükleme: planın modelleri yol haritası hesaplanırken arka planda okunur
var _on: Array = []        # yüklenen sahneler (kurulum bitene dek bellekte)
var _on_yol := {}


## modelin dosyası ("" = yok)
func _yol_bul(nm: String) -> String:
	var p := dizin + nm + ".glb"
	return p if ResourceLoader.exists(p) else ""


## planda adı geçen modeller (yerleşim betiği doldurur)
func _on_adlar() -> Array:
	return []


func _on_iste() -> void:
	for p in _on_adlar():
		if p != "" and not _on_yol.has(p) and ResourceLoader.load_threaded_request(p, "PackedScene") == OK:
			_on_yol[p] = true


func _on_bekle() -> bool:
	for p in _on_yol:
		while ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			await Engine.get_main_loop().process_frame
		_on.append(ResourceLoader.load_threaded_get(p))
	_on_yol.clear()
	return await _nefes()


## ışıkların öbeklenmesi (köyde binlerce): arka planda
func _isik_obekle() -> bool:
	var out: Array = []
	var g := WorkerThreadPool.add_task(func() -> void: out.append(Lights._obekle(_isik)), true)
	while not WorkerThreadPool.is_task_completed(g):
		await Engine.get_main_loop().process_frame
	WorkerThreadPool.wait_for_task_completion(g)
	_isik = out[0]
	return await _nefes()


## genel temizliğin bıraktığı kod yapımı parçalar: havada asılı tabela yazıları, sözleşme salonunun eski kulübesi
func _eski_sil(node: Node3D) -> void:
	for l in node.find_children("*", "Label3D", true, false):
		l.queue_free()
	for n in node.find_children("*", "", true, false):   # eski çeşme / havuz suyu, zerreleri ve sahipsiz lambaları
		if n is GPUParticles3D or n is CPUParticles3D or n is Light3D or n is GeometryInstance3D:
			n.queue_free()
	for top in node.get_parent().get_parent().get_children() if node.get_parent() != null and node.get_parent().get_parent() != null else []:
		if String(top.name).begins_with("Story_%s_" % vid) or String(top.name) == "Bounty_" + vid:
			for l in top.find_children("*", "Label3D", true, false):
				l.queue_free()
	for it in Interact.items:
		var h = it.get("node")
		if String(it.get("vid", "")) == vid and String(it.get("room", "")) == "contract_hall" and is_instance_valid(h) and h is Node:
			h.queue_free()
			it.erase("node")
			it.erase("relocate")


## arena, talim alanı, gözcü kulesi, sınav kulesi: oyun kodunun bildiği yerlerde (BuildVillageStory._sites)
func _buyukler(v: Dictionary) -> void:
	var BVS = LazyFx.g("BuildVillageStory")
	var s: Dictionary = BVS._sites(v)
	var c2 := Vector2(float(v["x"]), float(v["y"]))
	var yer := func(p: Vector2) -> Vector2:
		return Vector2(p.x - c2.x, -(p.y - c2.y))
	if s.has("stadium"):
		var p: Vector2 = yer.call(s["stadium"])
		var f := p.normalized()
		_bina("s2_arena", p.x, p.y, atan2(f.x, f.y), _rect(p.x, p.y, atan2(f.x, f.y), O2.FP["s2_arena"], 3.0), false)
	if s.has("training"):
		var p2: Vector2 = yer.call(s["training"])
		talim_xf = _bina("s2_talim", p2.x, p2.y, 0.0, _rect(p2.x, p2.y, 0.0, O2.FP["s2_talim"], 1.5), false)["xf"]
	if s.has("lookout"):
		var p3: Vector2 = yer.call(s["lookout"])
		_bina("s2_gozcu", p3.x, p3.y, 0.0, _rect(p3.x, p3.y, 0.0, O2.FP["s2_gozcu"], 2.5), false)
	if BVS.exam_alan("suna").is_empty():
		var eg: Vector2 = yer.call(BVS.exam_ground(v))
		_bina("s2_gozcu", eg.x, eg.y, 0.0, _rect(eg.x, eg.y, 0.0, O2.FP["s2_gozcu"], 2.5), false)


var kapi_eski: Array = []   # [eski konum, yeni konum] işlevli kapılar
var ak_xf = null            # akademinin yeri
var ev_xf = null
var talim_xf = null         # planlı köyün talim sahası (koy_plan_bl)


## Kapısı ön cephe çizgisinden içeride / yukarıda olan yapılar: [kapının önü (z), durulan zemin (y), merdivenin önü (z), kapı ortada değilse x], modelden ölçüldü
## (tests/dbg_kapi_olcu.gd; 2026-12-27 Discord: Shimo ve Taki'de giriş yolun üstünde, kapıdan uzaktaydı). Yeni model çıkınca yeniden ölç.
const KAPI := {
	"kiri_player_home": [-1.6, 0.5, 1.4], "ame_player_home": [-1.2, 0.3, 1.4, -1.4], "kusa_player_home": [-2.0, 0.45, 1.0], "oto_player_home": [-2.0, 0.4, 1.0],
	"yu_player_home": [-2.0, 0.45, 1.0], "shimo_player_home": [-2.0, 0.5, 1.0], "tani_player_home": [-2.0, 0.2, 1.0],
	"taki_player_home": [-4.2, 0.9, 1.0], "nami_player_home": [-4.4, 1.0, 1.0],
	"kusa_inn": [-1.6, 0.3, 1.0], "oto_inn": [-1.6, 0.3, 1.0], "shimo_inn": [-1.6, 0.4, 1.0], "tani_inn": [-1.6, 0.2, 1.0],
	"taki_inn": [-5.0, 0.9, -1.2], "nami_inn": [-5.3, 1.0, -1.2], "taki_food": [-4.6, 0.9, -0.4], "nami_food": [-4.8, 0.95, -0.4],
	"taki_shop": [-5.0, 0.9, -0.8], "nami_shop": [-5.0, 0.95, -0.8],
	"ki_mizukage": [-1.8, 0.0, 1.0], "am_lider": [-1.0, 0.4, 1.6], "ks_salon": [-1.9, 0.4, 3.0], "ot_salon": [-0.3, 1.35, 3.0],
	"yu_salon": [-1.3, 1.0, 3.0], "tk_salon": [-2.9, 1.0, 2.0], "tn_salon": [-1.9, 2.0, 3.4], "sm_salon": [-12.4, 10.3, 9.0], "tt_salon": [-3.8, 7.0, 7.6],
}
func _kapilar(doors: Array) -> void:
	var sira: Array = doors.duplicate()
	var onc := {"kage": 0, "academy": 1, "home_player": 2, "hospital": 3}
	sira.sort_custom(func(a, b): return int(onc.get(a.get("room", ""), 9)) < int(onc.get(b.get("room", ""), 9)))
	var yerler: Array = []
	var yerine := {}
	for it in sira:
		if not await _nefes():
			return
		var room := String(it.get("room", ""))
		oda_simdi = room
		var nm := ""
		if room.ends_with("kage") or room == "leader":
			nm = kage_ad
		else:
			nm = String(ODA.get(room, ev_ad))
		var old: Vector3 = it["pos"]
		if Vector2(old.x - C.x, old.z - C.z).length() > 1000.0:
			continue
		var ayni = null   # aynı yerdeki ikinci kapı kaydı aynı binanın
		for k in yerler:
			if (k[0] as Vector3).distance_to(old) < 5.0:
				ayni = k
		var xf: Transform3D
		var adim: float = {kage_ad: 3.4, "s2_hastane": 1.6}.get(nm, 1.4)
		if ayni != null:
			xf = ayni[1]
			adim = ayni[2]
		else:
			var px := kage_x
			var pz := kage_z
			var yaw := kage_yon
			if nm != kage_ad:
				var bul := _slot(nm, Vector2(old.x - C.x, old.z - C.z))
				if bul.is_empty():
					push_warning("SUNA kapı yeri yok: " + room)
					continue
				px = bul[0]
				pz = bul[1]
				yaw = bul[2]
			_bina(nm, px, pz, yaw, _rect(px, pz, yaw, O2.FP[nm], 0.6), false if nm == kage_ad else true)
			xf = binalar[-1]["xf"]
			yerler.append([old, xf, adim])
			if room == "academy":
				ak_xf = xf
			elif room == "home_player":
				ev_xf = xf
			elif room == "berber":
				LazyFx.g("Berber").tabela(root, vid, C * Vector3(1, 0, 1) + xf * Vector3(0, 0, adim), yaw)
			var on := _rect(px, pz, yaw, [-1.6, 1.6, 0.0, float(O2.FP[nm][3]) + 4.0])   # kapının önü açık kalır
			_isaret(on, "nokta")
		var np: Vector3 = C * Vector3(1, 0, 1) + xf * Vector3(0, 0, adim)
		np.y = Game.terrain_height(np.x, np.z) + (old.y - Game.terrain_height(old.x, old.z) if old.y - Game.terrain_height(old.x, old.z) < 1.2 else 0.1)
		var kp: Array = KAPI.get(nm, [])
		var dis := np
		if not kp.is_empty():
			var kx: float = float(kp[3]) if kp.size() > 3 else 0.0   # Ame evi: kapı solda, bahçe korkuluğunun boşluğu da onun önünde
			np = C * Vector3(1, 0, 1) + xf * Vector3(kx, float(kp[1]) + 0.1, float(kp[0]))
			dis = C * Vector3(1, 0, 1) + xf * Vector3(kx, 0, float(kp[2]))
			dis.y = Game.terrain_height(dis.x, dis.z) + 0.1
		kapi_eski.append([old, dis])   # kapıya bağlı kişiler ve tezgâhlar yerde, merdivenin önünde
		_tasi(it, old, np)
		it["on_yer"] = dis   # merdivenin önündeki zemin
		it["bina"] = C * Vector3(1, 0, 1) + xf.origin + Vector3.UP   # kapının gerçek binası (kapı merdiven / saçak yüzünden gövdeden 7-12 m uzakta olabilir)
		if it.has("out") and it["out"] is Vector3:
			var o: Vector3 = np + xf.basis * Vector3(0, 0, 2.0)
			o.y = Game.terrain_height(o.x, o.z) + 0.1
			it["out"] = o if kp.is_empty() else np   # kapıdan çıkan kapının önünde durur
		yerine[room] = int(yerine.get(room, 0)) + 1
	sayim["kapi"] = yerine.size()


static func _tasi(it: Dictionary, old: Vector3, np: Vector3) -> void:
	it["pos"] = np
	for k in it.keys():
		if k != "pos" and k != "out" and it[k] is Vector3 and (it[k] as Vector3).distance_to(old) < 40.0:
			it[k] = np + ((it[k] as Vector3) - old)


var _diger: Array = []
## kapı olmayan etkileşim noktaları: kapısıyla birlikte kayar, sonra en yakın açık yere; üstüne bina konmasın diye ayrılır
var gozcu_kat = null         # gözcü kulesinin seyir katı (köy yereli); yoksa nokta eski kulenin 41,3 m'sinde kalır
func _noktalar_ayir() -> void:
	for it in Interact.items:
		var p = it.get("pos")
		if not (p is Vector3) or it.get("interior", false) or String(it.get("kind", "")) == "enter":
			continue
		var q := Vector2(p.x - C.x, p.z - C.z)
		if gozcu_kat != null and String(it.get("kind", "")) == "lookout" and q.length() < 1000.0:
			_tasi(it, p, C * Vector3(1, 0, 1) + (gozcu_kat as Vector3))
			continue
		if q.length() > 1000.0 or p.y - Game.terrain_height(p.x, p.z) > 6.0:
			continue
		var bd := 30.0
		var kay := Vector3.ZERO
		for k in kapi_eski:
			var d: float = (k[0] as Vector3).distance_to(p)
			if d < bd:
				bd = d
				kay = (k[1] as Vector3) - (k[0] as Vector3)
		_diger.append(it)
		if String(it.get("kind", "")) in ["street_food", "shop_items"]:   # kendi tezgâhının önüne (_tezgah_noktalari)
			continue
		if String(it.get("kind", "")) == "bounty_board":   # Kazekage binasının ilan panosu
			kay = (C * Vector3(1, 0, 1) + pano) - Vector3(p.x, 0, p.z)
		if String(it.get("kind", "")) == "swing" and ak_xf != null:   # akademi bahçesinin salıncağı
			kay = C * Vector3(1, 0, 1) + (ak_xf as Transform3D) * Vector3(-5.2, 0, 8.6) - Vector3(p.x, 0, p.z)
			var sy := Vector2(p.x + kay.x, p.z + kay.z)
			_tasi(it, p, Vector3(sy.x, Game.terrain_height(sy.x, sy.y) + 0.4, sy.y))   # yeni yerin zemini (Iwa'da eski yükseklikle yerin altında kalıyordu)
			_koy("s2_salincak", Transform3D((ak_xf as Transform3D).basis, (ak_xf as Transform3D) * Vector3(-5.2, 0, 8.6)))
			continue
		if String(it.get("kind", "")) == "training" and talim_xf != null:   # hoca sahanın kendi girişinde durur (saha "bina" sayılıp dışına itiliyordu)
			_tasi(it, p, C * Vector3(1, 0, 1) + (talim_xf as Transform3D) * Vector3(0, 0.1, 12.0))
			continue
		var np: Vector3 = _bosalt(p + Vector3(kay.x, 0, kay.z), 1.0, 1.6)
		if np.distance_to(p) > 0.3:
			_tasi(it, p, np)
		_isaret(_rect(np.x - C.x, np.z - C.z, 0.0, [-1.3, 1.3, 1.3, 1.3]), "nokta")


## en yakın açık nokta (bina, eşya, başka nokta dışı)
func _bosalt(p: Vector3, pay := 0.7, ara := 0.0) -> Vector3:
	var h := p.y - Game.terrain_height(p.x, p.z)
	var r := 0.0
	while r < 70.0:
		var n := 1 if r == 0.0 else maxi(8, int(r * 3.0))
		for i in n:
			var a := TAU * i / n
			var q := Vector2(p.x - C.x + cos(a) * r, p.z - C.z + sin(a) * r)
			if _ic(q, ["bina", "esya"], pay) or (ara > 0.0 and _ic(q, ["nokta"], ara)):
				continue
			if r > 0.0:
				sayim["kaydi"] = int(sayim.get("kaydi", 0)) + 1
			return Vector3(C.x + q.x, gy(q.x, q.y) + (h if absf(h) < 2.0 else 0.1), C.z + q.y)
		r += 1.0
	return p


# ------------------------------------------------------------------ köprüler
func _hub(e: Dictionary) -> Array:   # [merkez xz, yarıçap, üst y]
	var k: Array = O2.KOPRU[e["nm"]]
	var m: Vector3 = (e["xf"] as Transform3D) * Vector3(0, float(k[2]), -float(k[0]))
	return [Vector2(m.x, m.z), float(k[1]), m.y]


func _merdiven_ici(e: Dictionary, yon: Vector2, pay: float) -> bool:
	if not MERDIVEN_BOS.has(e["nm"]):
		return false
	var l: Vector3 = (e["xf"] as Transform3D).basis.inverse() * Vector3(yon.x, 0, yon.y)
	var a := fposmod(atan2(l.x, l.z), TAU)
	var b: Array = MERDIVEN_BOS[e["nm"]]
	return a > float(b[0]) - pay and a < float(b[1]) + pay


func _kopru(a: Dictionary, b: Dictionary) -> void:
	var ha := _hub(a)
	var hb := _hub(b)
	var d: Vector2 = (hb[0] - ha[0]).normalized()
	var p := Vector3(ha[0].x + d.x * (ha[1] - 0.25), ha[2], ha[0].y + d.y * (ha[1] - 0.25))
	var q := Vector3(hb[0].x - d.x * (hb[1] - 0.25), hb[2], hb[0].y - d.y * (hb[1] - 0.25))
	var L := p.distance_to(q)
	var n := maxi(1, roundi(L / 4.0))
	var x := (q - p) / L
	var z := x.cross(Vector3.UP).normalized()
	var bs := Basis(x * (L / (n * 4.0)), z.cross(x).normalized(), z)
	var iki := [C * Vector3(1, 0, 1) + (a["xf"] as Transform3D).origin, C * Vector3(1, 0, 1) + (b["xf"] as Transform3D).origin]
	for i in n:
		var m := p.lerp(q, (i + 0.5) / n)
		_koy("s2_kopru", Transform3D(bs, m), Color(0, 0, 0, 1))
		_uc(m, iki)
		if i > 0 and i % 3 == 0 and L > 13.0:
			var f := p.lerp(q, float(i) / n)
			if yol(f.x, f.z) < 0.4 and not _ic(Vector2(f.x, f.z), ["bina", "nokta"], 1.2):
				var h := f.y - 0.3 - gy(f.x, f.z)
				_koy("s2_kopru_ayak", Transform3D(Basis(x.slide(Vector3.UP).normalized(), Vector3.UP * h, z), f + Vector3.DOWN * 0.3), Color(0, 0, 0, 1))
				_uc(f + Vector3.DOWN * 0.3, iki)
				_isaret(_rect(f.x, f.z, atan2(-d.y, d.x), [-0.4, 0.4, 1.2, 1.2]), "esya")
	var orta := (p + q) * 0.5
	_isaret(_rect(orta.x, orta.z, atan2(-d.y, d.x), [-L * 0.5, L * 0.5, 1.5, 1.5]), "kopru")
	a["kop"].append(d)
	b["kop"].append(-d)
	sayim["kopru"] = int(sayim.get("kopru", 0)) + 1


func _uc(p: Vector3, l: Array) -> void:
	var g := C * Vector3(1, 0, 1) + p
	uc[Vector3i(roundi(g.x * 2.0), roundi(g.y * 2.0), roundi(g.z * 2.0))] = l


func _tezgah_noktalari() -> void:
	var bos := tezgahlar.duplicate()
	var sil: Array = []
	for it in _diger:
		if not String(it.get("kind", "")) in ["street_food", "shop_items"]:
			continue
		if bos.is_empty():
			sil.append(it)   # tezgâhı olmayan yemek noktası kalmaz
			continue
		var i := 0 if String(it["kind"]) == "shop_items" else (bos.size() / 2 + bos.size() * 7) % bos.size()
		var q: Vector2 = bos.pop_at(i)
		var p: Vector3 = it["pos"]
		_tasi(it, p, Vector3(C.x + q.x, gy(q.x, q.y) + 0.1, C.z + q.y))
		_isaret(_rect(q.x, q.y, 0.0, [-0.5, 0.5, 0.5, 0.5]), "nokta")
	for it in sil:
		Interact.items.erase(it)
	sayim["yemek_noktasi"] = tezgahlar.size() - bos.size()
	sayim["silinen_nokta"] = sil.size()


func _esya(nm: String, b: Array, x: float, z: float, yaw: float, ypay := 0.3) -> bool:
	var r := _rect(x, z, yaw, [b[0], b[1], b[3], b[2]], -0.05)   # ölçü: [x0, x1, öne, arkaya]
	if not _bos(r, ["kopru"]) or not _yolsuz(r, ypay) or not _duz(r, gy(x, z), 0.35):
		return false
	_isaret(r, "esya")
	_koy(nm, Transform3D(Basis(Vector3.UP, yaw), Vector3(x, gy(x, z), z)), Color(0, boya(x, z).g, 0, 1))
	sayim["esya"] = int(sayim.get("esya", 0)) + 1
	return true


# ------------------------------------------------------------------ teller (üstünde durulur)
func _teller() -> bool:
	var mt: Mesh = _model("s2_tel")["y"]
	ix.clear()
	for i in binalar.size():
		var o: Vector3 = (binalar[i]["xf"] as Transform3D).origin
		var k := Vector2i(floori(o.x / 36.0), floori(o.z / 36.0))
		if not ix.has(k):
			ix[k] = []
		ix[k].append(i)
	_kop_ix.clear()
	for r in rects:
		if r["tur"] == "kopru":
			for k in _hucre(r):
				if not _kop_ix.has(k):
					_kop_ix[k] = []
				_kop_ix[k].append(r)
	var dip := func(e: Dictionary, to: Vector3) -> Vector3:
		if e["m"] != null:
			return e["m"]
		var best := Vector3.INF
		for q in O2.TEL.get(e["nm"], []):
			var w: Vector3 = (e["xf"] as Transform3D) * Vector3(q[0], q[2], q[1])
			if best == Vector3.INF or w.distance_squared_to(to) < best.distance_squared_to(to):
				best = w
		return best
	var n := 0
	for i in binalar.size():
		if not await _nefes():
			return false
		var a: Dictionary = binalar[i]
		if rng.randf() < 0.45 or O2.KOPRU.has(a["nm"]) or a["nm"] in ["s2_arena", "s2_gozcu", "s2_talim", "s2_ince_kule"]:
			continue
		var oa: Vector3 = (a["xf"] as Transform3D).origin
		var ks := Vector2i(floori(oa.x / 36.0), floori(oa.z / 36.0))
		var aday: Array = []
		for dx in [-1, 0, 1]:
			for dz in [-1, 0, 1]:
				for j in ix.get(ks + Vector2i(dx, dz), []):
					if j > i and int(binalar[j]["n"]) < 3 and not O2.KOPRU.has(binalar[j]["nm"]) and not binalar[j]["nm"] in ["s2_arena", "s2_gozcu", "s2_talim"]:
						aday.append([oa.distance_to((binalar[j]["xf"] as Transform3D).origin), j])
		aday.sort_custom(func(p, q): return p[0] < q[0])
		for c in aday.slice(0, 4):
			if int(a["n"]) >= 2:
				break
			var b: Dictionary = binalar[c[1]]
			var pa: Vector3 = dip.call(a, (b["xf"] as Transform3D).origin + Vector3.UP * 8.0)
			if pa == Vector3.INF:
				break
			var pb: Vector3 = dip.call(b, pa)
			if pb == Vector3.INF:
				continue
			var L := pa.distance_to(pb)
			if L < 6.0 or L > 32.0 or absf(pa.y - pb.y) > L * 0.55:
				continue
			var sark := 0.25 + L * 0.03
			if not _tel_acik(pa, pb, sark, a, b):
				continue
			var iki := [C * Vector3(1, 0, 1) + oa, C * Vector3(1, 0, 1) + (b["xf"] as Transform3D).origin]
			for u in [[a, pa, pb], [b, pb, pa]]:
				if u[0]["m"] == null:
					u[0]["m"] = u[1]
					_koy("s2_direk_cati", Transform3D(Basis(Vector3.UP, atan2(-(u[2].z - u[1].z), u[2].x - u[1].x)), u[1]), Color(0, 0, 0, 1), false)
					_uc(u[1], [C * Vector3(1, 0, 1) + (u[0]["xf"] as Transform3D).origin])
			_hat(mt, pa, pb, sark, iki)
			a["n"] += 1
			b["n"] += 1
			n += 1
	sayim["tel"] = n
	return true


var _kop_ix := {}          # 24 m hücre -> köprüler
var _tel_r := {}           # bina türü -> telin değebileceği en büyük uzaklık
func _tel_acik(pa: Vector3, pb: Vector3, sark: float, a: Dictionary, b: Dictionary) -> bool:
	var qs := PackedVector3Array()
	for s in range(1, 12):
		var t := s / 12.0
		var q := pa.lerp(pb, t) + Vector3.UP * (2.0 - 4.0 * t * (1.0 - t) * sark)
		qs.append(q)
		for r in _kop_ix.get(Vector2i(floori(q.x / 24.0), floori(q.z / 24.0)), []):
			if _carp({"c": Vector2(q.x, q.z), "u": Vector2.RIGHT, "v": Vector2.DOWN, "hx": 0.8, "hz": 0.8}, r):
				return false
	var a2 := Vector2(pa.x, pa.z)
	var b2 := Vector2(pb.x, pb.z)
	for cx in range(floori((minf(a2.x, b2.x) - 30.0) / 36.0), floori((maxf(a2.x, b2.x) + 30.0) / 36.0) + 1):
		for cz in range(floori((minf(a2.y, b2.y) - 30.0) / 36.0), floori((maxf(a2.y, b2.y) + 30.0) / 36.0) + 1):
			for ei in ix.get(Vector2i(cx, cz), []):
				var e: Dictionary = binalar[ei]
				var xf: Transform3D = e["xf"]
				var o2 := Vector2(xf.origin.x, xf.origin.z)
				var nm: String = e["nm"]
				var f: Array = O2.FP[nm]
				if not _tel_r.has(nm):
					_tel_r[nm] = minf(30.0, Vector2(maxf(absf(f[0]), absf(f[1])) + 0.8, maxf(absf(f[3]), absf(f[2]) + 0.8)).length()) + 0.05
				if Geometry2D.get_closest_point_to_segment(o2, a2, b2).distance_to(o2) > float(_tel_r[nm]) or is_same(e, a) or is_same(e, b):
					continue
				var ters := xf.affine_inverse()
				for q in qs:
					if xf.origin.distance_squared_to(q) > 900.0:
						continue
					var l: Vector3 = ters * q
					if l.x > float(f[0]) - 0.8 and l.x < float(f[1]) + 0.8 and l.z < float(f[3]) and l.z > -float(f[2]) - 0.8 and l.y < float(O2.YUK[nm]) + 0.4:
						return false
	return true


func _hat(mt: Mesh, a: Vector3, b: Vector3, sark: float, iki: Array) -> void:
	var d := b - a
	var yan := Vector3(-d.z, 0, d.x).normalized()
	var z := d.normalized().cross(Vector3.UP).normalized()
	var y := z.cross(d.normalized()).normalized()
	for o in [-0.45, 0.0, 0.45]:
		var p: Vector3 = a + yan * o + Vector3.UP * (2.0 if o != 0.0 else 2.18)
		_ekle("s2_tel", false, mt, Transform3D(Basis(d, y, z), p), Color(sark * (1.0 + 0.12 * o), 0, 0, 1))
		_uc(p, iki)
	var f := PackedVector3Array()
	for s in 8:
		var v: Array = []
		for t in [s / 8.0, (s + 1) / 8.0]:
			var m: Vector3 = d * t + Vector3.UP * (2.2 - 4.0 * t * (1.0 - t) * sark)
			v.append(m - yan * 0.22)
			v.append(m + yan * 0.22)
		var tr := [v[0], v[2], v[1], v[1], v[2], v[3]]
		if (v[2] - v[0]).cross(v[1] - v[0]).y > 0.0:   # ön yüz yukarı
			tr = [v[0], v[1], v[2], v[1], v[3], v[2]]
		f.append_array(PackedVector3Array(tr))
	var sh := ConcavePolygonShape3D.new()
	sh.set_faces(f)
	_sekil(sh, Transform3D(Basis.IDENTITY, a), a + Vector3.UP * 2.0 + yan * -0.45)


# ------------------------------------------------------------------ korkuluk, ağaç, kanyon
func _korkuluk() -> void:
	for e in binalar:
		if not O2.KOPRU.has(e["nm"]):
			continue
		if not await _nefes():
			return
		var h := _hub(e)
		var R: float = float(h[1]) - 0.12
		var n := roundi(TAU * R / 1.5)
		for i in n:
			var a := TAU * (i + 0.5) / n
			var d := Vector2(sin(a), cos(a))
			if _merdiven_ici(e, d, 0.1) or (e["kop"] as Array).any(func(o): return (o as Vector2).dot(d) > cos(asin(minf(1.0, 1.75 / R)))):
				continue
			var p := Vector3(h[0].x + d.x * R, h[2], h[0].y + d.y * R)
			_koy("s2_korkuluk", Transform3D(Basis(Vector3(d.y, 0, -d.x) * (TAU * R / n), Vector3.UP, Vector3(d.x, 0, d.y)), p))
			_uc(p, [C * Vector3(1, 0, 1) + (e["xf"] as Transform3D).origin])


func _kanyon(v: Dictionary) -> void:
	await _korkuluk()
	if not await _nefes():
		return
	var kb := StaticBody3D.new()
	kb.name = "Kanyon"
	root.add_child(kb)
	for q in _model("s2_kanyon")["hep"]:
		var mi := MeshInstance3D.new()
		mi.name = q[0]
		mi.mesh = q[1]
		mi.position.y = C.y
		mi.set_meta("kesme", true)
		root.add_child(mi)
		var cs := CollisionShape3D.new()
		cs.shape = (q[1] as Mesh).create_trimesh_shape()
		cs.position.y = C.y
		kb.add_child(cs)
	for g in v.get("gates", []):
		var a := deg_to_rad(float(g))
		var p := Vector2(sin(a), -cos(a)) * 1004.0
		_koy("s2_kapi", Transform3D(Basis(Vector3.UP, atan2(-p.x, -p.y)).scaled(Vector3.ONE * 1.5), Vector3(p.x, gy(p.x, p.y), p.y)))


# ------------------------------------------------------------------ oyun noktaları
## ev mi: planın ev dokusundaki yapı (işlevli yapılar planda ayrı listede); rampa ve gözcü kulesi değil
var _ev_adlari := {}
func _ev_mi(nm: String) -> bool:
	if _ev_adlari.is_empty():
		var pl = get("plan")   # plan, bu betiği genişleten yerleşim betiklerinde
		for e in (pl.get("yapi", []) if pl is Dictionary else []):
			_ev_adlari[String(e[0])] = true
	return _ev_adlari.has(nm) and not nm.ends_with("_rampa") and not nm.ends_with("_gozcu")


## çatının orta noktası (model yerelinde): taban izinin ortasından aşağı ışın; model başına bir kez.
## 2026-12-23: planlı 12 köyün ev listesi boştu (yalnız Suna'nın ölçü dosyasında çatı var), klan sakinlerinin evi yoktu.
var _cati_c := {}
func _cati(nm: String) -> Variant:
	if not _cati_c.has(nm):
		_cati_c[nm] = null
		var me = _model(nm)["y"]
		if me is Mesh and O2.FP.has(nm):
			var f: Array = O2.FP[nm]
			var x := (float(f[0]) + float(f[1])) * 0.5
			var z := (float(f[3]) - float(f[2])) * 0.5
			var h: Dictionary = (me as Mesh).generate_triangle_mesh().intersect_segment(Vector3(x, 300.0, z), Vector3(x, 1.0, z))
			if not h.is_empty():
				_cati_c[nm] = (h["position"] as Vector3) + Vector3.UP * 0.1
	return _cati_c[nm]


func _noktalar(node: Node3D) -> void:
	var VL = load("res://scripts/world/village_life.gd")
	var CI = load("res://scripts/world/city_infill.gd")
	var ev: Array = []
	var dam: Array = []
	for e in binalar:
		if e["nm"] in ["s2_arena", "s2_talim", "s2_gozcu"]:
			continue
		var xf: Transform3D = e["xf"]
		var d: Vector3 = C * Vector3(1, 0, 1) + xf * Vector3(0, 0, float(O2.FP[e["nm"]][3]) + 0.9 if e["nm"] != "s2_akademi" else 2.0)
		d.y = Game.terrain_height(d.x, d.z) + 0.1
		ev.append(d)
		var tl: Array = O2.TEL.get(e["nm"], [])
		if not tl.is_empty():
			if e["nm"] != "s2_kazekage":
				dam.append(C * Vector3(1, 0, 1) + xf * Vector3(tl[0][0], float(tl[0][2]) + 0.1, tl[0][1]))
		elif _ev_mi(e["nm"]):   # planlı köyler: çatı noktası modelin kendisinden
			var ct = _cati(e["nm"])
			if ct != null:
				dam.append(C * Vector3(1, 0, 1) + xf * (ct as Vector3))
	VL.doors[vid] = ev.filter(func(d): return not _ic(Vector2(d.x - C.x, d.z - C.z), ["esya"], 0.3))
	Builder.roof_points[vid] = dam
	var kay := func(p: Vector3) -> Vector3:
		var bd := 46.0
		var k2 := Vector3.ZERO
		for k in kapi_eski:
			var d: float = (k[0] as Vector3).distance_to(p)
			if d < bd:
				bd = d
				k2 = ((k[1] as Vector3) - (k[0] as Vector3)) * Vector3(1, 0, 1)
		return k2
	for st in VL.sites.get(vid, []):
		if st is Dictionary and st.get("pos") is Vector3:
			var p: Vector3 = st["pos"]
			var np := _bosalt(p + kay.call(p))
			if np.distance_to(p) > 0.05:
				for k in st.keys():
					if k != "pos":
						st[k] = _kaydir(st[k], p, np)
				st["pos"] = np
	var lots: Array = []
	for l in CI.lots_by.get(vid, []):
		lots.append(_bosalt(l) if l is Vector3 else l)
	if CI.lots_by.has(vid):
		CI.lots_by[vid] = lots
	# vurulabilir kuklalar: akademinin kum sahası (ilk görev), talim alanı, oyuncu evinin talim köşesi
	var K = LazyFx.g("TrainingDummy")
	var eski: Array = []
	var asma: Array = []
	for n in node.get_tree().get_nodes_in_group("fighters"):
		if n is TrainingDummy and Vector2(n.global_position.x - C.x, n.global_position.z - C.z).length() < 1000.0:
			eski.append(n)
	for m in Spawner.marutas:
		if is_instance_valid(m) and Vector2(m.global_position.x - C.x, m.global_position.z - C.z).length() < 1000.0:
			asma.append(m)
	var yer: Array = []
	if ak_xf != null:
		for q in [Vector3(5.0, 0, 4.2), Vector3(8.4, 0, 4.2), Vector3(5.0, 0, 7.8), Vector3(8.4, 0, 7.8)]:
			yer.append(ak_xf * q)
	if ev_xf != null:
		yer.append(ev_xf * Vector3(-5.8, 0, 2.8))
	if talim_xf != null:   # 2026-12-25: planlı köylerde bu liste yalnız akademi + evdi, talim sahasının üç kuklası siliniyordu
		for x in [-5.0, 0.0, 5.0]:
			yer.append((talim_xf as Transform3D) * Vector3(x, 0, 0))
		var to: Vector3 = C * Vector3(1, 0, 1) + (talim_xf as Transform3D).origin
		eski.sort_custom(func(a, b): return a.global_position.distance_to(to) > b.global_position.distance_to(to))
	var act: Node = node.get_tree().get_first_node_in_group("fighters").get_parent() if node.get_tree().get_first_node_in_group("fighters") != null else node
	for i in yer.size():
		var g: Vector3 = C * Vector3(1, 0, 1) + yer[i]
		g.y = Game.terrain_height(g.x, g.z) + 0.12
		var k: Node3D
		if i < eski.size():
			k = eski[i]
			if "_anchor" in k:
				k._anchor = null
		else:
			k = K.new()
			act.add_child(k)
		k.global_position = g
		if "_anchor" in k:
			k._anchor = g
	for i in range(yer.size(), eski.size()):
		eski[i].queue_free()
	sayim["kukla"] = yer.size()
	var sahada := false
	for i in asma.size():
		var b: Vector3
		if not sahada and talim_xf != null and i > 0 and asma[i].global_position.distance_to(C * Vector3(1, 0, 1) + (talim_xf as Transform3D).origin) < 45.0:
			sahada = true   # talim sahasının asılı kütüğü: kuklaların üstüne biniyordu, sahanın boş sol önüne
			b = C * Vector3(1, 0, 1) + (talim_xf as Transform3D) * Vector3(-8.5, 0, 6.0)
			b.y = Game.terrain_height(b.x, b.z) + 0.1
		elif i == 0 and ak_xf != null:
			b = C * Vector3(1, 0, 1) + ak_xf * Vector3(11.0, 0, 6.0)
			b.y = Game.terrain_height(b.x, b.z)
		else:
			b = _bosalt(asma[i].global_position, 1.8)
		asma[i].global_position = b
	# gece: kapı fenerleri
	var lp := PackedVector3Array()
	for p in Lights.points:
		if Vector2(p.x - C.x, p.z - C.z).length() > 1000.0:
			lp.append(p)
	for i in range(0, ev.size(), 4):
		lp.append(ev[i] + Vector3(0, 2.4, 0))
	Lights.points = lp


## köyde hazır bekleyen kişiler (hoca, satıcı, klan sakini...): bina / eşya içinde kalan en yakın açık yere
func _kisiler(node: Node3D) -> void:
	var n := 0
	var kn := 0
	# sahne ağacı parça parça taranır (tek seferde ~90 ms sürüyordu)
	var dal: Array = [node.get_tree().root]
	var kisi: Array = []
	for kademe in 4:
		var alt: Array = []
		for d in dal:
			if d.get_child_count() > 400:
				alt.append(d)
				continue
			for c in d.get_children():
				if c is CharacterBody3D:
					kisi.append(c)
				alt.append(c)
		dal = alt
	for d in dal:
		if not await _nefes():
			return
		if is_instance_valid(d):
			kisi.append_array(d.find_children("*", "CharacterBody3D", true, false))
	for b in kisi:
		if not await _nefes():
			return
		if not is_instance_valid(b) or not b.is_inside_tree():
			continue
		var p: Vector3 = b.global_position
		if Vector2(p.x - C.x, p.z - C.z).length() > 1000.0 or p.y - C.y > 4.0 or b is TrainingDummy:
			continue
		n += 1
		if _ic(Vector2(p.x - C.x, p.z - C.z), ["bina", "esya"], 0.5):
			b.global_position = _bosalt(p, 0.8)
			kn += 1
	sayim["kisi"] = [n, kn]


static func _kaydir(v, old: Vector3, np: Vector3):
	if v is Vector3:
		if v.distance_to(old) > 60.0:
			return v
		var q: Vector3 = np + (v - old) * Vector3(1, 0, 1)
		q.y = Game.terrain_height(q.x, q.z) + clampf(v.y - Game.terrain_height(v.x, v.z), 0.0, 6.0)
		return q
	if v is Array:
		return v.map(func(e): return _kaydir(e, old, np))
	if v is Dictionary:
		var d := {}
		for k in v:
			d[k] = _kaydir(v[k], old, np)
		return d
	return v


## Sayım: bina içinde kalan nokta, üst üste binen eşya / bina çifti (hedef 0)
func denetle() -> Dictionary:
	var VL = load("res://scripts/world/village_life.gd")
	var alan_ad := {}
	var cift_ad := {}
	var out := {"nokta": 0, "nokta_ic": [], "alan": 0, "alan_ic": 0, "kapi": 0, "kapi_ic": 0, "kukla": 0, "kukla_ic": 0, "cift": 0, "yolda": 0}
	for it in Interact.items:
		var p = it.get("pos")
		if p is Vector3 and not it.get("interior", false) and Vector2(p.x - C.x, p.z - C.z).length() < 1000.0 and p.y - Game.terrain_height(p.x, p.z) < 6.0:
			out["nokta"] += 1
			var kapi := String(it.get("kind", "")) in ["enter", "swing"]   # salıncak akademinin bahçesinde
			if _ic(Vector2(p.x - C.x, p.z - C.z), ["esya"] if kapi else ["bina", "esya"], -0.1):
				out["nokta_ic"].append("%s/%s" % [it.get("room", ""), it.get("kind", "")])
	for s in VL.sites.get(vid, []):
		if s is Dictionary and s.get("pos") is Vector3 and Vector2(s["pos"].x - C.x, s["pos"].z - C.z).length() < 1000.0:
			out["alan"] += 1
			if _ic(Vector2(s["pos"].x - C.x, s["pos"].z - C.z), ["bina", "esya"], -0.1):
				out["alan_ic"] += 1
				alan_ad[String(s.get("type", "?"))] = int(alan_ad.get(String(s.get("type", "?")), 0)) + 1
	for k in root.get_tree().get_nodes_in_group("fighters"):   # kuklalar kendi sahalarında: başka eşya / kukla üstünde olmasın
		if k is TrainingDummy and Vector2(k.global_position.x - C.x, k.global_position.z - C.z).length() < 1000.0:
			out["kukla"] += 1
			out["kukla_ic"] += int(_ic(Vector2(k.global_position.x - C.x, k.global_position.z - C.z), ["esya"], 0.2))
	for d in VL.doors.get(vid, []):
		out["kapi"] += 1
		out["kapi_ic"] += int(_ic(Vector2(d.x - C.x, d.z - C.z), ["esya"], -0.1))
	for i in rects.size():
		var a: Dictionary = rects[i]
		if a["tur"] in ["bina", "esya"]:
			if a["tur"] == "bina" and not _yolsuz(a, 0.6):
				out["yolda"] += 1
			var gor := {}
			for k in _hucre(a):
				for b in grid.get(k, []):
					if b["tur"] in ["bina", "esya"] and not is_same(a, b) and _carp(a, b):
						if not gor.has(b["c"]):
							var ca := "%s-%s" % [a["tur"], b["tur"]]
							cift_ad[ca] = int(cift_ad.get(ca, 0)) + 1
						gor[b["c"]] = true
			out["cift"] += gor.size()
	out["alan_tur"] = alan_ad
	out["cift_tur"] = cift_ad
	print("SUNA DENETİM ", out)
	return out


# ------------------------------------------------------------------ çizim
func _bas() -> bool:
	for ck0 in _bodies:   # gövdeler şekilleri hazır olarak sahneye girer
		if not await _nefes():
			return false
		root.add_child(_bodies[ck0])
	for k in _g:
		if not await _nefes():
			return false
		var g: Dictionary = _g[k]
		var ck: Vector2i = k[0]
		var nm: String = k[1]
		var org := Vector3((ck.x + 0.5) * CELL, (g["xf"][0] as Transform3D).origin.y, (ck.y + 0.5) * CELL)
		var agac := nm.begins_with("agac_")
		var bina: bool = O2.FP.has(nm) or nm == "s2_kapi"
		if bina and (vid == "suna" or load("res://scripts/world/village_ruin.gd")._has_ruin(nm)):
			(g["mesh"] as Mesh).set_meta("k2", nm)
			(g["mesh"] as Mesh).set_meta("k2_uzak", k[2])
		elif not agac and vid == "suna":
			(g["mesh"] as Mesh).set_meta("k2_ek", nm)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = g["mesh"]
		mm.instance_count = (g["xf"] as Array).size()
		for i in mm.instance_count:
			var xf: Transform3D = g["xf"][i]
			xf.origin -= org
			mm.set_instance_transform(i, xf)
			mm.set_instance_custom_data(i, g["cus"][i])
		var mi := MultiMeshInstance3D.new()
		mi.name = "S2%s_%s_%d_%d" % ["U" if k[2] else "Y", nm, ck.x, ck.y]
		mi.multimesh = mm
		mi.position = org
		if nm.begins_with("sk_"):      # sokak takımı: küçük parçalar, uzak köyde çizilmez
			var iki: bool = _model(nm)["u"] != null
			mi.visibility_range_begin = SK_YAKIN if k[2] else 0.0
			mi.visibility_range_end = 330.0 if k[2] else (SK_YAKIN if iki else (95.0 if nm == "sk_buhar" else 210.0))
			var olc: Dictionary = load("res://scripts/world/koy_plan_bl.gd").sokak_olcu(nm)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if not k[2] and olc.get("yer", "") in ["tezgah", "avlu", "direk", "duvar"] and float(olc.get("boy", 0.0)) > 0.9 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.extra_cull_margin = 1.0
		elif k[2]:
			mi.visibility_range_begin = NEAR
			mi.visibility_range_end = 9000.0 if nm in uzun or nm in ["s2_kazekage", "s2_arena", "s2_gozcu"] else 3200.0 if bina else 900.0
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif _model(nm)["u"] != null or agac:
			mi.visibility_range_end = NEAR
		else:
			mi.visibility_range_end = {"s2_tel": 260.0, "s2_golge_yol": 420.0, "s2_sancak_yol": 380.0, "s2_kopru_ayak": 500.0, "s2_kaya_a": 4000.0, "s2_kaya_b": 4000.0, "s2_kaya_c": 4000.0, "s2_korkuluk": 230.0, "s2_direk_cati": 230.0}.get(nm, 125.0)
			if nm in ["s2_tel", "s2_korkuluk"]:
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.extra_cull_margin = 1.0
		root.add_child(mi)
		g["mi"] = mi
	var golge := 0
	for k in _g:
		if not await _nefes():
			return false
		if not k[2] and _g.has([k[0], k[1], true]) and not String(k[1]).begins_with("agac_") \
			and (not String(k[1]).begins_with("sk_") or _g[k]["mi"].cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON) \
			and load("res://scripts/world/golge_bl.gd").tak(_g[k]["mi"], _g[[k[0], k[1], true]]["mi"], SK_YAKIN if String(k[1]).begins_with("sk_") else NEAR):
			golge += 1
	sayim["golge"] = golge
	sayim["cizim"] = _g.size()
	if not await _uzak_birlestir():
		return false
	_g.clear()
	return true


## Uzakta 4x4 bölge tek çizim (Konoha'daki gibi): üst bölge görünürken altındaki küçük bölgeler kapanır. Köyün dışından bakınca
## binlerce küçük küme ayrı ayrı çiziliyordu (Suna çölünden 7300 çizim, 31 FPS).
const UST := 450.0   # blok yarı köşegeni 271 m + NEAR 165 m
func _uzak_birlestir() -> bool:
	var ust := {}
	for k in _g:
		if not k[2] or String(k[1]).begins_with("sk_") or String(k[1]).begins_with("agac_"):
			continue
		var uk := [Vector2i(floori((k[0] as Vector2i).x / 4.0), floori((k[0] as Vector2i).y / 4.0)), k[1]]
		if not ust.has(uk):
			ust[uk] = []
		(ust[uk] as Array).append(k)
	for uk in ust:
		if (ust[uk] as Array).size() < 2:
			continue
		if not await _nefes():
			return false
		var g0: Dictionary = _g[ust[uk][0]]
		var n := 0
		for k in ust[uk]:
			n += (_g[k]["xf"] as Array).size()
		var org := Vector3(((uk[0] as Vector2i).x + 0.5) * CELL * 4.0, (g0["xf"][0] as Transform3D).origin.y, ((uk[0] as Vector2i).y + 0.5) * CELL * 4.0)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = g0["mesh"]
		mm.instance_count = n
		var i := 0
		for k in ust[uk]:
			var g: Dictionary = _g[k]
			for j in (g["xf"] as Array).size():
				var xf: Transform3D = g["xf"][j]
				xf.origin -= org
				mm.set_instance_transform(i, xf)
				mm.set_instance_custom_data(i, g["cus"][j])
				i += 1
		var mi := MultiMeshInstance3D.new()
		mi.name = "S2W_%s_%d_%d" % [uk[1], uk[0].x, uk[0].y]
		mi.multimesh = mm
		mi.position = org
		mi.visibility_range_begin = UST
		mi.visibility_range_end = (g0["mi"] as GeometryInstance3D).visibility_range_end
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(mi)
		for k in ust[uk]:
			for uzak in [true, false]:
				var a := [k[0], k[1], uzak]
				if _g.has(a) and _g[a].has("mi"):
					var c: MultiMeshInstance3D = _g[a]["mi"]
					c.visibility_parent = c.get_path_to(mi)
	return true


# ------------------------------------------------------------------ malzeme: gece ışığı + yıkıkta boya
static var _mat := {}


## tek başına duran modelde (yıkık / çöken bina) boya: aynı malzemenin boya numaralı kopyası, numara başına bir kez
static func boyali(m: Material, b: Color) -> Material:
	if not (m is ShaderMaterial) or not String(m.resource_name) in ["S2_siva", "S2_bez"]:
		return m
	var k := "%s|%d|%d" % [m.resource_name, roundi(b.r), roundi(b.g)]
	if not _mat.has(k):
		var c: ShaderMaterial = m.duplicate()
		c.set_shader_parameter("boya_sabit", Vector4(b.r, b.g, 0, 1))
		_mat[k] = c
	return _mat[k]


func _gece_kur() -> void:
	var t := Timer.new()
	t.wait_time = 2.0
	t.autostart = true
	root.add_child(t)
	var ms: Array = [load(DIR + "S2_parca.tres")]
	var yak := func() -> void:
		if Game.world == null or Game.world.env == null:
			return
		var tod: float = Game.world.env.time_of_day
		var g := clampf(1.0 - smoothstep(0.22, 0.3, tod) + smoothstep(0.72, 0.8, tod), 0.0, 1.0)
		for m in ms:
			(m as ShaderMaterial).set_shader_parameter("gece", g)
	t.timeout.connect(yak)
	yak.call()


## uzak görünüş (köy akışla kurulmadan önce): kanyon halkası + Kazekage binası
static func uzak(parent: Node3D, v: Dictionary) -> void:
	var n := Node3D.new()
	n.name = "SiluetBL_suna"
	parent.add_child(n)
	var c := Vector3(float(v["x"]), 0, -float(v["y"]))
	n.position = Vector3(c.x, Game.terrain_height(c.x, c.z), c.z)
	for e in [["s2_kanyon", Vector3.ZERO], ["s2_kazekage", Vector3(0, 0, -66.0)]]:
		var s: Node3D = (load(DIR + String(e[0]) + ".glb") as PackedScene).instantiate()
		for mi in s.find_children("*", "MeshInstance3D", true, false):
			if e[0] == "s2_kazekage" and not String(mi.name).begins_with("uzak"):
				continue
			var m2 := MeshInstance3D.new()
			m2.mesh = mi.mesh
			m2.position = e[1]
			m2.visibility_range_begin = 4600.0
			m2.visibility_range_end = 11000.0
			m2.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			n.add_child(m2)
		s.free()
