extends Node
## Oyundaki kıyafet modelleri (data/el_bl) <-> düzeltme hattı (plan/blender/kiyafet/arka_oyun.py). Yalnız köşe yeri, normal ve sallanma zinciri değişir.
## MOD=al: el_bl → _tmp/kiyafet_bl/oyun_hal/<ad>.bin     MOD=koy: _tmp/kiyafet_bl/oyun_yeni/<ad>.bin → el_bl      IDS=a_f,b_m (boş: hepsi)
var main: Node
const BL := "res://data/el_bl/"
const R := "D:/Naruto 3D Game/_tmp/kiyafet_bl/"
const D := [["v", Mesh.ARRAY_VERTEX], ["n", Mesh.ARRAY_NORMAL], ["c", Mesh.ARRAY_COLOR], ["i", Mesh.ARRAY_INDEX]]


func _ready() -> void:
	var sec := OS.get_environment("IDS").split(",", false)
	var koy := OS.get_environment("MOD") == "koy"
	var n := 0
	DirAccess.make_dir_recursive_absolute(R + "oyun_hal")
	for fn in DirAccess.get_files_at(BL):
		if not fn.begins_with("t9_") or not fn.ends_with(".res"):
			continue
		var ad := fn.trim_prefix("t9_").trim_suffix(".res")
		if (not sec.is_empty() and not ad in sec) or (koy and not FileAccess.file_exists(R + "oyun_yeni/" + ad + ".bin")):
			continue
		var m = ResourceLoader.load(BL + fn, "", ResourceLoader.CACHE_MODE_IGNORE)
		if (_koy(m, ad) if koy else _al(m, ad)):
			n += 1
	print("ARKA %s %d dosya" % ["koy" if koy else "al", n])
	get_tree().quit()


func _al(m, ad: String) -> bool:
	var memo: Array = m.get_meta("_arr", [])
	if memo.is_empty():
		print("ARKA HATA dizi yok ", ad)
		return false
	var bas := {"ad": ad, "yuz": [], "zincir": []}
	var by := PackedByteArray()
	for a in memo:
		var y := {}
		for q in D:
			var x = a[q[1]]
			if x == null or x.size() == 0:
				continue
			var b: PackedByteArray = x.to_byte_array()
			y[q[0]] = [by.size(), b.size(), x.size()]
			by.append_array(b)
		bas["yuz"].append(y)
	if m.has_meta("salla"):
		for z in m.get_meta("salla")["zincir"]:
			bas["zincir"].append({"pts": Array(z["pts"]).map(func(p): return [p.x, p.y, p.z]), "dis": Array(z["dis"]) if z.has("dis") else [], "col_r": z["col_r"]})
	var f := FileAccess.open(R + "oyun_hal/" + ad + ".bin", FileAccess.WRITE)
	f.store_line(JSON.stringify(bas))
	f.store_buffer(by)
	return true


func _koy(m, ad: String) -> bool:
	var f := FileAccess.open(R + "oyun_yeni/" + ad + ".bin", FileAccess.READ)
	var bas = JSON.parse_string(f.get_line())
	var by := f.get_buffer(f.get_length() - f.get_position())
	var memo: Array = m.get_meta("_arr", []).duplicate(true)
	var y: Dictionary = bas["yuz"][0]
	var v := by.slice(int(y["v"][0]), int(y["v"][0]) + int(y["v"][1])).to_vector3_array()
	var nn := by.slice(int(y["n"][0]), int(y["n"][0]) + int(y["n"][1])).to_vector3_array()
	if v.size() != (memo[0][Mesh.ARRAY_VERTEX] as PackedVector3Array).size() or nn.size() != v.size():
		print("ARKA HATA köşe sayısı ", ad)
		return false
	memo[0][Mesh.ARRAY_VERTEX] = v
	memo[0][Mesh.ARRAY_NORMAL] = nn
	if y.has("c"):   # köşe rengi de verildiyse (boya düzeltmesi)
		var cc := by.slice(int(y["c"][0]), int(y["c"][0]) + int(y["c"][1])).to_color_array()
		if cc.size() == v.size():
			memo[0][Mesh.ARRAY_COLOR] = cc
	m.set_meta("_arr", memo)
	if m.has_meta("salla") and not bas["zincir"].is_empty():
		var s: Dictionary = m.get_meta("salla").duplicate(true)
		for k in s["zincir"].size():
			s["zincir"][k]["pts"] = PackedVector3Array(Array(bas["zincir"][k]["pts"]).map(func(q): return Vector3(q[0], q[1], q[2])))
			s["zincir"][k]["col_r"] = float(bas["zincir"][k]["col_r"])
		m.set_meta("salla", s)
	return ResourceSaver.save(m, BL + "t9_" + ad + ".res", ResourceSaver.FLAG_COMPRESS) == OK
