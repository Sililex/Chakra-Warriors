extends RefCounted
## Katon: Gōka Messhitsu v2 (Katon rehberi kart 18): ÖNE DEVRİLEN kalın bir alev dalgası (Mekkyaku'nun dik, parçalı perdesinden
## farkı: tek, yuvarlanan tepe; ön dudak kendi üzerine kıvrılır, altında gölgeli boşluk, arkada seyrek is).
## Etkin gönderici: PathJutsu (p_katon_goka_messhitsu → katon_g4.messhitsu). Oynanış birebir: meşguliyet 1.4, atışta 26 m / 60° /
## 5 m yükseklikte alan isabeti 2.2 (itme 14, ağır, yanma 4), 0.5 sn sonra sarsıntı 1.2.
## Görsel: plan/blender/katon/v2/katon_goka_messhitsu.py. Dalga 0.5 sn'de 2 → 26 m yürür, yelpaze genişliğince açılır, zemini izler;
## 0.5 sn'de temas hattında kırılır (dudak çöker, ileri kıvılcım dilleri), geçtiği yerde alçak alev şeridi hızla kararır.

const ID := "katon_goka_messhitsu"
const BOYA := {
	"dalga": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.6, 4), "kontrast": 2.1, "yirt": 0.55, "delik": 0.05, "kontur": 0.14}],
	"is": [Vector3(0.05, 0.038, 0.042), Vector3(0.13, 0.095, 0.09), Vector3(0.26, 0.19, 0.15), Vector3(0.42, 0.28, 0.18), {"sik": Vector2(2.4, 6.0), "kontrast": 1.0, "yirt": 0.7, "delik": 0.24, "kontur": 0.03}],
	"bosluk": [Vector3(0.05, 0.004, 0.012), Vector3(0.16, 0.01, 0.025), Vector3(0.75, 0.07, 0.02), Vector3(1.5, 0.28, 0.03), {"sik": Vector2(1.5, 3), "kontrast": 0.8, "yirt": 0.3, "kontur": 0.08}],
	"art": [Vector3(0.17, 0.008, 0.035), Vector3(1.2, 0.12, 0.018), Vector3(2.4, 0.75, 0.04), Vector3(4.6, 3.2, 0.7), {"sik": Vector2(4, 3), "kontrast": 1.6, "yirt": 0.62, "delik": 0.12, "kontur": 0.14}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/katon_v2/yardim_16_22.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (zorlanan), 1.2 sn toparlanma; kendi 60 kare/sn klibi (avuçlar bitişik, öne yürür)
const PANIM := {"base": "breath", "bl": "k_katon_goka_messhitsu", "pre": 0.7, "post": 1.2, "kendi": true}
const YOL := 0.5      # dalganın 26 m'ye varış / kırılma anı (eski sarsıntı anı)
const MENZIL := 26.0


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


## Mühürden sonra: gövde öne katlanırken önündeki zemin çizgisi kızarır (son 0.35 sn)
static func form(pj, c: Node3D, rt: float) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.after(maxf(0.0, rt - 0.35), func():
		var c_l0: Node3D = __cw.get_ref()
		if not pj.live(c_l0):
			return
		Sfx.play("wind", c_l0.global_position, 0.5, 0.5)
		var d: Vector3 = c_l0.face_dir()
		var p: Vector3 = c_l0.global_position + d * 1.6
		var a := O.mi(v, "art", _boya("art"), {"dalga": 0.02, "salinim": 0.04, "akis": 1.5})
		O.sahne().add_child(a)
		a.global_position = Vector3(p.x, Y.zemin(p), p.z)
		a.global_basis = Basis(d.cross(Vector3.UP).normalized(), Vector3.UP, -d)
		O.surec(a, 0.55, func(x: float):
			a.scale = Vector3(0.12 + 0.08 * clampf(x / 0.35, 0.0, 1.0), 0.25 + 0.5 * clampf(x / 0.35, 0.0, 1.0), 0.6)
			a.set_instance_shader_parameter("isi", 0.3 + 0.7 * clampf(x / 0.35, 0.0, 1.0))
			a.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.15, 0.0, 1.0))))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.4)
	var d = pj.fwd(c, t)
	pj.anim(c, "push", 1.3)
	var o: Vector3 = c.global_position
	_dalga(pj, v, o, d)
	# --- oynanış (katon_g4.messhitsu'dan birebir)
	Combat.hit_zone(c, c.global_position, d, 26.0, 60.0, 5.0, pj.inf(c, ID, 2.2, {"knock": 14.0, "kind": "heavy", "element": "katon", "burn": 4.0}))
	pj.after(0.5, func():
		pj.shake(1.2))
	Sfx.play("fire", c.global_position, 0.4)
	Sfx.play("whoosh", c.global_position, 0.55, 0.8)   # yaklaşan dalga


