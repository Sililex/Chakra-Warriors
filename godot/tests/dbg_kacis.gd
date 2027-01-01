extends Node
## Köy sokağında halk ne zaman kaçar: kuklaya vurunca kaçmaz, gerçek düşmana vurunca kaçar. "KC ..." satırları
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _tik() -> void:
	for b in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT; e.pressed = b
		Input.parse_input_event(e)
		await _w(0.03)
func _say() -> Array:
	var k = Combat.kalabalik
	var yakin := 0; var kacan := 0
	for i in k.har.size():
		if k.har[i] == k.YOK: continue
		if k.konum(i).distance_to(Game.player.global_position) > 26.0: continue
		yakin += 1
		if k.har[i] == k.KACAR or k.korku[i] > k.saat: kacan += 1
	return [yakin, kacan]
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "uzumaki", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.75, 0.2, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.1, 0.1, 0.12), "eye_r": {"kind": 0}, "eye_l": {"kind": 0}}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(1.5)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	var pl = Game.player
	Game.profile["clock"] = floorf(float(Game.profile.get("clock", 0.0)))
	# kalabalık bir yer: köy merkezine doğru halkın en sık olduğu nokta
	await _w(12.0)
	var k = Combat.kalabalik
	var iyi := -1; var cok := 0
	for i in range(0, k.har.size(), 7):
		if k.har[i] == k.YOK: continue
		var n := 0
		for j in range(0, k.har.size(), 3):
			if k.har[j] != k.YOK and k.konum(j).distance_to(k.konum(i)) < 20.0: n += 1
		if n > cok: cok = n; iyi = i
	if iyi < 0: print("KC KÖTÜ halk yok"); get_tree().quit(); return
	pl.global_position = k.konum(iyi) + Vector3.UP * 0.3
	Interiors.inst._prev[pl.get_instance_id()] = pl.global_position
	Interiors.inst._safe[pl.get_instance_id()] = pl.global_position
	pl.fight_until = 0.0
	await _w(6.0)
	print("KC önce yakın/kaçan %s" % [_say()])
	var dm = TrainingDummy.new()
	get_tree().current_scene.add_child(dm)
	dm.global_position = pl.global_position + pl.face_dir() * 1.5
	await _w(0.6)
	var h0: float = Game.now()
	for i in 6:
		await _tik(); await _w(0.45)
	await _w(1.5)
	var s: Array = _say()
	print("KC %s kuklaya vurunca yakın/kaçan %s, savaş hâli %s, sokak: %s" % ["tamam" if s[1] == 0 else "KÖTÜ", s, pl.in_fight(), h0])
	dm.queue_free()
	await _w(0.5)
	var e = Enemy.new()
	e.setup(Enemy.archetype("rogue", 0))
	get_tree().current_scene.add_child(e)
	e.global_position = pl.global_position + pl.face_dir() * 1.7
	e.team = "enemy"
	e.max_hp = 90000.0; e.hp = e.max_hp
	pl.max_hp = 90000.0; pl.hp = pl.max_hp
	await _w(0.6)
	for i in 8:
		await _tik(); await _w(0.45)
	await _w(1.0)
	s = _say()
	print("KC %s gerçek dövüşte yakın/kaçan %s, savaş hâli %s" % ["tamam" if s[1] > 0 else "KÖTÜ", s, pl.in_fight()])
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image(); im.resize(1280, 720)
	im.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/kacis.jpg", 0.88)
	print("KC BITTI")
	get_tree().quit()
