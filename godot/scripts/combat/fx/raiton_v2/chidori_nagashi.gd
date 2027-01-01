extends RefCounted
## Chidori Nagashi v2 (Raiton rehberi kart 006): tüm bedenden boşalan yoğun Chidori ağı.
## Oynanış eskisiyle birebir (raiton_g11.chidori_nagashi): meşguliyet 0.7; merkez kalça (+1 m); isabet yarıçapı 4.5 (yoğurmayla √ büyür),
## hasar 1.1, knock 8, heavy; her değene stun 1.6; "chidori" sesi.
## Görsel: plan/blender/raiton/v2/chidori_nagashi.py → data/fx_chidori_nagashi.bin. Boyun, dirsek, diz ve kalçadan bağımsız çatallar
## (her 0.06 sn dizilim değişir, 0.6 sn), değen gövdelere en yakın eklemden ortası bükülü köprü, yerde gerçek sınırı (4.5 m) gösteren ağ,
## felçli hedefin eklemlerinde 1.6 sn küçük kırık yaylar. Standart Nagashi'den (001: tek kalça yıldızı) çoklu beden kaynağıyla ayrılır.

const ID := "chidori_nagashi"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r01_yardim.gd")
const EKLEM := ["Neck", "LeftLowerArm", "RightLowerArm", "LeftLowerLeg", "RightLowerLeg", "Hips"]
const KOPRU_BOY := [1.5, 3.0, 4.5]


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.7)
	var at: Vector3 = c.global_position + Vector3.UP * 1.0
	var v := O.yukle(ID)
	var hits: Array = []
	for e in pj.hit(c, at, 4.5, pj.inf(c, ID, 1.1, {"knock": 8.0, "kind": "heavy", "element": "raiton"})):
		pj.st(e, "stun", 1.6)
		hits.append(e)
	Sfx.play("chidori", at, 1.0)
	if v.is_empty():
		return
	var g: Vector3 = pj.gp(at)
	_beden(v, c, hits)
	_ag(v, c, g, at)
	for e in hits:
		if e is Node3D:
			_felc(v, e, 1.6)


## Eklemlerin dünya konumu (iskelet yoksa boy oranıyla)
static func eklemler(n: Node3D) -> Array:
	var out: Array = []
	if n == null or not is_instance_valid(n) or not n.is_inside_tree():
		return out
	var m = n.get("model")
	var sk: Skeleton3D = m.skel if m != null and is_instance_valid(m) and m.get("skel") else null
	for b in EKLEM:
		var i: int = sk.find_bone(b) if sk else -1
		if i >= 0:
			out.append(sk.global_transform * sk.get_bone_global_pose(i).origin)
		else:
			var h = n.get("height")
			var hh: float = float(h) if h != null else 1.75
			var o: Vector3 = {"Neck": Vector3(0, 0.83, 0), "LeftLowerArm": Vector3(-0.28, 0.6, 0), "RightLowerArm": Vector3(0.28, 0.6, 0),
				"LeftLowerLeg": Vector3(-0.12, 0.28, 0), "RightLowerLeg": Vector3(0.12, 0.28, 0), "Hips": Vector3(0, 0.55, 0)}[b]
			out.append(n.global_transform * (o * hh))
	return out