## Dalga: her kare ilerler, yelpaze genişliğine açılır, zemini izler; YOL anında kırılır
static func _dalga(pj, v: Dictionary, o: Vector3, d: Vector3) -> void:
	var F := _boya("dalga")
	var side := d.cross(Vector3.UP).normalized()
	var uzak := O.kamera_uzak(o + d * 13.0)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = o
	kok.global_basis = Basis(side, Vector3.UP, -d)
	var dg := Node3D.new()   # dalga gövdesi (ölçek ve devrilme bu düğümde)
	kok.add_child(dg)
	var govde := O.mi(v, "dalga", F, {"dalga": 0.22, "salinim": 0.35, "akis": 3.4})
	var bosluk := O.mi(v, "bosluk", _boya("bosluk"), {"dalga": 0.1, "salinim": 0.05, "akis": 1.2, "isi": 0.0})
	var dil := O.mi(v, "diller", F, {"dalga": 0.1, "salinim": 0.4, "akis": 3.8})
	dg.add_child(govde)
	dg.add_child(bosluk)
	if uzak < 70.0:
		dg.add_child(dil)
	var isk := O.isik(kok, 8.0, 24.0)
	var ses := Y.dongu_ses(dg, "fire", 0.5, 0.9)
	var bas: MeshInstance3D = null
	if uzak < 35.0:
		bas = Y.isi(Vector2(1, 1))
		kok.add_child(bas)
	var st := {"y": Y.zemin(o + d * 2.0), "art": 2.0, "is": 0.0, "kir": false}
	O.surec(kok, 1.3, func(x: float):
		var dt := 1.0 / maxf(1.0, Engine.get_frames_per_second())
		var u := clampf(x / YOL, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - u, 1.6)
		var mes := lerpf(2.0, MENZIL - 2.0, e)
		var yari := mes * 0.577 + 1.5                       # 60° yelpazenin yarı genişliği
		var wp := o + d * mes
		st["y"] = lerpf(float(st["y"]), Y.zemin(wp), 1.0 - exp(-10.0 * dt))
		var kir := clampf((x - YOL) / 0.45, 0.0, 1.0)       # kırılma: dudak çöker, öne devrilir
		var boy := lerpf(0.55, 1.15, e) * (1.0 - 0.65 * kir)
		dg.position = Vector3(0, float(st["y"]) - o.y - 0.4, -mes)
		dg.scale = Vector3(yari / 10.0, boy, lerpf(0.6, 1.0, e))
		dg.rotation.x = -0.55 * kir * kir                    # tepe öne yıkılır
		var son := clampf((x - YOL - 0.15) / 0.6, 0.0, 1.0)
		for m in [govde, dil]:
			(m as MeshInstance3D).set_instance_shader_parameter("isi", 1.0 - 0.3 * e - 0.4 * kir)
			(m as MeshInstance3D).set_instance_shader_parameter("sonum", son * son)
		bosluk.set_instance_shader_parameter("sonum", clampf(son * 1.4, 0.0, 1.0))
		dil.set_instance_shader_parameter("kivir", -1.2 * kir)
		if isk:
			isk.position = dg.position + Vector3(0, 4.0 * boy, 0)
			isk.light_energy = 8.0 * (1.0 - son)
		if bas:
			bas.position = dg.position + Vector3(0, 3.0 * boy, 1.5)
			bas.scale = Vector3(yari * 1.6, 7.0 * boy, 1.0)
			bas.set_instance_shader_parameter("guc", 1.2 * (1.0 - son))
		# geçtiği yerde hızla kararan alçak alev şeridi (her ~3.5 m)
		if mes > float(st["art"]) + 3.5 and not st["kir"]:
			st["art"] = mes
			_art(v, o + d * (mes - 1.5), d, side, (mes - 1.5) * 0.577 + 1.5, uzak)
		# arkada seyrek is
		st["is"] += dt
		if st["is"] > 0.12 and u < 1.0 and uzak < 60.0:
			st["is"] = 0.0
			_is(v, o + d * (mes - 3.0) + side * randf_range(-yari, yari) * 0.7, mes)
		if kir > 0.0 and not st["kir"]:
			st["kir"] = true
			_kirilma(v, o, d, side, mes, yari, uzak)
		if son > 0.7:
			Y.sus(ses, 0.3))
	# yelpaze yanığı: kökü kullanıcının ayağında, hızla kararır (eski iz: 44 x 27, 9 sn)
	pj.after(0.5, func():
		Y.iz((v["t"] as Dictionary).get("yanik"), o + d * 13.0, 30.0, 27.0, 9.0, d))


