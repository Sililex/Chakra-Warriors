extends Node
## 4-10 kuyruk modları: görünüş + vuruş. BIDS=son_goku,kokuo.. KISIM=gor|vur|mek CINS=m|f GECE=1; TEST_ALANI=1
var main: Node
var cc: Camera3D
var pl
var _k := []
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout
func _tus(a: String, b: bool) -> void:
	var e := InputEventAction.new()
	e.action = a
	e.pressed = b
	Input.parse_input_event(e)
func _process(_d: float) -> void:
	if cc != null and _k.size() == 4 and pl != null:
		var f: Vector3 = pl.face_dir().rotated(Vector3.UP, deg_to_rad(_k[0]))
		cc.global_position = pl.global_position + f * _k[1] + Vector3.UP * _k[2]
		cc.look_at(pl.global_position + Vector3.UP * _k[3])
func _ac(b: String) -> void:
	var BM = LazyFx.g("BijuModes")
	BM.stop()
	Game.profile["jinchuriki"] = "" if b == "jubi" else b
	Game.profile["jubi_jinchuriki"] = b == "jubi"
	await _w(0.2)
	var t0 := Time.get_ticks_usec()
	if b == "kurama":
		LazyFx.g("NinjutsuFXA").barion_modo(LazyFx.g("PathJutsu").get_pinst(), pl, null) if OS.get_environment("KADEME") == "3" else LazyFx.g("NinjutsuFXC").kyubi_chakura_modo(LazyFx.g("PathJutsu").get_pinst(), pl, null)
	else:
		BM.start(maxi(1, int(OS.get_environment("KADEME"))))
	print("SO acilis %s %.0f ms" % [b, (Time.get_ticks_usec() - t0) / 1000.0])
	await _w(1.6)
func _ready() -> void:
	process_priority = 200
	await get_tree().process_frame
	var g0 := OS.get_environment("CINS") if OS.get_environment("CINS") != "" else "m"
	main.shot_dir = "D:/Naruto 3D Game/_tmp/mod/oyun"
	main.creator_state = {"slot": 3, "name": "Test", "gender": g0, "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "kumo", "element": "katon", "hair_style": "s1" if g0 == "m" else "f1", "hair": Color(0.2, 0.13, 0.08), "top": Color(0.3, 0.3, 0.5), "bottom": Color(0.2, 0.2, 0.25), "eyes": Color(0.3, 0.2, 0.1), "eye": Color(0.3, 0.2, 0.1)}
	main._start_new_game()
	pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(2.0)
	for _i in 40:
		if not main.get("loading") and Engine.get_frames_per_second() > 20: break
		await _w(0.5)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	main.world.env.time_of_day = 0.95 if OS.get_environment("GECE") != "" else 0.42
	for n in main.world.find_children("*", "MultiMeshInstance3D", true, false):
		n.visible = false
	pl.max_chakra = 2000.0
	pl.chakra = 2000.0
	cc = Camera3D.new()
	main.add_child(cc)
	cc.fov = 38.0
	cc.make_current()
	var B := OS.get_environment("BIDS").split(",")
	for b in B:
		pl.chakra = 2000.0
		pl.hp = pl.max_hp
		await _ac(b)
		var g = LazyFx.g("SunaGarasu").bul(pl)
		if g == null:
			print("SO %s KURULMADI" % b)
			continue
		var ad := ("bary_" if OS.get_environment("KADEME") == "3" else "km_") + "%s_%s%s" % [g0, b.left(4), "_g" if OS.get_environment("GECE") != "" else ""]
		if OS.get_environment("KISIM") == "vur":
			var cf: Vector3 = pl.cam_forward()
			pl.global_position += cf * 13.0   # açılışta kabaran zeminden uzağa
			pl.global_position.y = Game.ground_height(pl.global_position.x, pl.global_position.z) + 0.05
			pl.facing = atan2(-cf.x, -cf.z)
			await _w(0.4)
			await _vur(g, ad)
		else:
			for q in [["on", 28.0, 3.9, 1.4, 1.05], ["arka", 200.0, 3.9, 1.6, 1.05], ["yuz", 14.0, 1.45, 1.65, 1.5]]:
				_k = q.slice(1)
				await _w(0.25)
				await main.shot("%s_%s" % [ad, q[0]])
			if OS.get_environment("KOS") == "0": continue
			_k = [80.0, 5.0, 1.3, 1.0]
			_tus("forward", true)
			await _w(1.3)
			await main.shot("%s_kos" % ad)
			_tus("forward", false)
			await _w(0.4)
	print("SO BITTI")
	get_tree().quit()
func _kukla(uz: float):
	var e := Enemy.new()
	var ar = Enemy.archetype("rogue", 0)
	ar["respawn"] = false
	e.setup(ar)
	main.actors.add_child(e)
	e.global_position = pl.global_position + pl.face_dir() * uz
	e.max_hp = 1e6
	e.hp = 1e6
	e.max_chakra = 500.0
	e.chakra = 500.0
	e.process_mode = Node.PROCESS_MODE_INHERIT
	e.set_process(false)
	return e
func _vur(g, ad: String) -> void:
	var e = _kukla(float(OS.get_environment("UZ")) if OS.get_environment("UZ") != "" else 2.6)
	await _w(0.2)
	e.set_physics_process(OS.get_environment("CANLI") != "")
	_k = [68.0, 7.6, 1.9, 1.0] if OS.get_environment("KAM") == "" else [150.0, 6.5, 2.6, 1.0]
	var h0: float = e.hp
	var c0: float = pl.chakra
	_tus("attack", true)
	await _w(1.35)
	await main.shot(ad + "_v0")
	_tus("attack", false)
	for i in 30:
		await get_tree().process_frame
		if g.evre >= 2: break
	var an := 0.0
	var son := 0.0
	for q in ([0.36, 0.7, 1.1, 1.9] if OS.get_environment("SIK") == "" else [0.18, 0.36, 0.6, 0.9, 1.3, 2.0, 3.2]):
		await _w(q - son)
		son = q
		an += 1
		await main.shot("%s_v%d" % [ad, int(an)])
	print("SO vurus %s hasar=%.0f chakra=%.0f durum=%s yer=%d evre=%d konum=%s" % [ad, h0 - e.hp if is_instance_valid(e) else -1.0, c0 - pl.chakra, e.statuses if is_instance_valid(e) else {}, LazyFx.g("KuyrukMod").Yer.hepsi.size(), g.evre if is_instance_valid(g) else -1, e.global_position - pl.global_position if is_instance_valid(e) else null])
	if is_instance_valid(e):
		e.queue_free()
	for d in LazyFx.g("KuyrukMod").Yer.hepsi.duplicate():
		d._bit()
	await _w(0.8)
