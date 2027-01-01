extends RefCounted
## VRoid Studio'nun yüz / göz / kaş / burun / ağız / kulak özelleştirmesi oyunun içinde (2026-12-13).
## Kaynak: VRoid'in kendi verisi (data.unity3d): poz setindeki her kaydırıcının kemik kaymaları yüz ağına uygulanıp
## "1 birim kaydırıcı = köşe başına kayma" alanı olarak önceden çıkarıldı (_tmp/vroidx/face). Kaydırıcılar doğrusal toplanır
## (gerçek kemik hesabıyla fark: gerçek değerlerde ≤0.2 mm). Şablon yüz VR_F1 (kullanıcının 1.vrm'i): onun kendi değerleri
## "b" olarak dosyada; yeni yüz = şablon + Σ (değer - b) × alan.
## look["vr"] = {"p": {Kategori: parça adı}, "s": {kaydırıcı: değer (elle)}, "b": {beden ayarı: -1..1}}

const MeshArr := preload("res://scripts/core/mesh_arr.gd")
const BIN := "res://data/vroid_face.bin"
const CAT := "res://data/vroid_face_cat.json"
const TEX_DIR := "res://assets/vroid_face/%s.png"
const TEMPLATE := "VR_F1"

static var _sl := {}          # kaydırıcı -> [şablon değeri, köşe no'ları, kaymalar]
static var _key2i := {}       # şablon köşe konumu (10 µm) -> glTF köşe no
static var _cat := {}
static var _tex := {}
static var _faces := {}       # değer anahtarı -> kurulmuş yüz (paylaşılır)
static var _n := 0            # glTF köşe sayısı (dikişteki aynı konumlu köşeler anahtarda birleşir)


static func _load() -> void:
	if not _sl.is_empty():
		return
	var f = FileAccess.open(BIN, FileAccess.READ)
	if f == null:
		return
	var hl := f.get_32()
	var hdr: Dictionary = JSON.parse_string(f.get_buffer(hl).get_string_from_utf8())
	var n := int(hdr["n"])
	_n = n
	var g := f.get_buffer(n * 12).to_float32_array()
	for i in n:
		_key2i[_vkey(Vector3(g[i * 3], g[i * 3 + 1], g[i * 3 + 2]))] = i
	f.get_buffer(n * 8)   # UV (eşleme denetimi için; burada gerekmez)
	for s in hdr["sliders"]:
		var c := int(s["c"])
		var idx := f.get_buffer(c * 4).to_int32_array()
		var dd := f.get_buffer(c * 12).to_float32_array()
		var dv := PackedVector3Array()
		dv.resize(c)
		for i in c:
			dv[i] = Vector3(dd[i * 3], dd[i * 3 + 1], dd[i * 3 + 2])
		_sl[String(s["k"])] = [float(s["b"]), idx, dv]


static func _vkey(v: Vector3) -> Vector3i:
	return Vector3i(roundi(v.x * 100000.0), roundi(v.y * 100000.0), roundi(v.z * 100000.0))


## şablon yüzün (donör ağı) köşesi -> glTF köşe no (-1: bulunamadı)
static func gidx(v: Vector3) -> int:
	_load()
	return int(_key2i.get(_vkey(v), -1))


static func cat() -> Dictionary:
	if _cat.is_empty():
		var t = FileAccess.get_file_as_string(CAT)
		_cat = JSON.parse_string(t) if t != "" else {}
		if _cat.has("sets"):
			var yt: Dictionary = load("res://scripts/actors/vroid_hair.gd").yeni().get("takim", {})
			for k in yt:
				_cat["sets"]["HairSet"][k] = (yt[k] as Array).map(func(x): return "Hair/N00/" + String(x))
	return _cat


## kategorideki parça adları (sıralı; "Default" / "Preset_*" başa)
static func parts(c: String) -> Array:
	var d: Dictionary = cat().get("parts", {}).get(c, {})
	var ks: Array = d.keys()
	ks.sort_custom(func(a, b):
		var pa = 0 if String(a) == "Default" else (1 if String(a).begins_with("Preset") else 2)
		var pb = 0 if String(b) == "Default" else (1 if String(b).begins_with("Preset") else 2)
		return pa < pb if pa != pb else String(a) < String(b))
	return ks


static func part(c: String, nm: String) -> Dictionary:
	return cat().get("parts", {}).get(c, {}).get(nm, {})


static func tex(c: String, nm: String) -> Texture2D:
	var t = String(part(c, nm).get("t", ""))
	if t == "":
		return null
	if not _tex.has(t):
		var p = TEX_DIR % t
		_tex[t] = load(p) if ResourceLoader.exists(p) else null
	return _tex[t]


## hazır takımlar: "FaceSet" / "EyeSet" / "EyeballSet" / "HairSet" -> {ad: [parça yolları]}
static func sets(kind: String) -> Dictionary:
	return cat().get("sets", {}).get(kind, {})


