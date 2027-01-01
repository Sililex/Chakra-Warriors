extends Node3D
## ÜLKELER PARSEL PARSEL (2026-12-20): karanın TAMAMI 1120 m'lik tasarlanmış kareler. Veri plan/parsel.py çıktısı (data/world/parsel):
## parsel.json (kare listesi, dere, göl, dosya yeri) + kare_XX.bin (sıkıştırılmış kareler: yükseklik, zemin maskesi, eşya). Kareler oyuncuya
## yaklaştıkça iş parçacığında açılır; ekran kartında HAVUZ kadar kare durur (shaders/world_height.gdshaderinc par_*), uzakta aynı yer şeklinin
## 32 m'lik kaba hali görünür. Ağaçlar: uzakta 280 m'lik blok başına kart, yakında tam model.
const DIR := "res://data/world/parsel/"
const M := preload("res://scripts/world/manzara.gd")
const BLOK := 280.0
const HUCRE := 112.0
const AGAC := ["flora_", "tree_", "pine_", "willow_", "momiji_", "birch_", "palm_", "date_", "dead_", "mangrove_", "reed_bed", "bush_", "gc_"]
const KDIR := ["nature", "flora", "common", "rural", "konoha", "common2", "landmarks", "tani2", "kusa2", "oto2", "yu2", "shimo2", "taki2", "nami2", "uzushio2",
	"tetsu2", "iwa2", "ame2", "kumo2", "kiri2", "suna2", "ozel2", "villages/kumo", "villages/kiri", "villages/nami", "villages/uzushio", "villages/taki", "villages/kusa", "villages/shimo", "villages/yu", "villages/oto", "villages/tani"]

const HAVUZ := 100          # ekran kartında aynı anda duran kare
const HAVUZ_UZ := 4600.0    # bu uzaklığa kadar kareler tam çözünürlükte
const ACIK_EN := 240        # bellekte açık tutulan en çok kare

static var info := {}
static var izg := {}            # Vector2i -> kare sırası
static var tex_h: Texture2DArray
static var tex_m: Texture2DArray
static var tex_i: ImageTexture
static var _ix: Image
static var _x0 := 0.0
static var _z0 := 0.0
static var _bo := 0.0
static var _rs := 4.0
static var _n := 0
static var _gw := 0
static var _acik := {}          # kare sırası -> {h, m, e, t}
static var _kat := {}           # kare sırası -> ekran kartı katmanı
static var _bos: Array[int] = []
static var _isle := {}          # kare sırası -> WorkerThreadPool görevi
static var _kilit := Mutex.new()
static var _cpp: RefCounted = null


static func kur(_g) -> void:
	info = {}
	izg.clear()
	_acik.clear()
	_kat.clear()
	_bos.clear()
	_cpp = null
	if OS.get_environment("NO_PAR") != "" or not FileAccess.file_exists(DIR + "parsel.json"):
		return
	info = JSON.parse_string(FileAccess.get_file_as_string(DIR + "parsel.json"))
	_n = int(info["n"])
	_rs = float(info["res"])
	_bo = float(info["boyut"])
	_x0 = float(info["x0"])
	_z0 = float(info["z0"])
	_gw = int(info["gw"])
	for i in (info["kare"] as Array).size():
		var k: Array = info["kare"][i]["k"]
		izg[Vector2i(int(k[0]), int(k[1]))] = i
	_ix = Image.create_empty(_gw, int(info["gh"]), false, Image.FORMAT_R8)
	tex_i = ImageTexture.create_from_image(_ix)
	var hi: Array[Image] = []
	var mi: Array[Image] = []
	var h0 := Image.create_empty(_n, _n, false, Image.FORMAT_RF)
	var m0 := Image.create_empty(_n, _n, false, Image.FORMAT_RGBA8)
	for j in HAVUZ:
		hi.append(h0)
		mi.append(m0)
		_bos.append(HAVUZ - 1 - j)
	tex_h = Texture2DArray.new()
	tex_h.create_from_images(hi)
	tex_m = Texture2DArray.new()
	tex_m.create_from_images(mi)


## C++ arazi kurulunca: karelerin yeri + o ana dek açılmış yükseklikler
static func yerli(t: RefCounted) -> void:
	_cpp = null
	if izg.is_empty() or not t.has_method("par_kur"):
		return
	var v := PackedByteArray()
	v.resize(_gw * int(info["gh"]))
	for k in izg:
		v[k.y * _gw + k.x] = 1
	t.par_kur(_x0, _z0, _bo, _rs, _n, _gw, int(info["gh"]), v)
	_cpp = t
	for i in _acik:
		t.par_ver(_hucre(i), _acik[i]["h"])


static func _hucre(i: int) -> int:
	var k: Array = info["kare"][i]["k"]
	return int(k[1]) * _gw + int(k[0])


