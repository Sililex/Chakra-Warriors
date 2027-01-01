extends Node
## _tmp/salla_yeni/*.json -> data/el_bl: kumaşın dışındaki işaretlere altlarındaki kumaşın sallanma ağırlığı (yedek _tmp/yedek_salla)
var main: Node
const MeshArr = preload("res://scripts/core/mesh_arr.gd")
func _ready() -> void:
	var kl := "D:/Naruto 3D Game/_tmp/salla_yeni/"
	var n := 0
	for f in DirAccess.get_files_at(kl):
		if not f.ends_with(".json"): continue
		var yol := "res://data/el_bl/t9_%s.res" % f.get_basename()
		var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(kl + f))
		var m = MeshArr.load_lean(yol, ResourceLoader.CACHE_MODE_IGNORE)
		var nv: int = (MeshArr.get_arrays(m, 0)[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
		var s: Dictionary = (m.get_meta("salla") as Dictionary).duplicate(true)
		var ii := PackedInt32Array(s["i"]); var ib := PackedInt32Array(s["b"]); var iw := PackedFloat32Array(s["w"])
		var yer := {}
		for q in ii.size(): yer[ii[q]] = q
		for q in (j["i"] as Array).size():
			var v := int(j["i"][q])
			var o: int = yer.get(v, -1)
			if o < 0:
				o = ii.size(); ii.append(v); ib.resize(o * 4 + 4); iw.resize(o * 4 + 4); yer[v] = o
			for k in 4:
				ib[o * 4 + k] = int(j["b"][q * 4 + k]); iw[o * 4 + k] = float(j["w"][q * 4 + k])
		s["i"] = ii; s["b"] = ib; s["w"] = iw
		m.set_meta("salla", s)
		var e := MeshArr.save_lean(m, yol)
		var k2 = MeshArr.load_lean(yol, ResourceLoader.CACHE_MODE_IGNORE)
		var nv2: int = (MeshArr.get_arrays(k2, 0)[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
		if e != OK or nv2 != nv: print("KAN HATA ", f, " ", e, " ", nv, " ", nv2)
		n += 1
	print("KAN yazildi ", n)
	get_tree().quit()
