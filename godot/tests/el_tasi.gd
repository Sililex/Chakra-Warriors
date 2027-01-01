extends Node
## Hazır kıyafet dosyaları (data/el/t9_<set>_<m|f>.res) <-> ham dizi (Blender / Python hattı, 2026-12-24)
## MOD=cikar : _tmp/kiyafet_bl/ham/<set>_<g>.bin  (köşe, normal, renk, kemik, ağırlık, üçgen; başında JSON satırı)
## MOD=yaz   : elle yapılan _tmp/kiyafet_bl/cik/<set>_<g>.bin, yoksa toplu hattan cik_t/<set>_<g>.bin (yalnız raporu GECTI olan)
##             -> data/el_bl/t9_<set>_<g>.res  (öteki bilgiler asıl dosyadan aynen)   ELLE=a,b : cik/ içinden yalnız bu setler
## MOD=yeni  : sıfırdan modellenenler _tmp/kiyafet_bl/yeni/<set>_<g>.bin (plan/blender/kiyafet/y_*.py) -> data/el_bl
## Çalıştır: tools/Godot..console.exe --headless --log-file ... --path godot -- --test=res://tests/el_tasi.gd   (dünya kurulmaz)
var main: Node
const HAM := "D:/Naruto 3D Game/_tmp/kiyafet_bl/ham/"
const CIK := "D:/Naruto 3D Game/_tmp/kiyafet_bl/cik/"
const CIK_T := "D:/Naruto 3D Game/_tmp/kiyafet_bl/cik_t/"
const YENI := "D:/Naruto 3D Game/_tmp/kiyafet_bl/yeni/"
const RAP := "D:/Naruto 3D Game/_tmp/kiyafet_bl/rapor/"
const EL := "res://data/el/"
const BL := "res://data/el_bl/"
const MA := preload("res://scripts/core/mesh_arr.gd")
const D := [["v", Mesh.ARRAY_VERTEX], ["n", Mesh.ARRAY_NORMAL], ["c", Mesh.ARRAY_COLOR], ["b", Mesh.ARRAY_BONES], ["w", Mesh.ARRAY_WEIGHTS], ["i", Mesh.ARRAY_INDEX]]


func _ready() -> void:
	var mod := OS.get_environment("MOD")
	var sec := OS.get_environment("IDS").split(",", false)
	var t0 := Time.get_ticks_msec()
	var n := 0
	if mod == "cikar":
		DirAccess.make_dir_recursive_absolute(HAM)
		for fn in DirAccess.get_files_at(EL):
			if not fn.begins_with("t9_") or not fn.ends_with(".res"):
				continue
			var ad := fn.trim_prefix("t9_").trim_suffix(".res")
			if not sec.is_empty() and not ad.left(-2) in sec:
				continue
			_cikar(ad)
			n += 1
	else:
		DirAccess.make_dir_recursive_absolute(BL)
		var elle := OS.get_environment("ELLE").split(",", false)
		var yol := {}
		if mod == "yeni":
			for fn in DirAccess.get_files_at(YENI):
				if fn.ends_with(".bin"):
					yol[fn.trim_suffix(".bin")] = YENI
		for fn in DirAccess.get_files_at(CIK_T) if mod != "yeni" else PackedStringArray():
			var ad := fn.trim_suffix(".bin")
			if fn.ends_with(".bin") and _gecti(ad):
				yol[ad] = CIK_T
		for fn in DirAccess.get_files_at(CIK) if mod != "yeni" else PackedStringArray():
			var ad := fn.trim_suffix(".bin")
			if fn.ends_with(".bin") and (elle.is_empty() or ad.left(-2) in elle):
				yol[ad] = CIK
		for ad in yol:
			if not sec.is_empty() and not String(ad).left(-2) in sec:
				continue
			var hedef := BL + "t9_" + String(ad) + ".res"
			if FileAccess.file_exists(hedef) and FileAccess.get_modified_time(hedef) > FileAccess.get_modified_time(String(yol[ad]) + String(ad) + ".bin"):
				continue
			if _yaz(ad, yol[ad]):
				n += 1
	print("TASI %s: %d dosya, %.1f sn" % [mod, n, (Time.get_ticks_msec() - t0) / 1000.0])
	get_tree().quit()


func _gecti(ad: String) -> bool:
	var t := FileAccess.get_file_as_string(RAP + ad + ".json")
	return t.contains("\"sonuc\": \"GECTI\"")


func _cikar(ad: String) -> void:
	var m = ResourceLoader.load(EL + "t9_" + ad + ".res", "", ResourceLoader.CACHE_MODE_IGNORE)
	var memo: Array = m.get_meta("_arr", []) if m != null else []
	if memo.is_empty():
		print("TASI HATA dizi yok ", ad)
		return
	var bas := {"ad": ad, "yuz": [], "meta": []}
	var by := PackedByteArray()
	for si in memo.size():
		var y := {}
		var a: Array = memo[si]
		for q in D:
			var x = a[q[1]]
			if x == null or x.size() == 0:
				continue
			var b: PackedByteArray = x.to_byte_array()
			y[q[0]] = [by.size(), b.size(), x.size(), type_string(typeof(x))]
			by.append_array(b)
		y["baska"] = range(a.size()).filter(func(k): return a[k] != null and not k in [0, 1, 3, 10, 11, 12])
		bas["yuz"].append(y)
	for k in m.get_meta_list():
		if not k in ["_arr", "_lean"]:
			bas["meta"].append(k)
	if m.has_meta("dyn"):
		bas["dyn"] = m.get_meta("dyn")
	for k in ["foot_y", "n_eff"]:
		if m.has_meta(k):
			bas[k] = m.get_meta(k)
	bas["pal"] = (m.get_meta("pal", []) as Array).map(func(c): return [c.r, c.g, c.b])
	var f := FileAccess.open(HAM + ad + ".bin", FileAccess.WRITE)
	f.store_line(JSON.stringify(bas))
	f.store_buffer(by)


