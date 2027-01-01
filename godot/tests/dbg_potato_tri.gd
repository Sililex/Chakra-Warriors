extends Node
## Patates: görünen kişilerin üçgeni hangi parçadan, hangi uzaklıktan; arayüzün çizim çağrısı hangi katmandan. Satırlar "TR".
var main: Node


func _ready() -> void:
	await get_tree().process_frame
	var snap: Dictionary = Game.settings.duplicate(true)
	Game.set_quality4(0)
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken",
		"hair": Color(0.3, 0.2, 0.12), "top": Color(0.15, 0.2, 0.33), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	main._start_new_game()
	Hud.show_game_hud(true)
	await get_tree().create_timer(3.0).timeout
	var t_in := Time.get_ticks_msec()
	while Interiors.inst and (Interiors.inst.busy or Interiors.inst.inside == "") and Time.get_ticks_msec() - t_in < 8000:
		await get_tree().process_frame
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
		await get_tree().create_timer(1.0).timeout
	Hud.close_dialog()
	var v = Game.village("konoha")
	var p = Game.from_map(Vector2(v["x"] + 420.0, v["y"] - 380.0))
	p.y = Game.ground_height(p.x, p.z) + 0.1
	main.player.respawn(p)
	await get_tree().create_timer(8.0).timeout
	var cam := get_viewport().get_camera_3d()
	var tot := {}
	for b in get_tree().root.find_children("*", "CharacterBody3D", true, false):
		if not b.is_visible_in_tree():
			continue
		var d: float = cam.global_position.distance_to(b.global_position)
		var t := 0
		var parts := {}
		for m in b.find_children("*", "MeshInstance3D", true, false):
			if not m.is_visible_in_tree() or m.mesh == null or (m.visibility_range_end > 0.0 and d > m.visibility_range_end) or d < m.visibility_range_begin:
				continue
			var n := 0
			for s in m.mesh.get_surface_count():
				var l: int = m.mesh.surface_get_array_index_len(s) if m.mesh is ArrayMesh else 0
				n += (l if l > 0 else (m.mesh.surface_get_array_len(s) if m.mesh is ArrayMesh else 0)) / 3
			t += n
			parts[String(m.name)] = parts.get(String(m.name), 0) + n
			var k: String = "%s yuzey %d" % [m.name, m.mesh.get_surface_count()]
			if not tot.has(k):
				tot[k] = [0, 0]
			tot[k][0] += 1
			tot[k][1] += n
		var ks := parts.keys()
		ks.sort_custom(func(a, c): return parts[a] > parts[c])
		print("TR kisi %-22s %5.0f m %7d ucgen %s" % [b.name, d, t, ", ".join(ks.slice(0, 5).map(func(x): return "%s %d" % [x, parts[x]]))])
	var kk := tot.keys()
	kk.sort_custom(func(a, c): return tot[a][1] > tot[c][1])
	for k in kk.slice(0, 25):
		print("TR parca %-34s %4d adet %8d ucgen" % [k, tot[k][0], tot[k][1]])
	var rep := func(tag: String) -> void:
		var c2 := get_viewport().get_camera_3d()
		var o := [0, 0, 0, 0, 0.0]
		for b in get_tree().root.find_children("*", "CharacterBody3D", true, false):
			var m = b.get("model")
			if m == null or not b.is_visible_in_tree() or m.get("_culled") == null: continue
			var d: float = c2.global_position.distance_to(b.global_position)
			o[0] += 1
			if m._culled: o[1] += 1
			if m._culled and d < 200.0: o[2] += 1
			if not m._culled and d > 240.0: o[3] += 1
			if not m._culled:
				for mi in m.find_children("*", "MeshInstance3D", true, false):
					if mi.visibility_range_end > 0.0 and mi.visibility_range_end < 0.2: o[4] += 1
		print("TR %s kisi %d gizli %d | yakinda gizli kalan %d | uzakta cizilen %d | acik kiside gizli parca %d" % [tag, o[0], o[1], o[2], o[3], o[4]])
	rep.call("ilk")
	# gizli kişinin yanına git, 3 sn bekle: geri gelmeli. Birkaç kişiyle.
	var hid: Array = []
	for b in get_tree().root.find_children("*", "CharacterBody3D", true, false):
		var m = b.get("model")
		if m != null and m.get("_culled") == true and b.is_visible_in_tree():
			hid.append(b)
	for i in [0, hid.size() / 3, hid.size() * 2 / 3, hid.size() - 1]:
		var tgt = hid[i]
		if not is_instance_valid(tgt): continue
		var p0: Vector3 = tgt.global_position
		main.player.respawn(p0 + Vector3(0, 0.1, 5))
		for k in 3:
			await get_tree().create_timer(1.0).timeout
			var cc := get_viewport().get_camera_3d()
			if not is_instance_valid(tgt):
				print("TR hedef %d silindi" % i)
				break
			var m = tgt.model
			print("TR hedef %d sn %d gizli %s | kamera-kisi %.0f m | kisi yer degistirdi %.0f m | oyuncu-ilk yer %.0f m | islem %s/%s gorunur %s | kare %d" % [i, k + 1, m._culled, cc.global_position.distance_to(tgt.global_position), p0.distance_to(tgt.global_position), main.player.global_position.distance_to(p0), m.process_mode, m.can_process(), tgt.is_visible_in_tree(), m._skel_fr])
		rep.call("yer %d" % i)
		get_viewport().get_texture().get_image().save_png("res://../_tmp/pt_yakin%d.png" % i)
	for ks in snap:
		Game.settings[ks] = snap[ks]
	print("TR bitti")
	get_tree().quit()
