extends RefCounted
## Suiton grup 18: Shabondama, Ameshiko, Mizutoge, Chigiri Kyūshū, Hōmatsu Rappa. Görünen her şey Blender'dan
## (plan/blender/suiton/grup18.py; boya madde.py + shaders/suiton). Mekanik ve sayılar eski SuitonFXA / B / E / F / FlowFX ile aynı
## (kullanıcı 2026-12-22: "yalnız görüntü ve ses, ad ve mekanik aynı").

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


# ================================================================ Shabondama
## Ağızdan 12 salınan aside sabun köpüğü; değdiği yerde patlar (zehir)
static func shabondama(pj, c: Node3D, t: Node3D) -> void:
	const ID := "shabondama_no_ninjutsu"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 22.0)
	for k in 12:
		pj.after(k * 0.06, func():
			if not pj.live(c):
				return
			var sz = randf_range(0.35, 0.7)
			var holder = Node3D.new()
			var bub = KA.kur(ID, "kabarcik", sz * 0.8)
			holder.add_child(bub)
			var from = pj._mouth_pos(c) + Vector3(randf_range(-0.3, 0.3), randf_range(-0.2, 0.3), 0)
			var pr = pj.shot(c, from, (pj.aim_at(c, tt, from) + Vector3(randf_range(-0.25, 0.25), randf_range(-0.05, 0.2), randf_range(-0.25, 0.25))).normalized(), randf_range(8.0, 14.0), holder,
				pj.inf(c, ID, 0.2, {"knock": 3.0, "kind": "light", "element": "suiton", "poison": 2.0}), null, false, 2.4, func(p, _h):
				KA.koy(pj, KA.kur(ID, "pat", sz * 0.5), p, Vector3.FORWARD)
				Sfx.play("water", p, 1.8, 0.4))
			bub.scale = Vector3.ONE * 0.15
			var tw = bub.create_tween()
			tw.tween_property(bub, "scale", Vector3.ONE, 0.22).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
			var ph = randf() * TAU
			var age = {"t": 0.0}
			if pr:
				var bub_kutu := [bub]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
				pr.on_tick = func(_p: Projectile, dt: float) -> void:
					var bub_can = VFX.canli(bub_kutu)
					age["t"] += dt
					if is_instance_valid(bub_can):
						bub_can.position = Vector3(sin(age["t"] * 3.1 + ph) * 0.18, sin(age["t"] * 4.3 + ph * 2.0) * 0.14, 0.0))
	KA.koy(pj, KA.kur(ID, "puf"), pj._mouth_pos(c), c.face_dir())
	Sfx.play("water", c.global_position, 1.6)


# ================================================================ Ameshiko
## Önde göğe 10 m sütun fışkırır; tepesinden dört köpekbalığı hedefe dalar, her çarpışta beş küçük köpekbalığı yağar
static func _kopek(pj, c: Node3D, from: Vector3, dir: Vector3, s: float, speed: float, mul: float, homing: Node3D = null, extra := {}, on_hit := Callable()) -> void:
	const ID := "suiton_ameshiko"
	var info = {"knock": 6.0 * s, "kind": "heavy", "element": "suiton", "bleed": 1.5}
	info.merge(extra, true)
	var pr = pj.shot(c, from, dir, speed, KA.kur(ID, "kopek", s), pj.inf(c, ID, mul, info), homing, false, 3.0, func(p, h):
		KA.koy(pj, KA.kur(ID, "carp", maxf(0.35, s)), p, dir)
		if on_hit.is_valid():
			on_hit.call(p, h))
	if pr:
		pr.radius = maxf(0.45, s * 0.55)


