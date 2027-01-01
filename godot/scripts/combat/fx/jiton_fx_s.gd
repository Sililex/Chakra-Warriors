class_name JitonFXS
extends RefCounted
## Kazekage soyları (2026-11-26): Altın Kum (Rasa) ve Demir Kum (Üçüncü Kazekage) dallarını 17'ye tamamlayan teknikler.
## Malzeme / yapı taşları Jiton'un kendi kütüphanesinden (JitonLib: altın / demir gövde shader'ı, taneler, topak / diken / boru
## ağları); her tekniğin şekli, hareketi ve sahnelenmesi burada ve birbirinden ayrı. Başka doğanın ya da ortak efekt yardımcısı yok.
## Kanon: Rasa'nın altın tozu ağırdır — dar akıntıdan dev dalgaya, kalın koruma duvarına (Narutopedia: Rasa / Air Gold Dust
## Protective Wall). Kanonda olmayanlar Rasa'nın ağır, ezici, gömen tarzından türetildi.


static func _melt(root: Node) -> Callable:
	var list = []
	if root is MeshInstance3D:
		list.append(root)
	for n in root.find_children("*", "MeshInstance3D", true, false):
		list.append(n)
	return func(v: float) -> void:
		for g in list:
			if is_instance_valid(g):
				g.set_instance_shader_parameter("melt", v)


static func _by(dir: Vector3) -> Basis:   # +Y = dir
	var y = dir.normalized()
	var ref = Vector3.FORWARD if absf(y.dot(Vector3.FORWARD)) < 0.95 else Vector3.RIGHT
	var x = ref.cross(y).normalized()
	return Basis(x, y, x.cross(y).normalized())


