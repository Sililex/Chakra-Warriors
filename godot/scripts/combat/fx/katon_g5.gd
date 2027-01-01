extends RefCounted
## Hortum, ip, kırbaç, ağ Katonları: Gōka Senpū, Kaen Senpū, Hōbaku-en, Enben, Beni Jigumo. Görünen her şey Blender'dan
## (plan/blender/katon/grup5.py); hasar, süre, menzil, çekme ve durum satırları eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


## Gōka Senpū: hedefin yerinde 15 m'lik üç kollu alev hunisi döner; çeker, kaldırır, yakar.
static func goka_senpu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_goka_senpu"
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 22.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	var R = 4.2
	var dur = 3.2
	var n = KA.kur(ID, "hortum", 1.0, {"omur": dur - 0.4, "sonme": 0.4, "hale": 15.0, "hale_guc": 0.2, "hale_yer": Vector3(0, 7, 0)})
	KA.koy(pj, n, at, Vector3.FORWARD)
	n.tik = func(q, dt: float) -> void:
		var g = lerpf(0.15, 1.0, smoothstep(0.0, 0.35, q.t))
		var b = 1.0 + 0.4 * smoothstep(dur - 0.4, dur, q.t)
		q.mi.scale = Vector3(g * b, g * (1.0 + 0.1 * (b - 1.0)), g * b)
		q.mi.rotation.y -= dt * 7.0
	n.add_child(KA.kor(ID, 130, 1.5, {"bir": false, "yon": Vector3.UP, "ac": 25.0, "v0": 5.0, "v1": 12.0, "boy": 0.34, "gy": 1.0, "kutu": Vector3(3.2, 0.5, 3.2), "savur": 9.0}))
	KA.isik(pj, at + Vector3.UP * 5.0, 9.0, 25.0, dur)
	KA.iz(pj, ID, at, Vector2.ONE * 12.6, 7.0)
	# --- oynanış (eski kayıttan birebir: 3.2 sn, R 4.2; çekme + kaldırma + hafif yanık hasarı)
	pj.every(dur, 0.05, func(_i, _k):
		if _i % 4 == 0:
			for e in pj.enemies_near(c, at, R * 1.1):
				if not (is_instance_valid(e) and not e.is_dead()):
					continue
				var to = at - e.global_position
				to.y = 0
				if "velocity" in e:
					e.velocity += to.normalized() * 3.0 + Vector3.UP * 2.0
				e.take_hit(pj.inf(c, ID, 0.22, {"knock": 1.0, "kind": "light", "element": "katon", "burn": 1.0})), Callable())
	LazyFx.g("KatonFXB")._crack_zone(at, 5.0)
	pj.shake(0.9)
	Sfx.play("fire", at, 0.5)
	Sfx.play("wind", at, 0.6)