static func ameshiko(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_ameshiko"
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 24.0)
	var d = pj._face(c, tt)
	var side = d.cross(Vector3.UP).normalized()
	pj.anim(c, "hook", 1.2)
	var g0 = pj.gp(c.global_position + d * 1.1)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	pj.after(0.3, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		KA.koy(pj, KA.kur(ID, "sutun"), g0, d)
		SavasSuyu.bas(g0, 3.0)
		Sfx.play("water", g0, 0.8)
		for e in pj.enemies_near(cc, g0, 2.2):   # yükselen su da çarpar
			e.take_hit(pj.inf(cc, ID, 0.35, {"knock": 3.0, "launch": 7.0, "kind": "heavy", "element": "suiton"})))
	pj.after(0.75, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var aimp: Vector3 = pj.gp(cc.global_position + d * 9.0)
		for k in 4:
			var from = g0 + Vector3.UP * 9.5 + side * (k - 1.5) * 1.7 + d * (k % 2) * 1.2
			pj.after(k * 0.14, func():
				var c2 = cw.get_ref()
				if c2 == null or not pj.live(c2):
					return
				var x2 = tw.get_ref() if tw else null
				var okx = x2 != null and pj.live(x2)
				var to: Vector3 = (x2.global_position + Vector3.UP * 0.9) if okx else aimp + Vector3.UP * 0.5
				_kopek(pj, c2, from, (to - from).normalized(), 1.3, 27.0, 0.95, x2 if okx else null, {"knock": 4.0, "launch": -6.0, "hitstop": 0.05}, func(p, _h):
					var c3 = cw.get_ref()
					if c3 == null or not pj.live(c3):
						return
					for j in 5:   # damla boyu köpekbalıkları yağar
						var off = Vector3(randf_range(-2.2, 2.2), 0, randf_range(-2.2, 2.2))
						var f2: Vector3 = p + Vector3.UP * randf_range(4.0, 6.0) + off * 0.6
						pj.after(0.1 + j * 0.06, func():
							var c4 = cw.get_ref()
							if c4 != null and pj.live(c4):
								_kopek(pj, c4, f2, (p + off - f2).normalized(), 0.32, 20.0, 0.14, null, {"knock": 0.0, "bleed": 0.5, "kind": "light"})))
				Sfx.play("water", from, 1.4, 0.5)))


# ================================================================ Mizutoge
## Hedefin altındaki yer ıslanır, sonra ortadan biri ve çevresinden içe eğik altı sivri su dikeni fırlar
static func mizutoge(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_mizutoge_no_jutsu"
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 22.0)
	var d = pj._face(c, tt)
	pj._yama_seal(c)
	var cen: Vector3 = pj.gp(tt.global_position) if tt else pj.gp(c.global_position + d * 9.0)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	KA.koy(pj, KA.kur(ID, "islak"), cen, d)
	Sfx.play("water", cen, 1.2)
	var diken = func(p: Vector3, boy: float, egim: Vector3):
		var n = KA.kur(ID, "diken", 1.0, {"boy": Vector3(1.0, boy / 4.2, 1.0)})
		KA.koy(pj, n, p, d)
		if egim.length() > 0.01:
			n.global_basis = Basis(egim.normalized().cross(Vector3.UP).normalized(), egim.length()) * n.global_basis
	pj.after(0.4, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		var p0: Vector3 = pj.gp(x.global_position) if x != null and pj.live(x) else cen
		diken.call(p0, 4.2, Vector3.ZERO)
		pj.hit(cc, p0 + Vector3.UP * 1.0, 1.3, pj.inf(cc, ID, 1.7, {"knock": 0.0, "launch": 9.0, "kind": "heavy", "element": "suiton", "bleed": 3.0, "hitstop": 0.1, "armor_break": 0.3}))
		Sfx.play("blade", p0, 0.7)
		pj.shake(0.4)
		for k in 6:   # çevresinde sırayla, içe eğik dikenler
			var a = k * TAU / 6.0 + 0.4
			var q: Vector3 = pj.gp(p0 + Vector3(cos(a), 0, sin(a)) * 2.1)
			pj.after(0.1 + k * 0.05, func():
				var c2 = cw.get_ref()
				if c2 == null or not pj.live(c2):
					return
				diken.call(q, 3.0, Vector3(-cos(a), 0, -sin(a)) * 0.35)
				pj.hit(c2, q + Vector3.UP * 0.9, 1.15, pj.inf(c2, ID, 0.6, {"knock": 2.0, "launch": 5.0, "kind": "heavy", "element": "suiton", "bleed": 1.5, "hitstop": 0.03}))))


