extends Node
## Çoğul ağların örnek sayısına göre dağılımı (DirectX 12: her biri 64 KB)
var main
func _ready() -> void:
	await get_tree().create_timer(3.0).timeout
	var h := {}
	var own := {}
	for n in get_tree().root.find_children("*", "MultiMeshInstance3D", true, false):
		var mm: MultiMesh = n.multimesh
		if mm == null: continue
		var k := "1" if mm.instance_count == 1 else ("2" if mm.instance_count == 2 else ("3-5" if mm.instance_count < 6 else ("6-20" if mm.instance_count < 21 else ">20")))
		h[k] = int(h.get(k, 0)) + 1
		var ms := []
		for m in n.get_meta_list(): ms.append(String(m))
		var o := "%s | say %s | meta %s | ovr %s | renk %s | vp %s | son %d | bas %d | at %s | yuzey %d" % [n.get_parent().name if not String(n.get_parent().name).begins_with("@") else "@", k, ",".join(ms), n.material_override != null, mm.use_colors, not n.visibility_parent.is_empty(), int(n.visibility_range_end), int(n.visibility_range_begin), mm.mesh.has_meta("anime_tree") if mm.mesh else "-", mm.mesh.get_surface_count() if mm.mesh else 0]
		own[o] = int(own.get(o, 0)) + 1
	print("DAG ", h)
	var ks := own.keys()
	ks.sort_custom(func(a, b): return own[a] > own[b])
	for k in ks.slice(0, 40): print("OWN %5d  %s" % [own[k], k])
	get_tree().quit()
