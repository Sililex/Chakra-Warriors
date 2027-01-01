extends RefCounted
## Suiton grup 9: Kanchi Suikyū. Görünen küre, toplanan su iplikleri, algı dalgası, işaret halkası, dağılma ve damla Blender'dan
## (plan/blender/suiton/grup9.py; boya plan/blender/suiton/madde.py + shaders/suiton/suiton_algi). Kare dizisi oynatıcısı katon_alev.gd;
## algı yarıçapı / süresi, hedef seçimi eski kayıtla (arcane_fx) birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


# ================================================================ Kanchi Suikyū
## Yerden sarmal su iplikleri avuca toplanır, avucun üstünde iri saydam algı küresi durur (alt yarısı koyu su, yüzünde iç içe halkalar).
## 0,6 sn sonra yerde 16 m'ye yayılan ince su halkası; algılanan her rakibin ayağında süre boyunca küçük halka (oyuncuda).
## 2,8 sn sonra küre dağılıp yere iner, küçük ıslaklık bırakır.
static func kanchi_suikyu(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "kanchi_suikyu"
	var AF = load("res://scripts/combat/fx/arcane_fx.gd")   # algı yarıçapı / süresi ve hedefler eski kayıttaki gibi
	var rd: Vector2 = AF._sense_rd(ID)
	Combat.start_sensing(c, rd.x, rd.y)
	var cw = weakref(c)
	var ust = func():
		var x = cw.get_ref()
		return pj.hand_pos(x, true) + Vector3.UP * 0.3 if x != null and is_instance_valid(x) else null
	var ayak = pj.gp(c.global_position)
	KA.koy(pj, KA.kur(ID, "topla"), ayak, c.face_dir())
	var kure := KA.kur(ID, "kure", 1.1, {"omur": 2.8, "sonme": 0.2, "dogus": 0.35})
	kure.visible = false
	KA.koy(pj, kure, ust.call(), Vector3.FORWARD)
	kure.tik = func(dz, _dt):
		var pv = ust.call()
		if pv == null:
			dz.bitir(0.15)
			return
		dz.visible = dz.t > 0.3
		dz.global_position = pv
	pj.after(2.8, func():
		var pv = ust.call()
		if pv == null:
			return
		KA.koy(pj, KA.kur(ID, "dagil", 1.1), pv, Vector3.FORWARD)
		KA.kor_at(pj, ID, pv, 14, 0.7, {"yon": Vector3.UP, "ac": 110.0, "v0": 0.8, "v1": 2.2, "ya": 0.3, "boy": 0.12, "gy": -14.0})
		pj.after(0.35, func():
			KA.iz(pj, ID, pj.gp(pv), Vector2.ONE * 1.8, 4.0)))
	pj.after(0.6, func():
		var x = cw.get_ref()
		if x != null and is_instance_valid(x):
			KA.koy(pj, KA.kur(ID, "dalga", 2.0), pj.gp((x as Node3D).global_position) + Vector3.UP * 0.03, Vector3.FORWARD))
	if c is Player:
		for f in AF._targets(c, rd.x):
			_isaret(pj, ID, f, rd.y)
	Sfx.play("water", c.global_position, 0.8)


## Algılanan rakibin ayağında süre boyunca açılan halkalar (rakibi izler)
static func _isaret(pj, id: String, f: Node3D, sn: float) -> void:
	var fw = weakref(f)
	var h := KA.kur(id, "isaret", 1.0, {"omur": sn, "sonme": 0.4})
	KA.koy(pj, h, pj.gp(f.global_position) + Vector3.UP * 0.03, Vector3.FORWARD)
	h.tik = func(dz, _dt):
		var x = fw.get_ref()
		if x == null or not is_instance_valid(x) or x.is_dead():
			dz.bitir(0.3)
			return
		dz.global_position = pj.gp((x as Node3D).global_position) + Vector3.UP * 0.03


# ================================================================ Santōka
## Ağızdan (boruyla üfler gibi) saydam, gri konturlu üç kabarcıklık küme süzülür, ardında kendi damlaları; hedefe güdümlü.
## Değdiği yerde kabarcıklar patlar; yere yakınsa zemin zeytin-kahve asit çamuruna döner (dışa açılan kıvrık sırtlar, 3,2 sn),
## erittiği yerden beyaz buhar kıvrımları yükselir, çamurdan kabarcıklar çıkar. İsabet: 4 sn yanma (eski kayıtla aynı).
static func santoka(pj, c: Node3D, t: Node3D) -> void:
	const ID := "santoka"
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 22.0)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		var from = KA.agiz(pj, c)
		var holder := Node3D.new()
		holder.add_child(KA.kur(ID, "kabarcik", 1.4, {"dogus": 0.18}))
		var iz := KA.kor(ID, 12, 0.6, {"bir": false, "yon": Vector3.DOWN, "ac": 35.0, "v0": 0.2, "v1": 0.8, "ya": 0.2, "boy": 0.1, "gy": -9.0, "savur": 0.5})
		holder.add_child(iz)
		var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 28.0, holder, pj.inf(c, "santoka", 1.0, {"knock": 2.0, "kind": "heavy", "element": "suiton"}), tt, false, 1.2, func(p, h):
			_asit_cicegi(pj, ID, p)
			if h and pj.live(h) and h.has_method("apply_status"):
				h.apply_status("burn", 4.0))
		pr.radius = 0.5
		pr.homing_turn = 2.5)
	Sfx.play("water", c.global_position, 1.4)


static func _asit_cicegi(pj, id: String, p: Vector3) -> void:
	KA.kor_at(pj, id, p, 18, 0.6, {"yon": Vector3.UP, "ac": 150.0, "v0": 1.5, "v1": 4.0, "ya": 0.3, "boy": 0.14, "gy": -9.0})
	var g = pj.gp(p)
	if p.y - g.y >= 2.5:
		return
	var h := KA.kur(id, "havuz", 1.6, {"omur": 3.2, "sonme": 0.6, "dogus": 0.3})
	KA.koy(pj, h, g + Vector3.UP * 0.03, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
	KA.iz(pj, id, g, Vector2.ONE * 5.6, 6.0)
	for k in 3:
		var a := k * TAU / 3.0 + randf() * 0.5
		pj.after(0.15 + k * 0.35, func():
			KA.koy(pj, KA.kur(id, "buhar", randf_range(0.8, 1.2)), g + Vector3(cos(a) * 1.0, 0.05, sin(a) * 1.0), Vector3.FORWARD.rotated(Vector3.UP, a)))
	var kb := KA.kor(id, 10, 1.2, {"bir": false, "kutu": Vector3(1.0, 0.05, 1.0), "yon": Vector3.UP, "ac": 10.0, "v0": 0.3, "v1": 0.6, "boy": 0.12, "gy": 0.4, "savur": 0.3})
	KatonLib.put(pj, kb, g + Vector3.UP * 0.05)
	pj.after(3.0, func():
		if is_instance_valid(kb):
			kb.emitting = false)
	KatonLib.kill(pj, 4.4, kb)
