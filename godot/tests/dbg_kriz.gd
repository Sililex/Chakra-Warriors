extends "res://tests/dbg_soen.gd"
func _mek3(g, S, BM) -> void:
	BM.stop()
	await _w(0.5)
	var P: Dictionary = Game.profile
	P["jinchuriki"] = "kurama"
	TailedBeasts.beasts()["kurama"] = {"state": "sealed_player", "trust": 5.0, "bas": true}
	P["flags"]["crime_heat"] = 0
	await _w(1.0)
	pl.max_hp = 1e5
	pl.hp = 1e5
	var cl = pl.combat.modes.cloak
	print("DN pelerin var=%s kontrollu=%s kacak=%s" % [cl != null, TailedBeasts.bound(), Orgs.is_rogue()])
	var dost = _dus(4.0, false)
	dost.team = "player"
	dost.max_hp = 150.0
	dost.hp = 150.0
	dost.set_meta("faction", "kumo")
	var dus = _dus(-6.0, false)
	dus.max_hp = 700.0
	dus.hp = 700.0
	dus.set_physics_process(false)
	dost.apply_status("burn", 20.0)
	var kl = Villager.new()
	kl.setup({"name": "Koylu"}) if kl.has_method("setup") else null
	main.actors.add_child(kl)
	kl.add_to_group("talkers")
	kl.global_position = pl.global_position + Vector3(9, 0, 3)
	await _w(0.8)
	print("DN once: dosta dusman=%s koylu gorunur=%s" % [Combat.hostile(pl, dost), kl.visible])
	cl.set_level(4)
	cl.rampage_t = 0.0
	cl._kriz_bek = -99.0
	cl._rampage()
	_k = [160.0, 9.0, 3.5, 1.0]
	var t0 := Game.now()
	var av := {}
	var foto := 0
	var kayip := 0.0
	var son_hp: float = pl.hp
	while cl.rampage_t > 0.0 and Game.now() - t0 < 20.0:
		await _w(0.25)
		kayip += maxf(0.0, son_hp - pl.hp)
		pl.hp = pl.max_hp
		son_hp = pl.hp
		if is_instance_valid(cl._av):
			var a := "dost" if cl._av == dost else ("dusman" if cl._av == dus else ("koylu" if cl._av == kl else "baska"))
			av[a] = int(av.get(a, 0)) + 1
		if foto < 3 and Game.now() - t0 > 1.5 + foto * 2.0:
			foto += 1
			get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/mod/oyun/kriz_%d.png" % foto)
	print("DN kriz surdu %.1f sn, avlar(ceyrek sn) %s" % [Game.now() - t0, av])
	print("DN dost hp=%.0f olu=%s | dusman hp=%.0f olu=%s | koylu gecerli=%s yerde=%s" % [dost.hp if is_instance_valid(dost) else -1.0, is_instance_valid(dost) and dost.is_dead(), dus.hp if is_instance_valid(dus) else -1.0, not is_instance_valid(dus) or dus.is_dead(), is_instance_valid(kl), kl.has_meta("kriz_yerde") if is_instance_valid(kl) else null])
	print("DN aranma=%s kacak=%s kademe=%d chakra=%.2f can kaybi=%.0f / azami %.0f olu=%s" % [P["flags"].get("crime_heat"), Orgs.is_rogue(), cl.level, pl.chakra / pl.max_chakra, kayip, pl.max_hp, pl.is_dead()])
	await _w(3.5)
	print("DN sonra: dosta dusman=%s dostun hedefi=%s kriz=%s" % [Combat.hostile(pl, dost) if is_instance_valid(dost) else null, dost.target if is_instance_valid(dost) else null, Combat.krizde(pl)])
	cl.set_level(4)
	cl._rampage()
	print("DN hemen ikinci kriz engellendi=%s" % (cl.rampage_t <= 0.0))
	cl._kriz_bek = -99.0
	cl._rampage()
	t0 = Game.now()
	while cl.rampage_t > 0.0 and Game.now() - t0 < 20.0:
		pl.hp = pl.max_hp
		_tus("jump", true)
		await get_tree().process_frame
		await get_tree().process_frame
		_tus("jump", false)
		await _w(0.1)
	print("DN direnince %.1f sn" % (Game.now() - t0))
	var e = Enemy.new()
	var ar = Enemy.archetype("jinchuriki", 0)
	e.setup(ar)
	main.actors.add_child(e)
	e.global_position = pl.global_position + pl.face_dir() * 6.0
	await _w(0.5)
	var arkadas = _dus(7.0, false)
	arkadas.set_meta("faction", e.get_meta("faction", ""))
	arkadas.max_hp = 120.0
	arkadas.hp = 120.0
	dost.queue_free()
	dus.queue_free()
	pl.max_hp = 1e5
	pl.hp = 1e5
	var bid := String(e.arch.get("beast", ""))
	load("res://scripts/actors/enemy_jin.gd")._kriz(e, bid, 4)
	print("DN dusman %s kriz=%s kontrollu=%s" % [bid, e.has_meta("berserk"), load("res://scripts/actors/enemy_jin.gd").controlled(e)])
	var hd := {}
	t0 = Game.now()
	while Game.now() - t0 < 13.5 and is_instance_valid(e) and not e.is_dead():
		await _w(0.25)
		pl.hp = pl.max_hp
		load("res://scripts/actors/enemy_jin.gd")._kriz(e, bid, 4)
		var n2 := "yok" if e.target == null else ("oyuncu" if e.target == pl else ("arkadas" if e.target == arkadas else "baska"))
		hd[n2] = int(hd.get(n2, 0)) + 1
	print("DN dusman hedefler %s bitti=%s arkadas hp=%.0f olu=%s" % [hd, not e.has_meta("berserk"), arkadas.hp if is_instance_valid(arkadas) else -1.0, not is_instance_valid(arkadas) or arkadas.is_dead()])
