extends Node
## Canavarla bağ (liste 46): güven, dilekler, mod şartları, zihin dünyası, menü. TEST_ALANI=1; DIL=en. -> _tmp/bag/*.jpg, "BA" satırları
const BijuBag := preload("res://scripts/core/biju_bag.gd")   # canavarla bağ
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _cek(ad: String) -> void:
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	im.resize(1280, 1280 * im.get_height() / im.get_width())
	im.save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/bag/%s.jpg" % ad), 0.9)
func _kafes(ad: String) -> void:
	var cam := Camera3D.new()
	cam.fov = 60
	main.add_child(cam)
	cam.global_position = TailedBeasts.mind.global_position + Vector3(9, 6, -8)
	cam.look_at(TailedBeasts.mind.global_position + Vector3(0, 12, -50))
	cam.environment = LazyFx.g("Mindscape").env()
	cam.current = true
	Hud.show_game_hud(false)
	await _w(0.3)
	cam.current = true
	await _cek(ad)
	cam.queue_free()
	Hud.show_game_hud(true)
	await _w(0.2)
func _s(ad: String, ok: bool, ek = "") -> void:
	print("BA %s %s %s" % ["GECTI" if ok else "KALDI", ad, str(ek)])
func _yaz_dialog(ad: String) -> void:
	print("BA pencere %s: %s | %s" % [ad, String(Hud.last_dialog).replace("\n", " / "), str(Hud.last_options.map(func(o): return LazyFx.g("Lang").t(String(o["label"]))))])
func _bas(yazi: String) -> bool:
	for o in Hud.last_options:
		if String(o["label"]) == yazi or LazyFx.g("Lang").t(String(o["label"])) == yazi:
			Hud.close_dialog()
			(o["cb"] as Callable).call()
			return true
	return false
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://").path_join("../_tmp/bag"))
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.35, 0.2, 0.1), "face": 0}
	main._start_new_game()
	await _w(1.0)
	while main.loading != null: await _w(0.3)
	await _w(1.0)
	Hud.close_dialog()
	if OS.get_environment("DIL") == "en":
		Game.settings["lang"] = "en"
		LazyFx.g("Lang").apply("en")
	var pl = Game.player
	var TB = TailedBeasts
	Game.profile["level"] = 120
	Game.profile["rank"] = 4
	pl.max_chakra = 3000.0
	pl.chakra = 3000.0
	var MD = LazyFx.g("Modes")
	var BM = LazyFx.g("BijuModes")
	TB.make_jinchuriki("son_goku", true)
	var g: float = TB.trust()
	_s("başlangıç güveni", is_equal_approx(g, 8.0), g)
	# yaşananlar
	pl.combat.modes.cloak.set_level(2)
	await _w(0.3)
	for i in 12: BijuBag.olay("dovus")
	_s("birlikte dövüş dönem sınırı", TB.trust() <= g + 3.01 and TB.trust() > g + 2.0, TB.trust())
	BijuBag.olay("masum")
	_s("sivil ölümü düşürür", TB.trust() < g + 3.0, TB.trust())
	# her canavarın her dileği doğuyor mu
	for id in BijuBag.DILEK:
		TB.beasts()[id] = {"state": "sealed_player", "trust": 10.0}
		var gor := {}
		for k in 40:
			BijuBag.kayit(id).erase("dilek")
			if BijuBag.yeni_dilek(id):
				gor[BijuBag.dilek(id)["tur"]] = BijuBag.dilek_yazi(id)
		print("BA dilek ", id, " ", gor)
		if id != "son_goku": TB.beasts()[id] = {"state": "wild", "trust": 0.0}
	# dilek yerine gelsin
	var b: Dictionary = BijuBag.kayit("son_goku")
	b["trust"] = 15.0
	b["dilek"] = {"i": 2, "tur": "cenk", "n": 0.0, "hedef": 5.0}
	for i in 5: BijuBag.ilerle("son_goku", 1.0)
	_s("dilek tamam", not b.has("dilek") and TB.trust() > 23.0, TB.trust())
	# kademe şartları
	pl.combat.modes.cloak.set_level(0)
	for v in [10.0, 25.0, 45.0, 65.0, 85.0, 100.0]:
		b["trust"] = v
		b["unbound"] = v >= 60.0
		print("BA güven %d: chakra modu «%s» bağ «%s» baryon «%s» kusursuz %s bedel %.2f yardım %s" % [int(v), MD.lock_reason("biju_chakra"), BM.lock_reason(2), BM.lock_reason(3), pl.combat.modes.cloak.perfect(), BijuBag.bedel("son_goku"), str(BijuBag.yardim(v))])
	# isteyerek çekilen kuyruk
	b["unbound"] = false
	for v in [10.0, 45.0]:
		b["trust"] = v
		pl.combat.modes.cloak.set_level(0)
		for k in 6:
			MD.select("cloak")
			MD.tap()
			await _w(0.1)
		print("BA güven %d kontrolsüz en çok kuyruk %d" % [int(v), pl.combat.modes.cloak.level])
	pl.combat.modes.cloak.set_level(0)
	# menü
	b["trust"] = 47.0
	b["dilek"] = {"i": 1, "tur": "zirve", "n": 0.0, "hedef": 1.0, "yer": [100.0, 50.0, 100.0]}
	LazyFx.g("Menus").ninja_menu(main, "beasts")
	await _w(0.8)
	await _cek("menu")
	main.resume()
	await _w(0.4)
	# zihin dünyası
	b["dilek"] = {"i": 0, "tur": "ad", "n": 0.0, "hedef": 1.0}
	TB.enter_mindscape()
	await _w(3.5)
	await _kafes("zihin_kapali")
	TB._mind_dialog()
	await _w(3.0)
	_yaz_dialog("zihin")
	await _cek("zihin_pencere")
	_s("ada seslen", _bas("Ona adıyla seslen"))
	await _w(0.4)
	_yaz_dialog("ad")
	var nm := BijuBag.ad("son_goku")
	_s("doğru ad", _bas(nm))
	await _w(0.4)
	_yaz_dialog("cevap")
	_s("dilek adla bitti", bool(b.get("adi_bildi", false)) and not b.has("dilek"), TB.trust())
	Hud.close_dialog()
	pl.hp = 10.0
	for k in 4: print("BA güç iste: ", BijuBag.guc_iste("son_goku"), " can %.0f güven %.1f" % [pl.hp, TB.trust()])
	b["trust"] = 82.0
	TB._mind_dialog()
	await _w(0.4)
	_yaz_dialog("dost")
	_s("kafesi birlikte açın", _bas("Kafesi birlikte açın") and TB.bound())
	await _w(0.5)
	Hud.close_dialog()
	TB.exit_mindscape()
	await _w(2.5)
	TB.enter_mindscape()
	await _w(3.5)
	await _kafes("zihin_acik")
	TB.exit_mindscape()
	await _w(2.0)
	# köy taşıyıcıları
	for id in TB.LAIRS:
		var h: Dictionary = TB.host_of(id)
		if not h.is_empty():
			print("BA taşıyıcı %s: kontrol %s irade %.2f bağ %.0f" % [id, TB.host_controls(id, h), float(h.get("will", 0.5)), TB.host_bond(id, h)])
	TB._host_train()
	print("BA BITTI")
	get_tree().quit()
