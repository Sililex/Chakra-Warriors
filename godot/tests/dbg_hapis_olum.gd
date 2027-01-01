extends Node
## Hapiste ölüm: Ironman değilken kayıt silinmez, çocuk olsa bile aynı karakter sığınakta uyanır (köy hapishanesi + Hōzuki); Ironman'de silinir
var main: Node
var C
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _hal(ad: String) -> void:
	var pl = main.player
	var ev: Array = Interact.items.filter(func(i): return String(i.get("kind", "")) == "evidence_store")
	print("SO %s kayit=%s ad=%s hapiste=%s icerde='%s' can=%d/%d siginaga=%.0f depo=%d depo_uzak=%.0f kilit=%.1f ryo=%d" % [ad, FileAccess.file_exists(Game.save_path(96)) , Game.profile.get("name", "-"), C.D().get("in", false), Interiors.inst.inside, pl.hp, pl.max_hp, pl.global_position.distance_to(Orgs.hideout_spawn()), ev.size(), pl.global_position.distance_to(ev[0]["pos"]) if not ev.is_empty() else -1.0, pl.input_locked, int(Game.profile["ryo"])])
func _hapse(vid: String) -> void:
	C.begin(vid)
	await _w(1.0)
	C._to_prison()
	await _w(4.0)
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.2, 0.3), "bottom": Color(0.1, 0.15, 0.3), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	await _w(6.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	C = LazyFx.g("Capture")
	Orgs.flags()["rogue"] = true
	Game.profile["ryo"] = 5000
	Game.save_game()
	_hal("BAS")
	await _hapse("konoha")
	for i in 40:
		if not C.D().get("in", false): break
		C._pass_day()
	await _w(12.0)
	_hal("KONOHA")
	C._clear_evidence()
	C.restore()
	await _hapse("hozuki")
	C.D()["solitary"] = 3
	C._solitary("deneme")
	await _w(12.0)
	_hal("HOZUKI")
	C._clear_evidence()
	Game.profile["ironman"] = true
	await _hapse("konoha")
	C._die("hapishanede açlık ve hastalıktan öldü")
	await _w(12.0)
	print("SO IRONMAN profil_bos=%s kayit=%s ozet=%s" % [Game.profile.is_empty(), FileAccess.file_exists(Game.save_path(96)) , get_tree().root.get_children().any(func(n): return n.get_script() != null and String(n.get_script().resource_path).ends_with("son_ekran.gd"))])
	Game.delete_slot(96)
	Game.profile = {}
	get_tree().quit()
