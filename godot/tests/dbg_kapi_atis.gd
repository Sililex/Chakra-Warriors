extends Node
## B ile açılan kapıda kapı teknikleri gerçekten atılıyor mu
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout

func _dene(pl, e, id: String) -> bool:
	pl.combat.cooldowns.clear()
	pl.hp = pl.max_hp
	pl.stamina = pl.max_stamina
	pl.chakra = pl.max_chakra
	e.global_position = pl.global_position + pl.face_dir() * 3.0
	e.hp = 1e6
	pl.combat.begin_cast(id)
	var ok: bool = pl.combat.action != ""
	await _w(3.2)
	return ok

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	await main._start_new_game()
	print("KA oyun acildi")
	await _w(1.5)
	Hud.close_dialog()
	var pl = main.player
	var vs = Game.village("suna")
	pl.respawn(Game.from_map(Vector2(vs["x"] + float(vs["r"]) + 500, vs["y"])))
	await _w(1.5)
	Game.profile["mastery"] = {"ninjutsu": 60.0, "taijutsu": 100.0, "chakra": 60.0, "dayaniklilik": 80.0}
	Mastery.refresh_level(Game.profile)
	Aging.set_years(Game.profile, 30.0)
	pl.apply_profile_stats()
	pl.hp = pl.max_hp
	LegendPaths.set_state("kapi", LegendPaths.JOINED)
	for id in ["ura_renge", "asakujaku", "hirudora", "sekizo", "yagai", "hachimon_tonko_no_jin"]:
		if not id in Game.profile["learned"]:
			Game.profile["learned"].append(id)
	var e := Enemy.new()
	e.setup(Enemy.archetype("rogue", 1))
	main.actors.add_child(e)
	e.max_hp = 1e6
	e.set_physics_process(false)
	var m = pl.combat.modes
	print("KA basladi")
	var hata := 0
	# [kapı, teknik, atılmalı mı]
	var liste := [[5, "asakujaku", false], [6, "asakujaku", true], [6, "hirudora", false], [7, "hirudora", true], [7, "asakujaku", true], [7, "sekizo", false], [8, "sekizo", true], [8, "yagai", true]]
	if OS.get_environment("URA") != "":
		liste = [[2, "ura_renge", false], [3, "ura_renge", true]]
	if OS.get_environment("SEKIZ") != "":
		liste = [[7, "sekizo", false], [8, "sekizo", true], [8, "yagai", true]]
	for v in liste:
		if v[1] == "ura_renge" and v[0] == 3:
			e.apply_status("stun", 6.0)
		for i in 14:
			if m.gates >= mini(7, v[0]):
				break
			m.next_gate()
			await _w(0.1)
			if i > 8:
				print("KA acilmiyor kapi=%d yol=%s can=%.0f" % [m.gates, str(LegendPaths.joined("kapi")), pl.hp])
		if v[0] == 8 and m.gates < 8:
			m._open_death_gate()
		await _w(0.9)
		var r: bool = await _dene(pl, e, v[1])
		hata += 0 if r == v[2] else 1
		print("KA %s kapi=%d %s atildi=%s beklenen=%s hasar=%.0f seviye=%d" % ["OK" if r == v[2] else "HATA", m.gates, v[1], str(r), str(v[2]), 1e6 - e.hp, PathJutsu.gate_level(pl)])
		if v[1] in ["hirudora", "ura_renge"] and r:
			get_viewport().get_texture().get_image().save_png("res://../_tmp/kapi_atis.png")
		if v[0] == 5 and v[1] == "asakujaku":   # teknik, B ile açılan kapıları sürdürür
			pl.combat.cooldowns.clear()
			Jutsu.execute(pl, "hachimon_tonko_no_jin", null)
			await _w(0.6)
			print("KA teknikle yukseltme: kapi=%d (6)" % m.gates)
	print("KA BITTI hata=%d" % hata)
	get_tree().quit()
