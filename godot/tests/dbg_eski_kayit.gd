extends Node
## Eski kayıtla "Devam Et". KAYIT=dosya yolu (kopyası test kayıtlarına alınır, aslına dokunulmaz). SN=açılıştan sonra kaç sn oynansın
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
var _son := 0
func _process(_d: float) -> void:
	var s := Time.get_ticks_msec()
	if _son > 0 and s - _son > 900: print("EK DONMA %d ms, oyunun %.1f. saniyesi, bellek %d MB" % [s - _son, s / 1000.0, OS.get_static_memory_usage() >> 20])
	_son = s
func _foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image(); im.resize(1280, 720); im.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/%s.jpg" % ad, 0.88)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var src := OS.get_environment("KAYIT")
	DirAccess.make_dir_recursive_absolute(Game.save_dir())
	var no := 77
	var h := FileAccess.open(Game.save_path(no), FileAccess.WRITE)
	h.store_buffer(FileAccess.get_file_as_bytes(src)); h.close()
	print("EK kopyalandı ", FileAccess.get_file_as_bytes(Game.save_path(no)).size())
	var t0 := Time.get_ticks_msec()
	var K = load("res://scripts/core/kayitlar.gd")
	var o: Dictionary = K.ozet(no)
	print("EK özet %d ms: %s Güç %s bozuk %s" % [Time.get_ticks_msec() - t0, o.get("ad"), o.get("guc"), o.get("bozuk")])
	if OS.get_environment("LISTE") != "":   # listede yüzü olmayan kayıtlar
		for i in 3:
			var pn: String = Game.save_dir() + "/kayit_%d.png" % [77, 78, 79][i]
			if i > 0:
				var h2 := FileAccess.open(Game.save_path(77 + i), FileAccess.WRITE)
				h2.store_buffer(FileAccess.get_file_as_bytes(src.replace("kayit_8", ["", "kayit_2", "kayit_9"][i]))); h2.close()
			if FileAccess.file_exists(pn): DirAccess.remove_absolute(pn)
		main.to_main_menu()
		await _w(0.5)
		load("res://scripts/ui/kayit_menu.gd").ac(main)
		await _w(0.4)
		await _foto("kayit_liste_once")
		await _w(7.0)
		await _foto("kayit_liste")
		for i in 3: print("EK yüz %d: %s" % [77 + i, FileAccess.file_exists(Game.save_dir() + "/kayit_%d.png" % (77 + i))])
	if OS.get_environment("ISIT") != "":   # güncellemeden sonraki ilk açılış: efekt hazırlığı bitmeden Devam'a basılır
		load("res://scripts/combat/shader_warm.gd").start(main)
		await _w(0.3)
	t0 = Time.get_ticks_msec()
	main.load_slot(no)
	print("EK devam çağrısı döndü %d ms" % (Time.get_ticks_msec() - t0))
	await _w(1.0)
	var bek := 0.0
	while main.loading != null and bek < 90.0: await _w(0.5); bek += 0.5
	print("EK açıldı %d ms, yükleme bitti %s, iç mekân %s, yer %s" % [Time.get_ticks_msec() - t0, main.loading == null, Interiors.inst.inside if Interiors.inst else "?", Game.player.global_position if Game.player else null])
	var sn := float(OS.get_environment("SN")) if OS.get_environment("SN") != "" else 20.0
	var en := 0; var son := Time.get_ticks_msec(); var bit := son + int(sn * 1000.0)
	while Time.get_ticks_msec() < bit:
		await get_tree().process_frame
		var s := Time.get_ticks_msec(); en = maxi(en, s - son); son = s
	print("EK oynandı %.0f sn, en uzun kare %d ms, rütbe %s, can %.0f" % [sn, en, Game.profile.get("rank"), Game.player.hp])
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image(); im.resize(1280, 720); im.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/eski_kayit.jpg", 0.88)
	print("EK BITTI")
	for i in 3: Game.delete_slot(77 + i)
	get_tree().quit()
