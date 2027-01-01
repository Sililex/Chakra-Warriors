extends Node
## Öğrenciye Sennin modu: şart, teklif, birlikte meditasyon, taşlaşma, üç denge, dövüşte açma. Bahçede.
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _foto(ad: String, n: Node3D, az := 0.6, m := 3.6) -> void:
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.fov = 50.0
	cam.global_position = n.global_position + Vector3(sin(n.facing + PI + az) * m, 1.5, cos(n.facing + PI + az) * m)
	cam.look_at(n.global_position + Vector3.UP * 0.7)
	cam.make_current()
	for i in 4: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/gorev/sage_%s.jpg" % ad), 0.88)
	cam.queue_free()
func _ok(ad: String, iyi: bool, ek = "") -> void:
	print("SO %s %s %s" % ["OK  " if iyi else "KÖTÜ", ad, str(ek)])
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(110.0, true, false, true).timeout.connect(func(): print("DN sure doldu"); get_tree().quit())
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "kısa", "hair": Color(0.3, 0.3, 0.36), "eye": Color(0.2,0.2,0.2), "skin": Color(0.9,0.75,0.62), "top": Color(0.4, 0.4, 0.5), "pants": Color(0.2,0.2,0.25)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "": await Interiors.inst.exit()
	var pr: Dictionary = Game.profile
	pr["level"] = 90; pr["rank"] = 3
	pr["skills"].append("sage")
	var pl = Game.player
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 1, 0))
	await _w(1.0)
	PupilSquad.form(false)
	var S = LazyFx.g("SageOgret")
	var id: String = PupilSquad.ids()[0]
	var f: Dictionary = Friends.all()[id]
	f["pupil_lv"] = 20.0
	var o: Array = S.options(id)
	_ok("secenek var", o.size() == 1)
	o[0]["cb"].call()
	_ok("guc yetmez", not f.has("sage_yol"), Hud.last_dialog); Hud.close_dialog()
	f["pupil_lv"] = 75.0
	S.options(id)[0]["cb"].call()
	_ok("soz verdi", f.get("sage_yol", false)); Hud.close_dialog()
	Progress._sage_falls()
	await _w(0.3)
	print("SO bilge: ", Hud.last_options.map(func(x): return x["label"]))
	var b: Array = S.bilge_opts()
	Hud.close_dialog()
	b[0]["cb"].call()
	await _w(1.5)
	var M = S.inst
	_ok("yaninda oturuyor", M != null and M.n != null, M.n.global_position.distance_to(pl.global_position) if M else "")
	await _foto("1_otur", M.n)
	# fazla enerji -> taş
	Input.action_press("charge")
	var t0 := Time.get_ticks_msec()
	while M.tas <= 0.0 and Time.get_ticks_msec() - t0 < 14000: await _w(0.05)
	Input.action_release("charge")
	_ok("tasa dondu", M.tas > 0.0, "%.1f sn" % ((Time.get_ticks_msec() - t0) / 1000.0))
	await _w(0.4)
	await _foto("2_tas", M.n)
	await _w(4.5)
	_ok("uyandi", M.tas <= 0.0)
	for k in 3:
		Input.action_press("charge")
		t0 = Time.get_ticks_msec()
		while M.e < 0.88 and Time.get_ticks_msec() - t0 < 14000 and M.tas <= 0.0: await get_tree().process_frame
		if k == 0: await _foto("3_denge", M.n)
		if k == 2: M.e = 0.9
		Input.action_release("charge")
		await _w(0.25)
		print("SO deneme ", k, " ", f.get("sage_deneme", 0), " tas ", M.tas_n)
		if M.tas > 0.0: await _w(4.5)
	_ok("ogrendi", f.has("sage"), f.get("sage", ""))
	if f.has("sage"): await _foto("4_oldu", M.n)
	f["sage"] = "sümüklü"
	await _w(8.0)
	_ok("sahne kapandi", S.inst == null)
	Hud.close_dialog()
	var a: Dictionary = Friends.arch(f)
	_ok("dovuste modu biliyor", "sennin_modo" in a["jutsu"], a["jutsu"])
	var e = PupilSquad.new(); main.add_child(e); e.set_process(false)
	var nod = e._spawn(id)
	var d := Enemy.new()
	var da: Dictionary = Enemy.archetype("genin_rival", 0)
	da["hp"] = 99999.0
	d.setup(da)
	get_tree().current_scene.add_child(d)
	d.global_position = pl.global_position + Vector3(0, 0.5, 12)
	d.max_hp = 99999.0; d.hp = 99999.0
	nod.target = d
	t0 = Time.get_ticks_msec()
	while not nod.buffs.has("sennin_modo") and Time.get_ticks_msec() - t0 < 20000: await _w(0.1)
	print("SO npc chakra ", nod.chakra, "/", nod.max_chakra, " yeter ", nod._chakra_yeter("sennin_modo"), " engel [", LazyFx.g("CanonRules").block(nod, "sennin_modo"), "] uyar ", LazyFx.g("Modes").npc_uyar(nod, "sennin_modo"), " hedef ", nod.target, " uzak ", nod.global_position.distance_to(d.global_position), " durum ", nod.state, " jutsu ", nod.arch.get("jutsu"), " jfail ", nod._jfail_ids, " oldu ", nod.is_dead())
	_ok("dovuste acti", nod.buffs.has("sennin_modo"), "%.1f sn, guc %d" % [(Time.get_ticks_msec() - t0) / 1000.0, nod.level])
	await _w(2.0)
	await _foto("5_dovus", nod, 0.2, 2.4)
	print("DN bitti")
	get_tree().quit()
