class_name ShotonFXA
extends RefCounted
## Shōton grubu A: on bir kristal tekniğinin görünüşü + taşınan oynanışı. Malzeme / yapı taşları ShotonLib'den (kendi
## kristal gölgelendiricisi: kalın beyaz yüz kenarı, yüz parıltısı, iç ışıma, yıldız pırıltısı, doygun alt dolgu; altıgen
## kristal halısı, halka izi, parıltı, toz, yonga, kırılma). Her tekniğin şekli, hareketi ve sahnelenmesi kendine özgü.
## Oynanış (hasar çarpanları, durumlar, süreler, menzil, hedefleme, mermi davranışı) ana ağaçtaki işleyicilerden satır satır taşındı.

const S = preload("res://scripts/combat/fx/lib/shoton_lib.gd")

const PINK_C := Color(0.95, 0.6, 0.85)

static var _c := {}


static func _cached(key: String, fn: Callable) -> ArrayMesh:
	if not _c.has(key):
		_c[key] = fn.call()
	return _c[key]


## Bir düğümün altındaki tüm kristal örneklerinde görünen boyu kapatır (kristal yere geri çekilir) ve siler
static func _sink(n: Node3D, h: float, t: float) -> void:
	if not is_instance_valid(n):
		return
	var gis: Array = []
	for ch in n.find_children("*", "GeometryInstance3D", true, false):
		gis.append(ch)
	if n is GeometryInstance3D:
		gis.append(n)
	var tw = n.create_tween()
	tw.tween_method(func(v: float):
		for g in gis:
			if is_instance_valid(g):
				g.set_instance_shader_parameter("reveal_d", v), h, -0.01, t).set_ease(Tween.EASE_IN)
	tw.tween_callback(n.queue_free)