## takımın parçalarını look.vr.p'ye yazar ("Face/Iris/N00/108" -> p.Iris = "108")
static func apply_set(vr: Dictionary, kind: String, nm: String) -> void:
	var p: Dictionary = vr.get("p", {})
	for path in sets(kind).get(nm, []):
		var bits = String(path).split("/")
		if bits.size() >= 4 and bits[0] in ["Face", "Overlay"]:
			p[bits[1]] = bits[bits.size() - 1]
	vr["p"] = p


## saç takımı -> "vh:Front/001+Back/103"
static func hair_set(nm: String) -> String:
	var ks := []
	for path in sets("HairSet").get(nm, []):
		var s = String(path).replace("Hair/N00/", "")
		if not s.begins_with("Base/") and cat_has_hair(s):   # havada asılı çizim düzlemi tutamları veriden silindi (2026-12-13): o parça yoksa atla
			ks.append(s)
	return "vh:" + "+".join(ks) if not ks.is_empty() else "kel"


static func cat_has_hair(k: String) -> bool:
	return load("res://scripts/actors/vroid_hair.gd").data().has(k)


const SLIDER_CATS := ["FaceShape", "Nose", "Ear", "EyeSurrounding", "Eyebrow", "Iris"]


## parçalardan + elle ayardan son kaydırıcı değerleri
static func values(vr: Dictionary) -> Dictionary:
	var v := {}
	var p: Dictionary = vr.get("p", {})
	for c in SLIDER_CATS:
		if p.has(c):
			var s: Dictionary = part(c, String(p[c])).get("s", {})
			for k in s:
				v[k] = float(v.get(k, 0.0)) + float(s[k])
	var o: Dictionary = vr.get("s", {})
	for k in o:
		v[k] = float(o[k])
	return v


## şablon yüz (donör parçası: mesh/mats/gi/hb) + değerler -> yeni yüz (önbellekli, herkes paylaşır)
static func build_face(base: Dictionary, vals: Dictionary) -> Dictionary:
	_load()
	if _sl.is_empty() or not base.has("gi") or not base.has("arrs"):
		return base
	var keys := vals.keys()
	keys.sort()
	var vk := ""
	for k in keys:
		if absf(float(vals[k])) > 0.0005:
			vk += "%s=%.3f;" % [k, float(vals[k])]
	if _faces.has(vk):
		return _faces[vk]
	var t0 := Time.get_ticks_usec()
	var n := _n
	var dlt := PackedVector3Array()
	dlt.resize(n)
	for k in _sl:
		var w = float(vals.get(k, 0.0)) - float(_sl[k][0])
		if absf(w) < 0.0001:
			continue
		var idx: PackedInt32Array = _sl[k][1]
		var dv: PackedVector3Array = _sl[k][2]
		for j in idx.size():
			dlt[idx[j]] += dv[j] * w
	var hb: Basis = (base["hb"] as Transform3D).basis
	var src: ArrayMesh = base["mesh"]
	var am := ArrayMesh.new()
	var aabb := AABB()
	var first := true
	var iris := AABB()
	var iris_c: Array = base.get("iris_c", [])
	for si in src.get_surface_count():
		var a: Array = (base["arrs"][si] as Array).duplicate()
		var vv: PackedVector3Array = (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).duplicate()
		var gi: PackedInt32Array = base["gi"][si]
		for k in vv.size():
			if gi[k] >= 0:
				vv[k] += hb * dlt[gi[k]]
		a[Mesh.ARRAY_VERTEX] = vv
		_kapak_uydur(base, si, a, dlt)
		_cene_alti(base, si, a)
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, sekil_bayrak(a))
		MeshArr.ilistir(am, si, a)
		for q in vv:
			if first:
				aabb = AABB(q, Vector3.ZERO)
				first = false
			else:
				aabb = aabb.expand(q)
		var mat: Material = base["mats"][si]
		if mat and String(mat.resource_name).contains("EyeIris"):
			iris = AABB(vv[0], Vector3.ZERO)
			for q in vv:
				iris = iris.expand(q)
			var cx := iris.get_center().x
			var bx := [[1e9, -1e9, 1e9, -1e9, 0.0, 0], [1e9, -1e9, 1e9, -1e9, 0.0, 0]]
			var uvs = a[Mesh.ARRAY_TEX_UV]
			var ub := [Rect2(), Rect2()]
			var uf := [true, true]
			for vi in vv.size():
				var q: Vector3 = vv[vi]
				var sd = 0 if q.x < cx else 1
				bx[sd][0] = minf(bx[sd][0], q.x); bx[sd][1] = maxf(bx[sd][1], q.x)
				bx[sd][2] = minf(bx[sd][2], q.y); bx[sd][3] = maxf(bx[sd][3], q.y)
				bx[sd][4] += q.z; bx[sd][5] += 1
				if uvs != null:
					if uf[sd]:
						ub[sd] = Rect2(uvs[vi], Vector2.ZERO); uf[sd] = false
					else:
						ub[sd] = (ub[sd] as Rect2).expand(uvs[vi])
			if bx[0][5] > 0 and bx[1][5] > 0:
				iris_c = [Vector3((bx[0][0] + bx[0][1]) * 0.5, (bx[0][2] + bx[0][3]) * 0.5, bx[0][4] / bx[0][5]),
					Vector3((bx[1][0] + bx[1][1]) * 0.5, (bx[1][2] + bx[1][3]) * 0.5, bx[1][4] / bx[1][5]),
					(bx[0][1] - bx[0][0]) * 0.5, (bx[0][3] - bx[0][2]) * 0.5, ub[0], ub[1]]
	if base["mesh"].has_meta("sekil"):
		am.set_meta("sekil", true)
	var out := {"mesh": am, "mats": base["mats"], "aabb": aabb, "iris": iris, "iris_c": iris_c, "gi": base["gi"], "hb": base["hb"], "arrs": base["arrs"], "vroid": true}
	if OS.has_environment("VR_PROF"):
		print("VRFACE kurulum %.1f ms (kaydırıcı dahil %d yüz önbellekte)" % [(Time.get_ticks_usec() - t0) / 1000.0, _faces.size() + 1])
	if _faces.size() > 96:
		_faces.clear()   # modeller kendi ağlarını tutar; önbellek yalnız tekrar eden yüzler için
	_faces[vk] = out
	return out