## Kaen Senpū: kullanıcıyı saran ince sarmallar ve üstte gül goncası gibi dönen alev; kullanıcıyla yürür, sonunda fırıldak gibi açılır.
static func kaen_senpu(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "katon_kaen_senpu"
	pj.busy(c, 1.4)
	var at = c.global_position
	var R = 2.8
	var dur = 1.6
	var n = KA.kur(ID, "gul", 1.0, {"hale": 7.0, "hale_guc": 0.22, "hale_yer": Vector3(0, 5, 0)})
	KA.koy(pj, n, pj.gp(at), Vector3.FORWARD)
	n.add_child(KA.kor(ID, 60, 1.0, {"bir": false, "yon": Vector3.UP, "ac": 25.0, "v0": 3.0, "v1": 7.0, "boy": 0.24, "gy": 0.5, "kutu": Vector3(1.9, 0.4, 1.9), "savur": 7.0}))
	var lt = KatonGokakyu.isik_kur(6.0, R * 6.0)
	lt.position = Vector3.UP * 3.0
	n.add_child(lt)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	n.tik = func(q, dt: float) -> void:
		var c_can: Node3D = VFX.canli(c_kutu)
		q.mi.scale = Vector3.ONE * lerpf(0.15, 1.0, smoothstep(0.0, 0.35, q.t))
		q.mi.rotation.y -= dt * 5.0
		if is_instance_valid(c_can):
			q.global_position = pj.gp(c_can.global_position)
	KA.iz(pj, ID, pj.gp(at), Vector2.ONE * R * 2.8, dur + 3.0)
	var st0 = {"p": pj.gp(at)}
	c_kutu = [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var n_kutu := [n]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(dur, 0.05, func(i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		var n_can = VFX.canli(n_kutu)
		if c_can and is_instance_valid(c_can):
			st0["p"] = pj.gp(c_can.global_position)
		var base: Vector3 = st0["p"]
		# --- oynanış (eski alev hortumu: merkeze çekme + hafif yakma)
		if i % 4 == 0:
			for e in pj.enemies_near(c_can, base, R * 1.1):
				var to = base - e.global_position
				to.y = 0
				if "velocity" in e:
					e.velocity += to.normalized() * 3.0 + Vector3.UP * 2.0
				e.take_hit(pj.inf(c_can, ID, 0.3, {"knock": 1.0, "kind": "light", "element": "katon", "burn": 1.0}))
		, func():
			var n_can = VFX.canli(n_kutu)
			if is_instance_valid(n_can):
				n_can.bitir(0.12))
	pj.after(1.5, func():
		if pj.live(c):
			var cp = pj.gp(c.global_position)
			KA.koy(pj, KA.kur(ID, "patla", 1.0, {"hale": 6.0, "hale_guc": 0.3, "hale_yer": Vector3(0, 1, 0)}), cp, Vector3.FORWARD)
			KA.kor_at(pj, ID, cp + Vector3.UP, 70, 1.0, {"yon": Vector3.UP, "ac": 100.0, "v0": 5.0, "v1": 12.0, "boy": 0.26, "gy": -4.0, "savur": 6.0})
			KA.isik(pj, cp + Vector3.UP * 1.5, 7.0, 16.0, 0.6)
			pj.hit(c, c.global_position + Vector3.UP, 4.0, pj.inf(c, ID, 0.9, {"knock": 14.0, "launch": 5.0, "kind": "heavy", "element": "katon", "burn": 2.0})))
	Sfx.play("fire", at, 0.6)


## Hōbaku-en: elden uzanan altın sarısı alev ipi hedefe dolanır, iki saniye sıkar, sonunda kopup savrulur.
static func hobaku_en(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_hobaku_en"
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 22.0)
	if not tt:
		return
	var at = pj.gp(tt.global_position)
	# dolanma hedefin gövdesine göre: iri hedefte halka genişler, boyu uzar
	var gen = maxf(1.0, (float(tt.radius) + 0.35) / 0.80)
	var ip = KA.kur(ID, "ip", 1.0, {"yol": true, "omur": 1.9, "sonme": 0.15})
	pj.scene_add(ip, Vector3.ZERO)
	var el = func() -> Vector3: return pj.hand_pos(c, true) if is_instance_valid(c) else at + Vector3.UP
	var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	ip.tik = func(q, _dt: float) -> void:
		var tt_can = VFX.canli(tt_kutu)
		var e: Vector3 = el.call()
		var h: Vector3 = (tt_can.global_position if is_instance_valid(tt_can) else at) + Vector3.UP * 1.1 * gen
		var dd = h - e
		var yan = dd.cross(Vector3.UP).normalized()
		h -= dd.normalized() * 0.8 * gen
		var u = minf(1.0, q.t / 0.2)
		var ps = PackedVector3Array()
		for i in 24:
			var w = i / 23.0
			var s = sin(w * PI)
			ps.append(e.lerp(h, w * u) + Vector3.UP * 0.5 * sin(w * TAU + q.t * 9.0) * s + yan * 0.4 * cos(w * 7.0 + q.t * 7.0) * s)
		q.yol_ver(ps)
	pj.after(0.18, func():
		var yer = pj.gp(tt.global_position) if is_instance_valid(tt) else at
		var n = KA.kur(ID, "sargi", 1.0, {"omur": 1.84, "sonme": 0.05, "hale": 2.6 * gen, "hale_guc": 0.3, "hale_yer": Vector3(0, 1.0 * gen, 0)})
		KA.koy(pj, n, yer, Vector3.FORWARD)
		n.add_child(KA.kor(ID, 34, 0.8, {"bir": false, "yon": Vector3.UP, "ac": 50.0, "v0": 0.6, "v1": 2.4, "boy": 0.14, "gy": 0.5, "kutu": Vector3(0.8, 0.8, 0.8) * gen}))
		var tt_kutu2 := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		n.tik = func(q, dt: float) -> void:
			var tt_can = VFX.canli(tt_kutu2)
			var g = smoothstep(0.0, 0.22, q.t)
			var sk = 1.0 - 0.05 * absf(sin(q.t * 8.0))      # sıkma atımı
			q.mi.scale = Vector3(lerpf(1.6, 1.0, g) * sk, lerpf(0.2, 1.0, g), lerpf(1.6, 1.0, g) * sk) * gen
			q.mi.rotation.y += dt * lerpf(14.0, 0.0, g)
			if is_instance_valid(tt_can):
				q.global_position = tt_can.global_position
		KA.isik(pj, yer + Vector3.UP * 1.2, 4.0, 8.0, 2.0))
	KA.iz(pj, ID, at, Vector2.ONE * 3.6 * gen, 4.0)
	# --- oynanış
	tt_kutu = [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(2.0, 0.08, func(i, _k):
		var tt_can = VFX.canli(tt_kutu)
		if i % 6 == 0 and pj.live(tt_can):
			pj.hit(c, tt_can.global_position + Vector3.UP, tt_can.radius + 0.3, pj.inf(c, ID, 0.35, {"knock": 0.0, "kind": "light", "element": "katon", "burn": 1.5})), func():
		var tt_can = VFX.canli(tt_kutu)
		var yer = tt_can.global_position if is_instance_valid(tt_can) else at
		KA.koy(pj, KA.kur(ID, "kop", gen, {"hale": 3.0 * gen, "hale_guc": 0.3, "hale_yer": Vector3(0, gen, 0)}), yer, Vector3.FORWARD)
		KA.kor_at(pj, ID, yer + Vector3.UP * gen, 30, 0.8, {"yon": Vector3.UP, "ac": 150.0, "v0": 2.0, "v1": 7.0, "boy": 0.16}))
	if tt.has_method("apply_status"):
		tt.apply_status("bind", 2.0)
	Sfx.play("fire", at, 0.9)


## Enben: çatal uçlu alev kırbacı yayı süpürür; değdiği yerde hilal gibi şaklar, ucu dolanan hedefi kullanıcıya çeker.
static func enben(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_enben"
	const WN := 16
	const WL := 13.0
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, WL + 1.0)
	if tt != null and c.has_method("face_to"):
		c.face_to(tt.global_position)
	pj.anim(c, "slash_b", 1.3)
	var fw: Vector3 = pj.fwd(c, tt)
	var side: Vector3 = fw.cross(Vector3.UP).normalized()
	var hit_done := {}
	var m: float = Jutsu._mult(c) * Jutsu._elem_bonus(c, "katon")
	var tk := [0.0]
	var DUR := 0.7
	var wrapped := [false]
	# kırbacın o anki eğrisi: hasar noktaları da görünen gövde de bundan
	var egri = func(u: float, n: int, el: Vector3) -> Array:
		var sweep: float = lerpf(-1.1, 1.1, smoothstep(0.1, 0.75, u))
		var pts: Array = [el]
		for k in n:
			var s: float = float(k + 1) / n
			var a: float = sweep - s * 0.55 * sin(u * PI)   # uç geriden gelir (dalga)
			var reach: float = WL * s * smoothstep(0.0, 0.25, u + s * 0.05) * (1.0 - smoothstep(0.82, 1.0, u) * s)
			pts.append(el + (fw * cos(a) - side * sin(a)) * reach + Vector3.UP * (sin(s * 6.0 + u * 12.0) * 0.3 - s * 0.7))
		return pts
	var whip = KA.kur(ID, "kirbac", 1.0, {"yol": true, "omur": DUR, "sonme": 0.12})
	pj.scene_add(whip, Vector3.ZERO)
	var uc = KA.kor(ID, 60, 0.7, {"bir": false, "yon": Vector3.UP, "ac": 120.0, "v0": 0.5, "v1": 3.0, "boy": 0.2, "gy": -1.0})
	pj.scene_add(uc, c.global_position + Vector3.UP)
	pj.free_after(DUR + 1.0, uc)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var uc_kutu := [uc]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	whip.tik = func(q, _dt: float) -> void:
		var uc_can = VFX.canli(uc_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		if not is_instance_valid(c_can):
			return
		var u = minf(1.0, q.t / DUR)
		var hand: Vector3 = c_can.global_position + Vector3.UP * 1.3 + fw * 0.5
		var ps: Array = egri.call(u, 23, hand)
		# sap gerçek elde; ilk metrelerde hasar eğrisine yumuşakça oturur
		var fark: Vector3 = pj.hand_pos(c_can, true) - hand
		for i in 6:
			ps[i] += fark * (1.0 - i / 6.0)
		q.yol_ver(PackedVector3Array(ps))
		if is_instance_valid(uc_can):
			uc_can.global_position = ps[23]
			if u >= 0.95:
				uc_can.emitting = false
	KA.iz(pj, ID, pj.gp(c.global_position + fw * 8.5), Vector2(19.0, 10.0), 4.0, fw)
	c_kutu = [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(DUR, 0.02, func(_i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		var tt_can = VFX.canli(tt_kutu)
		tk[0] += 0.02
		if not pj.live(c_can):
			return
		var u: float = tk[0] / DUR
		var hand: Vector3 = c_can.global_position + Vector3.UP * 1.3 + fw * 0.5
		var pts: Array = egri.call(u, WN, hand)
		if u > 0.12:
			for k in range(4, pts.size(), 3):
				var p: Vector3 = pts[k]
				var s: float = float(k) / (pts.size() - 1)
				for e in pj.enemies_near(c_can, p, 1.4):
					if not hit_done.has(e):
						hit_done[e] = true
						var ep: Vector3 = e.global_position + Vector3.UP * 1.1
						KA.koy(pj, KA.kur(ID, "sak", 1.2, {"hale": 3.0, "hale_guc": 0.35}), ep, side)
						KA.kor_at(pj, ID, ep, 26, 0.8, {"yon": side, "ac": 70.0, "v0": 3.0, "v1": 9.0, "boy": 0.2})
						KA.isik(pj, ep, 4.0, 8.0, 0.35)
						e.take_hit(pj.inf(c_can, ID, 0.45 * m, {"knock": 3.0, "kind": "heavy", "burn": 4.0, "dir": (e.global_position - c_can.global_position).normalized()}))
						# tek hedefe dolanma: ucu değen hedef kullanıcıya çekilir (kanon kırbaç)
						if e == tt_can and not wrapped[0] and s > 0.6:
							wrapped[0] = true
							var to: Vector3 = c_can.global_position + fw * 2.0
							var tw: Tween = e.create_tween()
							tw.tween_property(e, "global_position", Vector3(to.x, e.global_position.y, to.z), 0.25).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
							pj.st(e, "stun", 0.6), Callable())
	Sfx.play("whoosh", c.global_position, 0.8, 0.8)
	Sfx.play("fire", c.global_position + fw * 4.0, 1.1, 0.7)


## Beni Jigumo: elden atılan iplik yere değince kızıl alevden ağ açılır, ortasında ateşten örümcek nöbet tutar (5 sn).
static func beni_jigumo(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_beni_jigumo"
	pj.busy(c, 0.7)
	var d = pj.fwd(c, t)
	var at = pj.gp(c.global_position + d * 6.0)
	var dur = 5.0
	var hp = pj.hand_pos(c, true)
	var ip = KA.kur(ID, "iplik", 1.0, {"yol": true, "omur": 0.45, "sonme": 0.2})
	pj.scene_add(ip, Vector3.ZERO)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	ip.tik = func(q, _dt: float) -> void:
		var c_can: Node3D = VFX.canli(c_kutu)
		var e: Vector3 = pj.hand_pos(c_can, true) if is_instance_valid(c_can) else hp
		var u = minf(1.0, q.t / 0.2)
		var ps = PackedVector3Array()
		for i in 24:
			var w = u * i / 23.0
			ps.append(e.lerp(at + Vector3.UP * 0.1, w) + Vector3.UP * sin(w * PI))
		q.yol_ver(ps)
	pj.after(0.18, func():
		# ağ zeminin eğimine yatar (dört yönde ölçülen yükseklik)
		var sag = d.cross(Vector3.UP).normalized()
		var r := 4.0
		var zx = KatonLib.floor_at(at + sag * r) - KatonLib.floor_at(at - sag * r)
		var zz = KatonLib.floor_at(at + d * r) - KatonLib.floor_at(at - d * r)
		var up = zx.cross(zz).normalized()
		if up.y < 0.0:
			up = -up
		if up.y < 0.75:
			up = Vector3.UP
		var ag = KA.kur(ID, "ag", 1.0, {"omur": dur, "sonme": 0.6, "hale": 8.0, "hale_guc": 0.16, "hale_yer": Vector3(0, 0.6, 0)})
		KA.koy(pj, ag, at + up * 0.06, d)
		ag.global_basis = Basis.looking_at(d.slide(up).normalized(), up)
		ag.tik = func(q, _dt: float) -> void:
			var g = smoothstep(0.0, 0.4, q.t)
			q.mi.scale = Vector3(0.05 + 0.95 * g, 0.3 + 0.7 * g, 0.05 + 0.95 * g)
		ag.add_child(KA.kor(ID, 50, 1.2, {"bir": false, "yon": Vector3.UP, "ac": 20.0, "v0": 0.5, "v1": 2.2, "boy": 0.17, "gy": 0.4, "kutu": Vector3(4.6, 0.1, 4.6)}))
		KA.isik(pj, at + Vector3.UP, 4.0, 11.0, dur + 0.4)
		KA.iz(pj, ID, at, Vector2.ONE * 11.2, dur + 2.5, d))
	pj.after(0.32, func():
		var sp = KA.kur(ID, "orumcek", 1.0, {"omur": dur - 0.1, "sonme": 0.4, "hale": 3.8, "hale_guc": 0.16, "hale_yer": Vector3(0, 1.2, 0)})
		KA.koy(pj, sp, at, d)
		var yon = [d]
		var c_kutu2 := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		sp.tik = func(q, dt: float) -> void:
			var c_can: Node3D = VFX.canli(c_kutu2)
			var g = smoothstep(0.0, 0.3, q.t)
			q.mi.scale = Vector3.ONE * (0.05 + 0.95 * g + 0.12 * sin(g * PI))
			# ağa basan en yakın düşmana döner
			if pj.live(c_can):
				var en = null
				var ed = 5.6
				for e in pj.enemies_near(c_can, at, 5.6):
					var u = e.global_position.distance_to(at)
					if u < ed and u > 0.4:
						ed = u
						en = e
				if en != null:
					var h: Vector3 = en.global_position - at
					h.y = 0
					yon[0] = (yon[0] as Vector3).slerp(h.normalized(), 1.0 - exp(-5.0 * dt)).normalized()
					q.global_basis = Basis.looking_at(yon[0], Vector3.UP))
	# --- oynanış
	pj.every(5.0, 0.4, func(_i, _k):
		for e in pj.enemies_near(c, at, 5.6):
			if pj.live(e) and e.has_method("apply_status"):
				e.apply_status("burn", 1.5)
				e.apply_status("slow", 0.5), Callable())
	Sfx.play("fire", at, 0.8)
