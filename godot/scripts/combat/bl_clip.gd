extends RefCounted
## Blender'da oyunun kendi insan iskeletinde yapılmış klip (data/anim/cagiran/<ad>.json): her karede her kemiğin dinlenmeye göre
## MODEL uzayı dönüşü (parmaklar dahil) + kalça kayması. Boy farkı kalça yüksekliği oranıyla giderilir. Oyuncu ve yapay zekâ aynı.
static var _c := {}


static func info(ad: String) -> Dictionary:
	if not _c.has(ad):
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/anim/cagiran/%s.json" % ad))
		for b in d["b"]:
			d["b"][b] = PackedFloat32Array(d["b"][b])
		_c[ad] = d
	return _c[ad]


## kare: ondalıklı; w: alttaki pozdan geçiş ağırlığı. ad "klip|0.3": bacak payı 0.3 (yürürken atış). Üst beden gerçek kalçaya göre durur:
## bacak payı 1 iken klibin aynısı, yürürken dönüşlü klipte bel burulmaz
const ALT := ["Hips", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "LeftToes", "RightUpperLeg", "RightLowerLeg", "RightFoot", "RightToes"]
static func apply(ov, sk: Skeleton3D, ad: String, kare: float, w: float) -> void:
	var bp1 := 1.0
	if ad.contains("|"):
		bp1 = float(ad.get_slice("|", 1))
		ad = ad.get_slice("|", 0)
	var d := info(ad)
	var n := int(d["n"])
	var i := clampi(int(floor(kare)), 0, n)
	var i2 := mini(i + 1, n)
	var u := clampf(kare - float(i), 0.0, 1.0)
	var hb: int = ov._fb(sk, "Hips")
	if hb < 0:
		return
	var k: float = sk.get_bone_global_rest(hb).origin.y / float(d["hh"])
	var a: Array = d["hip"][i]
	var b: Array = d["hip"][i2]
	var off := Vector3(a[0], a[1], a[2]).lerp(Vector3(b[0], b[1], b[2]), u) * k
	var par := sk.get_bone_parent(hb)
	var pb: Basis = sk.get_bone_global_pose(par).basis.orthonormalized() if par >= 0 else Basis.IDENTITY
	sk.set_bone_pose_position(hb, sk.get_bone_pose_position(hb).lerp(sk.get_bone_rest(hb).origin + pb.inverse() * off, w * bp1))
	var kf := Basis.IDENTITY   # klip kalçası -> gerçek kalça
	for bn in d["b"]:   # sıra ebeveynden çocuğa
		var bi: int = ov._fb(sk, bn)
		if bi < 0:
			continue
		var q: PackedFloat32Array = d["b"][bn]
		var o := i * 4
		var o2 := i2 * 4
		var r := Quaternion(q[o], q[o + 1], q[o + 2], q[o + 3]).normalized().slerp(Quaternion(q[o2], q[o2 + 1], q[o2 + 2], q[o2 + 3]).normalized(), u)
		var alt: bool = bn in ALT
		var want := (Basis(r) if alt else kf * Basis(r)) * sk.get_bone_global_rest(bi).basis.orthonormalized()
		var bp := sk.get_bone_parent(bi)
		var pg: Basis = sk.get_bone_global_pose(bp).basis.orthonormalized() if bp >= 0 else Basis.IDENTITY
		sk.set_bone_pose_rotation(bi, sk.get_bone_pose_rotation(bi).slerp((pg.inverse() * want).get_rotation_quaternion().normalized(), w * bp1 if alt else w))
		if bi == hb and bp1 < 1.0:
			kf = sk.get_bone_global_pose(hb).basis.orthonormalized() * sk.get_bone_global_rest(hb).basis.orthonormalized().inverse() * Basis(r).inverse()
