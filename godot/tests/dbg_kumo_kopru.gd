extends Node
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "kumo", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	get_tree().create_timer(100.0).timeout.connect(func(): get_tree().quit())
	await main._start_new_game()
	await _w(2.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	var J = LazyFx.g("JutsuEngine")
	for lv in [30, 80, 150]:
		Game.profile["level"] = lv
		print("KAN toppa hasari Guc ", lv, ": ", J.info(pl, Data.jutsu["futon_toppa"], 1.0).get("dmg"))
	var K = Game.kumo_bl
	print("KAN kumo ", K != null, " kopru ", K.segs.size() if K else 0)
	var say := 0
	for s in K.segs:
		var m: Vector3 = K.O + (s[0] + s[1]) * 0.5
		var ust: float = K.height_world(m.x, m.z)
		var alt: float = K.height_world(m.x, m.z, m.y - 8.0)
		if ust - alt < 6.0 or Game.islak(m.x, m.z):
			continue
		var f: Vector3 = (s[1] - s[0]); f.y = 0
		var yan := f.normalized().cross(Vector3.UP)
		# altından yürü: yandan gir, öbür yandan çık
		var b: Vector3 = m + yan * 7.0
		b.y = K.height_world(b.x, b.z, alt + 2.0) + 0.2
		pl.respawn(b)
		await _w(0.8 if say > 0 else 3.0)
		var enyuk := -1e9
		for k in 60:
			await get_tree().physics_frame
			pl.global_position -= yan * 0.23
			enyuk = maxf(enyuk, pl.global_position.y)
		var alt_son: float = pl.global_position.y
		# üstünden yürü
		pl.respawn(Vector3(m.x, ust + 0.5, m.z))
		await _w(1.0)
		print("KAN kopru guverte %.1f alt zemin %.1f | altindan gecerken en yuksek %.1f son %.1f | ustunde dururken %.1f" % [ust, alt, enyuk, alt_son, pl.global_position.y])
		say += 1
		if say >= 5: break
	get_tree().quit()
