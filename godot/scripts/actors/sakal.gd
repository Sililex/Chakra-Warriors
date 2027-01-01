extends RefCounted
## Sakal ve bıyık (2027-01-01, oyuncu isteği). Modeller plan/blender/sakal/sakal.py -> data/sakal.json: her köşe yüz derisinin hangi
## üçgenine bağlı olduğunu bilir; kişinin yüz şekli (kaydırıcılar) ve ifade / konuşma kaymaları o üçgenden alınır. Renk saç rengi.
## look["beard"]: TUR anahtarı ("yok" = temiz). Eski kayıt / köylü tarifi true verirse kişiye göre sabit bir tür seçilir.

const DOSYA := "res://data/sakal.json"
const TUR := {"yok": "Yok", "kirli": "Kirli sakal", "biyik": "Bıyık", "sarkik": "Sarkık bıyık", "keci": "Keçi sakalı", "sivri": "Sivri sakal",
	"favori": "Çene sakalı", "kisa": "Kısa sakal", "uzun": "Uzun sakal", "usta": "Burma bıyık"}
const GENC := ["kirli", "kirli", "biyik", "keci", "favori", "kisa", "usta"]
const YASLI := ["uzun", "uzun", "sivri", "sarkik", "kisa", "usta", "biyik"]
## yüzün altını örtmeyen yüz eşyaları: bunlarda sakal görünür, ötekilerin altında kalır
const ACIK := ["", "yok", "goggles", "megane", "yuvarlak_gozluk", "gozluk_yarim", "koruyucu_gozluk", "tek_mercek", "goz_bandi", "fuin_gantai", "katame_hotai", "savas_boyasi", "vizor"]

static var _v := {}
static var _kilit := Mutex.new()
static var _doku: ImageTexture


static func _veri(tur: String) -> Dictionary:
	_kilit.lock()
	if _v.is_empty():
		var j = JSON.parse_string(FileAccess.get_file_as_string(DOSYA))
		if j is Dictionary:
			for k in j["s"]:
				var d: Dictionary = j["s"][k]
				var f := func(n: String) -> PackedByteArray: return Marshalls.base64_to_raw(String(d[n]))
				var v: PackedFloat32Array = f.call("v").to_float32_array()
				var n: PackedFloat32Array = f.call("n").to_float32_array()
				var u: PackedFloat32Array = f.call("uv").to_float32_array()
				var vv := PackedVector3Array()
				var nn := PackedVector3Array()
				var uu := PackedVector2Array()
				for i in v.size() / 3:
					vv.append(Vector3(v[i * 3], v[i * 3 + 1], v[i * 3 + 2]))
					nn.append(Vector3(n[i * 3], n[i * 3 + 1], n[i * 3 + 2]))
					uu.append(Vector2(u[i * 2], u[i * 2 + 1]))
				_v[k] = {"v": vv, "n": nn, "uv": uu, "i": f.call("i").to_int32_array(), "bi": f.call("bi").to_int32_array(), "bw": f.call("bw").to_float32_array()}
		else:
			_v["yok"] = {}
	_kilit.unlock()
	return _v.get(tur, {})


## kişinin sakalı; true / false (eski tarif) burada adına çevrilir ve görünüşe yazılır
static func sec(look: Dictionary) -> String:
	var b = look.get("beard", "yok")
	if b is bool:
		if b:
			var l: Array = YASLI if look.get("face_mark") == "kırışık" or float(look.get("old", 0.0)) > 0.4 or float(look.get("years", 0.0)) >= 50.0 else GENC
			b = l[absi(hash("%s|%s" % [str(look.get("vr", "")), str(look.get("age_seed", ""))])) % l.size()]
		else:
			b = "yok"
		look["beard"] = b
	return String(b) if b != null else "yok"


