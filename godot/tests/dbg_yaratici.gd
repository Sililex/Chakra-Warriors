extends Node
## Karakter yaratma ekranının köy sahneleri: her köy için kuruluş süresi, FPS ve görüntü -> _tmp/yaratici/<köy>.jpg (KOYLER=a,b ile seçilir)
var main: Node


func _ready() -> void:
	await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://").path_join("../_tmp/yaratici"))
	var l: Array = Progress.HOME_VILLAGES.keys()
	if OS.has_environment("KOYLER"):
		l = OS.get_environment("KOYLER").split(",")
	var M = LazyFx.g("Menus")
	M._ctab = "kimlik"
	main.start_creator(3)
	for v in l:
		main.creator_state["village"] = v
		main._update_preview()
		M.creator(main, main.creator_state, main._update_preview, main._start_new_game)
		var t0 := Time.get_ticks_msec()
		var s: Node = null
		for n in Interiors.inst.room.get_children():
			if n.get_script() and String(n.get_script().resource_path).ends_with("yaratici_sahne.gd"):
				s = n
		if s == null:
			print("YARAT ", v, " SAHNE YOK")
			continue
		var enk := 0.0
		while not s.bitti and Time.get_ticks_msec() - t0 < 25000:
			var k := Time.get_ticks_usec()
			await get_tree().process_frame
			enk = maxf(enk, (Time.get_ticks_usec() - k) / 1000.0)
		var sure := Time.get_ticks_msec() - t0
		await get_tree().create_timer(1.0).timeout
		var a := Time.get_ticks_usec()
		for i in 90:
			await get_tree().process_frame
		print("YARAT %s bitti=%s kurulus %d ms, en uzun kare %d ms, FPS %d, cizim %d, ucgen %.1fM" % [v, s.bitti, sure, enk, 90.0e6 / (Time.get_ticks_usec() - a),
			RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1.0e6])
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/yaratici/%s.jpg" % v), 0.9)
	print("YARAT BITTI")
	get_tree().quit()
