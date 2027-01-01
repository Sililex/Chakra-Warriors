extends RefCounted
## Fūton: Kamaitachi Rendan v2 (Fūton rehberi kart 041, palet B): art arda beş kancalı rüzgâr orağı.
## Oynanış eskisiyle birebir (futon_g9.kazahana_kamaitachi_rendan): meşguliyet 0.9, yelpaze tutuşu 1.0 sn, hedef 26 m,
## 0.15 / 0.25 / 0.35 / 0.45 / 0.55 sn çıkış (60 kare/sn'de altı kare arayla), sırayla sağ / sol el, hız 34, güdümlü, delmez, ömür 1.0,
## hasar 0.35 (savurma 3, hafif, kanama 1.5).
## Görsel: plan/blender/futon/v2/kazahana_kamaitachi_rendan.py → data/fx_kazahana_kamaitachi_rendan.bin.
## Gövde (orak) mermiye bağlı, iz ayrı kök (dünyada, mermiden beslenir; mermi erken durursa son geçerli noktada kesilip söner).
## Temasta: hedefte tek ince çizgi + orak ikiye ayrılır, kanca uçları dışa savrulur. Ek hasar / kanama yok.

const ID := "kazahana_kamaitachi_rendan"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")


## Hazırlık (salınımdan önceki son 0.18 sn): dirsek sabit, bilekte iki küçük kesiş çizgisi
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var h := {"c": c}   # gecikmeli çağrılar düğümü doğrudan tutmaz (silinirse hata yağmuru)
	for k in 2:
		pj.after(maxf(0.0, rt - 0.18 + k * 0.08), func(): _bilek(pj, v, h, k))


static func _bilek(pj, v: Dictionary, h: Dictionary, k: int) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if c == null or not pj.live(c):
		return
	var el: Vector3 = pj.hand_pos(c, k == 0)
	var m := O.mi(v, "kesik", O.akim("B"), {"bosluk": 0.0, "akis": 0.0})
	O.sahne().add_child(m)
	m.global_position = el + c.face_dir() * 0.25
	m.global_basis = Basis.looking_at(c.face_dir(), Vector3.UP) * Basis(Vector3.BACK, 0.7 if k == 0 else -0.7) * Basis.from_scale(Vector3(0.18, 1, 1))
	var B := m.global_basis.orthonormalized()
	O.surec(m, 0.12, func(x: float):   # süreç m'ye bağlı: m silinince süreç de durur
		m.global_basis = B * Basis.from_scale(Vector3(0.18 + x * 0.8, 1, 1))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.05) / 0.07, 0.0, 1.0)))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	_tut(c, "temari_ogi_3", 1.0)
	var h := {"c": c, "tt": pj.tg(c, t, 26.0)}   # gecikmeli çağrılar düğümü doğrudan tutmaz (silinirse hata yağmuru)
	for k in 5:
		pj.after(0.15 + k * 0.1, func(): _at(pj, v, h, k))
	Sfx.play("wind", c.global_position, 1.5)


static func _at(pj, v: Dictionary, h: Dictionary, k: int) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if c == null or not pj.live(c):
		return
	var tt: Node3D = h["tt"] if is_instance_valid(h["tt"]) else null
	pj.anim(c, ["slash_a", "slash_b"][k % 2], 2.0)
	var from: Vector3 = pj.hand_pos(c, k % 2 == 0)
	var dir: Vector3 = pj.aim_at(c, tt, from)
	var roll := 0.6 if k % 2 == 0 else -0.6
	var kok := _govde(v, roll)
	var pr = pj.shot(c, from, dir, 34.0, kok, pj.inf(c, ID, 0.35, {"knock": 3.0, "kind": "light", "bleed": 1.5, "element": "fuuton"}), tt, false, 1.0)
	_iz(v, pr, roll)
	var ph := {"pr": pr}
	pr.on_hit = func(p: Vector3, _h) -> void:
		var q = ph["pr"]
		var ileri: Vector3 = q.vel.normalized() if is_instance_valid(q) and q.vel.length() > 0.1 else dir
		_temas(v, p, ileri, roll)
	Sfx.play("whoosh", from, 1.55 + 0.08 * k, 0.55)


static func _tut(c: Node3D, id: String, sn: float) -> void:
	var m = c.get("model")
	if m != null and m.has_method("hold_temp"):
		m.hold_temp(id, sn, "Right")


