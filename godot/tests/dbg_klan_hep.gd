extends Node
## Her köyün her klanı: harita işaretine git, 60 m içinde kaç klan üyesi var. VID=konoha,kiri ; BAS= SON= klan aralığı ; GECE=1
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": OS.get_environment("VID").split(",")[0], "element": "katon", "hair_style": "s1"}
	main._start_new_game()
	var pl = main.player
	for _i in 60:
		if not main.get("loading"): break
		await _w(0.5)
	Hud.close_dialog()
	while Interiors.inst.busy: await _w(0.2)
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	pl.set("god", true)
	pl.set_physics_process(false)
	var CS = LazyFx.g("ClanScene")
	var gece := OS.get_environment("GECE") != ""
	for vid in OS.get_environment("VID").split(","):
		var v = Game.village(vid)
		var c0: Vector3 = Game.from_map(Vector2(float(v["x"]), float(v["y"])))
		pl.global_position = Vector3(c0.x, Game.ground_height(c0.x, c0.z) + 1.0, c0.z)
		var t0 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t0 < 25000:
			await _w(0.5)
			if ClanWorld._groups.has(vid): break
		main.world.env.time_of_day = 0.92 if gece else 0.45
		var L: Array = ClanWorld._clans_of(vid)
		print("SO koy %s klan=%d hazir=%.0f sn" % [vid, L.size(), (Time.get_ticks_msec() - t0) / 1000.0])
		var b := int(OS.get_environment("BAS"))
		var s := int(OS.get_environment("SON")) if OS.get_environment("SON") != "" else 999
		for c in L.slice(b, s):
			var d = CS.district(vid, c)
			if d == null or d == Vector3.ZERO or d == Vector3.INF:
				print("SO %s/%s ISARET YOK" % [vid, c])
				continue
			pl.global_position = Vector3(d.x, Game.ground_height(d.x, d.z) + 1.0, d.z)
			t0 = Time.get_ticks_msec()
			var rs := []
			var bek := ClanWorld._resident_n(vid, c)
			while Time.get_ticks_msec() - t0 < 6000:
				await _w(0.25)
				rs = ClanWorld.residents(vid).filter(func(r): return r.clan == c)
				if rs.size() >= (1 if gece else mini(3, bek)): break
			var u: Array = rs.map(func(r): return int(Vector2(r.global_position.x - d.x, r.global_position.z - d.z).length()))
			u.sort()
			var yakin: int = u.filter(func(x): return x < 60).size()
			print("SO %s %s/%s yakin=%d/%d uzaklik=%s kapi=%d %.1f sn" % ["TAMAM" if yakin >= (1 if gece else mini(2, bek)) else "SORUN", vid, c, yakin, bek, u, LazyFx.g("ClanFolk").clan_doors(vid, c).size(), (Time.get_ticks_msec() - t0) / 1000.0])
	print("SO BITTI")
	get_tree().quit()
