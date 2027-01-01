extends Node
## Dostça düelloda pes eden rakip: sonuç her seferinde geliyor mu (bahçede, 14 farklı kişi)
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "suiton", "village": "konoha", "hair_style": "kısa", "rank": 1}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null:
		await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	var pl = main.player
	var AN = LazyFx.g("TakimAntrenman").I()
	var L := LazyFx.g("KoyEtkinlik")._katilan("konoha", 1, "") as Array
	L.append_array(LazyFx.g("KoyEtkinlik")._katilan("kiri", 1, ""))
	for r in L.slice(0, 14):
		pl.max_hp = 9000.0
		pl.hp = 9000.0
		var e: Enemy = AN._rakip(WorldPeople.arch_of(r), pl.global_position + Vector3(3, 0.2, 0))
		WorldPeople.after_spawn(e, r)
		var s := {"p": -1.0}
		var bek := func(): s["p"] = await AN._dovus_bekle(e, 14.0)
		bek.call()
		await _w(1.2)
		var t0 := Time.get_ticks_msec()
		var son := ""
		var vur := 0.0
		while float(s["p"]) < 0.0 and Time.get_ticks_msec() - t0 < 16000:
			await get_tree().process_frame
			pl.hp = 9000.0
			vur -= get_process_delta_time()
			if is_instance_valid(e) and not e.dead and vur <= 0.0:
				vur = 0.5
				e.take_hit({"dmg": e.max_hp * 0.3, "attacker": pl, "dir": Vector3.FORWARD, "kind": "light"})
			var ct = e.get_node_or_null("ClanTrait") if is_instance_valid(e) else null
			var d := "%s dead=%s ct=%s yield=%s agac=%s islem=%s" % [is_instance_valid(e), e.dead if is_instance_valid(e) else "-", ct != null, ct._yielded if ct else "-", e.is_inside_tree() if is_instance_valid(e) else "-", e.is_physics_processing() if is_instance_valid(e) else "-"]
			if d != son:
				son = d
				print("PES   ", Time.get_ticks_msec() - t0, " ", d, " can ", snappedf(e.hp / e.max_hp, 0.01) if is_instance_valid(e) else -1.0)
		print("PES ", r["name"], " klan ", r.get("clan", ""), " sonuc ", s["p"], " sure ", Time.get_ticks_msec() - t0)
		if is_instance_valid(e):
			e.queue_free()
		await _w(0.4)
	get_tree().quit()
