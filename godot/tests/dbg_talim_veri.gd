extends "res://tests/dbg_zemin_dok.gd"
## zemin dökümü + akademi / talim kuklaları nerede (bütün köyler)
func _ready() -> void:

	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await get_tree().create_timer(4.0).timeout
	while main.loading != null:
		await get_tree().create_timer(0.5).timeout
	var o := PackedFloat32Array([-2300.0, -1300.0, 4.0, 901, 851])
	o.resize(5 + 901 * 851)
	for j in 851:
		for i in 901:
			o[5 + j * 901 + i] = Game.terrain_height(-2300.0 + i * 4.0, -1300.0 + j * 4.0)
	var f := FileAccess.open("res://../_tmp/sehir/konoha_zemin.bin", FileAccess.WRITE)
	f.store_buffer(o.to_byte_array())
	f.close()
	print("SO zemin yazildi, talim ", Game.terrain_height(150, 1080), " gol dibi ", Game.terrain_height(150, 1111), " su ", Game.water_level(150, 1111), " avlu ", Game.konoha_bl.talim_c)
	var VL = load("res://scripts/world/village_life.gd")
	var K: Array = []
	for n in get_tree().root.find_children("*", "", true, false):
		if n.get_script() and String(n.get_script().resource_path).ends_with("/dummy.gd"):
			K.append(n.global_position)
	print("SO kukla toplam ", K.size())
	for v in VL.sites:
		for s in VL.sites[v]:
			if String(s.get("type", "")) == "academy_yard":
				var p: Vector3 = s["pos"]
				var y: Array = K.filter(func(k): return k.distance_to(p) < 60.0).map(func(k): return "%.0f m (%.0f,%.1f,%.0f)" % [k.distance_to(p), k.x, k.y, k.z])
				print("SO %s avlu %s kuklalar %s" % [v, p, y])
	var t: Array = K.filter(func(k): return Vector2(k.x - 150, k.z - 1080).length() < 90.0)
	print("SO konoha talim kuklalari ", t)
	for it in Interact.items:
		if String(it.get("kind", "")) in ["training", "trainer", "memorial"] and String(it.get("_koy", it.get("vid", ""))) in ["konoha", ""]:
			print("SO nokta %s %s" % [it.get("kind"), it.get("pos")])
	get_tree().quit()
