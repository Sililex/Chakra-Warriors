extends RefCounted
## Suiton grup 21: Bakusui Shōha (Hoshigaki), Terumi Suiryū, Suikyū, Suiren, Gekiryūdan. Görünen her şey Blender'dan
## (plan/blender/suiton/grup21.py; boya madde.py + shaders/suiton). Mekanik ve sayılar eski SuitonFXC / D / F ile aynı
## (kullanıcı 2026-12-22: "yalnız görüntü ve ses, ad ve mekanik aynı").

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


# ================================================================ Bakusui Shōha
## Ağızdan dökülen su 20 m'lik sığ denize döner (5 sn): içindeki rakipler yavaşlar ve azar azar hasar alır, yapan suda hızlanır
static func bakusui_shoha(pj, c: Node3D, t: Node3D) -> void:
	const ID := "hoshigaki_bakusui_shoha"
	pj.busy(c, 1.4)
	var at = c.global_position
	pj.after(0.4, func():
		var g0 = pj.gp(at)
		var mouth = pj._mouth_pos(c) if pj.live(c) else at + Vector3.UP * 1.55
		var fd = c.face_dir() if is_instance_valid(c) else Vector3.FORWARD
		fd.y = 0.0
		fd = fd.normalized() if fd.length() > 0.01 else Vector3.FORWARD
		KA.koy(pj, KA.kur(ID, "dokul", 1.0, {"omur": 1.2, "sonme": 0.3, "boy": Vector3(1, (mouth.y - g0.y) / 1.45, 1)}), mouth, fd)
		KA.koy(pj, KA.kur(ID, "yuvar"), g0, fd)
		KA.koy(pj, KA.kur(ID, "deniz", 1.0, {"omur": 4.0, "sonme": 0.6, "dogus": 0.6}), g0, fd)
		SavasSuyu.bas(g0, 10.0)
		for k in 12:
			var a = k * TAU / 12.0
			pj.after(0.2 + k * 0.04, func():
				KA.koy(pj, KA.kur(ID, "tac", randf_range(0.85, 1.15)), pj.gp(at + Vector3(cos(a), 0, sin(a)) * 10.0), fd))
		pj.every(5.0, 0.5, func(_i, _k):
			for e in pj.enemies_near(c, at, 20.0):
				if not is_instance_valid(e) or e.is_dead():
					continue
				pj.st(e, "slow", 0.6)
				e.take_hit(pj.inf(c, ID, 0.3, {"knock": 0.0, "kind": "light", "element": "suiton"})), Callable())
		if c is Player:
			Buffs.add("bakusui", 5.0, {"speed": 1.4, "_name": "Patlayan Su Dalgası", "_desc": "suda hızlanırsın"})
		pj.shake(0.8))
	Sfx.play("water", at, 0.5)


# ================================================================ Terumi Suiryū
## Ağız önünde toplanan sudan boynuzlu su ejderi çıkar, gövdesi kıvrılarak izler; hedefe dalar (güdümlü), çarpınca taç ve sel
static func suiryu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "terumi_suiton_suiryu"
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 30.0)
	KA.koy(pj, KA.kur(ID, "topla"), pj._mouth_pos(c) + c.face_dir() * 0.6, c.face_dir())
	pj.after(0.5, func():
		if not pj.live(c):
			return
		var from = c.global_position + Vector3.UP * 2.0
		var head = KA.kur(ID, "bas", 1.35)
		var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 22.0, head, pj.inf(c, ID, 1.4, {"knock": 14.0, "kind": "heavy", "element": "suiton", "burn": 0.0}), tt, false, 1.8, func(p, _h):
			var g: Vector3 = pj.gp(p)
			KA.koy(pj, KA.kur(ID, "carp"), g if p.y - g.y < 4.0 else p - Vector3.UP * 1.5, Vector3.FORWARD)
			if p.y - g.y < 4.0:
				KA.iz(pj, ID, g, Vector2(7.0, 7.0), 12.0)
				SavasSuyu.bas(g, 4.0)
			Sfx.play("water", p, 0.7))
		if pr:
			KA.iz_govde(pj, ID, "govde", head, 1.35, 12.0, 1.0, 0.3))
	Sfx.play("water", c.global_position, 0.7)


# ================================================================ Suikyū
## Elde toplanan su topu atılır, rakibin başını kask gibi sarar: 3 sn yavaşlar, saniyede bir boğulma hasarı; sonra su dağılır
static func suikyu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_suikyu"
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 20.0)
	var hand = pj.hand_pos(c, true)
	if tt:
		var top = KA.kur(ID, "top")
		KA.koy(pj, top, hand, Vector3.FORWARD)
		var to: Vector3 = tt.global_position + Vector3.UP * (tt.height * 0.9 if "height" in tt else 1.6)
		var mid = hand.lerp(to, 0.5) + Vector3.UP * 1.0
		var bt = top.create_tween()
		var top_kutu := [top]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		bt.tween_method(func(u: float):
			var top_can = VFX.canli(top_kutu)
			if is_instance_valid(top_can):
				top_can.global_position = hand.lerp(mid, u).lerp(mid.lerp(to, u), u), 0.0, 1.0, 0.25)
		bt.tween_callback(top.queue_free)
	pj.after(0.25, func():
		if not pj.live(c) or tt == null or not is_instance_valid(tt):
			return
		var orb := Node3D.new()
		orb.add_child(KA.kur(ID, "kask"))
		tt.add_child(orb)
		orb.position = Vector3.UP * (tt.height * 0.9 if "height" in tt else 1.6)
		if tt.has_method("apply_status"):
			tt.apply_status("slow", 3.0)
		Sfx.play("water", orb.global_position, 1.1)
		var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var orb_kutu := [orb]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(3.0, 1.0, func(_i, _k):
			var orb_can = VFX.canli(orb_kutu)
			var tt_can = VFX.canli(tt_kutu)
			if pj.live(tt_can):
				pj.hit(c, tt_can.global_position + Vector3.UP, tt_can.radius + 0.3, pj.inf(c, ID, 0.4, {"knock": 0.0, "kind": "light", "element": "suiton"}))
				if is_instance_valid(orb_can):
					var nf = KA.kur(ID, "nefes")
					orb_can.add_child(nf), func():
			var orb_can = VFX.canli(orb_kutu)
			if is_instance_valid(orb_can):
				var p: Vector3 = orb_can.global_position
				orb_can.queue_free()
				KA.koy(pj, KA.kur(ID, "patla"), p, Vector3.FORWARD)
				SavasSuyu.bas(pj.gp(p), 1.0)))
	Sfx.play("water", c.global_position, 1.2)