## Çene altı (2026-12-27, oyuncu görüntüsü "boyun boş"): yüz ağının alt kenarı açıktır ve şablon yüzde boyna tam oturur. Çeneyi
## kaldıran / öne iten kaydırıcılar (Çene Çizgisi, Çene Ucu...) o kenarı da götürünce boyunla arada delik kalıyordu. Kenardan
## şablondaki yerine, oradan boynun içine inen ten şeridi eklenir: çene şekli aynı kalır, altı kapanır.
static var _kenar := {}       # yüzey -> alt kenarın çiftleri [a, b] (üçgen yönünde)
static func _alt_kenar(base: Dictionary, si: int) -> PackedInt32Array:
	var ky := "%d_%d" % [(base["mesh"] as Mesh).get_instance_id(), si]
	if _kenar.has(ky):
		return _kenar[ky]
	var a: Array = base["arrs"][si]
	var vv: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var hbi: Transform3D = (base["hb"] as Transform3D).affine_inverse()
	var no := {}
	var kn := PackedInt32Array()
	kn.resize(vv.size())
	for i in vv.size():
		var k := _vkey(vv[i])
		if not no.has(k):
			no[k] = no.size()
		kn[i] = no[k]
	var say := {}
	for t in range(0, ix.size(), 3):
		for e in 3:
			var p := kn[ix[t + e]]
			var q := kn[ix[t + (e + 1) % 3]]
			var ek := Vector2i(mini(p, q), maxi(p, q))
			if say.has(ek):
				say[ek] = []
			else:
				say[ek] = [ix[t + e], ix[t + (e + 1) % 3]]
	# açık kenarları bağlı parçalara ayır: alt kenar en geniş parçadır (göz ve ağız delikleri küçük)
	var kom := {}
	for ek in say:
		if not (say[ek] as Array).is_empty():
			for u in [ek.x, ek.y]:
				if not kom.has(u):
					kom[u] = []
				kom[u].append(ek)
	var gor := {}
	var en := []
	var en_g := 0.0
	for u0 in kom:
		if gor.has(u0):
			continue
		var yig := [u0]
		gor[u0] = true
		var ks := {}
		var kutu := AABB(hbi * vv[say[kom[u0][0]][0]], Vector3.ZERO)
		while not yig.is_empty():
			var u: int = yig.pop_back()
			for ek in kom[u]:
				ks[ek] = true
				kutu = kutu.expand(hbi * vv[say[ek][0]])
				for w in [ek.x, ek.y]:
					if not gor.has(w):
						gor[w] = true
						yig.append(w)
		if OS.has_environment("VR_KENAR"):
			print("KENAR yuzey %d parca %d kenar, kutu %s" % [si, ks.size(), kutu])
		if kutu.size.x > en_g:
			en_g = kutu.size.x
			en = ks.keys()
	var out := PackedInt32Array()
	if en_g > 0.12:   # yalnız ten yüzeyi (kirpik, göz çevresi parçaları dar)
		for ek in en:
			if maxf((hbi * vv[say[ek][0]]).y, (hbi * vv[say[ek][1]]).y) > 1.45:
				continue   # kulak üstü ve alın: saçın altında
			out.append(say[ek][0])
			out.append(say[ek][1])
	_kenar[ky] = out
	return out


