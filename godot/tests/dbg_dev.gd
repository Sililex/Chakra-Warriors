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
	var b := TailedBeast.new()
	b.setup("kurama")
	main.add_child(b)
	b.global_position = at + Vector3(0, -4, -130)
	b.set_physics_process(false)
	await _w(1.0)
	var t0 := Time.get_ticks_usec()
	var g: PackedVector3Array = b.rig.govde()
	print("KAN govde nokta ", g.size(), " pay ", b.rig.govde_pay(), " us ", Time.get_ticks_usec() - t0)
	var bas: Vector3 = b.rig.head.global_position
	var uz := g[0]
	for q in g:
		if q.distance_to(b.global_position) > uz.distance_to(b.global_position): uz = q
	print("KAN bas ", b.hit_test(bas, 1.0), " kuyruk ucu ", b.hit_test(uz, 1.0), " uc uzaklik ", uz.distance_to(b.global_position), " ustunde 25 m ", b.hit_test(Vector3(uz.x, 300, uz.z), 1.0))
	t0 = Time.get_ticks_usec()
	for k in 20: b.hit_test(Vector3(0, 900, 0), 1.0); b.hit_test(at + Vector3(0, 5, -60), 1.0)
	print("KAN 40 sorgu us ", Time.get_ticks_usec() - t0)
	pl.facing = 0.0
	pl.yaw = 0.0
	pl.combat.toggle_lock()
	print("KAN kilit ", pl.combat.lock_target == b, " nisan bas farki ", Combat.nisan(b).distance_to(bas))
	# Susanoo kademe 5
	Game.profile["eyes"] = Game.profile.get("eyes", {})
	var ey = pl.combat.modes.eyes
	var sn := Susanoo.new()
	pl.add_child(sn)
	sn.build(Game.profile, 5, pl.model)
	ey.susanoo = true
	ey.susanoo_node = sn
	ey.set_process(false)
	ey.set_physics_process(false)
	LazyFx.g("BeastSus").cam(pl)
	pl.max_chakra = 9999.0
	pl.chakra = 9999.0
	pl.cam.make_current()
	Hud.visible = true
	await _w(0.6)
	await _cek("dev_arka")
	cam.make_current()
	cam.far = 4000.0
	cam.look_at_from_position(at + Vector3(260, 70, 60), at + Vector3(0, 40, -50))
	await _w(0.1)
	await _cek("dev_yan")
	print("KAN dev boy ", Combat.dev_boy(pl), " adim ", Combat.dev_adim(Combat.dev_boy(pl)))
	pl._jump()
	print("KAN zipla hizi ", pl.velocity.y)
	await _w(3.0)
	pl.global_position = Vector3(at.x, at.y, b.global_position.z + 62.0)
	var h0: float = b.hp
	var hz: Array = Combat.hit_zone(pl, pl.global_position, Vector3(0, 0, -1), Susanoo.TIER_HEIGHT[5] * 0.85, 65.0, 70.0, {"dmg": 200.0, "kind": "heavy"})
	print("KAN savurus deger ", hz.size(), " hasar ", h0 - b.hp)
	hz = Combat.hit_zone(pl, pl.global_position, Vector3(0, 0, 1), Susanoo.TIER_HEIGHT[5] * 0.85, 65.0, 70.0, {"dmg": 200.0, "kind": "heavy"})
	print("KAN arkaya savurus ", hz.size())
	h0 = b.hp
	sn.swipe(pl, Vector3(0, 0, -1))
	cam.look_at_from_position(pl.global_position + Vector3(120, 50, 20), pl.global_position + Vector3(0, 30, -30))
	await _w(0.45)
	await _cek("dev_vur")
	await _w(0.6)
	print("KAN swipe hasar ", h0 - b.hp)
	# Kurama resim genjutsusu ustalık kazancı
	ey.susanoo = false
	ey.susanoo_node = null
	sn.queue_free()
	LazyFx.g("BeastSus").cam(pl)
	Game.profile["clan"] = "kurama"
	LazyFx.g("SpecialSlots").refresh(Game.profile)
	pl.global_position = b.global_position + Vector3(0, 2, 18)
	pl.combat.lock_target = b
	pl.chakra = 9999.0
	var M = LazyFx.g("Mastery")
	var g0: float = M.get_v(Game.profile, "genjutsu")
	LazyFx.g("SpecialSlots").cast(pl, "kurama_e")
	print("KAN genjutsu ", g0, " -> ", M.get_v(Game.profile, "genjutsu"), " atis ", Game.profile.get("jcast", {}).get("kurama_e", 0))
	get_tree().quit()
