extends Node
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "uchiha", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	get_tree().create_timer(150.0).timeout.connect(func(): print("KAN sure doldu"); get_tree().quit())
	await main._start_new_game()
	await _w(1.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	var pl = main.player
	var pr = Game.profile
	var F = LazyFx.g("Friends")
	pr["level"] = 60
	for s in ["sag_goz", "sol_goz"]:
		LazyFx.g("Gear").grant(pr, "goz_sharingan", s, null, null, {"lvl": 3})
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	# takım arkadaşı gözünün önünde ölür
	var tk: String = F.add_person("Takim Kisi", {"gender": "m"}, 0, "spar", "konoha", pl.global_position, "x")
	F.all()[tk]["bond"] = 90
	F.all()[tk]["status"] = "öldü"
	var v := Node3D.new(); main.add_child(v); v.global_position = pl.global_position; v.set_meta("friend_id", tk)
	pl.combat.modes.eyes.on_ally_died(v, tk)
	print("KAN mangekyo ", Progress.has_eye("mangekyo"))
	# kız kardeş: eski kayıtlardaki olası göz halleri sırayla
	var kid := ""
	for k in F.all():
		if String(F.all()[k].get("kin", "")) == "kardeş": kid = String(k)
	if kid == "":
		kid = String((pr["kin_ids"] as Dictionary).values()[0])
	print("KAN kardes ", F.all()[kid]["name"], " goz ", F.all()[kid].get("eye"))
	for goz in [[0, 0], [1, 3], [4, 3]]:
		var f: Dictionary = F.all()[kid]
		f["eye"] = goz; f["status"] = ""; f["job"] = "evde"; f["job_until"] = Time.get_unix_time_from_system() + 900.0
		print("KAN ev onu goz ", goz)
		var d: Vector3 = HomeLife.door_pos()
		pl.respawn(d + Vector3(3, 1, 3))
		await _w(5.0)
		print("KAN eve gir ", Interiors.inst.inside)
		await Interiors.inst.enter({"room": "home_player", "pos": d, "out": d, "name": "Ev"})
		await _w(4.0)
		for n in get_tree().get_nodes_in_group("talkers"):
			if is_instance_valid(n) and n is Node3D and n.has_meta("friend_id") and n.global_position.distance_to(pl.global_position) < 15.0:
				print("KAN konus ", n.get_meta("friend_id") == kid, " ", F.all().get(String(n.get_meta("friend_id")), {}).get("name"))
				n.talk()
				await _w(0.7)
				Hud.close_dialog()
		await Interiors.inst.exit()
		await _w(1.0)
	F.all()[kid]["party"] = true
	print("KAN kardes takimda")
	await _w(5.0)
	print("KAN bitti sorunsuz")
	get_tree().quit()