## Bedenden fışkıran çatallar + değen gövdelere köprüler (kare kare eklemleri izler)
static func _beden(v: Dictionary, c: Node3D, hits: Array) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var uzak := O.kamera_uzak(c.global_position)
	var cik: Array = []
	for i in EKLEM.size():
		if uzak > 40.0 and i > 2:
			break
		var mm := R.kanal(v, "sert_cikis%d" % (i % 3), "E", {"titre": 0.035, "sik": 22.0, "yuru": 0.0})
		kok.add_child(mm)
		cik.append(mm)
	var kop: Array = []
	var hw: Array = []
	for e in hits:
		if e is Node3D:
			hw.append(weakref(e))
			var kk := []
			for j in 3:
				var km := R.kanal(v, "sert_kopru%d" % j, "E", {"titre": 0.05, "sik": 18.0, "yuru": 0.0})
				km.visible = false
				kok.add_child(km)
				kk.append(km)
			kop.append(kk)
	var cw: WeakRef = weakref(c)
	var l := O.isik(kok, 6.0, 10.0)
	O.surec(kok, 0.7, func(x: float):
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc):
			kok.visible = false
			return
		var ek: Array = eklemler(cc)
		if ek.is_empty():
			return
		var mrk: Vector3 = cc.global_position + Vector3.UP * 0.95
		var adim := int(x / 0.06)
		var son := clampf((x - 0.5) / 0.2, 0.0, 1.0)
		for i in cik.size():
			var mm: MeshInstance3D = cik[i]
			var p: Vector3 = ek[i]
			var d: Vector3 = (p - mrk)
			d = d.normalized() if d.length() > 0.05 else Vector3.UP
			# her 0.06 sn başka dizilim ve biraz başka yön (bağımsız çatallar)
			var dd := d.rotated(Vector3.UP, sin(float(adim * 7 + i * 3)) * 0.6).normalized()
			mm.mesh = (v["m"] as Dictionary).get("sert_cikis%d" % ((i + adim) % 3))
			mm.global_transform = Transform3D(R.bakis(dd), p)
			mm.set_instance_shader_parameter("yuru", clampf((x - i * 0.015) / 0.06, 0.0, 2.0))
			mm.set_instance_shader_parameter("sonum", son)
		for k in kop.size():
			var e = hw[k].get_ref()
			var kk: Array = kop[k]
			for km in kk:
				km.visible = false
			if e == null or not is_instance_valid(e) or not e.is_inside_tree() or x > 0.4:
				continue
			var hp: Vector3 = e.global_position + Vector3.UP * 1.0
			var en: Vector3 = ek[0]
			for p in ek:
				if p.distance_to(hp) < en.distance_to(hp):
					en = p
			var L := en.distance_to(hp)
			var j := 0 if L < 2.2 else (1 if L < 3.7 else 2)
			var km: MeshInstance3D = kk[j]
			km.visible = L > 0.2
			if km.visible:
				# köprü ortası yukarı bükülü: düz bakışın yukarı ekseni korunur, boy yalnız seçilen parçanın kendi boyuna yakın ölçeklenir
				km.global_transform = Transform3D(R.bakis(hp - en) * Basis.from_scale(Vector3(1, 1, L / KOPRU_BOY[j])), en)
				km.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 2.0))
				km.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.18, 0.0, 1.0))
		if l:
			l.global_position = mrk
			l.light_energy = 6.0 * (1.0 - clampf(x / 0.6, 0.0, 1.0)))


## Yerde ağ: dokuz ışın + iki kırık çevre (dış çevre = gerçek isabet sınırı); havadaysa yalnız yakın zeminde
static func _ag(v: Dictionary, c: Node3D, g: Vector3, at: Vector3) -> void:
	if at.y - g.y > 3.0:
		return
	var r := sqrt(maxf(1.0, VFX.yog))
	var a := R.kanal(v, "sert_ag", "E", {"titre": 0.02, "sik": 14.0, "yuru": 0.0})
	O.sahne().add_child(a)
	a.global_transform = Transform3D(Basis.looking_at(R.yassi(c.face_dir()), Vector3.UP).scaled(Vector3(r, 1.0, r)), g)
	O.surec(a, 0.8, func(x: float):
		a.set_instance_shader_parameter("yuru", clampf(x / 0.12, 0.0, 2.0))
		a.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.45, 0.0, 1.0)))
	R.iz(v, "ag", g, 9.0 * r, 9.0 * r, 8.0, c.face_dir())


## Felçli hedefin eklemlerinde küçük kırık yaylar (sersemletme süresince); hedef silinince kendiliğinden gider
static func _felc(v: Dictionary, e: Node3D, sn: float) -> void:
	if O.kamera_uzak(e.global_position) > 40.0 or not e.is_inside_tree():
		return
	var kok := Node3D.new()
	e.add_child(kok)
	var yy: Array = []
	for i in 4:
		var mm := R.kanal(v, "sert_eklem", "E", {"titre": 0.015, "sik": 24.0})
		mm.top_level = true
		kok.add_child(mm)
		yy.append(mm)
	var ew: WeakRef = weakref(e)
	O.surec(kok, sn, func(x: float):
		var ee = ew.get_ref()
		if ee == null or not is_instance_valid(ee):
			return
		var ek: Array = eklemler(ee)
		for i in yy.size():
			var mm: MeshInstance3D = yy[i]
			if ek.size() > i + 1:
				mm.global_transform = Transform3D(Basis(Vector3.UP, float(int(x * 12.0) * 2 + i) * 1.3), ek[i + 1])
			mm.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 2.0))
			mm.set_instance_shader_parameter("sonum", clampf((x - sn + 0.3) / 0.3, 0.0, 1.0)))