static func _cene_alti(base: Dictionary, si: int, a: Array) -> void:
	var ed := _alt_kenar(base, si)
	if ed.is_empty():
		return
	var hb: Transform3D = base["hb"]
	var hbi := hb.affine_inverse()
	var vb: PackedVector3Array = base["arrs"][si][Mesh.ARRAY_VERTEX]
	var n := vb.size()
	var ks := PackedInt32Array()   # şeridin kopyaladığı köşeler: önce kaymış kenar, sonra şablondaki yeri, sonra boynun içi
	var yeni := {}
	for i in ed:
		if not yeni.has(i):
			yeni[i] = ks.size()
			ks.append(i)
	var m := ks.size()
	var eski: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var ek := PackedVector3Array()
	for i in ks:
		ek.append(eski[i])
	for i in ks:
		ek.append(vb[i])
	for i in ks:
		var g := hbi * vb[i]
		var ic := Vector3(-g.x, 0.0, -0.012 - g.z)
		ek.append(hb * (g + ic.limit_length(0.012) + Vector3(0, -0.004, 0)))
	for c in Mesh.ARRAY_MAX:   # öteki veriler (UV, normal, konuşma şekli) kenar köşesinden aynen
		if c == Mesh.ARRAY_INDEX or c == Mesh.ARRAY_VERTEX or a[c] == null:
			continue
		var kay = a[c]
		var adim: int = kay.size() / n
		if adim < 1:
			continue
		var d = kay.duplicate()
		for kat in 3:
			for i in ks:
				for z in adim:
					d.append(kay[i * adim + z])
		a[c] = d
	var tum := eski.duplicate()
	tum.append_array(ek)
	a[Mesh.ARRAY_VERTEX] = tum
	var ix: PackedInt32Array = (a[Mesh.ARRAY_INDEX] as PackedInt32Array).duplicate()
	for e in range(0, ed.size(), 2):
		var p: int = n + int(yeni[ed[e]])
		var q: int = n + int(yeni[ed[e + 1]])
		for kat in 2:   # iki yüzlü: nereden bakılırsa bakılsın dolu
			var p0 := p + kat * m
			var q0 := q + kat * m
			ix.append_array(PackedInt32Array([q0, p0, p0 + m, q0, p0 + m, q0 + m, p0, q0, p0 + m, q0, q0 + m, p0 + m]))
	a[Mesh.ARRAY_INDEX] = ix


