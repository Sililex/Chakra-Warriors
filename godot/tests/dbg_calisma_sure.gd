extends Node
## Mühür çalışma penceresinde bir denemenin süresi: mühür başına 0.35 sn basan oyuncu, gerçek tuşlarla denge; ayrıca yaratma ekranı görüntüsü (TR / EN)
var main: Node
func _w(t: float) -> void: await get_tree().create_timer(t, true, false, true).timeout
func _tus(k: int, b := true) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.keycode = k
	e.pressed = b
	Input.parse_input_event(e)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.start_creator(96)
	LazyFx.g("Menus")._ctab = "kimlik"
	for d in ["tr", "en"]:
		LazyFx.g("Lang").set_lang(d) if LazyFx.g("Lang").has_method("set_lang") else null
		main.creator_state["yil_dk"] = 40 if d == "tr" else 60
		LazyFx.g("Menus").creator(main, main.creator_state, main._update_preview, main._start_new_game.bind(true))
		await _w(3.0)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("res://../_tmp/isik/yarat_%s.jpg" % d, 0.9)
	await main._start_new_game(true)
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	print("SURE yil_dk ", Game.profile.get("yil_dk"), " hiz ", Aging.age_rate())
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	await _w(2.0)
	Hud.close_dialog()
	var pl = Game.player
	var pr: Dictionary = Game.profile
	pr["elements"] = ["katon", "suiton", "fuuton", "doton", "raiton"]
	if not pr.has("mastery"): pr["mastery"] = {}
	for m in ["ninjutsu", "taijutsu", "genjutsu", "kenjutsu", "chakra", "dayaniklilik", "shurikenjutsu", "fuinjutsu", "iryo", "kuchiyose"]: pr["mastery"][m] = 100.0
	pr["level"] = 100
	pl.apply_profile_stats()
	var C = LazyFx.g("JutsuCalisma")
	var gor := {}
	for k in Data.jutsu:
		var jj = Data.jutsu[k]
		if String(k).begins_with("_") or not jj is Dictionary or k in pr["learned"] or C.engel(k) != "": continue
		var el := String(jj.get("element", ""))
		var ss: int = (jj.get("seals", []) as Array).size()
		if not el in ["katon", "suiton", "raiton", "doton", "fuuton", "futon"] or not ss in [1, 3, 5] or gor.has(el + str(ss)) or C.gerekli(k) < 5: continue
		gor[el + str(ss)] = true
		var w = load("res://scripts/ui/muhur_calisma.gd").ac(k)
		await _w(0.3)
		w._basla()
		var t0 := Time.get_ticks_msec()
		var once: int = C.yapilan(k)
		var bas := false
		var son := 0
		var anlar := []
		while is_instance_valid(w) and C.yapilan(k) < once + 3 and Time.get_ticks_msec() - t0 < 25000:
			pl.chakra = pl.max_chakra
			if w.faz == "muhur" and Time.get_ticks_msec() - son > 350:
				son = Time.get_ticks_msec()
				_tus(C.tuslar()[C.MUHURLER.find(String(w.sira[w.idx]))])
			elif w.faz == "denge":
				var ist: bool = (w.ibre + w.hiz * 0.35 > w.bant) == (el == "katon")
				if ist != bas:
					bas = ist
					_tus(KEY_SPACE, bas)
			if C.yapilan(k) > once + anlar.size(): anlar.append(snappedf((Time.get_ticks_msec() - t0) / 1000.0, 0.1))
			await get_tree().process_frame
		_tus(KEY_SPACE, false)
		print("SURE %s %s muhur %d gerekli %d  uc kusursuz: %s sn  son yazi %s" % [k, el, ss, C.gerekli(k), anlar, w.yazi if is_instance_valid(w) else "-"])
		if is_instance_valid(w): w.kapat()
		await _w(0.4)
	print("SURE BITTI")
	get_tree().quit()
