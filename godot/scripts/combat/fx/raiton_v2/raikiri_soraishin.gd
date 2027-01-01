extends RefCounted
## Raikiri: Sōraishin v2 (Raiton rehberi kart 025, palet E): yer altından başlayan çift elli hava kombosu. Topraktan çıkışta toprak plakaları
## kalkar; geri sıçrayışta yük iki ele bölünür; havadaki zikzak geçişleri düz sert çizgi olarak kalır ve tek tek silinir; tepeden inen ikinci
## el zeminde kısa bir taç açar. Hedef erken ölür / kaçarsa sonraki temaslar hiç gösterilmez (eski canlılık denetimleri).
## Oynanış eskisiyle birebir (raiton_g18.raikiri_soraishin): hedef 14 m (yoksa mesaj), meşguliyet 2.5; çeneye x0.3 (launch 4, stun 2.4),
## 0.22 geri sıçrama, 0.72 dalış + 0.14 x0.7 (launch 13, stun 2), 1.12 + k*0.17 dört zikzak x0.2, 1.94 çakma x1.0 (launch -24, stun 1).
## Görsel: plan/blender/raiton/v2/raikiri_soraishin.py → data/fx_raikiri_soraishin.bin. Sonraki işler düğümleri yalnız tutucuyla görür.

const ID := "raikiri_soraishin"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const TOPRAK := ["A08060", "6E5640", "3A2D24"]


static func _ok(pj, n) -> bool:
	return n != null and is_instance_valid(n) and pj.live(n)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 14.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Raikiri: Sōraishin: hedef yok", Color(0.8, 0.9, 1.0))
		return
	pj.busy(c, 2.5)
	var h := {"c": c, "tt": tt}
	var d: Vector3 = pj._face(c, tt)
	var side: Vector3 = d.cross(Vector3.UP).normalized()
	# 1) toprağa dalar, hedefin dibinden çıkar: çeneye yumruk
	_toprak(v, pj.gp(c.global_position), 0.7)
	c.global_position = pj.gp(tt.global_position - d * 1.1)
	_toprak(v, pj.gp(c.global_position), 1.0)
	Sfx.play("earth", c.global_position, 1.2)
	pj.anim(c, "hook", 2.0)
	tt.take_hit(pj.inf(c, ID, 0.3, {"knock": 0.0, "launch": 4.0, "kind": "heavy", "hitstop": 0.06, "stun": 2.4, "melee": true}))
	# 2) geri sıçrar: Raikiri iki ele bölünür (iki el farklı fazda)
	pj.after(0.22, func():
		var cc = h["c"]
		if not _ok(pj, cc):
			return
		if cc is CharacterBody3D:
			cc.velocity = -d * 15.0 + Vector3.UP * 4.0
		pj.anim(cc, "seal", 1.6)
		_el(pj, v, cc, "RightHand", 0.0)
		_el(pj, v, cc, "LeftHand", 0.5)
		Sfx.play("chidori", cc.global_position, 1.1))
	# 3) dalış: ilk Raikiri havaya atar
	pj.after(0.72, func():
		var cc = h["c"]
		var x = h["tt"]
		if not _ok(pj, cc) or not _ok(pj, x):
			return
		var dd: Vector3 = pj._face(cc, x)
		var gap: float = cc.global_position.distance_to(x.global_position)
		MsArts._dash_to(cc, Jutsu._ground(cc.global_position + dd * maxf(0.0, gap - 1.4)) + Vector3.UP * 0.05, 0.12)
		pj.anim(cc, "cross", 2.0)
		pj.after(0.14, func():
			var c2 = h["c"]
			var x2 = h["tt"]
			if not _ok(pj, c2) or not _ok(pj, x2):
				return
			var o: Vector3 = x2.global_position + Vector3.UP * 1.1
			x2.take_hit(pj.inf(c2, ID, 0.7, {"knock": 0.0, "launch": 13.0, "kind": "heavy", "element": "raiton", "hitstop": 0.1, "stun": 2.0, "melee": true}))
			_vur(v, o, dd, 1.4)
			Sfx.play("thunder", o, 1.4)))
	# 4) havada zikzak: bir sağdan bir soldan, her geçiş düz sert çizgi (birkaç an kalır, sırayla silinir)
	var prev := {"p": Vector3.ZERO}
	for k in 4:
		pj.after(1.12 + k * 0.17, func():
			var cc = h["c"]
			var x = h["tt"]
			if not _ok(pj, cc) or not _ok(pj, x):
				return
			if "velocity" in x:
				x.velocity = Vector3.UP * 5.0
			var sgn := 1.0 if k % 2 == 0 else -1.0
			var np: Vector3 = x.global_position + side * sgn * 1.3 + Vector3.UP * 0.3
			var from: Vector3 = prev["p"] if k > 0 else cc.global_position + Vector3.UP * 1.1
			cc.global_position = np
			if cc is CharacterBody3D:
				cc.velocity = Vector3.UP * 2.0
			pj._face(cc, x)
			var to: Vector3 = np + Vector3.UP * 1.1
			prev["p"] = to
			if from.distance_to(to) > 0.2:
				_cizgi(v, from, to, 0.4 + 0.17 * (3 - k))   # öncekiler daha önce silinir
			pj.anim(cc, "cross" if k % 2 == 0 else "hook", 2.4)
			x.take_hit(pj.inf(cc, ID, 0.2, {"knock": 0.0, "launch": 3.0, "kind": "light", "element": "raiton", "hitstop": 0.04, "melee": true}))
			_vur(v, x.global_position + Vector3.UP * 1.1, side * sgn, 0.9)
			Sfx.play("chidori", np, 1.6, 0.4))
	# 5) tepeden ikinci Raikiri: yere çakar, zeminde kısa taç
	pj.after(1.12 + 4 * 0.17 + 0.14, func():
		var cc = h["c"]
		var x = h["tt"]
		if not _ok(pj, cc) or not _ok(pj, x):
			return
		cc.global_position = x.global_position + Vector3.UP * 1.7 - d * 0.3
		if cc is CharacterBody3D:
			cc.velocity = Vector3.DOWN * 18.0
		pj.anim(cc, "cross", 1.8)
		var g: Vector3 = pj.gp(x.global_position)
		x.take_hit(pj.inf(cc, ID, 1.0, {"knock": 0.0, "launch": -24.0, "kind": "heavy", "element": "raiton", "hitstop": 0.16, "stun": 1.0, "melee": true, "attacker": cc}))
		_tac(v, g, d)
		pj.shake(0.9)
		Sfx.play("thunder", g, 1.0))


