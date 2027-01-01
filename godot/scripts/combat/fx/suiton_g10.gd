extends RefCounted
## Suiton grup 10: Mizukagami, Shimogakure, Iryō Mizukamakiri, Hōmatsu Hiromori, Hōmatsu Tadayoi. Görünen her parça Blender'dan
## (plan/blender/suiton/grup10.py; boyalar plan/blender/suiton/madde.py + shaders/suiton/suiton_ayna / kiragi / kamakiri / hiromori / tadayoi).
## Kare dizisi oynatıcısı katon_alev.gd; oynanış (süre, yarıçap, hasar, gizlenme, mermi yutma) eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


# ================================================================ Mizukagami
## Rakibin 2,4 m önünde kol dik bir su dairesi çizer (0,4 sn), içi girdaplı su aynasına döner (kıyısında dönen yırtık su yalımları).
## Ayna dik durduğu 1,5 sn boyunca rakibin mermilerini yutar; 0,6 sn'de aynadan rakibin yansıması çıkar, 0,35 sn sonra su hilaliyle vurur.
## 1,75 sn'de ayna çözülüp yere çöker, ıslaklık bırakır.
static func suiton_mizukagami_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_mizukagami_no_jutsu"
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.9)
	if tt == null:
		return
	var face = c.global_position - tt.global_position
	face.y = 0
	face = face.normalized() if face.length() > 0.1 else -c.face_dir()
	var at = pj.gp(tt.global_position + face * 2.4)
	var cp: Vector3 = at + Vector3.UP * 1.55
	KA.koy(pj, KA.kur(ID, "cizim"), cp, -face)
	var ayna: Array = []
	for ad in ["disk", "halka"]:
		var d := KA.kur(ID, ad, 1.0, {"omur": 1.75, "sonme": 0.12, "dogus": 0.2})
		d.visible = false
		KA.koy(pj, d, cp, -face)
		d.tik = func(dz, _dt):
			dz.visible = dz.t > 0.3
		ayna.append(d)
	pj.after(1.75, func():
		KA.koy(pj, KA.kur(ID, "dagil"), cp, -face)
		KA.kor_at(pj, ID, cp, 22, 0.7, {"yon": Vector3.UP, "ac": 110.0, "v0": 2.0, "v1": 5.0, "ya": 0.3, "boy": 0.16, "gy": -14.0})
		pj.after(0.35, func():
			KA.iz(pj, ID, at, Vector2.ONE * 3.6, 4.0)))
	# ayna dikken rakibin mermilerini yutar
	var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(1.5, 0.05, func(_i, _k):
		var tt_can = VFX.canli(tt_kutu)
		if ayna.is_empty() or not is_instance_valid(ayna[0]):
			return
		for n in pj.get_tree().current_scene.get_children():
			if n is Projectile and not n.dead and n.get("shooter") == tt_can and n.global_position.distance_to(cp) < 2.0:
				KA.kor_at(pj, ID, n.global_position, 10, 0.5, {"yon": face, "ac": 70.0, "v0": 1.5, "v1": 3.5, "boy": 0.12, "gy": -10.0})
				n.queue_free(), Callable())
	pj.after(0.6, func():
		if not pj.live(tt):
			return
		# yansıma: rakibin kendisi (görünüşü), aynadan çıkıp ona saldırır
		var r = ShadowClone.new()
		var tm = tt.get("model")
		r.look = (tm.look.duplicate() if tm and is_instance_valid(tm) else c.model.look.duplicate())
		r.life = 1.6
		r.timed = true
		pj.get_tree().current_scene.add_child(r)
		r.team = c.get("team")
		r.global_position = at
		r.tgt = tt
		if r.get("model"):
			for mi in r.model.find_children("*", "MeshInstance3D", true, false):   # su yansıması: yarı saydam
				(mi as MeshInstance3D).transparency = 0.35
		pj.after(0.35, func():
			if pj.live(tt):
				var dd := _duz(tt.global_position - at)
				var p: Vector3 = tt.global_position + Vector3.UP
				var v := KA.kur(ID, "vurus", 1.2)
				KA.koy(pj, v, p - dd * 0.9, dd)
				v.rotate_object_local(Vector3.FORWARD, 0.6)
				KA.kor_at(pj, ID, p, 14, 0.5, {"yon": dd + Vector3.UP * 0.4, "ac": 45.0, "v0": 4.0, "v1": 8.0, "boy": 0.14, "gy": -12.0})
				tt.take_hit(pj.inf(c, "suiton_mizukagami_no_jutsu", 1.4, {"knock": 12.0, "kind": "heavy", "element": "suiton"}))
			if is_instance_valid(r):
				KA.kor_at(pj, ID, r.global_position + Vector3.UP, 18, 0.6, {"yon": Vector3.UP, "ac": 90.0, "v0": 2.0, "v1": 5.0, "boy": 0.14, "gy": -12.0})
				KA.iz(pj, ID, pj.gp(r.global_position), Vector2.ONE * 2.4, 3.0)
				r.queue_free()))
	Sfx.play("water", at, 0.9)


