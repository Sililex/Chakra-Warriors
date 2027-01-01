extends Node
## Uzun süre durunca yokuş yayı büyüyor mu; ardından yürürken kemikler sağlam mı (ESKI=1: eski hesabı aynı ölçümle taklit eder)
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _saglam(m) -> bool:
	for i in m.skel.get_bone_count():
		if not m.skel.get_bone_global_pose(i).is_finite(): return false
	return true
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "raiton", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	var ov = pl.model.overlay
	ov._sl_x += 0.02   # basamaktan yeni inmiş gibi küçük fark
	var enb := 0.0
	for i in 40:
		await _w(0.5)
		enb = maxf(enb, absf(ov._sl_x - pl.global_position.y)) if i > 2 else enb
	print("SO duruyor fark=%s en buyuk=%s hiz=%s saglam=%s" % [ov._sl_x - pl.global_position.y, enb, ov._sl_v, _saglam(pl.model)])
	for tur in 2:
		if tur == 1:   # bozuk sayının görüntüsü videodakiyle aynı mı
			ov._sl_x = NAN
			ov._sl_v = NAN
		Input.action_press("forward")
		await _w(0.8)
		print("SO yururken tur=%d hiz=%.1f saglam=%s of=%s" % [tur, Vector2(pl.velocity.x, pl.velocity.z).length(), _saglam(pl.model), ov._sl_of])
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("../_tmp/gorunmez/tur%d.jpg" % tur, 0.88)
		Input.action_release("forward")
		await _w(1.0)
		print("SO durdu tur=%d saglam=%s" % [tur, _saglam(pl.model)])
	print("SO BITTI")
	get_tree().quit()
