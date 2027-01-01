extends RefCounted
## Dekisui Suihō no Jutsu v2 (Suiton rehberi kart 020): bedenden uzayıp hedef başını kavrayan su kılıfı.
## Oynanış eskisiyle birebir (suiton_g17.dekisui_suiho): menzil 12 (yoksa uyarı), meşguliyet 0.7, "push" 1.4, 0.3 sn sonra kılıf
## 4.2 sn: yavaş + teknik atamaz; 4 sn × 0.1 sn, 4 adımda bir 0.2 ezme hasarı (deler); yapan 15 m'den uzaklaşır / düşer / hedef ölürse
## su dağılır (bayılma yok); sonuna dek tutulursa 2 sn sersemletme (bayılma). Savaş suyu 1 (dağılınca).
## Görsel: plan/blender/suiton/v2/dekisui_suiho_no_jutsu.py → data/fx_dekisui_suiho_no_jutsu.bin. Ön koldan üç ince akış kavis çizip
## başa uzanır (kökten uca büyür); kılıf ağırlıkla aşağı sarkar, içinde küçük kabarcıklar yukarı çıkar; tutuş boyunca el ile kılıf
## arasında ince bağ kalır; mesafe koparsa bağ önce ortadan incelip iki yana çekilir.

const ID := "dekisui_suiho_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _bas_y(x: Node3D) -> float:
	return float(x.height) * 0.9 if "height" in x else 1.6


