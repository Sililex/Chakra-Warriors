extends Node
## El mühürleri yakından: her mühür × (ön, yan 3/4, omuz üstü). TEST_ALANI=1, env ET, CINS=m|f. Görüntü _tmp/tokumu/muhur_<ET>.jpg; ölçü "MU ..." (iki el arası uzaklık)
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _olc(m) -> String:
	var ob := ""
	for n in [["LeftUpperArm", "LeftShoulder"], ["LeftLowerArm", "LeftUpperArm"], ["LeftHand", "LeftLowerArm"], ["RightHand", "RightLowerArm"], ["RightIndexProximal", "RightHand"]]:
		var a: Transform3D = m.overlay.probe_pose[m.skel.find_bone(n[0])]
		var b: Transform3D = m.overlay.probe_pose[m.skel.find_bone(n[1])]
		ob += " %s %s %s |" % [n[0], str((b.affine_inverse() * a).origin.snapped(Vector3.ONE * 0.001)), str(a.basis.get_scale().snapped(Vector3.ONE * 0.01))]
	return ob
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var cins := OS.get_environment("CINS") if OS.get_environment("CINS") != "" else "m"
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": cins, "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.9, 0.75, 0.25), "top": Color(0.2, 0.25, 0.4), "bottom": Color(0.15, 0.15, 0.2), "pants": Color(0.15, 0.15, 0.2), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.3, 0.6), "age": OS.get_environment("YAS") if OS.get_environment("YAS") != "" else "teen"}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(2.0)
	Hud.close_dialog()
	Hud.visible = false
	Game.world.env.set("time_of_day", 0.45)
	var pl = Game.player
	pl.input_locked = 9999.0
	var m = pl.model
	print("MU yaş %.2f göğüs %.2f kol %.2f" % [m.age_scale, m.overlay.chest_scale, m.overlay.limb_scale])
	if false: print("MU parmak kemikleri: ", range(m.skel.get_bone_count()).map(func(i): return m.skel.get_bone_name(i)).filter(func(n): return "Hand" in n or "Thumb" in n or "Index" in n or "Middle" in n or "Ring" in n or "Little" in n or "Pinky" in n))
	for mi in m.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null or mi.skin == null or not mi.visible or not mi.mesh is ArrayMesh: continue
		for su in mi.mesh.get_surface_count():
			var ar: Array = mi.mesh.surface_get_arrays(su)
			if ar[Mesh.ARRAY_BONES] == null: continue
			var bn: PackedInt32Array = ar[Mesh.ARRAY_BONES]
			var wg: PackedFloat32Array = ar[Mesh.ARRAY_WEIGHTS]
			var vv: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]
			var st := bn.size() / maxi(1, vv.size())
			var ad := {}
			for b in mi.skin.get_bind_count():
				var nm: String = mi.skin.get_bind_name(b)
				if nm == "": nm = m.skel.get_bone_name(mi.skin.get_bind_bone(b))
				if nm.begins_with("Right") and ("Index" in nm or "Middle" in nm or "Thumb" in nm or nm == "RightHand"): ad[b] = nm
			var enb := {}
			for v in vv.size():
				for q in st:
					if wg[v * st + q] > 0.5 and ad.has(bn[v * st + q]):
						var pl2: Vector3 = mi.skin.get_bind_pose(bn[v * st + q]) * vv[v]
						var nm2: String = ad[bn[v * st + q]]
						var e2: Array = enb.get(nm2, [0, 0.0, 0.0])
						enb[nm2] = [e2[0] + 1, maxf(e2[1], pl2.y), (e2[2] if e2[2] is Vector3 else Vector3.ZERO) + pl2]
			for x in enb: enb[x][2] = (enb[x][2] / float(enb[x][0])).snapped(Vector3.ONE * 0.001)
			if not enb.is_empty(): print("MUEL ", mi.name, " ", mi.mesh.resource_path.get_file(), " ", enb)
	for n in ["RightHand", "RightMiddleProximal", "RightIndexProximal", "RightIndexIntermediate", "RightIndexDistal", "RightThumbMetacarpal", "RightThumbProximal", "RightThumbDistal"]:
		print("MUKEM ", n, " ", m.skel.get_bone_rest(m.skel.find_bone(n)).origin)
	for mi in m.find_children("*", "MeshInstance3D", true, false):
		if mi.skin == null or mi.name != "Body": continue
		for b in mi.skin.get_bind_count():
			var nm: String = mi.skin.get_bind_name(b)
			var bi: int = m.skel.find_bone(nm) if nm != "" else mi.skin.get_bind_bone(b)
			if bi >= 0 and m.skel.get_bone_name(bi) in ["RightUpperArm", "RightLowerArm", "RightHand", "RightIndexProximal", "RightIndexDistal", "RightThumbMetacarpal", "RightThumbDistal", "RightMiddleProximal", "LeftHand"]:
				var T: Transform3D = m.skel.get_bone_global_rest(bi) * mi.skin.get_bind_pose(b)
				print("MUBIND ", m.skel.get_bone_name(bi), " kayma ", T.origin.snapped(Vector3.ONE * 0.001), " dönme ", rad_to_deg(T.basis.get_rotation_quaternion().get_angle()), " eksen x ", m.skel.get_bone_global_rest(bi).basis.x.snapped(Vector3.ONE * 0.01), " yer ", m.skel.get_bone_global_rest(bi).origin.snapped(Vector3.ONE * 0.001))
	if OS.get_environment("OLC") == "1":
		get_tree().quit()
		return
	var cam := Camera3D.new()
	cam.fov = 26.0
	cam.near = 0.02
	main.add_child(cam)
	cam.current = true
	cam.global_position = pl.global_position + pl.face_dir() * 2.5 + Vector3.UP * 1.3
	cam.look_at(pl.global_position + Vector3.UP * 1.2)
	m.overlay.probe_bones = ["LeftHand", "RightHand"]
	m.overlay.probe_all = true
	for q in 40: await get_tree().process_frame
	print("MU mühür öncesi ölçek:", _olc(m))
	var adlar: Array = CastAnim.SEALS.keys()
	print("MU ölçek göğüs %.2f kol %.2f yaş %.2f" % [m.overlay.chest_scale, m.overlay.limb_scale, m.age_scale])
	var S := 360
	var W := Image.create(S * adlar.size(), S * 3, false, Image.FORMAT_RGB8)
	for i in adlar.size():
		var ca := CastAnim.new()
		ca.model = m
		ca.f = pl
		m.overlay.set_pose("cast", 1.0)
		m.play("idle", 0.05)
		for k in 14:
			m.overlay.set_pose("cast", 1.0)
			m.overlay.cast_pose = ca._seal_pose(adlar[i])
			await get_tree().process_frame
		for q in 60:
			await get_tree().process_frame
			if m.overlay.probe.has("RightHand"): break
		await get_tree().process_frame
		var hl: Vector3 = m.overlay.probe["LeftHand"]
		var hr: Vector3 = m.overlay.probe["RightHand"]
		var c: Vector3 = (hl + hr) * 0.5 + Vector3.UP * 0.06
		if adlar[i] == "Tairitsu": c = hr + Vector3.UP * 0.06
		var on: Vector3 = pl.face_dir()
		var sag: Vector3 = on.cross(Vector3.UP)
		m.overlay.probe_all = true
		for q in 3: await get_tree().process_frame
		var MC = load("res://scripts/combat/muhur.gd")
		var pp: Dictionary = m.overlay.probe_pose
		var G: Basis = MC._govde(m.overlay, m.skel)
		var dm: Dictionary = MC.veri()["m"][adlar[i]]
		var sat := ""
		for yan in ["Left", "Right"]:
			if not dm.has(yan): continue
			var e: Array = MC._el(m.overlay, m.skel, adlar[i], yan)
			sat += " %s kayma %s;" % [yan, str((e[4] as Vector3).snapped(Vector3.ONE * 0.001)) if e.size() > 4 else "-"]
			for bn in dm[yan]["T"]:
				var p0: Vector3 = pp[m.skel.find_bone(yan + bn)].origin
				var h0: Vector3 = pp[m.skel.find_bone(yan + "Hand")].origin
				var tt: Array = dm[yan]["T"][bn]
				var ww: Array = dm[yan]["W"]
				sat += " %s bilekten %s tasarım %s |" % [bn, str((G.inverse() * (p0 - h0)).snapped(Vector3.ONE * 0.001)), str(Vector3(tt[0] - ww[0], tt[1] - ww[1], tt[2] - ww[2]).snapped(Vector3.ONE * 0.001))]
		if adlar[i] in ["Uma", "I", "Tori"]: print("MU* ", adlar[i], sat)
		print("MU %s eller arası %.3f, göğüsten %.3f" % [adlar[i], hl.distance_to(hr), (c - pl.global_position).dot(on)])
		for a in 3:
			var yon: Vector3 = [on * 1.0 + Vector3.UP * 0.1, on * 0.7 + sag * 0.8 + Vector3.UP * 0.25, on * 0.35 - sag * 0.9 + Vector3.UP * 0.5][a]
			cam.global_position = c + yon.normalized() * 0.8
			cam.look_at(c)
			for k in 3:
				m.overlay.cast_pose = ca._seal_pose(adlar[i])
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var im: Image = get_viewport().get_texture().get_image()
			var h := im.get_height()
			im = im.get_region(Rect2i((im.get_width() - h) / 2, 0, h, h))
			im.resize(S, S, Image.INTERPOLATE_LANCZOS)
			im.convert(Image.FORMAT_RGB8)
			W.blit_rect(im, Rect2i(0, 0, S, S), Vector2i(S * i, S * a))
		ca.free()
	m.overlay.set_pose("cast", 0.0)
	for q in 40: await get_tree().process_frame
	print("MU mühür sonrası ölçek:", _olc(m))
	W.save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/tokumu/muhur_%s.jpg" % OS.get_environment("ET")), 0.9)
	print("MU BITTI")
	get_tree().quit()