## Orak gövdesi (mermiye bağlı, -Z ileri): ilk 4 karede incecik çizgiden tam boya açılır (ön kenar önce belirir)
static func _govde(v: Dictionary, roll: float) -> Node3D:
	var kok := Node3D.new()
	if v.is_empty():
		return kok
	var m := O.mi(v, "orak", O.akim("B"), {"bosluk": 0.0, "akis": 1.5})
	m.rotation.z = roll
	m.scale = Vector3(0.85, 1, 0.2)
	kok.add_child(m)
	var zaman := Node.new()   # yalnız açılış süreci (bitince kendisi silinir, orak kalır)
	kok.add_child(zaman)
	var mh := {"m": m}
	O.surec(zaman, 0.07, func(x: float):
		var u := clampf(x / 0.066, 0.0, 1.0)
		if is_instance_valid(mh["m"]):
			mh["m"].scale = Vector3(0.85, 1, 0.2 + 0.65 * u * (2.0 - u)))
	return kok


## İz: ayrı dünya kökü; her kare mermi konumundan (gerçek hız ve yön), boyu yol aldıkça en çok 3.2 m.
## Mermi biterse (çarpma, ömür, savrulma) iz son geçerli noktada kalır ve 0.15 sn'de uçtan söner.
static func _iz(v: Dictionary, pr: Node3D, roll: float) -> void:
	if v.is_empty() or O.kamera_uzak(pr.global_position) > 45.0:
		return
	var iz := O.mi(v, "iz", O.akim("B"), {"bosluk": 0.25, "akis": 6.0})
	O.sahne().add_child(iz)
	iz.global_position = pr.global_position
	iz.visible = false
	var w: WeakRef = weakref(pr)
	var bas := pr.global_position
	var dur := {"son": pr.global_position, "yon": -pr.global_basis.z, "bitti": -1.0}
	O.surec(iz, 2.3, func(x: float):
		var p = w.get_ref()
		if dur["bitti"] < 0.0:
			if p != null and is_instance_valid(p) and not p.dead:
				dur["son"] = p.global_position
				if p.vel.length() > 0.1:
					dur["yon"] = p.vel.normalized()
			else:
				dur["bitti"] = x
		var son: Vector3 = dur["son"]
		var yon: Vector3 = dur["yon"]
		var boy := minf(3.2, son.distance_to(bas))
		if boy < 0.05:
			return
		iz.visible = true
		iz.global_position = son
		iz.global_basis = Basis.looking_at(yon, Vector3.UP if absf(yon.y) < 0.98 else Vector3.RIGHT) * Basis(Vector3.BACK, roll)
		iz.scale = Vector3(0.85, 1, boy)
		if dur["bitti"] >= 0.0:
			var s := clampf((x - float(dur["bitti"])) / 0.15, 0.0, 1.0)
			iz.set_instance_shader_parameter("sonum", s)
			if s >= 1.0:
				iz.visible = false)


## Temas: tek ince kesik çizgisi (0.04 sn'de boyunca açılır, kısa kalır, söner) + orağın iki yarısı dışa ayrılır
static func _temas(v: Dictionary, p: Vector3, ileri: Vector3, roll: float) -> void:
	if v.is_empty():
		return
	var B := Basis.looking_at(ileri, Vector3.UP if absf(ileri.y) < 0.98 else Vector3.RIGHT) * Basis(Vector3.BACK, roll)
	var ks := O.mi(v, "kesik", O.akim("B"), {"bosluk": 0.0, "akis": 0.0})
	O.sahne().add_child(ks)
	ks.global_position = p
	ks.global_basis = B
	O.surec(ks, 0.38, func(x: float):
		var u := clampf(x / 0.04, 0.0, 1.0)
		ks.global_basis = B * Basis.from_scale(Vector3(0.05 + 0.95 * u, 1.0, 1.0))
		ks.set_instance_shader_parameter("sonum", clampf((x - 0.18) / 0.2, 0.0, 1.0)))
	if O.kamera_uzak(p) > 40.0:
		return
	var yan := B.x
	for i in 2:
		var ad := "yarim_s" if i == 0 else "yarim_g"
		var ya := O.mi(v, ad, O.akim("B"), {"bosluk": 0.0, "akis": 1.5})
		O.sahne().add_child(ya)
		var p0 := p - ileri * 0.2
		ya.global_position = p0
		ya.global_basis = B * Basis.from_scale(Vector3(0.85, 1, 0.85))
		var s := -1.0 if i == 0 else 1.0
		O.surec(ya, 0.3, func(x: float):
			ya.global_position = p0 + yan * s * x * 3.2 + ileri * x * 4.0
			ya.global_basis = B * Basis(Vector3.UP, s * x * 2.2) * Basis.from_scale(Vector3(0.85, 1, 0.85) * (1.0 - 0.3 * x))
			ya.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.2, 0.0, 1.0)))
	Sfx.play("whoosh", p, 2.1, 0.35)
