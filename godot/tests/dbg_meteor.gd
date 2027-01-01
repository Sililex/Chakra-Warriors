extends Node
## Yıkılır / yanar ağaç: ağır vuruş devirir, düşman vuruşu da devirir, ateş yakar ve yayılır, su söndürür, zayıf vuruş dokunmaz
const TB := preload("res://scripts/world/tree_break.gd")
var main: Node
var cam: Camera3D
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _cek(ad: String) -> void:
	await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://../_tmp/agac/%s.png" % ad)

func _bak(p: Vector3, uz: float, yuk: float) -> void:
	var k := p + Vector3(uz * 0.8, 0, uz * 0.6)
	k.y = maxf(Game.terrain_height(k.x, k.z), p.y) + yuk
	cam.global_position = k
	cam.look_at(p + Vector3.UP * yuk * 0.7)

## yakındaki, henüz sağlam, boyu aralıkta ağaç
func _sec(p: Vector3, lo: float, hi: float) -> Array:
	var en: Array = []
	var eu := INF
	for a in TB.yakin(p, 200.0):
		var e: Dictionary = a[0]
		if e["gizli"].has(a[1]) or e["kucuk"]:
			continue
		var x: Transform3D = e["xfs"][a[1]]
		var h: float = e["boy"] * x.basis.get_scale().x
		var u := x.origin.distance_to(p)
		if h > lo and h < hi and u < eu:
			eu = u
			en = [e, a[1], x, h]
	return en

func _say(hal: String) -> int:
	var n := 0
	for s in TB.durum.values():
		if s["hal"] == hal:
			n += 1
	return n

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	WorldAkatsuki.D()   # Akatsuki verisi yeni oyunda dünya simülasyonu çağırınca doğar; sığınak dışı kurulsun
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	Cheats.weather = OS.get_environment("HAVA")   # bos = ulkenin kendi havasi
	Hud.visible = false
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	pl.set_physics_process(false)
	pl.visible = false
	cam = Camera3D.new()
	cam.far = 6000.0
	cam.fov = 65.0
	get_tree().current_scene.add_child(cam)
	cam.make_current()
	var q := OS.get_environment("YER").split_floats(",")
	var p := Vector3(q[0], 0, q[1])
	p.y = Game.terrain_height(p.x, p.z)
	pl.global_position = p + Vector3.UP * 3.0
	await _w(9.0)
	Game.profile["ironman"] = false
	pl.max_chakra = 99999.0
	pl.max_hp = 99999.0
	pl.hp = 99999.0
	for cfg in [["durgun 12 m", 12.0, 0.0], ["durgun 25 m", 25.0, 0.0], ["durgun 60 m", 60.0, 0.0], ["kosan 25 m", 25.0, 12.0]]:
		pl.global_position = p + Vector3.UP * 0.3
		var a = Enemy.archetype("rogue", 0)
		a["respawn"] = false
		a["jutsu"] = []
		var e = Enemy.new()
		e.setup(a)
		get_tree().current_scene.add_child(e)
		var hy := p + Vector3(0, 0, -float(cfg[1]))
		hy.y = Game.ground_height(hy.x, hy.z) + 0.1
		e.global_position = hy
		e.set_physics_process(false)
		await _w(0.4)
		e.max_hp = 999999.0
		e.hp = 999999.0
		pl.combat.lock_target = e
		_bak(p + Vector3(0, 0, -40), 170.0, 45.0)
		Jutsu.execute(pl, "tengai_shinsei", e)
		var h0: float = e.hp
		var t0 := Time.get_ticks_msec()
		var yaz := ""
		var foto := false
		while Time.get_ticks_msec() - t0 < 8500:
			await get_tree().process_frame
			if not is_instance_valid(e): break
			if float(cfg[2]) > 0.0:
				var n: Vector3 = e.global_position + Vector3(float(cfg[2]) * get_process_delta_time(), 0, 0)
				n.y = Game.ground_height(n.x, n.z) + 0.1
				e.global_position = n
			if e.hp < h0:
				yaz += " %.1f sn: %.0f" % [(Time.get_ticks_msec() - t0) / 1000.0, h0 - e.hp]
				h0 = e.hp
			if not foto and Time.get_ticks_msec() - t0 > 4300:
				foto = true
				await _cek("meteor_" + String(cfg[0]).replace(" ", "_"))
		print("YANGIN meteor %s -> hasar %.0f |%s | oyuncu can kaybi %.0f, yuksekligi %.1f" % [cfg[0], 999999.0 - e.hp, yaz, 99999.0 - pl.hp, pl.global_position.y - p.y])
		print("YANGIN   Guc 100 / 200 / 300 ninjanin cani: %.0f / %.0f / %.0f" % [Stats.ninja_hp(100.0), Stats.ninja_hp(200.0), Stats.ninja_hp(300.0)])
		e.queue_free()
		for g in get_tree().get_nodes_in_group("tengai_fx"): g.queue_free()
		await _w(0.6)
	await _bitir()

var _ok_n := 0
func _olc(ad: String) -> void:
	var f0 := Engine.get_process_frames()
	var t0 := Time.get_ticks_usec()
	var cpu := 0.0
	var gpu := 0.0
	var k := 0
	var rid := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(rid, true)
	while Time.get_ticks_usec() - t0 < 3000000:
		await get_tree().process_frame
		cpu += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(rid)
		k += 1
	print("YANGIN %-24s FPS %.1f  kart %.1f ms  islem %.1f ms  cizim %d  ucgen %.1fM" % [ad, (Engine.get_process_frames() - f0) * 1000000.0 / (Time.get_ticks_usec() - t0), gpu / k, cpu / k,
		Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6])

func _bitir() -> void:
	print("YANGIN BITTI")
	Game.delete_slot(96)
	Game.profile = {}
	get_tree().quit()
