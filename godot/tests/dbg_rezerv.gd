extends "res://tests/dbg_soen.gd"
func _kare(ad) -> void:
	await get_tree().create_timer(0.8, true, false, true).timeout
	get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/mod/oyun/%s.png" % ad)
func _mek3(g, S, BM) -> void:
	BM.stop()
	await _w(0.5)
	var P: Dictionary = Game.profile
	P["clan"] = "uchiha"
	P["jinchuriki"] = "kurama"
	TailedBeasts.beasts()["kurama"] = {"state": "sealed_player", "trust": 30.0, "bas": true}
	pl.apply_profile_stats()
	var kl = Villager.new()
	main.actors.add_child(kl)
	kl.global_position = pl.global_position + Vector3(5, 0, 2)
	await _w(0.8)
	var cl = pl.combat.modes.cloak
	cl.set_level(4)
	cl._kriz_bek = -99.0
	cl.rampage_t = 0.0
	cl._rampage()
	_k = [160.0, 9.0, 3.5, 1.0]
	var yer := 0
	var t0 := Game.now()
	while cl.rampage_t > 0.0 and Game.now() - t0 < 9.0:
		await _w(0.25)
		pl.hp = pl.max_hp
		if is_instance_valid(kl) and kl.has_meta("kriz_yerde"):
			yer += 1
			if yer == 3:
				get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/mod/oyun/rz_koylu.png")
	print("DN koylu yerde %d ceyrek sn, gecerli=%s talkers=%s aranma=%s" % [yer, is_instance_valid(kl), kl.is_in_group("talkers") if is_instance_valid(kl) else null, P["flags"].get("crime_heat")])
	cl.rampage_t = 0.0
	await _w(6.5)
	pl.set_meta("berserk", true)
	kl.global_position = pl.global_position + pl.face_dir() * 2.5
	Combat._kriz_koylu(pl, kl.global_position + Vector3.UP, 1.0)
	_k = [30.0, 4.5, 3.0, 0.4]
	await _w(1.6)
	get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/mod/oyun/rz_koylu.png")
	pl.remove_meta("berserk")
	pl.set_meta("kriz_son", -99.0)
	await _w(6.0)
	print("DN koylu kalkti=%s oynayan=%s" % [not kl.has_meta("kriz_yerde"), kl.model.current])
	var L = CanvasLayer.new()
	L.layer = 100
	add_child(L)
	var bo = ColorRect.new()
	bo.color = Color(0.1, 0.12, 0.16)
	bo.set_anchors_preset(Control.PRESET_FULL_RECT)
	L.add_child(bo)
	var H = load("res://scripts/ui/howto.gd")
	for l in H._load():
		for c in l["cards"]:
			if String(c["t"]) in ["Chakra reserve", "Chakra rezervi"]:
				H._open(c, String(l.get("list", l.get("name", ""))), bo)
	await _kare("rz_how")