# ================================================================== Kesshō no Yoroi (Kristal Zırh)
## Kaynak (Guren): yumruğu ve ön kolu saran, yüzlü pembe kristal eldiven; parlak kenar, yumruk ucunda ışık parıltısı.
## Ayak dibinde altıgen kristal halısı açılır, uzuvlarda kristal kabuk TRANS_BACK ile oturur ve beyaz parlayarak katılaşır.
## Süre sonunda zırh parçaları kırılıp pırıltıyla dağılır.
static func kessho_no_yoroi(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	var parts = []
	for bone in ["UpperChest", "LeftLowerArm", "RightLowerArm", "LeftUpperLeg", "RightUpperLeg", "LeftHand", "RightHand"]:
		var ba = pj.bone_attach(c, bone)
		if ba == null:
			continue
		var kind = "chest" if bone == "UpperChest" else ("hand" if bone.ends_with("Hand") else ("arm" if bone.ends_with("Arm") else "leg"))
		var mi = S.cmi(_armor_mesh(kind), {"pal": S.PINK, "alpha": 0.82, "near": 0.6})
		ba.add_child(mi)
		mi.scale = Vector3.ONE * 0.1
		mi.create_tween().tween_property(mi, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK)
		S.flash_in(mi, 0.4)
		parts.append(ba)
	S.carpet(pj, c.global_position, 1.8, 0.5, {"t": 0.3, "out": 0.4})
	S.sparkles(pj, c.global_position + Vector3.UP, {"n": 26, "r": 0.8, "vmin": 1.0, "vmax": 3.0})
	if c is Player:
		Buffs.add("kessho_yoroi", 15.0, {"armor": 0.7, "melee": 1.15, "_name": "Kristal Zırh", "_desc": "kristal plakalar: gelen hasar çok azalır, yumruklar sertleşir"})
	pj.after(15.0, func():
		for pp in parts:
			if is_instance_valid(pp):
				S.shatter(pj, pp.global_position, {"n": 3, "s": 0.08, "r": 0.15, "v": 2.0, "up": 2.0, "life": 0.7})
				pp.queue_free())
	Sfx.play("clink", c.global_position, 1.0)


## Zırh parçaları (kemik ekseni +Y): ön kol eldiveni, yumruk bloğu, uyluk kabuğu, göğüs plakası — dışa taşan kristal yüzlerle
static func _armor_mesh(kind: String) -> ArrayMesh:
	return _cached("armor_" + kind, func():
		var st = S.begin()
		# sivri altlı kalkan plaka: üst kenar geniş, alt uç üçgen; sıralar yarım kayar, aralarında küçük üçgen boşluk kalır
		var pul = func(y: float, a: float, rx: float, rz: float, w: float, h: float, sd: int):
			var o = Vector3(cos(a), 0, sin(a)).normalized()
			var k = Vector3(cos(a) * rx, y, sin(a) * rz)
			S.loft(st, [{"p": k + Vector3.UP * h * 0.5 - o * 0.006, "rx": w * 0.42, "ry": 0.010, "up": o}, {"p": k + Vector3.UP * h * 0.18 + o * 0.010, "rx": w * 0.52, "ry": 0.020, "up": o},
				{"p": k - Vector3.UP * h * 0.16 + o * 0.016, "rx": w * 0.44, "ry": 0.016, "up": o}, {"p": k - Vector3.UP * h * 0.55 + o * 0.012, "rx": 0.0, "up": o}], 4, 0.0, sd)
		match kind:
			"arm":
				for q in 3:
					for k in 4:
						pul.call(0.235 - q * 0.085, (k + 0.5 * (q % 2)) * TAU / 4.0, 0.062 + q * 0.004, 0.062 + q * 0.004, 0.085, 0.11, k)
			"hand":
				for k in 5:
					pul.call(0.05, k * TAU / 5.0, 0.055, 0.048, 0.065, 0.10, k)
			"leg":
				for q in 3:
					for k in 5:
						pul.call(0.36 - q * 0.12, (k + 0.5 * (q % 2)) * TAU / 5.0, 0.112, 0.112, 0.125, 0.155, k)
			_:
				for q in 4:   # köprücük kemiğinden göğse iner
					var kac = 6
					for k in kac:
						pul.call([0.085, 0.0, -0.085, -0.17][q], (k + 0.5 * (q % 2)) * TAU / kac, [0.150, 0.180, 0.175, 0.160][q], [0.112, 0.140, 0.140, 0.130][q], [0.170, 0.195, 0.190, 0.175][q], 0.150, k)
		return S.finish(st))


# ================================================================== Shōton: Suishōtō (Yeşim Kristal Kılıç)
## Kaynak (Guren): ön koldan ileri uzanan mavi yüzlü kristal kılıç (koldan beyaz parlayarak dipten uca büyür). Savuruşta
## yay boyunca sırayla beliren ve düşen küçük kristal yongaları + pırıltı; vurulan kişinin çevresinden mavi altıgen
## kristal kümeleri yükselip onu içine alır, süre sonunda kırılır.
static func shoton_suishoto(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 9.0)
	var d = pj._jump_at(c, tt, 0.0, 12.0 if tt else 3.0)
	pj.busy(c, 0.8)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		var blade = _cached("suishoto_blade", func():
			var st = S.begin()
			# tek uzun kristal: iki eğik pah keskin ağızda buluşur, uç cam gibi berrak ve uzun
			S.loft(st, [{"p": Vector3(0, -0.12, 0), "rx": 0.045, "ry": 0.030, "up": Vector3(0, 0, 1)}, {"p": Vector3(0, 0.10, 0), "rx": 0.125, "ry": 0.042, "up": Vector3(0, 0, 1)},
				{"p": Vector3(0, 0.95, 0), "rx": 0.105, "ry": 0.034, "up": Vector3(0, 0, 1)}, {"p": Vector3(0.035, 1.72, 0), "rx": 0.0}], 4, 0.0, 11)
			return S.finish(st))
		var bm = S.cmi(blade, {"pal": S.BLUE, "alpha": 0.9, "near": 0.8})
		ba.add_child(bm)
		bm.rotation.x = PI * 0.5   # +Y boyu kolun ilerisine (+Z)
		S.grow_up(bm, 1.80, 0.14)
		S.flash_in(bm, 0.3)
		pj.free_after(1.3, ba)
	pj.after(0.25, func():
		if not pj.live(c):
			return
		pj.anim(c, "slash_b", 1.6)
		var ctr = c.global_position + Vector3.UP * 1.2
		var bas = Basis.looking_at(d, Vector3.UP)
		for k in 9:
			var ang = deg_to_rad(lerpf(60.0, -60.0, k / 8.0))
			var dv = bas * Vector3(sin(ang), 0, -cos(ang))
			var tg_v = bas * Vector3(cos(ang), 0, sin(ang))
			var ch = S.cmi(S.prism_mesh(0.42, 0.06, 0.12, k % 3), {"pal": S.BLUE, "alpha": 0.9, "near": 1.0})
			S.put(pj, ch, ctr + dv * 1.6)
			ch.global_basis = Basis.looking_at(tg_v, Vector3.UP) * Basis(Vector3.RIGHT, -PI * 0.5)
			ch.visible = false
			var tw = ch.create_tween()
			tw.tween_interval(k * 0.014)
			tw.tween_callback(func(): ch.visible = true)
			tw.tween_property(ch, "global_position", ch.global_position + Vector3.DOWN * 0.6 + dv * 0.4, 0.4).set_ease(Tween.EASE_IN)
			tw.parallel().tween_method(func(v: float): ch.set_instance_shader_parameter("fade", v), 1.0, 0.0, 0.4)
			tw.tween_callback(ch.queue_free)
		S.sparkles(pj, ctr + d * 1.4, {"n": 14, "r": 1.2, "pal": S.BLUE, "life": 0.6})
		var hs = pj.hit(c, c.global_position + Vector3.UP + d * 1.3, 2.0, pj.inf(c, "shoton_suishoto", 1.4, {"knock": 4.0, "kind": "heavy", "bleed": 2.0}))
		for h in hs:
			var at = pj.gp(h.global_position)
			var cl = Node3D.new()
			S.put(pj, cl, at)
			for q in 6:
				var a = q * TAU / 6.0 + randf() * 0.4
				var hgt = randf_range(1.4, 2.2)
				var pm = S.cmi(S.prism_mesh(hgt, randf_range(0.2, 0.3), 0.35, q % 4), {"pal": S.BLUE, "alpha": 0.62, "near": 1.5})
				cl.add_child(pm)
				pm.position = Vector3(cos(a), 0, sin(a)) * 0.55
				pm.rotation = Vector3(-sin(a) * 0.3, randf() * TAU, cos(a) * 0.3)
				S.grow_up(pm, hgt + 0.05, 0.18, q * 0.02)
			var tw2 = cl.create_tween()
			tw2.tween_interval(2.4)
			tw2.tween_callback(func(): S.shatter(pj, at + Vector3.UP, {"n": 12, "s": 0.22, "r": 0.7, "pal": S.BLUE}))
			tw2.tween_callback(cl.queue_free)
			pj.st(h, "bind", 2.4)
		Sfx.play("clink", c.global_position, 1.4))


# ================================================================== Shōton: Suishō Rokkakuchū (Yeşim Kristal Altıgen Sütunlar)
## Kaynak: hedefin çevresinde yerde iç içe tırtıklı halka izleri yayılır; çevresinden dibinde beyaz kırık saçaklı, uçları
## piramit pembe altıgen dikilitaşlar yerden fırlar (ortadaki daha iri), dipte kristal yongaları sıçrar. Süre sonunda
## dikilitaşlar yere geri çekilir.
static func shoton_suisho_rokkakuchu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 20.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	S.carpet(pj, at, 7.0, 1.4, {"mode": 1.0, "t": 0.7, "out": 0.6})
	S.sparkles(pj, at + Vector3.UP * 3.0, {"n": 10, "box": Vector3(0.1, 3.0, 0.1), "g": Vector3.ZERO, "vmin": 0.1, "vmax": 0.3, "pal": S.SILVER, "life": 0.6})
	var frill = _cached("rokkaku_frill", func():
		var st = S.begin()
		for i in 12:
			var a = i * TAU / 12.0
			var o = Vector3(cos(a), 0, sin(a))
			S.loft(st, [{"p": o * 0.5, "rx": 0.07}, {"p": o * (0.7 + 0.08 * (i % 3)) + Vector3.UP * (0.12 + 0.06 * (i % 2)), "rx": 0.0}], 4, 0.0, 21)
		return S.finish(st))
	for k in 7:
		pj.after(0.15 + k * 0.05, func():
			var q = at + (Vector3.ZERO if k == 0 else Vector3(cos(k * 1.05), 0, sin(k * 1.05)) * 3.0)
			var big = k == 0
			var hgt = 3.2 if big else [2.5, 1.7, 2.9, 2.0, 2.65, 1.85][(k - 1) % 6]
			var root = Node3D.new()
			S.put(pj, root, pj.gp(q) - Vector3.UP * (hgt + 0.3))
			var col = S.cmi(S.egik_sutun(hgt, 0.62 if big else 0.44, 0.75, k), {"pal": S.PINK, "alpha": 0.80, "near": 2.0})   # dönmeden yükselir, tepesi eğik kesik
			root.add_child(col)
			S.flash_in(col, 0.3)
			var fr = S.cmi(frill, {"pal": S.SILVER, "alpha": 0.95, "near": 1.5})
			root.add_child(fr)
			fr.scale = Vector3.ONE * (1.3 if big else 1.0)
			var tw = root.create_tween()
			tw.tween_property(root, "global_position", pj.gp(q), 0.15).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
			tw.tween_interval(2.0)
			tw.tween_callback(func():
				S.sparkles(pj, root.global_position + Vector3.UP * hgt * 0.5, {"n": 8, "r": 0.6, "life": 0.5})
				_sink(root, hgt + 0.1, 0.3))
			S.chips(pj, pj.gp(q) + Vector3.UP * 0.2, {"n": 10, "r": 0.5, "dir": Vector3.UP, "spread": 50.0, "vmin": 3.0, "vmax": 7.0, "pal": S.PINK})
			pj.hit(c, pj.gp(q) + Vector3.UP, 1.6, pj.inf(c, "shoton_suisho_rokkakuchu", 0.45, {"knock": 4.0, "launch": 9.0, "kind": "heavy", "bleed": 2.0})))
	Sfx.play("clink", at, 0.8)


# ================================================================== Shōton: Suishō Kyō (Yeşim Kristal Ayna)
## Kaynak: kalın, düzensiz yeşim kristal çubuklardan altıgen çerçeve, köşelerinde sivri uçlar; içinde soluk yeşil ayna camı
## üzerinde kayan çapraz ışık şeritleri. Altı ayna atanın çevresinde belirip yavaşça döner; mermi yansıyınca en yakın
## ayna beyaz parlar, yeşim pırıltısı saçılır.
static func shoton_suisho_kyo(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.5)
	var root = Node3D.new()
	c.add_child(root)
	var frame = _cached("kyo_frame", func():
		var st = S.begin()
		for k in 6:
			var a0 = k * TAU / 6.0 + PI / 6.0
			var a1 = (k + 1) * TAU / 6.0 + PI / 6.0
			var p0 = Vector3(cos(a0), sin(a0), 0) * 1.0
			var p1 = Vector3(cos(a1), sin(a1), 0) * 1.0
			var mid = (p0 + p1) * 0.5 + Vector3(0, 0, 0.03 * (1 if k % 2 == 0 else -1))
			S.loft(st, [{"p": p0, "rx": 0.06, "up": Vector3(0, 0, 1)}, {"p": mid, "rx": 0.075, "up": Vector3(0, 0, 1), "rot": 0.4}, {"p": p1, "rx": 0.06, "up": Vector3(0, 0, 1)}], 5, 0.0, 30 + k)
			S.loft(st, [{"p": p0 * 0.98, "rx": 0.05, "up": Vector3(0, 0, 1)}, {"p": p0 * 1.28, "rx": 0.0, "up": Vector3(0, 0, 1)}], 4, 0.0, 40 + k)
		return S.finish(st))
	var panes: Array = []
	for k in 6:
		var a = k * TAU / 6.0
		var m = Node3D.new()
		root.add_child(m)
		m.position = Vector3(cos(a) * 2.2, 1.2, sin(a) * 2.2)
		m.basis = Basis.looking_at(Vector3(cos(a), 0, sin(a)), Vector3.UP)
		var pane = S.cmi(S.hexplate_mesh(0.98, 0.03), {"pal": S.JADE, "alpha": 0.16, "sheen": 1.0, "two": true, "near": 1.2})
		m.add_child(pane)
		var fm = S.cmi(frame, {"pal": S.JADE, "alpha": 0.95, "near": 1.2})
		m.add_child(fm)
		S.flash_in(pane, 0.3)
		S.flash_in(fm, 0.3)
		panes.append(pane)
		pane.set_meta("cerceve", fm)
	root.scale = Vector3.ONE * 0.1
	var tw = root.create_tween()
	tw.tween_property(root, "scale", Vector3.ONE, 0.25).set_trans(Tween.TRANS_BACK)
	tw.parallel().tween_property(root, "rotation:y", 0.9, 4.25)
	tw.tween_callback(func():
		for p in panes:
			if is_instance_valid(p):
				S.sparkles(pj, p.global_position, {"n": 6, "r": 0.6, "pal": S.JADE, "life": 0.5}))
	tw.tween_callback(root.queue_free)
	S.sparkles(pj, c.global_position + Vector3.UP * 1.2, {"n": 18, "r": 2.2, "pal": S.JADE})
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(4.3, 0.1, func(_i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not pj.live(c_can):
			return
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if p.get("shooter") != c_can and p.global_position.distance_to(c_can.global_position + Vector3.UP) < 2.6 and p.get("vel") != null:
				p.vel = -p.vel
				p.shooter = c_can
				S.sparkles(pj, p.global_position, {"n": 8, "r": 0.3, "pal": S.JADE, "life": 0.5})
				var best: Node3D = null
				var bd = 1e9
				for pn in panes:
					if is_instance_valid(pn) and pn.global_position.distance_to(p.global_position) < bd:
						bd = pn.global_position.distance_to(p.global_position)
						best = pn
				if best:
					# önce kenar çakar; ardından camda saldırının ters görüntüsü belirip dışarı kayar
					if is_instance_valid(best.get_meta("cerceve")):
						S.flash_in(best.get_meta("cerceve"), 0.35)
					var yk := [best, p.vel.normalized()]
					pj.after(0.05, func():
						if not is_instance_valid(yk[0]):
							return
						S.flash_in(yk[0], 0.3)
						var g = S.cmi(S.prism_mesh(0.7, 0.10, 0.4, 0, 4), {"pal": S.JADE, "alpha": 0.8, "glow": 0.6, "near": 0.8})
						yk[0].add_child(g)
						g.position = Vector3(-0.5, -0.1, 0.05)
						g.rotation.z = -PI * 0.5
						var gt = g.create_tween()
						gt.tween_property(g, "position:x", 0.45, 0.22)
						gt.parallel().tween_method(func(v: float): g.set_instance_shader_parameter("fade", v), 1.0, 0.0, 0.22)
						gt.tween_callback(g.queue_free)
						S.sparkles(pj, yk[0].global_position, {"n": 8, "r": 0.3, "pal": S.JADE, "life": 0.5})), Callable())
	if c is Player:
		Buffs.add("suisho_kyo", 4.0, {"armor": 0.6, "_name": "Kristal Ayna", "_desc": "mermiler saldırgana geri yansır"})
	Sfx.play("clink", c.global_position, 1.3)


# ================================================================== Kesshō Rokkaku Shuriken Ranbu (Kristal Altıgen Shuriken Fırtınası)
## Kaynak: ince, yarı saydam gümüş kristal diskler; içinde kar tanesi deseni (altı kol + yan dişler); çevrede yanıp sönen
## yıldız parıltıları. Atanın çevresinde pırıltı bulutu toplanır, diskler kendi düzleminde dönerek yağar, ardında gümüş
## parıltı izi; çarptığı yerde ince kristal kırıntısı.
static func kessho_rokkaku_shuriken_ranbu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 26.0)
	var from = c.global_position + Vector3.UP * 1.6
	S.sparkles(pj, from, {"n": 34, "r": 2.6, "pal": S.SILVER, "life": 1.3, "vmin": 0.1, "vmax": 0.6})
	S.dust(pj, from, {"n": 20, "r": 1.0, "spread": 180.0, "vmin": 0.5, "vmax": 1.5, "pal": S.SILVER, "life": 0.8})
	var sm = S.disli_mesh(0.46)
	for k in 14:
		pj.after(0.15 + k * 0.05, func():
			if not pj.live(c):
				return
			var star = Node3D.new()
			var ym = S.cmi(sm, {"pal": S.SILVER, "alpha": 0.88, "two": true, "near": 1.0})
			star.add_child(ym)
			# ışık dalgası sürünün içinden sırayla geçer
			var yt = ym.create_tween()
			yt.tween_interval(0.05 + 0.03 * (k % 5))
			yt.tween_callback(S.flash_in.bind(ym, 0.22))
			var q = from + c.face_dir().cross(Vector3.UP) * randf_range(-2.0, 2.0) + Vector3.UP * randf_range(-0.4, 1.0)
			var pr = pj.shot(c, q, pj.aim_at(c, tt, q), 36.0, star, pj.inf(c, "kessho_rokkaku_shuriken_ranbu", 0.15, {"knock": 1.5, "kind": "light", "bleed": 2.0}), tt, false, 1.2, func(p, _h):
				S.chips(pj, p, {"n": 6, "r": 0.2, "vmin": 2.0, "vmax": 5.0, "pal": S.SILVER, "smin": 0.5, "smax": 0.9})
				S.sparkles(pj, p, {"n": 4, "r": 0.2, "pal": S.SILVER, "life": 0.4}))
			pr.spin = Vector3(0, 26, 0)
			S.trail(pr, {"pal": S.SILVER, "n": 16, "life": 0.4, "smin": 0.1, "smax": 0.22}))
	Sfx.play("clink", from, 1.6)


# ================================================================== Suishō Bunshin no Jutsu (Yeşim Kristal Klonu)
## Kaynak: klon, düzensiz yeşim kristal çubuklardan (çatallı eklemli) altıgen kafesin içinde belirir; kafes yüzlerinde soluk
## yeşil cam ve kayan ışık şeritleri. Kafes tabandan tepeye örülür, kısa süre sonra yeşim kırıntılarına ayrılır.
## Klon vurulunca yeşim kristal olup dağılır.
static func suisho_bunshin_no_jutsu(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.5)
	# az yüzlü kristal beden: başı birkaç düzlem, gövde ve uzuvlar uzun kesme yüzler
	var beden = _cached("bunshin_beden", func():
		var st = S.begin()
		S.loft(st, [{"p": Vector3(0, 1.50, 0), "rx": 0.07}, {"p": Vector3(0, 1.62, 0.0), "rx": 0.13, "ry": 0.14, "rot": 0.3}, {"p": Vector3(0, 1.76, -0.01), "rx": 0.12, "ry": 0.13, "rot": 0.3}, {"p": Vector3(0, 1.86, 0), "rx": 0.03}], 5, 0.0, 50)
		S.loft(st, [{"p": Vector3(0, 0.86, 0), "rx": 0.17, "ry": 0.12}, {"p": Vector3(0, 1.05, 0), "rx": 0.14, "ry": 0.11}, {"p": Vector3(0, 1.36, 0), "rx": 0.21, "ry": 0.13}, {"p": Vector3(0, 1.50, 0), "rx": 0.08}], 6, 0.0, 51)
		for sx in [-1.0, 1.0]:
			S.loft(st, [{"p": Vector3(0.09 * sx, 0.90, 0), "rx": 0.10}, {"p": Vector3(0.11 * sx, 0.48, 0.01), "rx": 0.07}, {"p": Vector3(0.12 * sx, 0.06, 0.02), "rx": 0.05}, {"p": Vector3(0.12 * sx, 0.0, -0.06), "rx": 0.06, "ry": 0.03}], 4, 0.0, 52)
			S.loft(st, [{"p": Vector3(0.21 * sx, 1.40, 0), "rx": 0.07}, {"p": Vector3(0.29 * sx, 1.12, 0.0), "rx": 0.055}, {"p": Vector3(0.31 * sx, 0.84, -0.05), "rx": 0.04}], 4, 0.0, 53)
		return S.finish(st))
	for sx in [-1.0, 1.0]:
		var at = pj.gp(c.global_position + c.face_dir().cross(Vector3.UP) * 2.5 * sx)
		var root = Node3D.new()
		S.put(pj, root, at)
		root.rotation.y = c.global_rotation.y - 0.7
		var fm = S.cmi(beden, {"pal": S.JADE, "alpha": 0.78, "sheen": 1.0, "near": 1.0})
		root.add_child(fm)
		S.grow_up(fm, 1.95, 0.32)
		root.create_tween().tween_property(root, "rotation:y", c.global_rotation.y, 0.9)   # dönerken iç yansıma kayar
		S.carpet(pj, at, 1.0, 0.6, {"pal": S.JADE, "t": 0.25, "out": 0.3})
		var tw = root.create_tween()
		tw.tween_interval(0.42)
		tw.tween_callback(func():
			S.shatter(pj, at + Vector3.UP, {"n": 14, "s": 0.18, "r": 0.9, "pal": S.JADE, "v": 4.0}))
		tw.tween_callback(root.queue_free)
		pj.after(0.35, func():
			if pj.live(c):
				pj.decoy(c, at, 10.0, func(pos):
					S.shatter(pj, pos + Vector3.UP, {"n": 16, "s": 0.2, "r": 0.8, "pal": S.JADE, "v": 5.0})
					S.dust(pj, pos + Vector3.UP, {"n": 24, "pal": S.JADE, "spread": 180.0, "vmin": 1.0, "vmax": 4.0})))
	Sfx.play("clink", c.global_position, 1.3)


# ================================================================== Shōton: Kurenai no Kajitsu (Kızıl Meyve)
## Avuçta kızıl kristal yapraklar çiçek gibi açılır, ortasında meyve büyür; fırlatılan meyve dönerek uçar, ardında kızıl
## pırıltı. Çarptığı yerde kıymıklar yağar, dışa eğik kristal dikenleri fışkırır; vurulan kişi Kaynak'taki gibi pembe
## jeodezik kristal kabuğa kapanır (alt yarısı doygun dolgu, beyaz üçgen ağ kenarları, içinde pırıltılar).
static func shoton_kurenai_no_kajitsu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 1.0)
	var fl = Node3D.new()
	var petal = _cached("kurenai_petal", func():
		var st = S.begin()
		S.loft(st, [{"p": Vector3(0, 0, 0), "rx": 0.0}, {"p": Vector3(0, 0.10, 0.05), "rx": 0.075, "ry": 0.014, "up": Vector3(0, 0, 1)}, {"p": Vector3(0, 0.24, 0), "rx": 0.0}], 4, 0.0, 81)
		return S.finish(st))
	var pets: Array = []
	for k in 5:
		var pv = Node3D.new()
		fl.add_child(pv)
		pv.rotation.y = k * TAU / 5.0
		var pm = S.cmi(petal, {"pal": S.CRIMSON, "alpha": 0.9, "near": 0.5})
		pv.add_child(pm)
		pm.position = Vector3(0, 0, 0.02)
		pm.rotation.x = 1.35
		pets.append(pm)
		pm.create_tween().tween_property(pm, "rotation:x", -0.28, 0.34).set_delay(0.10 + k * 0.015).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	var fruit = S.cmi(S.gem_mesh(0.08, 1), {"pal": S.CRIMSON, "alpha": 0.95, "glow": 0.6, "near": 0.5})
	fl.add_child(fruit)
	fruit.position = Vector3.UP * 0.05
	fruit.scale = Vector3.ONE * 0.1
	fruit.create_tween().tween_property(fruit, "scale", Vector3.ONE, 0.4).set_delay(0.1)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		ba.add_child(fl)
	else:
		fl.free()
	pj.after(0.5, func():
		if is_instance_valid(ba):
			ba.queue_free()
		if not pj.live(c):
			return
		var o = pj.hand_pos(c)
		for q in 5:   # dış yüzler ayrılır, kızıl çekirdek içinden fırlar
			var yp = S.cmi(petal, {"pal": S.CRIMSON, "alpha": 0.9, "near": 0.5})
			S.put(pj, yp, o)
			var ya = q * TAU / 5.0
			var yo = Vector3(cos(ya), 0.3, sin(ya))
			yp.rotation = Vector3(0.9, ya, 0)
			var yt = yp.create_tween().set_parallel()
			yt.tween_property(yp, "global_position", o + yo * 0.75, 0.32).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
			yt.tween_property(yp, "rotation:x", 4.0, 0.36)
			S.fade_free(yp, 0.16, 0.2)
		var hold = Node3D.new()
		hold.add_child(S.cmi(S.gem_mesh(0.15, 1), {"pal": S.CRIMSON, "alpha": 0.95, "glow": 0.6, "near": 0.8}))
		var pr = pj.shot(c, o, pj.aim_at(c, tt, o), 22.0, hold, pj.inf(c, "shoton_kurenai_no_kajitsu", 0.6, {"knock": 4.0, "kind": "heavy"}), tt, false, 1.6, func(pp, _h):
			S.shatter(pj, pp, {"n": 18, "s": 0.18, "r": 1.0, "v": 7.0, "up": 6.0, "pal": S.CRIMSON, "life": 1.2})
			S.sparkles(pj, pp, {"n": 24, "r": 1.5, "pal": S.PINK})
			for k in 8:
				var a = k * TAU / 8.0
				var hgt = randf_range(0.9, 1.5)
				var sp = S.cmi(S.prism_mesh(hgt, 0.16, 0.3, k % 4), {"pal": S.PINK, "alpha": 0.8, "near": 1.2})
				S.put(pj, sp, pj.gp(pp + Vector3(cos(a), 0, sin(a)) * 2.0))
				sp.rotation = Vector3(sin(a) * deg_to_rad(40.0), 0, -cos(a) * deg_to_rad(40.0))
				S.grow_up(sp, hgt + 0.05, 0.14, k * 0.015)
				S.fade_free(sp, 1.5, 0.35)
			var hs = pj.hit(c, pp, 3.5, pj.inf(c, "shoton_kurenai_no_kajitsu", 1.4, {"knock": 0.0, "kind": "heavy", "bleed": 3.0}))
			for h in hs:
				if not pj.live(h):
					continue
				var hh = float(h.get("height")) if h.get("height") != null else 1.8
				var shell = S.cmi(S.shell_mesh(snappedf(hh * 0.42, 0.05), snappedf(hh * 1.2, 0.05), 8), {"pal": S.PINK, "alpha": 0.38, "fill": hh * 0.32, "two": true, "near": 1.5})
				pj.scene_add(shell, pj.gp(h.global_position))
				shell.rotation.y = randf() * TAU
				S.grow_up(shell, hh * 1.25, 0.25)
				S.flash_in(shell, 0.35)
				var tws = shell.create_tween()
				tws.tween_interval(2.85)
				tws.tween_callback(func(): S.shatter(pj, shell.global_position + Vector3.UP * hh * 0.5, {"n": 16, "s": 0.22, "r": hh * 0.4, "pal": S.PINK}))
				tws.tween_callback(shell.queue_free)
				pj.st(h, "bind", 2.8))
		pr.spin = Vector3(5, 7, 0)
		S.trail(pr, {"pal": S.CRIMSON, "n": 18, "life": 0.4}))
	Sfx.play("clink", c.global_position, 1.3)


