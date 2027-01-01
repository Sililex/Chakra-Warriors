extends RefCounted
## Rairyū no Tatsumaki v2 (Raiton rehberi kart 086, palet D): döne döne hortuma açılan yıldırım ejderi.
## Oynanış eskisiyle birebir (raiton_g17.rairyu_no_tatsumaki): meşguliyet 1.0, başlangıç = önde 3 m yer; 3 sn boyunca 1/30 sn aralıkla
## hortum tabanı önde 22 m'ye ilerler, ejder başı taban çevresinde 3 m yarıçaplı, 2-10 m yükseklikte döner (8 tur);
## her 6. adımda tabanın 4 m'si içindekiler çarpılır (0.3, itme 3, kaldırma 6, sersem 0.5).
## Görsel: plan/blender/raiton/v2/rairyu_no_tatsumaki.py → data/fx_rairyu_no_tatsumaki.bin. Baş yerden çıkıp ilk halkaya yatar (ilk 0.25 sn),
## sonra oynanıştaki yolda her kare (60+ FPS) döner; arkasından koyu omur halkaları boyun / gövde olarak izler; altta dar huniden yukarı
## açılan hortum (aşağıdan döner, tepe en son dağılır); temas yönünde baştan hedefe kol; geçtiği yerde sarmal iz. Gökten inmez.

const ID := "rairyu_no_tatsumaki"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r81_90_ortak.gd")
const DO := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const GOVDE := ["3B8FD0", "1656A4", "0B2850"]
const OMUR := 14
const ARA := 0.75


## Oynanıştaki baş yolu (eski formül): k 0..1
static func _bas_yer(pj, start: Vector3, d: Vector3, k: float) -> Vector3:
	var base: Vector3 = pj.gp(start + d * k * 22.0)
	var a: float = k * TAU * 8.0
	return base + Vector3(cos(a) * 3.0, 2.0 + sin(k * PI * 6.0) * 4.0 + 4.0, sin(a) * 3.0)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var d: Vector3 = pj.fwd(c, t)
	var start: Vector3 = pj.gp(c.global_position + d * 3.0)
	var gor := {"bas": null}
	if not v.is_empty():
		gor["bas"] = _ejder(pj, v, start, d)
	R.isik(start + Vector3.UP * 1.5, 6.0, 10.0, 0.3)
	var cw: WeakRef = weakref(c)
	pj.every(3.0, 1.0 / 30.0, func(i, k):
		var cc = cw.get_ref()
		if cc == null:
			return
		var base: Vector3 = pj.gp(start + d * k * 22.0)
		var p := _bas_yer(pj, start, d, k)
		if i % 6 == 0:
			for e in pj.enemies_near(cc, base, 4.0):
				if pj.live(e):
					var q: Vector3 = e.global_position + Vector3.UP
					if not v.is_empty():
						R.kopru(v, "kol", "D", p, q, 0.2, clampf(p.distance_to(q) / 6.0, 0.6, 1.4), 0.1)
						R.kivilcim(q, 5, (q - p).normalized())
					pj.hit(cc, q, e.radius + 0.4, pj.inf(cc, ID, 0.3, {"knock": 3.0, "launch": 6.0, "kind": "heavy", "element": "raiton", "stun": 0.5}))
		if i % 15 == 0 and not v.is_empty():
			R.iz(v, "iz", base, 5.2, 6.0), func():
		pass)
	Sfx.play("thunder", start, 1.0)
	Sfx.play("roar", start, 1.2, 0.6)   # yükselen kükreme
	Sfx.play("wind", start, 0.7, 0.8)