func _al(by: PackedByteArray, e: Array) -> PackedByteArray:
	return by.slice(int(e[0]), int(e[0]) + int(e[1]))


## cik/*.bin aynı biçim: tek yüzey (v, n, c, b, w, i)
func _yaz(ad: String, dizin: String) -> bool:
	var SE = CharacterModel.SetEl
	var bastan: bool = SE.HAZIR.has(ad.left(-2))   # tarifi olmayan kıyafet: ten / boyun bilgisi temel setten, kalanı burada
	var asil = ResourceLoader.load(EL + "t9_" + ("set_genin" + ad.right(2) if bastan else ad) + ".res", "", ResourceLoader.CACHE_MODE_IGNORE)
	if asil == null:
		print("TASI HATA asıl yok ", ad)
		return false
	var memo: Array = asil.get_meta("_arr", [])
	var f := FileAccess.open(dizin + ad + ".bin", FileAccess.READ)
	var bas = JSON.parse_string(f.get_line())
	var by := f.get_buffer(f.get_length() - f.get_position())
	var hazir: bool = bastan or bas.has("tam")   # baştan yapılmış model: eski modelin katman bilgileri taşınmaz
	var y: Dictionary = bas["yuz"][0]
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	var v := _al(by, y["v"]).to_vector3_array()
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_NORMAL] = _al(by, y["n"]).to_vector3_array()
	a[Mesh.ARRAY_COLOR] = _al(by, y["c"]).to_color_array()
	a[Mesh.ARRAY_BONES] = _al(by, y["b"]).to_int32_array()
	a[Mesh.ARRAY_WEIGHTS] = _al(by, y["w"]).to_float32_array()
	a[Mesh.ARRAY_INDEX] = _al(by, y["i"]).to_int32_array()
	var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var nv := v.size()
	if nv == 0 or a[Mesh.ARRAY_NORMAL].size() != nv or a[Mesh.ARRAY_COLOR].size() != nv or a[Mesh.ARRAY_BONES].size() != nv * 4 or a[Mesh.ARRAY_WEIGHTS].size() != nv * 4 or ix.size() % 3 != 0:
		print("TASI HATA dizi boyu ", ad)
		return false
	for k in ix:
		if k < 0 or k >= nv:
			print("TASI HATA üçgen köşesi ", ad)
			return false
	for q in v:
		if not q.is_finite():
			print("TASI HATA sayı değil ", ad)
			return false
	var m := ArrayMesh.new()
	for k in asil.get_meta_list():
		if not k in ["_arr", "pal_ud_e", "pal_ud"] and not (hazir and not k in ["skin0", "n_eff"]):
			m.set_meta(k, asil.get_meta(k))
	if hazir:
		m.set_meta("dg", [])
		m.set_meta("bare_sh2", false)   # çıplak kol modelin kendi teniyle
		m.set_meta("foot_y", float(bas["ayak_y"]))
		m.set_meta("ayakkabi", true)   # ayakkabı modelin içinde
		m.set_meta("pal", SE._palette(a[Mesh.ARRAY_COLOR], asil.get_meta("skin0")))
	elif bas.has("ayak_y"):   # kendi dosyası üstünde yenilenen, ayakkabısı içine eklenmiş kıyafet
		m.set_meta("foot_y", float(bas["ayak_y"]))
		m.set_meta("ayakkabi", true)
	var sy := "D:/Naruto 3D Game/_tmp/kiyafet_bl/salla/" + ad + ".json"   # sallanan kumaş (plan/blender/kiyafet/salla.py): zincirler + köşe ağırlıkları hazır gelir
	if bas.has("tam") and FileAccess.file_exists(sy):
		var sj = JSON.parse_string(FileAccess.get_file_as_string(sy))
		var zn := []
		var np := 0
		for z in sj["zincir"]:
			var d := {"kok": String(z["kok"]), "pts": PackedVector3Array(Array(z["pts"]).map(func(q): return Vector3(q[0], q[1], q[2]))), "n0": int(z["n0"])}
			for k in ["stiff", "stiff_tip", "damp", "grav", "drag", "air", "follow", "col_r", "inertia"]:
				d[k] = float(z.get(k, 0.8))
			for k in ["col_from", "sec", "nsec"]:
				if z.has(k):
					d[k] = int(z[k])
			if z.has("dis"):   # etek dilimi: bacak kumaşı bu yöne iter (Dangle._disa_it)
				d["dis"] = PackedFloat32Array(z["dis"])
			np += d["pts"].size()
			zn.append(d)
		var ii := PackedInt32Array(sj["idx"])
		var ib := PackedInt32Array(sj["b"])
		var iw := PackedFloat32Array(sj["w"])
		if ib.size() != ii.size() * 4 or iw.size() != ib.size() or Array(ii).max() >= nv or Array(ib).max() >= 1000 + np:
			print("TASI HATA sallanma dizisi ", ad)
			return false
		m.set_meta("salla", {"zincir": zn, "i": ii, "b": ib, "w": iw})
	if bas.has("dyn"):
		m.set_meta("dyn", bas["dyn"])
	elif m.has_meta("dyn") and not hazir:
		print("TASI HATA sallanan kumaş aralığı verilmemiş ", ad)
		return false
	var yeni := [a]
	for si in range(1, 1 if hazir else memo.size()):
		yeni.append(memo[si])
	m.set_meta("_arr", yeni)
	m.set_meta("_lean", asil.get_meta("_lean", []))
	return ResourceSaver.save(m, BL + "t9_" + ad + ".res", ResourceSaver.FLAG_COMPRESS) == OK
