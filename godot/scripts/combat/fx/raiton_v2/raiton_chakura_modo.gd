extends RefCounted
## Raiton Chakura Mōdo v2 (Raiton rehberi kart 075, palet A): giriş — ayaklardan göğse kırık ışık hatları tırmanır; sürdürme — bedene yakın
## kısa yaylar (çarpışma alanından geniş değil), hız arttıkça geriye yatan omuz sivrileri, bilek ve ayak bileğinde kısa tüyler; temas — yakına
## gelen rakibe en yakın eklemden akım geçer; çıkış — durum kapanınca örtü yukarıdan tabana doğru çözülür. Yenilemede ikinci örtü üretilmez.
## Görsel: plan/blender/raiton/v2/raiton_chakura_modo.py → data/fx_raiton_chakura_modo.bin
## Oynanış eskisiyle birebir (raiton_g12.chakura_modo): meşguliyet 0.6, süre Modes.mode_s, hız 1.3 / yakın dövüş 1.25 / zırh 0.9
## (oyuncu Buffs, yapay zekâ add_buff), "rai_reflex" 0.3, her 0.25 sn'de 2.2 m içindeki rakibe hasar 0.12 (geri itme 2, hafif, felç 0.4).

const ID := "raiton_chakura_modo"
const R := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const RENK := Color(0.55, 0.8, 1.0)
const META := "rcm_v2"


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := R.yukle(ID)
	var MD = LazyFx.g("Modes")
	var D: float = MD.mode_s(ID)
	if c is Player:
		Buffs.add(ID, D, {"speed": 1.3, "melee": 1.25, "armor": 0.9, "_desc": "refleks şimşek kaçışı, sana vuranı çarpar"})
	elif c.has_method("add_buff"):
		c.add_buff(ID, D, {"speed": 1.3, "melee": 1.25, "armor": 0.9})
	c.set_meta("rai_reflex", 0.3)
	var cw: WeakRef = weakref(c)
	MD.watch(c, ID, D, 0.25, func(_i):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		for e in pj.enemies_near(cc, cc.global_position, 2.2):   # yakına gelen çarpılır
			if pj.live(e):
				_kopru(pj, v, cc, e)
				pj.hit(cc, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(cc, ID, 0.12, {"knock": 2.0, "kind": "light", "element": "raiton", "stun": 0.4})), func():
		var cc = cw.get_ref()
		if cc != null:
			cc.remove_meta("rai_reflex"))
	LazyFx.g("ModlarV3").izle(pj, c, ID, "rch", "rai", D)   # görünüş 2026-12-31: Blender modu
	Sfx.play("chidori", c.global_position, 0.7)


## Örtüyü kur (zaten varsa sayacı artır, ikinci örtü yok). Sürdürme her karede: kemik konumları + yapanın yönü, hızla omuz sivrileri geri yatar
static func _ortu(pj, c: Node3D, v: Dictionary) -> Node3D:
	var eski = c.get_meta(META) if c.has_meta(META) else null
	if eski != null and is_instance_valid(eski):
		eski.set_meta("say", int(eski.get_meta("say", 1)) + 1)
		return eski
	var boy := (float(c.get("height")) if c.get("height") != null else 1.75) / 1.75
	var A := R.simsek("A", 1.5)
	var kat := Node3D.new()
	kat.name = "RaitonChakuraModo"
	kat.set_meta("say", 1)
	c.add_child(kat)
	c.set_meta(META, kat)
	var parcalar: Array = []
	# giriş: ayaktan göğse tırmanan hatlar (0.45 sn), sonra söner
	var gr := R.mi(v, "giris", A, {"yuru": 0.0, "titre": 0.02, "sik": 24.0})
	kat.add_child(gr)
	gr.scale = Vector3.ONE * boy
	R.surec(gr, 0.75, func(x: float):
		gr.set_instance_shader_parameter("yuru", clampf(x / 0.45, 0.0, 1.0) * 1.05)
		gr.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.3, 0.0, 1.0)))
	# sürdürme parçaları (kemik ekleri: konum kemikten, yön yapandan ya da kemikten)
	var gv := _ek(pj, c, kat, "UpperChest", R.mi(v, "govde", A, {"titre": 0.015, "sik": 20.0, "sonum": 1.0}), boy)
	var om := _ek(pj, c, kat, "UpperChest", R.mi(v, "omuz", A, {"titre": 0.01, "sik": 18.0, "sonum": 1.0}), boy)
	var oml := _ek(pj, c, kat, "UpperChest", R.mi(v, "omuz", A, {"titre": 0.01, "sik": 18.0, "sonum": 1.0}), boy)
	var tuyler: Array = []
	for b in ["RightHand", "LeftHand", "RightFoot", "LeftFoot"]:
		var tu := _ek(pj, c, kat, b, R.mi(v, "tuy", A, {"titre": 0.008, "sik": 22.0, "sonum": 1.0}), boy)
		if tu.get_parent() is BoneAttachment3D:   # kemik ekseni (Y) boyunca halka, tüyler geriye
			tuyler.append(tu)
		else:
			tu.visible = false
	var isik := OmniLight3D.new()
	isik.light_color = RENK
	isik.light_energy = 1.4
	isik.omni_range = 5.0
	isik.shadow_enabled = false
	isik.position = Vector3.UP * 1.1
	kat.add_child(isik)
	var cw: WeakRef = weakref(c)
	var st := {"t0": Time.get_ticks_msec(), "egim": 0.0}
	var h := {"gv": gv, "om": om, "oml": oml}   # kemik ekleri model yenilenince silinebilir: işlev düğümü doğrudan yakalamaz
	var tw := Game.safe_loops(kat.create_tween())
	tw.tween_method(func(_x: float):
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc) or not kat.is_inside_tree() or kat.has_meta("bitiyor"):
			return
		var t := (Time.get_ticks_msec() - int(st["t0"])) / 1000.0
		var giris := clampf((t - 0.25) / 0.3, 0.0, 1.0)
		var vel = cc.get("velocity")
		var hiz: float = Vector2(vel.x, vel.z).length() if vel is Vector3 else 0.0
		st["egim"] = lerpf(float(st["egim"]), clampf(hiz / 12.0, 0.0, 1.0), 0.15)
		var fd: Vector3 = cc.face_dir() if cc.has_method("face_dir") else -cc.global_basis.z
		fd.y = 0.0
		var yb := Basis.looking_at(fd.normalized() if fd.length() > 0.1 else Vector3.FORWARD, Vector3.UP)
		var g = h["gv"]
		if is_instance_valid(g):
			g.global_basis = yb * Basis.from_scale(Vector3.ONE * boy)
			_son(g, 1.0 - giris)
		for e in [[h["om"], 1.0], [h["oml"], -1.0]]:
			if not is_instance_valid(e[0]):
				continue
			var n: Node3D = e[0]
			var yan: float = e[1]
			n.global_basis = yb * Basis(Vector3.RIGHT, deg_to_rad(10.0 + 55.0 * float(st["egim"]))) * Basis.from_scale(Vector3(yan, 1.0, 1.0) * boy)
			var pp: Node3D = n.get_parent()
			var o: Vector3 = pp.global_position if pp is BoneAttachment3D else kat.global_position + Vector3.UP * 1.35 * boy
			n.global_position = o + yb * (Vector3(0.17 * yan, 0.1, 0.02) * boy)
			_son(n, 1.0 - giris)
		for tu in tuyler:
			if is_instance_valid(tu):
				_son(tu, 1.0 - giris), 0.0, 1.0, 1.0)
	return kat


