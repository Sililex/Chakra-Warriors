extends RefCounted
## Suiton grup 16: Meikyō Shisui, Dogō Tatsumaki, Teppōkyū, Teppōkyū Kaiten, Ketsueki Henkan. Görünen su Blender'dan
## (plan/blender/suiton/grup16.py; boya madde.py + shaders/suiton). Mekanik ve sayılar eski SuitonFXE / SuitonFXF / FlowFX ile aynı
## (kullanıcı 2026-12-22: "yalnız görüntü ve ses, ad ve mekanik aynı").

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _sahne(pj, n: Node3D) -> void:
	pj.get_tree().current_scene.add_child(n)


# ================================================================ Meikyō Shisui
## Yapanın önünde 4 sn duran kıpırtısız su aynası: önden gelen atışı durdurup yutar (değdiği yer halka halka dalgalanır), darbeleri keser
static func meikyo_shisui(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_meikyo_shisui"
	pj.busy(c, 0.5)
	var d = pj._face(c, t)
	pj._yama_seal(c)
	var cw = weakref(c)
	var DUR = 4.0
	var yer := func(cc: Node3D, fd: Vector3) -> Vector3:
		return cc.global_position + Vector3.UP * 1.05 + fd * 0.15
	var ayna = KA.kur(ID, "ayna")
	ayna.dogus = 0.25
	ayna.visible = false
	KA.koy(pj, ayna, yer.call(c, d), d)
	KA.koy(pj, KA.kur(ID, "dikil"), yer.call(c, d), d)
	pj.after(0.25, func():
		if is_instance_valid(ayna):
			ayna.visible = true)
	var g0: Vector3 = pj.gp(c.global_position + d * 1.2)
	KA.iz(pj, ID, g0, Vector2(3.4, 3.4), DUR)
	Sfx.play("water", c.global_position, 1.5)
	var ayna_kutu := [ayna]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var hold = func(_i, _k):
		var ayna_can = VFX.canli(ayna_kutu)
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc) or not is_instance_valid(ayna_can):
			return
		var fd: Vector3 = cc.face_dir()
		ayna_can.global_position = yer.call(cc, fd)   # yapanla döner
		ayna_can.global_basis = Basis.looking_at(fd, Vector3.UP)
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(p) and p.get("shooter") != cc:
				var v: Vector3 = p.global_position - cc.global_position
				if v.length() < 2.6 and Vector3(v.x, 0, v.z).normalized().dot(fd) > 0.2:
					KA.koy(pj, KA.kur(ID, "dalga"), ayna_can.global_position, fd)
					Sfx.play("water", p.global_position, 1.3)
					p.queue_free()
	var ayna_kutu2 := [ayna]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(DUR, 0.04, hold, func():
		var ayna_can = VFX.canli(ayna_kutu2)
		if is_instance_valid(ayna_can):
			var q: Vector3 = ayna_can.global_position
			var b: Basis = ayna_can.global_basis
			ayna_can.queue_free()
			KA.koy(pj, KA.kur(ID, "cok"), q, -b.z)
			Sfx.play("water", q, 1.0))
	var mods = {"armor": 0.4, "_name": "Meikyō Shisui", "_desc": "su aynası önünde: atılanı durdurur, darbeleri keser"}
	if c is Player:
		Buffs.add(ID, DUR, mods)
	elif c.has_method("add_buff"):
		c.add_buff(ID, DUR, mods)


