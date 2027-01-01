extends Node
## Hazır kıyafetlerin sallanma verisi: köşe, üçgen, renk ve ağırlık _tmp/salla_ver/ altına (işaretler kumaşla mı gidiyor ölçümü)
var main: Node
const MeshArr = preload("res://scripts/core/mesh_arr.gd")
func _ready() -> void:
	var yol := "D:/Naruto 3D Game/_tmp/salla_ver/"
	DirAccess.make_dir_recursive_absolute(yol)
	var n := 0
	var t0 := Time.get_ticks_msec()
	for f in DirAccess.get_files_at("res://data/el_bl"):
		if not f.ends_with(".res"):
			continue
		var m = MeshArr.load_lean("res://data/el_bl/" + f, ResourceLoader.CACHE_MODE_IGNORE)
		if not (m is ArrayMesh) or not m.has_meta("salla"):
			continue
		var s: Dictionary = m.get_meta("salla")
		var a: Array = MeshArr.get_arrays(m, 0)
		var o := FileAccess.open(yol + f.get_basename() + ".bin", FileAccess.WRITE)
		for b in [a[Mesh.ARRAY_VERTEX].to_byte_array(), a[Mesh.ARRAY_INDEX].to_byte_array(), PackedInt32Array(s["i"]).to_byte_array(), PackedInt32Array(s["b"]).to_byte_array(), PackedFloat32Array(s["w"]).to_byte_array()]:
			o.store_32(b.size())
			o.store_buffer(b)
		o.close()
		n += 1
	print("KAN salla dosya ", n, " sure ", Time.get_ticks_msec() - t0)
	get_tree().quit()