# ================================================================== Shōton: Suishō Yari (Kristal Mızrak)
## Kaynak: uzun, keskin kenarlı gümüş-beyaz kristal mızrak; arkasında yıldız gibi açılan kanat bıçakları, çevresinde
## pırıltılar. Elde pırıltı toplanır; mızrak delip geçer, ardında gümüş iz; değdiği yerde kırılma ve çarpma noktasından
## yıldız biçiminde dışa fışkıran kristal sivriler.
static func shoton_suisho_yari(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 26.0)
	pj.busy(c, 0.9)
	S.sparkles(pj, pj.hand_pos(c) + Vector3.UP * 0.3, {"n": 18, "r": 0.9, "pal": S.SILVER, "life": 0.5, "vmin": 0.2, "vmax": 0.6})
	var boya = {"pal": S.SILVER, "alpha": 0.84, "near": 1.0}
	var tut = Node3D.new()
	S.put(pj, tut, pj.hand_pos(c) + Vector3.UP * 0.3)
	var yari = [_cached("yari_arka", func():
		var st = S.begin()
		S.loft(st, [{"p": Vector3(0, 0, 0.0), "rx": 0.085, "rot": PI * 0.25}, {"p": Vector3(0, 0, 0.9), "rx": 0.105, "rot": PI * 0.25}, {"p": Vector3(0, 0, 1.55), "rx": 0.0}], 4, 0.0, 91)
		return S.finish(st)), _cached("yari_on", func():
		var st = S.begin()
		S.loft(st, [{"p": Vector3(0, 0, 0.0), "rx": 0.085, "rot": PI * 0.25}, {"p": Vector3(0, 0, -1.3), "rx": 0.11, "rot": PI * 0.25}, {"p": Vector3(0, 0, -1.55), "rx": 0.17, "rot": PI * 0.25}, {"p": Vector3(0, 0, -3.1), "rx": 0.0}], 4, 0.0, 92)
		return S.finish(st))]
	for q in 2:
		var ym = S.cmi(yari[q], boya)
		tut.add_child(ym)
		ym.scale = Vector3(0.5, 0.5, 0.02)
		ym.create_tween().tween_property(ym, "scale", Vector3(1, 1, 1.0 if q == 0 else 0.62), 0.30).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
		S.flash_in(ym, 0.35)
	var tk := [tut, c, tt]
	pj.every(0.4, 1.0 / 60.0, func(_i, _k):
		if is_instance_valid(tk[0]) and is_instance_valid(tk[1]) and pj.live(tk[1]):
			var hp = pj.hand_pos(tk[1]) + Vector3.UP * 0.3
			tk[0].global_position = hp
			var yn = pj.aim_at(tk[1], tk[2] if is_instance_valid(tk[2]) else null, hp)
			if yn.length() > 0.1 and absf(yn.normalized().y) < 0.98:
				tk[0].look_at(hp + yn, Vector3.UP), func():
		if is_instance_valid(tk[0]):
			tk[0].queue_free())
	pj.after(0.4, func():
		if not pj.live(c):
			return
		var o = pj.hand_pos(c) + Vector3.UP * 0.3
		var spear = Node3D.new()
		spear.add_child(S.cmi(yari[0], boya))
		var on = S.cmi(yari[1], boya)
		spear.add_child(on)
		on.scale = Vector3(1, 1, 0.62)   # atışta uzun uç ileri kilitlenir
		on.create_tween().tween_property(on, "scale:z", 1.0, 0.07).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		S.flash_in(on, 0.2)
		var pr = pj.shot(c, o, pj.aim_at(c, tt, o), 34.0, spear, pj.inf(c, "shoton_suisho_yari", 1.6, {"knock": 14.0, "kind": "heavy", "bleed": 2.0}), tt, true, 1.4, func(pp, _h):
			S.shatter(pj, pp, {"n": 10, "s": 0.2, "r": 0.5, "pal": S.SILVER, "v": 5.0})
			var root = Node3D.new()
			S.put(pj, root, pj.gp(pp))
			for k in 5:
				var dv = Vector3(randf_range(-1, 1), randf_range(0.3, 1.0), randf_range(-1, 1)).normalized()
				var hgt = randf_range(1.0, 1.8)
				var sp = S.cmi(S.prism_mesh(hgt, 0.14, 0.4, k % 4), {"pal": S.SILVER, "alpha": 0.85, "near": 1.2})
				root.add_child(sp)
				sp.basis = Basis.looking_at(dv, Vector3.UP if absf(dv.y) < 0.95 else Vector3.RIGHT) * Basis(Vector3.RIGHT, -PI * 0.5)
				S.grow_up(sp, hgt + 0.05, 0.12)
			var tw = root.create_tween()
			tw.tween_interval(1.7)
			tw.tween_callback(func(): _sink(root, 1.9, 0.3)))
		S.trail(pr, {"pal": S.SILVER, "n": 26, "life": 0.5, "r": 0.3}))
	Sfx.play("whoosh", c.global_position, 0.9)