# ================================================================ Dogō Tatsumaki
## Yapan 13 m'lik su hortumunun içinde hedefe yürür: dışarıdakini içine çeker, içeridekini döndürüp savurur, atışları yutar;
## sonunda hortum yere yığılıp çevreyi savurur
static func dogo_tatsumaki(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_dogo_tatsumaki"
	pj.busy(c, 3.4)
	var tt = pj.tg(c, t, 30.0)
	pj._face(c, tt)
	pj._yama_seal(c)
	Sfx.play("water", c.global_position, 0.5)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var R := 3.6
	var H := 13.0
	var s = {"g": pj.gp(c.global_position)}
	var root := Node3D.new()
	_sahne(pj, root)
	root.global_position = s["g"]
	root.add_child(KA.kur(ID, "kalk"))
	var hortum = KA.kur(ID, "hortum")
	hortum.dogus = 0.45
	root.add_child(hortum)
	var root_kutu := [root]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var move = func(i, k):
		var root_can = VFX.canli(root_kutu)
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		var dirv: Vector3 = cc.face_dir()
		if x != null and pj.live(x):
			dirv = x.global_position - s["g"]
		dirv.y = 0
		if dirv.length() > 0.5 and k > 0.15:   # kullanıcı içeriden yönetir: hortum hedefe doğru yürür
			s["g"] = pj.gp(s["g"] + dirv.normalized() * 6.5 * 0.05)
		var g: Vector3 = s["g"]
		var grow = minf(1.0, k * 6.0) * (1.0 if k < 0.88 else (1.0 - k) / 0.12)
		cc.global_position = g + Vector3.UP * 2.2 * grow   # kullanıcı hortumun içinde, gövdesinin ortasında
		if "velocity" in cc:
			cc.velocity = Vector3.ZERO
		if is_instance_valid(root_can):
			root_can.global_position = g
		if i % 10 == 0:
			KA.iz(pj, ID, g, Vector2(R * 2.4, R * 2.4), 6.0)
		if i % 4 == 0:
			for e in pj.enemies_near(cc, g, R * 2.2):   # dışarıdakini içine çeker, içeridekini döndürüp savurur
				var v: Vector3 = e.global_position - g
				v.y = 0
				var dh = v.length()
				if dh > R + 0.6:
					if e is CharacterBody3D:
						e.velocity += -v.normalized() * 9.0
					continue
				var tang = Vector3(-v.z, 0, v.x).normalized() if dh > 0.1 else cc.face_dir()
				e.take_hit(pj.inf(cc, ID, 0.16, {"knock": 6.0, "launch": 4.5, "kind": "heavy", "element": "suiton", "hitstop": 0.02, "dir": (tang + v.normalized() * 0.4).normalized()}))
				pj.st(e, "wet", 6.0)
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(p) and p.get("shooter") != cc:
				var pv: Vector3 = p.global_position - g
				if Vector2(pv.x, pv.z).length() < R + 0.4 and pv.y < H:
					KA.koy(pj, KA.kur(ID, "yut"), p.global_position, Vector3.FORWARD)
					p.queue_free()
	var root_kutu2 := [root]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var end = func():
		var root_can = VFX.canli(root_kutu2)
		var cc = cw.get_ref()
		var g: Vector3 = s["g"]
		if is_instance_valid(root_can):
			root_can.queue_free()
		KA.koy(pj, KA.kur(ID, "dagil"), g, Vector3.FORWARD)
		KA.iz(pj, ID, g, Vector2(R * 3.6, R * 3.6), 20.0)
		SavasSuyu.bas(g, 6.0)
		pj.shake(0.6)
		Sfx.play("water", g, 0.4)
		if cc == null or not pj.live(cc):
			return
		cc.global_position = g
		for e in pj.enemies_near(cc, g, R + 2.5):
			var v: Vector3 = e.global_position - g
			v.y = 0
			e.take_hit(pj.inf(cc, ID, 0.9, {"knock": 20.0, "launch": 6.0, "kind": "heavy", "element": "suiton", "hitstop": 0.08, "dir": v.normalized() if v.length() > 0.1 else cc.face_dir()}))
	pj.every(3.3, 0.05, move, end)


# ================================================================ Teppōkyū
## Mercek başlı burgulu akıntı 1.4 sn boyunca keskin dönüşlerle en yakın dört rakibe sırayla atlar; her birini sarıp savurur
static func teppunokyu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_teppunokyu"
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 24.0)
	var d = pj._face(c, tt)
	pj.anim(c, "push", 1.4)
	var cw = weakref(c)
	var list = pj.enemies_near(c, c.global_position, 24.0)
	list.sort_custom(func(a, b): return a.global_position.distance_to(c.global_position) < b.global_position.distance_to(c.global_position))
	if tt and tt in list:
		list.erase(tt)
		list.push_front(tt)
	var stops = []
	for e in list.slice(0, 4):
		stops.append(weakref(e))
	var s = {"p": pj.hand_pos(c) + d * 0.6, "v": d, "idx": 0, "hit": {}}
	Sfx.play("water", c.global_position, 0.8)
	var bas = KA.kur(ID, "bas", 0.5)
	KA.koy(pj, bas, s["p"], d)
	KA.iz_govde(pj, ID, "govde", bas, 1.0, 7.0, 0.3, 0.15)
	var bas_kutu := [bas]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var run = func(i, _k):
		var bas_can = VFX.canli(bas_kutu)
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var goal: Vector3 = s["p"] + s["v"] * 3.0
		while s["idx"] < stops.size():
			var e = stops[s["idx"]].get_ref()
			if e != null and pj.live(e) and not s["hit"].has(e.get_instance_id()):
				goal = e.global_position + Vector3.UP * 1.0
				break
			s["idx"] += 1
		var to: Vector3 = goal - s["p"]
		var nv: Vector3 = to.normalized() if to.length() > 0.1 else s["v"]
		s["v"] = s["v"].lerp(nv, 0.55).normalized()   # keskin, kestirilemez dönüşler
		s["p"] = s["p"] + s["v"] * 26.0 * 0.03 + Vector3(0, sin(i * 0.7) * 0.12, 0)
		var b: Vector3 = s["p"]
		if is_instance_valid(bas_can):
			bas_can.global_position = b
			bas_can.global_basis = Basis.looking_at(s["v"], Vector3.UP if absf(s["v"].y) < 0.98 else Vector3.RIGHT).scaled(Vector3.ONE * minf(1.0, 0.5 + i * 0.05))
		for e in pj.enemies_near(cc, b, 1.8):
			var key = e.get_instance_id()
			if s["hit"].has(key):
				continue
			s["hit"][key] = true
			KA.koy(pj, KA.kur(ID, "sar"), pj.gp(e.global_position), s["v"])
			Sfx.play("water", b, 1.0)
			e.take_hit(pj.inf(cc, ID, 1.6, {"knock": 10.0, "launch": 3.0, "kind": "heavy", "element": "suiton", "hitstop": 0.05, "stun": 0.6, "dir": s["v"]}))
			pj.st(e, "wet", 6.0)
	var bas_kutu2 := [bas]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(1.4, 0.03, run, func():
		var bas_can = VFX.canli(bas_kutu2)
		if is_instance_valid(bas_can):
			KA.koy(pj, KA.kur(ID, "patla"), bas_can.global_position, s["v"])
			SavasSuyu.bas(pj.gp(bas_can.global_position), 2.0)
			bas_can.queue_free())


