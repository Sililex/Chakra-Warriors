extends RefCounted
## Fūton: Kakeami v2 (Fūton rehberi kart 045, palet B): ileri atılan görünmez rüzgâr ağı; yakaladığını sıkıp 2 sn tutar.
## Oynanış eskisiyle birebir (futon_g8.futon_kakeami): meşguliyet 0.7, hedef 22 m (yoksa 10 m ileri), ağ 0.25 sn'de hedefe uçar,
## saç / kıyafet savrulması (Dangle.gust); 0.25 sn'de yere iner, 0.3 sn sonra 4 m içindekilere bağ 2 sn + hasar 0.6 (savurmasız, hafif),
## 2 sn boyunca 0.4 sn'de bir 4 m içindekilere hasar 0.15.
## Görsel: plan/blender/futon/v2/futon_kakeami.py → data/fx_futon_kakeami.bin. Ağ görünmez: incecik kesik akan teller,
## yalnız düğüm parıltıları ele verir. Uçarken katlıdan açılır; yerde yakalayınca daralır; bağlanan gövdeyi çapraz teller sarar
## (hedefin kendi uzayında). Bağ bitince, hedef ölünce ya da erken kurtulunca teller dışa kıvrılıp söner (hedefi izlemez).

const ID := "futon_kakeami"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const HOLD := 2.0
const R := 4.0


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 22.0)
	var at: Vector3 = tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0
	var from: Vector3 = c.global_position + Vector3.UP * 1.2
	var dir: Vector3 = (at - c.global_position).normalized()
	var L: float = c.global_position.distance_to(at)
	Dangle.gust(from + dir * L * 0.5, dir * 28.0, maxf(L * 0.6, 4.0), 0.7)
	if not v.is_empty():
		_ucus(v, from, at + Vector3.UP * 1.4, dir)
	var h := {"c": c}   # gecikmeli çağrılar düğümü doğrudan tutmaz (silinirse hata yağmuru)
	pj.after(0.25, func(): _in(pj, v, h, at, dir))
	Sfx.play("wind", c.global_position, 1.1)


## 0.25 sn: ağ yere iner; 0.3 sn sonra yakalar (eski satırlar)
static func _in(pj, v: Dictionary, h: Dictionary, at: Vector3, dir: Vector3) -> void:
	var g: Vector3 = pj.gp(at)
	if not v.is_empty():
		_ortu(v, g, _yatay(dir))
	pj.after(0.3, func(): _yakala(pj, v, h, g))


static func _yakala(pj, v: Dictionary, h: Dictionary, g: Vector3) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if c == null:
		return
	for e in pj.enemies_near(c, g, R):
		if pj.live(e) and e.has_method("apply_status"):
			e.apply_status("bind", HOLD)
			pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.4, pj.inf(c, ID, 0.6, {"knock": 0.0, "kind": "light", "element": "fuuton"}))
			if not v.is_empty():
				_sar(pj, v, e)
	Sfx.play("whoosh", g, 1.9, 0.45)
	pj.every(HOLD, 0.4, func(_i, _k): _sik(pj, h, g), Callable())


static func _sik(pj, h: Dictionary, g: Vector3) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if c == null:
		return
	for e in pj.enemies_near(c, g, R):
		if pj.live(e):
			pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, ID, 0.15, {"knock": 0.0, "kind": "light", "element": "fuuton"}))