# ================================================================== Shōton: Suishō Hadō (Kristal Hapis Dalgası)
## Kaynak: atanın önünde pembe pırıltılı kristal tozu bulutu dalga dalga ileri savrulur, içinde iri pembe kristal parçaları
## süzülür; değdiği düşman Kaynak'taki gibi yüzlü pembe kristal mücevherin içine hapsolur (alt kısmı doygun dolgu,
## kalın beyaz kenarlar), süre sonunda mücevher kırılır.
static func shoton_suisho_hado(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.2)
	var d = pj.fwd(c, t)
	for k in 6:
		pj.after(0.2 + k * 0.08, func():
			if not pj.live(c):
				return
			var p = c.global_position + Vector3.UP * 1.0 + d * (2.0 + k * 2.4)
			S.dust(pj, p, {"n": 26, "r": 1.0 + k * 0.4, "dir": d, "spread": 60.0, "vmin": 1.0, "vmax": 3.0, "pal": S.PINK, "life": 0.9})
			S.sparkles(pj, p, {"n": 6, "r": 1.0 + k * 0.4, "pal": S.PINK, "life": 0.7})
			var gem = S.particles({"mesh": S.gem_mesh(0.2, k % 4), "mat": S.crystal_mat(), "n": 4, "life": 1.1, "r": 0.8 + k * 0.3, "dir": d, "spread": 40.0,
				"vmin": 0.8, "vmax": 2.0, "g": Vector3(0, -0.3, 0), "smin": 0.7, "smax": 1.3, "cols": [Color(1, 1, 1, 1), Color(1, 1, 1, 1), Color(1, 1, 1, 0.0)], "alpha": 0.85, "pal": S.PINK})
			S.put(pj, gem, p)
			gem.emitting = true
			S.free_later(pj, gem, 1.6))
	pj.after(0.6, func():
		for e in pj.enemies_near(c, c.global_position + d * 8.0, 8.0):
			if not (is_instance_valid(e) and not e.is_dead()):
				continue
			var v = e.global_position - c.global_position
			v.y = 0
			if v.normalized().dot(d) < 0.3:
				continue
			_prison(pj, c, e, 3.0, 6, 0.8)
			e.take_hit(pj.inf(c, "shoton_suisho_hado", 0.8, {"knock": 0.0, "kind": "heavy"})))
	Sfx.play("clink", c.global_position, 0.8)


## Kristal hapis: hedefin çevresinde yüzlü pembe mücevher (gerçek boyda), ayak dibinde altıgen halı; süre sonunda kırılır
static func _prison(pj: PathJutsu, c: Node3D, tt: Node3D, dur: float, sides: int, s: float) -> void:
	var at = pj.gp(tt.global_position)
	S.kabuk(pj, tt, dur, 1)   # dalganın geçtiği yerde küçük yüzler filizlenir, birleşince kabuk kapanır
	S.carpet(pj, at, 1.5, dur, {"t": 0.3, "out": 0.4})
	pj.st(tt, "bind", dur + 0.3)
	Combat.popup_text(at + Vector3.UP * 3.4, "Kristale hapsoldu!", PINK_C)


# ================================================================== Shōton: Suishō Hari (Kristal İğneler)
## Kaynak: iri, yüzlü, uçları sivri pembe kristal iğneler (beyaz kenar, koyu pembe yüzler). Elden yelpaze gibi on iğne
## fırlar, ardında pırıltı; değdiği yerde yerden çalı gibi açılan sivri pembe kristal demeti fışkırır ve söner.
static func shoton_suisho_hari(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	pj.busy(c, 0.8)
	var needle = S.prism_mesh(1.3, 0.035, 0.7, 0, 4)
	for k in 10:
		pj.after(0.2 + k * 0.03, func():
			if not pj.live(c):
				return
			var o = pj.hand_pos(c)
			var dir = pj.aim_at(c, tt, o).rotated(Vector3.UP, randf_range(-0.15, 0.15))
			var nd = Node3D.new()
			var nm = S.cmi(needle, {"pal": S.PINK, "alpha": 0.93, "near": 1.0})
			nd.add_child(nm)
			nm.rotation.x = -PI * 0.5   # +Y ucu ileriye (-Z)
			nm.position = Vector3(0, 0, 0.6)
			var pr = pj.shot(c, o, dir, 40.0, nd, pj.inf(c, "shoton_suisho_hari", 0.22, {"knock": 2.0, "kind": "light", "bleed": 1.0}), null, false, 0.9, func(pp, _h):
				_bloom(pj, pp, dir))
			if k % 2 == 0:
				S.trail(pr, {"n": 10, "life": 0.3, "smin": 0.08, "smax": 0.16}))
	Sfx.play("whoosh", c.global_position, 1.6)


## Yerden çalı gibi açılan pembe kristal demeti (1.8 sn)
static func _bloom(pj: PathJutsu, at: Vector3, d: Vector3) -> void:
	var root = Node3D.new()
	S.put(pj, root, at - d * 0.12)
	var ek = -d   # rozet, iğnenin geldiği yöne açılır
	var sd = S_yan(ek)
	var su = ek.cross(sd).normalized()
	for kat in 2:
		for k in 6:
			var a = (k + kat * 0.5) * TAU / 6.0
			var yn = ((sd * cos(a) + su * sin(a)) * (1.0 if kat == 0 else 0.55) + ek * (0.35 if kat == 0 else 0.9)).normalized()
			var L = 0.30 if kat == 0 else 0.22
			var sp = S.cmi(S.prism_mesh(L, 0.045, 0.2, k % 4, 4), {"pal": S.PINK, "alpha": 0.9, "near": 0.8})
			root.add_child(sp)
			sp.basis = Basis.looking_at(yn, Vector3.UP if absf(yn.y) < 0.95 else Vector3.RIGHT) * Basis(Vector3.RIGHT, -PI * 0.5)
			S.grow_up(sp, L + 0.02, 0.14, kat * 0.06 + k * 0.012)
	S.sparkles(pj, at, {"n": 4, "r": 0.2, "life": 0.4, "smin": 0.1, "smax": 0.2})
	var tw = root.create_tween()
	tw.tween_interval(1.5)
	tw.tween_callback(func(): _sink(root, 0.35, 0.3))


static func S_yan(d: Vector3) -> Vector3:
	var x = d.cross(Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT)
	return x.normalized() if x.length() > 0.001 else Vector3.RIGHT


# ================================================================== Shōton: Hashō Kōryū (Kırık Kristal İnen Ejder)
## Kaynak yok, tasarım: atanın arkasında yerde altıgen kristal halısı yayılır, pembe kristal ejder başı (altıgen kesitli
## kafatası, açık çene, geriye uzanan prizma boynuzlar, beyaz parlayan gözler) beyaz parıltıyla oluşur; gövdesi sırtı
## prizma pullu altıgen halkalardan, başın kıvrılarak çizdiği yolu izler, yol boyunca pırıltı dökülür. Hedefe dalınca kristal
## patlar, yer altıgen kristalle kaplanır, dışa eğik sütunlar fışkırır; gövde halka halka kırılıp dağılır.
static func shoton_hasho_koryu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 30.0)
	pj.busy(c, 1.4)
	var a = c.global_position + Vector3.UP * 2.0 - c.face_dir() * 1.5
	var b2 = (tt.global_position if is_instance_valid(tt) else c.global_position + pj.fwd(c, t) * 22.0)
	S.carpet(pj, c.global_position - c.face_dir() * 1.5, 3.2, 1.2, {"t": 0.35})
	S.sparkles(pj, a, {"n": 24, "r": 1.4, "life": 0.7})
	var head = Node3D.new()
	pj.scene_add(head, a)
	var hm = _hasho_head()
	head.add_child(hm)
	hm.scale = Vector3.ONE * 0.3
	hm.create_tween().tween_property(hm, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK)
	for ch in hm.get_children():
		if ch is GeometryInstance3D:
			S.flash_in(ch, 0.4)
	S.free_later(pj, head, 4.0)
	S.trail(head, {"n": 30, "life": 0.6, "r": 0.6, "smin": 0.14, "smax": 0.3})
	_hasho_body(pj, head)
	pj.after(0.3, func():
		pj.slither(head, a + Vector3.UP * 3.0, b2, 1.0, 2.2, func():
			S.shatter(pj, b2 + Vector3.UP, {"n": 22, "s": 0.3, "r": 1.5, "v": 7.0, "up": 5.0})
			pj.shake(0.6)
			S.carpet(pj, b2, 4.5, 2.2, {"t": 0.35})
			for k in 10:
				var an = k * TAU / 10.0
				var hgt = randf_range(1.2, 2.4)
				var sp = S.cmi(S.prism_mesh(snappedf(hgt, 0.1), randf_range(0.2, 0.32), 0.45, k % 4), {"pal": S.PINK, "alpha": 0.82, "near": 1.5})
				S.put(pj, sp, pj.gp(b2 + Vector3(cos(an), 0, sin(an)) * randf_range(0.8, 3.0)))
				sp.rotation = Vector3(sin(an) * deg_to_rad(30.0), randf() * TAU, -cos(an) * deg_to_rad(30.0))
				S.grow_up(sp, hgt + 0.05, 0.15, k * 0.02)
				var tw = sp.create_tween()
				tw.tween_interval(2.5)
				tw.tween_callback(func(): _sink(sp, hgt + 0.1, 0.35))
			pj.hit(c, b2 + Vector3.UP, 3.8, pj.inf(c, "shoton_hasho_koryu", 2.4, {"knock": 16.0, "launch": 4.0, "kind": "heavy"}))
			pj.after(0.3, func():
				if is_instance_valid(head):
					head.queue_free())))
	Sfx.play("roar", c.global_position, 1.3)


