extends SkeletonModifier3D
## Çağrı ve kuyruklu canavarlarda ayakların zemine basması (2027-01-01 kullanıcı: engebede havada duruyorlar). Animasyondan SONRA çalışır:
## her ayak kendi altındaki araziye iner / çıkar, kalça alçak ayağa yetişecek kadar alçalır. Dört ayaklıda ön ayaklar da.
## Bacağı olmayan gövde (yılan, sümüklü böcek) zeminin eğimine yatar.

const UZAK := 260.0          # bundan uzakta hesaplanmaz
const GOVDE_EGIM := 0.42     # bacaksız gövdenin en çok yatması (rad)
var bacak: Array = []        # [{ust, diz, ayak, h: dinlenmede bilek yüksekliği, boy, dy}]
var kalca := -1
var kok := -1
var yari := 1.0              # bacaksız gövdenin yarı boyu (iskelet birimi)
var egim := Vector3.UP
var inis := 0.0
var hazir := false
var dort := false            # dört ayağı yerde: gövde de yokuşa yatar, bacak yalnız kalan farkı kapatır


static func tak(sk: Skeleton3D) -> void:
	if sk.has_node("AyakZemin"):
		return
	var m: SkeletonModifier3D = load("res://scripts/actors/ayak_zemin.gd").new()
	m.name = "AyakZemin"
	sk.add_child(m)


func _kur(sk: Skeleton3D) -> void:
	hazir = true
	kalca = sk.find_bone("hips")
	kok = sk.find_bone("root")
	var ust_y := 0.01
	var lo := Vector3.INF
	var hi := -Vector3.INF
	for i in sk.get_bone_count():
		var o := sk.get_bone_global_rest(i).origin
		ust_y = maxf(ust_y, o.y)
		lo = lo.min(o)
		hi = hi.max(o)
	yari = maxf(hi.x - lo.x, hi.z - lo.z) * 0.35
	for sd in ["L", "R"]:
		for ad in [["thigh.", "shin.", "foot."], ["upper_arm.", "forearm.", "hand."], ["", "", "ayak_f."], ["", "", "ayak_b."]]:
			var a := sk.find_bone(ad[2] + sd)
			if a < 0:
				continue
			var d := sk.find_bone(ad[1] + sd) if ad[1] != "" else sk.get_bone_parent(a)
			var u := sk.find_bone(ad[0] + sd) if ad[0] != "" else (sk.get_bone_parent(d) if d >= 0 else -1)
			if u < 0 or d < 0:
				continue
			var pa := sk.get_bone_global_rest(a).origin
			if ad[2] == "hand." and pa.y > ust_y * 0.16:
				continue   # el yere basmıyor (iki ayaklı)
			var pd := sk.get_bone_global_rest(d).origin
			var boy := sk.get_bone_global_rest(u).origin.distance_to(pd) + pd.distance_to(pa)
			dort = dort or ad[2] in ["hand.", "ayak_f."]
			bacak.append({"ust": u, "diz": d, "ayak": a, "h": pa.y, "boy": boy, "dy": 0.0})


func _process_modification_with_delta(dt: float) -> void:
	var sk := get_skeleton()
	if sk == null or not sk.is_inside_tree():
		return
	if not hazir:
		_kur(sk)
	var gt := sk.global_transform
	var olc := gt.basis.get_scale().y
	var cam := get_viewport().get_camera_3d()
	if olc < 0.0001 or (cam != null and cam.global_position.distance_squared_to(gt.origin) > UZAK * UZAK):
		return
	var tam := 0.0
	for b in bacak:
		tam = maxf(tam, float(b["boy"]) * olc)
	var taban := gt.origin.y
	# yerde mi: zıplarken, uçarken, toprağın altındayken karışmaz
	var yerde := absf(taban - Game.ground_height(gt.origin.x, gt.origin.z)) < maxf(0.35, (tam if tam > 0.0 else yari * olc) * 0.22)
	var hiz := 1.0 - exp(-dt * 9.0)
	if bacak.is_empty():
		_yatir(sk, gt, olc, yerde, hiz)
		return
	var hedef := 0.0
	for b in bacak:
		var P: Vector3 = gt * sk.get_bone_global_pose(b["ayak"]).origin
		var kalkik: float = maxf(0.0, P.y - taban - float(b["h"]) * olc)
		var sinir: float = float(b["boy"]) * olc * 0.5
		var w: float = 1.0 - smoothstep(0.10, 0.45, kalkik / (float(b["boy"]) * olc))   # havadaki ayak animasyondaki gibi kalır
		var ist: float = clampf(Game.ground_height(P.x, P.z) - taban, -sinir, sinir) * w if yerde else 0.0
		b["dy"] = lerpf(float(b["dy"]), ist, hiz)
		hedef = minf(hedef, float(b["dy"]))
	inis = hedef
	var kipir := inis < -0.01
	for b in bacak:
		kipir = kipir or absf(float(b["dy"])) > 0.01
	if not kipir:
		return
	var inv := gt.affine_inverse()
	var poz := []
	for b in bacak:
		poz.append(sk.get_bone_global_pose(b["ayak"]))
	var pay := 0.8 if dort else 0.25
	var n := _normal(gt, tam * 0.9) if yerde else Vector3.UP
	egim = egim.lerp(Vector3.UP.slerp(n, pay).normalized(), hiz).normalized()
	if kok >= 0 and egim.y < 0.9998:
		var kg := sk.get_bone_global_pose(kok)
		var q := Basis(Quaternion(Vector3.UP, (gt.basis.orthonormalized().inverse() * egim).normalized()))
		sk.set_bone_global_pose(kok, Transform3D(q * kg.basis, q * kg.origin))
	# yatıştan sonra hedefinin en çok üstünde kalan ayağa göre kalça iner
	inis = 0.0
	for i in bacak.size():
		var su: float = (gt * sk.get_bone_global_pose(bacak[i]["ayak"]).origin).y
		inis = minf(inis, (gt * (poz[i] as Transform3D).origin).y + float(bacak[i]["dy"]) - su)
	if kalca >= 0 and inis < -0.01:
		var hp := sk.get_bone_global_pose(kalca)
		hp.origin += inv.basis * Vector3(0, inis, 0)
		sk.set_bone_global_pose(kalca, hp)
	for i in bacak.size():
		var b: Dictionary = bacak[i]
		var eski: Transform3D = poz[i]
		var eb := Basis(Quaternion(Vector3.UP, (gt.basis.orthonormalized().inverse() * n).normalized())) * eski.basis   # taban da yokuşa yatar
		_bacak(sk, b, eski.origin + inv.basis * Vector3(0, float(b["dy"]), 0), eb)


