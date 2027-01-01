extends RefCounted
## El mühürleri (2026-12-25): on iki mühür + klon haçı + yüzleşme mührü. Pozlar Blender'dan (plan/blender/anim/muhur.py -> data/anim/muhur.json):
## her parmak ayrı, iki el birbirine yalnız değer. Kollar burada, kişinin GERÇEK omzuna ve el boyuna göre çözülür: kadın, erkek, çocuk,
## eğilmiş ya da koşan gövdede eller yine tam birleşir. Oyuncu, düşman, klon aynı yoldan geçer.
## Poz kaydı: {"muhur": [önceki, şimdiki, geçiş 0..1]}
static var _d := {}
const PARMAK := ["IndexProximal", "IndexIntermediate", "IndexDistal", "MiddleProximal", "MiddleIntermediate", "MiddleDistal", "RingProximal", "RingIntermediate", "RingDistal",
	"LittleProximal", "LittleIntermediate", "LittleDistal", "ThumbMetacarpal", "ThumbProximal", "ThumbDistal"]
const EBEVEYN := [-1, 0, 1, -1, 3, 4, -1, 6, 7, -1, 9, 10, -1, 12, 13]   # -1: el


static func veri() -> Dictionary:
	if _d.is_empty():
		_d = JSON.parse_string(FileAccess.get_file_as_string("res://data/anim/muhur.json"))
	return _d


static func _q(a: Array) -> Quaternion:
	return Quaternion(a[0], a[1], a[2], a[3]).normalized()


## Bu bedenin kol eklemleri: kemik -> [eklemin kemiğe göre yeri, ebeveyne göre yeri, model uzayında dinlenme yeri].
## Kol kemikleri gövde yüzeyinden 3 cm kayık durur (içe aktarma); mühür GÖRÜNEN ele göre kurulur ki parmak uçları gerçekten değsin
static func _eklem(ov, sk: Skeleton3D) -> Dictionary:
	if ov.mh_sk != sk:
		ov.mh_sk = sk
		ov.mh_c.clear()
	if ov.mh_c.has("eklem"):
		return ov.mh_c["eklem"]
	var y: Dictionary = veri()["yer"]
	var om := absf(sk.get_bone_global_rest(ov._fb(sk, "RightUpperArm")).origin.x)
	var t: Dictionary = y["m"] if absf(om - absf(y["m"]["RightUpperArm"][0])) <= absf(om - absf(y["f"]["RightUpperArm"][0])) else y["f"]
	var o := {}
	for ad in t:
		var bi: int = ov._fb(sk, ad)
		if bi < 0:
			continue
		var yer := Vector3(t[ad][0], t[ad][1], t[ad][2])
		if yer.distance_to(sk.get_bone_global_rest(bi).origin) > 0.06:
			yer = sk.get_bone_global_rest(bi).origin   # tanınmayan iskelet: kemiğin kendi yeri
		o[bi] = [sk.get_bone_global_rest(bi).affine_inverse() * yer, sk.get_bone_global_rest(sk.get_bone_parent(bi)).affine_inverse() * yer, yer]
	ov.mh_c["eklem"] = o
	return o


## Bir mührün bir eli, bu iskelete göre: [bilek yeri, el dönüşü, 15 parmağın yerel dönüşü]. Kişi başına bir kez hesaplanır
static func _el(ov, sk: Skeleton3D, ad: String, yan: String) -> Array:
	var key := ad + yan
	if ov.mh_c.has(key):
		return ov.mh_c[key]
	var m: Dictionary = veri()["m"].get(ad, veri()["m"]["Tora"])
	var r: Array = []
	if m.has(yan):
		var e: Dictionary = m[yan]
		var h := _q(e["q"]["Hand"])
		var dq: Array = []
		var rb: Array = []
		var f: Array = []
		var hr := sk.get_bone_global_rest(ov._fb(sk, yan + "Hand")).basis.get_rotation_quaternion()
		for i in PARMAK.size():
			var bi: int = ov._fb(sk, yan + PARMAK[i])
			var q := _q(e["q"][PARMAK[i]])
			var g := sk.get_bone_global_rest(bi).basis.get_rotation_quaternion() if bi >= 0 else hr
			var p: int = EBEVEYN[i]
			var pg: Quaternion = (h * hr) if p < 0 else (dq[p] * rb[p])
			dq.append(q)
			rb.append(g)
			f.append((pg.inverse() * (q * g)).normalized())
		var tp: Array = []
		for bn in e["T"]:
			var bi: int = ov._fb(sk, yan + bn)
			if bi >= 0:
				tp.append([bi, Vector3(e["T"][bn][0], e["T"][bn][1], e["T"][bn][2])])
		r = [Vector3(e["W"][0], e["W"][1], e["W"][2]), h, f, tp]
	ov.mh_c[key] = r
	return r


