extends Node
## Yaratma ekranı: başlangıç kıyafetlerinde boyun, yandan / çaprazdan / arkadan (SETS=a,b  YAS=child|adult)
var main: Node

func _ready() -> void:
	await get_tree().process_frame
	main.start_creator(3)
	await get_tree().create_timer(1.5).timeout
	Hud.show_game_hud(false)
	for l in main.get_children():
		if l is CanvasLayer:
			l.visible = false
	var yol: String = ProjectSettings.globalize_path("res://").path_join("../_tmp/boyun")
	DirAccess.make_dir_recursive_absolute(yol)
	var sets: Array = Array(Gear.START_SETS) if OS.get_environment("SETS") == "" else Array(OS.get_environment("SETS").split(","))
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.fov = 30
	var isik := OmniLight3D.new()
	main.add_child(isik)
	isik.light_energy = 0.8
	print("BOYUN state ", main.creator_state)
	var VF = preload("res://scripts/actors/vroid_face.gd")
	var dene := [["taban", {}, {}], ["cizgi", {"chinOutlineFemale": 1.0}, {}], ["hepsi", {"chinOutlineFemale": 1.0, "chinUp": 1.0, "facelineUp": 1.0}, {"head": -1.0, "neck": -1.0}],
		["erkeksi", {"chinOutlineMale": 1.0}, {"head": 1.0}]]
	main.creator_state["gender"] = "f" if OS.get_environment("GEN") != "m" else "m"
	main.creator_state["start_set"] = "genin_suzume" if OS.get_environment("GEN") != "m" else "genin_ginrei"
	main.creator_state["hair_style"] = "kel" if OS.get_environment("SAC") == "" else OS.get_environment("SAC")
	main.creator_state.erase("vr")
	main._update_preview()
	await get_tree().create_timer(0.5).timeout
	var taban: Dictionary = (main.creator_state["vr"] as Dictionary).duplicate(true)
	for d in dene.duplicate():
		if d[0] in ["cizgi", "hepsi"]:
			dene.append([d[0] + "_ESKI", d[1], d[2]])
	var n := 0
	for d in dene:
		if String(d[0]).ends_with("_ESKI"):   # düzeltmesiz hâl: alt kenar listesi boş
			for k in VF._kenar:
				VF._kenar[k] = PackedInt32Array()
			VF._faces.clear()
		var vr: Dictionary = taban.duplicate(true)
		(vr["s"] as Dictionary).merge(d[1], true)
		(vr["b"] as Dictionary).merge(d[2], true)
		main.creator_state["vr"] = vr
		main.creator_state["hair_style"] = "kel"
		main._update_preview()
		await get_tree().create_timer(0.35).timeout
		var m = main.preview
		var sk: Skeleton3D = m.skel
		var c: Vector3 = (sk.global_transform * sk.get_bone_global_pose(sk.find_bone("Neck"))).origin + Vector3.UP * 0.07
		var fw2: Vector3 = m.global_transform.basis.z.normalized()
		cam.current = true
		for ac in [[90.0, 0.0], [115.0, -0.2], [180.0, -0.12], [-90.0, 0.1], [140.0, 0.0]]:
			cam.global_position = c + fw2.rotated(Vector3.UP, deg_to_rad(ac[0])) * 0.55 + Vector3.UP * ac[1]
			cam.look_at(c)
			isik.global_position = cam.global_position + Vector3.UP * 0.3
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			var h := im.get_height()
			im = im.get_region(Rect2i((im.get_width() - h) / 2, 0, h, h))
			im.resize(480, 480)
			im.save_jpg("%s/%02d_%s.jpg" % [yol, n, d[0]], 0.92)
			n += 1
	print("BOYUN BITTI ", taban)
	get_tree().quit()
