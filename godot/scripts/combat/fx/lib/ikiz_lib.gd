class_name IkizLib
## Karakterin kendi bedeninden ikinci beden / fazladan uzuv: aynı ağlar, malzemeler ve son poz; seçilen kemikler kendi yönüne gider.
## Yeni model kurulmaz (aynı ağ yeni bir iskelete bağlanır), o yüzden ilk atışta donma yok.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const UP := Vector3.UP
const COCUK := {"RightUpperArm": "RightLowerArm", "RightLowerArm": "RightHand", "LeftUpperArm": "LeftLowerArm", "LeftLowerArm": "LeftHand",
	"RightUpperLeg": "RightLowerLeg", "RightLowerLeg": "RightFoot", "LeftUpperLeg": "LeftLowerLeg", "LeftLowerLeg": "LeftFoot",
	"Spine": "Chest", "Chest": "UpperChest", "UpperChest": "Neck", "Neck": "Head"}
const SIRA := ["Spine", "Chest", "UpperChest", "Neck", "RightUpperArm", "RightLowerArm", "LeftUpperArm", "LeftLowerArm", "RightUpperLeg", "RightLowerLeg", "LeftUpperLeg", "LeftLowerLeg"]


## fn(el) -> {"yon": {kemik: [model uzayı yön, ağırlık]}, "olc": {kemik: ölçek}, "bas": [sağ/sol dönüş, eğim] , "yumruk": ["Right"...], "ofs": Transform3D}
static func ikiz(pj, c: Node3D, sure: float, fn: Callable) -> Node3D:
	var mdl = c.get("model")
	if mdl == null or mdl.get("skel") == null:
		return null
	var sk: Skeleton3D = mdl.skel
	var kok := Node3D.new()
	I.koy(pj, kok, Vector3.ZERO)
	var g := Skeleton3D.new()
	kok.add_child(g)
	for i in sk.get_bone_count():
		g.add_bone(sk.get_bone_name(i))
		g.set_bone_rest(i, sk.get_bone_rest(i))
	for i in sk.get_bone_count():
		g.set_bone_parent(i, sk.get_bone_parent(i))
	var kati := []   # iskelete takılı katı parçalar (saç vb.)
	for x in (mdl as Node).find_children("*", "MeshInstance3D", true, false):
		var s := x as MeshInstance3D
		if s.mesh == null or not s.is_visible_in_tree() or s.mesh is QuadMesh or s.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY or String(s.name) == "UzakYuz":
			continue
		var n := MeshInstance3D.new()
		n.mesh = s.mesh
		n.material_override = s.material_override
		n.material_overlay = s.material_overlay
		n.cast_shadow = s.cast_shadow
		for m in s.get_surface_override_material_count():
			n.set_surface_override_material(m, s.get_surface_override_material(m))
		if s.skin != null and s.get_node_or_null(s.skeleton) == sk:
			n.skin = s.skin
			g.add_child(n)
			n.transform = s.transform if s.get_parent() == sk else Transform3D.IDENTITY
			n.skeleton = NodePath("..")
		else:
			var a: Node = s.get_parent()
			while a != null and a != mdl and not a is BoneAttachment3D:
				a = a.get_parent()
			if not a is BoneAttachment3D:
				n.free()
				continue
			g.add_child(n)
			var bi := sk.find_bone((a as BoneAttachment3D).bone_name)
			if bi < 0:
				n.queue_free()
				continue
			kati.append([n, bi, (a as Node3D).global_transform.affine_inverse() * s.global_transform])
		for b in s.get_blend_shape_count():
			n.set_blend_shape_value(b, s.get_blend_shape_value(b))
		for p in s.get_property_list():
			var ad := String(p["name"])
			if ad.begins_with("instance_shader_parameters/"):
				var v = s.get(ad)
				if v != null:
					n.set(ad, v)
		n.extra_cull_margin = 2.0
	var kc := [c]
	var ks := [sk]
	var kg := [g]
	var t0 := Combat.saat_ms()
	var gun := func():
		var s2 = VFX.canli(ks)
		var y = VFX.canli(kg)
		var cc = VFX.canli(kc)
		if s2 == null or y == null or cc == null:
			return
		var R: Dictionary = fn.call((Combat.saat_ms() - t0) / 1000.0)
		for i in s2.get_bone_count():
			y.set_bone_pose_position(i, s2.get_bone_pose_position(i))
			y.set_bone_pose_rotation(i, s2.get_bone_pose_rotation(i))
			y.set_bone_pose_scale(i, s2.get_bone_pose_scale(i))
		y.global_transform = (R.get("ofs", Transform3D.IDENTITY) as Transform3D) * s2.global_transform
		var f: Vector3 = cc.face_dir()
		var ters: Basis = (s2.global_transform.basis as Basis).orthonormalized().inverse()
		var yon: Dictionary = R.get("yon", {})
		for b in SIRA:
			if not yon.has(b):
				continue
			var i: int = y.find_bone(b)
			var j: int = y.find_bone(COCUK[b])
			if i < 0 or j < 0:
				continue
			var gi: Transform3D = y.get_bone_global_pose(i)
			var a: Vector3 = (y.get_bone_global_pose(j).origin - gi.origin)
			if a.length() < 0.0001:
				continue
			var q: Array = yon[b]
			var v: Vector3 = q[0]
			var h: Vector3 = (ters * (UP.cross(f) * v.x + UP * v.y + f * v.z)).normalized()
			var don := Quaternion.IDENTITY.slerp(Quaternion(a.normalized(), h), clampf(float(q[1]), 0.0, 1.0))
			var pr: int = y.get_bone_parent(i)
			var pb: Basis = y.get_bone_global_pose(pr).basis.orthonormalized() if pr >= 0 else Basis.IDENTITY
			y.set_bone_pose_rotation(i, (pb.inverse() * Basis(don) * gi.basis.orthonormalized()).orthonormalized().get_rotation_quaternion())
		if R.has("bas"):
			var hi: int = y.find_bone("Head")
			var pr2: int = y.get_bone_parent(hi)
			var pb2: Basis = y.get_bone_global_pose(pr2).basis.orthonormalized()
			var fl: Vector3 = ters * f
			var d := Basis(ters * UP, deg_to_rad(float(R["bas"][0]))) * Basis((ters * UP).cross(fl).normalized(), deg_to_rad(float(R["bas"][1])))
			y.set_bone_pose_rotation(hi, (pb2.inverse() * d * y.get_bone_global_pose(hi).basis.orthonormalized()).orthonormalized().get_rotation_quaternion())
		for ta in R.get("yumruk", []):
			for pa in ["Index", "Middle", "Ring", "Little"]:
				for q2 in [["Proximal", 1.35], ["Intermediate", 1.45], ["Distal", 0.95]]:
					var fi: int = y.find_bone(String(ta) + pa + String(q2[0]))
					if fi >= 0:
						y.set_bone_pose_rotation(fi, y.get_bone_rest(fi).basis.get_rotation_quaternion() * Quaternion(Vector3.RIGHT, float(q2[1])))
		var olc: Dictionary = R.get("olc", {})
		for b in olc:
			var i2: int = y.find_bone(b)
			if i2 >= 0:
				var o = olc[b]
				y.set_bone_pose_scale(i2, y.get_bone_pose_scale(i2) * (o if o is Vector3 else Vector3.ONE * maxf(0.001, float(o))))
		for q3 in kati:
			if is_instance_valid(q3[0]):
				q3[0].transform = y.get_bone_global_pose(q3[1]) * (q3[2] as Transform3D)
	sk.skeleton_updated.connect(gun)
	gun.call()
	var kk := [kok]
	pj.after(sure, func():
		var s3 = VFX.canli(ks)
		if s3 != null and s3.skeleton_updated.is_connected(gun):
			s3.skeleton_updated.disconnect(gun)
		var z = VFX.canli(kk)
		if z != null:
			z.queue_free())
	return kok


## Uzuv kökten uca açılır, uçtan köke kapanır. ac: açılış anı, sn: açılış süresi, kap: kapanış anı -> [kök, orta, uç] ölçekleri
static func ac_kapa(el: float, ac: float, sn: float, kap: float, ks: float) -> Array:
	var o := []
	for i in 3:
		var a := smoothstep(ac + sn * 0.28 * i, ac + sn * (0.44 + 0.28 * i), el)
		a += 0.16 * sin(a * PI)
		var k := 1.0 - smoothstep(kap + ks * 0.28 * (2 - i), kap + ks * (0.44 + 0.28 * (2 - i)), el)
		o.append(maxf(0.001, a * k))
	return o


static func son_kemik(k: Node3D, bone: String) -> Vector3:
	var g: Skeleton3D = k.get_child(0)
	return g.global_transform * g.get_bone_global_pose(g.find_bone(bone)).origin