static func _bas(x: Node3D) -> Vector3:
	return x.global_position + Vector3.UP * _bas_y(x)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 12.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Dekisui Suihō: suyun saracağı hedef yok", Color(0.6, 0.85, 1.0))
		return
	pj.busy(c, 0.7)
	pj._face(c, tt)
	pj.anim(c, "push", 1.4)
	Sfx.play("water", c.global_position, 1.4)
	var cw: WeakRef = weakref(c)
	var tw: WeakRef = weakref(tt)
	var from: Vector3 = pj.hand_pos(c)
	for k in 3:   # ön koldan kopan su: üç ince akış kavis çizerek başa uzanır
		pj.after(k * 0.05, func():
			var x = tw.get_ref()
			if x != null and pj.live(x):
				_kol(v, from, _bas(x), k))
	var h := {"blob": null, "bag": null}
	var wrap = func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		var blob := _kese(v)
		blob.scale = Vector3.ONE * 0.3
		pj.attach(x, blob, 4.2, Vector3.UP * _bas_y(x), 1)
		var gt = blob.create_tween()
		gt.tween_property(blob, "scale", blob.scale / 0.3, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		h["blob"] = blob
		h["bag"] = _bag(v, pj, cw, tw)
		Combat.popup_text(x.global_position + Vector3.UP * 2.6, "Nefes alamıyor!", Color(0.6, 0.85, 1.0))
		pj.st(x, "slow", 4.2)
		pj.st(x, "sealed", 4.2)   # nefessiz teknik atılamaz
		var choke = func(i, _k):
			var c2 = cw.get_ref()
			var x2 = tw.get_ref()
			var b2 = h["blob"]
			if b2 == null or not is_instance_valid(b2) or not b2.visible:
				return
			# su, kullanıcıdan uzaklaşınca ya da kullanıcı düşünce dağılır
			if c2 == null or x2 == null or not pj.live(c2) or not pj.live(x2) or c2.global_position.distance_to(x2.global_position) > 15.0:
				if x2 != null and is_instance_valid(x2):
					_dagit(v, pj, _bas(x2))
				b2.visible = false
				_kopar(h)
				return
			if i % 4 == 3:
				x2.take_hit(pj.inf(c2, ID, 0.2, {"knock": 0.0, "launch": 0.0, "kind": "crush", "element": "suiton", "hitstop": 0.0, "pierce": true}))
				if i % 8 == 7:
					Sfx.play("water", _bas(x2), 0.6, 0.25)   # kısık su altı sesi
		var faint = func():
			var x2 = tw.get_ref()
			var b2 = h["blob"]
			if x2 != null and pj.live(x2) and b2 != null and is_instance_valid(b2) and b2.visible:
				pj.st(x2, "stun", 2.0)   # sonuna dek tutulursa bayılır
				_dagit(v, pj, _bas(x2))
				b2.visible = false
				Combat.popup_text(x2.global_position + Vector3.UP * 2.6, "Bayıldı!", Color(0.6, 0.85, 1.0))
			_kopar(h, true)
		pj.every(4.0, 0.1, choke, faint)
	pj.after(0.3, wrap)


## Uzanan akış: el → baş, kökten uca 0.26 sn'de büyür (k: kavis yönü), sonra kılıfa karışıp çözülür
static func _kol(v: Dictionary, from: Vector3, to: Vector3, k: int) -> void:
	var m := O.mi(v, "kol", O.su("W"), {"akis": 5.0, "dalga": 0.01, "sonum": 1.0})
	O.sahne().add_child(m)
	m.global_position = from
	var ab := to - from
	if ab.length() < 0.1:
		m.queue_free()
		return
	m.look_at(to, Vector3.UP if absf(ab.normalized().y) < 0.98 else Vector3.RIGHT)
	m.scale = Vector3(float(k - 1) * 1.6 + (0.4 if k == 1 else 0.0), 1.0 + 0.6 * k, ab.length())
	O.surec(m, 0.45, func(x: float):
		var u := clampf(x / 0.26, 0.0, 1.0)
		m.set_instance_shader_parameter("sonum", maxf(1.0 - u * u, clampf((x - 0.3) / 0.15, 0.0, 1.0))))


## Kılıf: başı saran sarkan su + içinde yukarı çıkan kabarcıklar (hedefe bağlı düğüm; süreç düğümün kendisinde)
static func _kese(v: Dictionary) -> Node3D:
	var blob := Node3D.new()
	var km := O.mi(v, "kese", O.su("W", 0.7), {"akis": 0.8, "dalga": 0.03, "salinim": 0.02, "kopuk": 0.8})
	blob.add_child(km)
	var kab: Array = []
	for i in 5:
		var b := O.mi(v, "kabarcik", O.su("B"), {"akis": 0.0, "dalga": 0.0, "kopuk": 1.0})
		blob.add_child(b)
		kab.append([b, randf(), Vector2(randf_range(-0.12, 0.12), randf_range(-0.1, 0.1))])
	O.surec(blob, 4.4, func(x: float):
		km.scale = Vector3(1.0 + 0.04 * sin(x * 7.0), 1.0 - 0.04 * sin(x * 7.0), 1.0 + 0.04 * sin(x * 7.0 + 1.0))
		for e in kab:
			var b: MeshInstance3D = e[0]
			var f := fmod(float(e[1]) + x * 0.6, 1.0)
			var o: Vector2 = e[2]
			b.position = Vector3(o.x * (1.0 - f * 0.5), -0.35 + 0.6 * f, o.y)
			b.scale = Vector3.ONE * (0.6 + 0.8 * f))
	return blob


## Tutuş bağı: el ile kılıf arasında her kare gerilen ince su; koparken ortadan incelir
static func _bag(v: Dictionary, pj, cw: WeakRef, tw: WeakRef) -> Node3D:
	var m := O.mi(v, "bag", O.su("W"), {"akis": 4.0, "dalga": 0.0, "sonum": 1.0})
	O.sahne().add_child(m)
	O.surec(m, 4.6, func(x: float):
		if m.has_meta("kop"):
			var kx := float(m.get_meta("kop")) + 1.0 / 60.0
			m.set_meta("kop", kx)
			m.set_instance_shader_parameter("sonum", clampf(kx / 0.35, 0.0, 1.0))
			return
		var cc = cw.get_ref()
		var xx = tw.get_ref()
		if cc == null or xx == null or not is_instance_valid(cc) or not is_instance_valid(xx):
			m.set_meta("kop", 0.0)
			return
		var a: Vector3 = pj.hand_pos(cc)
		var b: Vector3 = _bas(xx) - Vector3.UP * 0.1
		var ab := b - a
		if ab.length() < 0.1:
			return
		m.global_position = a
		m.look_at(b, Vector3.UP if absf(ab.normalized().y) < 0.98 else Vector3.RIGHT)
		m.scale = Vector3(1.0, 1.0, ab.length())
		m.set_instance_shader_parameter("sonum", 1.0 - clampf(x / 0.2, 0.0, 1.0)))
	return m


## Bağı kopar (mesafe / ölüm: ortadan incelip iki yana; tam süre: kısa çözülme)
static func _kopar(h: Dictionary, _tam := false) -> void:
	var bg = h.get("bag")
	if bg != null and is_instance_valid(bg) and not bg.has_meta("kop"):
		bg.set_meta("kop", 0.0)
		Sfx.play("water", bg.global_position, 1.5, 0.3)   # kopan akış


## Kılıf dağılır: kendi damlaları aşağı dökülür, yerde kısa ıslaklık
static func _dagit(v: Dictionary, pj, p: Vector3) -> void:
	var m := O.mi(v, "kese", O.su("W", 0.7), {"akis": 2.0, "dalga": 0.05})
	O.sahne().add_child(m)
	m.global_position = p
	O.surec(m, 0.35, func(x: float):
		var u := clampf(x / 0.35, 0.0, 1.0)
		m.scale = Vector3(1.0 + 0.6 * u, 1.0 - 0.6 * u, 1.0 + 0.6 * u)
		m.global_position = p + Vector3.DOWN * u * 0.5
		m.set_instance_shader_parameter("sonum", u))
	if O.kamera_uzak(p) < 40.0:
		var dm := O.damla(16, 0.3, Vector3.DOWN, 70.0, 1.0, 3.0)
		O.sahne().add_child(dm)
		dm.global_position = p
		dm.get_tree().create_timer(1.0).timeout.connect(dm.queue_free)
	SavasSuyu.bas(pj.gp(p), 1.0)
	Sfx.play("water", p, 1.1)
