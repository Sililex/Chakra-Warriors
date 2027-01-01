extends Node
## Dolu kayıtla her menünün İLK ve ikinci açılışı: çağrı süresi, ardından 2 sn içindeki en uzun kare ve 60 ms'yi aşan karelerin toplamı.
## KAYIT=dosya (kopyası kullanılır, aslına dokunulmaz). "MK ..." satırları. Ana menü sayfaları da ölçülür.
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ac(ad: String, is_: Callable) -> void:
	await _w(0.4)
	await get_tree().process_frame
	var t0 := Time.get_ticks_usec()
	is_.call()
	var c := (Time.get_ticks_usec() - t0) / 1000.0
	var son := Time.get_ticks_usec()
	var en := 0.0
	var top := 0.0
	while Time.get_ticks_usec() - t0 < 2000000 or en > 1500.0 and Time.get_ticks_usec() - t0 < 9000000:
		await get_tree().process_frame
		var s := Time.get_ticks_usec()
		var k := (s - son) / 1000.0
		son = s
		en = maxf(en, k)
		if k > 60.0: top += k
	print("MK %-16s çağrı %5.0f ms, sonraki en uzun kare %5.0f ms, takılan toplam %5.0f ms" % [ad, c, en, top])
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, true)
	DisplayServer.window_set_size(Vector2i(2560, 1440))
	DirAccess.make_dir_recursive_absolute(Game.save_dir())
	var ham := FileAccess.get_file_as_bytes(OS.get_environment("KAYIT"))
	var h := FileAccess.open(Game.save_path(77), FileAccess.WRITE)
	h.store_buffer(ham); h.close()
	print("MK kayıt ", ham.size())
	main.to_main_menu()
	await _w(3.0)
	await _ac("kayıt listesi 1", func(): load("res://scripts/ui/kayit_menu.gd").ac(main))
	await _ac("ana ayarlar 1", func(): Menus.settings(func(): main.to_main_menu()))
	await _ac("yaratıcı 1", func(): main.start_creator(78))
	main.to_main_menu()
	await _w(1.0)
	main.load_slot(77)
	await _w(1.0)
	var bek := 0.0
	while main.loading != null and bek < 120.0: await _w(0.5); bek += 0.5
	await _w(6.0)
	Hud.close_dialog()
	print("MK açıldı, jutsu ", (Game.profile.get("jutsus", []) as Array).size(), " güç ", Game.profile.get("level"), " klan ", Game.profile.get("clan"))
	await _ac("boş", func(): pass)
	for tur in ["1", "2"]:
		for s in ["inv", "wardrobe", "eyes", "jutsu", "skills", "beasts", "summons", "relations", "family", "team", "clan", "modes", "missions", "paths", "map"]:
			await _ac(s + " " + tur, func(): Menus.ninja_menu(main, s))
		await _ac("dünya haritası " + tur, func(): Menus.world_map(main))
		await _ac("durdur " + tur, func(): Menus.pause(main))
		await _ac("ayarlar " + tur, func(): Menus.settings(func(): Menus.pause(main)))
		for i in Menus.SET_TABS.size() - 1:
			await _ac("ayar " + String(Menus.SET_TABS[i + 1][0]) + " " + tur, func(): Menus.settings_tab(1))
		main.resume()
		Hud.close_dialog()
	print("MK BITTI")
	for i in 2: Game.delete_slot(77 + i)
	get_tree().quit()
