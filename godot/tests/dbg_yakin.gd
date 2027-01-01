extends Node
## Tekerlekle yüze kadar yaklaşma: en yakın mesafe, yüzün ekrandaki yeri, birkaç açıdan görüntü
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _teker(pl, yon: int, n: int) -> void:
	for i in n:
		var e := InputEventMouseButton.new()
		e.button_index = yon
		e.pressed = true
		pl._unhandled_input(e)
		await get_tree().process_frame
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/yakin"))
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.2, 0.15, 0.1), "eye": Color(0.2, 0.15, 0.1), "skin": Color(0.96, 0.8, 0.66), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "age": "adult"}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	if Interiors.inst != null and Interiors.inst.inside != "": await Interiors.inst.exit()
	await _w(2.0)
	Hud.close_dialog()
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.45
	var pl = Game.player
	print("DORT HAZIR")
	await _teker(pl, MOUSE_BUTTON_WHEEL_UP, 40)
	await _w(1.5)
	print("DORT %s en_yakin %.2f gercek %.2f" % ["GECTI" if pl.cam_cur_dist < 0.45 else "KALDI", pl.cam_dist, pl.cam_cur_dist])
	for a in [["on", 180.0, 0.0], ["capraz", 140.0, -5.0], ["yan", 90.0, 0.0], ["alt", 180.0, 25.0], ["arka", 0.0, -12.0]]:
		pl.yaw = rad_to_deg(pl.facing) + float(a[1])
		pl.pitch = float(a[2])
		await _w(1.0)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("res://../_tmp/yakin/%s.jpg" % a[0], 0.9)
	pl.yaw = rad_to_deg(pl.facing) + 180.0
	pl.pitch = -5.0
	for k in [4, 5, 6]:
		await _teker(pl, MOUSE_BUTTON_WHEEL_DOWN, k)
		await _w(1.2)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("res://../_tmp/yakin/uzak_%d.jpg" % k, 0.9)
		print("DORT mesafe %.2f" % pl.cam_cur_dist)
	await _teker(pl, MOUSE_BUTTON_WHEEL_DOWN, 60)
	await _w(2.0)
	print("DORT %s en_uzak %.2f" % ["GECTI" if pl.cam_dist > 13.9 else "KALDI", pl.cam_dist])
	# Susanoo: sıradan Mangekyō gözle gider; Ebedi'ye erişen gözsüz de kurar
	var ey = pl.combat.modes.eyes
	var pr: Dictionary = Game.profile
	for tur in [["goz_mangekyo", false], ["goz_ems", true]]:
		for yv in ["sag_goz", "sol_goz"]:
			LazyFx.g("Gear").grant(pr, tur[0], yv)   # oyunun kendi eşya verme yolu
		LazyFx.g("Gear").apply_look(pr)   # gerçek takma yolu: göz türü görünüşe yazılır
		await _w(1.0)
		ey._start_susanoo()
		await _w(1.0)
		var a1: bool = ey.susanoo
		print("DORT takili goz turu %d, hak %s" % [ey._raw_kind("sag"), Susanoo.bound(pr)])
		for yv in ["sag_goz", "sol_goz"]: pr["equip"].erase(yv)
		LazyFx.g("Gear").apply_look(pr)
		await _w(1.0)
		var a2: bool = ey.susanoo
		if ey.susanoo: ey._end_susanoo()
		await _w(1.0)
		ey._start_susanoo()
		await _w(1.0)
		var a3: bool = ey.susanoo
		if ey.susanoo: ey._end_susanoo()
		await _w(0.5)
		print("DORT goz turu simdi %d, hak %s" % [ey._raw_kind("sag"), Susanoo.bound(pr)])
		print("DORT %s susanoo_%s gozle %s, goz cikinca suruyor %s, gozsuz aciliyor %s" % ["GECTI" if a1 and a2 == tur[1] and a3 == tur[1] else "KALDI", tur[0], a1, a2, a3])
	print("DORT BITTI")
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
