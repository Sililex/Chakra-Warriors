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
	for st in ["ss_savas_reisi2", "set_akatsuki"]:
		Gear.grant(Game.profile, st, "set")
		Gear.preview_set_look(Game.profile["look"], st)
		pl.rebuild_model()
		await _w(1.5)
		dn = null
		for d in pl.model._dangles:
			if is_instance_valid(d) and d.ext_root >= 0 and d.chains.any(func(c): return c.has("dis")): dn = d
		if dn == null: print("CB ", st, " etek yok"); continue
		var nd := 0
		for c in dn.chains: nd += 1 if c.has("dis") else 0
		print("CB ", st, " dilim ", nd, " nokta ", dn._p[0].size(), " col_r ", dn.chains[0].get("col_r"), " dinlenme kure ", dn.rest_cols.size(), " ", dn.rest_cols.map(func(c): return [snappedf(c[0].y, 0.01), snappedf(c[1], 0.001), c[3]]))
		for ay in [[0.0, 1.0], [0.075, 1.0], [0.0, 1.35], [0.075, 1.35], [0.09, 1.35]]:
			dn.UC = ay[1]
			for c in dn.chains:
				if c.has("dis"):
					if not c.has("_ilk"): c["_ilk"] = c.get("col_r", 0.015)
					c["col_r"] = maxf(c["_ilk"], ay[0]); c.erase("_dp")
			olc = {}
			await _w(0.2)
			pl.model.skel.skeleton_updated.connect(_bacak_olc)
			Input.action_press("forward")
			await _w(1.9)
			Input.action_release("forward")
			pl.model.skel.skeleton_updated.disconnect(_bacak_olc)
			var y := []
			for k in olc: y.append("%s: %d/%d en cok %.1f ort %.1f" % [String(k).substr(10), olc[k][1], olc[k][0], olc[k][2] * 100.0, olc[k][3] / maxf(1, olc[k][1]) * 100.0])
			print("CB  aralik>=%.3f uc %.2f | " % ay, " | ".join(y))
			pl.respawn(Game.TEST_BAHCE + Vector3(0, 31, 0)); await _w(0.3)
	get_tree().quit()
var olc := {}
## bacak ekseni noktası, aynı yükseklikteki kumaşın dışında mı (dilimin yönünde, 4 cm bacak kalınlığıyla)
func _bacak_olc() -> void:
	var sk: Skeleton3D = dn.skel
	var H: Vector3 = sk.global_transform * sk.get_bone_global_pose(sk.find_bone("Hips")).origin
	var xf: Transform3D = sk.global_transform * sk.get_bone_global_pose(dn.ext_root) * dn.ext_rest_inv
	for sd in ["Left", "Right"]:
		var D: Vector3 = sk.global_transform * sk.get_bone_global_pose(sk.find_bone(sd + "LowerLeg")).origin
		var A: Vector3 = sk.global_transform * sk.get_bone_global_pose(sk.find_bone(sd + "Foot")).origin
		for u in [0.0, 0.25, 0.5, 0.75, 1.0]:
			var L: Vector3 = D.lerp(A, u)
			var en = null
			var ea := 9.0
			for ci in dn.chains.size():
				if not dn.chains[ci].has("dis"): continue
				var p: PackedVector3Array = dn._p[ci]
				for k in range(1, p.size()):
					if (p[k - 1].y - L.y) * (p[k].y - L.y) > 0.0: continue
					var q: Vector3 = p[k - 1].lerp(p[k], clampf((p[k - 1].y - L.y) / maxf(0.0001, p[k - 1].y - p[k].y), 0, 1))
					var y: Vector3 = (xf.basis * (dn.chains[ci]["dis"] as Vector3)); y.y = 0; y = y.normalized()
					var v: Vector3 = L - q; v.y = 0
					var yan: float = absf(v.cross(y).y)
					if yan < ea and yan < 0.09 and (L - H).dot(y) > 0.0:
						ea = yan; en = [v.dot(y) + 0.04, ci, k, rad_to_deg(Vector3.DOWN.angle_to(A - D))]
			var key := "%s u=%.2f" % ["diz-bilek", u]
			var o: Array = olc.get(key, [0, 0, 0.0, 0.0, ""])
			o[0] += 1
			if en != null and en[0] > 0.0:
				o[1] += 1; o[3] += en[0]
				if en[0] > o[2]: o[2] = en[0]; o[4] = "dilim %d nokta %d baldir acisi %.0f" % [en[1], en[2], en[3]]
			olc[key] = o
