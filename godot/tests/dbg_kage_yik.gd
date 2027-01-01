extends Node
## Kage binası yıkılabiliyor mu: kapıya en yakın çarpışma öbekleri, adı, boyu, uzaklığı; sonra gövdeye gerçek vuruş. KOY=kiri
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var vid := OS.get_environment("KOY")
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": vid, "hair_style": "kısa", "hair": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	var VB = LazyFx.g("VillageBlast")
	var kok: Node = LazyFx.g("VillageRuin")._root_of(vid)
	VB._index(kok)
	for it in Interact.items:
		if String(it.get("kind", "")) != "enter" or not String(it.get("room", "")) in ["kage", "hokage", "scrolls", "teahouse"] or String(LazyFx.g("VillageFall").vid_at(it["pos"], 1.1)) != vid: continue
		var p: Vector3 = it.get("out", it["pos"])
		var l := []
		for e in VB._near(VB._index(kok)["cs"], [p.x, p.z, 1.0, 0.0, 0.0, 0.0, false, 60.0]):
			var f: Array = e[1]
			var cs = e[0].get_ref()
			if cs == null: continue
			var dx := maxf(absf(float(f[0]) - p.x) - float(f[4]), 0.0)
			var dz := maxf(absf(float(f[1]) - p.z) - float(f[5]), 0.0)
			l.append([snappedf(sqrt(dx * dx + dz * dz), 0.1), str(cs.get_meta("yapi", [])).substr(0, 60), String(cs.get_parent().name), snappedf(float(f[8]), 0.1), snappedf(float(f[7]), 0.1), f])
		l.sort_custom(func(a, b): return a[0] < b[0])
		print("KY %s %s kapı %s zemin %.1f" % [vid, it["room"], p, Game.ground_height(p.x, p.z)])
		for q in l.slice(0, 7): print("KY    uzak %s ad %s düğüm %s boy %s yarıçap %s" % [q[0], q[1], q[2], q[3], q[4]])
		var n0: int = VB._down.size()
		VB.hit(p, 9.0, WorldDamage)
		while not VB._q.is_empty(): await get_tree().process_frame
		await _w(0.3)
		var kapi_n: int = VB._down.size() - n0
		n0 = VB._down.size()
		if not l.is_empty():
			var bx: Array = l.filter(func(q): return q[3] > 5.0)
			if not bx.is_empty():
				var f2: Array = bx[0][5]
				VB.hit(Vector3(float(f2[0]), p.y + 3.0, float(f2[1])), 6.0, WorldDamage)
				while not VB._q.is_empty(): await get_tree().process_frame
				await _w(0.3)
		print("KY    kapıya vuruş %d yapı yıktı, gövdeye vuruş %d; kapıdan girilir mi %s" % [kapi_n, VB._down.size() - n0, (VB.yikik(VB.SAN.kapi_yeri(it)) as Dictionary).is_empty()])
	print("KY BITTI")
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
