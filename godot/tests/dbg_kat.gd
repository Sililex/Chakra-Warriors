extends "res://tests/dbg_soen.gd"
func _mek3(g, S, BM) -> void:
	for tur in 0:
		var ar = _dus(-1.8, true)
		var on = _dus(1.8, true)
		ar.arch["guard"] = 0.0
		await _w(0.2)
		var son: float = ar.hp
		_tus("attack", true)
		await _w(1.5)
		if tur == 1: pl.take_hit({"dmg": 40.0, "kind": "heavy", "melee": true, "attacker": on, "knock": 8.0})
		_tus("attack", false)
		var iz := []
		var t1 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t1 < 1700:
			await get_tree().process_frame
			if ar.hp != son:
				iz.append("%d ms -%.0f %s" % [Time.get_ticks_msec() - t1, son - ar.hp, ar.state])
				son = ar.hp
		print("SO tur%d hasar=%.0f biriken=%.0f durum=%s %s" % [tur, g.hasar, g.biriken, ar.get("statuses"), iz])
		ar.queue_free()
		on.queue_free()
		await _w(0.5)
	pl.max_hp = 1e6
	pl.hp = 1e6
	var e = Enemy.new()
	e.setup(Enemy.archetype("jinchuriki", 0))
	main.actors.add_child(e)
	e.global_position = pl.global_position + pl.face_dir() * 2.2
	e.target = pl
	await _w(0.5)
	print("SO dusman power=%.1f level=%s buff=%.2f can=%.0f" % [e.power, e.level, e.buff_mod("melee"), e.max_hp])
	for mod in ["", "isobu"]:
		if mod != "": BM.npc_start(e, mod)
		var son: float = pl.hp
		var iz := []
		var t1 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t1 < 11000 and is_instance_valid(e):
			await get_tree().process_frame
			if pl.hp < son - 0.5: iz.append("%d%s" % [int(son - pl.hp), (" evre%d hasar%.0f t%.2f durum%s" % [S.bul(e).evre, S.bul(e).hasar, S.bul(e).et, pl.statuses.keys()]) if S.bul(e) else ""])
			son = pl.hp
		print("SO dusman mod='%s' 8 sn darbeler %s" % [mod, iz])
