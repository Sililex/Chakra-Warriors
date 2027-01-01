extends Node
## Yol karşılaşması ödülü bir kez verilir: her olayın kişisiyle ödülden sonra tekrar tekrar konuşulur, kazanç değişmemeli.
## Ayrıca süresi dolan (haydutları yenilmemiş) olay ödül vermez ve bitmiş olayın açık kalan penceresi yeni olayı bozmaz.
var main: Node
var bad := 0
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ok(c: bool, s: String) -> void:
	if not c:
		bad += 1
	print("EF ", "OK   " if c else "HATA ", s)
func _snap() -> Dictionary:
	var d := {}
	for k in Game.profile:
		d[k] = JSON.stringify(Game.profile[k])
	return d
func _gain(a: Dictionary) -> Array:
	var b := _snap()
	return b.keys().filter(func(k): return a.get(k, "") != b[k] and k in ["ryo", "xp", "level", "gear", "inventory", "rep", "enc_mem", "bingo", "flags"])
func _press(i := 0) -> void:
	var o: Array = Hud.last_options
	Hud.close_dialog()
	if o.size() > i:
		o[i]["cb"].call()
func _talk(n: Node) -> void:
	Hud.last_options = []
	n.talk()
	_press()
func _npc_of(kind: String) -> Node:
	for n in Encounters.cur["nodes"]:
		if is_instance_valid(n) and n is EncounterNPC and n.on_talk.is_valid():
			return n
	print("EF kişi yok: ", kind)
	return null
func _clear_foes() -> void:
	for e in Encounters.cur.get("foes", []):
		if is_instance_valid(e):
			e.queue_free()
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.9, 0.4, 0.1), "bottom": Color(0.1, 0.15, 0.3), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2), "village": "konoha", "age": "adult"}
	main._start_new_game()
	await _w(3.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	if Interiors.inst != null:
		Interiors.inst.exit()
	await _w(1.0)
	var pl = main.player
	var v = Game.village("konoha")
	var w = Game.from_map(Vector2(float(v["x"]) + float(v["r"]) + 700.0, float(v["y"])))
	pl.respawn(Vector3(w.x, Game.ground_height(w.x, w.z) + 1.0, w.z))
	await _w(2.0)
	Encounters.set_process(false)
	for kind in ["merchant", "wounded", "wounded", "wounded", "wounded", "wounded_rogue", "wounded_rogue", "wounded_rogue", "hunter", "performers", "shrine", "merchant_return", "contact", "child_gift"]:
		for k in ["merchant", "contact", "child"]:
			Encounters._take(k)
			Encounters.remember({"k": k, "name": "Test " + k, "vid": "konoha"})
		Encounters.start(kind)
		await get_tree().process_frame
		var n = _npc_of(kind)
		if n == null:
			bad += 1
			continue
		Game.profile["ryo"] = 5000
		pl.chakra = pl.max_chakra
		var s0 := _snap()
		if kind in ["merchant", "hunter"]:
			_talk(n)
			if kind == "merchant":
				_ok(_gain(s0).is_empty(), "merchant: haydutlar dururken ödül yok")
			_clear_foes()
			await get_tree().process_frame
		_talk(n)
		var first := _gain(s0)
		_ok(not first.is_empty() or kind == "shrine", "%s ilk ödül %s" % [kind, first])
		var amb: bool = not Encounters.cur.is_empty()
		var s1 := _snap()
		pl.hp = pl.max_hp * 0.5
		var hp0: float = pl.hp
		for i in 5:
			pl.chakra = pl.max_chakra
			_talk(n)
		var again := _gain(s1)
		_ok(again.is_empty() and pl.hp < hp0 + pl.max_hp * 0.2, "%s 5 kez daha konuşuldu: kazanç=%s can=%.0f->%.0f pusu=%s olay=%s" % [kind, again, hp0, pl.hp, amb, Encounters.cur.keys()])
		pl.hp = pl.max_hp
		Encounters._abort()
		Encounters.cur = {}
		if is_instance_valid(n):
			n.queue_free()
	# süresi dolan olay: haydutlar yaşarken kapanan olayın tüccarı ödül vermez
	Encounters.start("merchant")
	var m = _npc_of("merchant")
	var s2 := _snap()
	Encounters.finish(5.0)
	_talk(m)
	_ok(_gain(s2).is_empty(), "süresi dolan tüccar kazanç=%s" % [_gain(s2)])
	Encounters.cur = {}
	# pencere açıkken biten olay: eski düğme ödül vermez, olay kaydını bozmaz
	Encounters.start("wounded")
	var y = _npc_of("wounded")
	y.talk()
	Encounters.finish(5.0)
	var s3 := _snap()
	_press()
	_ok(_gain(s3).is_empty() and Encounters.cur.is_empty(), "biten yaralının eski penceresi kazanç=%s" % [_gain(s3)])
	Encounters.cur = {}
	Encounters.start("hunter")
	var h = _npc_of("hunter")
	h.talk()
	Encounters.finish(5.0)
	_press()
	_ok(Encounters.cur.is_empty(), "biten izcinin eski penceresi olay=%s" % [Encounters.cur.keys()])
	Encounters.cur = {}
	Encounters.start("duel")
	var a = Encounters.cur["a"]
	var b = Encounters.cur["b"]
	Encounters.finish(5.0)
	Encounters._side(a, b)
	_ok(Encounters.cur.is_empty(), "biten düelloda taraf seçimi olay=%s" % [Encounters.cur.keys()])
	Encounters.cur = {}
	Encounters.set_process(true)
	print("EF SONUÇ ", "TEMİZ" if bad == 0 else "%d HATA" % bad)
	get_tree().quit()
