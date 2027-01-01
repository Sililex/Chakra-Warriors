extends Node
## Ters tutuşta el / bilek (liste 58): silah × durum, sağ el yakın çekim 3 açıdan + bilek açıları. TEST_ALANI=1; ET=etiket; YAS=teen/adult
## -> _tmp/ters/<ET>_<silah>.jpg, "TT" satırları (salınım: el ile ön kol arası açı, burulma: ön kol ekseninde bilek dönüşü)
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout
func _look(id: String) -> Dictionary:
	var pr = {"rank": 3, "gear": [], "equip": {}, "look": {"gender": "m", "age": OS.get_environment("YAS") if OS.get_environment("YAS") != "" else "adult", "hair_style": "kısa", "hair": Color(0.2, 0.15, 0.1), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8), "npc": false}}
	for g in ["tisort", "ninja_pant", "sandalet"]:
		Gear.grant(pr, g, Gear.item(g)["slot"])
	Gear.grant(pr, id, "sag")
	Gear.apply_look(pr)
	return pr["look"]
func _aci(m) -> String:
	var sk: Skeleton3D = m.skel
	var h := sk.find_bone("RightHand")
	var f := sk.find_bone("RightLowerArm")
	var a := sk.find_bone("RightUpperArm")
	var gh: Transform3D = sk.get_bone_global_pose(h)
	var gf: Transform3D = sk.get_bone_global_pose(f)
	var rel: Quaternion = (sk.get_bone_rest(h).basis.get_rotation_quaternion().inverse() * sk.get_bone_pose_rotation(h)).normalized()
	var ek: Vector3 = sk.get_bone_rest(h).origin.normalized()   # ön kol ekseni (ön kol uzayında)
	ek = (sk.get_bone_rest(h).basis.get_rotation_quaternion().inverse() * ek).normalized()
	var d := Vector3(rel.x, rel.y, rel.z).dot(ek)
	var tw := Quaternion(ek.x * d, ek.y * d, ek.z * d, rel.w).normalized()
	var sw := (rel * tw.inverse()).normalized()
	var r2: Quaternion = (sk.get_bone_rest(f).basis.get_rotation_quaternion().inverse() * sk.get_bone_pose_rotation(f)).normalized()
	return "salınım %.0f burulma %.0f dirsek %.0f" % [rad_to_deg(sw.get_angle()), rad_to_deg(wrapf(2.0 * atan2(d, rel.w), -PI, PI)), rad_to_deg((gf.origin - sk.get_bone_global_pose(a).origin).angle_to(gh.origin - gf.origin))]