## paketi aç (her iş parçacığından çağrılabilir)
static func _coz(i: int) -> Dictionary:
	var b: Dictionary = info["kare"][i]
	var f := FileAccess.open(DIR + "kare_%02d.bin" % int(b["f"]), FileAccess.READ)
	if f == null:
		push_error("Kare dosyası yok: %d" % int(b["f"]))
		return {}
	f.seek(int(b["o"]))
	var ham := f.get_buffer(int(b["l"])).decompress(int(b["n"]), FileAccess.COMPRESSION_DEFLATE)
	var adet := int(b["buyuk"]) + int(b["kucuk"])
	var ox := _x0 + float(b["k"][0]) * _bo
	var oz := _z0 + float(b["k"][1]) * _bo
	var r: Array = []
	if ClassDB.class_exists("CwTerrain") and ClassDB.class_has_method("CwTerrain", "par_coz"):
		r = ClassDB.class_call_static("CwTerrain", "par_coz", ham, _n, adet, ox, oz)
	if r.size() < 3:
		r = _coz_gd(ham, adet, ox, oz)
	return {"h": r[0], "m": r[1], "e": r[2], "t": Time.get_ticks_msec()}


static func _coz_gd(p: PackedByteArray, adet: int, ox: float, oz: float) -> Array:   # C++ yoksa (Android): aynı çözüm
	var nn := _n * _n
	var h := PackedFloat32Array()
	h.resize(nn)
	var ilk := 0
	for j in _n:
		var v := ilk
		for i in _n:
			var k := j * _n + i
			var z := p[k] | (p[k + nn] << 8)
			v = (v + ((z >> 1) ^ (-(z & 1)))) & 65535
			if i == 0:
				ilk = v
			h[k] = v * 0.02 - 100.0
	var m := PackedByteArray()
	m.resize(nn * 4)
	for c in 4:
		for k in nn:
			m[k * 4 + c] = p[nn * (2 + c) + k] * 17
	var e := PackedFloat32Array()
	e.resize(adet * 7)
	var q := nn * 6
	var ka := [0.0, ox - 200.0, oz - 200.0, -100.0, 0.0, 0.0]
	var kb := [1.0, 1.0 / 43.0, 1.0 / 43.0, 0.02, 0.0001, 0.0005]
	var sr := [0, 1, 3, 2, 4, 5]
	for c in 6:
		for k in adet:
			e[k * 7 + sr[c]] = ka[c] + (p[q + adet * 2 * c + k] | (p[q + adet * (2 * c + 1) + k] << 8)) * kb[c]
	for k in adet:
		e[k * 7 + 6] = float(p[q + adet * 12 + k]) - 1.0
	return [h, m, e]


static func _koy(i: int, d: Dictionary) -> void:
	if d.is_empty():
		return
	_kilit.lock()
	_acik[i] = d
	if _cpp != null:
		_cpp.par_ver(_hucre(i), d["h"])
	_kilit.unlock()


## karenin açık verisi (açık değilse hemen açar)
static func veri(i: int) -> Dictionary:
	_kilit.lock()
	var d: Dictionary = _acik.get(i, {})
	_kilit.unlock()
	if d.is_empty():
		d = _coz(i)
		_koy(i, d)
	d["t"] = Time.get_ticks_msec()
	return d


static func hazirla(x: float, z: float) -> void:
	var i: int = izg.get(Vector2i(floori((x - _x0) / _bo), floori((z - _z0) / _bo)), -1)
	if i >= 0:
		if OS.get_environment("S2D") != "":
			print("PARSEL hemen acildi ", info["kare"][i]["k"])
		veri(i)


## karenin yüksekliği (C++ yolu yokken); kare dışında NAN
static func yuk(x: float, z: float) -> float:
	if izg.is_empty():
		return NAN
	var lx := x - _x0
	var lz := z - _z0
	var k := Vector2i(floori(lx / _bo), floori(lz / _bo))
	var i: int = izg.get(k, -1)
	if i < 0:
		return NAN
	var h: PackedFloat32Array = veri(i).get("h", PackedFloat32Array())
	if h.is_empty():
		return NAN
	var fx := (lx - k.x * _bo) / _rs
	var fz := (lz - k.y * _bo) / _rs
	var a := clampi(int(fx), 0, _n - 2)
	var b := clampi(int(fz), 0, _n - 2)
	var u := clampf(fx - a, 0.0, 1.0)
	var j := b * _n + a
	return lerpf(lerpf(h[j], h[j + 1], u), lerpf(h[j + _n], h[j + _n + 1], u), clampf(fz - b, 0.0, 1.0))


## noktadaki orman payı 0..1 (kare maskesinin kırmızı kanalı): orman havası, sesi
static func orman(x: float, z: float) -> float:
	if izg.is_empty():
		return 0.0
	var k := Vector2i(floori((x - _x0) / _bo), floori((z - _z0) / _bo))
	var i: int = izg.get(k, -1)
	if i < 0:
		return 0.0
	_kilit.lock()
	var d: Dictionary = _acik.get(i, {})
	_kilit.unlock()
	var m: PackedByteArray = d.get("m", PackedByteArray())
	var j := clampi(int((z - _z0 - k.y * _bo) / _rs), 0, _n - 1) * _n + clampi(int((x - _x0 - k.x * _bo) / _rs), 0, _n - 1)
	return m[j * 4] / 255.0 if m.size() > j * 4 else 0.0