## Kemik eki altına (yoksa yapanın altına) parçayı koy; döndürülen tutucu düğüm döner
static func _ek(pj, c: Node3D, kat: Node3D, kemik: String, m: MeshInstance3D, boy: float) -> Node3D:
	var tut := Node3D.new()
	tut.add_child(m)
	var ba = pj.bone_attach(c, kemik)
	if ba:
		ba.add_child(tut)
		var bl: Array = kat.get_meta("ekler", [])
		bl.append(ba)
		kat.set_meta("ekler", bl)
	else:
		kat.add_child(tut)
		tut.position = Vector3.UP * 1.3 * boy
	tut.scale = Vector3.ONE * boy
	var tl: Array = kat.get_meta("parca", [])
	tl.append(m)
	kat.set_meta("parca", tl)
	return tut


static func _son(n: Node3D, s: float) -> void:
	for m in n.get_children():
		if m is MeshInstance3D:
			m.set_instance_shader_parameter("sonum", s)


## Temas: rakibe en yakın eklemden (el / ayak / göğüs) kısa akım (0.15 sn)
static func _kopru(pj, v: Dictionary, c: Node3D, e: Node3D) -> void:
	if v.is_empty():
		return
	var hedef: Vector3 = e.global_position + Vector3.UP
	var a: Vector3 = c.global_position + Vector3.UP * 1.2
	var en := a.distance_to(hedef)
	for sag in [true, false]:
		var h: Vector3 = pj.hand_pos(c, sag)
		if h.distance_to(hedef) < en:
			en = h.distance_to(hedef)
			a = h
	if en < 0.2:
		return
	var m := R.mi(v, "kopru", R.simsek("A", 1.8), {"yuru": 0.0, "titre": 0.03, "sik": 30.0})
	R.sahne().add_child(m)
	m.global_position = a
	m.look_at(hedef, Vector3.UP if absf((hedef - a).normalized().y) < 0.97 else Vector3.RIGHT)
	m.scale = Vector3(1.0, 1.0, en)
	R.surec(m, 0.16, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.04, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.07) / 0.09, 0.0, 1.0)))
	Sfx.play("zap", hedef, randf_range(1.1, 1.4), 0.4)


## Çıkış: sayaç sıfırlanınca örtü yukarıdan tabana doğru çözülür (0.4 sn), kemik ekleri silinir
static func _bitir(c) -> void:
	if c == null or not is_instance_valid(c) or not c.has_meta(META):
		return
	var kat = c.get_meta(META)
	if kat == null or not is_instance_valid(kat):
		c.remove_meta(META)
		return
	var say := int(kat.get_meta("say", 1)) - 1
	kat.set_meta("say", say)
	if say > 0:
		return
	c.remove_meta(META)
	var parca: Array = kat.get_meta("parca", [])
	var ekler: Array = kat.get_meta("ekler", [])
	kat.set_meta("bitiyor", true)
	var tw: Tween = kat.create_tween()
	tw.tween_method(func(x: float):
		for m in parca:
			if is_instance_valid(m):
				m.set_instance_shader_parameter("sonum", x), 0.0, 1.0, 0.4)
	tw.tween_callback(func():
		for b in ekler:
			if is_instance_valid(b):
				b.queue_free()
		kat.queue_free())
