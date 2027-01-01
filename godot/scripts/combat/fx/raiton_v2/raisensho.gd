extends RefCounted
## Raisenshō v2 (Raiton rehberi kart 082, palet E): avuç darbesinden arkadaki hedeflere geçiş.
## Oynanış eskisiyle birebir (raiton_g2.raisensho): hedef 6 m, atılma (ileri 12 / hedefsiz 3), meşguliyet 0.6, +0.22 sn "cross" vuruşu,
## avuç noktası = gövde + 1.2 yukarı + 1.2 ileri, 2 m vuruş (1.4, itme 12, sersem 1.0); 9 m içindeki diğer düşmanlara zincir
## (0.5, itme 3, sersem 0.6), zincir son vurulandan bir sonrakine atlar.
## Görsel: plan/blender/raiton/v2/raisensho.py → data/fx_raisensho.bin. Avuçta yük (elle gider) → çarpan avuçta basık sıkışmış yıldız;
## arka dallar ve hedef sarması YALNIZ gerçek ilk temasta; zincir her gerçek ikincil vuruşta son noktadan bir sonrakine incelerek atlar.

const ID := "raisensho"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r81_90_ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 6.0)
	pj._jump_at(c, tt, 0.0, 12.0 if tt else 3.0)
	pj.busy(c, 0.6)
	if not v.is_empty():
		_el(pj, c, v, 0.3)
	var h := {"c": c}   # sonradan çalışan işlev silinmiş düğümü doğrudan yakalamaz (tutucu sözlük)
	pj.after(0.22, func(): _vurus(pj, v, h))


static func _vurus(pj, v: Dictionary, h: Dictionary) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if not pj.live(c):
		return
	pj.anim(c, "cross", 1.6)
	var d: Vector3 = c.face_dir()
	var at: Vector3 = c.global_position + Vector3.UP * 1.2 + d * 1.2
	var hits = pj.hit(c, at, 2.0, pj.inf(c, ID, 1.4, {"knock": 12.0, "kind": "heavy", "element": "raiton", "stun": 1.0}))
	if not v.is_empty():
		_avuc(v, at, d, not hits.is_empty())
		for e in hits:
			if is_instance_valid(e) and e is Node3D:
				_sar(v, e, 1.0, 0.9)
	var last := at
	var adim := 0
	for e in pj.enemies_near(c, at, 9.0):   # zincir şimşek
		if pj.live(e) and not hits.has(e):
			var ep: Vector3 = e.global_position + Vector3.UP
			pj.hit(c, ep, e.radius + 0.3, pj.inf(c, ID, 0.5, {"knock": 3.0, "kind": "heavy", "element": "raiton", "stun": 0.6}))
			if not v.is_empty():
				R.kopru(v, "zincir", "E", last, ep, 0.3, maxf(0.5, 1.0 - adim * 0.15), 0.08)
				if is_instance_valid(e):
					_sar(v, e, 0.75, 0.6)
				R.kivilcim(ep, 5, Vector3.UP)
			last = ep
			adim += 1
	Sfx.play("rai_eda_vurus", at)
	if adim > 0:
		Sfx.play("zap", last, 1.4, 0.6)   # takip eden çıtlar


## Avuçta yük: kısa yaylar elle birlikte gider, güç dolar
static func _el(pj, c: Node3D, v: Dictionary, sn: float) -> void:
	var n := R.kanal(v, "el", "E", {"titre": 0.015, "sik": 24.0, "guc": 0.4})
	O.sahne().add_child(n)
	var cw: WeakRef = weakref(c)
	Sfx.play("rai_eda_topla", c.global_position, 1.2, 0.5)
	O.surec(n, sn, func(x: float):
		var cx = cw.get_ref()
		if cx == null or not is_instance_valid(cx) or not cx.is_inside_tree():
			n.visible = false
			return
		n.global_position = pj.live_hand(cx, true)
		n.rotation.y += 0.4
		n.set_instance_shader_parameter("guc", 0.4 + 0.6 * clampf(x / 0.2, 0.0, 1.0))
		n.set_instance_shader_parameter("sonum", clampf((x - sn + 0.06) / 0.06, 0.0, 1.0)))


## Çarpan avuç: basık yıldız sıkışır (0.05 sn) ve söner; gerçek temas varsa arkaya dallar açılır
static func _avuc(v: Dictionary, at: Vector3, d: Vector3, temas: bool) -> void:
	var a := R.kanal(v, "avuc", "E", {"titre": 0.025, "sik": 30.0}, 1.9)
	O.sahne().add_child(a)
	a.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP), at)
	O.surec(a, 0.3, func(x: float):
		var u := clampf(x / 0.05, 0.0, 1.0)
		a.scale = Vector3(1.2 - 0.45 * u, 1.2 - 0.45 * u, 0.5 - 0.3 * u)
		a.set_instance_shader_parameter("sonum", clampf((x - 0.06) / 0.24, 0.0, 1.0)))
	R.isik(at, 4.0, 7.0, 0.18)
	if not temas:
		return
	var b := R.kanal(v, "arka", "E", {"titre": 0.05, "sik": 22.0, "yuru": 0.0})
	O.sahne().add_child(b)
	b.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP), at + d * 0.3)
	O.surec(b, 0.45, func(x: float):
		b.set_instance_shader_parameter("yuru", clampf((x - 0.03) / 0.08, 0.0, 1.0) * 1.05)
		b.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.3, 0.0, 1.0)))
	R.kivilcim(at, 10, d)


## Hedef bedenine sarılan ince yaylar (hedefle gider; hedef silinirse kendisi de gider)
static func _sar(v: Dictionary, e: Node3D, olc: float, sn: float) -> void:
	var s := R.kanal(v, "sar", "E", {"titre": 0.03, "sik": 26.0, "guc": olc})
	var h = e.get("height")
	var boy := (float(h) / 1.8) if h != null else 1.0
	e.add_child(s)
	s.scale = Vector3(boy * olc, boy, boy * olc)
	O.surec(s, sn, func(x: float):
		s.rotation.y += 0.25
		s.set_instance_shader_parameter("sonum", clampf((x - sn * 0.4) / (sn * 0.6), 0.0, 1.0)))