static func _cerceve(d: Vector3, r: Vector3) -> Basis:
	d = d.normalized()
	r = (r - d * r.dot(d)).normalized()
	return Basis(d, r, d.cross(r))


## Kemiği model uzayında istenen dönüşe VE ölçeğe getirir. Dar göğüs / ince kol ölçekleri bükük eklemde alt kemiği yamultur
## (el yassılır, parmak kayar): en yakın dönüş kutupsal ayrışımla bulunur, kalan fark kemiğin kendi ölçeğine yazılır
static func _yaz(sk: Skeleton3D, bi: int, want: Basis, olc: Vector3, ek: Array) -> void:
	var p := sk.get_bone_parent(bi)
	var L := want * Basis.from_scale(olc)
	if p >= 0:
		L = sk.get_bone_global_pose(p).basis.inverse() * L
	var q := L
	for i in 6:
		var t := q.inverse().transposed()
		q = Basis((q.x + t.x) * 0.5, (q.y + t.y) * 0.5, (q.z + t.z) * 0.5)
	sk.set_bone_pose_rotation(bi, q.orthonormalized().get_rotation_quaternion())
	var ol := Vector3(q.x.dot(L.x), q.y.dot(L.y), q.z.dot(L.z))
	sk.set_bone_pose_scale(bi, ol)
	sk.set_bone_pose_position(bi, (ek[1] as Vector3) - q.orthonormalized() * (ol * (ek[0] as Vector3)))


## Eklemin o anki görünen yeri (model uzayı)
static func _yer(sk: Skeleton3D, bi: int, ek: Dictionary) -> Vector3:
	return sk.get_bone_global_pose(bi) * (ek[bi][0] as Vector3)


## İnce kollu (genç) bedende el de o oranda küçüktür
static func _boy(kal: float) -> float:
	return (1.0 + 2.0 * kal) / 3.0


## Göğsün önündeki mühür çerçevesi: gövdenin dönüşünü izler ama öne eğilmenin yalnız bir kısmını alır (eller karına inmez)
static func _govde(ov, sk: Skeleton3D) -> Basis:
	var ci: int = ov._fb(sk, "UpperChest")
	if ci < 0:
		ci = ov._fb(sk, "Chest")
	if ci < 0:
		return Basis.IDENTITY
	var kf := sk.get_bone_global_pose(ci).basis.orthonormalized() * sk.get_bone_global_rest(ci).basis.orthonormalized().inverse()
	var on := kf * Vector3.BACK
	var yuk := Vector3.UP.slerp((kf * Vector3.UP).normalized(), 0.3)
	on = Vector3(on.x * 0.7, 0.0, on.z) if on.z > 0.0 and yuk.y > 0.5 else on
	on = (on - yuk * on.dot(yuk)).normalized()
	return Basis(yuk.cross(on), yuk, on)