# ================================================================ Teppōkyū Kaiten
## Yapan ayağından kalkan su girdabına binip hedefe doğru 1.1 sn dönerek kayar (dönen kılıç ağzı keser), sonunda yere çakılıp savurur
static func teppunokyu_kaiten(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_teppunokyu_kaiten"
	pj.busy(c, 1.4)
	var tt = pj.tg(c, t, 18.0)
	var d = pj._face(c, tt)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	pj.anim(c, "slash_c", 1.4)
	Sfx.play("water", c.global_position, 0.9)
	KA.koy(pj, KA.kur(ID, "topla"), pj.gp(c.global_position), d)
	var gir = KA.kur(ID, "girdap")
	gir.dogus = 0.15
	c.add_child(gir)
	gir.position = Vector3.ZERO
	var hitk = {}
	var ride = func(i, _k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		var fd: Vector3 = d
		if x != null and pj.live(x):
			fd = x.global_position - cc.global_position
			fd.y = 0
			fd = fd.normalized() if fd.length() > 0.3 else d
		if cc is CharacterBody3D:
			cc.velocity = fd * 15.0 + Vector3.UP * (2.0 if i < 8 else 0.0)
		if cc.get("model"):
			cc.model.rotation.y += 0.75   # girdapla birlikte döner
		var g: Vector3 = cc.global_position
		if i % 6 == 0:   # geçtiği yerde ıslak iz
			KA.iz(pj, ID, pj.gp(g), Vector2(2.0, 2.0), 6.0)
		if i % 3 == 2:
			for e in pj.enemies_near(cc, g, 2.3):
				var key = e.get_instance_id()
				hitk[key] = int(hitk.get(key, 0)) + 1
				if int(hitk[key]) > 5:
					continue
				e.take_hit(pj.inf(cc, ID, 0.36, {"knock": 1.0, "kind": "light", "element": "suiton", "bleed": 2.0, "hitstop": 0.02}))
				Sfx.play("slash", g, 1.2)
	var gir_kutu := [gir]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var fin = func():
		var gir_can = VFX.canli(gir_kutu)
		if is_instance_valid(gir_can):
			gir_can.queue_free()
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		if cc.get("model"):
			cc.model.rotation.y = 0.0
		if cc is CharacterBody3D:
			cc.velocity = Vector3.ZERO
		var g: Vector3 = pj.gp(cc.global_position)
		KA.koy(pj, KA.kur(ID, "tac"), g, cc.face_dir())
		SavasSuyu.bas(g, 2.5)
		pj.hit(cc, g + Vector3.UP, 3.0, pj.inf(cc, ID, 1.3, {"knock": 16.0, "launch": 4.0, "kind": "heavy", "element": "suiton", "hitstop": 0.08}))
		Sfx.play("water", g, 0.6)
	pj.every(1.1, 0.04, ride, fin)


# ================================================================ Ketsueki Henkan
## Yakındaki rakibin kanı iki ince iple 2 sn yapanın avucuna akar, avuçta berrak suya döner: rakip bağlı kalır, kolu bacağı incelir,
## yapan can ve chakra kazanır; kanı tükenen (%30 altı) kurur
static func _ip(pj, a: Vector3, b: Vector3, ph: float) -> PackedVector3Array:
	var sd := (b - a).cross(Vector3.UP)
	sd = sd.normalized() if sd.length() > 0.01 else Vector3.RIGHT
	var o := PackedVector3Array()
	for j in 24:
		var u := j / 23.0
		o.append(b.lerp(a, u) + sd * sin(ph + u * 6.0) * 0.18 + Vector3.UP * sin(u * PI) * 0.4)
	return o


static func ketsueki_henkan(pj, c: Node3D, t: Node3D) -> void:
	const ID := "ketsueki_henkan_no_jutsu"
	var tt = pj.tg(c, t, 4.5)
	if tt == null:
		if c == Game.player:
			Hud.msg("Ketsueki Henkan: kanını çekecek kadar yakın hedef yok", Color(0.75, 0.2, 0.25))
		return
	pj.busy(c, 2.3)
	var d = pj._face(c, tt)
	pj.anim(c, "push", 1.0)
	var cw = weakref(c)
	var tw = weakref(tt)
	pj.st(tt, "bind", 2.1)
	Combat.popup_text(tt.global_position + Vector3.UP * 2.6, "Kanı çekiliyor!", Color(0.85, 0.2, 0.25))
	Sfx.play("absorb", tt.global_position, 0.8)
	var m0 = tt.get("model")
	var ipler := []
	for q in 2:
		var ip = KA.kur(ID, "akis", 1.0, {"yol": true})
		_sahne(pj, ip)
		ip.global_position = Vector3.ZERO
		ipler.append(ip)
	var kure = KA.kur(ID, "kure", 0.16)
	KA.koy(pj, kure, pj.hand_pos(c), d)
	var damla = KA.kur(ID, "damla")
	tt.add_child(damla)
	damla.position = Vector3.UP * 1.1
	var dw = weakref(damla)
	var mw = weakref(m0) if m0 else null
	var kure_kutu := [kure]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var drain = func(i, k):
		var kure_can = VFX.canli(kure_kutu)
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		var a: Vector3 = x.global_position + Vector3.UP * 1.1
		var b: Vector3 = pj.hand_pos(cc)
		for q in 2:
			if is_instance_valid(ipler[q]):
				ipler[q].yol_ver(_ip(pj, a, b, i * 0.9 + q * PI))
		if is_instance_valid(kure_can):
			kure_can.global_position = b + (b - a).normalized() * 0.15
			kure_can.scale = Vector3.ONE * lerpf(0.16, 0.9, k)
		var m = mw.get_ref() if mw else null
		if m != null and m.get("overlay") != null:   # kurban kuruyup büzülür: kol ve bacaklar incelir (gerçek kemik)
			var th = lerpf(1.0, 0.62, k)
			for bn in ["LeftUpperArm", "RightUpperArm", "LeftUpperLeg", "RightUpperLeg", "LeftLowerArm", "RightLowerArm"]:
				m.overlay.bulk[bn] = th
		if i % 5 == 4:
			var info = pj.inf(cc, ID, 0.32, {"knock": 0.0, "kind": "light", "hitstop": 0.0, "pierce_guard": true})
			x.take_hit(info)
			pj.heal(cc, float(info.get("dmg", 10.0)) * 0.6)
			if "chakra" in cc:
				cc.chakra = minf(cc.max_chakra, cc.chakra + cc.max_chakra * 0.02)
	var kure_kutu2 := [kure]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var fin = func():
		var kure_can = VFX.canli(kure_kutu2)
		var cc = cw.get_ref()
		var x = tw.get_ref()
		for ip in ipler:
			if is_instance_valid(ip):
				ip.queue_free()
		var dm = dw.get_ref()
		if dm != null:
			dm.queue_free()
		var m = mw.get_ref() if mw else null
		if m != null and m.get("overlay") != null:
			var tw2 = m.create_tween()
			tw2.tween_interval(1.5)
			tw2.tween_callback(func():
				if mw.get_ref() != null:
					for bn in ["LeftUpperArm", "RightUpperArm", "LeftUpperLeg", "RightUpperLeg", "LeftLowerArm", "RightLowerArm"]:
						mw.get_ref().overlay.bulk.erase(bn))
		if is_instance_valid(kure_can):
			KA.koy(pj, KA.kur(ID, "patla", 0.6), kure_can.global_position, Vector3.FORWARD)
			kure_can.queue_free()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		var mx = float(x.get("max_hp")) if x.get("max_hp") != null else 100.0
		var hp = float(x.get("hp")) if x.get("hp") != null else mx
		if hp < mx * 0.3:   # kanı tükenen kurban kurur (güçlü hedefte Combat.cap_one_shot kırpar)
			var ex = pj.inf(cc, ID, 1.0, {"knock": 0.0, "kind": "heavy", "pierce_guard": true})
			ex["execute"] = true
			ex["dmg"] = hp + 1.0
			x.take_hit(ex)
			Combat.popup_text(x.global_position + Vector3.UP * 2.8, "Kurudu!", Color(0.85, 0.2, 0.25))
		else:
			x.take_hit(pj.inf(cc, ID, 1.0, {"knock": 4.0, "kind": "heavy", "stun": 1.2, "pierce_guard": true}))
	pj.every(2.0, 0.05, drain, fin)
