extends Node
## Kurama modları kapandıktan sonra zihin dünyasına girilebiliyor mu (gerçek B tuşu)
var main: Node
var pl
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _b(s: float) -> void:
	var e := InputEventAction.new(); e.action = "gates"; e.pressed = true
	Input.parse_input_event(e)
	await _w(s)
	var r := InputEventAction.new(); r.action = "gates"; r.pressed = false
	Input.parse_input_event(r)
	await _w(0.15)
func _dur(ad: String) -> void:
	var m = pl.combat.modes
	var M = LazyFx.g("Modes")
	print("ZM   %s: acik %s [%s] pelerin %d link %s avatar %s tier %d basili %.2f zihin %s bufflar %s | yakin dusman %s" % [ad, M.any_on(), ",".join(Array(M.all_ids()).filter(func(i): return M.is_on(i))), m.cloak.level, m.cloak.get_meta("link", false), m.cloak.get_meta("avatar", false), LazyFx.g("BijuModes").tier, m.mode_held, TailedBeasts.mind != null, Buffs.active.keys() if "active" in Buffs else "?", Combat.nearest_enemy(pl, 40.0)])
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await _w(1.0)
	while main.loading != null: await _w(0.3)
	await _w(1.0)
	Hud.close_dialog()
	pl = main.player
	var pr = Game.profile
	pr["mastery"] = {"chakra": 300.0, "dayaniklilik": 300.0, "hiz": 300.0, "ninjutsu": 300.0, "taijutsu": 300.0, "genjutsu": 300.0}
	pr["level"] = 250
	pr["rank"] = 5
	Mastery.refresh_level(pr)
	pl.max_hp = 9000.0
	pl.hp = 9000.0
	pl.max_chakra = 9000.0
	pl.chakra = 9000.0
	TailedBeasts.make_jinchuriki("kurama", true)
	var k: Dictionary = load("res://scripts/core/biju_bag.gd").kayit("kurama")
	k["trust"] = 100.0
	k["unbound"] = true
	TailedBeasts.teach_beast_arts()
	await _w(0.8)
	var M = LazyFx.g("Modes")
	print("ZM modlar ", M.owned_ids(), " guc ", Mastery.power(pr), " kilit ", M.lock_reason("biju_link"), " / ", M.lock_reason("biju_baryon"))
	for i in 40:
		if Interiors.inst.inside == "" and not Interiors.inst.busy: break
		if not Interiors.inst.busy: Interiors.inst.exit()
		await _w(0.3)
	await _w(6.0)
	var kl = null
	for i in 30:
		kl = Combat.nearest_enemy(pl, 38.0)
		if kl != null: break
		await _w(0.5)
	print("ZM sokakta, eski kontrolun dusman saydigi: ", kl, " takim ", kl.get("team") if kl else "-", " yeni kontrol: ", Combat.tehdit_var(pl, 40.0))
	await _yol("koyde kontrolsuz pelerin", false, "cloak", 2, "dis")
	await _yol("koyde tam kontrol bag modu", true, "biju_link", 1, "dis")
	TailedBeasts.beasts()["kurama"]["unbound"] = true
	M._reopen.clear()
	var a := Enemy.archetype("rogue", 0)
	a["no_world"] = true
	var e := Enemy.new()
	e.setup(a)
	main.add_child(e)
	e.global_position = pl.global_position + Vector3(9, 0.5, 0)
	await _w(0.3)
	print("ZM %s gercek dusman tehdit sayilir" % ["OK" if Combat.tehdit_var(pl, 40.0) else "HATA"])
	await _b(1.3)
	await _w(0.6)
	print("ZM %s dusman varken zihne girilmez, tam donusum" % ["OK" if TailedBeasts.mind == null and pl.combat.modes.cloak.level == 6 else "HATA"])
	print("ZM BITTI")
	get_tree().quit()
func _gir() -> bool:
	await _b(1.3)
	await _w(1.4)
	return TailedBeasts.mind != null and TailedBeasts.mind.has_meta("arrived")
func _cik() -> void:
	Hud.close_dialog()
	TailedBeasts.exit_mindscape()
	await _w(1.5)
func _yol(ad: String, bagli: bool, mod: String, n: int, tur: String) -> void:
	var M = LazyFx.g("Modes")
	TailedBeasts.beasts()["kurama"]["unbound"] = bagli
	TailedBeasts.beasts()["kurama"]["trust"] = 100.0 if bagli else 1.0
	M._reopen.clear()
	Buffs.remove("mode_tired")
	pl.hp = pl.max_hp
	pl.chakra = pl.max_chakra
	M.select(mod)
	if tur.begins_with("ic"):
		print("ZM   ilk giris ", await _gir())
	for i in n:
		await _b(0.1)
		await _w(0.9)
	if tur == "sizinti":
		var a := Enemy.archetype("rogue", 0)
		a["no_world"] = true
		var e := Enemy.new()
		e.setup(a)
		main.add_child(e)
		e.global_position = pl.global_position + Vector3(12, 0.3, 0)
		pl.hp = pl.max_hp * 0.38
		await _w(2.0)
		_dur(ad + " sizdi")
		e.queue_free()
		pl.hp = pl.max_hp
		await _w(9.0)
	_dur(ad + " acik")
	if tur == "ic_acik":
		await _cik()
	await _b(0.6)
	await _w(0.8)
	_dur(ad + " kapatildi")
	if tur == "ic_kapat":
		await _cik()
	var ok: bool = await _gir()
	print("ZM %s %s" % ["OK" if ok else "HATA", ad])
	if not ok: _dur("giremedi")
	if TailedBeasts.mind != null: await _cik()
