extends Node
## Köye yaklaşma: kare sürelerini ve o sırada yazılanları döker. KOY=suna  KAL=sn
var main: Node
var _k: Array = []
var _t := 0
func _process(_d: float) -> void:
	var n := Time.get_ticks_usec()
	if _t > 0:
		_k.append((n - _t) / 1000.0)
	_t = n

func _say(ad: String) -> void:
	var yer := {}
	var yig: Array = [[get_tree().root, ""]]
	while not yig.is_empty():
		var e: Array = yig.pop_back()
		for c in (e[0] as Node).get_children():
			var dr: int = String(e[1]).count("/")
			var yl: String = e[1] + "/" + String(c.name).rstrip("0123456789").left(28) if dr < 5 else e[1]
			yer[yl] = int(yer.get(yl, 0)) + 1
			yer["#" + c.get_class()] = int(yer.get("#" + c.get_class(), 0)) + 1
			yig.append([c, yl])
	var l: Array = yer.keys()
	l.sort_custom(func(a, b): return yer[a] > yer[b])
	for i in (45 if OS.get_environment("SAY") != "" else 0):
		print("KARE say %s %6d %s" % [ad, yer[l[i]], l[i]])
	if OS.get_environment("PF") != "":
		Engine.set_meta("pf", {})
		var n0 := Engine.get_process_frames()
		var t0 := Time.get_ticks_usec()
		await get_tree().create_timer(6.0).timeout
		var pf: Dictionary = Engine.get_meta("pf")
		Engine.remove_meta("pf")
		var nk := Engine.get_process_frames() - n0
		var top := 0.0
		var al: Array = pf.keys()
		var us := {}
		for t in al:
			us[t] = float(pf[t][0] if pf[t] is Array else pf[t])
			top += us[t]
		al.sort_custom(func(a, b): return us[a] > us[b])
		print("KARE betik %s: kare %.1f ms, betik toplam %.2f ms" % [ad, (Time.get_ticks_usec() - t0) / 1000.0 / nk, top / 1000.0 / nk])
		for i in mini(22, al.size()):
			print("KARE betik  %-34s %.2f ms" % [al[i], us[al[i]] / 1000.0 / nk])
	var vp := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	await get_tree().create_timer(2.0).timeout
	print("KARE süre %s işlem %.1f ms, fizik %.1f ms, çizim işlemci %.1f ms, ekran kartı %.1f ms" % [ad, Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, RenderingServer.viewport_get_measured_render_time_cpu(vp), RenderingServer.viewport_get_measured_render_time_gpu(vp)])


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22)}
	main._start_new_game()
	await get_tree().create_timer(5.0).timeout
	while main.loading != null:
		await get_tree().create_timer(0.5).timeout
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await get_tree().create_timer(1.5).timeout
	await get_tree().create_timer(6.0).timeout
	for kd in OS.get_environment("KOY").split(","):
		var v: Dictionary = Game.village(kd)
		var p := Vector3(float(v["x"]), 0, -float(v["y"]) + float(v["r"]) + 300.0)
		p.y = Game.terrain_height(p.x, p.z) + 1.0
		Game.player.global_position = p
		print("YAKLAS ", kd)
		_k.clear()
		var t0 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t0 < int(float(OS.get_environment("KAL")) * 1000.0):
			await get_tree().create_timer(5.0).timeout
			var kk := _k.duplicate()
			_k.clear()
			kk.sort()
			var uz := 0
			for x in kk:
				uz += 1 if x > 100.0 else 0
			print("KARE %s %2d sn: ort FPS %.0f, en uzun %.0f ms, 100 ms üstü %d, düğüm %d, bellek %.0f MB" % [kd, (Time.get_ticks_msec() - t0) / 1000, kk.size() / 5.0, kk[-1], uz, Performance.get_monitor(Performance.OBJECT_NODE_COUNT), OS.get_static_memory_usage() / 1e6])
		await _say(kd)
	print("VADI bitti")
	get_tree().quit()