## Uçuş: katlı ağ (0.3) hedefe giderken 1.6'ya açılır, uçuş yönüne bakar ve yavaşça döner
static func _ucus(v: Dictionary, a: Vector3, b: Vector3, dir: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.add_child(O.mi(v, "ag", O.akim("B"), {"bosluk": 0.55, "akis": 7.0}))
	kok.add_child(O.mi(v, "dugum", O.akim("B"), {"bosluk": 0.0, "akis": 0.0}))
	var B := Basis.looking_at(dir if dir.length() > 0.1 else Vector3.FORWARD, Vector3.UP) * Basis(Vector3.RIGHT, PI * 0.5)
	O.surec(kok, 0.26, func(x: float):
		var u := clampf(x / 0.25, 0.0, 1.0)
		kok.global_position = a.lerp(b, u)
		var s := 0.3 + 1.3 * (1.0 - pow(1.0 - u, 2.0))
		kok.global_basis = B * Basis(Vector3.UP, u * 1.2) * Basis.from_scale(Vector3(s, s, s)))


## Yerdeki ağ: 1.4 m'den 0.12 sn'de iner (yarıçap 4), yakalamada daralır, 2 sn gergin kalır, sonra teller dışa açılıp söner
static func _ortu(v: Dictionary, g: Vector3, d: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var ag := O.mi(v, "ag", O.akim("B"), {"bosluk": 0.45, "akis": 3.0, "salinim": 0.02})
	var dg := O.mi(v, "dugum", O.akim("B"), {"bosluk": 0.0, "akis": 0.0})
	kok.add_child(ag)
	kok.add_child(dg)
	var B := Basis.looking_at(d, Vector3.UP)
	var sure := HOLD + 0.3 + 0.3
	O.surec(kok, sure, func(x: float):
		var in_ := clampf(x / 0.12, 0.0, 1.0)
		var dar := clampf((x - 0.3) / 0.15, 0.0, 1.0)
		var ac := clampf((x - (HOLD + 0.3)) / 0.3, 0.0, 1.0)
		kok.global_position = g + Vector3.UP * lerpf(1.4, 0.12, in_ * in_)
		var s := R * (1.0 - 0.12 * dar * (1.0 - ac) + 0.25 * ac)
		kok.global_basis = B * Basis.from_scale(Vector3(s, 1.0 + 0.4 * ac, s))
		ag.set_instance_shader_parameter("sonum", ac)
		dg.set_instance_shader_parameter("sonum", ac))
	O.YI.ekle(g, R, O.YI.RUZGAR, HOLD, Vector3.ZERO, 0.6)
	_toz(g)


static func _toz(g: Vector3) -> void:
	var uzak := O.kamera_uzak(g)
	if uzak > 40.0:
		return
	var gc: Color = FutonLib.ground_col(g)
	var z := O.zerre(14 if uzak < 18.0 else 6, R * 0.8, Vector3.UP, 60.0, 1.0, 2.5, [gc.to_html(false), gc.darkened(0.3).to_html(false)])
	(z.process_material as ParticleProcessMaterial).emission_sphere_radius = R * 0.8
	O.sahne().add_child(z)
	z.global_position = g + Vector3.UP * 0.1
	z.get_tree().create_timer(1.2).timeout.connect(z.queue_free)


## Saran teller: hedefin çocuğu (kendi uzayında izler); 0.1 sn'de daralarak sarar, bağ sürerken yavaşça sıkar.
## Bağ biterse (süre, erken kurtulma) ya da hedef ölürse 0.15 sn'de dışa kıvrılıp söner.
static func _sar(pj, v: Dictionary, e: Node3D) -> void:
	var boy := float(e.get("height")) if e.get("height") != null else 1.8
	var en := float(e.get("radius")) / 0.4 if e.get("radius") != null else 1.0
	var kok := Node3D.new()
	e.add_child(kok)
	var tel := O.mi(v, "sar", O.akim("B"), {"bosluk": 0.4, "akis": 5.0})
	var dg := O.mi(v, "sar_dugum", O.akim("B"), {"bosluk": 0.0, "akis": 0.0})
	kok.add_child(tel)
	kok.add_child(dg)
	var eh := {"e": e}
	var dur := {"bit": -1.0}
	var sy := boy / 1.8
	var sx := clampf(en, 0.7, 2.5)
	O.surec(kok, HOLD + 0.2, func(x: float):   # süreç kok'a bağlı: hedef silinirse ikisi birlikte gider
		var hd = eh["e"]
		var bagli: bool = is_instance_valid(hd) and pj.live(hd) and (not hd.has_method("has_status") or hd.has_status("bind") or x < 0.1)
		if dur["bit"] < 0.0 and (not bagli or x >= HOLD):
			dur["bit"] = x
		var sar_ := clampf(x / 0.1, 0.0, 1.0)
		var r := sx * (1.6 - 0.6 * sar_) * (1.0 - 0.06 * sin(x * 9.0))
		var son := 0.0
		if dur["bit"] >= 0.0:
			son = clampf((x - float(dur["bit"])) / 0.15, 0.0, 1.0)
			r *= 1.0 + 0.8 * son
		kok.scale = Vector3(r, sy, r)
		kok.rotation.y = x * 1.5
		tel.set_instance_shader_parameter("sonum", son)
		dg.set_instance_shader_parameter("sonum", son)
		if son >= 1.0:
			kok.visible = false)