## Kolu ve eli kurar (ağırlık 1). W: bileğin mühür merkezine göre yeri, hq: el dönüşü, f: parmaklar
static func _kol(ov, sk: Skeleton3D, yan: String, G: Basis, mer: Vector3, W: Vector3, hq: Quaternion, f: Array) -> void:
	var sg := 1.0 if yan == "Left" else -1.0
	var ui: int = ov._fb(sk, yan + "UpperArm")
	var li: int = ov._fb(sk, yan + "LowerArm")
	var hi: int = ov._fb(sk, yan + "Hand")
	var ru := sk.get_bone_global_rest(ui)
	var rl := sk.get_bone_global_rest(li)
	var rh := sk.get_bone_global_rest(hi)
	var ek := _eklem(ov, sk)
	var pu: Vector3 = ek[ui][2]
	var pl: Vector3 = ek[li][2]
	var ph: Vector3 = ek[hi][2]
	var la := pu.distance_to(pl)
	var lb := pl.distance_to(ph)
	for i in PARMAK.size():
		var bi: int = ov._fb(sk, yan + PARMAK[i])
		if bi >= 0:
			sk.set_bone_pose_rotation(bi, f[i])
			sk.set_bone_pose_position(bi, (ek[bi][1] as Vector3) - Basis(f[i] as Quaternion) * (ek[bi][0] as Vector3))
	var T := mer + G * W
	var H := G * Basis(hq)
	var z0 := Vector3(0, -sg, 0)   # dirsek menteşesi dinlenme duruşunda
	var pole0 := G * Vector3(sg * 0.80, -0.55, -0.10)
	var S := sk.get_bone_global_pose(sk.get_bone_parent(ui)) * (ek[ui][1] as Vector3)
	var kal: float = ov.chest_scale * ov.b_chest * ov._limb_base(yan + "UpperArm").x   # kolun bu bedendeki kalınlığı
	var ko := Vector3(kal, 1.0, kal)
	var Th := T
	for tur in 4:   # göğüs / kol ölçekleri (yaş, vücut tipi) kolu eğip kısaltır: bilek gerçekten yerine oturana dek düzelt
		var v := Th - S
		var d := clampf(v.length(), 0.05, (la + lb) * 0.995)
		var n := v.normalized()
		var ca := clampf((la * la + d * d - lb * lb) / (2.0 * la * d), -1.0, 1.0)
		var pole := (pole0 - n * pole0.dot(n)).normalized()
		var E := S + (n * ca + pole * sqrt(1.0 - ca * ca)) * la
		var up := (E - S).normalized()
		var lo := (S + n * d - E).normalized()
		var eks := up.cross(lo).normalized()
		_yaz(sk, ui, _cerceve(up, eks) * _cerceve(pl - pu, z0).inverse() * ru.basis.orthonormalized(), ko, ek[ui])
		var fr := _cerceve(lo, eks) * _cerceve(ph - pl, z0).inverse()
		var nb := fr * Vector3.DOWN   # ön kol, elin dönüşünün bir kısmını taşır: bilek kumaşı burulmaz
		var nh := H * Vector3.DOWN
		nb -= lo * nb.dot(lo)
		nh -= lo * nh.dot(lo)
		if nb.length() > 0.2 and nh.length() > 0.2:
			fr = Basis(lo, nb.signed_angle_to(nh, lo) * 0.6) * fr
		_yaz(sk, li, fr * rl.basis.orthonormalized(), ko, ek[li])
		var hata := T - sk.get_bone_global_pose(li) * (ek[hi][1] as Vector3)
		if hata.length() < 0.002:
			break
		Th += hata
	_yaz(sk, hi, H * rh.basis.orthonormalized(), Vector3.ONE * _boy(kal), ek[hi])   # el yamulmaz, bu bedendeki alışılmış boyunda kalır


static func _al(ov, sk: Skeleton3D, yan: String) -> Array:
	var r: Array = []
	for n in ["UpperArm", "LowerArm", "Hand"] + PARMAK:
		var bi: int = ov._fb(sk, yan + n)
		if bi >= 0:
			r.append([bi, sk.get_bone_pose_rotation(bi), sk.get_bone_pose_scale(bi), sk.get_bone_pose_position(bi)])
	return r


