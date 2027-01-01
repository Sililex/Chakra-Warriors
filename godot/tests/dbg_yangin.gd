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
	# yüklü alandaki en sık büyük ağaç öbeği
	var en := 0
	var yer := p
	for hc in TB.kayit.keys():
		var orta := Vector3((hc.x + 0.5) * TB.HC, 0, (hc.y + 0.5) * TB.HC)
		if Vector2(orta.x - p.x, orta.z - p.z).length() > 450.0: continue
		for a in TB.yakin(orta, 24.0).slice(0, 3):
			if a[0]["kucuk"]: continue
			var o: Vector3 = a[0]["xfs"][a[1]].origin
			var say := TB.yakin(o, 30.0).filter(func(b): return not b[0]["kucuk"]).size()
			if say > en:
				en = say
				yer = o
	print("YANGIN en sik yer %s, buyuk agac %d" % [yer, en])
	p = yer
	pl.global_position = p + Vector3.UP * 3.0
	await _w(6.0)
	_bak(p, 38.0, 9.0)
	await _w(4.0)
	print("YANGIN yakinda agac %d" % TB.yakin(p, 40.0).size())
	await _olc("ates yok")
	var n := 0
	for a in TB.yakin(p, 32.0):
		if a[0]["gizli"].has(a[1]) or a[0]["kucuk"]: continue
		TB.tutustur(WorldDamage, a[0], a[1], 9)   # 9: yayilmasin, sayi sabit kalsin
		n += 1
		if n >= 16: break
	for st in TB.durum.values(): st["omur"] = 400.0
	for b in WorldDamage.blazes: b.set_meta("end", 1e12)
	_ok_n = n
	if n == 0:
		print("YANGIN GECERSIZ: yakilacak agac yok")
		await _bitir()
		return
	print("YANGIN yakilan %d, alevli %d" % [n, WorldDamage.blazes.size()])
	await _w(3.5)
	await _olc("yaniyor")
	await _cek("yangin_" + OS.get_environment("ETIKET"))
	var gr := {"alev dilleri": [], "duman+kivilcim": [], "isik": [], "agac modeli": []}
	for b in WorldDamage.blazes:
		gr["alev dilleri"].append(b.get_meta("tongues"))
		for c in b.get_children():
			if c is GPUParticles3D: gr["duman+kivilcim"].append(c)
			elif c is OmniLight3D: gr["isik"].append(c)
	for st in TB.durum.values(): gr["agac modeli"].append(st["dugum"])
	for k in gr:
		for c in gr[k]: c.visible = false
		await _w(0.6)
		await _olc("kapali: " + k)
		for c in gr[k]: c.visible = true
	for c in gr["agac modeli"]: c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	await _w(0.6)
	await _olc("kapali: agac golgesi")
	for c in gr["agac modeli"]: c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	for k in gr:
		for c in gr[k]: c.visible = false
	await _w(0.6)
	await _olc("hepsi kapali")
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
