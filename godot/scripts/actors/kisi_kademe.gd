extends RefCounted
## Kişi ağlarına uzaklık kademesi (2026-12-23 ölçüm: 166 kişi × ~85 bin üçgen her uzaklıkta tam çiziliyordu; ağır bakışta 20 milyon üçgenin
## 11,5 milyonu kişilerdi). Köşeler aynı kalır, yalnız seyrek üçgen listeleri eklenir; hangisinin çizileceğini motor ekrandaki farka göre
## seçer. Hesap arka planda (kurulum / yükleme beklemez), ağa yazma ana iş parçacığında kare başına birkaç tane.
## Yalnız kişi parçaları içindir: yaprak kartına uygulanmaz (yaprakları siliyordu).
const EN_AZ := 300          # bundan az üçgenli yüzeye değmez
const PAY := 2.0            # hata payı büyütülür: kademe, fark yarım pikselin altındayken seçilir
const YAKIN := 0.019        # bu hata payından küçük yazılmaz: 1440p'de ~18 m'den yakında hep tam ağ çizilir
const KATMAN := 0.004       # üst üste giyilen parçalarda en çok sapma (m): fazlasında alttaki kumaş üste çıkıyor (önlük altından etek)
const SAC := 0.012          # saçta en çok sapma (m)
const IS_SAYISI := 2        # aynı anda arka plan işi
const MeshArr := preload("res://scripts/core/mesh_arr.gd")

static var _sira: Array = []     # bekleyen ağlar (zayıf bağ)
static var _isler: Array = []    # [görev no, iş]
static var _bagli := false
static var ozet := {"ag": 0, "once": 0, "sonra": 0, "okuma": 0, "ms": 0.0}


static func iste(m: Mesh, sinir := KATMAN) -> void:
	var am := m as ArrayMesh
	if am == null or am.has_meta("_kad") or am.get_blend_shape_count() > 0:
		return
	am.set_meta("_kad", sinir)
	var u := 0
	for si in am.get_surface_count():
		u = maxi(u, am.surface_get_array_index_len(si) / 3)
	if u < EN_AZ:
		MeshArr.birak(am)
		return
	_sira.append(weakref(am))
	if not _bagli:
		_bagli = true
		(Engine.get_main_loop() as SceneTree).process_frame.connect(_adim)


static func _adim() -> void:
	var t0 := Time.get_ticks_usec()
	for k in range(_isler.size() - 1, -1, -1):
		if not WorkerThreadPool.is_task_completed(_isler[k][0]):
			continue
		WorkerThreadPool.wait_for_task_completion(_isler[k][0])
		var i: Dictionary = _isler[k][1]
		_isler.remove_at(k)
		_yaz(i)
		break
	while _isler.size() < IS_SAYISI and not _sira.is_empty() and Time.get_ticks_usec() - t0 < 1500:
		var am := (_sira.pop_front() as WeakRef).get_ref() as ArrayMesh
		if am == null:
			continue
		var i2 := {"am": weakref(am), "yuz": [], "sinir": float(am.get_meta("_kad"))}
		for si in am.get_surface_count():
			var memo: Array = am.get_meta("_arr", []) if am.has_meta("_arr") else []
			if si >= memo.size():
				ozet["okuma"] += 1
			i2["yuz"].append({"arr": MeshArr.oku(am, si), "f": am.surface_get_format(si), "tip": am.surface_get_primitive_type(si), "lod": {}})
		MeshArr.birak(am)
		_isler.append([WorkerThreadPool.add_task(_hesap.bind(i2), false, "kisi kademe"), i2])


static func _hesap(i: Dictionary) -> void:
	var t0 := Time.get_ticks_usec()
	for y: Dictionary in i["yuz"]:
		var a: Array = y["arr"]
		if int(y["tip"]) != Mesh.PRIMITIVE_TRIANGLES or a.size() < Mesh.ARRAY_MAX or a[Mesh.ARRAY_INDEX] == null or (a[Mesh.ARRAY_INDEX] as PackedInt32Array).size() < EN_AZ * 3:
			continue
		var s := []
		s.resize(Mesh.ARRAY_MAX)
		for q in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_COLOR, Mesh.ARRAY_INDEX]:
			s[q] = a[q]
		var im := ImporterMesh.new()
		im.add_surface(Mesh.PRIMITIVE_TRIANGLES, s)
		im.generate_lods(60.0, 25.0, [])
		for k in im.get_surface_lod_count(0):
			var sapma: float = im.get_surface_lod_size(0, k)
			if sapma <= float(i["sinir"]):
				y["lod"][maxf(sapma * PAY, YAKIN * (1.0 + 0.01 * k))] = im.get_surface_lod_indices(0, k)
	i["ms"] = (Time.get_ticks_usec() - t0) / 1000.0


## ağın kimliği, malzemeleri ve ona bağlı düğümler değişmez: aynı ağ yüzeyleri kademeleriyle yeniden yazılır
static func _yaz(i: Dictionary) -> void:
	var am := (i["am"] as WeakRef).get_ref() as ArrayMesh
	ozet["ms"] += float(i.get("ms", 0.0))
	if am == null or am.get_surface_count() != (i["yuz"] as Array).size():
		return
	var var_mi := false
	for si in am.get_surface_count():
		var y: Dictionary = i["yuz"][si]
		var a: Array = y["arr"]
		if a.size() < Mesh.ARRAY_MAX or a[Mesh.ARRAY_VERTEX] == null or am.surface_get_array_len(si) != (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size() \
			or am.surface_get_format(si) != int(y["f"]):
			return   # ağ bu arada değişmiş
		var_mi = var_mi or not (y["lod"] as Dictionary).is_empty()
	if not var_mi:
		return
	var r: RID = am.get_rid()
	RenderingServer.mesh_clear(r)
	for si in (i["yuz"] as Array).size():
		var y: Dictionary = i["yuz"][si]
		# biçim sayısından yalnız özel kanal türleri + bayraklar (alt 13 bit = dizi varlığı, üst bitler = sürüm: motor kendi yazar)
		var fl: int = int(y["f"]) & ((1 << 35) - 1) & ~((1 << Mesh.ARRAY_FORMAT_CUSTOM_BASE) - 1)
		RenderingServer.mesh_add_surface_from_arrays(r, int(y["tip"]), y["arr"], [], y["lod"], fl)
		var mt: Material = am.surface_get_material(si)
		if mt != null:
			RenderingServer.mesh_surface_set_material(r, si, mt.get_rid())
		var n0 := am.surface_get_array_index_len(si) / 3
		var n1: int = n0
		for k in y["lod"]:
			n1 = mini(n1, (y["lod"][k] as PackedInt32Array).size() / 3)
		ozet["once"] += n0
		ozet["sonra"] += n1
	ozet["ag"] += 1


static func bekleyen() -> int:
	return _sira.size() + _isler.size()