static func _kare_uz(i: int, p: Vector3) -> float:
	var k: Array = info["kare"][i]["k"]
	var ox := _x0 + float(k[0]) * _bo
	var oz := _z0 + float(k[1]) * _bo
	return Vector2(maxf(maxf(ox - p.x, p.x - ox - _bo), 0.0), maxf(maxf(oz - p.z, p.z - oz - _bo), 0.0)).length()


## her kare: yakındaki karelerin verisi iş parçacığında açılır, hazır olan ekran kartına konur, uzakta kalan çıkar
static var _tek := 0
static func havuz_adim() -> void:
	if izg.is_empty() or Game.player == null or not is_instance_valid(Game.player):
		return
	var p: Vector3 = Game.player.global_position
	var c := Vector2i(floori((p.x - _x0) / _bo), floori((p.z - _z0) / _bo))
	for i in _isle.keys():   # biten açma işleri
		if WorkerThreadPool.is_task_completed(_isle[i]):
			WorkerThreadPool.wait_for_task_completion(_isle[i])
			_isle.erase(i)
	_tek += 1
	var ist: Array = []
	for dz in range(-5, 6):
		for dx in range(-5, 6):
			var i: int = izg.get(c + Vector2i(dx, dz), -1)
			if i >= 0 and not _kat.has(i):
				var u := _kare_uz(i, p)
				if u < HAVUZ_UZ:
					ist.append([u, i])
	if not ist.is_empty():
		ist.sort_custom(func(a, b): return a[0] < b[0])
		var kon := 0
		for e in ist:
			if _acik.has(e[1]):
				if kon < (12 if float(e[0]) < 1200.0 else 1):
					kon += 1
					_karta(e[1], p)
			elif _isle.size() < 4 and not _isle.has(e[1]):
				_isle[e[1]] = WorkerThreadPool.add_task(_ac_is.bind(e[1]), float(e[0]) < 1200.0, "ülke karesi")
	if _tek % 60 == 0 and _acik.size() > ACIK_EN:
		var eski: Array = []
		for i in _acik:
			if not _kat.has(i):
				eski.append([_acik[i]["t"], i])
		eski.sort_custom(func(a, b): return a[0] < b[0])
		_kilit.lock()
		for j in mini(eski.size(), _acik.size() - ACIK_EN):
			_acik.erase(eski[j][1])
			if _cpp != null:
				_cpp.par_sil(_hucre(eski[j][1]))
		_kilit.unlock()


static func _ac_is(i: int) -> void:
	if not _acik.has(i):
		_koy(i, _coz(i))


static func _karta(i: int, p: Vector3) -> void:
	if _bos.is_empty():   # en uzaktaki kare yerini verir
		var en := -1.0
		var sil := -1
		for q in _kat:
			var u := _kare_uz(q, p)
			if u > en:
				en = u
				sil = q
		if sil < 0 or en <= _kare_uz(i, p):
			return
		_bos.append(_kat[sil])
		_kat.erase(sil)
		var ks: Array = info["kare"][sil]["k"]
		_ix.set_pixel(int(ks[0]), int(ks[1]), Color(0, 0, 0))
	var d: Dictionary = _acik[i]
	var kt: int = _bos.pop_back()
	tex_h.update_layer(Image.create_from_data(_n, _n, false, Image.FORMAT_RF, (d["h"] as PackedFloat32Array).to_byte_array()), kt)
	tex_m.update_layer(Image.create_from_data(_n, _n, false, Image.FORMAT_RGBA8, d["m"]), kt)
	_kat[i] = kt
	var k: Array = info["kare"][i]["k"]
	_ix.set_pixel(int(k[0]), int(k[1]), Color8(kt + 1, 0, 0))
	tex_i.update(_ix)


static func malzeme(mat: ShaderMaterial) -> void:
	if izg.is_empty():
		mat.set_shader_parameter("par_g", Vector4.ZERO)
		return
	mat.set_shader_parameter("par_h", tex_h)
	mat.set_shader_parameter("par_m", tex_m)
	mat.set_shader_parameter("par_ix", tex_i)
	mat.set_shader_parameter("par_g", Vector4(_x0, _z0, _bo, _rs))


## tasarlanmış karenin içinde mi (köy / korunan alanlar hariç)
static func icinde(x: float, z: float) -> bool:
	if izg.is_empty() or not izg.has(Vector2i(floori((x - _x0) / _bo), floori((z - _z0) / _bo))):
		return false
	for v in info["koy"]:
		if maxf(absf(x - float(v[0])), absf(z - float(v[1]))) < float(v[2]):
			return false
	return true


