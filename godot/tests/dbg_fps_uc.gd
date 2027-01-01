extends Node
## Sınırsız FPS, oyunda koşarken: kumaş fiziği açık / kapalı, gölge ve kalabalık ayrı ayrı kapatılıp fark ölçülür (1 dakikada biter). EL_ESKI=1: eski kıyafetler
var main: Node


func _olc(sn := 2.2) -> Array:
	var t0 := Time.get_ticks_usec()
	var L := []
	var vp := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var islem := 0.0
	var cizim := 0.0
	var kart := 0.0
	while Time.get_ticks_usec() - t0 < sn * 1000000.0:
		var f0 := Time.get_ticks_usec()
		await get_tree().process_frame
		L.append(Time.get_ticks_usec() - f0)
		islem += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0 + Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0
		cizim += RenderingServer.viewport_get_measured_render_time_cpu(vp) + RenderingServer.get_frame_setup_time_cpu()
		kart += RenderingServer.viewport_get_measured_render_time_gpu(vp)
	var n := float(L.size())
	L.sort()
	return [roundi(L.size() / sn), roundi(1000000.0 / L[int(L.size() * 0.95)]), "işlem %.1f çizim %.1f kart %.1f" % [islem / n, cizim / n, kart / n]]


func pf_yaz(ad: String) -> void:   # _tmp/instr.py takılıyken: 3 sn boyunca hangi betik kare başına kaç ms yiyor
	Engine.set_meta("pf", {})
	var n := 0
	var t0 := Time.get_ticks_usec()
	while Time.get_ticks_usec() - t0 < 3000000:
		await get_tree().process_frame
		n += 1
	var d: Dictionary = Engine.get_meta("pf")
	Engine.remove_meta("pf")
	var k := d.keys()
	k.sort_custom(func(a, b): return d[a] > d[b])
	var top := 0.0
	for q in k:
		top += d[q]
	print("PF ", ad, " kare ", n, " toplam ", snappedf(top / n / 1000.0, 0.1), " ms: ", ", ".join(k.slice(0, 16).map(func(q): return "%s %.2f" % [q, d[q] / 1000.0 / n])))


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "top": Color(0.9, 0.45, 0.12), "eye": Color(0.2, 0.4, 0.9), "skin": Color(0.96, 0.8, 0.66)}
	await main._start_new_game()
	await get_tree().create_timer(2.0).timeout
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		Interiors.inst.exit()
		await get_tree().create_timer(2.0).timeout
	main.world.env.time_of_day = 0.45
	Game.perf_uncap = true
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var DG = load("res://scripts/actors/dangle.gd")
	var O: Vector3 = Game.konoha_bl.O
	for sp in [["ana cadde", Vector3(0, 0, 330), 0.0], ["köy dışı", Vector3(0, 0, 1050), 180.0]]:
		var at: Vector3 = Missions.open_ground(O + sp[1], 6.0)
		at.y = Game.terrain_height(at.x, at.z) + 1.0
		main.player.respawn(at)
		main.player.yaw = sp[2]
		await get_tree().create_timer(3.0).timeout
		var kisi := get_tree().get_nodes_in_group("npc").size()
		var ad: String = sp[0]
		var a: Array = await _olc()
		if OS.get_environment("PF") != "":
			await pf_yaz(ad)
			continue
		DG.off = true
		var b: Array = await _olc(1.6)
		DG.off = false
		var c: Array = await _olc(1.6)
		var isk := main.find_children("*", "Skeleton3D", true, false).filter(func(q): return q.is_visible_in_tree()).size()
		print("UCFPS ", ad, " normal ", a, " kumaş kapalı ", b, " tekrar normal ", c, " görünür iskelet ", isk, " npc ", kisi, " çizim ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " üçgen M ", snappedf(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, 0.1))
	get_tree().quit()
