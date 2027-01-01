extends "res://tests/dbg_fps_uc.gd"
## Oyuncunun kendi kaydı (YUVA): kaldığı yerde kart / işlemci süresi; kenar yumuşatma, ortam gölgesi, kumaş ve oyuncu modeli ayrı ayrı kapatılır


func _u() -> float:
	return snappedf(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, 0.1)


func _ready() -> void:
	await get_tree().process_frame
	await main.load_slot(int(OS.get_environment("YUVA")))
	while main.loading != null:
		await get_tree().create_timer(0.3).timeout
	await get_tree().create_timer(5.0).timeout
	Hud.close_dialog()
	Game.perf_uncap = true
	var pl = main.player
	print("KAYIT yer ", pl.global_position.round(), " saat ", snappedf(main.world.env.time_of_day, 0.01), " kıyafet ", pl.model.look.get("set_id"), " güç ", Game.profile.get("level"), " dost ", (Game.profile.get("friends", {}) as Dictionary).size(), " modlar ", Buffs.active.keys())
	print("KAYIT olduğu gibi ", await _olc(2.0), " üçgen ", _u())
	if OS.get_environment("PF") != "":
		await pf_yaz("kayıt duran")
	var cam := get_viewport().get_camera_3d()
	print("KAYIT kamera ", cam.name, " ağ sayısı görünür ", Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME))
	var vp := get_viewport()
	var ms := vp.msaa_3d
	vp.msaa_3d = Viewport.MSAA_DISABLED
	await get_tree().create_timer(0.4).timeout
	print("KAYIT kenar yumuşatma yok ", await _olc(1.2))
	vp.msaa_3d = ms
	var ee: Environment = main.world.env.env
	ee.ssao_enabled = false
	await get_tree().create_timer(0.4).timeout
	print("KAYIT ortam gölgesi yok ", await _olc(1.2))
	ee.ssao_enabled = true
	pl.model.visible = false
	print("KAYIT oyuncu yok ", await _olc(1.2), " üçgen ", _u())
	pl.model.visible = true
	Input.action_press("forward")
	print("KAYIT koşarken ", await _olc(5.0), " üçgen ", _u())
	if OS.get_environment("PF") != "":
		await pf_yaz("kayıt koşarken")
	Input.action_release("forward")
	get_tree().quit()
