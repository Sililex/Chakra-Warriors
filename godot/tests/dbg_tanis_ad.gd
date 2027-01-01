extends Node
## Tanışınca ad değişiyor mu: klan etkinliği (Sarutobi düğünü), aynı kişinin mahallesinde yeniden görünmesi, köydeki bütün adı görünen kişiler
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _tanis(v) -> bool:
	for o in Friends.options_for(v):
		if String(o.get("label", "")).begins_with("Kendini tanıt"):
			(o["cb"] as Callable).call()
			Hud.close_dialog()
			return true
	return false
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.2, 0.3), "bottom": Color(0.1, 0.15, 0.3), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	await _w(6.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "": Interiors.inst.abort()
	await _w(1.0)
	main.world.env.time_of_day = 0.42
	WorldDay.auto = false
	Game.profile["rank"] = 2
	var CS = LazyFx.g("ClanScene")
	CS.D().clear()
	CS.add("konoha", "sarutobi", "toren", "dugun")
	var c: Vector3 = CS.pos_of(CS.D()[0])
	var p := c + Vector3(12, 0, 5)
	p.y = Game.ground_height(p.x, p.z) + 0.3
	main.player.respawn(p)
	await _w(5.0)
	var sc = CS.cur
	for i in 40:
		if CS.cur != null: break
		await _w(0.5)
	sc = CS.cur
	print("SO sahne=%s kisi=%d" % [sc != null, sc.people.size() if sc != null else -1])
	if sc == null:
		get_tree().quit()
		return
	var ilk: Array = []
	for v in sc.people.duplicate():
		if not is_instance_valid(v): continue
		var o1 := String(v.display)
		var ok := _tanis(v)
		var f: Dictionary = Friends.all().get(String(v.get_meta("friend_id", "")), {})
		print("SO ETKINLIK %s tanisildi=%s -> %s | kayit=%s klan=%s koy=%s rutbe=%s %s" % [o1, ok, v.display, f.get("name", "-"), f.get("clan", "-"), f.get("village", "-"), f.get("rank", "-"), "TAMAM" if not ok or (String(v.display) == o1 and String(f.get("name", "")) == o1 and String(f.get("clan", "")) == "sarutobi") else "HATA"])
		if ok: ilk.append([v.get_meta("clan_folk"), o1, String(v.get_meta("friend_id"))])
	var n0: int = Friends.all().size()
	CS.D().clear()
	if is_instance_valid(sc): sc.queue_free()
	await _w(2.0)
	print("SO sahnede_hala=%s" % Friends._on_stage(ilk[0][2]))
	# aynı kişi mahallesinde
	var CW = null
	for n in get_tree().root.find_children("*", "", true, false):
		if n is ClanWorld: CW = n
	if CW != null and not ilk.is_empty():
		var g := {"clan": "sarutobi", "vid": "konoha", "spots": [p], "nodes": [], "gen": 0}
		var fp: Dictionary = LazyFx.g("ClanFolk").rec("konoha", "sarutobi")["m"][String(ilk[0][0][2])]
		await CW._make_resident(g, 0, {"female": bool(fp["f"]), "age": "adult", "look": Friends.look_of(Friends.all()[ilk[0][2]]), "folk": String(fp["id"])})
		var r = g["nodes"][0]
		print("SO MAHALLE ad=%s beklenen=%s ayni_dost=%s yeniden_tanisma=%s kayit_sayisi %d->%d" % [r.display, ilk[0][1], r.get_meta("friend_id", "") == ilk[0][2], _tanis(r), n0, Friends.all().size()])
	else: print("SO MAHALLE denenemedi cw=%s" % (CW != null))
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
