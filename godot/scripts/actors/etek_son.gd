extends SkeletonModifier3D
## Uzun etek / palto: bacağın BU karedeki son duruşuna göre son itme. Kumaş adımı bacağın önceki karedeki yerini bilir; koşan baldır bir karede
## 10 cm'den çok yol aldığı için kumaşı deliyordu. İskeletin son değiştiricisi olarak çalışır; kumaşın kendi hareket durumuna dokunmaz.

var model: Node = null
static var kapali := false
const KALIN := 0.02
var _diz := [-2, -2]
var _ayak := [-1, -1]
var _uc := [-1, -1]
var _taban := [[], []]   # ayak kemiğine göre [topuk, burun]: çizmenin tabanı (dinlenme duruşundan)


func _process_modification_with_delta(_dt: float) -> void:
	if kapali or model == null or not is_instance_valid(model) or not model.etek_yakin:
		return
	var sk := get_skeleton()
	if sk == null or model._dcol_bones.is_empty():
		return
	if _diz[0] == -2:
		for i in 2:
			var ad: String = ["Left", "Right"][i]
			_diz[i] = sk.find_bone(ad + "LowerLeg")
			_ayak[i] = sk.find_bone(ad + "Foot")
			_uc[i] = sk.find_bone(ad + "Toes")
			if _ayak[i] >= 0 and _uc[i] >= 0:
				var fr := sk.get_bone_global_rest(_ayak[i])
				var ur := sk.get_bone_global_rest(_uc[i]).origin
				var ileri := Vector3(ur.x - fr.origin.x, 0, ur.z - fr.origin.z).normalized()
				var inv := fr.affine_inverse()
				_taban[i] = [inv * (Vector3(fr.origin.x, 0.045, fr.origin.z) - ileri * 0.045), inv * (Vector3(ur.x, 0.04, ur.z) + ileri * 0.055)]
	var sxf := sk.global_transform
	var sc := sxf.basis.get_scale().x
	var cols := []
	for e in model._dcol_bones:
		if e.size() > 4 and int(e[4]) > 0:
			var alt: bool = e[0] == _diz[0] or e[0] == _diz[1]   # diz ve baldır: çizme / sargı bacaktan kalın
			cols.append([sxf * (sk.get_bone_global_pose(e[0]) * (e[2] as Vector3)), (float(e[1]) + (KALIN if alt else 0.0)) * sc, e[3], e[4]])
	for i in 2:   # ayak: bilek + parmak ucu (geriye kalkan çizme eteği deliyordu); son boru uzatılmaz
		if _ayak[i] >= 0:
			var g := sxf * sk.get_bone_global_pose(_ayak[i])
			cols.append([g.origin, 0.075 * sc, false, i + 1, true])
			for q in _taban[i]:   # topuk -> burun: geriye kalkan ayağın tabanı
				cols.append([g * (q as Vector3), 0.085 * sc, false, i + 1, true])
	for d in model._dangles:
		if is_instance_valid(d) and d.ext_root >= 0:
			d.son_it(sxf * sk.get_bone_global_pose(d.ext_root) * d.ext_rest_inv, cols)