## Topraktan çıkış: plakalar zeminden kalkıp çöker + kısa kuru yaylar
static func _toprak(v: Dictionary, g: Vector3, s: float) -> void:
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_position = g
	k.rotation.y = randf() * TAU
	var tp := O.mi(v, "kaya_toprak", O.govde(TOPRAK))
	var cy := O.mi(v, "sert_cikis", O.simsek("E", 1.4), {"yuru": 0.0, "titre": 0.02, "sik": 22.0})
	k.add_child(tp)
	k.add_child(cy)
	O.surec(k, 0.9, func(x: float):
		var ac := clampf(x / 0.1, 0.0, 1.0)
		var in_ := clampf((x - 0.45) / 0.4, 0.0, 1.0)
		tp.scale = Vector3(s, s * maxf(0.02, ac * (1.0 - in_)), s)
		tp.set_instance_shader_parameter("sonum", in_)
		cy.scale = Vector3.ONE * s
		cy.set_instance_shader_parameter("yuru", clampf(x / 0.12, 0.0, 2.0))
		cy.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.25, 0.0, 1.0)))


## Bölünmüş el yükü (2.1 sn, eski ömür); faz farkı iki elin aynı titremesini önler
static func _el(pj, v: Dictionary, c: Node3D, kemik: String, faz: float) -> void:
	var ba = pj.bone_attach(c, kemik)
	if ba == null:
		return
	pj.free_after(2.2, ba)
	var m := O.mi(v, "sert_el", O.simsek("E", 1.6), {"yuru": 0.0, "titre": 0.01, "sik": 22.0, "evre": faz * 3.0})
	m.position = Vector3(0, 0.1, 0.05)
	ba.add_child(m)
	O.isik(m, 1.6, 4.0)
	O.surec(m, 2.1, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.12, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 1.95) / 0.15, 0.0, 1.0)))


static func _vur(v: Dictionary, o: Vector3, d: Vector3, s: float) -> void:
	var m := O.mi(v, "sert_vur", O.simsek("E", 1.8), {"yuru": 0.0, "titre": 0.02, "sik": 26.0})
	O.sahne().add_child(m)
	m.global_position = o
	if d.length() > 0.01:
		m.global_basis = Basis.looking_at(d.normalized(), Vector3.UP if absf(d.normalized().y) < 0.98 else Vector3.RIGHT)
	m.scale = Vector3.ONE * s
	var l := O.isik(m, 5.0, 9.0)
	O.surec(m, 0.25, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.03, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.05) / 0.18, 0.0, 1.0))
		if l:
			l.light_energy = 5.0 * (1.0 - x / 0.25))


static func _cizgi(v: Dictionary, a: Vector3, b: Vector3, omur: float) -> void:
	var m := O.mi(v, "sert_cizgi", O.simsek("E", 1.7), {"titre": 0.01, "sik": 20.0})
	O.sahne().add_child(m)
	m.global_position = a
	var d := b - a
	m.global_basis = Basis.looking_at(d.normalized(), Vector3.UP if absf(d.normalized().y) < 0.98 else Vector3.RIGHT)
	m.scale = Vector3(1.0, 1.0, d.length())
	O.surec(m, omur, func(x: float):
		m.set_instance_shader_parameter("sonum", clampf((x - omur * 0.5) / (omur * 0.5), 0.0, 1.0)))


static func _tac(v: Dictionary, g: Vector3, d: Vector3) -> void:
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_position = g
	k.rotation.y = randf() * TAU
	var m := O.mi(v, "sert_tac", O.simsek("E", 1.8), {"yuru": 0.0, "titre": 0.02, "sik": 20.0})
	k.add_child(m)
	var l := O.isik(k, 10.0, 14.0)
	if l:
		l.position = Vector3.UP
	O.surec(k, 0.6, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.08, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.4, 0.0, 1.0))
		if l:
			l.light_energy = 10.0 * (1.0 - clampf(x / 0.3, 0.0, 1.0)))
	var kv := O.kivilcim(12, 0.3, Vector3.UP, 70.0, 3.0, 7.0)
	O.sahne().add_child(kv)
	kv.global_position = g + Vector3.UP * 0.2
	kv.get_tree().create_timer(0.6).timeout.connect(kv.queue_free)
	var tx = (v.get("t", {}) as Dictionary).get("yanik")
	if tx != null:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = tx
		dc.size = Vector3(4.8, 2.0, 4.8) * Vector3(VFX.yog, 1.0, VFX.yog)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = g + Vector3.UP * 0.4
		dc.rotation.y = atan2(d.x, d.z)
		var tw := dc.create_tween()
		tw.tween_interval(9.0)
		tw.tween_property(dc, "modulate:a", 0.0, 1.5)
		tw.tween_callback(dc.queue_free)
