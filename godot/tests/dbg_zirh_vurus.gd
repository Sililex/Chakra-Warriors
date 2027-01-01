extends Node
## Kuyruklu canavar + Susanoo zırhı: düz vuruş gerçek tuşla; IDS=kurama,gyuki  SIL=kilic,cift_kilic (sırayla) KARE=kare sayısı
var main: Node
var pl
var cc: Camera3D
var dk := {}
func _process(_dt: float) -> void:
	if pl:
		pl.chakra = pl.max_chakra
		pl.hp = pl.max_hp
func _w(s: float) -> void: await get_tree().create_timer(s).timeout
func _bas(a: String) -> void:
	for b in [true, false]:
		var e := InputEventAction.new(); e.action = a; e.pressed = b
		pl.combat._unhandled_input(e)
func _kare() -> Image:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.convert(Image.FORMAT_RGB8); im.resize(640, 360, Image.INTERPOLATE_BILINEAR)
	return im
func _sayfa(ks: Array, ad: String, su := 4) -> void:
	var s := Image.create(640 * su, 360 * int(ceil(ks.size() / float(su))), false, Image.FORMAT_RGB8)
	for i in ks.size(): s.blit_rect(ks[i], Rect2i(0, 0, 640, 360), Vector2i((i % su) * 640, (i / su) * 360))
	s.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/%s.jpg" % ad, 0.88)
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "uchiha", "element": "katon", "hair_style": "dağınık", "hair": Color(0.08, 0.08, 0.1), "top": Color(0.15, 0.2, 0.35), "eye": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	pl = main.player
	Cheats.weather = "açık"
	var pr = Game.profile
	Gear.grant(pr, "goz_ems", "sag_goz", null, null, {"lvl": 3, "origin": "dogustan"})
	Gear.grant(pr, "goz_ems", "sol_goz", null, null, {"lvl": 3, "origin": "dogustan"})
	Gear.apply_look(pr); pl.rebuild_model()
	pl.max_chakra = 9999999
	Susanoo.config(pr)["mastery"] = 99999.0
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	var v = Game.village("suna")
	var yer: Vector3 = Game.from_map(Vector2(v["x"], v["y"] + float(v["r"]) + 500))
	for i in 40:   # açılış perdesi kalksın, ev sekansı bitsin
		await _w(1.0)
		if Interiors.inst.inside != "": await Interiors.inst.exit()
		if (main.loading == null or not is_instance_valid(main.loading) or not main.loading.visible) and i > 8: break
	pl.respawn(yer)
	main.world.env.time_of_day = 0.45
	await _w(4.0)
	if pl.global_position.distance_to(yer) > 60.0: pl.respawn(yer); await _w(3.0)
	print("ZV yer ", pl.global_position.snapped(Vector3.ONE), " hedef ", yer.snapped(Vector3.ONE))
	Hud.close_dialog(); Hud.show_game_hud(false)
	var eyes = pl.combat.modes.eyes
	eyes.toggle(); await _w(0.4)
	cc = Camera3D.new(); main.add_child(cc); cc.fov = 50.0; cc.far = 6000.0
	var sil := OS.get_environment("SIL").split(",", false)
	var si := 0
	for id in OS.get_environment("IDS").split(","):
		var wp: String = sil[si % sil.size()] if sil.size() > 0 else "kilic"
		si += 1
		Susanoo.config(pr).merge({"color": Susanoo.COLORS[si % Susanoo.COLORS.size()], "weapon": wp, "wings": false, "tier_pref": 5}, true)
		TailedBeasts.make_jinchuriki(id)
		TailedBeasts.beasts()[id]["trust"] = 100.0
		var cl: BeastCloak = pl.combat.modes.cloak
		cl.set_level(6); await _w(1.0)
		eyes._start_susanoo(); await _w(1.5)
		var h: float = cl.rig.height_m
		var bs = cl.rig.get_node_or_null("BeastSus")
		var g: Vector3 = pl.global_position
		var f: Vector3 = pl.face_dir()
		var r := f.cross(Vector3.UP).normalized()
		var ctr := g + Vector3.UP * h * 0.5
		var ds: Array = []
		for k in 3:
			var e = Enemy.new(); e.setup(Enemy.archetype("rogue", 0)); e.max_hp = 50000.0; e.hp = 50000.0
			get_tree().current_scene.add_child(e)
			var ep := g + f * h * (0.45 + 0.12 * k) + r * h * 0.12 * (k - 1)
			ep.y = Game.ground_height(ep.x, ep.z) + 0.5
			e.global_position = ep; e.home = ep
			ds.append(e)
		print("ZV ", id, " silah ", wp, " giyildi ", bs != null, " kademe ", eyes.susanoo_node.tier, " boy ", snappedf(h, 0.1), " sırt kolu ", bs.back_arms.size() if bs else -1)
		var ks: Array = []
		for s in [ctr + (f + r * 0.6).normalized() * h * 2.4 + Vector3.UP * h * 0.2, ctr + r * h * 2.4, ctr - (f - r * 0.5).normalized() * h * 2.4 + Vector3.UP * h * 0.5, ctr + (f - r * 0.6).normalized() * h * 1.5 + Vector3.UP * h * 0.3]:
			cc.make_current(); cc.global_position = s; cc.look_at(ctr); await _w(0.3); ks.append(await _kare())
		var n := int(OS.get_environment("KARE")) if OS.get_environment("KARE") != "" else 6
		for vur in 4:
			var c0 := []; for e in ds: c0.append(e.hp if is_instance_valid(e) else 0.0)
			var ch0: float = pl.max_chakra
			pl.chakra = ch0
			Engine.time_scale = 1.0
			_bas("attack")
			Engine.time_scale = 0.25   # kare alma yavaşlığı izi seyreltmesin
			var har: String = cl.rig.action
			var har_s: float = cl.rig.action_dur
			for k in n:
				cc.global_position = ctr + (f * 0.75 + r).normalized() * h * 2.3 + Vector3.UP * h * 0.25; cc.look_at(ctr + f * h * 0.3); cc.make_current()
				if OS.get_environment("GOZ") != "": pl.cam.make_current()   # oyuncunun kendi kamerası
				await _w(har_s / n * 0.9)
				if OS.get_environment("IZLE") != "":
					var cu := get_viewport().get_camera_3d()
					for c in get_tree().current_scene.get_children():
						if c is MeshInstance3D and c.material_override is ShaderMaterial and c.scale.x > 30.0:
							var on: Vector3 = c.to_global(Vector3(0, 0, -1)); var s1: Vector3 = c.to_global(Vector3(sin(1.2), 0, -cos(1.2))); var s2: Vector3 = c.to_global(Vector3(-sin(1.2), 0, -cos(1.2)))
							print("ZV   hilal t ", c.material_override.get_shader_parameter("t"), " kamera ", cu.get_path(), " ", cu.global_position.snapped(Vector3.ONE), " ön ", on.snapped(Vector3.ONE), " ekranda ", cu.unproject_position(on), " ", cu.unproject_position(s1), " ", cu.unproject_position(s2), " arkada ", cu.is_position_behind(on), " zemin ", Game.ground_height(on.x, on.z), " canavar ", pl.global_position.snapped(Vector3.ONE), " f ", (-cl.rig.global_transform.basis.z).snapped(Vector3.ONE * 0.01))
				ks.append(await _kare())
			var az := 0.0
			for i in ds.size(): az += c0[i] - (ds[i].hp if is_instance_valid(ds[i]) else 0.0)
			print("ZV ", id, " vuruş ", vur + 1, " hareket '", har, "' ", har_s, " sn, hasar ", snappedf(az, 1.0))
			Engine.time_scale = 1.0
			await _w(0.12)
		_sayfa(ks, "zirh%s_%s_%s" % [OS.get_environment("GOZ"), id, wp], 6 if n == 6 else 4)
		for e in ds: if is_instance_valid(e): e.queue_free()
		cl.set_level(0); await _w(0.8)
		eyes._end_susanoo(); await _w(0.6)
	if OS.get_environment("NPC") != "":   # jinchūriki düşmanın zırhlı canavarı: aynı görünüş, aynı güç
		var b = TailedBeast.new(); b.setup("shukaku")
		get_tree().current_scene.add_child(b)
		b.global_position = pl.global_position + Vector3(0, 0, -45); b.home = b.global_position
		await _w(1.5)
		var e2 = Enemy.new(); e2.setup(Enemy.archetype("rogue", 0)); get_tree().current_scene.add_child(e2)
		e2.global_position = b.global_position + Vector3(20, 0, 0); e2.set_meta("eyes", {"kind": 5}); e2.arch["beast"] = "shukaku"
		var d0: float = b._dmg(26.0)
		load("res://scripts/core/world_ambition.gd").beast_armor(b, e2)
		await _w(0.6)
		var bz = b.rig.get_node_or_null("BeastSus")
		print("ZV NPC giyildi ", bz != null, " hasar ", snappedf(d0, 0.1), " -> ", snappedf(b._dmg(26.0), 0.1), " silah ", bz.silahlar.size() if bz else -1)
		var ks2: Array = []; var hp0: float = pl.hp
		for i in 16:
			var gg: Vector3 = b.global_position
			cc.make_current(); cc.global_position = gg + Vector3(150, 60, 90); cc.look_at(gg + Vector3.UP * 30.0)
			await _w(0.35); ks2.append(await _kare())
			if i % 4 == 3: print("ZV NPC hareket '", b.rig.action, "' izler ", bz.izler.size() if is_instance_valid(bz) else -1, " saldırı ", b.atk)
		_sayfa(ks2, "zirh_npc")
	print("ZV BITTI")
	get_tree().quit()