static func _art(v: Dictionary, q: Vector3, d: Vector3, side: Vector3, yari: float, uzak: float) -> void:
	if uzak > 80.0:
		return
	var wl := Y.su(q, yari)
	if not is_nan(wl):
		WaterWaves.react(Vector3(q.x, wl, q.z), 3.0, "fire")
		return
	var a := O.mi(v, "art", _boya("art"), {"dalga": 0.04, "salinim": 0.1, "akis": 2.0})
	O.sahne().add_child(a)
	a.global_position = Vector3(q.x, Y.zemin(q) - 0.1, q.z)
	a.global_basis = Basis(side, Vector3.UP, -d)
	a.scale = Vector3(yari / 10.0, 1.0, 1.0)
	O.surec(a, 1.1, func(x: float):
		a.scale.y = 1.0 - 0.6 * clampf(x / 1.1, 0.0, 1.0)
		a.set_instance_shader_parameter("isi", 1.0 - clampf(x / 0.45, 0.0, 1.0))      # hızla kararır
		a.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.75, 0.0, 1.0)))
	O.YI.ekle(Vector3(q.x, Y.zemin(q), q.z), yari, O.YI.RUZGAR, 0.6, d, 1.0)


static func _is(v: Dictionary, p: Vector3, mes: float) -> void:
	var s := O.mi(v, "is%d" % randi_range(0, 1), _boya("is"), {"dalga": 0.05, "salinim": 0.0, "akis": 0.8})
	O.sahne().add_child(s)
	var p0 := Vector3(p.x, Y.zemin(p) + randf_range(3.0, 5.0), p.z)
	s.global_position = p0
	s.rotation = Vector3(0, randf() * TAU, 0)
	var b := randf_range(0.8, 1.3) * (0.6 + mes / 40.0)
	O.surec(s, 1.4, func(x: float):
		var u := x / 1.4
		s.scale = Vector3.ONE * b * (0.4 + 0.8 * sqrt(u))
		s.global_position = p0 + Vector3.UP * u * 2.0
		s.set_instance_shader_parameter("sonum", u * u))


## Kırılma: temas hattında ileri kıvılcım dilleri + köz yağmuru + kırılma sesi
static func _kirilma(v: Dictionary, o: Vector3, d: Vector3, side: Vector3, mes: float, yari: float, uzak: float) -> void:
	var at := o + d * mes
	at.y = Y.zemin(at)
	Sfx.play("boom", at, 0.6, 0.9)
	Sfx.play("fire", at, 0.8, 0.7)
	if uzak > 70.0:
		return
	var F := _boya("dalga")
	for i in (10 if uzak < 30.0 else 5):
		var k := O.mi(v, "kivilcim", F, {"salinim": 0.06, "ton_kay": 0.25})
		O.sahne().add_child(k)
		var p0 := at + side * randf_range(-yari, yari) * 0.85 + Vector3.UP * randf_range(2.0, 4.0)
		var yon := (d + side * randf_range(-0.35, 0.35) + Vector3.UP * randf_range(-0.1, 0.25)).normalized()
		k.global_position = p0
		k.global_basis = Basis.looking_at(yon, Vector3.UP)   # mesh önü (Godot -Z) → yon
		var hz := randf_range(9.0, 16.0)
		var sc := randf_range(1.0, 1.8)
		O.surec(k, 0.5, func(x: float):
			k.global_position = p0 + yon * hz * x + Vector3.DOWN * 4.0 * x * x
			k.scale = Vector3(sc, sc, sc * (1.0 + x * 2.0))
			k.set_instance_shader_parameter("isi", 1.0 - x * 1.6)
			k.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.3, 0.0, 1.0)))
	var kr := Y.zerre_at(at + Vector3.UP * 2.5, 50 if uzak < 30.0 else 20, 1.0, d + Vector3.UP * 0.4, 35.0, 8.0, 20.0, ["FFF7CE", "FFB21C", "B91E0B"], -9.0)
	(kr.process_material as ParticleProcessMaterial).emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	(kr.process_material as ParticleProcessMaterial).emission_box_extents = Vector3(1.5, 1.5, 1.5) + side.abs() * yari * 0.8