static var _yol := {}
static func yol_bul(nm: String) -> String:
	if not _yol.has(nm):
		_yol[nm] = ""
		for d in KDIR:
			if ResourceLoader.exists("res://assets/world_bl/" + d + "/" + nm + ".glb"):
				_yol[nm] = d + ":" + nm
				break
		if _yol[nm] == "":
			print("PARSEL model yok ", nm)
	return _yol[nm]


static func _bas(nm: String, l: Array) -> bool:
	for k in l:
		if nm.begins_with(k):
			return true
	return false


# ------------------------------------------------------------------ sahne
var kareler := {}       # sıra -> {kok, uzak: {blok: [MultiMeshInstance3D]}, agac: {blok: [...]}, ot: {blok: [...]}}
var yakin := {}         # [sıra, blok] -> Node3D
var otlar := {}
var _mk: Node3D         # manzara yardımcıları (ağaç / su kurucu)
var _is := false


func _ready() -> void:
	_mk = M.new()
	_mk.process_mode = Node.PROCESS_MODE_DISABLED   # set_process(false) sahneye girince geri açılıyordu: vadi ikinci kez kuruluyordu
	add_child(_mk)


func _process(_dt: float) -> void:
	havuz_adim()
	if _is or izg.is_empty() or Game.player == null or not is_instance_valid(Game.player):
		return
	_is = true
	await _adim()
	_is = false


func _uz(x0: float, z0: float, b: float, p: Vector3) -> float:
	return Vector2(maxf(maxf(x0 - p.x, p.x - x0 - b), 0.0), maxf(maxf(z0 - p.z, p.z - z0 - b), 0.0)).length()


func _adim() -> void:
	var p: Vector3 = Game.player.global_position
	var bo := float(info["boyut"])
	var c := Vector2i(floori((p.x - float(info["x0"])) / bo), floori((p.z - float(info["z0"])) / bo))
	var en := 1e9
	var sec = null
	for dz in range(-3, 4):
		for dx in range(-3, 4):
			var k := c + Vector2i(dx, dz)
			var i = izg.get(k, k)   # tasarlanmış kare yoksa ülkenin doğası (anahtar: ızgara hücresi)
			if kareler.has(i) or (i is Vector2i and not _doga_var(k)):
				continue
			var u := _uz(float(info["x0"]) + k.x * bo, float(info["z0"]) + k.y * bo, bo, p)
			if u < 2100.0 and u < en:
				en = u
				sec = i
	# dibindeki ağaç bloğu her zaman uzak arazi karesinden önce: en yakın eksik blok (ağaç 260 m, yer bitkisi 190 m)
	var ey := 1e9
	var ek: Array = []
	var ot := false
	for i in kareler:
		var d: Dictionary = kareler[i]
		for bk in d["blok"]:
			var u2 := _uz(d["x0"] + bk.x * BLOK, d["z0"] + bk.y * BLOK, BLOK, p)
			if u2 < minf(ey, 260.0) and not yakin.has([i, bk]):
				ey = u2
				ek = [i, bk]
				ot = false
			elif u2 + 60.0 < ey and u2 < 190.0 and yakin.has([i, bk]) and not otlar.has([i, bk]):
				ey = u2 + 60.0
				ek = [i, bk]
				ot = true
	if not ek.is_empty() and ey <= en:
		var d1: Dictionary = kareler[ek[0]]
		var n1 := Node3D.new()
		(d1["kok"] as Node3D).add_child(n1)
		(otlar if ot else yakin)[ek] = n1
		await _blok_kur(n1, d1["ot" if ot else "agac"].get(ek[1], {}))
		if not ot and is_instance_valid(n1):
			for m in d1["uzak"].get(ek[1], []):
				m.visible = false
		return
	if sec is Vector2i:
		await _doga_kur(sec)
	elif sec != null and _acik.has(int(sec)):   # verisi iş parçacığında açılır (havuz_adim)
		await _kare_kur(sec)
	for i in kareler.keys():
		if _uz(kareler[i]["x0"], kareler[i]["z0"], bo, p) > 2700.0:
			for q in yakin.keys():
				if is_same(q[0], i):
					yakin.erase(q)
			for q in otlar.keys():
				if is_same(q[0], i):
					otlar.erase(q)
			(kareler[i]["kok"] as Node3D).queue_free()
			Lights.bolge.erase(i)
			kareler.erase(i)
	# bloklar: yakında tam ağaç + yer bitkisi
	for i in kareler:
		var d: Dictionary = kareler[i]
		for bk in d["blok"]:
			var u2 := _uz(d["x0"] + bk.x * BLOK, d["z0"] + bk.y * BLOK, BLOK, p)
			var key := [i, bk]
			if u2 > 340.0 and yakin.has(key):
				for m in d["uzak"].get(bk, []):
					m.visible = true
				yakin[key].queue_free()
				yakin.erase(key)
			if u2 > 280.0 and otlar.has(key):
				otlar[key].queue_free()
				otlar.erase(key)
	await get_tree().create_timer(0.3).timeout