## Ejder + hortum: tek kök düğüm, her kare güncellenir (3 sn + 0.6 sn dağılma)
static func _ejder(pj, v: Dictionary, start: Vector3, d: Vector3) -> Node3D:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = start
	var uzak := O.kamera_uzak(start)
	var gm := O.govde(GOVDE)
	var bas := Node3D.new()
	kok.add_child(bas)
	var bg := DO.mi(v, "bas", gm, {}, uzak < 30.0)
	bas.add_child(bg)
	var bd := R.kanal(v, "bas_damar", "D", {"titre": 0.03, "sik": 24.0})
	bas.add_child(bd)
	var omur := []
	for i in OMUR:
		if uzak > 45.0 and i % 2 == 1:
			continue
		var o := Node3D.new()
		kok.add_child(o)
		var og := DO.mi(v, "omur", gm, {}, uzak < 30.0)
		o.add_child(og)
		var od := R.kanal(v, "omur_damar", "D", {"titre": 0.02, "sik": 20.0, "guc": 0.8})
		o.add_child(od)
		var olc := 1.0 - 0.45 * float(i) / OMUR   # kuyruğa doğru incelir
		o.scale = Vector3.ONE * olc
		o.visible = false
		omur.append([o, og, od, i])
	var hortum := R.kanal(v, "hortum", "D", {"titre": 0.07, "sik": 24.0, "guc": 0.8})
	kok.add_child(hortum)
	var gecmis: Array = []
	var st := {"once": start + Vector3.UP * 0.2}
	O.surec(kok, 3.6, func(x: float):
		var k := clampf(x / 3.0, 0.0, 1.0)
		var base: Vector3 = pj.gp(start + d * k * 22.0)
		var p := _bas_yer(pj, start, d, k)
		if x < 0.25:   # yerden çıkıp ilk halkaya yatar
			var u := x / 0.25
			p = base.lerp(p, u * u * (3.0 - 2.0 * u)) + Vector3.UP * (0.2 * (1.0 - u))
		var hiz: Vector3 = p - st["once"]
		st["once"] = p
		if hiz.length() > 0.01 and bas.is_inside_tree():
			bas.global_transform = Transform3D(Basis.looking_at(hiz.normalized(), Vector3.UP if absf(hiz.normalized().y) < 0.95 else Vector3.RIGHT).scaled(Vector3.ONE * 1.6), p)
		# boyun / gövde: baş yolunun geçmişi boyunca ARA m aralıklı omurlar
		if gecmis.is_empty() or (gecmis[0] as Vector3).distance_to(p) > 0.15:
			gecmis.push_front(p)
			if gecmis.size() > 120:
				gecmis.pop_back()
		var son := clampf((x - 3.0) / 0.6, 0.0, 1.0)
		var j := 0
		var acc := 0.0
		var hedef := ARA
		for e in omur:
			var on: Node3D = e[0]
			var idx: int = e[3]
			hedef = ARA * (idx + 1)
			while j < gecmis.size() - 1 and acc + (gecmis[j] as Vector3).distance_to(gecmis[j + 1]) < hedef:
				acc += (gecmis[j] as Vector3).distance_to(gecmis[j + 1])
				j += 1
			if j >= gecmis.size() - 1:
				on.visible = false
				continue
			var a: Vector3 = gecmis[j]
			var b: Vector3 = gecmis[j + 1]
			var yon := a - b
			if yon.length() < 0.01:
				continue
			on.visible = true
			b = a.lerp(b, clampf((hedef - acc) / yon.length(), 0.0, 1.0))   # tam ara mesafesine: omurlar eşit dizilir
			var olc := (1.0 - 0.45 * float(idx) / OMUR)
			on.global_transform = Transform3D(Basis.looking_at(yon.normalized(), Vector3.UP if absf(yon.normalized().y) < 0.95 else Vector3.RIGHT) * Basis.from_scale(Vector3(olc * 1.55, olc * 1.55, 1.25)), b)   # boyu sabit: omurlar üst üste biner, gövde kopmaz
			(e[1] as MeshInstance3D).set_instance_shader_parameter("sonum", clampf(son * 1.5 - float(idx) / OMUR * 0.5, 0.0, 1.0))
			(e[2] as MeshInstance3D).set_instance_shader_parameter("sonum", clampf(son * 1.5 - float(idx) / OMUR * 0.5, 0.0, 1.0))
		bg.set_instance_shader_parameter("sonum", son)
		bd.set_instance_shader_parameter("sonum", son)
		# hortum: tabanda döner, ilk 0.4 sn dar huniden açılır; dağılırken alt önce, tepe en son
		if hortum.is_inside_tree():
			hortum.global_position = base
			hortum.rotation.y = -x * 9.0
			var ac := clampf(x / 0.4, 0.0, 1.0)
			hortum.scale = Vector3(0.35 + 0.65 * ac, 0.3 + 0.7 * ac, 0.35 + 0.65 * ac)
			hortum.set_instance_shader_parameter("sonum", son))
	return kok
