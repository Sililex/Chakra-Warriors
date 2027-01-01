extends "res://tests/dbg_kmod.gd"
## Eski modların yeni hâli: düşman kullanımı, yenileme, moddan moda geçiş, tam kapanış, GPU maliyeti
const ID := ["tenseigan_chakura_modo", "rikudo_sennin_modo", "rikudo_senjutsu", "yoton_chakura_modo", "raiton_armor", "raiton_chakura_modo", "raigeki_no_yoroi", "doton_iwa_no_yoroi",
	"sanmai_no_shinka", "sennin_modo", "hakuja_sennin_modo", "hoshigaki_gyojin", "senninka", "jugo_ofke", "cho_modo"]


func _ready() -> void:
	process_priority = 200
	await get_tree().process_frame
	var g0 := OS.get_environment("CINS") if OS.get_environment("CINS") != "" else "m"
	main.shot_dir = "D:/Naruto 3D Game/_tmp/mod/eski"
	main.creator_state = {"slot": 3, "name": "Test", "gender": g0, "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "konoha", "element": "katon", "hair_style": "s1" if g0 == "m" else "f1", "hair": Color(0.08, 0.08, 0.09), "top": Color(0.16, 0.26, 0.4), "pants": Color(0.16, 0.2, 0.3), "eye": Color(0.15, 0.15, 0.15)}
	main._start_new_game()
	pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(3.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	main.world.env.time_of_day = 0.42
	for n in main.world.find_children("*", "MultiMeshInstance3D", true, false):
		n.visible = false
	cc = Camera3D.new()
	main.add_child(cc)
	cc.fov = 38.0
	cc.make_current()
	pl.max_hp = 5000.0
	var pj = LazyFx.g("PathJutsu").get_pinst()
	var G = LazyFx.g("ModGorunum")
	var fc: Vector3 = pl.cam_forward()
	pl.facing = atan2(-fc.x, -fc.z)
	await _w(0.3)
	var e = _kukla(1.0)
	e.global_position = pl.global_position + pl.face_dir().cross(Vector3.UP) * 1.5
	e.set("facing", pl.facing)
	await _w(0.3)
	e.set_physics_process(false)
	_k = [22.0, 4.6, 1.4, 1.1]
	pl.max_hp = 1e7
	for id in (Array(OS.get_environment("IDS").split(",")) if OS.get_environment("IDS") != "" else ID if OS.get_environment("P") != "2" else []):
		pl.hp = pl.max_hp
		e.global_position = pl.global_position + pl.face_dir().cross(Vector3.UP) * 1.5
		var once: int = e.model.skel.get_child_count()
		e.hp = e.max_hp
		pj.call("p_" + id, e, null)
		await _w(1.7)
		var g = G.bul(e)
		var var_mi: bool = g != null and g._guc > 0.9 and g.mats.size() > 0
		var st: String = LazyFx.g("Modes").npc_style(e)
		await main.shot("npc_" + id)
		if id == "jugo_ofke":   # 2. aşama
			pj.call("p_" + id, e, null)
			await _w(1.8)
			await main.shot("npc_jugo_ofke2")
			g = G.bul(e)
			print("M3 jugo asama2 tur=%s" % (g.tur if g != null else "yok"))
		e.buffs.clear()
		for ch in e.get_children():   # süre doldu say (düşmanda mod yalnız süreyle biter)
			if ch is Timer and ch.wait_time <= 3.0:
				ch.queue_free()
		await _w(1.7)
		print("M3 %s gorunus=%s stil=%s kapandi=%s cocuk %d->%d" % [id, var_mi, st, G.bul(e) == null and not e.has_meta("mod_tarz"), once, e.model.skel.get_child_count()])
	if OS.get_environment("P") == "1":
		get_tree().quit()
		return
	e.queue_free()
	pj.call("p_raiton_armor", pl, null)
	await _w(1.6)
	pj.call("p_raiton_armor", pl, null)
	await _w(1.6)
	print("M3 yenileme duruyor=%s" % (G.bul(pl) != null and G.bul(pl)._guc > 0.9))
	pj.call("p_yoton_chakura_modo", pl, null)
	Buffs.remove("raiton_armor")
	await _w(2.5)
	print("M3 gecis tur=%s" % (G.bul(pl).tur if G.bul(pl) != null else "yok"))
	Buffs.remove("yoton_chakura")
	await _w(1.8)
	print("M3 oyuncu kapandi=%s" % (G.bul(pl) == null))
	var vp := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	_k = [20.0, 3.4, 1.3, 1.1]
	for id in ["", "tenseigan_chakura_modo", "rikudo_sennin_modo", "raiton_chakura_modo", "sanmai_no_shinka"]:
		if id != "":
			pj.call("p_" + id, pl, null)
		await _w(1.9)
		var tp := 0.0
		for i in 40:
			await get_tree().process_frame
			tp += RenderingServer.viewport_get_measured_render_time_gpu(vp)
		print("M3 GPU %s %.2f ms" % [id if id != "" else "bos", tp / 40.0])
		for b in Buffs.active.keys():
			Buffs.remove(b)
		await _w(0.9)
	get_tree().quit()
