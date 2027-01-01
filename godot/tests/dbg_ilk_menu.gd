extends Node
## Güncellemeden sonraki İLK açılış: ana menüde efekt hazırlığı sürerken menüde gezinme. "IL ..." satırları: 150 ms'yi aşan her kare + o an hazırlanan efekt.
## SN = kaç sn gezilsin (varsayılan 70). Temiz kullanıcı klasörüyle koşulur (exe: APPDATA=boş klasör).
var main: Node
var _son := 0
var _yer := "?"
var _say := {}
var _onceki: Array = []
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _process(_d: float) -> void:
	var s := Time.get_ticks_usec()
	var SW = load("res://scripts/combat/shader_warm.gd")
	if _son > 0:
		var ms := (s - _son) / 1000.0
		_say["kare"] = int(_say.get("kare", 0)) + 1
		if ms > 150.0:
			_say["takılma"] = int(_say.get("takılma", 0)) + 1
			_say["toplam"] = float(_say.get("toplam", 0.0)) + ms
			_say["en"] = maxf(float(_say.get("en", 0.0)), ms)
			print("IL %6.1f sn  %5.0f ms  menü=%s  hazırlık %s  %s" % [s / 1000000.0, ms, _yer, ("%d/%d" % [SW.inst._n, SW.inst._total]) if SW.inst != null else "-", str(_onceki)])
	_son = s
	_onceki.clear()
	if SW.inst != null:
		for e in SW.inst._live:
			if is_instance_valid(e[0]) and int(e[1]) >= 3:
				var n: Node = e[0]
				_onceki.append(n.scene_file_path.get_file() if n.scene_file_path != "" else n.get_class())
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, true)
	DisplayServer.window_set_size(Vector2i(2560, 1440))
	var sn := float(OS.get_environment("SN")) if OS.get_environment("SN") != "" else 70.0
	main.to_main_menu()
	load("res://scripts/combat/shader_warm.gd").start(main)
	var t0 := Time.get_ticks_msec()
	var adim := 0
	while Time.get_ticks_msec() - t0 < int(sn * 1000.0):
		match adim % 5:
			0: _yer = "kayıt listesi"; load("res://scripts/ui/kayit_menu.gd").ac(main)
			1: _yer = "ayarlar"; Menus.settings(func(): main.to_main_menu())
			2: _yer = "ayar sekmesi"; Menus.settings_tab(1)
			3: _yer = "yaratıcı"; main.start_creator(78)
			4: _yer = "ana"; main.to_main_menu()
		adim += 1
		for i in 4:   # oyuncunun faresi
			var e := InputEventMouseMotion.new(); e.position = Vector2(300 + adim * 7, 400 + i * 20); e.relative = Vector2(5, 5)
			Input.parse_input_event(e)
			await _w(0.3)
	print("IL GEZİNTİ adım %d, kare %d, takılma %d, toplam %.0f ms, en uzun %.0f ms" % [adim, _say.get("kare", 0), _say.get("takılma", 0), _say.get("toplam", 0.0), _say.get("en", 0.0)])
	_say.clear()
	_yer = "bekliyor"
	main.to_main_menu()
	await _w(2.0)
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image(); im.resize(1280, 720); im.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/ilk_menu.jpg", 0.88)
	var bek := float(OS.get_environment("BOS")) if OS.get_environment("BOS") != "" else 0.0
	var t1 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t1 < int(bek * 1000.0) and load("res://scripts/combat/shader_warm.gd").inst != null: await _w(0.5)
	print("IL bekleme %.1f sn, hazırlık bitti %s" % [(Time.get_ticks_msec() - t1) / 1000.0, load("res://scripts/combat/shader_warm.gd").done])
	print("IL BITTI adım %d, kare %d, takılma %d, toplam %.0f ms, en uzun %.0f ms" % [adim, _say.get("kare", 0), _say.get("takılma", 0), _say.get("toplam", 0.0), _say.get("en", 0.0)])
	get_tree().quit()
