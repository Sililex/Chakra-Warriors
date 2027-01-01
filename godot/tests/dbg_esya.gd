extends Node
## 2026-12-27: sayılı eşya, taijutsu dövüş hızı
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ok(ad: String, iyi: bool, ek := "") -> void:
	print("DORT %s %s %s" % ["GECTI" if iyi else "KALDI", ad, ek])
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.2, 0.15, 0.1), "eye": Color(0.2, 0.15, 0.1), "skin": Color(0.96, 0.8, 0.66), "top": Color(0.2, 0.32, 0.22), "bottom": Color(0.15, 0.15, 0.17), "pants": Color(0.15, 0.15, 0.17), "age": "adult"}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	await _w(3.0)
	Hud.close_dialog()
	var pl = Game.player
	var pr: Dictionary = Game.profile
	var inv: Dictionary = pr["inventory"]
	var S = LazyFx.g("Stats")
	_ok("baslangic", int(inv["kunai"]) >= 20 and int(inv["salve"]) >= 3, str(inv))
	pr["throw_sel"] = "kunai"
	var k0 := int(inv["kunai"])
	pl.pitch = -35.0
	pl.combat.throw_tool()
	await _w(0.2)
	_ok("atinca_azalir", int(inv["kunai"]) < k0, "%d -> %d" % [k0, int(inv["kunai"])])
	var n0 := int(inv["kunai"])
	await _w(1.5)
	print("DORT yerde %d" % Projectile.yerde.size())
	if not Projectile.yerde.is_empty():
		pl.global_position = Projectile.yerde[0].global_position + Vector3.UP * 0.2
		await _w(0.5)
	_ok("yerden_toplanir", int(inv["kunai"]) > n0, "%d -> %d" % [n0, int(inv["kunai"])])
	for b in Projectile.yerde:
		if is_instance_valid(b): b.queue_free()
	Projectile.yerde.clear()
	inv["kunai"] = 1
	pl.combat.tool_cd.clear()
	pl.combat.action = ""
	pl.combat.throw_tool()
	await _w(0.6)
	_ok("bitince_siradaki", int(inv["kunai"]) == 0 and String(pr["throw_sel"]) != "kunai", String(pr["throw_sel"]))
	pr["throw_sel"] = "kunai"
	pl.combat.tool_cd.clear()
	pl.combat.action = ""
	pl.combat.throw_tool()
	_ok("yokken_atilmaz", int(inv["kunai"]) == 0 and pl.combat.action != "throw")
	Projectile.yerde.clear()
	inv["kunai"] = 0
	pr["ryo"] = 1000
	Hud._buy("kunai", "Silahçı", ["kunai", "salve", "pill"])
	await _w(0.3)
	var odenen := 1000 - int(pr["ryo"])
	_ok("satin_alinca_10", int(inv["kunai"]) == 10, "odenen %d" % odenen)
	Hud.close_dialog()
	main.resume()
	var sat := 0
	for ucret in [load("res://scripts/core/shop_sell.gd").unit_price(int(Data.items["kunai"]["price"]) / S.paket("kunai"), 0, "weapon")]:
		sat = int(ucret) * 10
	_ok("satista_kar_yok", sat <= odenen, "10 kunai satisi %d, alisi %d" % [sat, odenen])
	for id in ["salve", "pill"]:
		var a := int(inv[id])
		pl.hp = 10.0
		main.use_item(id)
		_ok(id + "_azalir", int(inv[id]) == a - 1, "%d -> %d" % [a, int(inv[id])])
		inv[id] = 0
		pr.erase("salve_ready_c")
		pr.erase("pill_ready_c")
		pl.hp = 10.0
		var cak: float = pl.chakra
		main.use_item(id)
		_ok(id + "_yokken_calismaz", int(inv[id]) == 0 and pl.hp < 12.0)
	var es := {"inventory": {"kunai": 1, "smoke": 1, "okarina": 1, "salve": 1}}
	S.normalize_unlimited(es)
	_ok("eski_kayit", int(es["inventory"]["kunai"]) == 20 and int(es["inventory"]["smoke"]) == 5 and int(es["inventory"]["okarina"]) == 1, str(es["inventory"]))
	# taijutsu hizi
	var hiz := {}
	for v in [0.0, 100.0]:
		pr["mastery"]["taijutsu"] = v
		pr["weapon_drawn"] = false
		var c: Dictionary = pl.combat._combo(0)
		hiz[v] = [float(c.get("key_spd", -1.0)), float(c["dur"])]
	_ok("taijutsu_animasyon_hizi", hiz[100.0][0] > hiz[0.0][0] * 1.2 and hiz[100.0][1] < hiz[0.0][1], str(hiz))
	var e := Enemy.new()
	var ar = Enemy.archetype("rogue", 0)
	ar["respawn"] = false
	e.setup(ar)
	get_tree().current_scene.add_child(e)
	e.global_position = pl.global_position + Vector3(0, 0.5, -20)
	await _w(0.5)
	e.level = 100
	e._tai_h = -1.0
	_ok("dusman_ayni_egri", absf(e._tai_hiz() - S.vurus_hizi(100.0)) < 0.001, "%.2f" % e._tai_hiz())
	e.alet_say = {"kunai": 0, "shuriken": 0, "senbon": 0}
	_ok("dusman_aleti_biter", not e._ready_tools().has("kunai"), str(e._ready_tools()))
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("res://../_tmp/esya.jpg", 0.9)
	print("DORT BITTI")
	Game.delete_slot(96)
	Game.profile = {}
	get_tree().quit()
