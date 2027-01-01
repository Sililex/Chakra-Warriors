extends RefCounted
## SARUTOBI: ENMA KONGŌNYOI — Enma kehribar sisten çıkar, gövdesi asaya toplanır, asa çağıranın eline uçar; uzayıp saplanır,
## sonra uzamış hâliyle önü sağdan sola süpürür. Asa oyunun Kongōnyoi modeli (KongoFX). Oyuncu ve yapay zekâ aynı kod.
const K = preload("res://scripts/combat/fx/kuchi_fx.gd")
const FPS := 30.0
const ENM := [Color("603528"), Color("D56F2A"), Color("FFE18B")]


static func enma(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 2.4)
	var n := Asa.new()
	n.pj = pj
	n.c = c
	n.hedef = t.get_instance_id() if t != null and is_instance_valid(t) and t != c else 0
	pj.get_tree().current_scene.add_child(n)


class Asa extends Node:
	const ELDE := 28.0 / FPS      # kareler salınımdan sayılır (klipte +10)
	const SAPLA := 38.0 / FPS
	const SUPUR := 52.0 / FPS
	const SUPUR_SON := 61.0 / FPS
	const BITIR := 74.0 / FPS
	const BOY := 1.25             # asanın uzamamış boyu
	const TUTUS := 0.5            # elin altında kalan sap
	const EN := 13.0
	const YAY := 11.6             # süpürürken uzama
	var pj
	var c: Node3D
	var hedef := 0
	var KF
	var t := 0.0
	var adim := 0
	var d := Vector3.FORWARD
	var maymun: Node3D
	var asa: Node3D
	var uz := 0.0
	var hedef_uz := EN
	var uctu := Vector3.ZERO
	var egik := 0.0
	var gizli: Array = []

	func _ready() -> void:
		process_priority = 50                              # poz katmanından sonra: asa elin son yerinde
		KF = LazyFx.g("KongoFX")
		d = pj.fwd(c, tgt())
		var p: Vector3 = pj.gp(c.global_position + d.cross(Vector3.UP) * 1.5 + d * 0.5)
		K.bulut(pj, "enma/belir", p, c.facing, 0.85, Color(1.0, 0.94, 0.8), Color(0.78, 0.6, 0.4))
		var y: Array = K.yaratik(pj, "monkey_king", 2.4, p, atan2(-d.x, -d.z))
		maymun = y[0]
		(y[1] as AnimationPlayer).play("sk_donusum")        # 24. kare: gövde asaya toplandı
		Sfx.play("poof", p, 0.9)

	func tgt() -> Node3D:
		var e = instance_from_id(hedef) if hedef != 0 else null
		return e if pj.live(e) else null

	func _process(dt: float) -> void:
		if Game.paused:
			return
		if not pj.live(c):
			queue_free()
			return
		t += dt
		if adim == 0 and t >= 8.0 / FPS:                    # dönüşüm: Enma sıçrayıp dönerken kendi sisi altından sarar; ezilip çubuğa dönmez
			adim = 1
			K.bulut(pj, "tsuiga/belir", pj.gp(maymun.global_position), c.facing, 0.8, Color(1.0, 0.93, 0.76), Color(0.80, 0.56, 0.34))
		elif adim == 1 and t >= 17.0 / FPS:
			adim = 7
			hizala()                                       # omuz ve ayak uçları asanın iki başlığına oturur, beden asaya dönüşür
		elif adim == 7 and t >= 24.0 / FPS:
			adim = 2
			maymun.queue_free()
			var m = c.get("model")                           # eldeki silah bu sırada görünmez (iki silah üst üste binmesin)
			for w in (m.weapons if m != null and m.get("weapons") != null else []):
				var wn = w.get("node")
				if wn != null and is_instance_valid(wn) and wn.visible:
					wn.visible = false
					gizli.append(wn)
			Sfx.play("metal", uctu, 0.8)
		elif adim == 2 and t >= SAPLA - 2.0 / FPS:
			adim = 3
			nisan()
		elif adim == 3 and t >= SAPLA + 1.0 / FPS:
			adim = 4
			sapla()
		elif adim == 4 and t >= SUPUR:
			adim = 5
			var g: Vector3 = pj.gp(c.global_position)
			K.topak(pj, "kabarti", 5, pj.gp(g + d.rotated(Vector3.UP, 1.2) * 6.0), d.rotated(Vector3.UP, -PI * 0.5), Vector2(3.0, 6.0), Vector2(1.5, 3.5), 0.7, 0.5)
			Sfx.play("whoosh", c.global_position, 0.6)
			Sfx.play("swing_heavy", c.global_position, 0.6)
			iz()
		elif adim == 5 and t >= (SUPUR + SUPUR_SON) * 0.5:
			adim = 6
			Combat.hit_zone(c, c.global_position, d, 12.9, 85.0, 5.0, pj.inf(c, "sarutobi_enma_kongonyoi", 0.8, {"knock": 14.0, "kind": "heavy"}))
			pj.shake(0.5)
		elif adim == 6 and t >= BITIR:
			queue_free()
			return
		if asa != null:
			tut()

	## Enma dik durur: asanın alt başlığı ayak ucunda, üst başlığı omuz hizasında; kavrama noktası uçuşta kaymaz
	func hizala() -> void:
		var I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
		var yer: Vector3 = pj.gp(maymun.global_position)
		uctu = yer + Vector3.UP * (0.95 + TUTUS)
		asa = KF.node()
		get_tree().current_scene.add_child(asa)
		var y := Node3D.new()                              # bedenin son hâli kehribar kabuk olarak kalır, ortadan uçlara silinir
		get_tree().current_scene.add_child(y)
		y.global_position = yer
		for x in maymun.find_children("*", "MeshInstance3D", true, false):
			var ms: Mesh = x.mesh
			if x.skin != null:
				ms = x.bake_mesh_from_current_skeleton_pose()
			if ms == null:
				continue
			var e = I.mi(ms, null)
			y.add_child(e)
			e.global_transform = x.global_transform
		y.set_meta("boy", 2.4)
		I.kopya_boya(y, ENM, {"govde": 0.75, "kenar": 1.0})
		I.kop_git(y, "sil", 0.0, 1.0, 0.26, 0.05)
		I.sil(y, 0.34)
		maymun.visible = false
		for q in [[0.0, 0.34], [1.9, 0.44]]:               # iki başlıktan geçen kısa kehribar halka: hizayı gösterir
			var o: Vector3 = yer + Vector3.UP * (q[0] + 0.05)
			LazyFx.g("IntonV2").yay(pj, 0.34, 0.07, ENM, func(): return o, Vector3.RIGHT, Vector3.BACK, func(tt: float): return [lerpf(q[1], 0.05, tt), 0.0, TAU, 1.0 - tt * 0.5])

	func nisan() -> void:                                    # son anda yeniden nişan: hedef o sırada yürümüş olabilir
		var e := tgt()
		d = pj.fwd(c, e)
		hedef_uz = EN
		var dev: bool = e != null and ClanJutsu.body_scale(e) > 1.5
		if dev:                                              # dev gövde: uç içine gömülmeden kenarında durur
			var v: Vector3 = e.global_position - c.global_position
			hedef_uz = clampf(Vector2(v.x, v.z).length() - K.kenar(e) - 1.0, 1.0, EN)
		var el: Vector3 = pj.live_hand(c, true)
		var L := hedef_uz + BOY - TUTUS
		egik = 0.0 if dev else clampf((pj.gp(el + d * L).y + 0.15 - el.y) / L, -0.6, 0.6)
		Sfx.play("blade", c.global_position, 0.6)

	func sapla() -> void:
		Combat.hit_zone(c, c.global_position, d, hedef_uz + BOY + 0.8, 8.0, 5.0, pj.inf(c, "sarutobi_enma_kongonyoi", 1.6, {"knock": 18.0, "kind": "heavy", "hitstop": 0.1}))
		var uc: Vector3 = asa.global_transform * Vector3(0, 0, BOY + uz)
		var g: Vector3 = pj.gp(uc + Vector3.UP)
		if absf(uc.y - g.y) < 1.2:
			K.topak(pj, "kabarti", 4, g, -d, Vector2(1.0, 2.5), Vector2(2.0, 4.0), 0.6, 0.9)   # uç toprağa saplanır: zemin renginde topak, küçük ezik
			K.yer_izi(pj, "kabarti", g, Vector2(1.6, 2.2), 5.0, d)
			Sfx.play("earth", g, 0.8)
		pj.shake(0.7)

	## Asanın duruşu: uçarken Enma'nın yerinden ele; elde yukarı eğik; saplarken ileri uzar; süpürürken yatay yay çizer
	func tut() -> void:
		var el: Vector3 = pj.live_hand(c, true)
		var sag := d.cross(Vector3.UP)
		var ucus := smoothstep(24.0 / FPS, ELDE, t)
		var yon := Vector3.UP.slerp((Vector3.UP * 0.9 + sag * 0.25 + d * 0.2).normalized(), maxf(0.001, ucus))
		if t < SAPLA - 2.0 / FPS:
			yon = yon.slerp((d + Vector3.UP * 0.12).normalized(), smoothstep(ELDE, SAPLA - 2.0 / FPS, t))
			uz = lerpf(-0.30, 0.0, ucus)                     # 1.9 m omuz hizası → asanın kendi boyu
		elif t < SUPUR - 8.0 / FPS:
			yon = (d + Vector3.UP * egik).normalized()
			uz = hedef_uz * clampf((t - (SAPLA - 2.0 / FPS)) / (3.0 / FPS), 0.0, 1.0)
		else:
			var a := -85.0 * smoothstep(SUPUR - 8.0 / FPS, SUPUR, t) + 170.0 * smoothstep(SUPUR, SUPUR_SON, t)
			var y := d.rotated(Vector3.UP, deg_to_rad(a))
			var L := YAY + BOY - TUTUS
			# uç zemini izler: yokuşta toprağa gömülmez, inişte havada kalmaz
			var hy: float = pj.gp(el + y * L + Vector3.UP * 2.0).y + 0.25
			egik = lerpf(egik, clampf((hy - el.y) / L, -0.5, 0.5), 0.5)
			yon = (y + Vector3.UP * egik).normalized()
			uz = lerpf(hedef_uz, YAY, smoothstep(SUPUR - 8.0 / FPS, SUPUR, t)) * (1.0 - smoothstep(SUPUR_SON + 3.0 / FPS, SUPUR_SON + 8.0 / FPS, t))
		KF.extend(asa, uz)
		var sol := Vector3.UP.cross(yon)
		sol = sol.normalized() if sol.length() > 0.05 else sag
		asa.global_transform = Transform3D(Basis(sol, yon.cross(sol).normalized(), yon), uctu.lerp(el, ucus) - yon * TUTUS)

	## Süpürüşte asanın ucundan sarkan geniş hava izi: gerçek asanın yolundan
	func iz() -> void:
		var ka := [asa]
		for q in [[0.55, 0.30], [0.80, 0.42], [0.99, 0.62]]:
			var H := []
			var k: float = q[0]
			preload("res://scripts/combat/fx/lib/inton_lib.gd").serit(pj, 0.52, q[1], ENM, func(u: float) -> Array:
				var a = VFX.canli(ka)
				if a != null and a.is_inside_tree() and u < 0.62:
					H.append(a.global_transform * Vector3(0, 0, (BOY + uz) * k))
				if H.size() > 11 or (u >= 0.62 and H.size() > 0):
					H.pop_front()
				return H.duplicate() if H.size() > 2 else [], {"incel": 0.8})

	func _exit_tree() -> void:
		for w in gizli:
			if is_instance_valid(w):
				w.visible = true
		for x in [maymun, asa]:
			if is_instance_valid(x):
				x.queue_free()
