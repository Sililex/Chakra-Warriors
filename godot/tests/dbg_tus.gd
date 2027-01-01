extends Node
## Gerçek tuş yolu: jutsu tuşuna kısa ve uzun basılır; yoğrulan pay, harcanan chakra ve hasar yazılır. İki tur: durarak ve koşarak.
var main: Node


func _bekle(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _tus(ad: String, bas: bool) -> void:
	var e: InputEvent = InputMap.action_get_events(ad)[0].duplicate()
	e.set("pressed", bas)
	Input.parse_input_event(e)


func _at(pl, i: int, tut: float, kos: bool) -> Array:
	pl.chakra = pl.max_chakra
	pl.hp = pl.max_hp
	pl.remove_meta("yogurma")
	Hud.msg_lbl.text = ""
	var c0: float = pl.chakra
	if kos:
		_tus("forward", true)
	_tus("slot%d" % (i + 1), true)
	await _bekle(tut)
	_tus("slot%d" % (i + 1), false)
	for k in 120:
		await get_tree().process_frame
		if pl.has_meta("yogurma"):
			break
	await _bekle(1.0)
	if kos:
		_tus("forward", false)
	await _bekle(1.5)
	return [float(pl.get_meta("yogurma", -1.0)), c0 - pl.chakra]


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1),
		"top": Color(0.15, 0.2, 0.33), "top2": Color(0.15, 0.15, 0.17), "pants": Color(0.15, 0.15, 0.17), "top_style": "ceket", "pants_style": "ninja", "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	await main._start_new_game()
	await _bekle(3.0)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		Interiors.inst.exit()
		await _bekle(1.5)
	var pl = main.player
	Game.profile["level"] = 60
	var ids := ["katon_goukakyuu", "katon_housenka", "doton_doryuheki", "suiton_suiryudan", "raiton_jibashi", "futon_daitoppa"]
	var kul: Array = []
	for id in ids:
		if Data.jutsu.has(id):
			kul.append(id)
	if kul.size() < 5:
		for el in ["katon", "doton", "raiton", "suiton", "futon"]:
			for f in DirAccess.get_files_at("res://scripts/combat/fx/%s_v2/" % el):
				var id := f.get_basename()
				if Data.jutsu.has(id) and Combat.yogurulur(Data.jutsu[id]) and not id in kul:
					kul.append(id)
					break
	var sl: Array = Game.profile["slots"]
	for i in mini(9, kul.size()):
		sl[i] = kul[i]
		if not kul[i] in Game.profile["learned"]:
			Game.profile["learned"].append(kul[i])
	Game.set_meta("sandbox", true)
	pl.apply_profile_stats()
	pl.max_chakra = 99999.0
	var mk: Vector3 = Missions.open_ground(pl.global_position, 60.0)
	pl.respawn(mk + Vector3.UP * 0.5)
	await _bekle(1.0)
	for kos in [true]:
		for i in mini(6, kul.size()):
			var a: Array = await _at(pl, i, 0.08, kos)
			var b: Array = await _at(pl, i, 3.0, kos)
			print("TUS %s %s kısa: x%.2f chakra %.0f | uzun: x%.2f chakra %.0f | %s" % ["koşarak" if kos else "durarak", kul[i], a[0], a[1], b[0], b[1], Hud.msg_lbl.text])
	print("TUS BITTI")
	get_tree().quit()
