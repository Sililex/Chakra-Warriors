extends Node
## Görev yerleri suya düşüyor mu (bütün köyler), eski kayıtta sudaki görev ve kamp kuruya taşınıyor mu
var main: Node
func w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "nara", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await w(3.0)
	while main.loading != null: await w(0.3)
	await w(3.0)
	Hud.close_dialog()
	for v in ["konoha", "suna", "kiri", "kumo", "iwa", "ame", "kusa", "taki", "oto"]:
		var n := 0; var kotu := 0
		for i in 12:
			var a: Array = Missions._spot(v, 250.0, 700.0)
			for q in [a, Missions._near_spot(a, 60.0, 100.0), Missions._near_spot(a, 130.0, 260.0, true)]:
				n += 1
				if Game.islak(q[0], -q[1]): kotu += 1
			await get_tree().process_frame
		print("SO %s yer %d sulu %d" % [v, n, kotu])
	var PR = load("res://scripts/world/parsel.gd")
	var goller := []; var dereler := 0
	for k in PR.info["kare"]:
		dereler += k["dere"].size()
		for g in k["gol"]:
			if Game.islak(g[0], g[1]): goller.append(g)
	var t0 := Time.get_ticks_usec()
	for i in 2000: PR.su_y(randf_range(-20000, 20000), randf_range(-20000, 20000))
	print("SO gol orta sulu ", goller.size(), " dere ", dereler, " denetim us ", (Time.get_ticks_usec() - t0) / 2000.0)
	var kotu2 := 0; var nn := 0
	for i in 60:
		var g = goller[i * goller.size() / 60]
		var q: Array = Missions._temiz([float(g[0]), -float(g[1])])
		nn += 1
		if Game.islak(q[0], -q[1]): kotu2 += 1; print("SO KURUTULAMADI ", g.slice(0, 5))
	print("SO golden kuruya ", nn, " kotu ", kotu2)
	var gg = goller[goller.size() / 2]
	var su := [float(gg[0]), -float(gg[1])]
	var m := {"steps": [{"at": su.duplicate()}, {"at": su.duplicate()}, {"at": su.duplicate(), "name": "Kage Kulesi"}]}
	Missions._kuruya_al(m)
	print("SO adim yerleri ", m["steps"].map(func(s): return [Game.islak(s["at"][0], -s["at"][1]), int(Vector2(s["at"][0], s["at"][1]).distance_to(Vector2(su[0], su[1])))]))
	Game.profile["kamp"] = {"at": su.duplicate(), "yaw": 0.0, "ates": 0.0, "cadir": 0, "dal": [[su[0] + 6.0, su[1]]], "sefer": "", "gece": 0}
	load("res://scripts/core/kamp.gd").I()._insa()
	var k: Dictionary = Game.profile["kamp"]
	print("SO kamp sulu ", Game.islak(k["at"][0], -k["at"][1]), " dal ", Game.islak(k["dal"][0][0], -k["dal"][0][1]))
	print("SO bitti")
	get_tree().quit()
