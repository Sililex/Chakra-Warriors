extends Node
var main
## Kıyafet modellerinde ten rengine yakın köşe renkleri: renk uzaklığı × parlaklık oranı × alfa dağılımı
func _ready() -> void:
	var MA = preload("res://scripts/core/mesh_arr.gd")
	var s := Vector3(0.9, 0.72, 0.58)
	var ls := (s.x + s.y + s.z) / 3.0
	var sc := s / ls
	var h := {}
	var sir := []
	var dosya := 0
	var c0yok := 0
	var set_ := {}
	var t0 := Time.get_ticks_msec()
	var ad := Array(DirAccess.get_files_at("res://data/el_bl"))
	for f in ad:
		if Time.get_ticks_msec() - t0 > 40000: break
		f = String(f).trim_suffix(".remap")
		if not (f.ends_with(".res") or f.ends_with(".mesh")): continue
		var m = MA.load_lean("res://data/el_bl/" + f)
		if not m is ArrayMesh or m.get_surface_count() == 0: continue
		dosya += 1
		if dosya < 3: print("SO bicim ", f, " uv ", MA.get_arrays(m, 0)[Mesh.ARRAY_TEX_UV] != null, " meta ", m.get_meta_list(), " yuzey ", m.get_surface_count())
		var a: Array = MA.get_arrays(m, 0)
		if a[Mesh.ARRAY_CUSTOM0] == null: c0yok += 1
		if not a[Mesh.ARRAY_COLOR] is PackedColorArray: continue
		var cs: PackedColorArray = a[Mesh.ARRAY_COLOR]
		var yer := {}
		var tenc := 0
		for i in range(0, cs.size(), 7):
			var c := cs[i]
			var lv := maxf((c.r + c.g + c.b) / 3.0, 0.002)
			var k := lv / ls
			if k < 0.35 or k > 1.8: continue
			var d := (Vector3(c.r, c.g, c.b) / lv).distance_to(sc)
			if d > 0.07: continue
			if d < 0.02 and k > 0.55 and k < 1.2: tenc += 7
			var ky := "%.2f k%.1f a%.2f" % [snappedf(d, 0.02), snappedf(k, 0.1), c.a]
			h[ky] = int(h.get(ky, 0)) + 1
			yer[ky] = true
		sir.append([tenc, f, cs.size()])
		for y in yer: set_[y] = int(set_.get(y, 0)) + 1
	sir.sort()
	sir.reverse()
	for q in sir.slice(0, 45): print('SO ', q)
	var ks := h.keys()
	ks.sort_custom(func(x, y): return h[x] > h[y])
	print("SO dosya %d custom0 yok %d sure %d" % [dosya, c0yok, Time.get_ticks_msec() - t0])
	for k in ks.slice(0, 1): print("SO %s : %d kose %d kiyafet" % [k, h[k], set_[k]])
	get_tree().quit()
