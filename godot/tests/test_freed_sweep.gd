extends Node
## Her jutsu ve her ninja aracı kullanılır; hedef 0,5 sn, atan 1,5 sn sonra sahneden silinir. Silinmiş kişiyi / efekti tutup
## kayda uyarı basan yerler (dosya:satır) sayılır. Dilim: _tmp/sweep.txt içinde "baş son" (jutsu sırası), "alet" = araçlar.
var main: Node
var errs = load("res://tests/dbg_sb_spawn.gd").ErrCount.new()


func wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func mk(team: String, at: Vector3) -> Enemy:
	var e: Enemy = Kage._ninja_of("konoha" if team == "player" else "iwa", 0, 25, team)
	get_tree().current_scene.add_child(e)
	e.global_position = at
	e.home = at
	e.max_hp = 1e6
	e.hp = 1e6
	e.set_physics_process(false)   # yalnız denenen teknik çalışsın
	return e


func _ready() -> void:
	await get_tree().process_frame
	if not main.get("_ts_warm"):   # sıcak oturumda oyun zaten açık
		main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "s2", "hair": Color(0.1, 0.1, 0.12), "eye": Color(0.2, 0.15, 0.1), "skin": Color(0.9, 0.75, 0.62), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.2)}
		main._start_new_game()
		await wait(4.0)
		Progress.set_story(Journal.FREE)
		for _k in 40:
			if Interiors.inst and Interiors.inst.inside != "" and not Interiors.inst.busy:
				break
			await wait(0.25)
		for _k in 40:
			if not Interiors.inst or (Interiors.inst.inside == "" and not Interiors.inst.busy):
				break
			Interiors.inst.exit()
			await wait(0.5)
	get_tree().set_meta("ts_sicak", true)
	get_tree().paused = false
	get_viewport().disable_3d = true   # yalnız kayıt taranır, çizim gerekmez
	OS.add_logger(errs)
	var arg = FileAccess.get_file_as_string("res://../_tmp/sweep.txt").strip_edges()
	var ara := 0.12
	if arg.begins_with("tek "):   # tek tek: bir sonraki, öncekinin izleri bitince başlar; uyarının sahibi kesin belli olur
		arg = arg.substr(4)
		ara = 2.6
	var jobs: Array = []
	if arg == "alet":
		for f in DirAccess.get_files_at("res://scripts/combat/fx"):
			if f.ends_with(".gd") and f != "alet_kit.gd":
				var sc = load("res://scripts/combat/fx/" + f)
				for m in sc.get_script_method_list():
					if m["name"] == "launch" and m["args"].size() == 4:
						jobs.append(sc)
	else:
		var ids: Array = Data.jutsu.keys().filter(func(k): return Data.jutsu[k] is Dictionary)
		if arg.begins_with("ids "):
			var only = arg.substr(4).split(",")
			ids = ids.filter(func(k): return k in only)
		else:
			ids = ids.slice(int(arg.get_slice(" ", 0)), int(arg.get_slice(" ", 1)))
		jobs = ids
	var base: Vector3 = Game.player.global_position
	var n := 0
	for j in jobs:
		Engine.set_meta("sw_cur", str(j) if j is String else j.resource_path.get_file())
		if ara > 1.0:
			print("DENE " + str(Engine.get_meta("sw_cur")))   # kesilen kosuda da sahibi belli olsun
		Game.player.hp = 1e6
		var a = TAU * (n % 12) / 12.0
		var p = Missions.open_ground(base + Vector3(cos(a), 0, sin(a)) * 28.0, 20.0)
		var c = mk("player", p)
		var t = mk("enemy", p + Vector3(5, 0, 0))
		if j is String:
			Jutsu.execute(c, j, t)
		else:
			j.launch(c, c.global_position + Vector3.UP * 1.4, Vector3(1, 0.05, 0).normalized(), t)
		n += 1
		get_tree().create_timer(0.5).timeout.connect(_drop.bind(t.get_instance_id()))
		get_tree().create_timer(1.5).timeout.connect(_drop.bind(c.get_instance_id()))
		await wait(ara)
	await wait(6.0)
	var ks: Array = errs.counts.keys()
	ks.sort_custom(func(x, y): return errs.counts[x] > errs.counts[y])
	for k in ks:
		print("SAY %5d %s" % [errs.counts[k], k])
	OS.remove_logger(errs)
	get_viewport().disable_3d = false
	print("SONUC denenen=%d yer=%d" % [n, ks.size()])
	get_tree().quit()


func _drop(id: int) -> void:
	var x = instance_from_id(id) if is_instance_id_valid(id) else null
	if x != null:
		x.queue_free()