## Bu noktada tasarlanmış karenin yapısı / kayası var mı (yüklü olmasa da: plan verisinden)
static func dolu(x: float, z: float, pay := 11.0) -> bool:
	if info.is_empty():
		return false
	var bo := float(info["boyut"])
	var i = izg.get(Vector2i(floori((x - float(info["x0"])) / bo), floori((z - float(info["z0"])) / bo)))
	if i == null:
		return false
	var b: Dictionary = info["kare"][i]
	var ad: Array = info["ad"]
	var yer: PackedFloat32Array = veri(i)["e"]
	for e in int(b["buyuk"]):
		var o := e * 7
		if absf(yer[o + 1] - x) < pay and absf(yer[o + 3] - z) < pay and not _bas(String(ad[int(yer[o])]), AGAC):
			return true
	return false


static func _agac_mesh(nm: String) -> Array:
	var FB = load("res://scripts/world/flora_bl.gd")
	if not FB._cache.has(nm):
		FB._cache[nm] = FB.merge_path("res://assets/world_bl/" + yol_bul(nm).replace(":", "/") + ".glb")
	return FB._cache[nm]


func _blok_kur(kok: Node3D, gr: Dictionary) -> void:
	var t := Time.get_ticks_usec()
	for k in gr:
		var ms := _agac_mesh(k[0])
		if ms.is_empty():
			continue
		_mk._agac(kok, k[0], ms, gr[k])
		if Time.get_ticks_usec() - t > 2500:
			await get_tree().process_frame
			if not is_instance_valid(kok):
				return
			t = Time.get_ticks_usec()


static var _kit := {}
static func _kit_model(nm: String) -> Dictionary:   # köy evi takımı: tek parça "yakin" + "uzak" ağı, sıva tonu örnek verisinden
	if not _kit.has(nm):
		var d := {"y": null, "u": null, "sh": []}
		var n: Node3D = (load("res://assets/world_bl/" + yol_bul(nm).replace(":", "/") + ".glb") as PackedScene).instantiate()
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			if String(mi.name).begins_with("uzak"):
				d["u"] = mi.mesh
			else:
				d["y"] = mi.mesh
		for cs in n.find_children("*", "CollisionShape3D", true, false):
			var xf: Transform3D = cs.transform
			var q: Node = cs.get_parent()
			while q != n and q is Node3D:
				xf = (q as Node3D).transform * xf
				q = q.get_parent()
			d["sh"].append([cs.shape, xf])
		n.free()
		_kit[nm] = d
	return _kit[nm]


## şelale modelleri: suyun dibe vurduğu yer (model uzayı) ve perde genişliği
const DOKULEN := {"water_fall_l": [Vector3(0, -1, 51), 40.0], "water_fall_m": [Vector3(0, -0.5, 6), 11.0]}


## dalganın vurduğu kıyı kayaları (Crashing Waves): vuruş yeri (model uzayı, deniz yüzü) ve cephe genişliği
const DALGA := {"cw_sutun_a": [Vector3(0, 0, 8.0), 12.0], "cw_sutun_b": [Vector3(0, 0, 6.0), 9.0], "cw_sutun_c": [Vector3(0, 0, 11.0), 16.0], "cw_sutun_y": [Vector3(0, 0, 8.0), 12.0], "cw_raf": [Vector3(0, 0, -19.0), 46.0], "cw_yar": [Vector3(0, 0, 3.0), 30.0]}


## gece ışığı veren modeller: ışığın yeri (model uzayı)
const FENER := {"stone_toro": Vector3(0, 1.7, 0), "kiri_lamp": Vector3(0.6, 2.6, 0)}


