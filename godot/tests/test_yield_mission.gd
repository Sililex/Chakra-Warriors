extends Node
## Gerçek "yen" ve "savun" görevlerinde hedef savaşı kalıcı bırakınca (Izanami) adım ilerler.
var main: Node
var bad := 0
var errs = load("res://tests/dbg_sb_spawn.gd").ErrCount.new()


func ok(n: String, c: bool, extra := "") -> void:
	print(("OK   " if c else "HATA "), n, " ", extra)
	if not c:
		bad += 1


func mk(team: String, off: Vector3) -> Enemy:
	var e: Enemy = Kage._ninja_of("konoha" if team == "player" else "iwa", 0, 25, team)
	get_tree().current_scene.add_child(e)
	e.global_position = Missions.open_ground(Game.player.global_position + off, 20.0)
	e.home = e.global_position
	e.max_hp = 1e6
	e.hp = 1e6
	return e


func wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "s2", "hair": Color(0.1, 0.1, 0.12), "eye": Color(0.2, 0.15, 0.1), "skin": Color(0.9, 0.75, 0.62), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.2)}
	main._start_new_game()
	await wait(4.0)
	Progress.set_story(Journal.FREE)
	for _k in 40:   # soğuk açılışta eve yerleştirme gecikir: önce içeri girmesi beklenir
		if Interiors.inst and Interiors.inst.inside != "" and not Interiors.inst.busy:
			break
		await wait(0.25)
	for _k in 40:   # açılış sahnesi / kapı geçişi sürerken çıkış yok sayılır: gerçekten dışarı çıkana dek
		if not Interiors.inst or (Interiors.inst.inside == "" and not Interiors.inst.busy):
			break
		Interiors.inst.exit()
		await wait(0.5)
	ok("oyuncu dışarıda", not Interiors.inst or Interiors.inst.inside == "")
	await wait(1.0)
	Game.player.hp = 1e6
	for kind in ["kill", "defend"]:
		Missions.fail("test") if not Missions.active().is_empty() else null
		await wait(1.0)
		var mp = Game.to_map(Game.player.global_position)
		var st1 := {"kind": "kill", "at": [mp.x, mp.y], "enemy": "rogue", "n": 1, "text": "Yen."} if kind == "kill" else {"kind": "defend", "at": [mp.x, mp.y], "enemy": "rogue", "waves": [1], "text": "Savun."}
		Missions.accept({"title": "Test", "rank": "C", "village": "konoha", "giver": "Test", "brief": "Test", "steps": [st1, {"kind": "goto", "at": [mp.x + 900.0, mp.y], "r": 5.0, "name": "Uzak", "text": "Git."}]})
		var tgt = null
		for _i in 60:
			await wait(0.25)
			for f in Missions.step_nodes:
				if is_instance_valid(f) and f is Enemy and not f.dead and f.team == "enemy":   # görevin dost savunucuları da bu listede
					tgt = f
			if tgt != null:
				break
		if tgt == null:
			ok("%s görevinde düşman doğdu" % kind, false)
			continue
		tgt.max_hp = 1e6
		tgt.hp = 1e6
		await izanami(tgt)
		await wait(4.0)
		ok("%s görevi ilerledi" % kind, not Missions.active().is_empty() and int(Missions.active().get("step", 0)) == 1, "adım=%s durum=%s hedef=%s" % [Missions.active().get("step", "yok"), str(Missions.st).left(400), "gitti" if not is_instance_valid(tgt) else "%s %s ölü=%s iz=%s" % [tgt.team, tgt.get_meta_list(), tgt.is_dead(), tgt.is_queued_for_deletion()]])
	print("SONUC hata=", bad)
	get_tree().quit()


func izanami(t) -> void:
	for _i in 8:
		if not is_instance_valid(t) or t.team == "neutral":
			return
		Game.player.hp = 1e6
		Game.player.global_position = t.global_position + Vector3(5, 0.3, 0)
		var fd: Vector3 = Game.player.global_position - t.global_position
		t.facing = atan2(-fd.x, -fd.z)
		LazyFx.g("PathJutsu").get_pinst().p_izanami(Game.player, t)
		await wait(6.6)
