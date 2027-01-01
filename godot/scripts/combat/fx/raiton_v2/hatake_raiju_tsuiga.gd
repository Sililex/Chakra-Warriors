extends RefCounted
## Raiton: Raijū Tsuiga (Hatake) v2 (Raiton rehberi kart 064, palet D): kılıç ucundan ayrılıp hedefi izleyen yıldırım tazısı.
## Oynanış eskisiyle birebir (raiton_g2.hatake_raiju_tsuiga): meşguliyet 0.8, hedef 30 m, 0.3 sn sonra 1 m önden (zemin + 1.3 m) mermi:
## hız 24, güdüm (hedefli), ömür 2.0, hasar 2.0, savurma 10, sersemletme 1.2; isabette ıslak zemin çarpması (1.2).
## Görsel: plan/blender/raiton/v2/hatake_raiju_tsuiga.py → data/fx_hatake_raiju_tsuiga.bin. Akım kabzadan çelik uca yürür, uçta burun ve kulak
## belirir; tazı uçtan ayrılıp büyür, zeminde dörtnala koşar (bacaklar her kare, yük taşıyan pati geriye süpürülür), kuyruğu saf elektrik;
## çene temasında iki ince kanca hedefe kapanır.

const ID := "hatake_raiju_tsuiga"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const RENK := ["3FA8E0", "1656A4", "0A2C5E"]
const ON_KOK := Vector3(0.13, 0.76, -0.44)
const ARKA_KOK := Vector3(0.14, 0.83, 0.6)
const ON_BOY := 0.32
const ARKA_BOY := 0.36
const KY_KOK := Vector3(0, 1.0, 0.75)
const ADIM := 3.0   # dörtnala adım sıklığı (kez / sn)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 30.0)
	if not v.is_empty():
		_kilic(pj, v, c, 0.42)
	var tut := {"c": weakref(c), "tt": weakref(tt) if tt else null}   # geç işlev serbest düğüm yakalamaz
	pj.after(0.3, func():
		var cc = tut["c"].get_ref()
		var tc = tut["tt"].get_ref() if tut["tt"] else null
		if not pj.live(cc):
			return
		var d: Vector3 = _yassi(pj.fwd(cc, tc))
		var uc: Vector3 = pj.live_hand(cc, true) + cc.face_dir() * 0.75   # kılıcın ucu
		var head := Node3D.new()
		var kos := _tazi(v) if not v.is_empty() else Node3D.new()
		head.add_child(kos)
		var pr = pj.shot(cc, pj.gp(cc.global_position + d) + Vector3.UP * 1.3, d, 24.0, head, pj.inf(cc, ID, 2.0, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 1.2}), tc, false, 2.0, func(p, h):
			var g: Vector3 = pj.gp(p)
			if not v.is_empty():
				_isir(v, p, g, d, h)
			RaitonLib.wet_shock(p, 1.2)
			Sfx.play("zap", p, 1.1, 0.8))
		var yas := [0.0, 0.0]
		pr.on_tick = func(p2, dt):
			yas[0] += dt
			if not v.is_empty():
				_kos(pj, p2, kos, uc, yas, dt)
		_kos(pj, pr, kos, uc, yas, 0.0)
		Sfx.play("clink", uc, 1.5, 0.6))
	Sfx.play("chidori", c.global_position, 1.2)


static func _yassi(d: Vector3) -> Vector3:
	var f := Vector3(d.x, 0.0, d.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


## Akım kabzadan çelik uca yürür (sarmal), uçta burun ve kulaklar belirir; el nereye giderse oraya
static func _kilic(pj, v: Dictionary, c: Node3D, sn: float) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var m := O.mi(v, "sert_kilic", O.simsek("D", 1.7), {"yuru": 0.0, "titre": 0.012, "sik": 26.0})
	kok.add_child(m)
	var cw: WeakRef = weakref(c)
	var l := O.isik(kok, 0.0, 3.5, Color(0.5, 0.85, 1.0))
	if l:
		l.position = Vector3(0, 0, -0.6)
	O.surec(kok, sn, func(x: float):
		var cx = cw.get_ref()
		if cx == null or not is_instance_valid(cx):
			kok.visible = false
			return
		var f: Vector3 = cx.face_dir()
		kok.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP), pj.live_hand(cx, true))
		m.set_instance_shader_parameter("yuru", clampf(x / 0.28, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.12, 0.0, 1.0))
		if l:
			l.light_energy = 1.5 * clampf(x / 0.2, 0.0, 1.0))