func _kare_kur(i: int) -> void:
	var b: Dictionary = info["kare"][i]
	var kok := Node3D.new()
	kok.name = "Par_%d_%d" % [int(b["k"][0]), int(b["k"][1])]
	add_child(kok)
	var bo := float(info["boyut"])
	var d := {"kok": kok, "x0": float(info["x0"]) + float(b["k"][0]) * bo, "z0": float(info["z0"]) + float(b["k"][1]) * bo, "uzak": {}, "agac": {}, "ot": {}, "blok": {}}
	for s in b["dere"]:
		_mk._su(kok, {"su": s})
	for g in b["gol"]:
		_mk._su(kok, {"gol": g})
	load("res://scripts/world/orman_isik.gd").kur(kok, b.get("isik", []))
	for s in b.get("sis", []):
		Waterfalls.sis(kok, s)
	var ad: Array = info["ad"]
	var nb := int(b["buyuk"])
	var yer: PackedFloat32Array = veri(i)["e"]
	var top := nb + int(b["kucuk"])
	var t := Time.get_ticks_usec()
	var kart := {}
	var kit := {}
	var VB = load("res://scripts/world/villages_bl.gd")
	var fener := PackedVector3Array()
	for e in top:
		var o := e * 7
		var nm: String = ad[int(yer[o])]
		var ky := yol_bul(nm)
		if ky == "":
			continue
		var pos := Vector3(yer[o + 1], yer[o + 2], yer[o + 3])
		if _yarikta(pos.x, pos.z):
			continue
		var xf := Transform3D(Basis(Vector3.UP, yer[o + 4]).scaled(Vector3.ONE * yer[o + 5]), pos)
		var bk := Vector2i(clampi(floori((pos.x - d["x0"]) / BLOK), 0, 3), clampi(floori((pos.z - d["z0"]) / BLOK), 0, 3))
		if _bas(nm, AGAC):
			d["blok"][bk] = true
			var h: Dictionary = d["agac" if e < nb else "ot"]
			if not h.has(bk):
				h[bk] = {}
			var hk := [nm, floori(pos.x / HUCRE), floori(pos.z / HUCRE)]
			if not h[bk].has(hk):
				h[bk][hk] = []
			h[bk][hk].append(xf)
			if e < nb:
				var kk := [nm, bk]
				if not kart.has(kk):
					kart[kk] = []
				kart[kk].append(xf)
		elif ky.get_slice(":", 0).ends_with("2") and ky.get_slice(":", 0) != "common2":
			if not kit.has(nm):
				kit[nm] = []
			kit[nm].append([xf, yer[o + 6]])
		else:
			VB._prep(ky)
			var n: Node3D = VB._inst(ky)
			kok.add_child(n)
			n.global_transform = xf
			VB._collide(kok, ky, xf)
			if FENER.has(nm):
				fener.append(xf * (FENER[nm] as Vector3))
			elif DOKULEN.has(nm):
				var dk: Array = DOKULEN[nm]
				Waterfalls.dip(kok, xf * (dk[0] as Vector3), float(dk[1]) * float(yer[o + 5]), yer[o + 4])
			elif DALGA.has(nm):
				var dg: Array = DALGA[nm]
				var dp: Vector3 = xf * (dg[0] as Vector3)
				Waterfalls.kiyi(kok, Vector3(dp.x, 0.0, dp.z), float(dg[1]) * float(yer[o + 5]), yer[o + 4] + (PI if nm == "cw_raf" else 0.0))
			for gi in n.find_children("*", "GeometryInstance3D", true, false):
				var boy: float = (gi as GeometryInstance3D).get_aabb().size.length() * float(yer[o + 5])
				gi.visibility_range_end = 300.0 if boy < 4.0 else 700.0 if boy < 12.0 else 2600.0
				gi.visibility_range_end_margin = 10.0
		if Time.get_ticks_usec() - t > 2500:
			await get_tree().process_frame
			if not is_instance_valid(kok):
				return
			t = Time.get_ticks_usec()
	for nm in kit:
		_kit_kur(kok, nm, kit[nm])
		await get_tree().process_frame
		if not is_instance_valid(kok):
			return
	await _kart_kur(d, kart)
	if not is_instance_valid(kok):
		return
	kareler[i] = d
	if not fener.is_empty():
		Lights.bolge[i] = fener
	if OS.get_environment("S2D") != "":
		print("PARSEL kuruldu %s %s %s büyük %d küçük %d kart %d takım %d" % [kok.name, b["ulke"], b["tema"], nb, top - nb, kart.size(), kit.size()])


func _kart_kur(d: Dictionary, kart: Dictionary) -> void:   # uzak ağaç kartları (280 m blok başına tek çizim)
	var kok: Node3D = d["kok"]
	var t := Time.get_ticks_usec()
	for kk in kart:
		var me: Mesh = M.uzak(kk[0])
		if me == null:
			var ms := _agac_mesh(kk[0])
			if ms.is_empty():
				continue
			me = ms[1]
		var mi := _mm(kok, me, kart[kk], [])
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visibility_range_end = 3200.0
		if not d["uzak"].has(kk[1]):
			d["uzak"][kk[1]] = []
		d["uzak"][kk[1]].append(mi)
		if Time.get_ticks_usec() - t > 2500:
			await get_tree().process_frame
			if not is_instance_valid(kok):
				return
			t = Time.get_ticks_usec()


# ------------------------------------------------------------------ yoldan uzak arazi: ülkenin kendi ağaç / kaya / ot takımı (plan/parsel.py "doga")
static var _gur: FastNoiseLite
static var _dv := {}
func _doga_var(k: Vector2i) -> bool:
	if not _dv.has(k):
		_dv[k] = false
		var bo := float(info["boyut"])
		for j in 25:
			var x := float(info["x0"]) + (k.x + (j % 5) * 0.25) * bo
			var z := float(info["z0"]) + (k.y + floori(j / 5.0) * 0.25) * bo
			if Game.terrain_height(x, z) > 2.0 and not _korunan(x, z):
				_dv[k] = true
				break
	return _dv[k]


