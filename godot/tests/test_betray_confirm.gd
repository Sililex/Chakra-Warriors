extends Node
## İhanet / dosta saldırı / köyden kaçış önce sorar: gerçek [F] girdisi ve gerçek düğmeler
var main: Node
var bad := 0


func ok(n: String, c: bool) -> void:
	if not c:
		bad += 1
	prints("BC", Time.get_ticks_msec())
	print("BC %s %s" % ["OK  " if c else "HATA", n])


func btns() -> Array:
	var out: Array = []
	for r in Hud.dialog_layer.get_children():
		if not r.is_queued_for_deletion():
			out.append_array(r.find_children("*", "Button", true, false))
	return out


func press(part: String) -> bool:
	for b in btns():
		if String(b.text).contains(part):
			b.pressed.emit()
			await get_tree().create_timer(0.3).timeout
			return true
	print("BC düğme yok: ", part, " / ", btns().map(func(b): return b.text))
	return false


func talk(n: Node) -> void:
	Hud.close_dialog()
	await get_tree().create_timer(0.2).timeout
	Game.player.global_position = n.global_position + Vector3(1.2, 0, 0)
	var ev := InputEventAction.new()
	ev.action = "interact"
	ev.pressed = true
	Friends.inst()._unhandled_input(ev)
	await get_tree().create_timer(0.3).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "s2", "hair": Color(0.1, 0.1, 0.12), "eye": Color(0.2, 0.15, 0.1), "skin": Color(0.9, 0.75, 0.62), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.2)}
	main._start_new_game()
	await get_tree().create_timer(4.0).timeout
	for k in 5:
		if Interiors.inst and Interiors.inst.inside != "":
			Interiors.inst.exit()
			await get_tree().create_timer(2.0).timeout
	print("BC ic=", Interiors.inst.inside if Interiors.inst else "-")
	Game.profile["rank"] = 2
	Game.profile["level"] = 30
	var ids: Array = []
	for i in 2:
		var v = ClanResident.new()
		v.clan = "uchiha"
		v.vid = "konoha"
		v.given = ["Uchiha Riku", "Uchiha Sena"][i]
		v.display_override = v.given
		v.role = "nurse"
		v.look_extra = ClanWorld.clan_look("uchiha", "genin", "konoha", false, "teen")
		main.actors.add_child(v)
		v.global_position = Game.player.global_position + Vector3(3, 0, i * 3)
		await get_tree().create_timer(0.5).timeout
		Friends._meet(v)
		Friends.add_bond(String(v.get_meta("friend_id")), 60)
		ids.append([String(v.get_meta("friend_id")), v])
	Hud.close_dialog()
	var c = Crime.inst()

	# 1) konuşmadan dosta saldırı
	var fid2: String = ids[1][0]
	var v2: Node = ids[1][1]
	var b0 := int(Friends.all()[fid2]["bond"])
	Hud.dialog(v2.given, "...", Crime.attack_option(v2))
	await press("Saldır!")
	ok("dosta saldırı sordu", Hud.dialog_open() and c.victims.is_empty() and int(Friends.all()[fid2]["bond"]) == b0)
	await press("Vazgeç")
	ok("vazgeçince saldırı yok", not Hud.dialog_open() and c.victims.is_empty() and is_instance_valid(v2))

	# 4) köyden kaçış planı + ültimatom: vazgeçince önceki pencereye döner
	Friends.all()[fid2]["bond"] = 60
	Friends.all()[fid2]["plot"] = {"id": "birlikte_kac", "stage": "pitch"}
	Hud.dialog("x", "...", FriendPlots.option(fid2))
	await press("★")
	await press("Katılıyorum")
	ok("plan sordu", not Orgs.is_rogue() and Friends.all()[fid2]["plot"]["stage"] == "pitch")
	await press("Vazgeç")
	ok("plan penceresine döndü", btns().any(func(b): return String(b.text).contains("Katılıyorum")))
	RogueBonds._ultimatum(Friends.all()[fid2])
	await press("Asla")
	ok("ültimatom sordu", not Orgs.is_rogue())
	await press("Vazgeç")
	ok("ültimatoma döndü", btns().any(func(b): return String(b.text).contains("teslim edeceğim")))
	LazyFx.g("VillageCamp")._ask("konoha")
	await press("Kendi isteğinle")
	ok("kamp sordu", not Orgs.is_rogue())
	await press("Vazgeç")
	ok("kamp penceresine döndü", btns().any(func(b): return String(b.text).contains("Kampta kal")))
	Hud.close_dialog()
	Friends.all()[fid2].erase("plot")

	# 2) takım arkadaşına ihanet
	var fid: String = ids[0][0]
	ids[0][1].queue_free()
	Friends.all()[fid]["party"] = true
	var fr = Friends.inst()
	var m: Dictionary = {}
	for k in 40:
		await get_tree().create_timer(0.25).timeout
		for x in fr.members:
			if String(x["id"]) == fid and x.get("node") != null and is_instance_valid(x["node"]):
				m = x
		if not m.is_empty():
			break
	print("BC takım=", Friends.party_ids(), " uygun=", fr._party_ok())
	ok("dost takımda", not m.is_empty())
	if not m.is_empty():
		var bond := int(Friends.all()[fid]["bond"])
		var n: Node = m["node"]
		await talk(n)
		await press("İhanet et")
		ok("ihanet sordu", Hud.dialog_open() and n.team != "enemy" and m in fr.members and int(Friends.all()[fid]["bond"]) == bond)
		await get_tree().create_timer(2.5).timeout
		main.shot_dir = ProjectSettings.globalize_path("res://../_tmp")
		await main.shot("betray_tr")
		Lang.apply("en")
		await get_tree().create_timer(0.3).timeout
		await talk(n)
		await press("İhanet et")
		await get_tree().create_timer(2.5).timeout
		await main.shot("betray_en")
		Lang.apply("tr")
		await press("Vazgeç")
		ok("vazgeçince ihanet yok", not Hud.dialog_open() and n.team != "enemy" and m in fr.members and c.victims.is_empty())
		await talk(n)
		await press("İhanet et")
		Hud.close_dialog()
		ok("Esc/kapat: ihanet yok", n.team != "enemy" and m in fr.members)
		await talk(n)
		await press("İhanet et")
		await press("Evet, ihanet et")
		ok("onaylayınca ihanet", n.team == "enemy" and not m in fr.members and int(Friends.all()[fid]["bond"]) == -100)

	# 3) dosta saldırı onaylanınca gerçekleşir
	var before: int = c.victims.size()
	Hud.dialog("x", "...", Crime.attack_option(v2))
	await press("Saldır!")
	await press("Evet, saldır")
	ok("onaylayınca saldırı", c.victims.size() > before)
	c.clear_session()

	# 5) onaylanınca kaçış
	Orgs.flags()["rogue"] = false
	Orgs.flags()["crime_heat"] = 0
	Friends.all()[fid2]["status"] = ""
	Friends.all()[fid2]["bond"] = 60
	Friends.all()[fid2]["plot"] = {"id": "birlikte_kac", "stage": "pitch"}
	ok("öncesinde kaçak değil", not Orgs.is_rogue())
	Hud.dialog("x", "...", FriendPlots.option(fid2))
	await press("★")
	await press("Katılıyorum")
	await press("Evet, köyü terk et")
	for k in 60:
		if Orgs.is_rogue():
			break
		await get_tree().create_timer(0.25).timeout
	ok("onaylayınca kaçak", Orgs.is_rogue())
	print("BC BİTTİ hata=", bad)
	get_tree().quit()