## Tazı: katı gövde + damar + iki parça bacaklar + elektrik kuyruk (-Z burun, köken zemin)
static func _tazi(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	var mat := O.govde(RENK)
	g.add_child(O.mi(v, "sert_govde", mat))
	var dm := O.mi(v, "sert_damar", O.simsek("D", 1.6), {"yuru": 2.0, "titre": 0.015, "sik": 20.0})
	dm.name = "dm"
	g.add_child(dm)
	for s in [1.0, -1.0]:
		for on in [true, false]:
			var ust := Node3D.new()
			ust.name = ("o" if on else "a") + ("R" if s > 0 else "L")
			ust.position = (ON_KOK if on else ARKA_KOK) * Vector3(s, 1, 1)
			ust.add_child(O.mi(v, "sert_govde_ou" if on else "sert_govde_au", mat))
			var alt := Node3D.new()
			alt.name = "alt"
			alt.position = Vector3(0, -(ON_BOY if on else ARKA_BOY), 0)
			alt.add_child(O.mi(v, "sert_govde_oa" if on else "sert_govde_aa", mat))
			ust.add_child(alt)
			g.add_child(ust)
	var ky := Node3D.new()
	ky.name = "ky"
	ky.position = KY_KOK
	ky.add_child(O.mi(v, "sert_kuyruk", O.simsek("D", 1.7), {"titre": 0.04, "sik": 22.0}))
	g.add_child(ky)
	for m in g.get_children():
		if m is GeometryInstance3D and m != dm:
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var l := O.isik(kok, 1.8, 5.0, Color(0.5, 0.85, 1.0))
	if l:
		l.position = Vector3(0, 1.1, 0)
	return kok


## Bir bacağın açısı (derece): yük evresinde (adımın ilk %35'i) öne -> arkaya hızlı süpürme (pati zemini tutar), salınımda geri döner
static func _aci(f: float) -> Vector2:
	f = fposmod(f, 1.0)
	if f < 0.35:
		return Vector2(lerpf(32.0, -38.0, f / 0.35), 0.0)
	var u := (f - 0.35) / 0.65
	var e := u * u * (3.0 - 2.0 * u)
	return Vector2(lerpf(-38.0, 32.0, e), sin(PI * u))   # y: diz / bilek bükümü (0..1)


static func _kos(pj, p2: Node3D, kos: Node3D, uc: Vector3, yas: Array, dt: float) -> void:
	if not is_instance_valid(kos) or not kos.is_inside_tree():
		return
	var t: float = yas[0]
	var vel: Vector3 = p2.get("vel")
	var yon := _yassi(vel)
	var p: Vector3 = p2.global_position
	var yz: float = pj.gp(p).y
	var zemin := Vector3(p.x, yz if p.y - yz < 2.2 else p.y - 1.3, p.z)
	# kılıç ucundan ayrılış: 0.14 sn'de uçtan zemine iner ve büyür
	var cik := clampf(t / 0.14, 0.0, 1.0)
	var e := 1.0 - pow(1.0 - cik, 3.0)
	kos.global_transform = Transform3D(Basis.looking_at(yon, Vector3.UP), uc.lerp(zemin, e))
	var g: Node3D = kos.get_node_or_null("g")
	if g == null:
		return
	g.scale = Vector3.ONE * (0.25 + 0.75 * e)
	var f := t * ADIM
	g.position.y = 0.06 * absf(sin(TAU * f))
	g.rotation.x = deg_to_rad(4.0 * sin(TAU * f + 0.8))
	var faz := {"aL": 0.0, "aR": 0.1, "oL": 0.5, "oR": 0.6}
	for k in faz:
		var b: Node3D = g.get_node_or_null(k)
		if b == null:
			continue
		var a := _aci(f + float(faz[k]))
		var on: bool = k.begins_with("o")
		b.rotation.x = deg_to_rad(a.x * (1.0 if on else 0.85))
		(b.get_node("alt") as Node3D).rotation.x = deg_to_rad((-55.0 if on else 45.0) * a.y + (-6.0 if on else 10.0))
	var ky: Node3D = g.get_node_or_null("ky")
	if ky:
		ky.rotation.x = deg_to_rad(8.0 * sin(TAU * f - 1.4))
		ky.rotation.y = deg_to_rad(10.0 * sin(TAU * f * 0.5 - 2.0))
	var dm: GeometryInstance3D = g.get_node_or_null("dm")
	if dm:
		dm.visible = O.kamera_uzak(p) < 60.0
	# yerdeyse ayak altında çim kısa yatar (dünya tepkisi), her 0.16 sn
	yas[1] += dt
	if yas[1] > 0.16 and p.y - yz < 2.2 and t > 0.14:
		yas[1] = 0.0
		O.YI.ekle(Vector3(p.x, yz, p.z), 1.0, O.YI.RUZGAR, 0.5, -yon, 0.6)


## Çene teması: iki ince kanca (üst / alt) hedefe 0.08 sn'de kapanır, sonra söner; yerde yanık
static func _isir(v: Dictionary, p: Vector3, g: Vector3, d: Vector3, h) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var at: Vector3 = p
	if is_instance_valid(h) and h is Node3D:
		var hb = h.get("height")
		at = h.global_position + Vector3.UP * (float(hb) * 0.55 if hb != null else 1.0)
	kok.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP), at + d * 0.25)
	var ks: Array = []
	for s in [1.0, -1.0]:
		var piv := Node3D.new()
		kok.add_child(piv)
		piv.rotation.z = 0.0 if s > 0 else PI
		var m := O.mi(v, "sert_kanca", O.simsek("D", 1.9), {"titre": 0.02, "sik": 24.0, "yuru": 0.0})
		piv.add_child(m)
		ks.append(piv)
	var l := O.isik(kok, 5.0, 10.0, Color(0.5, 0.85, 1.0))
	O.surec(kok, 0.55, func(x: float):
		var u := clampf(x / 0.08, 0.0, 1.0)
		for piv in ks:
			piv.rotation.x = deg_to_rad(lerpf(-70.0, 25.0, u * u))
			(piv.get_child(0) as GeometryInstance3D).set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 1.05)
			(piv.get_child(0) as GeometryInstance3D).set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.35, 0.0, 1.0))
		if l:
			l.light_energy = 5.0 * (1.0 - clampf(x / 0.35, 0.0, 1.0)))
	if p.y - g.y < 2.5:
		O.YI.ekle(g, 2.4, O.YI.YANIK, 7.0)
	if O.kamera_uzak(p) < 30.0:
		var k := O.kivilcim(10, 0.25, Vector3.UP, 70.0, 2.5, 6.0, ["D6FFFF", "40C9EF"])
		O.sahne().add_child(k)
		k.global_position = at
		k.get_tree().create_timer(0.6).timeout.connect(k.queue_free)
