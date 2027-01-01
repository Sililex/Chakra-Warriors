extends RefCounted
## Raiso Gekishin v2 (Raiton rehberi kart 083, palet D): zemin altında koşan şimşek fareleri.
## Oynanış eskisiyle birebir (raiton_g5.raiso_gekishin): meşguliyet 0.8, +0.25 sn yere vuruş; 20 m içindeki düşmanlar sırayla hedef
## (yoksa 10 m'lik altı yön); altı fare, her biri k*0.03 sn gecikmeyle 8 noktalı (±0.8 m sapmalı) yer yolunda 7 x 0.06 sn koşar;
## +0.5 + k*0.03 sn'de hedef noktasında 2.4 m vuruş (0.45, itme 3, kaldırma 5, sersem 0.6); sarsıntı 0.5.
## Görsel: plan/blender/raiton/v2/raiso_gekishin.py → data/fx_raiso_gekishin.bin. Kapalı koyu fare gövdesi + sırt / kuyruk / bıyık
## damarı; yarı gömülü koşar, başı kısa aralıklarla topraktan görünür; geçtiği yerde toprak çatlağı (art izi soluk) kalır;
## her iz yalnız kendi vuruş noktasında biter: orada dik küçük yıldız. Çıkışta çukur izi.

const ID := "raiso_gekishin"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r81_90_ortak.gd")
const GOVDE := ["3B8FD0", "1656A4", "0B2850"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var h := {"c": c}   # sonradan çalışan işlevler silinmiş düğümü doğrudan yakalamaz (tutucu sözlük)
	pj.after(0.25, func(): _vur(pj, v, h))
	Sfx.play("thunder", c.global_position, 1.3)


static func _canli(h: Dictionary) -> Node3D:
	return h["c"] if is_instance_valid(h["c"]) else null


static func _vur(pj, v: Dictionary, h: Dictionary) -> void:
	var c := _canli(h)
	if not pj.live(c):
		return
	var o: Vector3 = pj.gp(c.global_position)
	if not v.is_empty():
		R.isik(o + Vector3.UP * 0.3, 4.0, 8.0, 0.25)
		R.iz(v, "cukur", o, 2.4, 4.0)
		R.kivilcim(o + Vector3.UP * 0.1, 10, Vector3.UP)
	var targets = pj.enemies_near(c, o, 20.0)
	for k in 6:
		var dest: Vector3 = pj.gp(targets[k % targets.size()].global_position) if not targets.is_empty() else pj.gp(o + Vector3(cos(k * TAU / 6.0), 0, sin(k * TAU / 6.0)) * 10.0)
		var pts := []
		for s in 8:
			pts.append(pj.gp(o.lerp(dest, s / 7.0) + Vector3(randf_range(-0.8, 0.8), 0, randf_range(-0.8, 0.8))))
		if not v.is_empty():
			_fare(v, pts, k)
		pj.after(0.5 + k * 0.03, func(): _patla(pj, v, h, dest, k))
	pj.shake(0.5)


static func _patla(pj, v: Dictionary, h: Dictionary, dest: Vector3, k: int) -> void:
	if not v.is_empty():
		_yildiz(v, dest, k)
	var c := _canli(h)
	if pj.live(c):
		pj.hit(c, dest + Vector3.UP, 2.4, pj.inf(c, ID, 0.45, {"knock": 3.0, "launch": 5.0, "kind": "heavy", "element": "raiton", "stun": 0.6}))


## Bir fare: k*0.03 sn bekler, 7 parçayı 0.06'şar sn'de koşar (her kare yol üstünde), yarı gömülü; baş zıplayışla görünür
static func _fare(v: Dictionary, pts: Array, k: int) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = pts[0]
	var uzak := O.kamera_uzak(pts[0])
	var g: MeshInstance3D = null
	if uzak < 35.0:
		g = preload("res://scripts/combat/fx/doton_v2/ortak.gd").mi(v, "fare", O.govde(GOVDE), {}, false)
		kok.add_child(g)
	var d := R.kanal(v, "damar", "D", {"titre": 0.008, "sik": 26.0, "guc": 0.9})
	kok.add_child(d)
	kok.scale = Vector3.ONE * 1.6
	kok.visible = false
	var gec := k * 0.03
	var st := {"cat": 0, "faz": randf() * TAU}
	var sure := gec + 0.42 + 0.12
	O.surec(kok, sure, func(x: float):
		var u := (x - gec) / 0.42
		if u < 0.0:
			return
		kok.visible = true
		var s := clampf(u * 7.0, 0.0, 6.999)
		var i := int(s)
		var a: Vector3 = pts[i]
		var b: Vector3 = pts[i + 1]
		var p := a.lerp(b, s - i)
		# baş kısa aralıklarla topraktan çıkar (yarı gömülü koşu)
		var zip := pow(maxf(0.0, sin((x - gec) * TAU * 4.5 + st["faz"])), 3.0)
		var bat := -0.2 + 0.24 * zip
		if u > 1.0:
			bat = -0.2 - (u - 1.0) * 2.5   # varışta toprağa dalar
		var yon := b - a
		yon.y = 0.0
		if yon.length() > 0.05:
			kok.global_basis = Basis.looking_at(yon.normalized(), Vector3.UP).scaled(Vector3.ONE * 1.6)
			kok.rotate_object_local(Vector3.RIGHT, -0.25 * zip)
		kok.global_position = p + Vector3.UP * bat
		# geçtiği parçada toprak çatlağı (ön ışıltı parlak, art izi soluk)
		while st["cat"] <= i and st["cat"] < 7:
			var j: int = st["cat"]
			_catlak(v, pts[j], pts[j + 1])
			st["cat"] = j + 1
		if u > 1.0:
			d.set_instance_shader_parameter("sonum", clampf((u - 1.0) / 0.25, 0.0, 1.0))
			if g:
				g.set_instance_shader_parameter("sonum", clampf((u - 1.0) / 0.25, 0.0, 1.0)))
	if k % 2 == 0:
		Sfx.play("zap", pts[0], 1.8, 0.35)   # hızlı ince tıkırtı


static func _catlak(v: Dictionary, a: Vector3, b: Vector3) -> void:
	if a.distance_to(b) < 0.05 or not is_nan(WaterWaves.surface_at(a, 1.0)):
		return
	var m := R.kanal(v, "catlak", "D", {"titre": 0.0, "sik": 8.0, "guc": 1.0, "yuru": 0.0})
	O.sahne().add_child(m)
	R.ger(m, a + Vector3.UP * 0.03, b + Vector3.UP * 0.03, 1.0)
	m.scale = Vector3(1.0, 1.0, m.scale.z)
	O.surec(m, 2.5, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("guc", 1.0 if x < 0.25 else 0.45)   # aktif evre → soluk art izi
		m.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 2.1, 0.0, 1.0)))


## Gerçek vuruş noktasında dik, küçük yıldız (0.05 sn'de yükselir, 0.4 sn'de söner)
static func _yildiz(v: Dictionary, at: Vector3, k: int) -> void:
	var y := R.kanal(v, "yildiz", "D", {"titre": 0.05, "sik": 28.0, "yuru": 0.0}, 1.8)
	O.sahne().add_child(y)
	y.global_position = at
	y.rotation.y = k * 1.1
	O.surec(y, 0.45, func(x: float):
		y.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 1.05)
		y.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.37, 0.0, 1.0)))
	if k < 3:
		R.isik(at + Vector3.UP, 4.0, 8.0, 0.2)
	R.toz(at, 6, 0.6, 3.0)
	R.iz(v, "cukur", at, 2.6, 5.0)
	Sfx.play("rai_eda_yer", at, 1.3, 0.5)
