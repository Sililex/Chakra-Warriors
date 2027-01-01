extends Node
## Suna-Garasu kuyruk dibi: duruş, koşu, yumruk / tekme, gerilme; erkek + kadın. CINS=m|f, TEST_ALANI=1
var main: Node
var cc: Camera3D
var pl
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout
func _bas(a: String, b: bool) -> void:
	var e := InputEventAction.new()
	e.action = a
	e.pressed = b
	Input.parse_input_event(e)
func _process(_d: float) -> void:
	if cc and pl:
		var f: Vector3 = pl.model.global_basis.z.normalized()   # model önü -Z: arka +Z
		cc.global_position = pl.global_position + (f * 1.3 + pl.model.global_basis.x.normalized() * 2.2) + Vector3.UP * 1.2
		cc.look_at(pl.global_position + Vector3.UP * 0.95 + f * 0.25)
func _ready() -> void:
	process_priority = 200
	await get_tree().process_frame
	var g := OS.get_environment("CINS")
	main.creator_state = {"slot": 3, "name": "Test", "gender": g, "clan": "none", "village": "suna", "element": "fuuton", "hair_style": "s1", "hair": Color(0.2, 0.13, 0.08), "top": Color(0.3, 0.3, 0.35), "pants": Color(0.2, 0.2, 0.22), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(2.5)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	main.world.env.time_of_day = 0.45
	pl.max_chakra = 500.0
	pl.chakra = 500.0
	Game.profile["jinchuriki"] = "shukaku"
	LazyFx.g("BijuModes").start(1)
	cc = Camera3D.new()
	main.add_child(cc)
	cc.fov = 42.0
	cc.make_current()
	await _w(2.5)
	var s = LazyFx.g("SunaGarasu").bul(pl)
	print("G2 kuruldu=%s dip=%s" % [s != null, s.dip if s else null])
	await main.shot("g2_%s_0dur" % g)
	_bas(OS.get_environment("ILERI"), true)
	for i in 3:
		await _w(0.6)
		await main.shot("g2_%s_1kos%d" % [g, i])
	print("G2 hiz=%.1f" % Vector2(pl.velocity.x, pl.velocity.z).length())
	_bas(OS.get_environment("ILERI"), false)
	await _w(0.8)
	for i in 5:
		_bas("attack", true)
		await _w(0.06)
		_bas("attack", false)
		await _w(0.16)
		await main.shot("g2_%s_2vur%d" % [g, i])
		await _w(0.12)
	await _w(1.0)
	_bas("attack", true)
	await _w(1.2)
	await main.shot("g2_%s_3ger" % g)
	_bas("attack", false)
	await _w(0.35)
	await main.shot("g2_%s_4inis" % g)
	print("G2 BITTI")
	get_tree().quit()