## Bu bedende mührün değme noktaları (parmak uçları, avuç) tasarımdaki yerine gelsin diye bileğin kayması; kişi ve mühür başına bir kez ölçülür
static func _kayma(ov, sk: Skeleton3D, e: Array, yan: String, G: Basis, mer: Vector3, el: float) -> Vector3:
	if e.size() > 4:
		return e[4]
	var o := Vector3.ZERO
	if not (e[3] as Array).is_empty():
		var es := _al(ov, sk, yan)
		for tur in 3:
			_kol(ov, sk, yan, G, mer, (e[0] as Vector3) * el + o, e[1], e[2])
			var h := Vector3.ZERO
			for x in e[3]:
				h += mer + G * ((x[1] as Vector3) * el) - _yer(sk, x[0], _eklem(ov, sk))
			o += G.inverse() * (h / float(e[3].size()))
		for x in es:
			sk.set_bone_pose_rotation(x[0], x[1])
			sk.set_bone_pose_scale(x[0], x[2])
			sk.set_bone_pose_position(x[0], x[3])
	e.append(o)
	return o


static func apply(ov, sk: Skeleton3D, mh: Array, w: float) -> void:
	var a := String(mh[0])
	var b := String(mh[1])
	var k := smoothstep(0.0, 1.0, clampf(float(mh[2]), 0.0, 1.0)) if a != b else 1.0
	var D := veri()
	var ul: int = ov._fb(sk, "LeftUpperArm")
	var ur: int = ov._fb(sk, "RightUpperArm")
	var mi: int = ov._fb(sk, "RightMiddleProximal")
	var hi: int = ov._fb(sk, "RightHand")
	var li: int = ov._fb(sk, "RightLowerArm")
	if ul < 0 or ur < 0 or hi < 0 or li < 0:
		return
	var G := _govde(ov, sk)
	var ek := _eklem(ov, sk)
	var pr: Vector3 = ek[ur][2]
	var kol := pr.distance_to(ek[li][2]) + (ek[li][2] as Vector3).distance_to(ek[hi][2])
	var el := (ek[hi][2] as Vector3).distance_to(ek[mi][2]) / float(D["el"]) if mi >= 0 else 1.0
	el *= _boy(ov.chest_scale * ov.b_chest * ov._limb_base("RightUpperArm").x)
	# iki elin buluştuğu yer: omuzların ortasının önünde, göğüs hizasında
	var mer := (sk.get_bone_global_pose(sk.get_bone_parent(ul)) * (ek[ul][1] as Vector3) + sk.get_bone_global_pose(sk.get_bone_parent(ur)) * (ek[ur][1] as Vector3)) * 0.5 + G * (Vector3(D["mer"][0], D["mer"][1], D["mer"][2]) * (kol / float(D["kol"])))
	for yan in ["Left", "Right"]:
		var ea := _el(ov, sk, a, yan)
		var eb := _el(ov, sk, b, yan)
		if ea.is_empty() and eb.is_empty():
			continue   # tek el mührü: öbür kol serbest
		var wy := w
		if eb.is_empty():
			eb = ea
			wy = w * (1.0 - k)
		elif ea.is_empty():
			ea = eb
			wy = w * k
		var W := (ea[0] as Vector3) * el + _kayma(ov, sk, ea, yan, G, mer, el)
		var hq: Quaternion = ea[1]
		var f: Array = ea[2]
		if k >= 1.0 or k > 0.0 and a != b:
			var Wb := (eb[0] as Vector3) * el + _kayma(ov, sk, eb, yan, G, mer, el)
			# mühür değişirken eller bir an ayrılır: parmaklar birbirinin içinden geçmez
			W = W.lerp(Wb, k) + Vector3((1.0 if yan == "Left" else -1.0) * 0.035 * sin(k * PI) * el, 0, 0)
			hq = hq.slerp(eb[1], k)
			if k >= 1.0:
				f = eb[2]
			else:
				f = []
				for i in PARMAK.size():
					f.append((ea[2][i] as Quaternion).slerp(eb[2][i], k))
		var es := _al(ov, sk, yan) if wy < 1.0 else []
		_kol(ov, sk, yan, G, mer, W, hq, f)
		for x in es:
			sk.set_bone_pose_rotation(x[0], (x[1] as Quaternion).slerp(sk.get_bone_pose_rotation(x[0]), wy))
			sk.set_bone_pose_scale(x[0], (x[2] as Vector3).lerp(sk.get_bone_pose_scale(x[0]), wy))
			sk.set_bone_pose_position(x[0], (x[3] as Vector3).lerp(sk.get_bone_pose_position(x[0]), wy))