## Kristal ejder başı (ileri -Z, ~2.4 m)
static func _hasho_head() -> Node3D:
	var root = Node3D.new()
	var skull = _cached("hasho_skull", func():
		var st = S.begin()
		S.loft(st, [{"p": Vector3(0, 0.1, 0.7), "rx": 0.6, "ry": 0.55}, {"p": Vector3(0, 0.2, 0.1), "rx": 0.7, "ry": 0.6}, {"p": Vector3(0, 0.15, -0.7), "rx": 0.5, "ry": 0.38},
			{"p": Vector3(0, 0.1, -1.4), "rx": 0.32, "ry": 0.24}, {"p": Vector3(0, 0.05, -1.65), "rx": 0.0}], 6, 0.0, 111)
		S.loft(st, [{"p": Vector3(0, -0.3, 0.3), "rx": 0.48, "ry": 0.2}, {"p": Vector3(0, -0.55, -0.7), "rx": 0.34, "ry": 0.14}, {"p": Vector3(0, -0.66, -1.35), "rx": 0.0}], 6, 0.0, 112)
		for sx in [-1.0, 1.0]:
			S.loft(st, [{"p": Vector3(0.3 * sx, 0.55, 0.3), "rx": 0.14}, {"p": Vector3(0.55 * sx, 1.0, 1.4), "rx": 0.09}, {"p": Vector3(0.7 * sx, 1.25, 2.3), "rx": 0.0}], 6, 0.0, 113)
			S.loft(st, [{"p": Vector3(0.5 * sx, 0.1, 0.5), "rx": 0.1}, {"p": Vector3(1.0 * sx, 0.0, 1.3), "rx": 0.0}], 6, 0.0, 114)
			for i in 3:
				S.loft(st, [{"p": Vector3(0.28 * sx, -0.1, -0.5 - i * 0.3), "rx": 0.05}, {"p": Vector3(0.27 * sx, -0.38, -0.52 - i * 0.3), "rx": 0.0}], 4, 0.0, 115)
		return S.finish(st))
	root.add_child(S.cmi(skull, {"pal": S.PINK, "alpha": 0.86, "glow": 0.2, "near": 2.0}))
	# geniş alın ışığı tepede tek parça başlar, iki göz çukuruna ayrılır
	var isik = _cached("hasho_alin", func():
		var st = S.begin()
		S.loft(st, [{"p": Vector3(0, 0.79, 0.35), "rx": 0.0}, {"p": Vector3(0, 0.74, 0.0), "rx": 0.17, "ry": 0.025}, {"p": Vector3(0, 0.64, -0.32), "rx": 0.13, "ry": 0.025}, {"p": Vector3(0, 0.55, -0.55), "rx": 0.0}], 4, 0.0, 130)
		for sx in [-1.0, 1.0]:
			S.loft(st, [{"p": Vector3(0.08 * sx, 0.69, -0.12), "rx": 0.05, "ry": 0.02}, {"p": Vector3(0.30 * sx, 0.56, -0.30), "rx": 0.055, "ry": 0.03}, {"p": Vector3(0.40 * sx, 0.40, -0.55), "rx": 0.085, "ry": 0.05}, {"p": Vector3(0.34 * sx, 0.33, -0.86), "rx": 0.0}], 4, 0.0, 131)
		return S.finish(st))
	root.add_child(S.cmi(isik, {"pal": S.SILVER, "alpha": 1.0, "flash": 0.85, "glow": 1.0, "near": 1.5}))
	return root


## Kristal gövde: başın yolunu izleyen 18 altıgen halka (sırtında prizma pul); baş yok olunca halkalar uçtan kırılır
static func _hasho_body(pj: PathJutsu, head: Node3D) -> void:
	var seg = _cached("hasho_seg", func():
		var st = S.begin()
		# geçmeli prizma: önü dar boyun, arkası geniş ağız; bir sonraki halka içine oturur
		S.loft(st, [{"p": Vector3(0, 0, -0.95), "rx": 0.34, "rot": 0.0}, {"p": Vector3(0, 0, -0.42), "rx": 0.62}, {"p": Vector3(0, 0, 0.35), "rx": 0.76}, {"p": Vector3(0, 0, 0.62), "rx": 0.60}], 6, 0.0, 121, true, true)
		for i in 3:
			var a = -0.6 + i * 0.6
			S.loft(st, [{"p": Vector3(sin(a) * 0.60, cos(a) * 0.60, -0.1), "rx": 0.17, "ry": 0.10}, {"p": Vector3(sin(a) * 1.05, cos(a) * 1.05, 0.75), "rx": 0.0}], 4, 0.0, 122 + i)
		return S.finish(st))
	var root = Node3D.new()
	S.put(pj, root, head.global_position)
	var n = 18
	var segs: Array = []
	for i in n:
		var mi = S.cmi(seg, {"pal": S.PINK, "alpha": 0.82, "near": 2.0})
		root.add_child(mi)
		mi.top_level = true
		mi.visible = false
		segs.append(mi)
	var hist: Array = [head.global_position]
	var wh = weakref(head)
	var s0 = {"head": head.global_position, "dead": false, "tk": 0}
	var sp = 0.85
	var root_kutu := [root]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var upd = func(_tn: float):
		var root_can = VFX.canli(root_kutu)
		if not is_instance_valid(root_can):
			return
		var hd = wh.get_ref()
		if hd != null and is_instance_valid(hd):
			var hp: Vector3 = hd.global_position
			if hp.distance_to(hist[hist.size() - 1]) > 0.15:
				hist.append(hp)
				if hist.size() > 300:
					hist.pop_front()
			s0["head"] = hp
		elif not s0["dead"]:
			s0["dead"] = true
			for ii in n:
				var sg0: MeshInstance3D = segs[ii]
				if sg0.visible and ii % 2 == 0:
					S.shatter(pj, sg0.global_position, {"n": 4, "s": 0.2, "r": 0.5, "v": 3.0, "up": 2.0, "life": 0.8})
			root_can.queue_free()
			return
		var pa: Vector3 = s0["head"]
		var acc = 0.0
		var need = sp * 1.5
		var bi = hist.size() - 1
		var i = 0
		while i < n and bi >= 0:
			var pb: Vector3 = hist[bi]
			var lab = pa.distance_to(pb)
			if lab > 0.0001 and acc + lab >= need:
				var q = pa.lerp(pb, (need - acc) / lab)
				var sg: MeshInstance3D = segs[i]
				sg.visible = true
				sg.global_position = q
				var f = (pa - pb).normalized()
				sg.global_basis = Basis.looking_at(f, Vector3.UP if absf(f.y) < 0.97 else Vector3.RIGHT).scaled(Vector3.ONE * lerpf(1.0, 0.35, float(i) / (n - 1)))
				i += 1
				need += sp
				continue
			acc += lab
			pa = pb
			bi -= 1
		s0["tk"] += 1
		for q in n:   # yüz yansıması baştan kuyruğa sırayla yürür
			segs[q].set_instance_shader_parameter("flash", pow(maxf(0.0, sin(float(s0["tk"]) * 0.13 - q * 0.75)), 6.0) * 0.7)
		if int(s0["tk"]) % 9 == 0:
			var sgs: MeshInstance3D = segs[randi() % n]
			if sgs.visible:
				S.sparkles(pj, sgs.global_position, {"n": 4, "r": 0.5, "life": 0.5})
	var tw = root.create_tween()
	tw.tween_method(upd, 0.0, 5.0, 5.0)
	tw.tween_callback(func():
		if is_instance_valid(root):
			root.queue_free())


# ================================================================== Kesshō Gokakurō: beşgen taban, tek odakta buluşan beş eğik yüz
static func shoton_kessho_gokakuro(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.7)
	if tt == null:
		return
	var dur := 4.5
	var at = pj.gp(tt.global_position)
	var root = Node3D.new()
	S.put(pj, root, at)
	var cam: Camera3D = pj.get_viewport().get_camera_3d()
	if cam:   # ön yüz kameraya bakar ve daha saydamdır
		var v = cam.global_position - at
		root.rotation.y = -atan2(v.z, v.x)
	var R := 1.75
	var H := 4.1
	for k in 5:
		var kk = (k + 1) % 5   # ön yüz en son yükselir
		var a0 = (kk - 0.5) * TAU / 5.0
		var a1 = (kk + 0.5) * TAU / 5.0
		var on = kk == 0
		var yz = _cached("gokaku_%d" % kk, func():
			var st = S.begin()
			var p0 = Vector3(cos(a0), 0, sin(a0)) * R
			var p1 = Vector3(cos(a1), 0, sin(a1)) * R
			var tp = Vector3.UP * H
			for q in 4:   # yüz dört kata bölünür: her kat ayrı ışık alır
				var f0 = q / 4.0
				var f1 = (q + 1) / 4.0
				S.quad(st, p0.lerp(tp, f0), p1.lerp(tp, f0), p1.lerp(tp, f1), p0.lerp(tp, f1), Vector3.UP * H * 0.3)
			return S.finish(st))
		var mi = S.cmi(yz, {"pal": S.PINK, "alpha": 0.22 if on else 0.55, "two": true, "near": 1.4})
		root.add_child(mi)
		S.grow_up(mi, H + 0.05, 0.26, 0.05 * k)
		# köşe dikmesi: beşgen tabanın köşeleri belirgin
		var dk = S.cmi(S.prism_mesh(1.15, 0.17, 0.5, k % 4, 5), {"pal": S.PINK, "alpha": 0.9, "near": 1.2})
		root.add_child(dk)
		dk.position = Vector3(cos(a0), 0, sin(a0)) * R
		dk.rotation = Vector3(-sin(a0) * 0.28, 0, cos(a0) * 0.28)
		S.grow_up(dk, 1.2, 0.18, 0.03 * k)
	pj.after(0.42, func(): S.sparkles(pj, at + Vector3.UP * H, {"n": 12, "r": 0.15, "life": 0.7, "smin": 0.3, "smax": 0.7}))   # beş yüzün odağı
	var kt := [root]
	pj.get_tree().create_timer(dur + 0.25).timeout.connect(func():
		if is_instance_valid(kt[0]) and is_instance_valid(pj):
			S.shatter(pj, at + Vector3.UP * 1.6, {"n": 18, "s": 0.26, "r": 1.1, "pal": S.PINK, "v": 6.0})
			kt[0].queue_free())
	pj.st(tt, "bind", dur + 0.3)
	Combat.popup_text(at + Vector3.UP * 3.4, "Kristale hapsoldu!", PINK_C)
	Sfx.play("clink", tt.global_position, 0.8)


