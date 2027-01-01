extends Node
## Oyuna giriş süresi: menüde BEKLE sn durur, yeni oyuna girer, girişin neyi beklediğini ve oyunun ilk 15 saniyesindeki uzun kareleri yazar.
var main: Node


func _ready() -> void:
	print("GIRIS menü %.1f sn" % (Time.get_ticks_msec() / 1000.0))
	await get_tree().create_timer(float(OS.get_environment("BEKLE") if OS.get_environment("BEKLE") != "" else "3"), true).timeout
	main.start_creator(3)
	await get_tree().create_timer(1.0, true).timeout
	var t := Time.get_ticks_msec()
	await main._start_new_game()
	print("GIRIS oyuna giriş %.1f sn" % ((Time.get_ticks_msec() - t) / 1000.0))
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	if OS.get_environment("DISARI") != "":   # evden çık, sokakta ölç
		Hud.close_dialog()
		if Interiors.inst and Interiors.inst.inside != "":
			Interiors.inst.exit()
		await get_tree().create_timer(1.0, true).timeout
	var pf := {}
	if OS.get_environment("KARE") != "":
		Engine.set_meta("pf", pf)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	var tn := int(OS.get_environment("TURN")) if OS.get_environment("TURN") != "" else 5
	for k in tn:
		if k >= 5 and k % 2 == 1:   # uzun ölçüm: koşarak köyde dolaş, arada dön
			Hud.close_dialog()
			for ad in ["forward", "right" if k % 4 == 1 else "left"]:
				var e: InputEvent = InputMap.action_get_events(ad)[0].duplicate()
				e.set("pressed", ad == "forward" or not Input.is_action_pressed(ad))
				Input.parse_input_event(e)
		var t0 := Time.get_ticks_usec()
		var son := t0
		var n := 0
		var en := 0.0
		var uz := 0
		while Time.get_ticks_usec() - t0 < 3000000:
			await get_tree().process_frame
			var s := Time.get_ticks_usec()
			en = maxf(en, (s - son) / 1000.0)
			if s - son > 33000:
				uz += 1
			if s - son > 24000 and not pf.is_empty():
				var a := pf.keys()
				a.sort_custom(func(x, y): return pf[x] > pf[y])
				var top := 0
				for q in a:
					top += pf[q]
				var y := ""
				for q in a.slice(0, 5):
					y += " %s=%.1f" % [q, pf[q] / 1000.0]
				print("KARE %.2f sn: %.0f ms, betik %.0f:%s | %s" % [(s - t0) / 1000000.0 + k * 3, (s - son) / 1000.0, top / 1000.0, y, _fark()])
			elif not pf.is_empty():
				_fark()
			pf.clear()
			son = s
			n += 1
		print("GIRIS oyunda %d-%d sn: %.0f FPS, en uzun kare %.0f ms, 33 ms üstü %d kare | yer %s %s" % [k * 3, k * 3 + 3, n / 3.0, en, uz, Game.player.global_position.round(), Interiors.inst.inside if Interiors.inst else ""])
	get_tree().quit()


const OLCUT := {"derleme_yüzey": Performance.PIPELINE_COMPILATIONS_SURFACE, "derleme_çizim": Performance.PIPELINE_COMPILATIONS_DRAW, "derleme_model": Performance.PIPELINE_COMPILATIONS_MESH,
	"derleme_ek": Performance.PIPELINE_COMPILATIONS_SPECIALIZATION, "düğüm": Performance.OBJECT_NODE_COUNT, "kaynak": Performance.OBJECT_RESOURCE_COUNT,
	"doku_KB": Performance.RENDER_TEXTURE_MEM_USED, "tampon_KB": Performance.RENDER_BUFFER_MEM_USED}
var _onc := {}


## bir önceki kareye göre değişen motor sayaçları
func _fark() -> String:
	var o := ""
	for a in OLCUT:
		var v := Performance.get_monitor(OLCUT[a])
		var d: float = v - float(_onc.get(a, v))
		_onc[a] = v
		if absf(d) > 0.5:
			o += "%s%+d " % [a, int(d / (1024.0 if a.ends_with("KB") else 1.0))]
	o += "çizim_işlemci=%.1f kurulum=%.1f fizik_kare=%d" % [RenderingServer.viewport_get_measured_render_time_cpu(get_viewport().get_viewport_rid()), RenderingServer.get_frame_setup_time_cpu(), Engine.get_physics_frames() - int(_onc.get("fz", 0))]
	_onc["fz"] = Engine.get_physics_frames()
	return o