static func _korunan(x: float, z: float) -> bool:
	if Game.konoha_bl != null:   # Konoha: orman surun dibine kadar gelir
		var s := _konoha_dis(x, z)
		if s >= 0:
			return s == 1
	for v in info.get("koru", []):
		if maxf(absf(x - float(v[0])), absf(z - float(v[1]))) < float(v[2]) + 12.0:
			return true
	return Game._man_icinde(x, z)


## Konoha çevresi: 1 = boş kalacak (köy içi, kayalık yüzü, nehir, yol, Ölüm Ormanı, kapı önü vadisi), 0 = ağaç dikilir, -1 = Konoha'dan uzak
static func _konoha_dis(x: float, z: float) -> int:
	var k = Game.konoha_bl
	var lx: float = x - k.O.x
	var lz: float = z - k.O.z
	if absf(lx) > 1660.0 or lz > 2130.0 or lz < k.CLIFF_Z + 40.0:
		return -1
	if Vector2(lx, lz).distance_to(k.WALL_C) < k.WALL_R + 34.0:
		return 1
	if absf(lx - k.DF.x) < k.DF_H + 14.0 and absf(lz - k.DF.y) < k.DF_H + 14.0:
		return 1
	if Game._man_icinde(x, z) or (absf(lz) < 1300.0 and absf(lx - k.river_x(lz)) < 30.0) or Game.wet_at(x, z) > 0.3:
		return 1
	if Game.road_dist(x, z) < 13.0 or not k._free(Rect2(lx - 3.0, lz - 3.0, 6.0, 6.0)):
		return 1
	return 0


## yol üstündeki derin yarığın (Kannabi / Tenchi köprüleri) içi: ağaç havada kalmasın
static func _yarikta(x: float, z: float) -> bool:
	for rv in Game.ravines:
		var rel: Vector2 = Vector2(x, -z) - (rv["c"] as Vector2)
		var dir: Vector2 = rv["dir"]
		if absf(rel.dot(dir)) < float(rv["hw"]) + 16.0 and absf(rel.dot(Vector2(-dir.y, dir.x))) < float(rv["len"]) * 0.5 + 10.0:
			return true
	return false


static func ulke(x: float, z: float) -> String:
	var en := 1e9
	var u := "fire"
	for c in info["ulke"]:
		var m := Vector2(x - float(c[1]), z - float(c[2])).length() / float(c[3])
		if m < en:
			en = m
			u = c[0]
	return u


## plan/parsel.py'deki orman gürültüsü (fbm 240 m + fbm 60 m)
static func _orman_gur(x: float, z: float) -> float:
	var v := 0.0
	for q in [[240.0, 71, 0.75], [60.0, 74, 0.25]]:
		var o: float = q[0]
		var s: int = q[1]
		v += float(q[2]) * (Game._wh_vn(x / o, z / o, s) * 0.55 + Game._wh_vn(x / o * 2.1 + 5.0, z / o * 2.1, s + 1) * 0.3 + Game._wh_vn(x / o * 4.3, z / o * 4.3 + 9.0, s + 2) * 0.15)
	return v


