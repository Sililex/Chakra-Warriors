extends Node
## Baskında tam dönüşen dost jinchūriki: baskın bitince dev canavar sahipsiz kalıp oyuncuyu hedef almaz, dağılır.
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _jin(ctrl: bool, pl: Node) -> Enemy:
	var b: Dictionary = TailedBeasts.beasts().get("matatabi", {})
	b["state"] = "host"
	b["host"] = {"name": "Kon Test", "village": "konoha", "gender": "m", "level": 120, "control": ctrl, "ctl_v": 2}
	TailedBeasts.beasts()["matatabi"] = b
	var F = LazyFx.g("Friends")
	var a: Dictionary = F.arch({"name": "Kon Test", "jin_name": "Kon Test", "beast": "matatabi", "clan": "", "rank": 2, "bond": 20, "look": {"gender": "m"}, "element": "fuuton"})
	a["beast"] = "matatabi"
	a["name"] = "Kon Test"
	var e = Enemy.new()
	e.setup(a)
	get_tree().current_scene.add_child(e)
	e.team = pl.team
	e.global_position = pl.global_position + pl.face_dir() * 10.0
	return e
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await _w(6.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		Interiors.inst.exit()
		await _w(2.0)
	var pl = main.player
	pl.max_hp = 99999.0
	pl.hp = 99999.0
	for ctrl in [true, false]:
		Kage.start_raid("kumo")
		await _w(2.0)
		var e := _jin(ctrl, pl)
		e.set_meta("teammate", true)
		Kage.raid["allies"].append(e)
		e.global_position = Kage.raid["at"] + Vector3(6, 0, 6)
		await _w(1.0)
		LazyFx.g("EnemyJin").set_level(e, 6)
		await _w(3.0)
		var bf = e.get_meta("jin_form", null)
		print("JR ctrl=%s baskinda form=%s takim=%s" % [ctrl, is_instance_valid(bf), bf.team if bf else "-"])
		for n in Kage.raid["nodes"]:
			if is_instance_valid(n) and not n.is_dead():
				n.take_hit({"dmg": 1e7, "knock": 1.0, "kind": "heavy", "dir": Vector3.FORWARD, "element": ""})
				if is_instance_valid(n) and not n.is_dead():
					n.hp = 0.0
					n.die({})
		for k in 3:
			await _w(3.0)
			var on: bool = is_instance_valid(bf) and not bf.is_queued_for_deletion()
			print("JR ctrl=%s +%dsn baskin_bitti=%s tasiyici=%s canavar=%s hedef_oyuncu=%s oyuncu_vurabilir=%s" % [ctrl, (k + 1) * 3, Kage.raid.is_empty(), is_instance_valid(e), on, on and bf._foe() == pl, on and Combat.hostile(pl, bf)])
		if is_instance_valid(bf):
			bf.queue_free()
		await _w(1.0)
	Game.delete_slot(95); Game.profile = {}
	get_tree().quit()
