extends "res://tests/dbg_kmod.gd"
## Kuyruklu düz vuruş kombosu: her vuruşun değme anı + dökümü. BIDS, CINS; VID=1: 60 kare/sn görüntü dizisi (--fixed-fps 60)
func _gor2(ad: String, b: String) -> void:
	if not has_meta("yer"):   # kayalardan uzak açıklık
		set_meta("yer", pl.global_position + pl.cam_forward() * 11.0)
	pl.global_position = Vector3(get_meta("yer").x, Game.ground_height(get_meta("yer").x, get_meta("yer").z) + 0.05, get_meta("yer").z)
	var cf: Vector3 = pl.cam_forward()
	pl.facing = atan2(-cf.x, -cf.z)
	await _w(0.2)
	var e = _kukla(1.5)
	pl.combat.lock_target = e
	await _w(0.15)
	e.set_physics_process(false)
	_k = [78.0, 4.3, 1.45, 1.05]
	var C = pl.combat
	var h0: float = e.hp
	var gorulen := {}
	var vid := OS.get_environment("VID") != ""
	var n := 0
	var bas := 0
	var t0 := Time.get_ticks_msec()
	var sn := 0.0
	while sn < 7.0 and gorulen.size() < 9:
		if bas % 8 == 0:
			_tus("attack", true)
		elif bas % 8 == 3:
			_tus("attack", false)
		bas += 1
		var v0: float = e.hp
		await get_tree().process_frame
		sn += get_process_delta_time()
		if is_instance_valid(e):
			e.global_position = e.global_position.lerp(pl.global_position + pl.face_dir() * 1.5, 0.2) if C.action != "attack" else e.global_position
		if vid:
			await _kare_yaz(b, n)
			n += 1
		if e.hp < v0 - 0.01 and not gorulen.has(C.step):
			gorulen[C.step] = true
			print("SO %s adim=%d stil=%s hasar=%.1f t=%.2f/%.2f tur=%s" % [b, C.step, C.style_id, v0 - e.hp, C.t, float(C._combo(C.step)["hit"]), LazyFx.g("SunaGarasu").bul(pl).d_tur])
			if not vid:
				await main.shot("%s_k%d" % [ad, C.step])
			if C.step >= C.son_adim():
				if vid:
					for _i in 30:
						await get_tree().process_frame
						await _kare_yaz(b, n)
						n += 1
				break
	_tus("attack", false)
	print("SO %s toplam=%.0f vurus=%d" % [b, h0 - e.hp, gorulen.size()])
	e.queue_free()
	await _w(0.7)
func _vur(g, ad: String) -> void:
	await _gor2(ad, g.st["key"].split("/")[1])
func _kare_yaz(b: String, n: int) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/mod/kv/%s_%03d.jpg" % [b.left(4), n], 0.92)
