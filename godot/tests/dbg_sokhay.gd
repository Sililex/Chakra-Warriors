extends Node
## Sokak hayvanları + öküz arabası oyunun içinde: 6 kedi (6 hâl), köpekler, yürüyen kervan. Görüntü: _tmp/vadi/h_*.png
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://../_tmp/vadi/h_%s.png" % ad)
	print("HAY resim ", ad, " FPS ", Engine.get_frames_per_second())

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.3, 0.5)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	Cheats.weather = "clear"
	Hud.visible = false
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	pl.set_physics_process(false)
	pl.visible = false
	var o := Vector3(-500, 0, 930)
	o.y = Game.terrain_height(o.x, o.z)
	pl.global_position = o + Vector3(6, 1, 4)
	var cam := Camera3D.new()
	cam.fov = 40.0
	get_tree().current_scene.add_child(cam)
	cam.global_position = o + Vector3(0, 1.0, 4.2)
	cam.look_at(o + Vector3(0, 0.22, 0))
	cam.make_current()
	await _w(9.0)
	var TA = LazyFx.g("TownAnimals")
	var rng := RandomNumberGenerator.new()
	var L: Array = []
	var haller := ["idle", "otur", "yala", "uyu", "sev", "walk"]
	for i in 6:
		rng.seed = i * 77 + 5
		var d: Dictionary = TA._kur("kedi", 1.25, TA.KURK[i])
		add_child(d["root"])
		d["root"].global_position = o + Vector3(-1.6 + i * 0.64, 0, 0)
		d["root"].global_position.y = Game.ground_height(d["root"].global_position.x, d["root"].global_position.z)
		d["root"].rotation.y = PI + 0.9 - i * 0.3
		TA.cal(d, haller[i])
		L.append(d)
	await _w(1.2)
	await _cek("kedi_on")
	for d in L:
		d["root"].rotation.y -= 1.7
	await _w(0.4)
	await _cek("kedi_yan")
	for d in L:
		d["root"].queue_free()
	# Mikan (kurdeleli) + üç köpek
	var m: Dictionary = TA.cat(rng, true)
	add_child(m["root"])
	m["root"].global_position = o + Vector3(-1.3, 0, 0.6)
	m["root"].rotation.y = PI + 0.4
	TA.cal(m, "otur")
	for i in 3:
		var dg: Dictionary = TA.dog(rng)
		add_child(dg["root"])
		dg["root"].global_position = o + Vector3(-0.3 + i * 0.95, 0, 0)
		dg["root"].rotation.y = PI + 0.8 - i * 0.7
		TA.yuru(dg, [0.0, 1.4, 6.0][i])
	await _w(1.0)
	await _cek("mikan_kopek")
	# öküz arabaları: yürür, tekerlek döner
	var ar: Array = []
	for i in 2:
		var ox: Dictionary = TA.ox()
		var c: Node3D = TA.araba(["kervan", "tuccar"][i])
		add_child(ox["root"]); add_child(c)
		ar.append([ox, c, -2.6 + i * 5.2])
	cam.fov = 55.0
	cam.global_position = o + Vector3(7.5, 3.0, -5.5)
	cam.look_at(o + Vector3(0, 0.9, 1.0))
	var t := 0.0
	var z0 := 9.0
	while t < 5.0:
		var dt := get_process_delta_time()
		t += dt
		for a in ar:
			var p: Vector3 = o + Vector3(a[2], 0, z0 - t * 1.4)
			a[0]["root"].global_position = Vector3(p.x, Game.ground_height(p.x, p.z), p.z)
			a[1].global_position = Vector3(p.x, Game.ground_height(p.x, p.z + 3.6), p.z + 3.6)
			TA.yuru(a[0], 1.4); TA.egim(a[0]["root"], 0.9); TA.araba_git(a[1])
		await get_tree().process_frame
	await _cek("araba")
	print("HAY teker ", ar[0][1].get_meta("teker")[0].rotation.x, " (beklenen yaklaşık ", -(5.0 * 1.4) / 0.72, ")")
	# gerçek sokak kedisi / köpeği: 20 sn içinde ne yapıyor
	var K: Array = []
	for i in 4:
		var c = LazyFx.g("CatNPC").new()
		c.ambient = true
		c.is_dog = i >= 2
		add_child(c)
		c.global_position = o + Vector3(-2 + i, 0.3, 0)
		K.append(c)
	for k in 5:
		await _w(3.0)
		for c in K:
			print("HAY gez %s hız %.2f klip %s yer %s" % ["köpek" if c.is_dog else "kedi", Vector2(c.velocity.x, c.velocity.z).length(), c.hay["anim"].current_animation, (c.global_position - o).snapped(Vector3.ONE * 0.1)])
	print("HAY bitti")
	get_tree().quit()