## Altın akış kolu: a'dan b'ye kavisli boru, kökten uca akar, sonra kuyruğu ucuna çekilip silinir
static func _arm(pj: PathJutsu, a: Vector3, b: Vector3, r0: float, r1: float, lift: float, sway: float, t_in: float, hold: float, sd: int) -> void:
	var mid = (a + b) * 0.5 + Vector3.UP * lift + JitonLib.side_of(b - a) * sway
	var pts = []
	var rad = []
	for i in 10:
		var u = float(i) / 9.0
		pts.append(a.lerp(mid, u).lerp(mid.lerp(b, u), u) - a)
		rad.append(lerpf(r0, r1, u) * (1.0 + 0.25 * sin(u * 9.0 + sd)))
	var arm = JitonLib.gi(JitonLib.tube_mesh(pts, rad, 7, 0.3, 320 + sd), JitonLib.gold_mat(0.025, 2.5))
	JitonLib.put(pj, arm, a)
	JitonLib.grow_in(arm, t_in)
	var tw = arm.create_tween()
	tw.tween_interval(t_in + hold)
	tw.tween_method(JitonLib.pf(arm, "tail"), 0.0, 1.05, maxf(0.15, t_in * 0.8)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(arm.queue_free)


static func _buff(c: Node3D, bname: String, dur: float, mods: Dictionary) -> void:
	if c is Player:
		Buffs.add(bname, dur, mods)
	elif c.has_method("add_buff"):
		c.add_buff(bname, dur, mods)   # AI eşitliği


static func _gone_buff(c: Node3D, bname: String) -> bool:
	if c is Player:
		return not Buffs.has(bname)
	return not ("buffs" in c and (c.buffs as Dictionary).has(bname))


# ================================================================== A1) Sakin Tsubute: altın tozu saçması
## Rasa'nın dar akıntılarının en küçüğü: avuçta altın toz dönerek sıkışır, yedi ağır topak yelpaze halinde fırlar; her biri
## ardında ışıltılı toz bırakır. Altın ağırdır: isabet eden kısa süre yavaşlar, çarpan yerde altın serpinti kalır.
static func sakin_tsubute(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 26.0)
	var hp = pj.hand_pos(c, true)
	JitonLib.gather(pj, hp, 0.9, 50, 0.25, true)
	var avuc = Node3D.new()
	JitonLib.put(pj, avuc, hp)
	for k in 7:
		var tp = JitonLib.gi(JitonLib.lump_mesh(1.0, 60 + k, 0.28, 8, 6), JitonLib.gold_mat(0.008, 1.0))
		var dv = Vector3(sin(k * 2.4) * 0.8, cos(k * 1.7), cos(k * 2.4) * 0.8).normalized()
		avuc.add_child(tp)
		tp.position = dv * 0.55
		tp.scale = Vector3.ONE * 0.16
		var st = tp.create_tween()
		st.tween_property(tp, "position", dv * 0.11, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	avuc.create_tween().tween_property(avuc, "rotation:y", 5.0, 0.25)
	JitonLib.kill(pj, 0.27, avuc)
	pj.after(0.25, func():
		if not pj.live(c):
			return
		var from = pj.hand_pos(c, true) + pj.fwd(c, tt) * 0.4
		var aim = pj.aim_at(c, tt, from)
		for k in 7:
			var h = Node3D.new()
			var lm = JitonLib.gi(JitonLib.lump_mesh(1.0, 60 + k, 0.28, 8, 6), JitonLib.gold_mat(0.02, 1.0))
			lm.scale = Vector3.ONE * randf_range(0.26, 0.34)
			h.add_child(lm)
			var dirk = aim.rotated(Vector3.UP, (k - 3) * 0.085).rotated(aim.cross(Vector3.UP).normalized(), randf_range(-0.04, 0.06))
			var pr = pj.shot(c, from, dirk, 34.0, h, pj.inf(c, "sakin_tsubute", 0.32, {"knock": 1.6, "kind": "light", "element": "jiton"}), null, false, 1.2,
				func(pos, e):
					JitonLib.grains(pj, pos, 18, {"gold": true, "r": 0.2, "dir": Vector3.UP, "spread": 80.0, "vmin": 1.5, "vmax": 4.0, "g": 10.0, "life": 0.5, "size": 0.07})
					if pj.live(e):
						pj.st(e, "slow", 1.2))
			# her topak kendi yayını çizer: gövde yana ve yukarı savrulur, hedefe gelirken toplanır
			var yan = JitonLib.side_of(dirk) * (k - 3) * 0.24 + Vector3.UP * (0.55 + 0.30 * absf(sin(k * 2.1)))
			var gun = {"t": 0.0}
			var top_ref = weakref(lm)
			pr.on_tick = func(q, dt):
				gun.t += dt
				var g = top_ref.get_ref()
				if g != null and is_instance_valid(g):
					g.global_position = q.global_position + yan * sin(clampf(gun.t / 0.5, 0.0, 1.0) * PI)
					g.rotate_object_local(Vector3(0.6, 0.8, 0.0), dt * (5.0 + k))
			JitonLib.grains(pj, Vector3.ZERO, 14, {"loop": true, "parent": pr, "gold": true, "r": 0.08, "spread": 180.0, "vmin": 0.1, "vmax": 0.5, "g": 2.0, "life": 0.3, "size": 0.05})
		Sfx.play("throw", from, 0.8))
	Sfx.play("earth", hp, 1.5)


# ================================================================== A2) Sakin Ryūsa: altın tozu akıntısı
## Kanon (Rasa: "dar akıntıdan dev dalgaya"): ayağının dibinden yere yapışık dar bir altın akıntı çıkar, yılan gibi kıvrılarak
## hedefe koşar; ucu hedefin altında kabarıp onu savurur. Akıntının geçtiği yerde altın tabaka kalır, sonra akıntı kuyruğundan
## ucuna doğru çekilip dağılır.
static func sakin_ryusa(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 24.0)
	var d = pj.fwd(c, tt)
	var a = pj.gp(c.global_position + d * 1.0)
	var b = pj.gp(tt.global_position if tt else c.global_position + d * 16.0)
	var side = d.cross(Vector3.UP).normalized()
	var pts = []
	var rad = []
	var n = 16
	var sway = randf_range(1.2, 2.0) * (1.0 if randf() < 0.5 else -1.0)
	for i in n:
		var u = float(i) / (n - 1)
		var p = a.lerp(b, u) + side * sin(u * PI * 1.6) * sway * (1.0 - u * 0.6)
		p = pj.gp(p) + Vector3.UP * (0.25 + 0.35 * u * u)
		pts.append(p - a)
		rad.append(lerpf(0.10, 0.20, u) * (1.0 + 0.25 * sin(u * 14.0)))
	var arm = JitonLib.gi(JitonLib.tube_mesh(pts, rad, 8, 0.25, 7), JitonLib.gold_mat(0.03, 3.0))
	JitonLib.put(pj, arm, a)
	JitonLib.grow_in(arm, 0.35)
	var burun = JitonLib.gi(JitonLib.lump_mesh(1.0, 74, 0.22, 11, 8), JitonLib.gold_mat(0.025, 2.0))
	JitonLib.put(pj, burun, a)
	var hat = JitonLib._sik(pts, 4)
	var hn = hat.size()
	burun.create_tween().tween_method(func(v: float):
		if not is_instance_valid(burun):
			return
		var i = clampi(int(v * (hn - 1)), 1, hn - 2)
		var y0 = (hat[i] - hat[i - 1]).normalized()
		var y1 = (hat[mini(i + 3, hn - 1)] - hat[i]).normalized()
		var egri = clampf(y0.angle_to(y1) * 3.2, 0.0, 1.0)   # kıvrımda açılır, düzde incelir
		burun.global_position = a + hat[i]
		if y1.length() > 0.5 and absf(y1.y) < 0.95:
			burun.look_at(burun.global_position + y1, Vector3.UP)
		burun.scale = Vector3(lerpf(0.26, 0.80, egri), lerpf(0.26, 0.44, egri), 0.62), 0.0, 1.0, 0.35)
	JitonLib.kill(pj, 0.36, burun)
	# ağır tortu: akıntının iki yanına ve ardına yığılan yassı yatak
	var yatak_y = []
	var yatak_g = []
	var yatak_p = []
	for i in n:
		yatak_p.append((pts[i] as Vector3) - Vector3.UP * (0.20 + 0.30 * pow(float(i) / (n - 1), 2.0)))
		yatak_y.append(Vector3.UP)
		yatak_g.append(0.75 + 0.35 * sin(i * 1.9))
	var yatak = JitonLib.gi(JitonLib.kusak_mesh(yatak_p, yatak_y, yatak_g, 0.14), JitonLib.gold_mat(0.012, 0.4))
	JitonLib.put(pj, yatak, a)
	JitonLib.grow_in(yatak, 0.42, 0.10)
	JitonLib.crumble(yatak, 1.6, 0.8)
	var tw = arm.create_tween()
	tw.tween_interval(0.6)
	tw.tween_method(JitonLib.pf(arm, "tail"), 0.0, 1.05, 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(arm.queue_free)
	var struck = []
	pj.every(0.35, 0.05, func(i, _k):
		var q = a + (pts[mini(i * 2, n - 1)] as Vector3)
		JitonLib.grains(pj, q, 16, {"gold": true, "r": 0.4, "dir": Vector3.UP, "spread": 50.0, "vmin": 1.5, "vmax": 3.5, "g": 9.0, "life": 0.45, "size": 0.08})
		for e in pj.hit(c, q + Vector3.UP * 0.5, 1.8, pj.inf(c, "sakin_ryusa", 1.6, {"knock": 9.0, "launch": 4.0, "kind": "heavy", "element": "jiton", "dir": d}), struck):
			struck.append(e), Callable())   # akıntının ucu geçtiği her hedefi bir kez savurur
	pj.after(0.33, func():
		var head = JitonLib.gi(JitonLib.lump_mesh(1.0, 71, 0.35, 10, 7), JitonLib.gold_mat(0.04, 1.5))
		JitonLib.put(pj, head, b + Vector3.UP * 0.4)
		head.scale = Vector3(0.4, 0.2, 0.4)
		var ht = head.create_tween()
		ht.tween_property(head, "scale", Vector3(0.9, 1.2, 0.9), 0.12).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		ht.tween_interval(0.25)
		ht.tween_method(_melt(head), 0.0, 1.0, 0.4)
		ht.tween_callback(head.queue_free)
		pj.hit(c, b + Vector3.UP, 2.2, pj.inf(c, "sakin_ryusa", 1.6, {"knock": 9.0, "launch": 4.0, "kind": "heavy", "element": "jiton", "dir": d}), struck)
		JitonLib.grains(pj, b + Vector3.UP * 0.6, 110, {"gold": true, "r": 0.8, "dir": Vector3.UP, "spread": 55.0, "vmin": 4.0, "vmax": 10.0, "g": 12.0, "life": 0.9, "size": 0.1})
		JitonLib.patch(pj, b, 3.2, 1, 3.0, 0.15)
		pj.shake(0.5)
		Sfx.play("earth", b, 0.8))
	JitonLib.patch(pj, a.lerp(b, 0.5), 2.4, 1, 2.4, 0.4)
	Sfx.play("whoosh", a, 0.7)


# ================================================================== A3) Sakin Shibari: altın tozu bağı
## Rasa tarzı (ağırlık): hedefin çevresinde yerden altın topaklar kabarır, iki kalın altın şerit bacaklarından beline dek
## sarmal sarılır ve ağırlaşır; hedef kıpırdayamaz, bağ çözülünce de üstündeki altın tozu onu bir süre yavaşlatır.
static func sakin_shibari(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 22.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Bağlanacak hedef yok", Color(1, 0.7, 0.5))
		return
	var s = ClanJutsu.body_scale(tt)
	var root = Node3D.new()
	for k in 7:
		var ang = k * TAU / 7.0 + randf() * 0.3
		var lm = JitonLib.gi(JitonLib.lump_mesh(1.0, 80 + k, 0.3, 8, 6), JitonLib.gold_mat(0.03, 0.3))
		lm.position = Vector3(cos(ang), 0.05, sin(ang)) * 0.75
		lm.scale = Vector3(randf_range(0.3, 0.42), randf_range(0.18, 0.3), randf_range(0.3, 0.42))
		root.add_child(lm)
		JitonLib.grow_in(lm, 0.2, k * 0.02)
	for sx in [1.0, -1.0]:
		var pts = []
		var yz = []
		var gen = []
		for i in 40:
			var u = float(i) / 39.0
			var ang = sx * (PI + 0.4 - u * (TAU * 1.5 + 0.4 - PI * 0.0)) + (PI if sx > 0.0 else PI) * 0.0
			ang = sx * (1.0 - u) * TAU * 1.35   # ikisi de önde (açı 0) biter
			var r = lerpf(0.52, 0.40, u) + (0.03 if sx > 0.0 else 0.0)
			pts.append(Vector3(sin(ang) * r, 0.10 + u * 0.92, cos(ang) * r))
			yz.append(Vector3(sin(ang), 0.1, cos(ang)))
			gen.append(0.17 + 0.03 * sin(u * 9.0))
		var coil = JitonLib.gi(JitonLib.kusak_mesh(pts, yz, gen, 0.05), JitonLib.gold_mat(0.012, 0.6))
		root.add_child(coil)
		JitonLib.grow_in(coil, 0.32, 0.06)
	var toka = Node3D.new()
	toka.position = Vector3(0, 1.02, 0.47)
	root.add_child(toka)
	var tk = JitonLib.gi(JitonLib.prizma_mesh([[-0.05, 0.17], [0.0, 0.21], [0.05, 0.17]], 8, 0.5), JitonLib.gold_mat(0.012))
	tk.rotation.x = PI * 0.5
	toka.add_child(tk)
	var ti = JitonLib.gi(JitonLib.prizma_mesh([[-0.03, 0.08], [0.03, 0.06]], 4, 0.0), JitonLib.gold_mat(0.006))
	ti.rotation.x = PI * 0.5
	ti.position.z = 0.06
	toka.add_child(ti)
	toka.scale = Vector3.ONE * 0.01
	var kt = toka.create_tween()
	kt.tween_interval(0.30)
	kt.tween_property(toka, "scale", Vector3.ONE, 0.10).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	kt.tween_method(JitonLib.pf(tk, "parla"), 1.0, 0.0, 0.3)
	pj.attach(tt, root, 2.6, Vector3.ZERO)
	var bk = c.global_position - tt.global_position
	root.global_rotation.y = atan2(bk.x, bk.z)   # toka atana bakar
	var tw = root.create_tween()
	tw.tween_interval(2.1)
	tw.tween_method(_melt(root), 0.0, 1.0, 0.45)
	JitonLib.grains(pj, tt.global_position + Vector3.UP * 0.2, 60, {"gold": true, "r": 0.9 * s, "dir": Vector3.UP, "spread": 30.0, "vmin": 1.0, "vmax": 3.0, "g": 6.0, "life": 0.6, "size": 0.08})
	var wt = weakref(tt)
	pj.after(0.3, func():
		var x = wt.get_ref()
		if x != null and pj.live(x):
			pj.hit(c, x.global_position + Vector3.UP, 1.2, pj.inf(c, "sakin_shibari", 0.45, {"knock": 0.0, "kind": "light", "element": "jiton"}))
			pj.st(x, "bind", 2.0)
			pj.after(2.0, func():
				var y = wt.get_ref()
				if y != null and pj.live(y):
					pj.st(y, "slow", 3.0)))   # bağ çözülse de üstündeki altın ağırlığı kalır
	Sfx.play("earth", tt.global_position, 1.1)


# ================================================================== A4) Kūsakin Bōheki: havadaki altın toz koruma duvarı
## Kanon (Rasa, Air Gold Dust Protective Wall): havaya kaldırılan altın tozu bir anda önünde kalın, kıvrık bir duvara dönüşür;
## Gaara'nın Sand Hail kürelerini bile durdurur. Duvar yerden değil havadan toplanır (taneler yukarıdan iner), 5 sn ayakta kalır,
## değen mermileri yutar, sonra yukarıdan aşağı dağılır.
static func kusakin_boheki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.5)
	var d = pj.fwd(c, t)
	var at = pj.gp(c.global_position + d * 2.6)
	var wall = Node3D.new()
	# ref: kalın, düz yüzlü, kenarları tozlu duvar (sivri kristal değil): dikey profil, hafif öne yatık tepe
	var prof = [Vector2(0.0, -0.3), Vector2(0.15, 0.8), Vector2(0.2, 1.8), Vector2(0.15, 2.8), Vector2(0.0, 3.5), Vector2(-0.2, 3.8)]
	var thick = [1.2, 1.1, 1.0, 0.9, 0.7, 0.4]
	var body = JitonLib.gi(JitonLib.curl_mesh(5.6, prof, thick, 12, 33, 0.25), JitonLib.gold_mat(0.05, 0.6))
	wall.add_child(body)
	for k in 5:
		var lm = JitonLib.gi(JitonLib.lump_mesh(1.0, 110 + k, 0.32, 9, 6), JitonLib.gold_mat(0.04, 0.4))
		lm.position = Vector3(lerpf(-2.3, 2.3, k / 4.0), randf_range(0.0, 0.4), randf_range(-0.2, 0.3))
		lm.scale = Vector3(randf_range(0.6, 0.9), randf_range(0.4, 0.6), randf_range(0.5, 0.7))
		wall.add_child(lm)
	JitonLib.put(pj, wall, at)
	wall.rotation.y = atan2(d.x, d.z)
	JitonLib.cloud(pj, at + Vector3.UP * 4.2, 1.5, 26, 0.5, true)
	JitonLib.grains(pj, at + Vector3.UP * 4.6, 170, {"gold": true, "r": 2.6, "dir": Vector3.DOWN, "spread": 6.0, "vmin": 6.0, "vmax": 11.0, "g": 8.0, "life": 0.45, "size": 0.09})
	body.set_instance_shader_parameter("tail", 1.2)
	var tw = body.create_tween()
	tw.tween_method(JitonLib.pf(body, "tail"), 1.2, -0.3, 0.26).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)   # yukarıdan aşağı perde
	tw.tween_method(JitonLib.pf(body, "parla"), 0.9, 0.0, 0.35)
	body.scale = Vector3(1.0, 1.0, 2.3)
	var sk = body.create_tween()
	sk.tween_interval(0.20)
	sk.tween_property(body, "scale", Vector3.ONE, 0.14).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)   # iki yüz tek yüze basılır
	for n in wall.get_children():
		if n != body:
			var hs = n.scale
			n.scale = Vector3(0.01, 0.01, 0.01)
			var nt = n.create_tween()
			nt.tween_interval(0.24)
			nt.tween_property(n, "scale", hs, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var glint = JitonLib.grains(pj, Vector3.UP * 1.8, 30, {"loop": true, "parent": wall, "gold": true, "kind": 2, "r": 2.4, "vmin": 0.1, "vmax": 0.5, "g": 0.0, "life": 0.5, "size": 0.25})
	var glint_kutu := [glint]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var wall_kutu := [wall]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(5.0, 1.0 / 30.0, func(_i, _k):
		var glint_can = VFX.canli(glint_kutu)
		var wall_can = VFX.canli(wall_kutu)
		if not is_instance_valid(wall_can):
			return
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(p) and p.get("shooter") != c:
				var lp = wall_can.to_local(p.global_position)
				if absf(lp.x) < 3.0 and lp.y > -0.5 and lp.y < 4.0 and absf(lp.z) < 1.2:
					JitonLib.grains(pj, p.global_position, 22, {"gold": true, "r": 0.3, "spread": 180.0, "vmin": 1.0, "vmax": 3.5, "g": 8.0, "life": 0.5, "size": 0.08})
					p.queue_free(),
		func():
			var glint_can = VFX.canli(glint_kutu)
			var wall_can = VFX.canli(wall_kutu)
			if is_instance_valid(glint_can):
				glint_can.emitting = false
			if is_instance_valid(wall_can):
				JitonLib.grains(pj, wall_can.global_position + Vector3.UP * 2.0, 140, {"gold": true, "r": 2.5, "dir": Vector3.DOWN, "spread": 40.0, "vmin": 0.5, "vmax": 2.0, "g": 9.0, "life": 0.9, "size": 0.1})
				var ft = wall_can.create_tween()
				ft.tween_method(_melt(wall_can), 0.0, 1.0, 0.5)
				ft.tween_callback(wall_can.queue_free))
	Sfx.play("earth", at, 0.7)


# ================================================================== A5) Sakin no Yoroi: altın tozu zırhı
## Rasa tarzı (ağır savunma): gövdeye, omuzlara ve önkollara yassı altın plakalar oturur. Hasar indirimi değil KALKAN: plakalar
## gelen hasarı emer (canın %30'u kadar), emilecek pay bitince "kırılır" ve dökülür. Altın ağırdır: zırh varken biraz yavaşsın.
static func sakin_no_yoroi(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	var dur = 20.0
	var bname = "sakin_no_yoroi"
	var root = JitonLib.yuva(pj, c, "Chest", dur)
	var plates = []
	for k in 8:   # göğüste ve sırtta üst üste binen dört sıra yay plaka: üstteki en son oturur
		var on = 0.0 if k % 2 == 0 else PI
		var sira = k / 2
		var pl = JitonLib.gi(JitonLib.plaka_mesh(on, 2.35 - sira * 0.10, 0.225 - sira * 0.012, 0.185 - sira * 0.006, 0.155, 0.028), JitonLib.gold_mat(0.006))
		pl.position = Vector3(0, 1.34 - sira * 0.105, 0.0)
		pl.rotation.x = (0.10 if on == 0.0 else -0.10)
		root.add_child(pl)
		plates.append([pl, (3 - sira) * 0.075])
	for sx in [-1.0, 1.0]:   # omuz kapakları: iki katlı
		for kat in 2:
			var sh = JitonLib.gi(JitonLib.plaka_mesh(sx * PI * 0.5, 2.5, 0.115 + kat * 0.012, 0.12 + kat * 0.010, 0.10, 0.026), JitonLib.gold_mat(0.006))
			sh.position = Vector3(sx * 0.135, 1.43 - kat * 0.075, -0.01)
			sh.rotation.z = -sx * 0.45
			root.add_child(sh)
			plates.append([sh, 0.34 + kat * 0.03])
	var sirali = []
	for q in plates:
		var pl: MeshInstance3D = q[0]
		var y1 = pl.position.y
		pl.position.y = y1 + 0.75
		pl.set_instance_shader_parameter("melt", 1.0)
		var pt = pl.create_tween()
		pt.tween_interval(float(q[1]))
		pt.tween_method(JitonLib.pf(pl, "melt"), 0.7, 0.0, 0.05)
		pt.tween_property(pl, "position:y", y1, 0.12).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		pt.tween_method(JitonLib.pf(pl, "parla"), 0.8, 0.0, 0.25)
		sirali.append(pl)
	plates = sirali
	pj.after(0.46, func(): JitonLib.agirlik(pj, c, 0.75, 0.14))   # ağırlık oturur: omuz ve diz çöker
	pj.after(0.85, func(): JitonLib.agirlik(pj, c, 0.0, 0.45))
	JitonLib.grains(pj, c.global_position + Vector3.UP * 1.0, 90, {"gold": true, "shell": true, "r": 1.4, "vmin": 0.0, "vmax": 0.2, "g": 0.0, "radial": -6.0, "life": 0.3, "size": 0.08})
	_buff(c, bname, dur, {"speed": -0.1})
	Combat.set_shield(c, bname, float(c.get("max_hp") if c.get("max_hp") != null else 300.0) * 0.3)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var root_kutu := [root]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(dur, 0.25, func(_i, _k):
		var root_can = VFX.canli(root_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		if not is_instance_valid(root_can) or not pj.live(c_can):
			return
		var sh: Dictionary = c_can.get_meta("shields", {}).get(bname, {})
		var frac = float(sh.get("hp", 0.0)) / maxf(1.0, float(sh.get("max", 1.0)))
		var keep = int(ceil(frac * plates.size()))
		for i in plates.size():   # kalkan eridikçe plakalar teker teker dökülür
			var pl = plates[i]
			if i >= keep and is_instance_valid(pl) and pl.visible:
				pl.visible = false
				JitonLib.grains(pj, pl.global_position, 16, {"gold": true, "r": 0.1, "dir": Vector3.DOWN, "spread": 60.0, "vmin": 0.5, "vmax": 2.0, "g": 9.0, "life": 0.5, "size": 0.07})
		if keep <= 0 or _gone_buff(c_can, bname):
			if c_can is Player:
				Buffs.remove(bname)
			elif "buffs" in c_can:
				(c_can.buffs as Dictionary).erase(bname)
			root_can.queue_free(), Callable())
	Sfx.play("clink", c.global_position, 0.7)


# ================================================================== A6) Sakin Bunshin: altın tozu klonu
## Rasa tarzı: ayağının dibinden altın toz sütunu dönerek yükselir, içinden altın kaplı bir klon çıkar (oyunun klon sistemi:
## düşmanlar ona yönelir). Klon bozulunca ağır altın tozu yığılır, yakındaki düşmanların ayaklarını gömer (kısa bağ + yavaşlık).
static func sakin_bunshin(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.5)
	var at = c.global_position + c.global_transform.basis.x * 2.4
	var g = pj.gp(at)
	var col = JitonLib.gi(JitonLib.tube_mesh([Vector3.ZERO, Vector3(0.12, 0.7, 0.0), Vector3(-0.08, 1.3, 0.06), Vector3(0.0, 1.9, 0.0)], [0.62, 0.52, 0.46, 0.34], 9, 0.3, 160), JitonLib.gold_mat(0.03, 3.0))
	JitonLib.put(pj, col, g)
	col.scale = Vector3(1, 0.05, 1)
	var ct = col.create_tween()
	ct.tween_property(col, "scale", Vector3.ONE, 0.18).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	ct.parallel().tween_property(col, "rotation:y", PI * 1.5, 0.45)
	ct.tween_method(JitonLib.pf(col, "reach"), 1.15, -0.15, 0.42).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)   # yukarıdan açılır: önce yüz
	ct.tween_callback(col.queue_free)
	var hp2 = []
	var hy2 = []
	var hg2 = []
	for i in 33:
		var a = TAU * i / 32.0
		hp2.append(Vector3(sin(a) * 0.55, 0.12 + 0.04 * sin(a * 3.0), cos(a) * 0.55))
		hy2.append(Vector3(sin(a), 0.5, cos(a)))
		hg2.append(0.16 + 0.05 * sin(a * 2.0 + 1.0))
	var son = JitonLib.gi(JitonLib.kusak_mesh(hp2, hy2, hg2, 0.10), JitonLib.gold_mat(0.010, 2.0))
	JitonLib.put(pj, son, g)
	JitonLib.grow_in(son, 0.35, 0.35)
	son.create_tween().tween_property(son, "rotation:y", 9.0, 2.4)
	JitonLib.crumble(son, 1.8, 0.6)
	JitonLib.grains(pj, g + Vector3.UP * 0.1, 80, {"gold": true, "r": 0.9, "dir": Vector3.UP, "spread": 15.0, "vmin": 2.5, "vmax": 5.0, "g": 3.0, "radial": -1.5, "life": 0.6, "size": 0.08})
	var dec = pj.decoy(c, at, 12.0, func(p: Vector3):
		if not is_instance_valid(pj) or not pj.is_inside_tree():
			return   # oyun kapanırken bozulan klon
		var heap = JitonLib.gi(JitonLib.lump_mesh(1.0, 161, 0.35, 10, 7), JitonLib.gold_mat(0.04, 0.4))
		JitonLib.put(pj, heap, pj.gp(p))
		heap.scale = Vector3(0.5, 1.0, 0.5)
		var ht = heap.create_tween()
		ht.tween_property(heap, "scale", Vector3(1.4, 0.35, 1.4), 0.25).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		ht.tween_interval(1.0)
		ht.tween_method(_melt(heap), 0.0, 1.0, 0.5)
		ht.tween_callback(heap.queue_free)
		JitonLib.grains(pj, p + Vector3.UP, 120, {"gold": true, "r": 0.7, "dir": Vector3.UP, "spread": 70.0, "vmin": 2.0, "vmax": 6.0, "g": 10.0, "life": 0.9, "size": 0.09})
		JitonLib.patch(pj, p, 3.0, 1, 3.0, 0.2)
		for e in pj.enemies_near(c, p, 4.0):
			pj.st(e, "bind", 1.5)
			pj.st(e, "slow", 3.0))
	if dec != null:
		var w = weakref(dec)
		pj.after(0.05, func():
			var x = w.get_ref()
			if x != null and is_instance_valid(x) and x.get("model") != null:
				var gm = JitonLib.gold_mat(0.02, 0.6)
				for mi in (x.model as Node).find_children("*", "MeshInstance3D", true, false):
					mi.material_overlay = gm)   # altın kaplı klon (kendi altın gövde shader'ı)
	Sfx.play("earth", g, 1.2)


# ================================================================== A7) Sakin Senpū: altın tozu kasırgası
## Rasa tarzı: çevresinde yerden kalkan altın toz, bel hizasında dönen kalın bir halkaya dönüşür, üç tur döner ve dışa doğru
## patlayarak yakındakileri savurur. Dönerken içine giren mermileri de tanelere çevirir.
static func sakin_senpu(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 1.1)
	var ring = Node3D.new()
	var egim = [Vector3(0.24, 0, 0.05), Vector3(-0.10, 0, 0.30), Vector3(0.06, 0, -0.34)]
	for k in 3:
		var pts = []
		var yz = []
		var gen = []
		for i in 49:
			var a = i * TAU / 48.0
			var rr = 1.55 + 0.48 * k
			pts.append(Vector3(cos(a) * rr, 0.05 * sin(a * 3.0 + k), sin(a) * rr))
			yz.append(Vector3(cos(a), 0.35 - k * 0.2, sin(a)))
			gen.append((0.44 - k * 0.07) * (0.72 + 0.28 * sin(a * 2.0 + k * 1.7)))
		var tas = Node3D.new()
		tas.position.y = 1.0 + (k - 1) * 0.16
		tas.rotation = egim[k]
		ring.add_child(tas)
		var band = JitonLib.gi(JitonLib.kusak_mesh(pts, yz, gen, 0.10), JitonLib.gold_mat(0.018, 1.5))
		tas.add_child(band)
		JitonLib.grow_in(band, 0.22, k * 0.05)
		band.create_tween().tween_property(band, "rotation:y", (5.0 + k * 2.5) * (1.0 if k != 1 else -1.0), 1.3)   # her halka kendi hızında
	JitonLib.grains(pj, Vector3.UP * 1.0, 34, {"loop": true, "parent": ring, "gold": true, "kind": 1, "shell": true, "r": 2.6, "spread": 25.0, "dir": Vector3.UP, "vmin": 0.2, "vmax": 1.0, "g": 2.0, "radial": 22.0, "swirl": 14.0, "life": 0.45, "size": 0.16})
	pj.attach(c, ring, 1.3, Vector3.ZERO, 0)
	ring.scale = Vector3(0.4, 1.0, 0.4)
	var tw = ring.create_tween()
	tw.tween_property(ring, "scale", Vector3.ONE, 0.25)
	tw.parallel().tween_property(ring, "rotation:y", TAU * 3.0, 1.05).as_relative()
	tw.tween_property(ring, "scale", Vector3(2.2, 0.5, 2.2), 0.15).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_method(_melt(ring), 0.0, 1.0, 0.2)
	var spray = JitonLib.grains(pj, Vector3.UP * 1.0, 90, {"loop": true, "parent": ring, "gold": true, "r": 2.6, "dir": Vector3.UP, "spread": 60.0, "vmin": 1.0, "vmax": 3.0, "g": 4.0, "life": 0.5, "size": 0.08})
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(1.05, 1.0 / 20.0, func(_i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not pj.live(c_can):
			return
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(p) and p.get("shooter") != c_can and p.global_position.distance_to(c_can.global_position + Vector3.UP) < 3.2:
				JitonLib.grains(pj, p.global_position, 14, {"gold": true, "r": 0.2, "spread": 180.0, "vmin": 1.0, "vmax": 3.0, "g": 8.0, "life": 0.4, "size": 0.07})
				p.queue_free(), Callable())
	pj.after(1.1, func():
		if is_instance_valid(spray):
			spray.emitting = false
		if not pj.live(c):
			return
		var o = c.global_position + Vector3.UP
		pj.hit(c, o, 4.2, pj.inf(c, "sakin_senpu", 1.8, {"knock": 14.0, "launch": 3.0, "kind": "heavy", "element": "jiton", "hitstop": 0.08}))
		JitonLib.grains(pj, o, 200, {"gold": true, "r": 2.5, "spread": 180.0, "vmin": 6.0, "vmax": 13.0, "g": 6.0, "damp": 2.0, "life": 0.8, "size": 0.09})
		JitonLib.patch(pj, c.global_position, 4.5, 1, 3.0, 0.15)
		pj.shake(0.6)
		Sfx.play("whoosh", o, 0.6))
	Sfx.play("earth", c.global_position, 1.0)


# ================================================================== A8) Sakin Yari: altın mızrak sırası
## Rasa tarzı: atanın önünden hedefe doğru yerde altın toz çizgisi koşar; her yarım metrede yerden yassı, uçları tırtıklı altın
## mızraklar çapraz fışkırır (önce kısa, hedefe yaklaştıkça uzun); hedefin altında en büyük üçlü demet. Mızraklar bir an asılı
## kalır, sonra taneli dağılır.
static func sakin_yari(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 22.0)
	var d = pj.fwd(c, tt)
	var side = d.cross(Vector3.UP).normalized()
	var start = c.global_position + d * 1.5
	var L = clampf(c.global_position.distance_to(tt.global_position) + 1.5 if tt else 14.0, 6.0, 20.0)
	var bl = JitonLib.blade_mesh(1.0, 0.62, 0.09, 180, 0.08)
	var struck = []
	var n = int(L / 1.1)
	for k in n:
		pj.after(0.05 + k * 0.05, func():
			if not pj.live(c):
				return
			var u = float(k) / maxf(1.0, n - 1)
			var p = pj.gp(start + d * (k * 1.1) + side * randf_range(-0.5, 0.5))
			var cnt = 1 if u < 0.85 else 3
			for j in cnt:
				var kay = 0.0 if cnt == 1 else (j - 1) * 0.62
				var boy = lerpf(1.2, 3.6, u) * randf_range(0.9, 1.1) * (1.0 if j == 1 or cnt == 1 else 0.8)
				var sp = JitonLib.gi(bl, JitonLib.gold_mat(0.020, 0.3))
				JitonLib.put(pj, sp, p + side * kay - Vector3.UP * 0.2)
				# geniş yüz hedefe bakar (X yanda, Z ileri); önce dik çıkar, sonra domino gibi öne yatar
				var diz = func(eg: float):
					if is_instance_valid(sp):
						var y = (Vector3.UP + d * eg + side * kay * 0.25).normalized()
						sp.global_basis = Basis(side, y, side.cross(y).normalized()).orthonormalized() * Basis.from_scale(Vector3(1.0, boy, 1.0))
				diz.call(-0.12)
				sp.create_tween().tween_method(diz, -0.12, 0.62, 0.30).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
				JitonLib.grow_in(sp, 0.09)
				JitonLib.crumble(sp, 0.55, 0.3)
			JitonLib.grains(pj, p + Vector3.UP * 0.1, 18, {"gold": true, "r": 0.4, "dir": Vector3.UP, "spread": 45.0, "vmin": 2.0, "vmax": 5.0, "g": 10.0, "life": 0.5, "size": 0.08})
			for e in pj.hit(c, p + Vector3.UP * 1.0, 1.6, pj.inf(c, "sakin_yari", 2.0, {"knock": 6.0, "launch": 5.0, "kind": "heavy", "element": "jiton", "bleed": 2.0}), struck):
				struck.append(e)
			if k % 3 == 0:
				Sfx.play("clink", p, 1.1))
	JitonLib.patch(pj, start + d * L * 0.5, L * 0.5, 1, 2.6, 0.5)
	Sfx.play("earth", start, 0.9)


# ================================================================== A9) Sakin Tsuchi: altın tozu balyozu
## Rasa tarzı (ağır, ezici): atanın üstünde altın toz toplanıp kalın saplı, köşeli başlı dev bir balyoza dönüşür; balyoz geri
## kalkar, sonra hedefin üstüne iner — yer çöker, altın tabaka ve fırlayan topaklar; sap kırılıp tozlaşır.
static func sakin_tsuchi(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 20.0)
	var d = pj.fwd(c, tt)
	var at = pj.gp(tt.global_position if tt else c.global_position + d * 8.0)
	var piv = Node3D.new()   # atanın yerinde, hedefe bakan (yerel -Z = d)
	var arm = Node3D.new()   # menteşe: rotation.x > 0 geri kalkık, -PI/2 öne yatmış (sap +Y)
	piv.add_child(arm)
	var shaft = JitonLib.gi(JitonLib.prizma_mesh([[0.0, 0.17], [0.4, 0.24], [0.9, 0.19], [6.2, 0.21], [6.6, 0.30]], 8), JitonLib.gold_mat(0.025, 0.4))
	arm.add_child(shaft)
	var head = JitonLib.gi(JitonLib.prizma_mesh([[-1.75, 1.02], [-1.55, 1.22], [-1.0, 1.22], [-0.85, 1.02], [0.85, 1.02], [1.0, 1.22], [1.55, 1.22], [1.75, 1.02]], 8, 0.5), JitonLib.gold_mat(0.045))
	head.position = Vector3(0, 7.4, 0)
	head.rotation.x = PI * 0.5   # iki düz yüz vuruş yönünde
	arm.add_child(head)
	JitonLib.grains(pj, Vector3(0, 7.6, 1.6), 120, {"loop": true, "parent": arm, "gold": true, "r": 1.0, "spread": 180.0, "vmin": 0.2, "vmax": 1.2, "g": 3.0, "life": 0.7, "size": 0.11})
	JitonLib.grains(pj, Vector3(0, 7.6, 1.6), 26, {"loop": true, "parent": arm, "gold": true, "kind": 1, "r": 0.9, "spread": 180.0, "vmin": 0.1, "vmax": 0.8, "g": 4.0, "life": 0.6, "size": 0.26})
	JitonLib.put(pj, piv, pj.gp(c.global_position - d * 0.5))
	piv.rotation.y = atan2(-d.x, -d.z)
	arm.rotation.x = 0.5
	piv.scale = Vector3.ONE * 0.1
	JitonLib.gather(pj, c.global_position + Vector3.UP * 5.0, 3.0, 120, 0.4, true)
	var tw = piv.create_tween()
	tw.tween_property(piv, "scale", Vector3.ONE * (at.distance_to(c.global_position) + 1.0) / 7.5, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(0.15)
	tw.tween_property(arm, "rotation:x", -PI * 0.5, 0.28).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(func():
		pj.hit(c, at + Vector3.UP, 3.6, pj.inf(c, "sakin_tsuchi", 3.0, {"knock": 12.0, "kind": "heavy", "element": "jiton", "hitstop": 0.14, "pierce_guard": true}))
		JitonLib.patch(pj, at, 5.0, 1, 3.6, 0.12)
		JitonLib.shards(pj, at + Vector3.UP * 0.3, 10, 0.35, 9.0, true, 1.0, 1.1)
		JitonLib.grains(pj, at + Vector3.UP * 0.4, 220, {"gold": true, "r": 2.0, "dir": Vector3.UP, "spread": 75.0, "vmin": 5.0, "vmax": 12.0, "g": 12.0, "life": 1.0, "size": 0.11})
		pj.shake(1.0)
		Sfx.play("boom", at, 0.6))
	tw.tween_interval(0.5)
	tw.tween_method(_melt(piv), 0.0, 1.0, 0.6)
	tw.tween_callback(piv.queue_free)
	Sfx.play("earth", c.global_position, 0.6)


# ================================================================== A10) Sakin Omori: altın tozu ağırlığı
## Rasa tarzı: hedefin üstünde altın toz bulutu toplanır ve sağanak halinde üstüne yağar; taneler giysisine, omuzlarına yapışır
## (omuzda ve sırtta altın kabuk). Altın ağırdır: 6 sn boyunca çok yavaş.
static func sakin_omori(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 24.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Ağırlaştırılacak hedef yok", Color(1, 0.7, 0.5))
		return
	var top = tt.global_position + Vector3.UP * 4.5
	JitonLib.gather(pj, top, 2.2, 90, 0.4, true)
	var rain = JitonLib.grains(pj, top, 160, {"loop": true, "gold": true, "r": 1.0, "dir": Vector3.DOWN, "spread": 12.0, "vmin": 5.0, "vmax": 8.0, "g": 6.0, "life": 0.7, "size": 0.08})
	pj.after(0.9, func():
		if is_instance_valid(rain):
			rain.emitting = false
			JitonLib.kill(pj, 1.0, rain))
	var wt = weakref(tt)
	pj.after(0.5, func():
		var x = wt.get_ref()
		if x == null or not pj.live(x):
			return
		var crust = JitonLib.yuva(pj, x, "Chest", 6.0)
		for k in 9:   # iki omuz + ense: üç kademede kabarır
			var yan = [-1.0, 1.0, 0.0][k % 3]
			var kd = k / 3
			var lm = JitonLib.gi(JitonLib.lump_mesh(1.0, 200 + k % 6, 0.35, 7, 5), JitonLib.gold_mat(0.010, 0.2))
			lm.position = Vector3(yan * (0.155 + kd * 0.02), 1.42 + kd * 0.035 - (0.02 if yan == 0.0 else 0.0), -0.02 - (0.10 if yan == 0.0 else 0.0) + (kd - 1) * 0.05)
			var bo = Vector3(0.10 - kd * 0.018, 0.045, 0.10 - kd * 0.015)
			lm.scale = Vector3(0.01, 0.01, 0.01)
			crust.add_child(lm)
			var lt = lm.create_tween()
			lt.tween_interval(kd * 0.28)
			lt.tween_property(lm, "scale", bo, 0.14).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			lt.tween_property(lm, "scale", bo * Vector3(1.15, 0.85, 1.15), 0.3)
		for kd in 3:   # her birikişte dizler bir kademe daha bükülür
			pj.after(0.08 + kd * 0.28, func(): JitonLib.agirlik(pj, x, 0.33 * (kd + 1), 0.14))
		pj.after(5.4, func(): JitonLib.agirlik(pj, x, 0.0, 0.5))
		var cw = crust.create_tween()
		cw.tween_interval(5.5)
		cw.tween_method(_melt(crust), 0.0, 1.0, 0.45)
		pj.hit(c, x.global_position + Vector3.UP, 1.2, pj.inf(c, "sakin_omori", 0.5, {"knock": 0.0, "kind": "light", "element": "jiton"}))
		pj.st(x, "slow", 7.0)
		Combat.popup_text(x.global_position + Vector3.UP * 2.4, "Ağırlaştı!", Color(1.0, 0.85, 0.35)))
	Sfx.play("earth", top, 1.3)


## Altın ejder başı (-Z ileri): çekik burun, kalkık çene, koyu göz oyukları, kısa keskin kaş, geriye iki boynuz, diş sıraları
static func _ejder_basi() -> Node3D:
	var r = Node3D.new()
	var gm = JitonLib.gold_mat(0.035, 0.3)
	var gi2 = JitonLib.gold_mat(0.014)
	# kafatası + burun: arkadan öne kesitler [z, yarı en, yarı boy, y]
	var kes = [[1.5, 0.52, 0.52, 0.0], [0.9, 0.86, 0.72, 0.06], [0.2, 0.92, 0.70, 0.12], [-0.5, 0.66, 0.46, 0.06], [-1.2, 0.50, 0.34, 0.0], [-1.8, 0.52, 0.34, 0.04], [-2.2, 0.36, 0.24, 0.0]]
	var alt_k = [[0.7, 0.62, 0.26, -0.50], [0.0, 0.62, 0.22, -0.72], [-0.7, 0.44, 0.17, -0.86], [-1.3, 0.34, 0.15, -0.92], [-1.75, 0.24, 0.12, -0.86]]
	for q in [kes, alt_k]:
		var rings = []
		var us = []
		for e in q:
			var ring = PackedVector3Array()
			for k in 20:
				var a = TAU * k / 20.0
				var ka = cos(a)
				var sa = sin(a)
				# yanlar köşeli, alt yüz yassı
				ring.append(Vector3(signf(ka) * pow(absf(ka), 0.75) * float(e[1]), float(e[3]) + signf(sa) * pow(absf(sa), 0.85) * float(e[2]) * (1.0 if sa > 0.0 else 0.62), float(e[0])))
			rings.append(ring)
			us.append(0.5)
		var z0 = q[0]
		var z1 = q[q.size() - 1]
		r.add_child(JitonLib.gi(JitonLib.kapali_mesh(rings, us, Vector3(0, float(z0[3]), float(z0[0]) + 0.1), Vector3(0, float(z1[3]), float(z1[0]) - 0.12)), gm))
	for sx in [-1.0, 1.0]:
		var oy = JitonLib.gi(JitonLib.lump_mesh(1.0, 216, 0.08, 9, 7), JitonLib.iron_mat(0.0))   # koyu göz oyuğu
		oy.position = Vector3(sx * 0.70, 0.34, -0.12)
		oy.scale = Vector3(0.20, 0.17, 0.34)
		oy.rotation = Vector3(0.0, sx * 0.30, 0.0)
		r.add_child(oy)
		var kas = JitonLib.gi(JitonLib.spike_mesh(1.0, 1.0, 4, 0.05, 217, 0.40), gi2)   # kısa keskin kaş: burundan şakağa
		kas.transform = Transform3D(_by(Vector3(sx * 0.42, 0.42, 1.0)) * Basis.from_scale(Vector3(0.17, 1.05, 0.13)), Vector3(sx * 0.50, 0.46, -0.52))
		r.add_child(kas)
		var bz = JitonLib.gi(JitonLib.tube_mesh([Vector3.ZERO, Vector3(sx * 0.22, 0.45, 0.65), Vector3(sx * 0.30, 0.62, 1.45), Vector3(sx * 0.18, 1.05, 2.15)], [0.20, 0.16, 0.10, 0.02], 7, 0.06, 218), gi2)
		bz.position = Vector3(sx * 0.42, 0.62, 0.55)
		r.add_child(bz)
		for k in 3:   # yanak dikenleri
			var yd = JitonLib.gi(JitonLib.spike_mesh(1.0, 1.0, 4, 0.1, 219, 0.35), gi2)
			yd.transform = Transform3D(_by(Vector3(sx * (0.9 - k * 0.15), 0.15 - k * 0.35, 1.0)) * Basis.from_scale(Vector3(0.15, 0.85 - k * 0.12, 0.15)), Vector3(sx * 0.72, 0.05 - k * 0.25, 0.75))
			r.add_child(yd)
		for k in 5:   # dişler
			var ds = JitonLib.gi(JitonLib.spike_mesh(1.0, 1.0, 4, 0.05, 220, 0.4), JitonLib.gold_mat(0.0))
			var zz = -0.55 - k * 0.34
			ds.transform = Transform3D(Basis.from_scale(Vector3(0.07, -(0.34 if k == 3 else 0.22), 0.07)), Vector3(sx * lerpf(0.52, 0.30, k / 4.0), -0.12, zz))
			r.add_child(ds)
	return r


# ================================================================== A11) Sakin Ryūjin: altın tozu ejderi (A)
## Rasa tarzının büyük dalgalarından: yerden kalın bir altın gövde kıvrılarak yükselir; başı topaktan yontulmuş, ağzı açık,
## yelesi tırtıklı altın kıymıklar. Ejder bir an havada kıvrılır, sonra hedefe dalar — çarptığı yerde altın patlaması; gövde
## kuyruğundan başına doğru çekilip dağılır.
static func sakin_ryujin(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.3)
	var tt = pj.tg(c, t, 30.0)
	var d = pj.fwd(c, tt)
	var side = d.cross(Vector3.UP).normalized()
	var a = pj.gp(c.global_position + d * 3.5 + side * 3.0)   # atanın yanında ama kamerayı kapatmayacak kadar önde
	var b = (tt.global_position if tt else c.global_position + d * 18.0) + Vector3.UP * 0.8
	var top = a.lerp(b, 0.45) + Vector3.UP * 9.0 + side * 2.0
	var pts = []
	var rad = []
	var n = 20
	for i in n:
		var u = float(i) / (n - 1)
		pts.append(a.lerp(top, u) + side * sin(u * TAU * 1.2) * 1.8 * (1.0 - u) + Vector3.UP * sin(u * PI) * 1.5 - a)
	var tepe_i = n
	var son_p: Vector3 = a + pts[n - 1]
	var bas_y = ((pts[n - 1] - pts[n - 2]) as Vector3).normalized()
	for i in range(1, 11):   # tepeden hedefe dalan boyun
		var u = i / 10.0
		var ara_n = son_p + bas_y * 3.0
		pts.append(son_p.lerp(ara_n, u).lerp(ara_n.lerp(b, u), u) - a)
	for i in pts.size():
		var u = float(i) / (pts.size() - 1)
		rad.append(lerpf(0.78, 0.52, u) * (1.0 + 0.07 * sin(u * 30.0)))
	var body = JitonLib.gi(JitonLib.tube_mesh(pts, rad, 9, 0.12, 210), JitonLib.gold_mat(0.05, 2.5))
	JitonLib.put(pj, body, a)
	var hat = JitonLib._sik(pts, 4)
	var uz = [0.0]
	for i in range(1, hat.size()):
		uz.append(uz[i - 1] + (hat[i] - hat[i - 1]).length())
	var tum: float = uz[uz.size() - 1]
	var u_tepe: float = uz[(tepe_i - 1) * 4] / tum
	var head = _ejder_basi()
	JitonLib.put(pj, head, a)
	head.scale = Vector3.ONE * 0.05
	# sırt yelesi: baş geçtikçe gövdeden kalkan kısa plakalar
	var yele = []
	for k in 16:
		var u = 0.12 + k * 0.05
		var ix = 1
		while ix < uz.size() - 2 and uz[ix] / tum < u:
			ix += 1
		var tg = (hat[ix + 1] - hat[ix - 1]).normalized()
		var ust = (Vector3.UP - tg * tg.y)
		if ust.length() < 0.25:
			ust = -d - tg * tg.dot(-d)
		var dv = (ust.normalized() - tg * 0.7).normalized()
		var yp = JitonLib.gi(JitonLib.spike_mesh(1.0, 1.0, 4, 0.1, 215 + k % 3, 0.35), JitonLib.gold_mat(0.02))
		JitonLib.put(pj, yp, a + hat[ix] + ust.normalized() * 0.42)
		var bz = _by(dv)
		yp.global_basis = bz * Basis.from_scale(Vector3(0.22, 0.95, 0.22))
		yp.visible = false
		yele.append([u, yp])
	var konum = func(v: float):
		if is_instance_valid(body):
			body.set_instance_shader_parameter("reach", v)
		for q in yele:
			if is_instance_valid(q[1]) and not q[1].visible and v > float(q[0]) + 0.02:
				q[1].visible = true
				JitonLib.grow_in(q[1], 0.10)
		if not is_instance_valid(head):
			return
		var ix = 1
		while ix < uz.size() - 2 and uz[ix] / tum < v:
			ix += 1
		var f = clampf((v * tum - uz[ix - 1]) / maxf(0.001, uz[ix] - uz[ix - 1]), 0.0, 1.0)
		head.global_position = a + (hat[ix - 1] as Vector3).lerp(hat[ix], f)
		var yon = (hat[mini(ix + 1, hat.size() - 1)] - hat[ix - 1]).normalized()
		var sc = head.scale
		head.look_at(head.global_position + yon, Vector3.UP if absf(yon.y) < 0.95 else -d)
		head.scale = sc
	konum.call(0.0)
	var ht = head.create_tween()
	ht.tween_method(konum, 0.0, u_tepe, 0.60).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	ht.parallel().tween_property(head, "scale", Vector3.ONE * 0.95, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	ht.tween_method(konum, u_tepe, u_tepe + 0.03, 0.25)
	ht.tween_method(konum, u_tepe + 0.03, 1.0, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	ht.tween_callback(func():
		pj.hit(c, b, 4.2, pj.inf(c, "sakin_ryujin", 3.6, {"knock": 15.0, "launch": 5.0, "kind": "heavy", "element": "jiton", "hitstop": 0.14}))
		var g0 = pj.gp(b)
		JitonLib.patch(pj, g0, 6.0, 1, 4.0, 0.15)
		JitonLib.shards(pj, b, 12, 0.4, 10.0, true, 1.0, 1.2)
		JitonLib.grains(pj, b, 230, {"gold": true, "r": 1.5, "spread": 180.0, "vmin": 6.0, "vmax": 14.0, "g": 10.0, "damp": 1.0, "life": 1.1, "size": 0.12})
		JitonLib.grains(pj, b, 50, {"gold": true, "kind": 2, "r": 2.5, "spread": 180.0, "vmin": 2.0, "vmax": 6.0, "g": 0.0, "life": 0.8, "size": 0.32})
		pj.shake(1.1)
		Sfx.play("boom", b, 0.55))
	ht.tween_method(_melt(head), 0.0, 1.0, 0.4)
	ht.tween_callback(head.queue_free)
	var bt = body.create_tween()
	bt.tween_interval(1.25)
	bt.tween_method(func(v: float):
		if is_instance_valid(body):
			body.set_instance_shader_parameter("tail", v)
		for q in yele:
			if is_instance_valid(q[1]) and v > float(q[0]) - 0.02:
				q[1].queue_free(), 0.0, 1.15, 0.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	bt.tween_callback(body.queue_free)
	# boynun dış kavsinden kopan taneler (iç kavis dolu kalır)
	var dis_t = JitonLib.grains(pj, Vector3(0, 0.9, 1.4), 90, {"loop": true, "parent": head, "gold": true, "r": 0.5, "dir": Vector3.UP, "spread": 35.0, "vmin": 1.5, "vmax": 4.0, "g": 5.0, "life": 0.6, "size": 0.11})
	pj.after(1.05, func():
		if is_instance_valid(dis_t):
			dis_t.emitting = false)
	var spray = JitonLib.grains(pj, Vector3.ZERO, 100, {"loop": true, "parent": head, "gold": true, "r": 1.0, "spread": 180.0, "vmin": 0.5, "vmax": 2.0, "g": 5.0, "life": 0.5, "size": 0.1})
	JitonLib.grains(pj, a, 160, {"gold": true, "r": 1.5, "dir": Vector3.UP, "spread": 25.0, "vmin": 5.0, "vmax": 11.0, "g": 8.0, "life": 0.9, "size": 0.1})
	Sfx.play("earth", a, 0.5)


# ================================================================== A12) Sakin Hōkai: altın tozu çığı (A)
## Rasa'nın "devasa dalgalar" tarzının gökten hâli: hedef alanın üstünde altın toz kubbe gibi birikir (alttan bakınca dönen tavan),
## sonra kenarlarından başlayıp çığ gibi çöker; altın sel alanı doldurur, içindekileri ezip gömer (bağ), geriye yayvan altın tepeler kalır.
static func sakin_hokai(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.4)
	var tt = pj.tg(c, t, 30.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 14.0)
	var R = 6.5
	var roof = Node3D.new()
	var ceper = []
	for k in 9:
		var ang = k * TAU / 9.0
		var lm = JitonLib.gi(JitonLib.lump_mesh(1.0, 230 + k % 4, 0.35, 10, 7), JitonLib.gold_mat(0.04, 1.0))
		lm.position = Vector3(cos(ang) * R * 0.62, randf_range(-0.3, 0.3), sin(ang) * R * 0.62)
		lm.scale = Vector3(2.7, 1.1, 2.7)
		roof.add_child(lm)
		ceper.append(lm)
	var core = JitonLib.gi(JitonLib.lump_mesh(1.0, 240, 0.25, 12, 8), JitonLib.gold_mat(0.04, 1.5))
	core.scale = Vector3(R * 0.62, 1.4, R * 0.62)
	roof.add_child(core)
	JitonLib.put(pj, roof, at + Vector3.UP * 11.0)
	roof.scale = Vector3.ONE * 0.1
	var tw = roof.create_tween()
	tw.tween_property(roof, "scale", Vector3.ONE, 0.6).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	roof.create_tween().tween_property(roof, "rotation:y", 1.8, 1.4).as_relative()
	JitonLib.gather(pj, at + Vector3.UP * 11.0, 7.0, 200, 0.6, true)
	# merkez: ağırlaşıp torba gibi sarkar, önce o düşer
	var mk = core.create_tween()
	mk.tween_interval(0.55)
	mk.tween_property(core, "scale", Vector3(R * 0.44, 3.4, R * 0.44), 0.32).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	mk.parallel().tween_property(core, "position:y", -3.2, 0.32).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	mk.tween_property(core, "position:y", -10.6, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	mk.tween_property(core, "scale", Vector3(R * 0.80, 0.9, R * 0.80), 0.16).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	# çeper: ardından, sıra sıra dışa devrilerek iner
	for k in ceper.size():
		var lm: Node3D = ceper[k]
		var ct = lm.create_tween()
		ct.tween_interval(0.86 + (k % 3) * 0.05)
		ct.tween_property(lm, "position", Vector3(lm.position.x * 1.30, -10.5, lm.position.z * 1.30), 0.28).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		ct.parallel().tween_property(lm, "scale", Vector3(2.9, 0.75, 2.9), 0.28)
	tw.tween_interval(0.65)
	tw.tween_callback(func():
		pj.hit(c, at + Vector3.UP, R, pj.inf(c, "sakin_hokai", 3.4, {"knock": 6.0, "kind": "heavy", "element": "jiton", "hitstop": 0.12, "pierce_guard": true}))
		for e in pj.enemies_near(c, at, R):
			pj.st(e, "bind", 1.5)
		JitonLib.patch(pj, at, R + 2.0, 1, 5.0, 0.2)
		for k in 14:
			var ang = k * TAU / 14.0
			JitonLib.grains(pj, at + Vector3(cos(ang), 0.2, sin(ang)) * R * 0.8, 30, {"gold": true, "r": 1.0, "dir": Vector3(cos(ang), 0.5, sin(ang)), "spread": 25.0, "vmin": 5.0, "vmax": 10.0, "g": 12.0, "life": 0.9, "size": 0.12})
		JitonLib.shards(pj, at + Vector3.UP * 0.5, 14, 0.45, 9.0, true, 0.8, 1.2)
		pj.shake(1.3)
		Sfx.play("boom", at, 0.45))
	tw.tween_interval(1.2)
	tw.tween_method(_melt(roof), 0.0, 1.0, 0.8)
	tw.tween_callback(roof.queue_free)
	var fall = JitonLib.grains(pj, Vector3(0, -1.0, 0), 160, {"loop": true, "parent": roof, "gold": true, "r": R * 0.6, "dir": Vector3.DOWN, "spread": 10.0, "vmin": 3.0, "vmax": 6.0, "g": 8.0, "life": 1.0, "size": 0.09})
	pj.after(1.0, func():
		if is_instance_valid(fall):
			fall.emitting = false)
	Sfx.play("earth", c.global_position, 0.5)


# ================================================================== A13) Ōgon Kyūden: altın saray (S)
## Rasa soyunun en büyük tekniği (kanonda Rasa'nın Sakin Taisō'sunun saray ölçeğinde hâli): hedef alanın çevresinde yerden on iki
## altın sütun fışkırır, aralarını kalın altın duvarlar örer, üstünde dönen altın kubbe kapanır — içindekiler kilitlenir. Saray
## üç kez nabız gibi içe sıkışır (her sıkışta hasar), sonra kubbenin tepesinden göğe altın ışık sütunu patlar ve saray çöker.
static func ogon_kyuden(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 2.2)
	var tt = pj.tg(c, t, 32.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 14.0)
	var R = 7.0
	var palace = Node3D.new()
	JitonLib.put(pj, palace, at)
	var pillars = []
	var sut_m = JitonLib.tube_mesh([Vector3.ZERO, Vector3(0, 0.5, 0), Vector3(0, 1.1, 0), Vector3(0, 4.0, 0), Vector3(0, 7.3, 0), Vector3(0, 7.9, 0), Vector3(0, 8.5, 0)], [1.15, 1.05, 0.72, 0.60, 0.66, 1.0, 1.05], 10, 0.05, 250)
	for k in 12:
		var ang = k * TAU / 12.0
		var cift = [0, 3, 1, 4, 2, 5][k % 6]   # karşılıklı iki sütun aynı anda kalkar, çiftler çaprazlama sıralanır
		var pl = JitonLib.gi(sut_m, JitonLib.gold_mat(0.05, 0.3))
		pl.position = Vector3(cos(ang), 0, sin(ang)) * R
		pl.rotation.y = k * 1.1
		palace.add_child(pl)
		pl.scale = Vector3(1, 0.02, 1)
		var pt = pl.create_tween()
		pt.tween_interval(cift * 0.07)
		pt.tween_property(pl, "scale", Vector3.ONE, 0.26).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		pillars.append(pl)
		JitonLib.grains(pj, at + pl.position, 30, {"gold": true, "r": 0.8, "dir": Vector3.UP, "spread": 20.0, "vmin": 6.0, "vmax": 12.0, "g": 10.0, "life": 0.8, "size": 0.1})
	# duvar: sütunlar arasında bir içten bir dıştan geçen kalın altın kuşaklar
	var gw = 2.0 * R * sin(PI / 12.0) + 0.5
	var op = []
	var oy = []
	var og = []
	for i in 13:
		var u = i / 12.0
		op.append(Vector3((u - 0.5) * gw, 0.10 * sin(u * PI * 2.0), 0.34 * sin(u * PI)))
		oy.append(Vector3(0, 0.1, 1.0))
		og.append(1.62)
	var ork = JitonLib.kusak_mesh(op, oy, og, 0.34)
	for k in 12:
		var mid = k * TAU / 12.0 + TAU / 24.0
		var pan = Node3D.new()
		pan.position = Vector3(cos(mid), 0, sin(mid)) * R * 0.955
		pan.rotation.y = atan2(cos(mid), sin(mid))
		palace.add_child(pan)
		for j in 5:
			var ku = JitonLib.gi(ork, JitonLib.gold_mat(0.03))
			ku.position.y = 0.75 + j * 1.48
			if (j + k) % 2 == 1:
				ku.rotation.y = PI   # öbür yandan ve öbür yüzden geçer
			pan.add_child(ku)
			JitonLib.grow_in(ku, 0.16, 0.42 + j * 0.07)
	var dome = JitonLib.gi(JitonLib.lump_mesh(1.0, 280, 0.1, 16, 10), JitonLib.gold_mat(0.05, 2.5))
	dome.position = Vector3(0, 8.0, 0)
	dome.scale = Vector3(0.05, 0.05, 0.05)   # duvar örülmeden görünmez
	palace.add_child(dome)
	var spire = JitonLib.gi(JitonLib.spike_mesh(4.0, 1.4, 6, 0.1, 281, 0.4), JitonLib.gold_mat(0.04, 0.4))
	spire.position = Vector3(0, 8.0, 0)
	spire.scale = Vector3.ONE * 0.05
	palace.add_child(spire)
	var dt = dome.create_tween()
	dt.tween_interval(0.7)
	dt.tween_property(dome, "scale", Vector3(R * 1.05, R * 0.45, R * 1.05), 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	dt.parallel().tween_property(spire, "scale", Vector3.ONE, 0.4)
	dome.create_tween().tween_property(dome, "rotation:y", 2.0, 3.0).as_relative()
	JitonLib.near_fade(palace, 9.0)
	var trapped = []
	pj.after(1.1, func():
		for e in pj.enemies_near(c, at, R):
			trapped.append(weakref(e))
			pj.st(e, "bind", 2.3)
		if c == Game.player and not trapped.is_empty():
			Combat.popup_text(at + Vector3.UP * 9.5, "Ōgon Kyūden!", Color(1.0, 0.85, 0.3)))
	for pulse in 3:
		pj.after(1.4 + pulse * 0.45, func():
			if not is_instance_valid(palace):
				return
			var pw = palace.create_tween()
			pw.tween_property(palace, "scale", Vector3(0.86, 1.0, 0.86), 0.12).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			pw.tween_property(palace, "scale", Vector3.ONE, 0.2)
			pj.hit(c, at + Vector3.UP, R, pj.inf(c, "ogon_kyuden", 1.6, {"knock": 0.0, "kind": "heavy", "element": "jiton", "hitstop": 0.06, "pierce_guard": true}))
			JitonLib.grains(pj, at + Vector3.UP * 2.0, 120, {"gold": true, "shell": true, "r": R * 0.9, "vmin": 0.0, "vmax": 0.2, "g": 0.0, "radial": -30.0, "life": 0.25, "size": 0.12})
			pj.shake(0.6)
			Sfx.play("earth", at, 0.5 + pulse * 0.08))
	pj.after(2.85, func():
		if not is_instance_valid(palace):
			return
		pj.hit(c, at + Vector3.UP, R, pj.inf(c, "ogon_kyuden", 4.5, {"knock": 18.0, "launch": 8.0, "kind": "heavy", "element": "jiton", "hitstop": 0.18, "pierce_guard": true}))
		var beam = JitonLib.gi(JitonLib.tube_mesh([Vector3.ZERO, Vector3(0, 12.0, 0), Vector3(0, 30.0, 0)], [2.2, 1.6, 0.6], 10, 0.1, 290), JitonLib.gold_mat(0.0, 6.0))
		JitonLib.put(pj, beam, at + Vector3.UP * 7.0)
		JitonLib.grow_in(beam, 0.15)
		var bw = beam.create_tween()
		bw.tween_interval(0.5)
		bw.tween_method(_melt(beam), 0.0, 1.0, 0.5)
		bw.tween_callback(beam.queue_free)
		JitonLib.grains(pj, at + Vector3.UP * 8.0, 240, {"gold": true, "r": 2.0, "dir": Vector3.UP, "spread": 30.0, "vmin": 12.0, "vmax": 25.0, "g": 6.0, "life": 1.3, "size": 0.14})
		JitonLib.grains(pj, at + Vector3.UP * 4.0, 80, {"gold": true, "kind": 2, "r": R, "spread": 180.0, "vmin": 1.0, "vmax": 5.0, "g": 0.0, "life": 1.0, "size": 0.4})
		JitonLib.shards(pj, at + Vector3.UP * 3.0, 20, 0.6, 12.0, true, 1.0, 1.4)
		JitonLib.patch(pj, at, R + 3.0, 1, 6.0, 0.25)
		pj.shake(1.6)
		Sfx.play("boom", at, 0.4)
		var cw = palace.create_tween()
		cw.tween_property(palace, "scale", Vector3(1.15, 0.05, 1.15), 0.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		cw.parallel().tween_method(_melt(palace), 0.0, 1.0, 0.6)
		cw.tween_callback(palace.queue_free))
	Sfx.play("earth", at, 0.4)


# ================================================================== A14) Ōgon no Taiyō: altın güneş (S)
## Rasa soyunun son sırrı: atan iki elini göğe kaldırır, çevredeki bütün altın tozu (yerden, havadan) göğe akar ve atanın üstünde
## dönen dev bir altın küreye sıkışır; küre parladıkça çevresinde ışıltı halkaları döner. Sonra güneş hedef alana iner: çarpmada
## ışık patlaması, dev altın kıymıklar her yöne saplanır, geniş alan altınla kaplanır (içindekiler bir an gömülür).
static func ogon_no_taiyo(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 2.4)
	var tt = pj.tg(c, t, 34.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 16.0)
	var sky = c.global_position + Vector3.UP * 14.0
	var dam = JitonLib.spike_mesh(1.0, 0.055, 5, 0.1, 305, 0.30)
	for k in 46:   # ters yağmur: yerden göğe hızlanan altın damlalar
		var ang = k * 2.4
		var q = pj.gp(c.global_position + Vector3(cos(ang), 0, sin(ang)) * (2.0 + 7.0 * sqrt(k / 46.0)))
		pj.after(0.02 + randf() * 0.75, func():
			var dm = JitonLib.gi(dam, JitonLib.gold_mat(0.006, 3.0))
			JitonLib.put(pj, dm, q)
			dm.scale = Vector3(1.0, 0.3, 1.0)
			var hedef_n = sky + Vector3(cos(ang), -0.4, sin(ang)) * 2.4
			var dt = dm.create_tween()
			dt.tween_method(func(v: float):
				if is_instance_valid(dm):
					var p0 = q.lerp(Vector3(q.x, hedef_n.y, q.z), v)
					var p1 = p0.lerp(hedef_n, v * v)
					var yn = (p1 - dm.global_position)
					if yn.length() > 0.01:
						dm.global_basis = _by(yn) * Basis.from_scale(Vector3(1.0, lerpf(0.5, 2.6, v), 1.0))
					dm.global_position = p1, 0.0, 1.0, randf_range(0.45, 0.65)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			dt.tween_callback(dm.queue_free)
			JitonLib.grains(pj, q, 6, {"gold": true, "r": 0.2, "dir": Vector3.UP, "spread": 12.0, "vmin": 5.0, "vmax": 10.0, "g": -8.0, "life": 0.7, "size": 0.07}))
	var sun = Node3D.new()
	var core = JitonLib.gi(JitonLib.lump_mesh(1.0, 300, 0.08, 18, 12), JitonLib.gold_mat(0.06, 4.0))
	core.set_instance_shader_parameter("parla", 0.42)   # güneşin kendisi ışıklı, altı kararmaz
	sun.add_child(core)
	var rings = []
	var kp = []
	var ky = []
	var kg = []
	for i in 65:
		var ang = i * TAU / 64.0
		kp.append(Vector3(cos(ang), 0.0, sin(ang)) * 1.07)
		ky.append(Vector3(cos(ang), 0.0, sin(ang)))
		kg.append(0.085)
	var ekv = JitonLib.gi(JitonLib.kusak_mesh(kp, ky, kg, 0.05), JitonLib.gold_mat(0.0, 5.0))   # ekvator: dar, parlak, hızlı
	ekv.set_instance_shader_parameter("parla", 0.95)
	var eks = Node3D.new()
	eks.rotation = Vector3(0.28, 0.0, 0.18)
	eks.add_child(ekv)
	sun.add_child(eks)
	rings.append(ekv)
	JitonLib.put(pj, sun, sky)
	sun.scale = Vector3.ONE * 0.2
	var st = sun.create_tween()
	st.tween_property(sun, "scale", Vector3.ONE * 4.0, 1.1).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	for rg in rings:
		rg.create_tween().tween_property(rg, "rotation:y", TAU * 5.0, 2.2).as_relative()
	sun.create_tween().tween_property(sun, "rotation:y", 3.0, 2.0).as_relative()
	JitonLib.gather(pj, sky, 9.0, 260, 0.9, true)
	var glow = JitonLib.grains(pj, Vector3.ZERO, 70, {"loop": true, "parent": sun, "gold": true, "kind": 2, "r": 1.6, "spread": 180.0, "vmin": 0.5, "vmax": 2.0, "g": 0.0, "life": 0.6, "size": 0.35})
	if c == Game.player:
		Combat.popup_text(sky + Vector3.UP * 3.0, "Ōgon no Taiyō!", Color(1.0, 0.85, 0.3))
	st.tween_interval(0.35)
	st.tween_property(sun, "global_position", at + Vector3.UP * 2.0, 0.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	st.tween_callback(func():
		if is_instance_valid(glow):
			glow.emitting = false
		pj.hit(c, at + Vector3.UP, 9.0, pj.inf(c, "ogon_no_taiyo", 6.0, {"knock": 20.0, "launch": 7.0, "kind": "heavy", "element": "jiton", "hitstop": 0.2, "pierce_guard": true}))
		for e in pj.enemies_near(c, at, 9.0):
			pj.st(e, "bind", 1.2)
		var bl = JitonLib.blade_mesh(6.0, 0.8, 0.1, 310, 0.25)
		for k in 30:   # her yöne saplanan dev altın kıymıklar
			var dirv = Vector3(randf_range(-1, 1), randf_range(0.05, 0.8), randf_range(-1, 1)).normalized()
			var sh = JitonLib.gi(bl, JitonLib.gold_mat(0.03))
			JitonLib.put(pj, sh, at + Vector3.UP * 0.8)
			sh.global_basis = _by(dirv).rotated(dirv, randf() * TAU) * Basis.from_scale(Vector3(randf_range(0.8, 1.4), randf_range(0.8, 1.6), 1.0))
			JitonLib.grow_in(sh, 0.1)
			JitonLib.crumble(sh, 1.2, 0.5)
		JitonLib.grains(pj, at + Vector3.UP * 2.0, 260, {"gold": true, "r": 2.5, "spread": 180.0, "vmin": 10.0, "vmax": 22.0, "g": 8.0, "damp": 1.0, "life": 1.4, "size": 0.14})
		JitonLib.grains(pj, at + Vector3.UP * 2.0, 90, {"gold": true, "kind": 2, "r": 6.0, "spread": 180.0, "vmin": 2.0, "vmax": 8.0, "g": 0.0, "life": 1.2, "size": 0.45})
		JitonLib.patch(pj, at, 12.0, 1, 7.0, 0.3)
		JitonLib.patch(pj, at, 7.0, 2, 6.0, 0.15)
		pj.shake(2.0)
		Sfx.play("boom", at, 0.35))
	st.tween_property(sun, "scale", Vector3.ONE * 6.0, 0.15)
	st.parallel().tween_method(_melt(sun), 0.0, 1.0, 0.4)
	st.tween_callback(sun.queue_free)
	Sfx.play("earth", c.global_position, 0.4)


# ================================================================== D1) Satetsu Heki: demir kum duvarı
## Kanon (Iron Sand Wall): yerden yukarı akan kara demir kumu, yan yana dikilmiş dar levhalardan bir çit duvara dönüşür; levhaların
## yüzü kısa dikenli, kenarları testere dişli. Oluşurken dibindekileri iter; 4 sn mermileri durdurur, sonra levhalar teker teker çöker.
static func satetsu_heki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.45)
	var d = pj.fwd(c, t)
	var side = d.cross(Vector3.UP).normalized()
	var at = pj.gp(c.global_position + d * 2.2)
	var root = Node3D.new()
	JitonLib.put(pj, root, at)
	root.rotation.y = atan2(-d.x, -d.z)
	var slabs = []
	for k in 9:
		var x = (k - 4) * 0.40
		var h = 3.2 - absf(k - 4) * 0.10
		var ek = Node3D.new()   # menteşe yerin altında: levhalar yelpaze gibi açılır
		ek.position = Vector3(x, -0.35, (0.10 if k % 2 == 0 else -0.10))   # bir önde bir arkada: üst üste kilitlenir
		root.add_child(ek)
		var sl = JitonLib.gi(JitonLib.prizma_mesh([[0.0, 0.36], [h - 0.75, 0.42], [h - 0.30, 0.34], [h, 0.05]], 6, 0.0, 0.30), JitonLib.iron_mat(0.022))
		ek.add_child(sl)
		for j in 3:   # dikenler yalnız dış yüzde (hedefe bakan -Z)
			var sp = JitonLib.gi(JitonLib.spike_mesh(0.62, 0.10, 4, 0.1, 350 + (k + j) % 4, 0.4), JitonLib.iron_mat(0.010))
			sp.transform = Transform3D(_by(Vector3(0.0, 0.18, -1.0)), Vector3((0.12 if (j + k) % 2 == 0 else -0.12), 0.85 + j * 0.72, -0.10))
			sl.add_child(sp)
			sp.scale = Vector3(1, 0.02, 1)
			var dt = sp.create_tween()
			dt.tween_interval(0.34 + j * 0.03)
			dt.tween_property(sp, "scale", Vector3.ONE, 0.08).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		sl.scale = Vector3(1, 0.02, 1)
		var st = sl.create_tween()
		st.tween_property(sl, "scale", Vector3.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		var at2 = ek.create_tween()
		at2.tween_interval(0.12 + absf(k - 4) * 0.02)
		at2.tween_property(ek, "rotation:z", -(k - 4) * 0.105, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		slabs.append(sl)
	JitonLib.grains(pj, at + Vector3.UP * 0.2, 120, {"r": 2.6, "dir": Vector3.UP, "spread": 15.0, "vmin": 5.0, "vmax": 9.0, "g": 12.0, "life": 0.5, "size": 0.08})
	JitonLib.patch(pj, at, 3.2, 0, 4.6, 0.2)
	for e in pj.enemies_near(c, at + d * 0.5, 2.2):
		pj.hit(c, e.global_position + Vector3.UP, 0.8, pj.inf(c, "satetsu_heki", 0.4, {"knock": 8.0, "kind": "light", "element": "jiton", "dir": d}))
	var root_kutu := [root]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(4.0, 1.0 / 30.0, func(_i, _k):
		var root_can = VFX.canli(root_kutu)
		if not is_instance_valid(root_can):
			return
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(p) and p.get("shooter") != c:
				var lp = root_can.to_local(p.global_position)
				if absf(lp.x) < 3.0 and lp.y > -0.3 and lp.y < 3.3 and absf(lp.z) < 1.0:
					JitonLib.grains(pj, p.global_position, 14, {"r": 0.3, "spread": 180.0, "vmin": 1.0, "vmax": 3.0, "g": 9.0, "life": 0.5, "size": 0.07})
					p.queue_free(),
		func():
			var root_can = VFX.canli(root_kutu)
			for k in slabs.size():
				var sl = slabs[k]
				if is_instance_valid(sl):
					var et = sl.create_tween()
					et.tween_interval(k * 0.05)
					et.tween_method(_melt(sl), 0.0, 1.0, 0.3)
					et.tween_callback(sl.queue_free)
			if is_instance_valid(root_can):
				JitonLib.kill(pj, 0.9, root_can))
	Sfx.play("earth", at, 0.9)


# ================================================================== D2) Satetsu Buki: demir kum silahı
## Kanon (Iron Sand Weaponry): sağ kolun boyunca kara demir kumu akıp önkoldan uzun, tırtıklı, kıvrık bir kılıca sertleşir. Üç
## kesik: yatay, çapraz, aşağı — her biri önünde kara akış izi bırakır, kanatır. Sonra kılıç kökten tanelere döner.
static func satetsu_buki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.1)
	var tt = pj.tg(c, t, 6.0)
	var grip = pj.bone_attach(c, "RightHand")
	var bl: MeshInstance3D = null
	if grip:
		bl = JitonLib.gi(JitonLib.testere_mesh(1.55, 0.21, 0.05, 11), JitonLib.iron_mat(0.012))
		bl.position = Vector3(0, 0.02, 0)
		grip.add_child(bl)
		JitonLib.grow_in(bl, 0.15, 0.04)
		var bt = bl.create_tween()
		bt.tween_interval(0.19)
		bt.tween_method(JitonLib.pf(bl, "parla"), 0.9, 0.0, 0.25)   # taneler tek ağızda sertleşir
	var onkol = pj.bone_attach(c, "RightLowerArm")
	if onkol:
		for k in 9:   # önkoldaki kara taneler ele doğru akıp kılıca karışır
			var tn = JitonLib.gi(JitonLib.lump_mesh(1.0, 362 + k % 4, 0.4, 7, 5), JitonLib.iron_mat(0.004))
			var a = k * 2.4
			tn.position = Vector3(cos(a) * 0.045, 0.02 + k * 0.024, sin(a) * 0.045)
			tn.scale = Vector3(0.030, 0.040, 0.030)
			onkol.add_child(tn)
			JitonLib.crumble(tn, 0.95 + k * 0.01, 0.2)
		JitonLib.kill(pj, 1.4, onkol)
	if grip:
		pj.after(1.05, func():
			if is_instance_valid(bl):
				JitonLib.crumble(bl, 0.0, 0.25)
			if is_instance_valid(grip):
				JitonLib.kill(pj, 0.35, grip))
	JitonLib.gather(pj, pj.hand_pos(c, true), 0.6, 30, 0.15)
	var cuts = [[0.15, Vector3(1, 0.1, 0), "attack"], [0.45, Vector3(1, 0.6, 0), "attack"], [0.75, Vector3(0.2, 1, 0), "attack"]]
	for k in cuts.size():
		var cu = cuts[k]
		pj.after(float(cu[0]), func():
			if not pj.live(c):
				return
			var d = pj.fwd(c, tt)
			var side = d.cross(Vector3.UP).normalized()
			pj.anim(c, "slash_a" if k % 2 == 0 else "slash_c", 1.8)
			var o = c.global_position + Vector3.UP * 1.2 + d * 1.2
			var ax = (side * (cu[1] as Vector3).x + Vector3.UP * (cu[1] as Vector3).y).normalized()
			var pts = []
			for i in 9:
				var a = lerpf(-1.1, 1.1, i / 8.0)
				pts.append(o + ax * sin(a) * 1.6 + d * cos(a) * 1.2)
			JitonLib.ribbon(pj, pts, 0.22, Color(0.278, 0.314, 0.365), 3.0, 0.25)
			pj.hit(c, o + d * 0.6, 2.0, pj.inf(c, "satetsu_buki", 0.9 if k < 2 else 1.4, {"knock": 2.0 if k < 2 else 9.0, "kind": "light" if k < 2 else "heavy", "element": "jiton", "bleed": 2.0, "melee": true}))
			Sfx.play("swing_blade", o, 0.9 + k * 0.1))
	Sfx.play("earth", c.global_position, 1.4)


# ================================================================== D3) Satetsu Nami: demir kum dalgası
## Kanon (Iron Sand Wave): atanın önünden yere yatık, tepesi testere dişli kara bir dalga yükselir ve ileri koşar; dişlerden öne
## kısa dikenler uzanır. Geçtiği her hedefi keser ve kanatır, arkasında dikenli kara iz bırakır; 16 m sonra çöküp tanelenir.
static func satetsu_nami(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var d = pj.fwd(c, t)
	var start = pj.gp(c.global_position + d * 1.8)
	var wave = Node3D.new()
	var prof = [Vector2(-0.6, -0.3), Vector2(-0.4, 0.8), Vector2(0.0, 1.8), Vector2(0.5, 2.5), Vector2(1.0, 2.7), Vector2(1.3, 2.2)]
	var thick = [1.0, 0.85, 0.7, 0.5, 0.35, 0.2]
	var body = JitonLib.gi(JitonLib.curl_mesh(6.0, prof, thick, 14, 370, 0.35), JitonLib.iron_mat(0.04, 2.5))
	wave.add_child(body)
	for k in 11:   # tepe: öne yatık testere dişleri (yassı, sıralı)
		var sp = JitonLib.gi(JitonLib.spike_mesh(1.0, 1.0, 4, 0.05, 371 + k % 3, 0.30), JitonLib.iron_mat(0.014))
		sp.transform = Transform3D(_by(Vector3(0.0, 0.10, 1.0)) * Basis.from_scale(Vector3(0.36, 1.15 + 0.25 * (k % 2), 0.15)), Vector3((k - 5) * 0.54, 2.30 - 0.03 * absf(k - 5), 0.95))
		wave.add_child(sp)
	JitonLib.grains(pj, Vector3(0, 1.1, -0.9), 180, {"loop": true, "parent": wave, "r": 1.9, "dir": (Vector3.UP * 0.6 - d).normalized(), "spread": 35.0, "vmin": 1.0, "vmax": 4.0, "g": 2.0, "damp": 1.5, "life": 0.9, "size": 0.13})
	JitonLib.grains(pj, Vector3(0, 0.9, -1.0), 34, {"loop": true, "parent": wave, "kind": 1, "r": 1.7, "dir": (Vector3.UP * 0.5 - d).normalized(), "spread": 30.0, "vmin": 0.5, "vmax": 2.0, "g": 1.5, "life": 0.7, "size": 0.42})
	JitonLib.put(pj, wave, start)
	wave.rotation.y = atan2(d.x, d.z)
	wave.scale = Vector3(1, 0.05, 1)
	var struck = []
	var tw = wave.create_tween()
	tw.tween_property(wave, "scale", Vector3.ONE, 0.18)
	tw.tween_property(wave, "global_position", start + d * 16.0, 0.75)
	tw.tween_property(wave, "scale", Vector3(1, 0.05, 1), 0.2)
	tw.parallel().tween_method(_melt(wave), 0.0, 1.0, 0.2)
	tw.tween_callback(wave.queue_free)
	var spray = JitonLib.grains(pj, Vector3(0, 2.4, 0.5), 100, {"loop": true, "parent": wave, "r": 2.8, "dir": (Vector3.UP - d * 0.5).normalized(), "spread": 30.0, "vmin": 2.0, "vmax": 5.0, "g": 10.0, "life": 0.5, "size": 0.08})
	var spray_kutu := [spray]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var wave_kutu := [wave]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(0.95, 0.06, func(i, _k):
		var wave_can = VFX.canli(wave_kutu)
		if not is_instance_valid(wave_can):
			return
		var gpos = pj.gp(wave_can.global_position)
		if i % 3 == 0:
			JitonLib.patch(pj, gpos, 2.6, 2, 3.0, 0.12)
		for e in pj.hit(c, wave_can.global_position + Vector3.UP * 1.0, 3.2, pj.inf(c, "satetsu_nami", 1.8, {"knock": 10.0, "launch": 2.5, "kind": "heavy", "element": "jiton", "bleed": 3.0, "dir": d}), struck):
			struck.append(e), func():
			var spray_can = VFX.canli(spray_kutu)
			if is_instance_valid(spray_can):
				spray_can.emitting = false)
	Sfx.play("earth", start, 0.7)


# ================================================================== D4) Satetsu Bunshin: demir kum klonu
## Kanon (Iron Sand Clone): kara demir kumu ayağının yanında dönerek yükselip demir kaplı bir klona sertleşir (oyunun klon sistemi:
## düşmanlar ona yönelir). Klon bozulunca gövdesinden her yöne kara dikenler patlar — yakındakiler kesilir ve kanar.
static func satetsu_bunshin(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.5)
	var at = c.global_position - c.global_transform.basis.x * 2.4
	var g = pj.gp(at)
	JitonLib.grains(pj, g + Vector3.UP * 0.1, 90, {"r": 0.8, "dir": Vector3.UP, "spread": 12.0, "vmin": 3.0, "vmax": 6.0, "g": 3.0, "radial": -2.0, "life": 0.6, "size": 0.08})
	JitonLib.patch(pj, g, 2.0, 0, 3.0, 0.2)
	var dec = pj.decoy(c, at, 12.0, func(p: Vector3):
		if not is_instance_valid(pj) or not pj.is_inside_tree():
			return   # oyun kapanırken bozulan klon
		var o = p + Vector3.UP * 1.0
		var nd = JitonLib.spike_mesh(1.0, 0.5, 4, 0.15, 380, 0.5)
		for k in 16:
			var dir = Vector3(randf_range(-1, 1), randf_range(-0.3, 0.8), randf_range(-1, 1)).normalized()
			var sp = JitonLib.gi(nd, JitonLib.iron_mat(0.015))
			JitonLib.put(pj, sp, o)
			sp.global_basis = _by(dir) * Basis.from_scale(Vector3(0.2, randf_range(2.0, 3.2), 0.2))
			JitonLib.grow_in(sp, 0.08)
			JitonLib.crumble(sp, 0.5, 0.3)
		JitonLib.grains(pj, o, 140, {"r": 0.5, "spread": 180.0, "vmin": 5.0, "vmax": 11.0, "g": 10.0, "damp": 1.5, "life": 0.8, "size": 0.09})
		JitonLib.patch(pj, p, 3.2, 2, 3.0, 0.15)
		pj.hit(c, o, 3.2, pj.inf(c, "satetsu_bunshin", 1.8, {"knock": 8.0, "kind": "heavy", "element": "jiton", "bleed": 3.0}))
		Sfx.play("clink", o, 0.7))
	if dec != null:
		var w = weakref(dec)
		pj.after(0.05, func():
			var x = w.get_ref()
			if x != null and is_instance_valid(x) and x.get("model") != null:
				var im = JitonLib.iron_mat(0.02, 0.8)
				for mi in (x.model as Node).find_children("*", "MeshInstance3D", true, false):
					mi.material_overlay = im   # demir kaplı klon
				var ek = []
				for kb in [["LeftLowerArm", 0.055], ["RightLowerArm", 0.055], ["LeftLowerLeg", 0.080], ["RightLowerLeg", 0.080], ["LeftUpperArm", 0.075], ["RightUpperArm", 0.075], ["LeftFoot", 0.060], ["RightFoot", 0.060], ["Neck", 0.070]]:
					var ba = pj.bone_attach(x, kb[0])
					if ba == null:
						continue
					var halka = Node3D.new()
					ba.add_child(halka)
					for q in 9:
						var a = TAU * q / 9.0
						var tn = JitonLib.gi(JitonLib.lump_mesh(1.0, 382 + q % 4, 0.35, 7, 5), JitonLib.iron_mat(0.003))
						tn.position = Vector3(cos(a) * float(kb[1]), 0.012 * (q % 3 - 1), sin(a) * float(kb[1]))
						tn.scale = Vector3.ONE * float(kb[1]) * randf_range(0.20, 0.34)
						halka.add_child(tn)
					ek.append(halka)
				var onceki = {"p": x.global_position, "v": 1.0}
				var w2 = weakref(x)
				pj.every(12.0, 1.0 / 20.0, func(_i, _k):   # hareket ederken eklem taneleri aralanır, durunca yerine çekilir
					var y = w2.get_ref()
					if y == null or not is_instance_valid(y):
						return
					var hz = (y.global_position - onceki.p).length() * 20.0
					onceki.p = y.global_position
					onceki.v = move_toward(float(onceki.v), 1.0 if hz > 0.4 else 0.0, 0.12)
					for h in ek:
						if is_instance_valid(h):
							h.scale = Vector3.ONE * lerpf(0.62, 1.45, float(onceki.v)), Callable()))
	Sfx.play("earth", g, 1.1)


# ================================================================== D5) Satetsu no Karada: demir kum bedeni
## Kanon (Iron Sand Body): kara demir kumu gövdeyi sarar ve sertleşir; omuzlardan ve sırttan geriye doğru kara dikenler çıkar.
## Hasar indirimi değil KALKAN (canın %25'i). Diken kabuk: dibine gelen düşmanı (1.8 m) saniyede bir keser ve kanatır.
static func satetsu_karada(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.5)
	var dur = 18.0
	var bname = "satetsu_karada"
	var root = JitonLib.yuva(pj, c, "Chest", dur)
	var parts = []
	for k in 6:   # göğüs ve sırt: üç sıra kara levha, aralarında birleşim çizgisi
		var on = 0.0 if k % 2 == 0 else PI
		var sira = k / 2
		var pl = JitonLib.gi(JitonLib.plaka_mesh(on, 2.75, 0.215, 0.178, 0.135, 0.030), JitonLib.iron_mat(0.005))
		pl.position = Vector3(0, 1.33 - sira * 0.130, 0.0)
		root.add_child(pl)
		parts.append(pl)
	var ye = []
	for sira in 2:   # sırt levhalarının birleşim çizgilerinden
		for q in 3:
			ye.append([Vector3((q - 1) * 0.105, 1.265 - sira * 0.130, -0.170), Vector3((q - 1) * 0.35, 0.28 - sira * 0.18, -1.0), 0.34 - sira * 0.06])
	for sx in [-1.0, 1.0]:   # omuz birleşimlerinden
		ye.append([Vector3(sx * 0.17, 1.42, -0.06), Vector3(sx * 0.55, 0.45, -1.0), 0.40])
		ye.append([Vector3(sx * 0.20, 1.38, -0.03), Vector3(sx * 0.95, 0.20, -0.9), 0.30])
	for k in ye.size():
		var sp = JitonLib.gi(JitonLib.spike_mesh(1.0, 1.0, 4, 0.12, 410 + k % 5, 0.40), JitonLib.iron_mat(0.005))
		sp.transform = Transform3D(_by(ye[k][1]) * Basis.from_scale(Vector3(0.034, float(ye[k][2]), 0.034)), ye[k][0])
		root.add_child(sp)
		parts.append(sp)
	for p in parts:
		JitonLib.grow_in(p, 0.2, randf() * 0.15)
	JitonLib.grains(pj, c.global_position + Vector3.UP * 1.0, 100, {"shell": true, "r": 1.3, "vmin": 0.0, "vmax": 0.2, "g": 0.0, "radial": -6.0, "life": 0.3, "size": 0.07})
	_buff(c, bname, dur, {})
	Combat.set_shield(c, bname, float(c.get("max_hp") if c.get("max_hp") != null else 300.0) * 0.25)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var root_kutu := [root]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(dur, 1.0, func(_i, _k):
		var root_can = VFX.canli(root_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		if not is_instance_valid(root_can) or not pj.live(c_can):
			return
		var sh: Dictionary = c_can.get_meta("shields", {}).get(bname, {})
		if float(sh.get("hp", 0.0)) <= 0.0 or _gone_buff(c_can, bname):
			for pp in parts:
				if is_instance_valid(pp):
					JitonLib.crumble(pp, 0.0, 0.3)
			JitonLib.kill(pj, 0.4, root_can)
			if c_can is Player:
				Buffs.remove(bname)
			return
		for e in pj.enemies_near(c_can, c_can.global_position, 1.8):   # diken kabuk: dibindekini keser
			pj.hit(c_can, e.global_position + Vector3.UP, 0.8, pj.inf(c_can, "satetsu_karada", 0.25, {"knock": 3.0, "kind": "light", "element": "jiton", "bleed": 1.5})), Callable())
	Sfx.play("clink", c.global_position, 0.6)


# ================================================================== D6) Jitetsu Fūin Tō: mıknatıslı demir kum mühür kılıcı
## Kanon (Magnetic Iron Sand Sealing Blade): avuçta mıknatıs akış halkaları açılır, demir kumu uzun, çift ağızlı kara bir kılıca
## sıkışır; kılıç yatay dönerek hedefe uçar (güdümlü), ardında kara toz izi. İsabet eden mühürlenir: bir süre teknik kullanamaz,
## göğsünde dönen kara mühür halkası.
static func jitetsu_fuin_to(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 28.0)
	var hp = pj.hand_pos(c, true)
	JitonLib.field_loops(pj, hp, pj.fwd(c, tt), 0.8, 4, 0.5, JitonLib.FIELD, 0.05)
	JitonLib.gather(pj, hp, 1.0, 50, 0.3)
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var from = pj.hand_pos(c, true) + pj.fwd(c, tt) * 0.5
		var h = Node3D.new()
		var kl = Node3D.new()
		kl.rotation.z = PI * 0.5   # yatay döner
		h.add_child(kl)
		var bl = JitonLib.gi(JitonLib.prizma_mesh([[-0.75, 0.17], [-0.60, 0.21], [0.9, 0.17], [1.35, 0.13], [1.75, 0.01]], 4, 0.0, 0.26), JitonLib.iron_mat(0.014))   # iki ağız ortadaki omurgada birleşir
		kl.add_child(bl)
		var tk = JitonLib.gi(JitonLib.prizma_mesh([[-0.07, 0.26], [0.0, 0.34], [0.07, 0.26]], 6, 0.0, 0.42), JitonLib.iron_mat(0.010))
		tk.position.y = -0.80
		kl.add_child(tk)
		var kb = JitonLib.gi(JitonLib.prizma_mesh([[-0.55, 0.05], [-0.50, 0.075], [0.0, 0.055]], 8), JitonLib.iron_mat(0.008))
		kb.position.y = -0.85
		kl.add_child(kb)
		for yuz in [1.0, -1.0]:
			var cz = JitonLib.gi(JitonLib.kusak_mesh([Vector3(0, -0.72, 0.056 * yuz), Vector3(0, 0.0, 0.052 * yuz), Vector3(0, 0.9, 0.047 * yuz), Vector3(0, 1.5, 0.030 * yuz)], [Vector3(0, 0, yuz), Vector3(0, 0, yuz), Vector3(0, 0, yuz), Vector3(0, 0, yuz)], [0.055, 0.045, 0.035, 0.012], 0.014), JitonLib.steel_mat(0.0))
			cz.set_instance_shader_parameter("parla", 1.0)
			cz.set_instance_shader_parameter("tail", 1.2)
			kl.add_child(cz)
			cz.create_tween().tween_method(JitonLib.pf(cz, "tail"), 1.2, -0.2, 0.40)   # mühür çizgisi uçtan kabzaya iner
		var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 28.0, h, pj.inf(c, "jitetsu_fuin_to", 1.6, {"knock": 4.0, "kind": "heavy", "element": "jiton", "bleed": 2.0}), tt, false, 1.8,
			func(_p, e):
				if pj.live(e):
					pj.st(e, "sealed", 5.0)
					Combat.popup_text(e.global_position + Vector3.UP * 2.4, "Mühürlendi!", Color(0.7, 0.75, 0.9))
					var rg = Node3D.new()
					for k in 2:
						var pts = []
						var rad = []
						for i in 21:
							var a = i * TAU / 20.0
							pts.append(Vector3(cos(a) * (0.45 + k * 0.15), 0.0, sin(a) * (0.45 + k * 0.15)))
							rad.append(0.03)
						var rr = JitonLib.gi(JitonLib.tube_mesh(pts, rad, 4, 0.1, 430 + k), JitonLib.iron_mat(0.0, 4.0))
						rr.position = Vector3(0, 1.2, 0)
						rr.rotation.x = 0.3 * (1 - 2 * k)
						rg.add_child(rr)
					pj.attach(e, rg, 5.0, Vector3.ZERO)
					rg.create_tween().set_loops(5).tween_property(rg, "rotation:y", TAU, 1.0).as_relative())
		pr.homing_turn = 4.0
		pr.spin = Vector3(0, 22.0, 0)
		pr.radius = 0.7
		JitonLib.grains(pj, Vector3.ZERO, 40, {"loop": true, "parent": pr, "r": 0.6, "spread": 180.0, "vmin": 0.2, "vmax": 0.8, "g": 2.0, "life": 0.35, "size": 0.06})
		Sfx.play("throw", from, 0.7))
	Sfx.play("earth", hp, 1.3)


# ================================================================== D7) Rendan Satetsu Shigure: art arda demir kum yağmuru (A)
## Kanon (Successive Shots Iron Sand Drizzle, Üçüncü Kazekage): gökte üç yassı kara demir kumu kütlesi açılır; her biri sırayla hedefin
## o anki yerine (izleyerek) iğne sağanağı boşaltır — üç dalga, her dalgada 26 iğne; kütleler son dalgadan sonra tanelenir.
static func rendan_satetsu_shigure(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 30.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	var needle = JitonLib.spike_mesh(1.3, 0.07, 4, 0.15, 440, 0.5)
	var masses = []
	for m in 3:
		var off = Vector3(cos(m * TAU / 3.0), 0, sin(m * TAU / 3.0)) * 4.0 + Vector3.UP * (9.0 + m * 0.8)
		var ms = JitonLib.gi(JitonLib.lump_mesh(1.0, 441 + m, 0.32, 14, 6), JitonLib.iron_mat(0.05, 0.8))
		JitonLib.put(pj, ms, at + off)
		ms.scale = Vector3(0.2, 0.05, 0.2)
		var mt = ms.create_tween()
		mt.tween_interval(m * 0.12)
		mt.tween_property(ms, "scale", Vector3(3.0, 0.6, 3.0), 0.35).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		ms.create_tween().tween_property(ms, "rotation:y", 3.0, 3.0).as_relative()
		JitonLib.gather(pj, at + off, 3.0, 60, 0.4)
		masses.append(ms)
	for sr in 9:   # dokuz sıra: bulut 1, 2, 3, 1, 2, 3...; toplam iğne ve hasar aynı (3 x 26)
		var say = 8 if sr >= 6 else 9
		for k in say:
			pj.after(0.5 + sr * 0.2 + k * 0.012, func():
				var ms = masses[sr % 3]
				if not is_instance_valid(ms) or not pj.live(c):
					return
				var aim_p = tt.global_position if pj.live(tt) else at
				var hz = Vector3(cos(sr * 1.1), 0, sin(sr * 1.1))   # sıranın hizası
				var kay = hz * (k - (say - 1) * 0.5) * 0.40
				var q = ms.global_position + kay * 1.15 + Vector3(0, -0.2, 0)
				var dirv = (aim_p + kay * 0.85 + Vector3(0, 0.8, 0) - q).normalized()
				var nd = Node3D.new()
				var mi = JitonLib.gi(needle, JitonLib.iron_mat(0.012))
				mi.rotation.x = -PI * 0.5
				mi.position = Vector3(0, 0, 0.6)
				nd.add_child(mi)
				pj.shot(c, q, dirv, 38.0, nd, pj.inf(c, "rendan_satetsu_shigure", 0.1, {"knock": 0.4, "kind": "light", "element": "jiton", "bleed": 0.8}), null, false, 0.8))
	for m in 3:
		pj.after(2.3 + m * 0.15, func():
			var ms = masses[m]
			if is_instance_valid(ms):
				JitonLib.crumble(ms, 0.0, 0.5))
	pj.after(0.8, func(): JitonLib.patch(pj, at, 5.5, 2, 4.0, 1.5))
	Sfx.play("earth", at, 1.2)


# ================================================================== D8) Kurogane Jigoku: kara demir cehennemi (S)
## Üçüncü Kazekage soyunun son sırrı (Satetsu Kaihō'nun yer hâli): atan avuçlarını yere bastırır; hedef alanın altındaki toprak kara
## demir kumu denizine döner (dalgalanan kara alan, mıknatıs akış halkaları). Merkezden dışa üç halka halinde dev dikenler fışkırır
## (her halka bir öncekinden büyük); içindekiler kilitlenir. Sonunda merkezden dev bir diken yükselip hedefi göğe kaldırır, sonra
## bütün orman taneli dağılır.
static func kurogane_jigoku(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 2.2)
	var tt = pj.tg(c, t, 32.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 14.0)
	var R = 9.0
	JitonLib.patch(pj, at, R + 1.5, 0, 4.6, 0.6)
	JitonLib.patch(pj, at, R, 2, 4.4, 0.8)
	JitonLib.field_loops(pj, at + Vector3.UP * 0.5, Vector3.UP, R * 0.8, 6, 1.2, JitonLib.FIELD, 0.1)
	JitonLib.grains(pj, at + Vector3.UP * 0.2, 220, {"r": R * 0.8, "dir": Vector3.UP, "spread": 20.0, "vmin": 1.0, "vmax": 4.0, "g": 6.0, "life": 1.2, "size": 0.09})
	if c == Game.player:
		Combat.popup_text(at + Vector3.UP * 4.0, "Kurogane Jigoku!", Color(0.75, 0.78, 0.95))
	pj.after(0.5, func():
		for e in pj.enemies_near(c, at, R):
			pj.st(e, "bind", 2.0))
	var sp_mesh = JitonLib.spike_mesh(1.0, 1.0, 5, 0.2, 450, 0.5)
	for ring in 3:
		pj.after(0.6 + ring * 0.35, func():
			var rr = R * (0.3 + ring * 0.33)
			var cnt = 8 + ring * 6
			for k in cnt:
				var ang = k * TAU / cnt + randf() * 0.2
				var p = pj.gp(at + Vector3(cos(ang), 0, sin(ang)) * rr * randf_range(0.85, 1.1))
				var dirv = (Vector3.UP * 1.0 + Vector3(cos(ang), 0, sin(ang)) * randf_range(-0.25, 0.35)).normalized()
				var sp = JitonLib.gi(sp_mesh, JitonLib.iron_mat(0.04, 0.3))
				JitonLib.put(pj, sp, p - dirv * 0.4)
				var L = randf_range(3.0, 4.5) + ring * 1.2
				sp.global_basis = _by(dirv).rotated(dirv, randf() * TAU) * Basis.from_scale(Vector3(0.55 + ring * 0.12, L, 0.55 + ring * 0.12))
				JitonLib.grow_in(sp, 0.1)
				JitonLib.crumble(sp, 1.9 - ring * 0.3, 0.5)
				JitonLib.grains(pj, p + Vector3.UP * 0.2, 10, {"r": 0.4, "dir": Vector3.UP, "spread": 40.0, "vmin": 2.0, "vmax": 5.0, "g": 10.0, "life": 0.5, "size": 0.08})
			pj.hit(c, at + Vector3.UP, rr + 1.5, pj.inf(c, "kurogane_jigoku", 1.5, {"knock": 0.0, "kind": "heavy", "element": "jiton", "bleed": 3.0, "hitstop": 0.06, "pierce_guard": true}))
			pj.shake(0.5 + ring * 0.25)
			Sfx.play("clink", at, 0.5 + ring * 0.1))
	pj.after(1.9, func():
		var big = JitonLib.gi(JitonLib.spike_mesh(1.0, 1.0, 6, 0.15, 460, 0.45), JitonLib.iron_mat(0.05, 0.5))
		JitonLib.put(pj, big, at - Vector3.UP * 0.5)
		big.global_basis = Basis.from_scale(Vector3(1.6, 0.1, 1.6))
		var bt = big.create_tween()
		bt.tween_property(big, "scale", Vector3(1.6, 11.0, 1.6), 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		bt.tween_interval(1.0)
		bt.tween_method(_melt(big), 0.0, 1.0, 0.6)
		bt.tween_callback(big.queue_free)
		pj.hit(c, at + Vector3.UP, 2.5, pj.inf(c, "kurogane_jigoku", 4.0, {"knock": 2.0, "launch": 14.0, "kind": "heavy", "element": "jiton", "bleed": 4.0, "hitstop": 0.2, "pierce_guard": true}))
		JitonLib.grains(pj, at + Vector3.UP * 5.0, 200, {"r": 1.5, "spread": 180.0, "vmin": 6.0, "vmax": 14.0, "g": 10.0, "damp": 1.0, "life": 1.0, "size": 0.1})
		JitonLib.field_loops(pj, at + Vector3.UP * 4.0, Vector3.UP, 3.0, 5, 0.6, JitonLib.FIELD, 0.1)
		pj.shake(1.6)
		Sfx.play("boom", at, 0.5))
	Sfx.play("earth", at, 0.4)

