extends Node
## Test sunucusunun kare hızı: hangi ayar kısıyor
var main: Node


func olc(ad: String) -> void:
	for _i in 10:
		await get_tree().process_frame
	var t := Time.get_ticks_usec()
	for _i in 120:
		await get_tree().process_frame
	print("HIZ %s %.0f kare/sn vsync=%d maxfps=%d pencere=%s islem=%.1f ms fizik=%.1f ms" % [ad, 120e6 / (Time.get_ticks_usec() - t), DisplayServer.window_get_vsync_mode(), Engine.max_fps, DisplayServer.window_get_size(), Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0])


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "s2", "hair": Color(0.1, 0.1, 0.12), "eye": Color(0.2, 0.15, 0.1), "skin": Color(0.9, 0.75, 0.62), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.2)}
	main._start_new_game()
	await get_tree().create_timer(3.0).timeout
	await olc("oldugu gibi")
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	await olc("vsync kapali")
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	DisplayServer.window_set_size(Vector2i(960, 540))
	await olc("960x540")
	get_viewport().disable_3d = true
	await olc("3B cizim yok")
	get_viewport().disable_3d = false
	get_tree().quit()
