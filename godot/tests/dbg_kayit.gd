extends Node
## Kayıt sistemi (liste 59): sınırsız karakter, eski kayıtlar, kopya, geri dönüş, silme, Ironman, kayıt yeri. Kendi boş klasöründe çalışır. TEST_ALANI=1
var main: Node
var kot := 0
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, false).timeout
func _ol(ad: String, iyi: bool, ek = "") -> void:
	if not iyi: kot += 1
	print("KY %s %s %s" % ["OK " if iyi else "KÖTÜ", ad, str(ek)])
func _bosalt(d: String) -> void:
	var a := DirAccess.open(d)
	if a == null: return
	for f in a.get_files(): DirAccess.remove_absolute(d.path_join(f))
	for k in a.get_directories():
		_bosalt(d.path_join(k))
		DirAccess.remove_absolute(d.path_join(k))
func _foto(ad: String) -> void:
	await _w(0.6)
	await RenderingServer.frame_post_draw
	var im: Image = get_viewport().get_texture().get_image()
	im.save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/kayit/%s_%s.jpg" % [ad, Game.settings.get("lang", "tr")]), 0.9)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	if OS.get_environment("DIL") != "":
		Game.settings["lang"] = OS.get_environment("DIL")
		LazyFx.g("Lang").apply(OS.get_environment("DIL"))
	var kok := ProjectSettings.globalize_path("res://").path_join("../_tmp/kayit").simplify_path()
	var a1 := kok.path_join("yer_a")
	var a2 := kok.path_join("yer_b")
	for d in [a1, a2]:
		DirAccess.make_dir_recursive_absolute(d)
		_bosalt(d)
	Game.settings["save_dir"] = a1
	var K = Game.Kayitlar
	_ol("boş klasör", K.liste().is_empty() and K.bos() == 1 and K.son_oynanan().is_empty())
	# eski sürümden kalmış üç kayıt: özetsiz, portresiz, süresiz; 2'nin ana dosyası yok (yalnız yedek), 3 bozuk
	main.creator_state = {"slot": 1, "name": "Eski", "gender": "f", "clan": "uchiha", "element": "katon", "village": "kiri", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.15), "eye": Color(0.2, 0.2, 0.2), "face": 0}
	var look: Dictionary = main._creator_look()
	for n in [1, 2]:
		var pr: Dictionary = Progress.new_profile({"slot": n, "name": "Eski%d" % n, "gender": "f", "clan": "uchiha", "soy": "", "element": "katon", "look": look, "village": "kiri"})
		pr.erase("oynama_s")
		pr["saved_at"] = "2026-12-0%d 10:00:00" % n
		var f := FileAccess.open(a1.path_join("kayit_%d.json" % n + (".bak" if n == 2 else "")), FileAccess.WRITE)
		f.store_string(JSON.stringify(pr))
		f.close()
	var fb := FileAccess.open(a1.path_join("kayit_3.json"), FileAccess.WRITE)
	fb.store_string("{bozuk")
	fb.close()
	var l: Array = K.liste()
	_ol("eski üç kayıt listede", l.size() == 3, l.map(func(o): return [o["no"], o["ad"], o["bozuk"]]))
	_ol("son oynanan sağlam kayıt", int(K.son_oynanan().get("no", 0)) == 2, K.son_oynanan().get("no"))
	# yeni oyun yuva sormaz
	LazyFx.g("Menus").slot_select(main, true)
	_ol("yeni oyun 4'e", int(main.creator_state["slot"]) == 4, main.creator_state["slot"])
	main.creator_state["name"] = "Yeni"
	main._start_new_game()
	await _w(1.0)
	while main.loading != null: await _w(0.3)
	for i in 40:
		if K.portre != null: break
		if Hud.dialog_open(): Hud.close_dialog()
		await _w(0.25)
	_ol("yüz çekildi", K.portre != null)
	Game.profile["ryo"] = 111
	_ol("kaydet", Game.save_game())
	_ol("özet + portre + geri dönüş", FileAccess.file_exists(a1.path_join("kayit_4.ozet")) and FileAccess.file_exists(a1.path_join("kayit_4.png")) and K.yedekler(4).size() == 1, K.yedekler(4).size())
	Game.profile["ryo"] = 222
	Game.save_game_async()
	Game._flush_saves()
	_ol("10 dk dolmadan ikinci nokta yok", K.yedekler(4).size() == 1)
	_ol("oynama süresi sayıyor", float(Game.profile.get("oynama_s", 0.0)) > 0.5, Game.profile.get("oynama_s"))
	for i in 7: K.yedek_al(4)
	_ol("en çok 5 nokta", K.yedekler(4).size() == 5, K.yedekler(4).size())
	# geri dönüş: 111'li ilk nokta silinmiş olabilir; elle yeni bir an
	Game.profile["ryo"] = 333
	Game.save_game()
	K.yedek_al(4)
	var an: String = K.yedekler(4)[0]["yol"]
	Game.profile["ryo"] = 444
	Game.save_game()
	_ol("geri dön", K.geri_don(4, an) and int(Game._slot_data(4)["ryo"]) == 333, Game._slot_data(4)["ryo"])
	_ol("dönmeden önceki hâl de saklı", K.yedekler(4).any(func(y): return int(Game._read_save(y["yol"]).get("ryo", 0)) == 444))
	var y5: int = K.kopyala(4)
	_ol("kopya", y5 == 5 and int(Game._slot_data(5)["ryo"]) == 333 and int(Game._slot_data(5)["slot"]) == 5 and FileAccess.file_exists(a1.path_join("kayit_5.png")), y5)
	# Ironman: kopya ve nokta yok
	var ir: Dictionary = Game._slot_data(5)
	ir["ironman"] = true
	ir["slot"] = 6
	ir["name"] = "Demir"
	Game._write_save(Game.save_path(6), JSON.stringify(ir))
	K.yazildi(Game.save_path(6), ir, null)
	_ol("Ironman kopyalanmaz, nokta almaz", K.kopyala(6) == 0 and K.yedekler(6).is_empty() and bool(K.ozet(6)["demir"]))
	for n in range(7, 13): K.kopyala(5)
	_ol("12 karakter", K.liste().size() == 12, K.numaralar())
	# kayıt yeri değişir: hepsi gider, eskiler durur
	var ok: bool = Game.set_save_dir(a2)
	_ol("kayıt yeri taşındı", ok and K.numaralar(a2) == K.numaralar(a1) and FileAccess.file_exists(a2.path_join("kayit_4.png")) and K.yedekler(4).size() == 5, [K.numaralar(a2), K.yedekler(4).size()])
	# kalıcı ölüm / silme: yan dosyalar da gider, komşuya dokunmaz
	Game.delete_slot(4)
	_ol("silme temiz", not DirAccess.dir_exists_absolute(a2.path_join("yedek/kayit_4")) and not FileAccess.file_exists(a2.path_join("kayit_4.ozet")) and not FileAccess.file_exists(a2.path_join("kayit_4.png")) and Game._slot_data(5) != null and Game._slot_data(1) != null, K.numaralar())
	Game.settings["save_dir"] = a1
	# ekranlar
	main.to_main_menu()
	await _w(1.5)
	_ol("menüden geri dön", K.geri_don(4, an), an.get_file())
	Game.save_soon()
	await _w(0.5)
	_ol("menüde geç kayıt üstüne yazmaz", int(Game._slot_data(4)["ryo"]) == 333, Game._slot_data(4)["ryo"])
	await _foto("menu")
	LazyFx.g("Menus").slot_select(main, false)
	await _foto("liste")
	var M = load("res://scripts/ui/kayit_menu.gd")
	var ust: Control = Hud.dialog_layer.get_child(Hud.dialog_layer.get_child_count() - 1)
	M._geri(main, ust, K.ozet(4))
	await _foto("geri")
	LazyFx.g("Menus").slot_select(main, false)
	ust = Hud.dialog_layer.get_child(Hud.dialog_layer.get_child_count() - 1)
	var sil: Array = ust.find_children("*", "Button", true, false).filter(func(b): return b.text in ["Sil", "Delete"])
	print("KY sil düğmesi ", sil.size())
	if not sil.is_empty(): sil[0].pressed.emit()
	await _foto("sil")
	# listeden gerçek yükleme
	await main.load_slot(4)
	while main.loading != null: await _w(0.3)
	await _w(1.0)
	_ol("listeden yükle", String(Game.profile.get("name", "")) == "Yeni" and int(Game.profile["ryo"]) == 333 and Game.player != null, [Game.profile.get("name"), Game.profile.get("ryo")])
	print("KY BITTI kötü=%d" % kot)
	get_tree().quit()