# ================================================================ Chigiri Kyūshū
## Kan bedeliyle (canın %3'ü) 8 sn yayılan kızıl sis: içindeki yaralı rakiplerden yapana kan ipleri akar, chakraları emilir
static func chigiri_kyushu(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "chigiri_kyushu_no_jutsu"
	pj.busy(c, 0.9)
	pj.anim(c, "slash_a", 1.2)
	KA.koy(pj, KA.kur(ID, "kan"), pj.hand_pos(c, false), Vector3.FORWARD)   # kan bedeli: avucunu kılıca sürer
	if "hp" in c:
		c.hp = maxf(1.0, c.hp - c.max_hp * 0.03)
	Sfx.play("th_steam", c.global_position, 0.7)
	var cen = pj.gp(c.global_position)
	var cw = weakref(c)
	var R := 12.0
	var sis = KA.kur(ID, "sis", 1.0, {"omur": 7.6, "sonme": 0.6})
	KA.koy(pj, sis, cen, Vector3.FORWARD)
	sis.scale = Vector3.ONE * 0.25
	KA.iz(pj, ID, cen, Vector2(R * 2.0, R * 2.0), 9.0)
	var sis_kutu := [sis]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var mist = func(i, k):
		var sis_can = VFX.canli(sis_kutu)
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var rr = R * minf(1.0, 0.25 + k * 4.0)
		if is_instance_valid(sis_can):
			sis_can.scale = Vector3.ONE * (rr / R)
		if i % 10 == 0:   # havaya kaldırılan kılıçtan gökyüzüne kızıl damarlar
			KA.koy(pj, KA.kur(ID, "damar", rr / R), cc.global_position + Vector3.UP * 2.6, Vector3.FORWARD)
		if i % 5 != 4:
			return
		var got := 0
		for e in pj.enemies_near(cc, cen, rr):
			var wounded = false
			if e.has_meta("last_wound"):
				wounded = Time.get_ticks_msec() - int(e.get_meta("last_wound")) < 30000
			elif e is Player:
				wounded = e.hp < e.max_hp * 0.9
			if not wounded:
				continue
			got += 1
			e.take_hit(pj.inf(cc, ID, 0.07, {"knock": 0.0, "launch": 0.0, "kind": "light", "chakra_drain": 7.0, "hitstop": 0.0, "pierce": true}))
			_ip(pj, e, cc)
		if got > 0:
			pj.chakra_gain(cc, 5.0 * got)
	pj.every(8.0, 0.1, mist, Callable())


## Yaralıdan yapana 0.7 sn akan kan ipi (yol boyunca bükülen gövde)
static func _ip(pj, e: Node3D, cc: Node3D) -> void:
	var ip = KA.kur("chigiri_kyushu_no_jutsu", "ip", 1.0, {"yol": true})
	pj.get_tree().current_scene.add_child(ip)
	ip.global_position = Vector3.ZERO
	var from: Vector3 = e.global_position + Vector3.UP * 1.1
	var cw = weakref(cc)
	var son = {"to": cc.global_position + Vector3.UP * 1.2}
	var tw = ip.create_tween()
	var ip_kutu := [ip]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(k: float):
		var ip_can = VFX.canli(ip_kutu)
		var c2 = cw.get_ref()
		if c2 != null:
			son["to"] = c2.global_position + Vector3.UP * 1.2
		var to: Vector3 = son["to"]
		var u1 = clampf(k * 1.5, 0.02, 1.0)
		var u0 = clampf(k * 1.5 - 0.55, 0.0, u1 - 0.02)
		var o := PackedVector3Array()
		for s in 24:
			var u = lerpf(u1, u0, s / 23.0)
			o.append(from.lerp(to, u) + Vector3.UP * sin(u * PI) * 0.8)
		if is_instance_valid(ip_can):
			ip_can.yol_ver(o), 0.0, 1.0, 0.7)
	tw.tween_callback(ip.queue_free)


# ================================================================ Hōmatsu Rappa
## Ağızdan üç köpük topağı püskürür, önde 12 m boyunca köpük kabarır: içindekini iter ve yavaşlatır
static func homatsu_rappa(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_homatsu_rappa"
	pj.busy(c, 0.9)
	var d = pj.fwd(c, t)
	var from = pj._mouth_pos(c)
	var side = d.cross(Vector3.UP).normalized()
	for i in 3:
		pj.after(i * 0.05, func():
			if pj.live(c):
				var pr = pj.shot(c, from, (d - Vector3.UP * 0.25 + side * (i - 1) * 0.15).normalized(), 20.0, KA.kur(ID, "top"), pj.inf(c, ID, 0.15, {"element": "suiton"}), null, false, 0.6, func(p, _h):
					KA.koy(pj, KA.kur(ID, "yigin", 0.8), pj.gp(p), d))
				if pr:
					pr.radius = 0.7)
	for k in 10:
		pj.after(0.1 + k * 0.06, func():
			var q = pj.gp(c.global_position + d * (2.0 + k * 1.2)) + Vector3.UP * 0.4
			KA.koy(pj, KA.kur(ID, "yigin", randf_range(0.7, 1.0)), pj.gp(q), d)
			for b in 2:
				var kb = KA.kur(ID, "kabarcik", randf_range(0.25, 0.5), {"omur": randf_range(0.8, 1.6), "sonme": 0.15})
				KA.koy(pj, kb, q + Vector3(randf_range(-1, 1), randf_range(0, 1.2), randf_range(-1, 1)), d)
				var bt = kb.create_tween()
				bt.tween_property(kb, "global_position", kb.global_position + d * randf_range(0.5, 1.5) + Vector3.UP * randf_range(0.4, 1.0), 1.6)
			for e in pj.hit(c, q, 2.0, pj.inf(c, ID, 0.15, {"knock": 6.0, "kind": "light", "element": "suiton", "dir": d})):
				pj.st(e, "slow", 3.0))
	Sfx.play("water", c.global_position, 0.8)