var _olc := ""
var _kr := {}
## Kabza ekseni ile her parmağın eklemleri arası en kısa uzaklık (mm) + kabza yarıçapı; bilek salınım / burulma
func _olcu(m) -> String:
	var sk: Skeleton3D = m.skel
	var ek: Dictionary = load("res://scripts/combat/muhur.gd")._eklem(m.overlay, sk)
	if m.weapons.is_empty(): return ""
	var w: Dictionary = m.weapons[0]
	var n: Node3D = w["node"]
	if n.get_parent() != w["hand"]: return "elde değil"
	var hb := sk.find_bone("RightHand")
	var X: Transform3D = sk.get_bone_global_pose(hb) * (w["hand"] as Node3D).transform * n.transform
	var a := X.origin
	var z := X.basis.z.normalized()
	if not _kr.has(n):
		var r := 0.0
		for mi in ([n] if n is MeshInstance3D else []) + n.find_children("*", "MeshInstance3D", true, false):
			var T: Transform3D = n.global_transform.affine_inverse() * (mi as MeshInstance3D).global_transform
			for si in (mi as MeshInstance3D).mesh.get_surface_count():
				for v in (mi as MeshInstance3D).mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]:
					var q: Vector3 = T * v
					if absf(q.z) < 0.035: r = maxf(r, Vector2(q.x, q.y).length())
		_kr[n] = r * n.global_transform.basis.get_scale().x * 1000.0 / m.global_transform.basis.get_scale().x
	var s := "kabza %.0f mm;" % _kr[n]
	for f in ["Index", "Middle", "Ring", "Little", "Thumb"]:
		var P := []
		for g in (["Proximal", "Intermediate", "Distal"] if f != "Thumb" else ["Metacarpal", "Proximal", "Distal"]):
			var bi := sk.find_bone("Right" + f + g)
			P.append(sk.get_bone_global_pose(bi) * ((ek[bi][0] as Vector3) if ek.has(bi) else Vector3.ZERO))
		P.append(P[2] + (P[2] - P[1]) * 0.85)
		var en := 9.0
		var ort := Vector3.ZERO
		for i in 3:
			for t in 6:
				var c: Vector3 = P[i].lerp(P[i + 1], t / 5.0)
				en = minf(en, (c - a - z * (c - a).dot(z)).length())
		s += " %s %.0f" % [f.left(2), en * 1000.0]
	return s + " mm; " + _aci(m)
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "face": 0}
	main._start_new_game()
	await _w(1.0)
	while main.loading != null: await _w(0.3)
	await _w(1.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	pl.set_physics_process(false)
	pl.visible = false
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/ters"))
	var cam := Camera3D.new()
	cam.fov = 30
	cam.near = 0.02
	add_child(cam)
	cam.make_current()
	var K = load("res://scripts/combat/keyed_combos.gd")
	var WS = load("res://scripts/combat/weapon_stance.gd")
	var S := 330
	var durum := Array((OS.get_environment("DUR") if OS.get_environment("DUR") != "" else "bekle,savas,kosu,blok,vurus0,vurus1").split(","))
	var no := 0
	for id in (Array(OS.get_environment("WPN").split(",")) if OS.get_environment("WPN") != "" else ["katana", "tanto", "kunai_to", "kusanagi"]):
		var m = CharacterModel.new()
		main.add_child(m)
		m.setup(_look(id))
		var p: Vector3 = pl.global_position + Vector3(6.0 * no, 0, 10)
		no += 1
		p.y = Game.ground_height(p.x, p.z) + 1.5   # otların üstünde
		m.global_position = p
		if OS.get_environment("EKLEM") != "": WeaponRig.eklem_mod = int(OS.get_environment("EKLEM"))
		m.wstance = OS.get_environment("DURUS") if OS.get_environment("DURUS") != "" else "hafif"
		m.play("idle", 0.0, 1.0, true)
		m.set_drawn(true, false)
		m.rig.modification_processed.connect(func(): _olc = _olcu(m))
		await _w(1.4)
		var W := Image.create(S * durum.size(), S * 4, false, Image.FORMAT_RGB8)
		for i in durum.size():
			var du: String = durum[i]
			m.fight_on = du == "savas"
			m.overlay.set_pose("guard", 1.0 if du == "blok" else 0.0)
			m.play("run" if du == "kosu" else "idle", 0.1, 1.0, true)
			await _w(0.9)
			if du.begins_with("vurus"):
				var st: Array = K.steps(WS.combo_id(id, m.wstance))
				var ks: Dictionary = st[int(du.right(1)) % st.size()]
				m.overlay.play_keys(ks, 0.0001)
				for q in 14:
					m.overlay.key_t = float(ks["hit"])
					await get_tree().process_frame
			print("TT %s %s ters %s | %s" % [id, du, m.rev_grip, _olc])
			for k in 4:
				if du.begins_with("vurus"): m.overlay.key_t = float((K.steps(WS.combo_id(id, m.wstance)) as Array)[int(du.right(1))]["hit"])
				var h: Vector3 = (m.weapons[0]["node"] as Node3D).global_position
				var on: Vector3 = m.skel.global_transform.basis.z.normalized()
				var sag: Vector3 = -m.skel.global_transform.basis.x.normalized()
				var c: Vector3 = p + Vector3.UP * 0.95
				var yon: Vector3 = [(on * 0.8 + sag * 0.6), (sag * 1.0 + on * 0.15 + Vector3.UP * 0.15), (on * 0.9 + sag * 0.35 + Vector3.UP * 0.5), (sag * 0.7 - on * 0.7 + Vector3.UP * 0.1)][k].normalized()
				if k == 0: cam.global_position = c + yon * 4.4
				else: cam.global_position = h + yon * 0.72
				cam.look_at(c if k == 0 else h)
				await RenderingServer.frame_post_draw
				await RenderingServer.frame_post_draw
				var im := get_viewport().get_texture().get_image()
				var bh := im.get_height()
				im = im.get_region(Rect2i((im.get_width() - bh) / 2, 0, bh, bh))
				im.resize(S, S, Image.INTERPOLATE_LANCZOS)
				im.convert(Image.FORMAT_RGB8)
				W.blit_rect(im, Rect2i(0, 0, S, S), Vector2i(i * S, k * S))
			m.overlay.stop_keys()
		W.save_jpg(ProjectSettings.globalize_path("res://../_tmp/ters/%s_%s.jpg" % [OS.get_environment("ET"), id]), 0.9)
		m.queue_free()
	print("TT BITTI")
	get_tree().quit()