# ================================================================== Suishōrō: kristal ayaktan omza yürür, son yüz başın önünde kapanır
static func _govde_hapsi(pj: PathJutsu, tt: Node3D, dur: float) -> void:
	S.kabuk(pj, tt, dur, 0, S.PINK, 0.46)
	pj.st(tt, "bind", dur + 0.3)
	Combat.popup_text(pj.gp(tt.global_position) + Vector3.UP * 3.4, "Kristale hapsoldu!", PINK_C)


static func shoton_suishoro_no_jutsu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 0.7)
	if tt == null:
		return
	_govde_hapsi(pj, tt, 3.5)
	S.carpet(pj, tt.global_position, 1.4, 2.6, {"t": 0.25, "out": 0.5})
	var kutu := [tt, c]
	pj.every(3.5, 0.5, func(_i, _k):
		var x = VFX.canli([kutu[0]]) if is_instance_valid(kutu[0]) else null
		if pj.live(x) and is_instance_valid(kutu[1]):
			x.take_hit(pj.inf(kutu[1], "shoton_suishoro_no_jutsu", 0.15, {"knock": 0.0, "kind": "light"})), Callable())
	Sfx.play("clink", tt.global_position, 1.0)


# ================================================================== Suishō Toge: kunainin gölgesini izleyen, uçuş yönüne yatan dikenler
static func shoton_suisho_toge(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var d = pj.fwd(c, t)
	var yan = d.cross(Vector3.UP).normalized()
	var ku = Node3D.new()
	var b = MB.new()
	CharacterModel._kunai_mesh(b)
	var km = MeshInstance3D.new()
	km.mesh = b.build(Props.toon())
	ku.add_child(km)
	S.put(pj, ku, pj.hand_pos(c))
	ku.look_at(ku.global_position + d, Vector3.UP)
	km.rotation.x = -PI * 0.5
	S.trail(ku, {"n": 14, "life": 0.3, "smin": 0.08, "smax": 0.16})
	var golge = MeshInstance3D.new()
	var gm = PlaneMesh.new()
	gm.size = Vector2(0.28, 1.1)
	golge.mesh = gm
	var gmat = StandardMaterial3D.new()
	gmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	gmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	gmat.albedo_color = Color(0.20, 0.05, 0.13, 0.55)
	golge.material_override = gmat
	S.put(pj, golge, pj.gp(c.global_position) + Vector3.UP * 0.06)
	golge.rotation.y = atan2(-d.x, -d.z)
	var o0 = c.global_position
	var kk := [ku, golge]
	pj.every(0.72, 1.0 / 60.0, func(_i, k):
		var q = o0 + d * (1.0 + k * 17.0)
		var g = pj.gp(q)
		if is_instance_valid(kk[0]):
			kk[0].global_position = g + Vector3.UP * lerpf(1.35, 1.0, k)
		if is_instance_valid(kk[1]):
			kk[1].global_position = g + Vector3.UP * 0.06, func():
		for x in kk:
			if is_instance_valid(x):
				x.queue_free())
	for k in 9:
		pj.after(0.15 + k * 0.06, func():
			if not pj.live(c):
				return
			var p = pj.gp(c.global_position + d * (2.0 + k * 1.6) + yan * randf_range(-0.5, 0.5))
			var boy = 0.95 + k * 0.10
			for q in 3:
				var L = boy * [1.0, 0.62, 0.5][q]
				var sp = S.cmi(S.prism_mesh(snappedf(L, 0.05), 0.17 - q * 0.03, snappedf(L * 0.6, 0.05), (k + q) % 4, 5), {"pal": S.PINK, "alpha": 0.88, "near": 1.3})
				S.put(pj, sp, p + yan * [0.0, 0.26, -0.26][q] - d * [0.0, 0.2, 0.1][q] - Vector3.UP * 0.08)
				var yn = (Vector3.UP + d * 0.75 + yan * [0.0, 0.18, -0.18][q]).normalized()   # hepsi uçuş yönüne yatık
				sp.basis = Basis.looking_at(yn, yan) * Basis(Vector3.RIGHT, -PI * 0.5)
				S.grow_up(sp, L + 0.06, 0.11, q * 0.02)
				var tw = sp.create_tween()
				tw.tween_interval(1.9)
				tw.tween_callback(func(): _sink(sp, L + 0.1, 0.3))
			S.chips(pj, p + Vector3.UP * 0.2, {"n": 5, "r": 0.2, "dir": (Vector3.UP + d).normalized(), "spread": 35.0, "vmin": 2.0, "vmax": 5.0})
			var vur = pj.hit(c, p + Vector3.UP * 0.8, 1.3, pj.inf(c, "shoton_suisho_toge", 0.3, {"knock": 4.0, "launch": 3.0, "kind": "heavy"}))
			if not vur.is_empty() and is_instance_valid(vur[0]):   # değen dikenden kristal kopar
				S.sparkles(pj, vur[0].global_position + Vector3.UP, {"n": 7, "r": 0.3, "life": 0.4})
				S.chips(pj, vur[0].global_position + Vector3.UP * 0.8, {"n": 8, "r": 0.2, "dir": (Vector3.UP + d).normalized(), "spread": 50.0, "vmin": 3.0, "vmax": 7.0}))
	Sfx.play("clink", c.global_position, 1.0)


# ================================================================== Suishō Meikyū: tek tomurcuk → eşkenar taç yapraklarından dev kubbe
static func _kubbe_yaprak(kat: int) -> ArrayMesh:
	return _cached("meikyu_yaprak_%d" % kat, func():
		var st = S.begin()
		var R = 6.9 - kat * 0.35
		var H = 6.4 - kat * 0.25
		var n = 5
		var sol = []
		var sag = []
		var orta = []
		for i in n + 1:
			var f = float(i) / n
			var th = f * deg_to_rad(86.0)
			var w = [0.55, 2.25, 2.55, 1.9, 0.95, 0.05][i]   # eşkenar: ortada geniş, uçta tek nokta
			var p = Vector3(cos(th) * R, sin(th) * H, 0)
			orta.append(p * 1.05)
			sol.append(p + Vector3(0, 0, w))
			sag.append(p - Vector3(0, 0, w))
		for i in n:
			S.quad(st, orta[i], sol[i], sol[i + 1], orta[i + 1], Vector3.UP)
			S.quad(st, orta[i], sag[i], sag[i + 1], orta[i + 1], Vector3.UP)
		return S.finish(st))


static func shoton_suisho_meikyu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 1.2)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 8.0)
	# önce tek tomurcuk
	var tom = Node3D.new()
	S.put(pj, tom, at)
	var tp = _cached("meikyu_tomurcuk", func():
		var st = S.begin()
		S.loft(st, [{"p": Vector3(0, 0, 0), "rx": 0.0}, {"p": Vector3(0, 0.45, 0.16), "rx": 0.24, "ry": 0.03, "up": Vector3(0, 0, 1)}, {"p": Vector3(0, 1.05, 0.0), "rx": 0.0}], 4, 0.0, 140)
		return S.finish(st))
	for k in 6:
		var pv = Node3D.new()
		tom.add_child(pv)
		pv.rotation.y = k * TAU / 6.0
		var ym = S.cmi(tp, {"pal": S.CRIMSON, "alpha": 0.88, "near": 1.0})
		pv.add_child(ym)
		S.grow_up(ym, 1.1, 0.18)
		var yt = ym.create_tween()
		yt.tween_interval(0.24)
		yt.tween_property(ym, "rotation:x", 1.15, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	S.sparkles(pj, at + Vector3.UP * 0.6, {"n": 10, "r": 0.4, "pal": S.CRIMSON})
	var tk := [tom]
	pj.after(0.5, func():
		if is_instance_valid(tk[0]):
			tk[0].queue_free()
		# taç yapraklar tabandan açılır, uçları yükselerek uzaklaşır ve tepede kapanır
		var kub = Node3D.new()
		S.put(pj, kub, at)
		for kat in 2:
			for k in 9:
				var pv = Node3D.new()
				kub.add_child(pv)
				pv.rotation.y = (k + 0.5 * kat) * TAU / 9.0
				var ym = S.cmi(_kubbe_yaprak(kat), {"pal": S.CRIMSON, "alpha": 0.40 if kat == 0 else 0.30, "sheen": 0.35, "two": true, "near": 3.2})
				pv.add_child(ym)
				ym.scale = Vector3(0.12, 1.0, 0.12)
				S.grow_up(ym, 6.9, 0.55, kat * 0.08 + k * 0.012)
				ym.create_tween().tween_property(ym, "scale", Vector3.ONE, 0.42).set_delay(kat * 0.08).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		S.carpet(pj, at, 7.0, 5.2, {"pal": S.CRIMSON, "t": 0.5, "out": 0.6})
		var kt := [kub]
		pj.get_tree().create_timer(6.0).timeout.connect(func():
			if is_instance_valid(kt[0]) and is_instance_valid(pj):
				S.shatter(pj, at + Vector3.UP * 3.0, {"n": 20, "s": 0.32, "r": 4.0, "pal": S.CRIMSON, "v": 4.0, "up": 3.0})
				_sink(kt[0], 6.9, 0.45))
		pj.every(6.0, 0.5, func(i, _k):
			if not is_instance_valid(c):
				return
			for e in pj.enemies_near(c, at, 7.0):
				pj.st(e, "slow", 0.6)
				if i % 2 == 0:
					e.take_hit(pj.inf(c, "shoton_suisho_meikyu", 0.15, {"knock": 0.0, "kind": "light"})), Callable()))
	Sfx.play("clink", at, 0.7)


# ================================================================== Shuriken Ranbu: omuzdan bele inen kurdeleye dizili çarklar
static func shoton_shuriken_ranbu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 20.0)
	var N := 12
	var rig = Node3D.new()
	c.add_child(rig)
	var yol = func(f: float) -> Vector3:   # omuzdan (f=0) bele (f=1) sarılan sarmal
		var a = f * TAU * 1.55
		var r = 0.62 + 0.42 * f
		return Vector3(cos(a) * r, lerpf(1.72, 0.85, f), sin(a) * r)
	var kur = _cached("ranbu_kurdele", func():
		var st = S.begin()
		for i in 30:
			var f0 = i / 30.0
			var f1 = (i + 1) / 30.0
			var p0: Vector3 = yol.call(f0)
			var p1: Vector3 = yol.call(f1)
			var w = Vector3.UP * 0.055
			S.quad(st, p0 - w, p1 - w, p1 + w, p0 + w, Vector3(0, p0.y, 0))
		return S.finish(st))
	var km = S.cmi(kur, {"pal": S.PINK, "alpha": 0.62, "sheen": 1.0, "two": true, "near": 0.9})
	rig.add_child(km)
	S.flash_in(km, 0.4)
	var stars = []
	for k in N:
		var sh = S.cmi(S.disli_mesh(0.24), {"pal": S.PINK, "alpha": 0.92, "two": true, "near": 0.9})
		rig.add_child(sh)
		sh.scale = Vector3.ONE * 0.02
		sh.create_tween().tween_property(sh, "scale", Vector3.ONE, 0.16).set_delay(k * 0.022).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		stars.append(sh)
	var rk := [rig]
	pj.every(1.05, 1.0 / 60.0, func(_i, k):
		if not is_instance_valid(rk[0]):
			return
		rk[0].rotation.y = k * TAU * 2.6
		for q in stars.size():
			if is_instance_valid(stars[q]):
				stars[q].position = yol.call((q + 0.5) / N)
				stars[q].rotation = Vector3(0.35, k * 34.0 + q, 0), func():
		if is_instance_valid(rk[0]):
			rk[0].queue_free())
	for k in N:   # baştan (omuzdan) sırayla boşalır
		pj.after(0.75 + k * 0.02, func():
			var sh = stars[k] if is_instance_valid(stars[k]) else null
			if sh == null:
				return
			var from = sh.global_position
			sh.queue_free()
			if not pj.live(c):
				return
			var dir = (pj.aim_at(c, tt, from) if is_instance_valid(tt) and k % 2 == 0 else Vector3(cos(k * 0.52), 0.05, sin(k * 0.52)))
			var pm = Node3D.new()
			var ym = S.cmi(S.disli_mesh(0.30), {"pal": S.PINK, "alpha": 0.95, "two": true, "near": 0.9})
			pm.add_child(ym)
			var pr = pj.shot(c, from, dir, 30.0, pm, pj.inf(c, "shoton_shuriken_ranbu", 0.3, {"knock": 3.0, "kind": "light", "bleed": 1.5}), null, false, 0.9, func(p, _h):
				S.chips(pj, p, {"n": 5, "r": 0.15, "vmin": 2.0, "vmax": 5.0, "smin": 0.5, "smax": 0.9})
				S.sparkles(pj, p, {"n": 4, "r": 0.2, "life": 0.4}))
			if pr:
				pr.spin = Vector3(0, 30, 0)
				S.trail(pr, {"n": 10, "life": 0.3, "smin": 0.08, "smax": 0.18}))
	pj.after(0.76, func():
		if is_instance_valid(km):
			S.fade_free(km, 0.05, 0.22))
	Sfx.play("whoosh", c.global_position, 1.4)


