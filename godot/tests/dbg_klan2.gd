extends Node
## Klan, oyun içi: evden çık, klan kur, mahallendeki sakinler + konuşma seçenekleri, sayfa görüntüsü, var olan klanın başıyla düello
var main: Node
var CL: Script
func _w(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func _foto(ad: String) -> void:
	await _w(1.2)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/klan/klan_%s.jpg" % ad), 0.92)

func _sakin(c: String, bas: bool) -> Array:
	return get_tree().get_nodes_in_group("talkers").filter(func(n): return n is ClanResident and n.clan == c and n.has_meta("clan_folk") and (not bas or load("res://scripts/core/clan_folk.gd").rec("konoha", c)["m"].get(String(n.get_meta("clan_folk")[2]), {}).get("hd", false)))

func _git(p: Vector3, c: String) -> Array:
	main.player.respawn(p)
	for i in 24:
		await _w(0.5)
		if not _sakin(c, true).is_empty():
			break
	return _sakin(c, false)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.3, 0.5), "bottom": Color(0.2, 0.2, 0.2), "eye": Color(0.3, 0.2, 0.1), "skin": Color(0.9, 0.75, 0.62)}
	await main._start_new_game()
	while main.loading != null:
		await _w(0.3)
	await _w(1.5)
	Hud.close_dialog()
	if Interiors.inst != null and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	await _w(2.0)
	Hud.close_dialog()
	Combat.quiet = true
	Game.world.env.time_of_day = 0.42
	CL = load("res://scripts/core/clan_lead.gd")
	var CP: Script = load("res://scripts/core/clan_politics.gd")
	var CF: Script = load("res://scripts/core/clan_folk.gd")
	var pr: Dictionary = Game.profile
	pr["rank"] = 2
	pr["ryo"] = 90000
	pr["rep"] = {"konoha": 60}
	CL.form = true
	CL._f = {"name": "Akebono", "crest": 1, "col": 2}
	CL._page()
	await _foto("kurulus")
	main.resume()
	print("KLN kurulus '", CL.found("Akebono", 1, 2), "' duraklama ", Game.paused)
	pr["clan_lead"]["cash"] = 9000
	var r: Dictionary = CF.rec("konoha", "own_klan")
	var ev: Array = CF.clan_doors("konoha", "own_klan")
	var s: Array = await _git(ev[0] + Vector3(2, 1, 2), "own_klan")
	print("KLN kendi mahallem sakin ", s.size(), " vekil ", _sakin("own_klan", true).size(), " ad ", s.map(func(n): return n.display))
	for n in _sakin("own_klan", true):
		print("KLN vekil secenek ", CL.folk_opts(n).map(func(o): return o["label"]))
		n.talk()
		await _foto("vekil")
		Hud.close_dialog()
	CL.send("konoha", "own_klan", "D")
	pr["clan_lead"]["req"] = {"k": "vergi", "until": Aging.clock() + 600.0, "told": true, "n": 500, "foe": ""}
	CL._page()
	await _foto("yonetim")
	main.resume()
	# Kage'nin masası: seçenek gerçek konuşmadan geliyor mu
	for rk in [2, 3]:
		pr["rank"] = rk
		Progress._mission_board({"giver": "Kage", "kage_office": true, "vid": "konoha", "pos": Game.player.global_position})
		print("KLN makam rutbe ", rk, " ", Hud.last_options.map(func(o): return o["label"]))
		await _w(0.3)
		Hud.close_dialog()
	# var olan klanın başı: düello
	pr.erase("own_clan")
	pr.erase("clan_lead")
	var c: String = CP.clans_of("konoha")[2]
	pr["clan"] = c
	pr["level"] = 95
	CL.say_add(c, 60)
	s = await _git(load("res://scripts/core/clan_scene.gd").district("konoha", c), c)
	var b: Array = _sakin(c, true)
	print("KLN mahalle ", s.size(), " bas ", b.size(), " secenek ", CL.folk_opts(b[0]).map(func(o): return o["label"]) if not b.is_empty() else [])
	if not b.is_empty():
		CL._challenge(b[0], "konoha", c)
		await _w(1.0)
		var es: Array = get_tree().get_nodes_in_group("fighters").filter(func(e): return e is Enemy and e.has_node("ClanTrait") and e.get_node("ClanTrait").duel)
		print("KLN duello rakibi ", es.size(), " guc ", es[0].arch.get("level") if not es.is_empty() else 0, " basin gucu ", CF.level_of(CF.head("konoha", c)))
		if not es.is_empty():
			var e: Enemy = es[0]
			for i in 60:
				if CL.is_head() or not is_instance_valid(e):
					break
				Game.player.hp = Game.player.max_hp
				e.take_hit({"dmg": e.max_hp * 0.06, "kind": "light", "knock": 1.0, "melee": true, "attacker": Game.player, "dir": Vector3.FORWARD})
				await _w(0.15)
			await _w(1.5)
		print("KLN duello sonrasi bas ", CL.is_head(), " klan ayakta ", not CF.head("konoha", c).is_empty(), " sakin geri ", _sakin(c, true).size())
	print("KLN BITTI")
	get_tree().quit()
