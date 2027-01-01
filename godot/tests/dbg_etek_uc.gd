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
var kam: Camera3D = null
var yon := 1.0
func _process(_d: float) -> void:
	if kam == null or pl == null: return
	var f: Vector3 = pl.face_dir()
	var o: Vector3 = pl.global_position + Vector3.UP * 0.85
	kam.global_position = o + (f * yon + f.cross(Vector3.UP) * 0.35).normalized() * 2.5 + Vector3.UP * 0.15
	kam.look_at(o)
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	var w := im.get_width(); var h := im.get_height()
	im = im.get_region(Rect2i(int(w * 0.3), 0, int(w * 0.4), h))
	im.save_png("D:/Naruto 3D Game/_tmp/kan/%s.png" % ad)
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
	Hud.show_game_hud(false)
	Cheats.weather = "clear"
	main.world.env.time_of_day = 0.5
	kam = Camera3D.new(); add_child(kam); kam.fov = 45.0; kam.top_level = true
	for st in ["set_akatsuki", "ss_sari_simsek", "ss_savas_reisi2"]:
		if not Gear.ITEMS.has(st) and Gear.item(st).is_empty():
			print("KAN yok ", st)
			continue
		Gear.grant(Game.profile, st, "set")
		Gear.preview_set_look(Game.profile["look"], st)
		pl.rebuild_model()
		await _w(1.0)
		yon = -1.0
		kam.make_current()
		Input.action_press("forward")
		await _w(1.0)
		kam.make_current()
		var G := []
		for i in 12:
			await RenderingServer.frame_post_draw
			G.append(get_viewport().get_texture().get_image())
			await get_tree().process_frame
		var es = null
		for n in pl.model.skel.get_children():
			if n.get_script() != null and String(n.get_script().resource_path).ends_with("etek_son.gd"): es = n
		if es != null:
			var t0 := Time.get_ticks_usec()
			for k in 30: es._process_modification_with_delta(0.016)
			print("KAN ", st, " son itme us ", (Time.get_ticks_usec() - t0) / 30)
		else:
			print("KAN ", st, " son itme yok")
		Input.action_release("forward")
		for i in G.size():
			var im: Image = G[i]
			var w := im.get_width(); var h := im.get_height()
			im.get_region(Rect2i(int(w * 0.34), int(h * 0.3), int(w * 0.32), int(h * 0.7))).save_jpg("D:/Naruto 3D Game/_tmp/kan/es_arka_%s_%02d.jpg" % [st, i], 0.9)
		pl.respawn(Game.TEST_BAHCE + Vector3(0, 31, 0))
		await _w(0.3)
	get_tree().quit()
