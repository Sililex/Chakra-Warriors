extends Node
## Kan sistemi çekimi (test bahçesi): darbe, kesik, duvar, göl
var main: Node
const D := "../_tmp/kan/"
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(D + ad + ".png")
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	get_tree().create_timer(95.0).timeout.connect(func(): get_tree().quit())
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var at: Vector3 = Game.TEST_BAHCE
	at.y = Game.ground_height(at.x, at.z) + 0.1
	pl.respawn(at)
	await _w(2.0)
	Hud.close_dialog()
	Hud.visible = false
	pl.set_physics_process(false)
	pl.global_position = at
	pl.rotation.y = 0.0
	Game.profile["age"] = 24
	pl.rebuild_model()
	var cam := Camera3D.new()
	cam.fov = 42.0
	main.add_child(cam)
	cam.make_current()
	var Y = LazyFx.g("Yara")
	var b0: Vector3 = at
	# çimensiz görüş: kişiler yüksekte bir taban üstünde
	var tb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(40, 1, 40)
	cs.shape = bx
	tb.add_child(cs)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = bx.size
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color(0.55, 0.52, 0.46)
	bm.material = mt
	mi.mesh = bm
	tb.add_child(mi)
	main.add_child(tb)
	tb.global_position = b0 + Vector3(0, 4.0, 0)
	at = b0 + Vector3(0, 4.52, 0)
	pl.global_position = at
	await _w(0.6)
	# 1) oyuncunun üstünde kan
	pl.max_hp = 1000.0
	var e := Enemy.new()
	e.setup(Enemy.archetype("rogue", 1))
	main.add_child(e)
	e.set_physics_process(false)
	e.global_position = at + Vector3(0, 0, -1.6)
	e.rotation.y = PI
	cam.look_at_from_position(at + Vector3(0.9, 1.3, -1.9), at + Vector3(0, 0.95, 0))
	FX.kan().hazirla()
	e.queue_free()
	pl.set_physics_process(true)
	Game.set_meta("sandbox", true)
	pl.max_hp = 99999.0
	pl.hp = 99999.0
	# düşman Susanoo'su: açılır, oyuncu uzaklaşınca söner; uzaktayken göz yorulmaz
	var u := Enemy.new()
	u.setup(Enemy.archetype("rogue", 8))
	main.add_child(u)
	u.global_position = at + Vector3(0, 0, -12)
	u.set_meta("eyes", {"kind": 4, "lv": 3, "ms_style": "sasuke"})
	u.set_meta("ems", false)
	u.max_chakra = 9000.0
	u.chakra = 9000.0
	u.hp = u.max_hp * 0.45
	u.target = pl
	u.rotation.y = PI
	await _w(6.0)
	print("KAN2 dusman susanoo acik ", u.has_meta("ea_susanoo"), " kor ", u.get_meta("ms_blind", 0.0), " dev_boy ", Combat.dev_boy(u), " hedef ", u.target == pl)
	cam.make_current()
	cam.look_at_from_position(u.global_position + Vector3(30, 14, 30), u.global_position + Vector3(0, 7, 0))
	await _w(0.1)
	await _cek("npc_sus")
	pl.set_physics_process(false)
	pl.global_position = at + Vector3(0, 0, 100)
	u.target = null
	var k0 := float(u.get_meta("ms_blind", 0.0))
	await _w(8.0)
	print("KAN2 uzaklasinca susanoo ", u.has_meta("ea_susanoo"), " guard ", u.arch.get("guard"), " kor ", k0, " -> ", u.get_meta("ms_blind", 0.0), " sakin ", u._sakin)
	u.queue_free()
	get_tree().quit()