# ------------------------------------------------------------------ yaratıcı
## [etiket, artı yön kaydırıcısı, eksi yön kaydırıcısı ("" = tek yönlü)]
const GROUPS := {
	"Yüz": [["Yüz Hattı", "facelineDown", "facelineUp"], ["Yüz Derinliği", "facelineForward", "facelineBackward"], ["Çene Kemiği", "mandibleSize", ""],
		["Çene İnceliği", "chinSlim", ""], ["Çene Ucu Yüksekliği", "chinUp", "chinDown"], ["Sivri Çene", "chinSharp", "chinRound"], ["Çene Yuvarlaklığı", "chinRoundness", ""],
		["Tombul Yanak", "chinFullCheeked", ""], ["Çene Öne", "chinJawForward", "chinJawBackward"], ["Alın", "sinciputUp", "sinciputDown"],
		["Erkeksi Yüz", "faceMale", "faceFemale"], ["Kafa Biçimi", "headShapeMale", "headShapeFemale"], ["Çene Çizgisi", "chinOutlineMale", "chinOutlineFemale"]],
	"Göz": [["Göz Yüksekliği", "eyePosUp", "eyePosDown"], ["Göz Arası", "eyePosOut", "eyePosIn"], ["Göz Eni", "eyeSizeX", "eyeSizeXShrink"], ["Göz Boyu", "eyeSizeY", "eyeSizeYShrink"],
		["Göz Eğimi", "eyeRotateOuter", "eyeRotateInner"], ["Dış Köşe", "eyeOutsideUp", "eyeOutsideDown"], ["Göz Ortası", "eyeCenterUp", "eyeCenterDown"], ["İç Köşe", "eyeInsideUp", "eyeInsideDown"],
		["Düşük Göz", "eyeDrooping", ""], ["Yarım Bakış", "eyeJitome", ""], ["Üst Kapak Düzlüğü", "eyelidStraightUpper", ""], ["Alt Kapak Düzlüğü", "eyelidStraightLower", ""],
		["İç Köşe Kıvrımı", "eyeInsideSuppressCurve", ""], ["Erkeksi Göz", "eyeShapeMale", "eyeShapeFemale"], ["İris Eni", "eyeIrisScaleXMag", "eyeIrisScaleXShrink"],
		["İris Boyu", "eyeIrisScaleYMag", "eyeIrisScaleYShrink"], ["Bakış Yukarı", "gazeUpward", "gazeDownward"], ["Bakış Dışa", "gazeOutside", "gazeInside"]],
	"Kaş": [["Kaş Yüksekliği", "eyebrowUp", "eyebrowDown"], ["Kaş Arası", "eyebrowSeparate", "eyebrowGather"], ["Kaş Kalkıklığı", "eyebrowRise", "eyebrowDrooping"],
		["Kaş Eğimi", "eyebrowRotateOuter", "eyebrowRotateInner"], ["Kaş Eni", "eyebrowSizeX", "eyebrowSizeXShrink"], ["Kaş Kalınlığı", "eyebrowSizeY", "eyebrowSizeYShrink"],
		["Kaş Öne", "eyebrowForward", "eyebrowBackward"], ["Erkeksi Kaş", "eyebrowShapeMale", "eyebrowShapeFemale"]],
	"Burun": [["Burun Yüksekliği", "noseUp", "noseDown"], ["Burun Eni", "noseWide", ""], ["Burun Boyu", "noseBig", "noseSmall"], ["Burun Kökü", "noseRootLow", ""],
		["Burun Kavisi", "noseCurve", ""], ["Burun Sırtı", "noseBridgeWide", "noseBridgeNarrow"], ["Burun Kanadı", "noseWingWide", "noseWingNarrow"],
		["Burun Ucu", "noseBottomUp", "noseBottomDown"], ["Burun Ucu Öne", "noseBottomForward", "noseBottomBackward"], ["Burnun Tümü", "noseWholeUp", "noseWholeDown"],
		["Erkeksi Burun", "noseShapeMale", "noseShapeFemale"]],
	"Ağız": [["Ağız Yüksekliği", "mouthUp", "mouthDown"], ["Ağız Eni", "mouthWide", "mouthNarrow"], ["Ağız Köşesi", "mouthCornerUp", "mouthCornerDown"],
		["Ağız Öne", "mouthForward", "mouthBackward"], ["Erkeksi Ağız", "mouthShapeMale", "mouthShapeFemale"]],
	"Kulak": [["Kulak Boyu", "earScaleMag", "earScaleShrink"], ["Kulak Ucu", "earTipUp", "earTipDown"], ["Kulak Ucu Eni", "earTipWide", ""],
		["Kulak Duruşu", "earStandUp", "earLieDown"], ["Yuvarlak Kulak", "earRound", ""]],
}
## bölüm -> [ [etiket, kategori] ] doku / hazır parça seçicileri
const PART_PICKS := {
	"Yüz": [["Yüz Şekli", "FaceShape"], ["Yanak", "Cheek"]],
	"Göz": [["Göz Çevresi", "EyeSurrounding"], ["İris", "Iris"], ["Göz Parıltısı", "EyeHighlight"], ["Göz Akı", "EyeWhite"], ["Kirpik", "Eyelash"], ["Göz Çizgisi", "Eyeline"]],
	"Kaş": [["Kaş", "Eyebrow"]],
	"Burun": [["Burun", "Nose"], ["Burun Işığı", "NoseLighting"]],
	"Ağız": [["Ağız İçi", "Mouth"], ["Dudak", "Lip"], ["Ağız Çizgisi", "MouthLine"]],
	"Kulak": [["Kulak", "Ear"]],
}
## beden: [etiket, anahtar]
const BODY := [["Boy", "h"], ["Baş", "head"], ["Boyun", "neck"], ["Omuz", "sh"], ["Göğüs", "bust"], ["Bel", "waist"], ["Kol Kalınlığı", "arm"], ["Bacak Kalınlığı", "leg"], ["Bacak Boyu", "legl"]]
## saç parçası seçicileri: [etiket, kategori]
const HAIR_PICKS := [["Ön Saç", "Front"], ["Arka Saç", "Back"], ["Yan Saç", "Sideburns"], ["Bağlı Saç", "Tied"], ["Uçuşan Tutam", "Hanege"], ["Tepe Tutamı", "Ahoge"], ["Tam Saç", "AllHair"]]
const OPTIONAL := ["Cheek", "Lip", "NoseLighting", "MouthLine", "EyeSurrounding", "Nose", "Ear"]


## kaydırıcı çiftinin görünen değeri (-1..1)
static func pair_value(vr: Dictionary, pos: String, neg: String) -> float:
	var v := values(vr)
	return float(v.get(pos, 0.0)) - (float(v.get(neg, 0.0)) if neg != "" else 0.0)


static func set_pair(vr: Dictionary, pos: String, neg: String, x: float) -> void:
	var o: Dictionary = vr.get("s", {})
	o[pos] = maxf(x, 0.0) if neg != "" else maxf(x, 0.0)
	if neg != "":
		o[neg] = maxf(-x, 0.0)
	vr["s"] = o


## saç parçaları <-> "vh:" dizgesi
static func hair_parts_of(style: String) -> Dictionary:
	var d := {}
	if style.begins_with("vh:"):
		for k in style.substr(3).split("+", false):
			var c = k.split("/")[0]
			d[c] = k
	return d


static func hair_style_of(d: Dictionary) -> String:
	var ks := []
	for hp in HAIR_PICKS:
		if d.has(hp[1]) and String(d[hp[1]]) != "":
			ks.append(d[hp[1]])
	return "vh:" + "+".join(ks) if not ks.is_empty() else "kel"


# ------------------------------------------------------------------ dünya verisinden çeşit (köylü / düşman)
## erkeğe uygun kısa saç takımları: 37 takımın önden + arkadan ızgarası (_tmp/vroidx/hairsets.jpg) ile seçildi
const MALE_HAIRSETS := ["014", "015", "017", "019", "020", "025", "027", "031", "032", "033", "034", "037"]
const MALE_BACKS := ["AllHair/216", "AllHair/215", "Back/136", "Back/137", "Back/134", "Back/151", "Back/152", "Back/148", "Back/149", "Back/150", "Back/138"]
## (021/024/028/029'un göğse inen yan saçları veriden silindi; takımlar artık düzgün)
const NPC_SKIP_HAIRSETS := []


