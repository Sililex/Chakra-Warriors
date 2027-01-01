extends Node
## Eksilterek ölçüm: her parça kapatılıp ekran kartı / işlemci süresi yazılır. KOY=ad,ad
var main: Node
var _k: Array = []
var _t := 0
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22)}
	main._start_new_game()
	await get_tree().create_timer(5.0).timeout
	while main.loading != null:
		await get_tree().create_timer(0.5).timeout
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await get_tree().create_timer(1.5).timeout
	await get_tree().create_timer(6.0).timeout
	for kd in OS.get_environment("KOY").split(","):
		var v: Dictionary = Game.village(kd)
		var p := Vector3(float(v["x"]), 0, -float(v["y"]) + float(v["r"]) + 300.0)
		p.y = Game.terrain_height(p.x, p.z) + 1.0
		Game.player.global_position = p
		if kd == "konoha":
			p = Vector3(-500, 14, 900)
			Game.player.global_position = p
		print("YAKLAS ", kd)
		await get_tree().create_timer(25.0).timeout
		var vp := get_viewport()
		RenderingServer.viewport_set_measure_render_time(vp.get_viewport_rid(), true)
		var env: Environment = Game.world.env.env
		var sun: DirectionalLight3D = Game.world.env.sun
		print("KARE ayar msaa %d fxaa %d taa %s ölçek %.2f gölge kip %d uzak %.0f ssao %s ssil %s sdfgi %s hacim sis %s glow %s" % [vp.msaa_3d, vp.screen_space_aa, vp.use_taa, vp.scaling_3d_scale, sun.directional_shadow_mode, sun.directional_shadow_max_distance, env.ssao_enabled, env.ssil_enabled, env.sdfgi_enabled, env.volumetric_fog_enabled, env.glow_enabled])
		await _olc(kd, "hepsi")
		for ad in ["gölge", "ssao", "ssil", "glow", "hacimsis", "msaa", "çizgi", "Vegetation", "Parsel", "Manzara", "WorldStream", "Env", "Sites", "Ambience", "Terrain"]:
			var geri: Callable
			match ad:
				"gölge":
					var e0 := sun.shadow_enabled
					sun.shadow_enabled = false
					geri = func(): sun.shadow_enabled = e0
				"ssao":
					var e1 := env.ssao_enabled
					env.ssao_enabled = false
					geri = func(): env.ssao_enabled = e1
				"ssil":
					var e2 := env.ssil_enabled
					env.ssil_enabled = false
					geri = func(): env.ssil_enabled = e2
				"glow":
					var e3 := env.glow_enabled
					env.glow_enabled = false
					geri = func(): env.glow_enabled = e3
				"hacimsis":
					var e4 := env.volumetric_fog_enabled
					env.volumetric_fog_enabled = false
					geri = func(): env.volumetric_fog_enabled = e4
				"msaa":
					var e5 := vp.msaa_3d
					vp.msaa_3d = Viewport.MSAA_DISABLED
					geri = func(): vp.msaa_3d = e5
				"çizgi":
					var kp := []
					for mi in vp.get_camera_3d().find_children("*", "MeshInstance3D", true, false):
						if mi.visible:
							mi.visible = false
							kp.append(mi)
					geri = func():
						for m in kp:
							m.visible = true
				_:
					var kp2 := []
					for c in Game.world.get_children():
						if String(c.name).begins_with(ad) and c is Node3D and c.visible:
							c.visible = false
							kp2.append(c)
					if kp2.is_empty():
						print("KARE yok ", ad)
						continue
					geri = func():
						for c in kp2:
							c.visible = true
			await _olc(kd, "-" + ad)
			geri.call()
			await get_tree().process_frame
		for c in Game.world.get_children():
			print("KARE dal ", c.name, " ", c.get_class())
	print("VADI bitti")
	get_tree().quit()


func _olc(kd: String, ad: String) -> void:
	await get_tree().create_timer(0.8).timeout
	var v := get_viewport().get_viewport_rid()
	var g := 0.0
	var c := 0.0
	for i in 60:
		await get_tree().process_frame
		g += RenderingServer.viewport_get_measured_render_time_gpu(v)
		c += RenderingServer.viewport_get_measured_render_time_cpu(v)
	print("KARE %s %-12s ekran kartı %.1f ms, çizim işlemci %.1f ms, çizim %d, üçgen %.1fM" % [kd, ad, g / 60.0, c / 60.0, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6])