## sakal saçtan koyu çıkar (açık / kızıl renkte bıyık dudağa karışmasın); kirli sakal ince olduğundan daha da koyu
static func renk(look: Dictionary) -> Color:
	var c: Color = look.get("hair", Color(0.1, 0.08, 0.06))
	return c.darkened(0.6 if sec(look) == "kirli" else 0.26)


static func gorunur(look: Dictionary) -> bool:
	if look.get("gender", "m") != "m" or not sec(look) in TUR or sec(look) == "yok":
		return false
	if look.get("age", "adult") in ["child", "teen"] and not look.get("sakal_onizle", false):
		return false
	var fs = look.get("face_style")
	return fs == null or String(fs) in ACIK


## yüz parçası (vroid_face.build_face çıktısı) üstüne sakal ağı; aynı yüzü paylaşanlar aynı ağı kullanır
static func ag(fd: Dictionary, tur: String) -> ArrayMesh:
	var d := _veri(tur)
	if d.is_empty() or not fd.has("arrs"):
		return null
	var yuz: Mesh = fd["mesh"]
	var ad := "sakal_" + tur
	if yuz.has_meta(ad):
		return yuz.get_meta(ad)
	var si := -1
	for k in fd["mats"].size():
		if fd["mats"][k] and String(fd["mats"][k].resource_name).contains("Face_00_SKIN"):
			si = k
	if si < 0:
		return null
	var b0: PackedVector3Array = fd["arrs"][si][Mesh.ARRAY_VERTEX]
	var b1: PackedVector3Array = preload("res://scripts/core/mesh_arr.gd").get_arrays(yuz, si)[Mesh.ARRAY_VERTEX]
	var bi: PackedInt32Array = d["bi"]
	var bw: PackedFloat32Array = d["bw"]
	var vv: PackedVector3Array = (d["v"] as PackedVector3Array).duplicate()
	var n := vv.size()
	for k in n:
		for c in 3:
			var q := bi[k * 3 + c]
			vv[k] += (b1[q] - b0[q]) * bw[k * 3 + c]
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = vv
	a[Mesh.ARRAY_NORMAL] = (d["n"] as PackedVector3Array).duplicate()
	a[Mesh.ARRAY_TEX_UV] = (d["uv"] as PackedVector2Array).duplicate()
	a[Mesh.ARRAY_INDEX] = (d["i"] as PackedInt32Array).duplicate()
	for c in 4:   # ifade şekilleri derinin aynı üçgeninden
		var src = fd["arrs"][si][Mesh.ARRAY_CUSTOM0 + c]
		if not src is PackedByteArray or (src as PackedByteArray).size() < b0.size() * 8:
			continue
		var s: PackedByteArray = src
		var o := PackedByteArray()
		o.resize(n * 8)
		for k in n:
			for e in 4:
				var t := 0.0
				for m in 3:
					t += s.decode_half(bi[k * 3 + m] * 8 + e * 2) * bw[k * 3 + m]
				o.encode_half(k * 8 + e * 2, t)
		a[Mesh.ARRAY_CUSTOM0 + c] = o
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, preload("res://scripts/actors/vroid_face.gd").sekil_bayrak(a))
	yuz.set_meta(ad, am)
	return am


## kıl dokusu: boyuna ince teller, kökte koyu (renk malzemede)
static func doku() -> ImageTexture:
	_kilit.lock()
	if _doku == null:
		var im := Image.create(64, 32, false, Image.FORMAT_L8)
		var r := RandomNumberGenerator.new()
		r.seed = 11
		var tel := PackedFloat32Array()
		for x in 64:
			tel.append(r.randf_range(-0.10, 0.10) + 0.06 * sin(x * TAU / 16.0))
		for y in 32:
			for x in 64:
				var g := clampf(0.36 + 0.14 * sin(y / 31.0 * PI) + tel[x], 0.0, 1.0)
				im.set_pixel(x, y, Color(g, g, g))
		im.generate_mipmaps()
		_doku = ImageTexture.create_from_image(im)
	_kilit.unlock()
	return _doku
