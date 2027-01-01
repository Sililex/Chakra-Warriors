extends RefCounted
## 085 Sekken Awa v2 (Suiton rehberi): zemin boyunca yayılan kaygan sabun köpüğü.
## Oynanış eskisiyle birebir (suiton_g11.sekken_awa): meşguliyet 0.5, menzil 20; hedefin (yoksa 8 m önün) zemininde R = 4.5 × yoğurma;
## 0.9 sn sonra 8 sn boyunca 0.3 sn'de bir R içindeki (dikeyde 1 m) düşmanlar 0.6 sn yavaşlar, her 5. adımda rastgele kayar.
## Görsel: plan/blender/suiton/v2/sekken_awa.py → data/fx_sekken_awa.bin. İnce film R sınırına kadar 0.9 sn'de yayılır (görünen kıyı =
## yavaşlama sınırı), üstünde düzensiz köpük adaları ve aralarında temiz parlak koridorlar; ayak geçtikçe köpük iki yana yığılır;
## alan bitince film küçük kabarcıklara ayrılıp söner. Film engebeli zemine oturtulur.

const ID := "sekken_awa"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const AW := preload("res://scripts/combat/fx/suiton_v2/s081_awa.gd")
const FILM := ["7FB9CC", "CDEFF7", "F7FDFF"]
const KOPUK := ["8FC3D4", "DDF4FA", "FFFFFF"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.5)
	var tt = pj.tg(c, t, 20.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 8.0)
	var yon: Vector3 = pj.fwd(c, t)
	var R := 4.5 * VFX.yog
	_alan(pj, v, at, yon, R)
	pj.after(0.9, func():
		pj.every(8.0, 0.3, func(i, _k):
			for e in pj.enemies_near(c, at, R):
				if pj.live(e) and e.has_method("apply_status") and absf(e.global_position.y - at.y) < 1.0:
					e.apply_status("slow", 0.6)
					if i % 2 == 0:
						_yigin(v, e, at)
					if i % 5 == 0:
						e.global_position += Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)), Callable()))
	Sfx.play("water", at, 1.6)


## Film + köpük adaları: 0-0.9 sn yayılır, 0.9-8.9 sn durur (köpük yavaşça kayar), 8.9-9.9 sn kabarcıklara ayrılıp söner
static func _alan(pj, v: Dictionary, at: Vector3, yon: Vector3, R: float) -> void:
	var kok := Node3D.new()
	var film := O.mi(v, "film", O.su(FILM, 0.62), {"dalga": 0.004, "akis": 0.35, "kopuk": 1.0})
	kok.add_child(film)
	var kp := O.mi(v, "kopuk", O.su(KOPUK, 0.5), {"dalga": 0.01, "akis": 0.25, "kopuk": 1.0})
	kok.add_child(kp)
	film.scale = Vector3(0.05, 1.0, 0.05)
	kp.scale = Vector3(0.05, 0.2, 0.05)
	pj.scene_add(kok, at + Vector3.UP * 0.02)
	kok.rotation.y = atan2(-yon.x, -yon.z)
	var uzak := O.kamera_uzak(at)
	var son := [false]
	O.surec(kok, 9.9, func(x: float):
		var b := 1.0 - pow(1.0 - clampf(x / 0.9, 0.0, 1.0), 3.0)
		film.scale = Vector3(R * b, 1.0, R * b)
		var kb := clampf((x - 0.25) / 0.65, 0.0, 1.0)
		kp.scale = Vector3(R * b, 0.2 + 0.8 * kb, R * b)
		kp.rotation.y = x * 0.03   # adalar film üstünde çok yavaş kayar
		var e := clampf((x - 8.9) / 1.0, 0.0, 1.0)
		film.set_instance_shader_parameter("sonum", e)
		kp.set_instance_shader_parameter("sonum", clampf(e * 1.3, 0.0, 1.0))
		if x >= 8.9 and not son[0]:
			son[0] = true
			if uzak < 45.0:
				_dagil(v, at, R))
	Sfx.play("step_water", at, 0.8, 0.5)


## Ayak geçince köpük iki yana yığılır (yürüyüş yönüne dik), 1.2 sn'de söner
static func _yigin(v: Dictionary, e: Node3D, at: Vector3) -> void:
	if O.kamera_uzak(e.global_position) > 30.0:
		return
	var p := e.global_position
	var hz = e.get("velocity")
	var d: Vector3 = hz if hz is Vector3 else Vector3.ZERO
	d.y = 0.0
	if d.length() < 0.3:
		d = Vector3(randf_range(-1, 1), 0, randf_range(-1, 1))
	var y := O.mi(v, "yigin", O.su(KOPUK, 0.5), {"dalga": 0.006})
	O.sahne().add_child(y)
	y.global_position = Vector3(p.x, at.y + 0.02, p.z)
	y.rotation.y = atan2(-d.x, -d.z)
	O.surec(y, 1.2, func(x: float):
		var b := 1.0 - pow(1.0 - clampf(x / 0.2, 0.0, 1.0), 2.0)
		y.scale = Vector3(0.6 + 0.6 * b, 0.4 + 0.6 * b, 1.0)
		y.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.6, 0.0, 1.0)))
	Sfx.play("step_water", p, 1.3, 0.25)


## Alan bitişi: film yüzeyinden küçük kabarcıklar ayrılıp yükselir ve söner
static func _dagil(v: Dictionary, at: Vector3, R: float) -> void:
	for k in 10:
		var a := randf() * TAU
		var r := sqrt(randf()) * R * 0.9
		var p := at + Vector3(cos(a) * r, 0.05, sin(a) * r)
		var m := O.mi(v, "kabarcik", AW.zar(), {"titre": 0.004})
		O.sahne().add_child(m)
		m.global_position = p
		var s0 := randf_range(0.7, 1.6)
		var gec := randf() * 0.5
		var h := randf_range(0.3, 0.9)
		m.scale = Vector3.ONE * 0.01
		O.surec(m, 1.0 + gec, func(x: float):
			var u := clampf((x - gec) / 1.0, 0.0, 1.0)
			m.scale = Vector3.ONE * s0 * minf(1.0, u * 5.0) + Vector3.ONE * 0.01
			m.global_position = p + Vector3.UP * h * u
			m.set_instance_shader_parameter("sonum", clampf((u - 0.75) / 0.2, 0.0, 1.0)))
	Sfx.play("pop", at, 1.4, 0.35)
