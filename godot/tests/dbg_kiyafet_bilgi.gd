extends Node
var main: Node
func _ready() -> void:
	await get_tree().create_timer(6.0).timeout
	var S = load("res://scripts/actors/set_el.gd")
	for a in ["ss_hai_zukin_m", "ss_hanashobu_f"]:
		var m = S.MeshArr.load_lean("res://data/el_bl/t9_%s.res" % a)
		print("SO ", a, " yuzey=", m.get_surface_count(), " meta=", m.get_meta_list(), " kutu=", m.get_aabb())
		var r = m.surface_get_arrays(0)
		var t := []
		for i in r.size(): t.append("%d:%s" % [i, (type_string(typeof(r[i])) + str(r[i].size())) if r[i] != null else "-"])
		print("SO ", t)
		for k in m.get_meta_list(): print("SO   ", k, " = ", str(m.get_meta(k)).left(160))
	var pl = main.player
	var md = pl.model
	print("SO model=", md, " govde=", md.body_mesh, " kemik=", md.skel.get_bone_count(), " skin=", md.body_mesh.skin.get_bind_count())
	var ad := []
	for i in md.body_mesh.skin.get_bind_count(): ad.append("%s/%d" % [md.body_mesh.skin.get_bind_name(i), md.body_mesh.skin.get_bind_bone(i)])
	print("SO ", ad)
	var bb = md.body_mesh.mesh
	print("SO govde yuzey=", bb.get_surface_count(), " ", bb.get_aabb(), " skel olcek=", md.skel.global_transform.basis.get_scale(), " yas=", md.age_scale)
	get_tree().quit()