# ================================================================== Hachi no Jin: eşit aralıklı sekiz sütun, araları tabandan örülür
static func shoton_suishoheki_hachi_no_jin(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.8)
	var at = c.global_position
	var R := 3.2
	var root = Node3D.new()
	S.put(pj, root, at)
	for k in 8:
		var a = k * TAU / 8.0
		var p = pj.gp(at + Vector3(cos(a), 0, sin(a)) * R)
		var h = 3.3 if k % 2 == 0 else 2.9
		var col = S.cmi(S.egik_sutun(h, 0.36, 0.8, k), {"pal": S.PINK, "alpha": 0.86, "near": 1.8})
		root.add_child(col)
		col.global_position = p
		S.grow_up(col, h + 0.4, 0.2, k * 0.04)
		# ara yüz: tabandan yukarı örülen üçgen ağ
		var a2 = (k + 1) * TAU / 8.0
		var q0 = p - at
		var q1 = pj.gp(at + Vector3(cos(a2), 0, sin(a2)) * R) - at
		var st = S.begin()
		for i in 5:
			var y0 = Vector3.UP * (i * 0.46)
			var y1 = Vector3.UP * ((i + 1) * 0.46)
			var o0 = q0.lerp(q1, 0.5) * (1.0 + 0.05 * (i % 2))
			var o1 = q0.lerp(q1, 0.5) * (1.0 + 0.05 * ((i + 1) % 2))
			S.quad(st, q0 + y0, o0 + y0, o1 + y1, q0 + y1, Vector3.UP, true)
			S.quad(st, o0 + y0, q1 + y0, q1 + y1, o1 + y1, Vector3.UP, true)
		var pn = S.cmi(S.finish(st), {"pal": S.PINK, "alpha": 0.30, "sheen": 0.5, "two": true, "near": 2.2})
		root.add_child(pn)
		S.grow_up(pn, 2.6, 0.55, 0.30 + k * 0.03)
	S.carpet(pj, at, 3.9, 5.0, {"t": 0.4, "out": 0.5})
	var rk := [root]
	pj.get_tree().create_timer(6.0).timeout.connect(func():
		if is_instance_valid(rk[0]) and is_instance_valid(pj):
			_sink(rk[0], 3.8, 0.4))
	Buffs.add("suishoheki", 6.0, {"armor": 0.4, "_name": "Kristal Duvar", "_desc": "sekiz kristal sütun koruyor"})
	pj.every(6.0, 0.5, func(_i, _k):
		if not is_instance_valid(c):
			return
		for e in pj.enemies_near(c, at, 4.0):
			e.take_hit(pj.inf(c, "shoton_suishoheki_hachi_no_jin", 0.2, {"knock": 6.0, "kind": "light", "bleed": 1.0})), Callable())
	Sfx.play("earth", at, 1.2)