func _bacak(sk: Skeleton3D, b: Dictionary, hdf: Vector3, ayak_b: Basis) -> void:
	var S := sk.get_bone_global_pose(b["ust"]).origin
	var D := sk.get_bone_global_pose(b["diz"]).origin
	var A := sk.get_bone_global_pose(b["ayak"]).origin
	var a := S.distance_to(D)
	var c := D.distance_to(A)
	var v := hdf - S
	var l := clampf(v.length(), absf(a - c) + 0.001 * (a + c), (a + c) * 0.999)
	if a < 0.00001 or c < 0.00001 or v.length() < 0.00001:
		return
	var n := v.normalized()
	var eskin := (A - S).normalized()
	var bk := (D - S) - eskin * (D - S).dot(eskin)   # dizin animasyondaki kırılma yönü korunur
	if bk.length() < 0.01 * a:
		bk = Vector3(0, 0, 1)
	var yan := bk - n * bk.dot(n)
	if yan.length() < 0.00001:
		return
	yan = yan.normalized()
	var ca := clampf((a * a + l * l - c * c) / (2.0 * a * l), -1.0, 1.0)
	var D2 := S + (n * ca + yan * sqrt(1.0 - ca * ca)) * a
	_cevir(sk, b["ust"], D - S, D2 - S)
	D = sk.get_bone_global_pose(b["diz"]).origin
	A = sk.get_bone_global_pose(b["ayak"]).origin
	_cevir(sk, b["diz"], A - D, S + n * l - D)
	var g := sk.get_bone_global_pose(b["ayak"])
	sk.set_bone_global_pose(b["ayak"], Transform3D(ayak_b, g.origin))


func _cevir(sk: Skeleton3D, i: int, x: Vector3, y: Vector3) -> void:
	if x.length() < 0.00001 or y.length() < 0.00001:
		return
	var g := sk.get_bone_global_pose(i)
	g.basis = Basis(Quaternion(x.normalized(), y.normalized())) * g.basis
	sk.set_bone_global_pose(i, g)


## Yılan / sümüklü böcek: gövde zeminin eğimine yatar
func _yatir(sk: Skeleton3D, gt: Transform3D, olc: float, yerde: bool, hiz: float) -> void:
	if kok < 0:
		return
	var n := _normal(gt, yari * olc) if yerde else Vector3.UP
	egim = egim.lerp(n, hiz).normalized()
	if egim.y > 0.9995:
		return
	var y := (gt.basis.orthonormalized().inverse() * egim).normalized()
	var g := sk.get_bone_global_pose(kok)
	var q := Basis(Quaternion(Vector3.UP, y))
	sk.set_bone_global_pose(kok, Transform3D(q * g.basis, q * g.origin))


func _normal(gt: Transform3D, r: float) -> Vector3:
	var o := gt.origin
	var n := Vector3(Game.ground_height(o.x - r, o.z) - Game.ground_height(o.x + r, o.z), 2.0 * r,
		Game.ground_height(o.x, o.z - r) - Game.ground_height(o.x, o.z + r)).normalized()
	var ac := Vector3.UP.angle_to(n)
	return n if ac <= GOVDE_EGIM else Vector3.UP.slerp(n, GOVDE_EGIM / ac)
