extends Node
## Yükleme / ev girişi / ev çıkışı sürerken ana menüye dönülürse: hata yok, yükleme ekranı ve karartma kalkar, eski yükleme
## sonra açılan oyuna karışmaz. "YM ..." satırları; ayrıca çıktıda SCRIPT ERROR olmamalı.
var main: Node
var bad := 0


func _ok(what: String, ok: bool) -> void:
	bad += int(not ok)
	print("YM %s %s" % ["tamam" if ok else "HATA", what])


func _new(vid: String, nm: String) -> void:
	main.creator_state = {"slot": 3, "name": nm, "gender": "m", "clan": "none", "village": vid, "element": "doton", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()


func _menu() -> void:
	Game.profile = {}   # test kaydı yazılmasın
	main.to_main_menu()


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _screens() -> int:
	var n := 0
	for c in Hud.root.get_children():
		n += int(c.get_script() == preload("res://scripts/ui/loading_screen.gd") and not c.is_queued_for_deletion())
	return n


## cond doğru olana dek bekle (en çok sec saniye)
func _until(cond: Callable, sec: float) -> bool:
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < sec * 1000.0:
		if cond.call():
			return true
		await get_tree().process_frame
	return false


func _home() -> bool:
	return await _until(func(): return main.loading == null and Interiors.inst.inside == "home_player" and not Interiors.inst.busy, 60.0)


func _ready() -> void:
	await get_tree().process_frame
	# 1) yükleme sürerken menü
	_new("konoha", "Bir")
	await _frames(30)
	_ok("yükleme ekranı açık", _screens() == 1)
	_menu()
	await get_tree().create_timer(5.0).timeout
	_ok("menüde yükleme ekranı kalmadı (%d)" % _screens(), _screens() == 0 and main.loading == null)
	_ok("menüde kalındı", main.mode == "menu" and Game.player == null and Interiors.inst.inside == "")
	# 2) yükleme sürerken menü, hemen yeni oyun
	_new("konoha", "İki")
	await _frames(30)
	_menu()
	await _frames(3)
	_new("konoha", "Üç")
	var me = main.player
	var early := false
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 60000 and not (main.loading == null and Interiors.inst.inside != ""):
		if main.loading != null and main.player != null and main.player.is_physics_processing() and Time.get_ticks_msec() - t0 > 100:
			early = true
		await get_tree().process_frame
	_ok("eski yükleme yeni oyunu erken başlatmadı", not early)
	_ok("yeni oyun kendi evinde açıldı", await _home() and main.player == me and _screens() == 0)
	# 3) evden çıkış kararırken menü
	Interiors.inst.exit()
	await _frames(3)
	_menu()
	await get_tree().create_timer(3.0).timeout
	_ok("çıkışta menü: karartma %.2f, meşgul %s, içeride '%s'" % [Interiors.inst.fade.color.a, Interiors.inst.busy, Interiors.inst.inside], Interiors.inst.fade.color.a < 0.01 and not Interiors.inst.busy and Interiors.inst.inside == "")
	Interiors.inst.busy = false
	# 4) eve giriş kararırken menü, sonra yeni oyun
	_new("konoha", "Dört")
	await _until(func(): return Interiors.inst.busy, 60.0)
	_menu()
	await get_tree().create_timer(4.0).timeout
	_ok("girişte menü: karartma %.2f, meşgul %s, içeride '%s'" % [Interiors.inst.fade.color.a, Interiors.inst.busy, Interiors.inst.inside], Interiors.inst.fade.color.a < 0.01 and not Interiors.inst.busy and Interiors.inst.inside == "")
	_new("konoha", "Beş")
	_ok("sonraki oyun kendi evinde açıldı", await _home() and main.player != null and main.player.is_physics_processing())
	# 5) normal kapı geçişi, oda değiştirme ve içeriden menüye dönüş bozulmadı
	var it: Dictionary = Interiors.inst.door
	await Interiors.inst.exit()
	_ok("normal çıkış", Interiors.inst.inside == "" and not Interiors.inst.busy and main.player.global_position.y < 1000.0)
	await Interiors.inst.enter(it)
	_ok("normal giriş", Interiors.inst.inside == "home_player" and not Interiors.inst.busy and Interiors.inst.fade.color.a < 0.01)
	await Interiors.inst.switch_room("konsey", "konoha")
	_ok("oda değiştirme", Interiors.inst.inside == "konsey" and not Interiors.inst.busy and Interiors.inst.fade.color.a < 0.01)
	_menu()
	await _frames(5)
	_ok("içeriden menü: oda kapandı", Interiors.inst.inside == "" and Interiors.inst.room == null)
	# 6) oyuncunun yolu: yüklenirken Esc, duraklat menüsünden ana menü; başka köyde
	_new("kiri", "Altı")
	await _frames(30)
	var ev := InputEventAction.new()
	ev.action = "pause"
	ev.pressed = true
	main._route(ev)
	_ok("yüklenirken Esc duraklatıyor", Game.paused)
	await _frames(20)
	_menu()
	await get_tree().create_timer(3.0).timeout
	_ok("duraklatıp menü", _screens() == 0 and main.mode == "menu" and not get_tree().paused)
	_new("kiri", "Yedi")
	_ok("Kiri'de yeni oyun evde", await _home() and main.player != null and main.player.is_physics_processing() and _screens() == 0)
	print("YM BITTI hata=%d" % bad)
	get_tree().quit()