## kişinin tohumundan (ad / yüz kimliği) yüz takımı + küçük kişisel sapmalar; erkek: yüz erkeksi
static func random_vr(seed_s: String, gender: String) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(seed_s + "|vr")
	var vr := {"p": {}, "s": {}, "b": {}}
	var fs: Array = sets("FaceSet").keys().filter(func(k): return not String(k).begins_with("Preset"))
	fs.sort()
	if fs.is_empty():
		return vr
	apply_set(vr, "FaceSet", fs[rng.randi() % fs.size()])
	var es: Array = sets("EyeSet").keys().filter(func(k): return not String(k).begins_with("Preset"))
	es.sort()
	if not es.is_empty() and rng.randf() < 0.5:
		apply_set(vr, "EyeSet", es[rng.randi() % es.size()])
	var s: Dictionary = vr["s"]
	if gender == "m":
		var p: Dictionary = vr["p"]
		p["FaceShape"] = ["Preset_M", "014", "016"][rng.randi() % 3]
		for k in ["faceMale", "eyeShapeMale", "eyebrowShapeMale", "noseShapeMale", "mouthShapeMale", "headShapeMale", "chinOutlineMale"]:
			s[k] = rng.randf_range(0.6, 1.0)
		for k in ["faceFemale", "eyeShapeFemale", "eyebrowShapeFemale", "noseShapeFemale", "mouthShapeFemale", "headShapeFemale", "chinOutlineFemale"]:
			s[k] = 0.0
		p["Eyebrow"] = ["Preset_M", "Default"][rng.randi() % 2] if rng.randf() < 0.5 else String(p.get("Eyebrow", "Preset_M"))
		p["Eyeline"] = "Preset_M"
		p["Eyelash"] = "Default"
		p.erase("Cheek")
		p.erase("Lip")
	# iki üç belirgin kişisel özellik (hepsi ortalama kalmasın)
	var gk := ["Göz", "Kaş", "Burun", "Ağız", "Yüz"]
	for t in 3:
		var g: Array = GROUPS[gk[rng.randi() % gk.size()]]
		var pr: Array = g[rng.randi() % g.size()]
		if String(pr[0]).begins_with("Erkeksi"):
			continue
		set_pair(vr, pr[1], pr[2], rng.randf_range(-0.5, 0.5) if pr[2] != "" else rng.randf_range(0.0, 0.5))
	var b: Dictionary = vr["b"]
	for bp in BODY:
		b[bp[1]] = snappedf(rng.randf_range(-0.35, 0.35), 0.05)
	return vr


## NPC saçı: erkek kısa takım ya da ön+kısa arka; kadın 37 takımdan
static func random_hair(seed_s: String, gender: String) -> String:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(seed_s + "|vh")
	# kendi uzun saçlarımız: adı olmayan köylülerin beşte biri (adı olan tanıdığın saçı eski kayıtta değişmesin)
	var bol := seed_s.split("|")
	if (bol.size() < 3 or bol[2] == "") and hash(seed_s + "|uzun") % 5 == 0:
		var yl: Array = ["903", "908", "911", "912", "913", "914", "915", "916", "917", "918", "919", "927", "931", "932"] if gender == "m" else ["901", "902", "903", "904", "905", "906", "907", "917", "918", "920", "921", "922", "923", "924", "925", "926", "927", "928", "929", "930", "931"]
		return hair_set(yl[absi(hash(seed_s + "|uz")) % yl.size()])
	if gender == "m":
		if rng.randf() < 0.6:
			return hair_set(MALE_HAIRSETS[rng.randi() % MALE_HAIRSETS.size()])
		var fr := []
		for k in MALE_HAIRSETS:
			for pth in sets("HairSet").get(k, []):
				if String(pth).contains("/Front/"):
					fr.append(String(pth).replace("Hair/N00/", ""))
		var bk: String = MALE_BACKS[rng.randi() % MALE_BACKS.size()]
		return "vh:" + bk if bk.begins_with("AllHair") else "vh:%s+%s" % [fr[rng.randi() % fr.size()], bk]
	var hs: Array = sets("HairSet").keys().filter(func(k): return not (k in NPC_SKIP_HAIRSETS) and not String(k).begins_with("9"))
	hs.sort()
	return hair_set(hs[rng.randi() % hs.size()])


static func cat_parts_hair(c: String) -> Array:
	return load("res://scripts/actors/vroid_hair.gd").parts(c)


