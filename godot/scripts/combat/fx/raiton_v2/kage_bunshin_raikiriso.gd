extends RefCounted
## Kage Bunshin: Raikirisō v2 (Raiton rehberi kart 026, palet E): iki eli yüklü hücum klonu. Klon ayrılırken iki avuçta farklı fazlı çekirdek;
## koşarken iki iz omuzların dışından akar (dünyada kalır, kısa sürede söner); klon vurulursa elektrik dumanın içinde kesilir (çekirdekler
## anında söner), ulaşırsa iki el ayrı kıvılcım çıkarır. Gerçek oyuncunun eline yük bağlanmaz (yalnız klona).
## Oynanış eskisiyle birebir (raiton_g13.kage_bunshin_raikiriso): hedef 24 m (yoksa mesaj), meşguliyet 0.6, klon 3.2 sn (yan 1.3 m),
## klon 2.3 m'ye varınca 0.08 / 0.24 sn iki vuruş x1.4 (knock 0 / 9, launch 2, stun 0.8, hitstop 0.1), 0.6 sn sonra klon kaybolur.
## Görsel: plan/blender/raiton/v2/kage_bunshin_raikiriso.py → data/fx_kage_bunshin_raikiriso.bin. Sonraki işler düğümleri zayıf referansla görür.

const ID := "kage_bunshin_raikiriso"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 24.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Kage Bunshin: Raikirisō: klonun saldıracağı hedef yok", Color(0.8, 0.9, 1.0))
		return
	pj.busy(c, 0.6)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "seal", 1.6)
	var at: Vector3 = c.global_position + d.cross(Vector3.UP).normalized() * 1.3
	Sfx.play("poof", at, 0.9)
	var cl = pj.decoy(c, at, 3.2)   # gölge klon (klon sistemi; belirişi ve dağılışı kendi dumanıyla)
	if cl == null:
		return
	cl.tgt = tt
	var E := O.simsek("E", 1.6)
	var el := {}   # klonun iki elindeki çekirdek (zayıf referans)
	var i := 0
	for hand in ["RightHand", "LeftHand"]:
		var ba = pj.bone_attach(cl, hand)
		if ba:
			var m := O.mi(v, "sert_cekirdek", E, {"yuru": 0.0, "titre": 0.012, "sik": 20.0, "evre": i * 1.7})
			m.position = Vector3(0, 0.1, 0.05)
			ba.add_child(m)
			el[hand] = weakref(m)
			O.surec(m, 3.2, func(x: float):
				m.set_instance_shader_parameter("yuru", clampf((x - 0.1 * i) / 0.25, 0.0, 2.0))   # iki el farklı fazda dolar
				m.set_instance_shader_parameter("guc", 0.85 + 0.15 * sin(x * 21.0 + i * 2.0))
				m.set_instance_shader_parameter("sonum", clampf((x - 3.05) / 0.15, 0.0, 1.0)))
		i += 1
	Sfx.play("chidori", at, 1.0)
	var cw: WeakRef = weakref(c)
	var tw: WeakRef = weakref(tt)
	var lw: WeakRef = weakref(cl)
	var s := {"done": false, "p0": pj.gp(at), "iz": {}, "kesildi": false}
	var run = func(_i, _k):
		var k2 = lw.get_ref()
		if (k2 == null or (is_instance_valid(k2) and k2.is_dead())) and not s["kesildi"]:
			s["kesildi"] = true   # klon vuruldu: elektrik dumanın içinde kesilir
			for hn in el:
				var mm = (el[hn] as WeakRef).get_ref()
				if mm != null:
					(mm as Node).queue_free()
		if s["done"]:
			return
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or k2 == null or not pj.live(cc) or not pj.live(x) or k2.is_dead():
			return
		var g: Vector3 = pj.gp(k2.global_position)
		if g.distance_to(s["p0"]) > 1.0:   # Raikiri yeri dağlar: klonun izinde oluk
			_iz(v, (g + s["p0"]) * 0.5, Vector3(0.6, 2.0, g.distance_to(s["p0"])), _yassi(g - s["p0"]))
			s["p0"] = g
		_omuz_izi(v, k2, el, s["iz"])
		if k2.global_position.distance_to(x.global_position) > 2.3:
			return
		s["done"] = true
		k2.cd = 9.0   # klon kendi yumruğunu atmaz: iki Raikiri'yi indirir
		if k2.get("model"):
			k2.model.play("cross", 0.05, 2.0, true)
		for j in 2:
			pj.after(0.08 + j * 0.16, func():
				var c3 = cw.get_ref()
				var x3 = tw.get_ref()
				if c3 == null or x3 == null or not pj.live(c3) or not pj.live(x3):
					return
				var o: Vector3 = x3.global_position + Vector3.UP * 1.1
				x3.take_hit(pj.inf(c3, ID, 1.4, {"knock": 9.0 if j == 1 else 0.0, "launch": 2.0, "kind": "heavy", "element": "raiton", "hitstop": 0.1, "stun": 0.8}))
				var hn: String = "RightHand" if j == 0 else "LeftHand"
				var src: Vector3 = o
				var mm = (el[hn] as WeakRef).get_ref() if el.has(hn) else null
				if mm != null:
					src = (mm as Node3D).global_position
				_kivilcim(v, o, _yassi(o - src) if o.distance_to(src) > 0.2 else _yassi(o - c3.global_position), j)
				Sfx.play("thunder", o, 1.4)
				if j == 1:
					pj.shake(0.5))
		pj.after(0.6, func():
			var k4 = lw.get_ref()
			if k4 != null and is_instance_valid(k4) and not k4.is_dead():
				k4.vanish())
	pj.every(3.0, 1.0 / 30.0, run, Callable())