func _doga_kur(k: Vector2i) -> void:
	var bo := float(info["boyut"])
	var kok := Node3D.new()
	kok.name = "Doga_%d_%d" % [k.x, k.y]
	add_child(kok)
	var d := {"kok": kok, "x0": float(info["x0"]) + k.x * bo, "z0": float(info["z0"]) + k.y * bo, "uzak": {}, "agac": {}, "ot": {}, "blok": {}}
	if _gur == null:
		_gur = FastNoiseLite.new()
		_gur.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		_gur.seed = 7
		_gur.frequency = 1.0 / 340.0
		_gur.fractal_octaves = 3
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(k)
	var kart := {}
	var say := 0
	var kit := {}
	var t := Time.get_ticks_usec()
	var tak: Dictionary = info["doga"][ulke(d["x0"] + bo * 0.5, d["z0"] + bo * 0.5)]
	var ara := float(tak["ara"]) * 1.12
	var n := int(bo / ara)
	for e in n * n + 900:
		var agac := e < n * n
		var x: float = d["x0"] + ((e % n) + rng.randf()) * ara if agac else d["x0"] + rng.randf() * bo
		var z: float = d["z0"] + (floori(float(e) / n) + rng.randf()) * ara if agac else d["z0"] + rng.randf() * bo
		var z1 := rng.randf()
		var z2 := rng.randf()
		var z3 := rng.randf()
		if e % 100 == 0 and agac:   # ülke sınırında takım karışır
			tak = info["doga"][ulke(x + rng.randf_range(-260, 260), z + rng.randf_range(-260, 260))]
		var g := _orman_gur(x, z)   # tasarlanmış karelerle AYNI gürültü: orman kare sınırında kesilmez, öbür yanda sürer
		var es := float(tak["es"]) - 0.05
		var orman := g > es
		if agac and not orman and z1 > 0.06:
			continue
		var h := Game.terrain_height(x, z)
		if h < 2.0 or _korunan(x, z) or _yarikta(x, z):
			continue
		var eg := Vector2(Game.terrain_height(x + 4.0, z) - h, Game.terrain_height(x, z + 4.0) - h).length() / 4.0
		if eg > 1.0:
			continue
		var l: Array
		if agac:
			if not orman:
				l = tak["kenar"] if z2 < 0.5 else tak["agac"]
			else:
				l = tak["tepe"] if eg > 0.5 or _gur.get_noise_2d(x * 2.1 + 900.0, z * 2.1) > 0.3 else tak["kenar"] if g < es + 0.04 and z2 < 0.5 else tak["agac"]
		else:
			l = tak["ot"][1 if orman else 0]
		if l.is_empty():
			continue
		var nm: String = l[int(z3 * 0.999 * l.size()) if not agac or z2 > 0.6 else int(clampf(_gur.get_noise_2d(x * 3.0, z * 3.0 + 500.0) * 0.5 + 0.5, 0.0, 0.999) * l.size())]
		var s := (0.8 + z1 * 0.5) if agac else 1.1 + z1 * 0.8
		var dy := -0.35
		if "needle" in nm or "crag" in nm:
			if z1 > 0.12 or eg > 0.5:
				nm = tak["agac"][0]
			else:
				s *= 0.55
				dy = -3.0
		if yol_bul(nm) == "":
			continue
		var xf := Transform3D(Basis(Vector3.UP, z3 * TAU).scaled(Vector3.ONE * s), Vector3(x, h + (dy if agac else -0.04), z))
		if not _bas(nm, AGAC) and yol_bul(nm).get_slice(":", 0).ends_with("2"):   # kendi uzak ağı olan takım modeli (dev mantar)
			if not kit.has(nm):
				kit[nm] = []
			kit[nm].append([xf, -1.0])
			say += 1
			continue
		var bk := Vector2i(clampi(floori((x - d["x0"]) / BLOK), 0, 3), clampi(floori((z - d["z0"]) / BLOK), 0, 3))
		d["blok"][bk] = true
		var hd: Dictionary = d["agac" if agac else "ot"]
		if not hd.has(bk):
			hd[bk] = {}
		var hk := [nm, floori(x / HUCRE), floori(z / HUCRE)]
		if not hd[bk].has(hk):
			hd[bk][hk] = []
		hd[bk][hk].append(xf)
		say += 1
		if agac:
			if not kart.has([nm, bk]):
				kart[[nm, bk]] = []
			kart[[nm, bk]].append(xf)
		if Time.get_ticks_usec() - t > 2000:
			await get_tree().process_frame
			if not is_instance_valid(kok):
				return
			t = Time.get_ticks_usec()
	for nm in kit:
		_kit_kur(kok, nm, kit[nm])
	await _kart_kur(d, kart)
	if not is_instance_valid(kok):
		return
	kareler[k] = d
	if OS.get_environment("S2D") != "":
		print("DOGA kuruldu %s %d parça" % [kok.name, say])


func _mm(kok: Node3D, me: Mesh, xfs: Array, cus: Array) -> MultiMeshInstance3D:
	var o: Vector3 = (xfs[0] as Transform3D).origin
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = not cus.is_empty()
	mm.mesh = me
	mm.instance_count = xfs.size()
	for i in xfs.size():
		var x: Transform3D = xfs[i]
		x.origin -= o
		mm.set_instance_transform(i, x)
		if not cus.is_empty():
			mm.set_instance_custom_data(i, cus[i])
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	kok.add_child(mi)
	mi.global_position = o
	return mi


func _kit_kur(kok: Node3D, nm: String, l: Array) -> void:
	var d := _kit_model(nm)
	if d["y"] == null:
		return
	var gr := {}   # yerleşim kümeleri ayrı düğüm (görünme sınırı merkezden ölçülür)
	for e in l:
		var k := Vector2i(floori(e[0].origin.x / 160.0), floori(e[0].origin.z / 160.0))
		if not gr.has(k):
			gr[k] = [[], []]
		gr[k][0].append(e[0])
		gr[k][1].append(Color(0, maxf(e[1], 0.0), 0, 1))
	for k in gr:
		var y := _mm(kok, d["y"], gr[k][0], gr[k][1])
		if d["u"] != null:
			y.visibility_range_end = 260.0
			var u := _mm(kok, d["u"], gr[k][0], gr[k][1])
			u.visibility_range_begin = 260.0
			u.visibility_range_end = 2600.0
			u.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else:
			y.visibility_range_end = 2600.0
	var body := StaticBody3D.new()
	body.collision_layer = 1
	kok.add_child(body)
	for e in l:
		for s in d["sh"]:
			var cs := CollisionShape3D.new()
			cs.shape = s[0]
			body.add_child(cs)
			cs.global_transform = e[0] * (s[1] as Transform3D)
