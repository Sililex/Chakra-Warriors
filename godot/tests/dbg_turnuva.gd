extends Node
## Köy turnuvası: V=köy. Kayıt, pano, bir maçı izleme, takım maçı, finale kadar. ELE=1: oyuncu ilk maçta düşer
var main: Node
var E

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _foto(ad: String) -> void:
	for i in 2: await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1600, 900)
	im.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/tr_%s.jpg" % ad, 0.9)

func _fps(sn: float) -> float:
	var n := 0
	var t0 := Time.get_ticks_usec()
	while Time.get_ticks_usec() - t0 < sn * 1e6:
		await get_tree().process_frame
		n += 1
	return snappedf(n / ((Time.get_ticks_usec() - t0) / 1e6), 0.1)

func _process(_d: float) -> void:
	if Game.player != null and OS.get_environment("ELE") != "1" and Game.player.has_meta("mac_takim"):
		Game.player.max_hp = 60000.0
		Game.player.hp = 60000.0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var v := OS.get_environment("V") if OS.has_environment("V") else "konoha"
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "suiton", "village": v, "hair_style": "kısa", "rank": 2}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "": await Interiors.inst.exit()
	Game.profile["active_mission"] = {}
	Game.profile["ryo"] = 2000
	Game.profile["rank"] = 2
	Game.profile["level"] = 45
	var pl = Game.player
	var KE = LazyFx.g("KoyEtkinlik")
	E = KE.I()
	KE.kayit()["gun"] = int(KE.TAKVIM[v][0]) + 25
	Game.world.env.time_of_day = 0.42
	KE.kayit()["tod"] = 0.42
	var c: Vector3 = KE.mac_yeri(v)
	pl.respawn(c + Vector3(20, 2, 0))
	var t := 0.0
	while (E.kisiler.is_empty() or not is_instance_valid(E.izleyen) or E.izleyen.kisi < 30) and t < 25.0:
		await _w(0.5); t += 0.5
	print("TR ", v, " sn ", t, " tur ", E.tur, " kisiler ", E.kisiler.size(), " tribun ", E.izleyen.kisi if is_instance_valid(E.izleyen) else -1, " nokta ", E.noktalar.map(func(q): return q["label"]))
	print("TR katilan sayisi ", KE.MAC_KOY.map(func(q): return [q, KE._katilan(q, 1, "", 16).size()]))
	if E.noktalar.is_empty(): get_tree().quit(); return
	pl.global_position = E.noktalar[0]["pos"] + Vector3(2, 0.3, 0)
	await _w(1.0)
	E.isle(E.noktalar[0])
	await _w(1.6)
	await _foto("kayit")
	for b in Hud.dialog_layer.find_children("*", "Button", true, false):
		var s: String = b.text
		for l in b.find_children("*", "Label", true, false): s += l.text
		if "name down" in s: b.pressed.emit(); break
	await _w(3.0)
	var K = E.get_node_or_null("KoyTurnuva")
	if K == null: print("TR KURULMADI"); get_tree().quit(); return
	print("TR kisi ", K.L.map(func(x): return [K.ad(x), K.guc(x)]), " odul ", K.odul)
	await _foto("pano1")
	var izledi := false
	var takim_foto := false
	var tb := Time.get_ticks_msec()
	while is_instance_valid(K) and Time.get_ticks_msec() - tb < 190000:
		await _w(0.2)
		if not is_instance_valid(K): break
		if K.savas.is_empty():
			if Hud.dialog_open() and K.sec.is_empty() and K.sira < K.maclar.size():
				var m: Dictionary = K.maclar[K.sira]
				var benim: bool = K._icinde(m, "ben")
				print("TR tur ", K.L.size(), " mac ", K.sira + 1, "/", K.maclar.size(), " ", m["tip"], " ", m["kural"], " ", K._baslik(m).replace("\n", " "), " oran ", K.oran(m) if benim else 0.0)
				if benim and not takim_foto:
					await _w(1.0)
					await _foto("pano_bahis")
				K.sec = {"is": "oyna", "bahis": 100} if benim else ({"is": "izle"} if not izledi else {"is": "atla"})
				await _w(0.3)
			continue
		var ben: bool = pl.has_meta("mac_takim")
		await _w(2.6)
		if not ben and not izledi:
			izledi = true
			await _w(5.0)
			await _foto("izle")
			print("TR izle FPS ", await _fps(3.0), " can ", K.savas.keys().filter(func(n): return is_instance_valid(n)).map(func(n): return [K.savas[n]["id"], n.team, snappedf(n.hp / n.max_hp, 0.01), n.state, K.ad(K.savas[n.target]["id"]) if n.target != null and K.savas.has(n.target) else "-"]))
			await _w(3.0)
			await _foto("izle2")
			Input.action_press("interact")
			await _w(0.1)
			Input.action_release("interact")
			await _w(1.0)
			continue
		if ben:
			if not takim_foto:
				takim_foto = true
				await _w(3.0)
				await _foto("mac")
				print("TR mac FPS ", await _fps(2.0), " muhur ", pl.has_status("sealed"), " can ", K.savas.keys().filter(func(n): return is_instance_valid(n)).map(func(n): return [K.savas[n]["takim"], n.get("team"), snappedf(n.hp / n.max_hp, 0.01)]))
			if OS.get_environment("ELE") == "1":
				pl.hp = pl.max_hp * 0.2
				await _w(0.5)
				print("TR dustu, kalan ", K._kalan_taraf(), " isaret ", pl.has_meta("mac_takim"))
				await _foto("dustu")
			for i in 12:
				if not is_instance_valid(K) or K.savas.is_empty(): break
				for n in K.savas.keys():
					if is_instance_valid(n) and n is Enemy and not n.dead and K.savas[n]["takim"] != K.savas[pl]["takim"]:
						n.take_hit({"dmg": n.max_hp * 0.4, "attacker": pl, "dir": Vector3.FORWARD, "kind": "heavy"})
				if pl.hp < pl.max_hp * 0.5 and OS.get_environment("ELE") != "1": pl.hp = pl.max_hp
				await _w(0.4)
			await _w(1.0)
	print("TR bitti ryo ", Game.profile["ryo"], " sampiyon ", KE.kayit()["sampiyon"].get(v), " zafer ", KE.kayit().get("zafer"), " isaret ", pl.has_meta("mac_takim"), " muhur ", pl.has_status("sealed"), " mac_var ", Combat.mac_var, " arenada ", E.arenada.size())
	await _w(0.8)
	await _foto("son")
	E.isle(E.noktalar[0]) if not E.noktalar.is_empty() else print("TR nokta yok")
	await _w(1.0)
	await _foto("hakem_son")
	print("TR BITTI")
	get_tree().quit()
