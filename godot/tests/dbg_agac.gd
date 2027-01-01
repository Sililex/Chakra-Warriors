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
	pl.global_position = p + Vector3.UP
	cam.global_position = p + Vector3(0, 12, 0)
	await _w(14.0)
	print("AGAC cevrede ", TB.yakin(p, 200.0).size(), " kayit ", TB.kayit.size())
	# 1 zayıf vuruş
	var a := _sec(p, 7.0, 22.0)
	if a.is_empty():
		print("AGAC HATA orta boy agac yok")
		get_tree().quit()
		return
	var o: Vector3 = (a[2] as Transform3D).origin
	print("AGAC secilen %s boy %.1f" % [a[0]["nm"], a[3]])
	_bak(o, 24.0, 7.0)
	await _w(1.0)
	await _cek("0_once")
	WorldDamage.impact(o + Vector3(1.0, 1.4, 0), 0.6, {"dmg": 10.0, "kind": "light", "attacker": pl})
	await _w(0.4)
	print("AGAC zayif vurus dokunmadi ", TB.durum.is_empty())
	# 2 oyuncunun ağır vuruşu
	WorldDamage.impact(o + Vector3(1.0, 1.4, 0.3), 2.0, {"dmg": 90.0, "kind": "heavy", "attacker": pl})
	await _w(0.35)
	await _cek("1_kirildi")
	await _w(0.9)
	await _cek("2_dusuyor")
	await _w(2.5)
	await _cek("3_yatti")
	print("AGAC devrilen ", _say("yik"))
	# 3 düşmanın vuruşu
	var n0 := TB.durum.size()
	var b := _sec(o, 7.0, 22.0)
	var dus = null
	for f in get_tree().get_nodes_in_group("fighters"):
		if f != pl:
			dus = f
			break
	WorldDamage.impact((b[2] as Transform3D).origin + Vector3(0, 1.4, 1.0), 2.0, {"dmg": 90.0, "kind": "heavy", "attacker": dus})
	await _w(3.0)
	print("AGAC dusman vurusu devirdi ", TB.durum.size() > n0, " vuran ", dus)
	# 4 ateş
	var c := _sec(o, 7.0, 40.0)   # ilk ağacın açık bakış yeri korunur: öteki noktada kamera dalın içinde kalıyordu
	var co: Vector3 = (c[2] as Transform3D).origin
	cam.look_at(co + Vector3.UP * c[3] * 0.5)
	await _w(1.0)
	WorldDamage.impact(co + Vector3(0, 2, 0), 2.0, {"dmg": 40.0, "kind": "heavy", "element": "katon", "attacker": pl})
	await _w(3.0)
	print("AGAC yanan ", _say("yan"))
	await _cek("4_yaniyor3")
	await _w(5.0)
	await _cek("5_yaniyor8")
	print("AGAC 8 sn yanan ", _say("yan"), " komur ", _say("komur"), " FPS ", Engine.get_frames_per_second())
	await _w(10.0)
	await _cek("6_yaniyor18")
	print("AGAC 18 sn yanan ", _say("yan"), " komur ", _say("komur"), " FPS ", Engine.get_frames_per_second())
	# 5 su
	var y0 := _say("yan")
	for s in TB.durum.values():
		if s["hal"] == "yan":
			WorldDamage.impact((s["xf"] as Transform3D).origin + Vector3.UP * 2.0, 5.0, {"dmg": 40.0, "kind": "heavy", "element": "suiton", "attacker": pl})
	await _w(1.5)
	print("AGAC su: once ", y0, " sonra yanan ", _say("yan"))
	await _w(6.0)
	await _cek("7_sondu")
	print("AGAC bitti toplam ", TB.durum.size(), " FPS ", Engine.get_frames_per_second())
	get_tree().quit()