# ================================================================== Suishō Sharin: içi boş çark, açılı prizma dişler; her diş temasında küçük pembe kopuntu
static func shoton_suisho_sharin(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var d = pj.fwd(c, t)
	var side = d.cross(Vector3.UP).normalized()
	var wheel = Node3D.new()
	pj.scene_add(wheel, c.global_position + Vector3.UP * 1.4 + d * 1.5)
	wheel.look_at(wheel.global_position + d, Vector3.UP)
	var ag = _cached("sharin_cark", func():
		var st = S.begin()
		for k in 12:   # içi boş gövde: on iki kesme bilezik parçası (YZ düzlemi)
			var a0 = k * TAU / 12.0
			var a1 = (k + 1) * TAU / 12.0
			var u0 = Vector3(0, sin(a0), cos(a0))
			var u1 = Vector3(0, sin(a1), cos(a1))
			var um = (u0 + u1).normalized()
			S.loft(st, [{"p": u0 * 1.42, "rx": 0.13, "ry": 0.17, "up": Vector3.RIGHT}, {"p": um * 1.47, "rx": 0.17, "ry": 0.21, "up": Vector3.RIGHT}, {"p": u1 * 1.42, "rx": 0.13, "ry": 0.17, "up": Vector3.RIGHT}], 6, 0.0, 150)
			var tg = Vector3(0, cos(a0), -sin(a0))   # dönüş yönüne yatık prizma diş
			S.loft(st, [{"p": u0 * 1.42 - tg * 0.10, "rx": 0.17, "ry": 0.10, "up": Vector3.RIGHT}, {"p": u0 * 1.72 + tg * 0.10, "rx": 0.13, "ry": 0.075, "up": Vector3.RIGHT}, {"p": u0 * 1.98 + tg * 0.38, "rx": 0.0}], 4, 0.0, 151)
		return S.finish(st))
	var mi = S.cmi(ag, {"pal": S.PINK, "alpha": 0.90, "glow": 0.15, "near": 1.8})
	wheel.add_child(mi)
	S.flash_in(mi, 0.35)
	mi.scale = Vector3.ONE * 0.2
	mi.create_tween().tween_property(mi, "scale", Vector3.ONE * 0.86, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var hit_ids = []
	var tw = wheel.create_tween().set_parallel()
	tw.tween_property(wheel, "global_position", wheel.global_position + d * 18.0, 1.2)
	tw.tween_property(wheel, "rotation:x", wheel.rotation.x - TAU * 4.0, 1.2)
	var wk := [wheel, c]
	pj.every(1.2, 0.04, func(i, _k):   # 48 diş teması
		var w = wk[0] if is_instance_valid(wk[0]) else null
		if w == null or not is_instance_valid(wk[1]):
			return
		var wp = pj.gp(w.global_position)
		var kp = S.cmi(S.gem_mesh(0.10, i % 4), {"pal": S.PINK, "alpha": 0.95, "near": 0.8})
		S.put(pj, kp, wp + side * randf_range(-0.12, 0.12) + Vector3.UP * 0.08)
		var ht = kp.global_position - d * randf_range(0.5, 1.1) + side * randf_range(-0.4, 0.4)
		var kt = kp.create_tween().set_parallel()
		kt.tween_property(kp, "global_position", ht + Vector3.UP * randf_range(0.35, 0.8), 0.22).set_ease(Tween.EASE_OUT)
		kt.tween_property(kp, "rotation", Vector3(randf() * 9.0, randf() * 9.0, 0), 0.4)
		S.fade_free(kp, 0.2, 0.22)
		if i % 4 == 0:
			S.sparkles(pj, wp + Vector3.UP * 0.1, {"n": 3, "r": 0.15, "life": 0.35, "smin": 0.12, "smax": 0.25})
		if i % 2 == 0:
			for e in pj.enemies_near(wk[1], w.global_position, 1.6):
				if not e in hit_ids:
					hit_ids.append(e)
					e.take_hit(pj.inf(wk[1], "shoton_suisho_sharin", 1.2, {"knock": 12.0, "launch": 3.0, "kind": "heavy", "bleed": 2.0})), func():
		if is_instance_valid(wk[0]):
			S.shatter(pj, wk[0].global_position, {"n": 18, "s": 0.24, "r": 1.2, "v": 6.0, "up": 5.0})
			wk[0].queue_free())
	Sfx.play("whoosh", c.global_position, 1.0)


# ================================================================== Suishō Jinheki: burç gibi dizilen kızıl sırtlar, köşeleri iç içe
static func shoton_suisho_jinheki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 1.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	var burc = _cached("jinheki_burc", func():
		var st = S.begin()
		# iki omuzlu blok: ortası çentikli burç tepesi, yanları bir sonrakinin içine giren sivri köşe
		S.loft(st, [{"p": Vector3(0, -0.4, 0), "rx": 1.42, "ry": 0.62, "up": Vector3(0, 0, 1)}, {"p": Vector3(0, 1.5, -0.08), "rx": 1.36, "ry": 0.50, "up": Vector3(0, 0, 1)}, {"p": Vector3(0, 2.05, -0.18), "rx": 1.22, "ry": 0.36, "up": Vector3(0, 0, 1)}], 6, 0.0, 160)
		for sx in [-1.0, 1.0]:
			S.loft(st, [{"p": Vector3(0.78 * sx, 1.7, -0.12), "rx": 0.42, "ry": 0.40, "up": Vector3(0, 0, 1)}, {"p": Vector3(0.80 * sx, 2.75, -0.24), "rx": 0.36, "ry": 0.32, "up": Vector3(0, 0, 1)}, {"p": Vector3(0.74 * sx, 3.2, -0.42), "rx": 0.0}], 5, 0.0, 161)
		return S.finish(st))
	var root = Node3D.new()
	S.put(pj, root, at)
	for k in 12:
		var a = k * TAU / 12.0
		var o = Vector3(cos(a), 0, sin(a))
		var mi = S.cmi(burc, {"pal": S.CRIMSON, "alpha": 0.86, "near": 2.4})
		root.add_child(mi)
		mi.global_position = pj.gp(at + o * (4.5 + (0.16 if k % 2 == 0 else -0.16)))
		mi.global_basis = Basis.looking_at(-o, Vector3.UP).scaled(Vector3(1.0, 1.0 if k % 2 == 0 else 0.84, 1.0))
		S.grow_up(mi, 3.4, 0.22, k * 0.03)
		S.chips(pj, mi.global_position + Vector3.UP * 0.2, {"n": 5, "r": 0.5, "dir": Vector3.UP, "spread": 45.0, "vmin": 3.0, "vmax": 6.0, "pal": S.CRIMSON})
	var rk := [root]
	pj.get_tree().create_timer(5.0).timeout.connect(func():
		if is_instance_valid(rk[0]) and is_instance_valid(pj):
			_sink(rk[0], 3.4, 0.4))
	pj.after(0.3, func():
		if not is_instance_valid(c):
			return
		pj.shake(0.5)
		for e in pj.enemies_near(c, at, 4.5):
			pj.st(e, "bind", 2.5)
			e.take_hit(pj.inf(c, "shoton_suisho_jinheki", 1.2, {"knock": 0.0, "kind": "heavy"})))
	Sfx.play("earth", at, 0.8)


# ================================================================== Omiwatari: avucun altında gömülü ilk kristal, iki yana çatallanan sırt
static func shoton_omiwatari(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var d = pj.fwd(c, t)
	var yan = d.cross(Vector3.UP).normalized()
	var hit_ids = []
	var ilk = S.cmi(S.egik_sutun(0.34, 0.42, 0.5, 2), {"pal": S.PINK, "alpha": 0.9, "glow": 0.7, "near": 0.8})
	S.put(pj, ilk, pj.gp(c.global_position + d * 0.75) - Vector3.UP * 0.12)   # avucun altında, yarısı toprakta
	S.grow_up(ilk, 0.6, 0.2)
	S.flash_in(ilk, 0.5)
	S.fade_free(ilk, 2.4, 0.4)
	for k in 14:
		pj.after(0.25 + k * 0.05, func():
			if not pj.live(c):
				return
			var p = pj.gp(c.global_position + d * (1.5 + k * 1.5))
			for sx in [-1.0, 1.0]:
				for q in 2:   # V biçimli sırt: içteki alçak, dıştaki uzun, ikisi de dışa ve ileri yatık
					var L = snappedf((1.15 if q == 0 else 1.75) + randf() * 0.4, 0.05)
					var sp = S.cmi(S.prism_mesh(L, 0.20 if q == 0 else 0.16, snappedf(L * 0.5, 0.05), (k + q) % 4, 5), {"pal": S.PINK, "alpha": 0.86, "near": 1.5})
					S.put(pj, sp, p + yan * sx * (0.16 + q * 0.34) + d * (q * 0.55) - Vector3.UP * 0.1)
					var yn = (Vector3.UP + yan * sx * (0.35 + q * 0.40) + d * 0.35).normalized()
					sp.basis = Basis.looking_at(yn, yan) * Basis(Vector3.RIGHT, -PI * 0.5)
					S.grow_up(sp, L + 0.1, 0.13, q * 0.04)
					var tw = sp.create_tween()
					tw.tween_interval(2.1 + q * 0.1)
					tw.tween_callback(func(): _sink(sp, L + 0.1, 0.35))
			if k % 2 == 0:
				S.chips(pj, p + Vector3.UP * 0.2, {"n": 5, "r": 0.3, "dir": (Vector3.UP + d * 0.6).normalized(), "spread": 40.0, "vmin": 2.0, "vmax": 5.0})
			for e in pj.enemies_near(c, p, 1.6):
				if not e in hit_ids:
					hit_ids.append(e)
					_govde_hapsi(pj, e, 2.0)
					e.take_hit(pj.inf(c, "shoton_omiwatari", 1.0, {"knock": 0.0, "kind": "heavy"})))
	Sfx.play("clink", c.global_position, 0.7)


# ================================================================== Isshi Kōmyō: kare tabanda birleşen iki piramit; sekiz yüzün ışığı tepe köşesinde toplanır
static func shoton_isshi_komyo(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 34.0)
	pj.busy(c, 1.6)
	var oct = Node3D.new()
	pj.scene_add(oct, c.global_position + Vector3.UP * 1.15)
	var R := 1.75
	var H := 2.15
	var yzl = []
	for kat in 2:   # 0 alt piramit, 1 üst piramit
		for k in 4:
			var a0 = k * TAU / 4.0 + PI / 4.0
			var a1 = a0 + TAU / 4.0
			var uc = Vector3.UP * (H if kat == 1 else -1.35)
			var p0 = Vector3(cos(a0), 0, sin(a0)) * R
			var p1 = Vector3(cos(a1), 0, sin(a1)) * R
			var mi = S.cmi(_cached("isshi_%d_%d" % [kat, k], func(): return S.yuz_mesh([p0, p1, uc], Vector3.ZERO)), {"pal": S.SILVER, "alpha": 0.20, "two": true, "near": 0.9})
			oct.add_child(mi)
			yzl.append(mi)
			var yt = mi.create_tween()   # ışık alt yüzlerden üst yüzlere, oradan tepe köşesine yürür
			yt.tween_interval(0.30 + kat * 0.24 + k * 0.05)
			yt.tween_callback(S.flash_in.bind(mi, 0.32))
	oct.scale = Vector3.ONE * 0.1
	oct.create_tween().tween_property(oct, "scale", Vector3.ONE, 0.26).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	oct.create_tween().tween_property(oct, "rotation:y", 0.5, 1.8)
	var tepe = S.cmi(S.gem_mesh(0.24, 1), {"pal": S.SILVER, "alpha": 1.0, "glow": 1.0, "flash": 0.8, "near": 0.8})
	oct.add_child(tepe)
	tepe.position = Vector3.UP * H
	tepe.scale = Vector3.ONE * 0.05
	tepe.create_tween().tween_property(tepe, "scale", Vector3.ONE * 1.25, 0.42).set_delay(0.48).set_ease(Tween.EASE_IN)
	pj.after(0.62, func():
		if is_instance_valid(oct):
			S.sparkles(pj, oct.global_position + Vector3.UP * H, {"n": 16, "r": 0.7, "life": 0.4, "pal": S.SILVER, "vmin": 0.1, "vmax": 0.3}))
	Buffs.add("isshi_komyo", 1.6, {"armor": 0.2, "_name": "Kristal Kalkan", "_desc": "kristal sekizyüzlü"})
	pj.after(0.9, func():
		if not pj.live(c):
			return
		var o = c.global_position + Vector3.UP * 1.3 + c.face_dir() * 1.3
		var e = (tt.global_position + Vector3.UP if is_instance_valid(tt) else o + pj.fwd(c, t) * 30.0)
		var d = (e - o).normalized()
		var kay = (oct.global_position + Vector3.UP * H) if is_instance_valid(oct) else o
		_isik_ipi(pj, kay, o + d * 34.0)
		Combat.hit_zone(c, o - Vector3.UP * 1.3, d, 34.0, 4.0, 2.5, pj.inf(c, "shoton_isshi_komyo", 2.6, {"knock": 18.0, "kind": "heavy"})))
	var ow = weakref(oct)
	pj.get_tree().create_timer(1.5).timeout.connect(func():
		var x = ow.get_ref()
		if x == null or not is_instance_valid(x) or not is_instance_valid(pj):
			return
		S.shatter(pj, x.global_position, {"n": 14, "s": 0.2, "r": 1.0, "pal": S.SILVER, "v": 3.0})
		x.queue_free())
	Sfx.play("chakra", c.global_position, 1.4)


const IP_SHADER := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;

instance uniform float bas = 0.0;
instance uniform float fade = 1.0;

float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

void fragment() {
	// ışık ipi: göz alan ince öz, çevresinde pembe hale; boyunca kırık yüz parıltıları akar
	float fc = clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	float u = UV.x;
	float kr = smoothstep(0.35, 0.5, abs(fract(u * 26.0 - TIME * 7.0 + UV.y) - 0.5));
	float oz = smoothstep(0.80, 0.96, fc + kr * 0.05);
	vec3 col = mix(vec3(0.84, 0.25, 0.51), vec3(1.0, 0.73, 0.85), smoothstep(0.3, 0.8, fc + kr * 0.15));
	col = mix(col, vec3(1.0, 0.97, 0.99), oz);
	ALBEDO = pow(col, vec3(2.2)) * (1.2 + oz * 1.4);
	ALPHA = clamp(smoothstep(0.0, 0.75, fc) * (0.45 + 0.25 * kr) + oz, 0.0, 1.0) * fade * ke_ad(u, bas) * smoothstep(0.6, 2.0, -VERTEX.z);
}
"""


## Tepe köşesinden çıkan tek odak çizgisi
static func _isik_ipi(pj: PathJutsu, o: Vector3, end: Vector3) -> void:
	if not _c.has("ip_mat"):
		var sh = Shader.new()
		sh.code = Game.sh(IP_SHADER)
		var m = ShaderMaterial.new()
		m.shader = sh
		_c["ip_mat"] = m
	var pts = []
	for i in 9:
		pts.append(o.lerp(end, i / 8.0))
	var mi = MeshInstance3D.new()
	mi.mesh = JitonLib.tube_mesh(pts, [0.05, 0.16, 0.2, 0.2, 0.2, 0.2, 0.2, 0.2, 0.16], 8, 0.0)
	mi.material_override = _c["ip_mat"]
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	S.put(pj, mi, Vector3.ZERO)
	var tw = mi.create_tween()
	tw.tween_method(func(v: float): mi.set_instance_shader_parameter("bas", v), 0.0, 1.0, 0.09)
	tw.tween_interval(0.22)
	tw.tween_method(func(v: float): mi.set_instance_shader_parameter("fade", v), 1.0, 0.0, 0.28)
	tw.tween_callback(mi.queue_free)
	for k in 7:
		S.sparkles(pj, o.lerp(end, (k + 0.5) / 7.0), {"n": 5, "r": 0.35, "life": 0.5, "pal": S.SILVER, "smin": 0.12, "smax": 0.28})
	S.shatter(pj, end, {"n": 8, "s": 0.16, "r": 0.4, "pal": S.SILVER})
