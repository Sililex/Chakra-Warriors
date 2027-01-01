extends "res://tests/dbg_kmod.gd"
## Bugüne dek Blender'dan geçmemiş modlar: IDS=a,b,c ; ön / arka / yüz görüntüsü, düz vuruş kombosu (VUR=1), kapanış temizliği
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
	var yer: Vector3 = pl.global_position + pl.cam_forward() * 11.0
	for id in OS.get_environment("IDS").split(","):
		pl.hp = pl.max_hp
		pl.max_chakra = 9000.0
		pl.chakra = 9000.0
		pl.global_position = Vector3(yer.x, Game.ground_height(yer.x, yer.z) + 0.05, yer.z)
		yer += pl.cam_forward() * 6.0
		var cf: Vector3 = pl.cam_forward()
		pl.facing = atan2(-cf.x, -cf.z)
		_k = [25.0, 4.6, 1.5, 1.15]
		await _w(0.3)
		var once: int = pl.model.skel.get_child_count()
		pj.call("p_" + id, pl, null)
		await _w(0.55)
		await main.shot(id + "_ac")
		await _w(2.0)
		await main.shot(id + "_on")
		_k = [205.0, 4.6, 1.5, 1.15]
		await _w(0.15)
		await main.shot(id + "_arka")
		_k = [14.0, 1.3, 1.22, 1.38]
		await _w(0.15)
		await main.shot(id + "_yuz")
		if OS.get_environment("BAS") != "":   # başın öne eğikliği (derece, + aşağı): 3 sn
			var yaz := []
			for q in 10:
				var sk = pl.model.skel
				var hb: Basis = (sk.global_basis * sk.get_bone_global_pose(sk.find_bone("Head")).basis).orthonormalized()
				var gb: Basis = (sk.global_basis * sk.get_bone_global_pose(sk.find_bone("UpperChest")).basis).orthonormalized()
				yaz.append("%d/%d" % [rad_to_deg(asin(clampf(hb.y.dot(pl.face_dir()), -1, 1))), rad_to_deg(asin(clampf(gb.y.dot(pl.face_dir()), -1, 1)))])
				await _w(0.3)
			print("BAS %s %s" % [id, " ".join(yaz)])
		print("EM %s stil=%s" % [id, LazyFx.g("Modes").player_style()])
		if OS.get_environment("VUR") != "":
			await _kombo(id)
		for b in Buffs.active.keys():
			Buffs.remove(b)
		await _w(1.8)
		print("EM %s kapaninca iskelet cocuk %d -> %d" % [id, once, pl.model.skel.get_child_count()])
	get_tree().quit()

func _kombo(ad: String) -> void:
	var e = _kukla(1.5)
	pl.combat.lock_target = e
	await _w(0.15)
	e.set_physics_process(false)
	_k = [78.0, 4.4, 1.45, 1.05]
	var C = pl.combat
	var gor := {}
	var bas := 0
	var sn := 0.0
	while sn < 6.0:
		if bas % 8 == 0:
			_tus("attack", true)
		elif bas % 8 == 3:
			_tus("attack", false)
		bas += 1
		var v0: float = e.hp
		await get_tree().process_frame
		sn += get_process_delta_time()
		if C.action != "attack":
			e.global_position = e.global_position.lerp(pl.global_position + pl.face_dir() * 1.5, 0.2)
		if e.hp < v0 - 0.01 and not gor.has(C.step):
			gor[C.step] = true
			await main.shot("%s_k%d" % [ad, C.step])
			if C.step >= C.son_adim():
				break
	_tus("attack", false)
	_k = [38.0, 3.6, 1.15, 1.05]
	await _w(1.3)   # dövüş duruşu (rakip hâlâ karşıda)
	await main.shot(ad + "_dur")
	print("EM %s vurus=%d/%d" % [ad, gor.size(), C.son_adim() + 1])
	e.queue_free()
	await _w(0.5)