## ---- yaşayan yüz: VRoid'in kendi ifade şekilleri ----------------------------------------------------------------
## [şekil adı sonu, güç] toplamları; sıra: konuşma ağzı, göz kapağı, öfke, gülme, üzüntü. Köşe başına dört özel kanalda (yarım duyarlık)
## saklanır, ağırlığı gölgelendirici uygular (yuz_sekil.gdshaderinc): ağ şekli gibi her kare hesap işi açmaz.
const SEKILLER := [[["MTH_A", 1.0]], [["EYE_Close", 1.0]], [["BRW_Angry", 0.8], ["EYE_Angry", 1.0], ["MTH_Angry", 0.8]],
	[["BRW_Fun", 0.5], ["EYE_Fun", 0.8], ["MTH_Fun", 0.75]], [["BRW_Sorrow", 0.7], ["EYE_Sorrow", 0.7], ["MTH_Sorrow", 0.55]]]


## yüzey köşelerinin şekil kaymaları: 5 dizi (kaynak uzayında); şekli olmayan ağda boş
static func sekil_kayma(mesh: Mesh, si: int, vv: PackedVector3Array) -> Array:
	if not (mesh is ArrayMesh):
		return []
	var am := mesh as ArrayMesh
	var no := {}
	for bi in am.get_blend_shape_count():
		no[String(am.get_blend_shape_name(bi)).get_slice("Fcl_", 1)] = bi
	var bs: Array = am.surface_get_blend_shape_arrays(si)
	var out := []
	for sk in SEKILLER:
		var top := PackedVector3Array()
		top.resize(vv.size())
		for e in sk:
			var bi: int = no.get(e[0], -1)
			if bi < 0 or bi >= bs.size() or (bs[bi] as Array).size() <= Mesh.ARRAY_VERTEX:
				continue
			var bv: PackedVector3Array = bs[bi][Mesh.ARRAY_VERTEX]
			if bv.size() != vv.size():
				continue
			# Godot şekli mutlak konum da verebilir. Kaş / kirpik / göz akı yüzeyinde her köşe oynar: köşe sayısına değil uzaklığa bakılır
			var tabana := 0.0
			var sifira := 0.0
			for k in bv.size():
				tabana += bv[k].distance_to(vv[k])
				sifira += bv[k].length()
			var mutlak := tabana < sifira
			var g: float = e[1]
			for k in bv.size():
				top[k] += (bv[k] - vv[k] if mutlak else bv[k]) * g
		out.append(top)
	return out


static func _yarim(f: PackedFloat32Array) -> PackedByteArray:
	var n := f.size() / 4
	var im := Image.create_from_data(n, 1, false, Image.FORMAT_RGBAF, f.to_byte_array()) if n <= 16384 else null
	if im == null:
		var b := PackedByteArray()
		b.resize(n * 8)
		for i in f.size():
			b.encode_half(i * 2, f[i])
		return b
	im.convert(Image.FORMAT_RGBAH)
	return im.get_data()