# ================================================================ Suiren
## Avuçtan su kılıcı uzar (10 sn, yakın dövüş +%18); süre dolunca suya döner
static func suiren(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "suiton_suiren"
	pj.busy(c, 0.6)
	var hp = pj.hand_pos(c, true)
	KA.koy(pj, KA.kur(ID, "cik"), hp, c.face_dir())
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		var root = Node3D.new()
		ba.add_child(root)
		var blade = KA.kur(ID, "kilic")
		# Blender +Z (kılıç boyu) glTF ile zaten Godot +Y = kemik boyu
		root.add_child(blade)
		root.scale = Vector3(1.0, 0.02, 1.0)
		root.create_tween().tween_property(root, "scale", Vector3.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		pj.after(9.6, func():
			if is_instance_valid(root):
				KA.koy(pj, KA.kur(ID, "dagil"), root.global_position, c.face_dir() if is_instance_valid(c) else Vector3.FORWARD)
				root.visible = false)
		pj.free_after(10.0, ba)
	if c is Player:
		Buffs.add("suiton_suiren", 10.0, {"melee": 1.18})
	Sfx.play("water", c.global_position, 1.3)


# ================================================================ Gekiryūdan
## Ağızdan 20 m ileri burgulu su sütunu fışkırır (1.05 sn): yolundakini savurur, yeri söküp kaya sürükler, sonunda incelip kesilir
static func gekiryudan(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_gekiryudan"
	var tt = pj.tg(c, t, 24.0)
	var d = pj._face(c, tt)
	pj.busy(c, 1.5)
	pj.anim(c, "cast", 1.0)
	pj.after(0.35, func():
		if not pj.live(c):
			return
		var from = pj._mouth_pos(c) + d * 0.5
		var len_m = 20.0
		var root := Node3D.new()
		pj.get_tree().current_scene.add_child(root)
		root.global_position = from
		root.look_at(from + d, Vector3.UP)
		var col = KA.kur(ID, "sutun")
		root.add_child(col)
		var rocks = []
		for k in 9:   # sütunun yanında sarmal yörüngede sürüklenen kayalar
			var rk = KA.kur(ID, "kaya", randf_range(0.6, 1.4))
			root.add_child(rk)
			rk.set_meta("a", randf() * TAU)
			rk.set_meta("z", randf_range(2.0, len_m - 2.0))
			rk.set_meta("r", randf_range(1.35, 1.9))
			rk.visible = false
			rocks.append(rk)
		Sfx.play("water", from, 0.7)
		pj.shake(0.3)
		var seen = []
		var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var root_kutu := [root]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(1.05, 0.03, func(i, k):
			var root_can = VFX.canli(root_kutu)
			var c_can: Node3D = VFX.canli(c_kutu)
			if not is_instance_valid(root_can):
				return
			var grow = clampf(k / 0.22, 0.05, 1.0)   # ileri fışkırır
			var thin = 1.0 - smoothstep(0.82, 1.0, k)   # sonunda incelip kesilir
			var reach = len_m * grow
			col.scale = Vector3(maxf(thin, 0.02), maxf(thin, 0.02), grow)
			for rk in rocks:
				var a = float(rk.get_meta("a")) - k * 9.0
				var z = fposmod(float(rk.get_meta("z")) + k * 26.0, len_m)
				rk.visible = z < reach and thin > 0.3
				rk.position = Vector3(cos(a), sin(a), 0) * float(rk.get_meta("r")) * maxf(thin, 0.4) + Vector3(0, 0, -z)
				rk.rotation += Vector3(0.3, 0.2, 0.1)
			if i % 3 == 0:
				var gt = pj.gp(from + d * randf_range(2.0, reach))
				KA.koy(pj, KA.kur(ID, "yirt", randf_range(0.7, 1.1)), gt, d)
			if pj.live(c_can) and k < 0.85:
				var n = int(reach / 2.2)
				for q in n:
					for e in pj.hit(c_can, from + d * (1.2 + q * 2.2), 2.0, pj.inf(c_can, ID, 1.0, {"knock": 14.0, "launch": 4.0, "kind": "heavy", "element": "suiton", "dir": d}), seen):
						seen.append(e), func():
			var root_can = VFX.canli(root_kutu)
			if is_instance_valid(root_can):
				var endp = pj.gp(from + d * len_m)
				root_can.queue_free()
				KA.koy(pj, KA.kur(ID, "carp"), endp, d)
				KA.iz(pj, ID, endp, Vector2(8.0, 8.0), 12.0, d)
				KA.iz(pj, ID, pj.gp(from + d * len_m * 0.5), Vector2(5.0, 16.0), 10.0, d)
				SavasSuyu.bas(endp, 4.0)))