static func _yassi(d: Vector3) -> Vector3:
	var f := Vector3(d.x, 0.0, d.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


## Omuz dışından akan iki iz: her elin önceki konumundan şimdikine birim iz parçası (dünyada kalır, 0.25 sn'de söner)
static func _omuz_izi(v: Dictionary, k2: Node3D, el: Dictionary, son: Dictionary) -> void:
	if O.kamera_uzak(k2.global_position) > 40.0:
		return
	var yan: Vector3 = k2.global_basis.x.normalized()
	for hn in el:
		var mm = (el[hn] as WeakRef).get_ref()
		if mm == null:
			continue
		var p: Vector3 = (mm as Node3D).global_position + yan * (0.18 if hn == "RightHand" else -0.18)
		if son.has(hn):
			var a: Vector3 = son[hn]
			var L := a.distance_to(p)
			if L > 0.15 and L < 4.0:
				var m := O.mi(v, "sert_iz", O.simsek("E", 1.5), {"titre": 0.015, "sik": 22.0})
				O.sahne().add_child(m)
				m.global_position = a
				var d := (p - a).normalized()
				m.global_basis = Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.98 else Vector3.RIGHT)
				m.scale = Vector3(1.0, 1.0, L)
				O.surec(m, 0.25, func(x: float):
					m.set_instance_shader_parameter("sonum", x / 0.25))
		son[hn] = p


static func _kivilcim(v: Dictionary, o: Vector3, d: Vector3, j: int) -> void:
	var m := O.mi(v, "sert_kivilcim", O.simsek("E", 1.8), {"yuru": 0.0, "titre": 0.02, "sik": 24.0})
	O.sahne().add_child(m)
	m.global_position = o
	m.global_basis = Basis.looking_at(d, Vector3.UP)
	m.rotate_object_local(Vector3.FORWARD, 0.6 if j == 0 else -0.6)   # iki el ayrı açıyla
	var l := O.isik(m, 5.0, 9.0)
	O.surec(m, 0.3, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.04, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.06) / 0.22, 0.0, 1.0))
		if l:
			l.light_energy = 5.0 * (1.0 - x / 0.3))


static func _iz(v: Dictionary, at: Vector3, boy: Vector3, d: Vector3) -> void:
	var tx = (v.get("t", {}) as Dictionary).get("oluk")
	if tx == null:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.size = boy
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.4
	dc.rotation.y = atan2(d.x, d.z)
	var tw := dc.create_tween()
	tw.tween_interval(6.0)
	tw.tween_property(dc, "modulate:a", 0.0, 1.5)
	tw.tween_callback(dc.queue_free)