## şekilleri yüzey dizisine yazar (CUSTOM0..3)
static func sekil_yaz(a: Array, sk: Array) -> void:
	var n := (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
	var uz: PackedVector3Array = sk[4]
	for c in 4:
		var f := PackedFloat32Array()
		f.resize(n * 4)
		var d: PackedVector3Array = sk[c]
		for k in n:
			f[k * 4] = d[k].x
			f[k * 4 + 1] = d[k].y
			f[k * 4 + 2] = d[k].z
			if c < 3:
				f[k * 4 + 3] = uz[k][c]
		a[Mesh.ARRAY_CUSTOM0 + c] = _yarim(f)


## Göz kapağı şekli şablonun göz boyuna göredir: gözü büyütülmüş / kaydırılmış yüzde kapak alt kirpiğe yetişmiyordu (göz yarı açık kalırdı).
## Kapağın kapalıyken geldiği yer, oradaki derinin kaydırıcıyla kaydığı kadar kayar. Komşular şablon başına bir kez bulunur.
static func _kapak_uydur(base: Dictionary, si: int, a: Array, dlt: PackedVector3Array) -> void:
	if a[Mesh.ARRAY_CUSTOM1] == null:
		return
	if not base.has("kapak"):
		base["kapak"] = _kapak_komsu(base)
	var km: Array = base["kapak"][si]
	var ks: PackedInt32Array = km[0]
	if ks.is_empty():
		return
	var kom: PackedInt32Array = km[1]
	var ag: PackedFloat32Array = km[2]
	var gi: PackedInt32Array = base["gi"][si]
	var hb: Basis = (base["hb"] as Transform3D).basis
	var f := _tam(a[Mesh.ARRAY_CUSTOM1])
	for j in ks.size():
		var k := ks[j]
		var d := -dlt[gi[k]]
		for c in 4:
			d += dlt[kom[j * 4 + c]] * ag[j * 4 + c]
		d = hb * d
		f[k * 4] += d.x
		f[k * 4 + 1] += d.y
		f[k * 4 + 2] += d.z
	a[Mesh.ARRAY_CUSTOM1] = _yarim(f)


static func _tam(b: PackedByteArray) -> PackedFloat32Array:
	var n := b.size() / 8
	if n <= 16384:
		var im := Image.create_from_data(n, 1, false, Image.FORMAT_RGBAH, b)
		im.convert(Image.FORMAT_RGBAF)
		return im.get_data().to_float32_array()
	var f := PackedFloat32Array()
	f.resize(n * 4)
	for i in f.size():
		f[i] = b.decode_half(i * 2)
	return f


## yüzey başına [kapanınca oynayan köşeler, kapandığı yerdeki dört deri köşesi (şablon no), ağırlıkları]
static func _kapak_komsu(base: Dictionary) -> Array:
	const KARE := 0.006
	var izgara := {}
	for si in base["arrs"].size():
		var mat: Material = base["mats"][si]
		if mat == null or not String(mat.resource_name).contains("Face_00_SKIN"):
			continue
		var vv: PackedVector3Array = base["arrs"][si][Mesh.ARRAY_VERTEX]
		var gi: PackedInt32Array = base["gi"][si]
		for k in vv.size():
			if gi[k] >= 0:
				var h := Vector3i((vv[k] / KARE).floor())
				if not izgara.has(h):
					izgara[h] = []
				izgara[h].append([vv[k], gi[k]])
	var out := []
	for si in base["arrs"].size():
		var ks := PackedInt32Array()
		var kom := PackedInt32Array()
		var ag := PackedFloat32Array()
		var c1 = base["arrs"][si][Mesh.ARRAY_CUSTOM1]
		if c1 != null and not izgara.is_empty():
			var f := _tam(c1)
			var vv: PackedVector3Array = base["arrs"][si][Mesh.ARRAY_VERTEX]
			var gi: PackedInt32Array = base["gi"][si]
			for k in vv.size():
				var d := Vector3(f[k * 4], f[k * 4 + 1], f[k * 4 + 2])
				if gi[k] < 0 or d.length_squared() < 0.0004 * 0.0004:
					continue
				var q := vv[k] + d
				var h := Vector3i((q / KARE).floor())
				var yakin := []
				for x in range(-2, 3):
					for y in range(-2, 3):
						for z in range(-2, 3):
							for e in izgara.get(h + Vector3i(x, y, z), []):
								yakin.append([q.distance_squared_to(e[0]), e[1]])
				if yakin.size() < 4:
					continue
				yakin.sort_custom(func(m, n): return m[0] < n[0])
				var top := 0.0
				for c in 4:
					top += 1.0 / (yakin[c][0] + 1e-8)
				ks.append(k)
				for c in 4:
					kom.append(yakin[c][1])
					ag.append(1.0 / (yakin[c][0] + 1e-8) / top)
		out.append([ks, kom, ag])
	return out


static func sekil_bayrak(a: Array) -> int:
	var f := 0
	for c in 4:
		if a[Mesh.ARRAY_CUSTOM0 + c] != null:
			f |= Mesh.ARRAY_CUSTOM_RGBA_HALF << (Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT + c * Mesh.ARRAY_FORMAT_CUSTOM_BITS)
	return f


## Konuşma ağzı: şablon yüzün "A" şeklinin köşe kaymaları (yüzey köşe sırasıyla). Godot şekli mutlak konum da verebilir
## (içe aktarıcıya göre): çoğu köşe taban konumuna eşitse mutlak sayılır, taban çıkarılır.
static func talk_delta(mesh: Mesh, si: int, bi: int, vv: PackedVector3Array) -> PackedVector3Array:
	var out := PackedVector3Array()
	if bi < 0 or not (mesh is ArrayMesh):
		return out
	var memo: Dictionary = mesh.get_meta("_talk", {}) if mesh.has_meta("_talk") else {}
	if memo.has(si):
		return (memo[si] as PackedVector3Array).duplicate()
	var bs: Array = (mesh as ArrayMesh).surface_get_blend_shape_arrays(si)
	if bi < bs.size() and bs[bi] is Array and (bs[bi] as Array).size() > Mesh.ARRAY_VERTEX and bs[bi][Mesh.ARRAY_VERTEX] is PackedVector3Array:
		var bv: PackedVector3Array = bs[bi][Mesh.ARRAY_VERTEX]
		if bv.size() == vv.size():
			var same := 0
			for k in bv.size():
				if bv[k].distance_squared_to(vv[k]) < 1e-12:
					same += 1
			var absolute := same * 2 > bv.size()
			out.resize(bv.size())
			for k in bv.size():
				out[k] = bv[k] - vv[k] if absolute else bv[k]
	memo[si] = out
	mesh.set_meta("_talk", memo)
	return out.duplicate()


## add_surface_from_arrays için konuşma şekli dizisi: Godot 4.7 göreli kipte KAYMA bekler (mutlak konum verilince yüz 1.8 kat
## büyüyordu); normaller tabandan
static func talk_arrs(a: Array, td: PackedVector3Array) -> Array:
	var b := []
	b.resize(Mesh.ARRAY_MAX)
	var n := (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
	var vv := PackedVector3Array()
	vv.resize(n)
	for k in mini(n, td.size()):
		vv[k] = td[k]
	b[Mesh.ARRAY_VERTEX] = vv
	b[Mesh.ARRAY_NORMAL] = a[Mesh.ARRAY_NORMAL]   # sıfır normal sıkıştırmada rastgele yöne dönüyor (yüz ışığı bozuldu): taban normali
	return [b]