# ================================================================ Shimogakure no Jutsu
## Dua mührü: ayak altından 6 m kırağı örtüsü büyür (kristal kabuk, dişli kıyı), çevreye 7 kırağı perdesi dikilir (yukarıdan akan ince
## beyaz teller), dipte soğuk sis, yukarıdan kırağı taneleri yağar; yapanı kırağı sarmalı sarar ve görünmez olur.
## Gizlenme / hedef kaybettirme eski kayıtla aynı (8 + 2 x kademe sn, görünmezlik en çok 4 sn).
static func shimogakure_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "shimogakure_no_jutsu"
	pj.busy(c, 0.5)
	var at = pj.gp(c.global_position)
	KA.koy(pj, KA.kur(ID, "ortu", 1.0, {"omur": 5.0, "sonme": 0.6, "dogus": 0.6}), at + Vector3.UP * 0.03, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
	KA.iz(pj, ID, at, Vector2.ONE * 12.0, 5.6)
	var a0 := randf() * TAU
	for k in 7:
		var a := a0 + k * TAU / 7.0 + randf_range(-0.2, 0.2)
		var p: Vector3 = at + Vector3(cos(a), 0, sin(a)) * randf_range(4.6, 5.6)
		pj.after(0.1 + k * 0.05, func():
			var pd := KA.kur(ID, "perde", randf_range(0.85, 1.1), {"omur": 4.8 - k * 0.05, "sonme": 0.5, "dogus": 0.35})
			KA.koy(pj, pd, pj.gp(p), _duz(at - p)))
	KA.koy(pj, KA.kur(ID, "sis", 1.0, {"omur": 5.0, "sonme": 0.8, "dogus": 0.8}), at, Vector3.FORWARD)
	var toz := KA.kor(ID, 40, 1.6, {"bir": false, "kutu": Vector3(5.0, 0.2, 5.0), "yon": Vector3.DOWN, "ac": 30.0, "v0": 0.3, "v1": 0.8, "boy": 0.08, "gy": -0.6, "savur": 0.4})
	KatonLib.put(pj, toz, at + Vector3.UP * 4.0)
	pj.after(5.0, func():
		if is_instance_valid(toz):
			toz.emitting = false)
	KatonLib.kill(pj, 7.0, toz)
	# gizlenme (oyunun genel "stealth" kuralı aynen)
	var d: Dictionary = Data.jutsu.get(ID, {})
	if d.is_empty():
		return
	var tier = int(d.get("tier", 2))
	var dur = 8.0 + tier * 2.0
	Buffs.add("stealth_" + String(d.get("id", "")), dur, {"stealth": 1.0})
	for f in c.get_tree().get_nodes_in_group("fighters"):
		if Combat.hostile(c, f) and f.global_position.distance_to(c.global_position) < 30 and f.has_method("lose_target"):
			f.lose_target(dur * 0.5)
	# beden kırağı sarmalına dağılır
	KA.koy(pj, KA.kur(ID, "gizlen"), at, c.face_dir())
	if c.get("model"):
		c.model.visible = false
		c.get_tree().create_timer(minf(dur, 4.0)).timeout.connect(func():
			if is_instance_valid(c) and c.get("model"):
				c.model.visible = true)
	Sfx.play("poof", c.global_position)


# ================================================================ Iryō Suiton: Mizukamakiri
## İki önkoldan cam gibi saydam su yükselip boğumlu peygamberdevesi oraklarına döner (bilekten yukarı çıkıp öne kıvrılır, iç kenarı dişli);
## rakibe atılıp iki kez çapraz savurur, her savuruşta ince su hilali uçar. Hasar / kanama / atılma eski kayıtla aynı.
static func iryo_suiton_mizukamakiri(pj, c: Node3D, t: Node3D) -> void:
	const ID := "iryo_suiton_mizukamakiri"
	var tt = pj.tg(c, t, 6.0)
	pj._jump_at(c, tt, 0.0, 10.0 if tt else 3.0)
	pj.busy(c, 0.7)
	var cw = weakref(c)
	for side in [true, false]:
		var el = func():
			var x = cw.get_ref()
			return pj.hand_pos(x, side) if x != null and is_instance_valid(x) else null
		for ad in ["olus", "tirpan"]:
			var d := KA.kur(ID, ad, 1.0, {"omur": 0.75, "sonme": 0.15} if ad == "tirpan" else {})
			if ad == "tirpan":
				d.visible = false
			KA.koy(pj, d, el.call(), c.face_dir())
			d.tik = func(dz, _dt):
				var pv = el.call()
				var x = cw.get_ref()
				if pv == null or x == null:
					dz.bitir(0.1)
					return
				if ad == "tirpan":
					dz.visible = dz.t > 0.2
				dz.global_position = pv
				var fd: Vector3 = (x as Node3D).face_dir()
				dz.look_at(pv + fd, Vector3.UP)
				dz.rotate_object_local(Vector3.FORWARD, 0.25 if side else -0.25)
	for k in 2:
		pj.after(0.2 + k * 0.18, func():
			if not pj.live(c):
				return
			pj.anim(c, "slash_a" if k == 0 else "slash_b", 1.8)
			var fd: Vector3 = c.face_dir()
			var at = c.global_position + Vector3.UP * 1.1 + fd * 1.2
			var ks := KA.kur(ID, "kesik", 1.0)
			KA.koy(pj, ks, at - fd * 0.9, fd)
			ks.rotate_object_local(Vector3.FORWARD, -0.7 if k == 0 else 0.7)
			KA.kor_at(pj, ID, at, 10, 0.45, {"yon": fd, "ac": 60.0, "v0": 2.0, "v1": 4.5, "boy": 0.12, "gy": -10.0})
			pj.mhit(c, at, 1.8, pj.inf(c, "iryo_suiton_mizukamakiri", 0.8, {"knock": 4.0, "kind": "heavy", "element": "suiton", "bleed": 3.0})))
	Sfx.play("water", c.global_position, 1.5)


# ================================================================ Hōmatsu Hiromori
## Ağızdaki borudan çıkan köpük 0,35 sn'de önde 2,8 m yarıçaplı, yapanı da içine alan sabun zarına şişer (kıyısı gökkuşağı, yıldız
## parıltıları). 5 sn boyunca zara giren rakip mermileri küçük su parçacıklarına dağılır; süre bitince zar yırtılıp damlalara ayrılır.
static func homatsu_hiromori(pj, c: Node3D, t: Node3D) -> void:
	const ID := "homatsu_hiromori"
	pj.busy(c, 0.5)
	var d = pj.fwd(c, t)
	var root: Vector3 = c.global_position + d * 2.2
	var mer: Vector3 = root + Vector3.UP * 1.4   # mermi yakalama merkezi (eski kayıtla aynı)
	KA.koy(pj, KA.kur(ID, "acil"), mer, d)
	var zar := KA.kur(ID, "kubbe", 1.0, {"omur": 4.65, "sonme": 0.1})
	zar.visible = false
	KA.koy(pj, zar, mer, d)
	zar.tik = func(dz, _dt):
		dz.visible = dz.t > 0.32
	pj.every(5.0, 0.1, func(_i, _k):
		for pr in c.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(pr) and pr.get("shooter") != c and pr.global_position.distance_to(mer) < 2.8:
				KA.kor_at(pj, ID, pr.global_position, 10, 0.5, {"yon": Vector3.UP, "ac": 120.0, "v0": 1.2, "v1": 3.0, "boy": 0.12, "gy": -9.0})
				pr.queue_free(), func():
		KA.koy(pj, KA.kur(ID, "patla"), mer, d)
		KA.kor_at(pj, ID, mer, 24, 0.8, {"yon": Vector3.UP, "ac": 160.0, "v0": 1.5, "v1": 4.0, "boy": 0.14, "gy": -9.0}))
	Sfx.play("water", c.global_position, 1.5)


# ================================================================ Hōmatsu Tadayoi
## Borudan sekiz sabun kabarcığı üflenir, çevrede 5 m içinde yerlerine süzülüp salınır (8 sn). Değen rakipte köpükle patlar
## (2,2 m alan hasarı), süre bitince kabarcık büzülüp damla olarak düşer. Sayılar eski kayıtla aynı.
static func homatsu_tadayoi(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "homatsu_tadayoi"
	pj.busy(c, 0.5)
	var mouth: Vector3 = KA.agiz(pj, c)
	KA.kor_at(pj, ID, mouth, 12, 0.55, {"yon": c.face_dir() + Vector3.UP * 0.4, "ac": 40.0, "v0": 1.5, "v1": 3.5, "boy": 0.1, "gy": -1.5})
	for i in 8:
		var b := Node3D.new()
		var p0 = c.global_position + Vector3(randf_range(-5, 5), randf_range(1.0, 2.5), randf_range(-5, 5))
		pj.scene_add(b, p0)
		var vis := KA.kur(ID, "kabarcik", randf_range(0.85, 1.1))
		b.add_child(vis)
		vis.position = mouth - p0   # ağızdan çıkıp yerine süzülür
		vis.scale = Vector3.ONE * 0.2
		var tv = vis.create_tween().set_parallel(true)
		tv.tween_property(vis, "position", Vector3.ZERO, 0.45 + i * 0.04).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
		tv.tween_property(vis, "scale", Vector3.ONE, 0.45).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
		var ph = randf() * TAU
		var b_kutu := [b]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(8.0, 0.1, func(_ii, k):
			var b_can = VFX.canli(b_kutu)
			if not is_instance_valid(b_can):
				return
			b_can.global_position = p0 + Vector3(sin(k * 6.0 + ph) * 0.8, sin(k * 9.0 + ph) * 0.3, cos(k * 5.0 + ph) * 0.8)
			for e in pj.enemies_near(c, b_can.global_position, 1.4):
				if pj.live(e):
					KA.koy(pj, KA.kur(ID, "patla"), b_can.global_position, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
					KA.kor_at(pj, ID, b_can.global_position, 14, 0.6, {"yon": Vector3.UP, "ac": 150.0, "v0": 2.0, "v1": 4.5, "boy": 0.12, "gy": -9.0})
					pj.hit(c, b_can.global_position, 2.2, pj.inf(c, "homatsu_tadayoi", 0.6, {"knock": 6.0, "kind": "heavy", "element": "suiton"}))
					b_can.queue_free()
					return, func():
			var b_can = VFX.canli(b_kutu)
			if is_instance_valid(b_can):
				KA.koy(pj, KA.kur(ID, "son"), b_can.global_position, Vector3.FORWARD)
				b_can.queue_free())
	Sfx.play("water", c.global_position, 1.6)
