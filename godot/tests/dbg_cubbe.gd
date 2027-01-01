extends Node
## Uzun cübbe gerçek oyuncuda: koş, sağa sola dön, vur, zıpla. Eteğin bedene göre yönü (yaw) ve kayması ölçülür, kareler _tmp/cubbe/
var main: Node
var pl
var et := "bos"
var fr := 0
var say := 0
var en := {}
var dn = null
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _olc() -> Array:
	if dn == null or not is_instance_valid(dn) or dn._p.size() != dn.chains.size():
		return [0.0, 0.0, 0.0]
	var sk: Skeleton3D = dn.skel
	var xf: Transform3D = sk.global_transform * sk.get_bone_global_pose(dn.ext_root) * dn.ext_rest_inv
	var yaw := 0.0
	var kay := Vector3.ZERO
	var kk := Vector3.ZERO
	var n := 0
	for ci in dn.chains.size():
		var ch: Dictionary = dn.chains[ci]
		if not ch.has("dis"): continue
		var r: PackedVector3Array = ch["rest"]
		var u := r.size() - 1
		var b := int(ch["b0"]) + u
		var ger: Vector3 = sk.global_transform * sk.get_bone_global_pose(b).origin   # ekranda çizilen yer
		var din: Vector3 = xf * r[u]
		kay += ger - din
		kk += sk.global_transform * sk.get_bone_global_pose(int(ch["b0"])).origin - xf * r[0]
		var o: Vector3 = xf.origin
		var hp: Vector3 = sk.global_transform * sk.get_bone_global_pose(dn.ext_root).origin
		yaw += wrapf(atan2(ger.x - hp.x, ger.z - hp.z) - atan2(din.x - hp.x, din.z - hp.z), -PI, PI)
		n += 1
	return [rad_to_deg(yaw / maxi(n, 1)), (kay / maxi(n, 1)).length(), (kk / maxi(n, 1)).length()]
func _process(_d: float) -> void:
	if et == "bos" or pl == null: return
	fr += 1
	if fr % 7 == 0 and say < 90:
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		var w := im.get_width(); var h := im.get_height()
		im = im.get_region(Rect2i(int(w * 0.38), int(h * 0.3), int(w * 0.24), int(h * 0.54)))
		im.convert(Image.FORMAT_RGB8)
		im.resize(256, 324)
		im.save_jpg("D:/Naruto 3D Game/_tmp/cubbe/%03d_%s.jpg" % [say, et], 0.9)
		say += 1
func _son() -> void:
	if et == "bos": return
	var o := _olc()
	var e: Array = en.get(et, [0.0, 0.0, 0.0, 0])
	en[et] = [maxf(e[0], absf(o[0])), maxf(e[1], o[1]), maxf(e[2], o[2]), int(e[3]) + 1]
func _bas(a: Array, s: float) -> void:
	for x in a: Input.action_press(x)
	await _w(s)
	for x in a: Input.action_release(x)
func _ready() -> void:
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/cubbe")
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await _w(1.0)
	while main.loading != null: await _w(0.3)
	await _w(1.5)
	Hud.close_dialog()
	pl = main.player
	var kt := StaticBody3D.new()
	var ks := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(160, 1, 160)
	ks.shape = bx
	kt.add_child(ks)
	var km := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = bx.size
	km.mesh = bm
	kt.add_child(km)
	main.add_child(kt)
	kt.global_position = Game.TEST_BAHCE + Vector3(0, 30, 0)
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 31, 0))
	Gear.grant(Game.profile, OS.get_environment("SET") if OS.get_environment("SET") != "" else "set_akatsuki", "set")
	Gear.preview_set_look(Game.profile["look"], OS.get_environment("SET") if OS.get_environment("SET") != "" else "set_akatsuki")
	pl.rebuild_model()
	Hud.show_game_hud(false)
	await _w(2.0)
	Cheats.weather = "clear"
	main.world.env.time_of_day = 0.5
	var ex := []
	for d in pl.model._dangles:
		if is_instance_valid(d) and d.ext_root >= 0:
			ex.append(d.chains.size())
			if d.chains.any(func(c): return c.has("dis")): dn = d
	print("CB set ", Gear.equipped(Game.profile, "set").get("id"), " etek zincirleri ", ex, " etekli ", pl.model._etekli, " hizli yol ", dn != null and dn._nat != null)
	pl.model.skel.skeleton_updated.connect(_son)
	print("CB giyilen ", pl.model.look.get("set_id"))
	et = "dur"; await _w(0.6)
	et = "kos"; await _bas(["forward"], 1.6)
	et = "sag"; await _bas(["right"], 0.8)
	et = "sol"; await _bas(["left"], 0.8)
	et = "geri"; await _bas(["back"], 0.8)
	et = "dur2"; await _w(0.5)
	et = "vur"
	for i in 9:
		await _bas(["attack"], 0.06)
		await _w(0.26)
	et = "hizli"; await _bas(["forward", "dash"], 1.4)
	et = "zipla"
	await _bas(["forward", "jump"], 0.7)
	await _w(0.6)
	et = "bos"
	if OS.get_environment("SAY") != "":
		var yok := []
		var var_ := 0
		for x in DirAccess.get_files_at("res://data/el_bl"):
			if not x.ends_with("_m.res"): continue
			var ms = load("res://scripts/core/mesh_arr.gd").load_lean("res://data/el_bl/" + x)
			if ms.has_meta("salla") or (ms.has_meta("dyn") and not (ms.get_meta("dyn") as Array).is_empty()): var_ += 1
			else: yok.append(x.trim_prefix("t9_").trim_suffix("_m.res"))
		print("CB kumas var ", var_, " yok ", yok.size(), " ", yok.filter(func(q): return not String(q).begins_with("ss_")))
	for k in en:
		print("CB %s: donus farki %.0f derece, etek ucu kaymasi %.2f m, etek beli kaymasi %.3f m, kare %d" % [k, en[k][0], en[k][1], en[k][2], en[k][3]])
	print("CB BITTI")
	get_tree().quit()
