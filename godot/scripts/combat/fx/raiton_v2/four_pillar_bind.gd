extends RefCounted
## Raiton: Shichū Shibari v2 (Raiton rehberi kart 057, palet G): dört katı sütun arasında çalışan elektrik perdesi.
## Oynanış eskisiyle birebir (raiton_g3.four_pillar_bind): menzil 20, meşguliyet 0.9, hedef yoksa çıkar; hedefin 3 m çevresinde
## 45°'den başlayan dört köşe (yer sorgusu); 4.0 sn bağ (bind), 4 sn boyunca her 0.5 sn hasar 0.2 (knock 0, light); sarsıntı 0.5.
## Sütunlar eskisi gibi yalnız görsel (çarpışma yok): 5.5 m aşağıdan 0.3 sn'de geri tepmeli yükselir, 4.0 sn durur, 0.5 sn'de çekilir.
## Görsel: plan/blender/raiton/v2/four_pillar_bind.py → data/fx_four_pillar_bind.bin. Taş bloklu pahlı sütun (sahne ışığı alır) +
## yüzlerinde inen damar; 0.3 sn'de tepeler bağlanır, bağlantılar aşağı yayılır (perde). Her hasar anında mevcut hatlar parlar ve
## içe kıvrılır (yeni kafes doğmaz). Hedef ölür / kurtulursa teller hemen söner; sonda teller söner, destekler çekilir.

const ID := "four_pillar_bind"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const H := preload("res://scripts/combat/fx/raiton_v2/_r51_yardim.gd")
const TAS := ["B8C0C8", "6D7580", "2E333C"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 0.9)
	if tt == null:
		return
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var at: Vector3 = pj.gp(tt.global_position)
	var pts := []
	var uzak := O.kamera_uzak(at)
	for k in 4:
		var a := k * TAU / 4.0 + PI * 0.25
		var q: Vector3 = pj.gp(at + Vector3(cos(a), 0, sin(a)) * 3.0)
		pts.append(q)
		_sutun(v, q, at, uzak, k)
	pj.st(tt, "bind", 4.0)
	var tw2: WeakRef = weakref(tt)
	var kilit := {"t": -10.0, "bitis": 4.3}
	pj.after(0.3, func():   # sütunlar oturunca aralarında perde gerilir, tepelerde çatırtı
		for k in 4:
			_perde(v, pts[k], pts[(k + 1) % 4], tw2, kilit)
			_tepe(v, pts[k], kilit))
	var cw: WeakRef = weakref(c)
	pj.every(4.0, 0.5, func(_i, _k):
		var tx = tw2.get_ref()
		var cx = cw.get_ref()
		if tx != null and cx != null and pj.live(tx):
			tx.take_hit(pj.inf(cx, ID, 0.2, {"knock": 0.0, "kind": "light", "element": "raiton"}))
			kilit["t"] = Time.get_ticks_msec() / 1000.0
			_isabet(v, tx)
			Sfx.play("lightning", tx.global_position, 1.3, 0.35), Callable())
	pj.shake(0.5)
	Sfx.play("thunder", at, 0.8)


## Sütun: 5.5 m aşağıdan 0.3 sn geri tepmeli yükseliş, 4.0 sn, 0.5 sn iniş; taş vuruşu + taş kırıntısı
static func _sutun(v: Dictionary, q: Vector3, merkez: Vector3, uzak: float, k: int) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var ic := merkez - q
	ic.y = 0.0
	kok.global_transform = Transform3D(Basis(Vector3.UP, atan2(ic.x, ic.z) + PI * 0.25), q - Vector3.UP * 5.5)
	var s := O.mi(v, "kaya_sutun", O.govde(TAS))
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	kok.add_child(s)
	var dm: MeshInstance3D = null
	if uzak < 50.0:
		dm = O.mi(v, "sert_damar", O.simsek("G", 1.6), {"titre": 0.03, "sik": 18.0, "yuru": 0.0})
		kok.add_child(dm)
	O.surec(kok, 4.8, func(x: float):
		var y := -5.5
		if x < 0.3:
			var u := x / 0.3
			var c1 := 1.70158
			var e := 1.0 + (c1 + 1.0) * pow(u - 1.0, 3.0) + c1 * pow(u - 1.0, 2.0)   # geri tepmeli (TRANS_BACK, çıkış)
			y = -5.5 * (1.0 - e)
		elif x < 4.3:
			y = 0.0
		else:
			var u2 := (x - 4.3) / 0.5
			y = -5.5 * u2 * u2
		kok.global_position = q + Vector3.UP * y
		if dm:
			dm.set_instance_shader_parameter("yuru", clampf((x - 0.25) / 0.3, 0.0, 2.0))
			dm.set_instance_shader_parameter("sonum", clampf((x - 4.0) / 0.3, 0.0, 1.0)))
	if uzak < 50.0:
		var kv := O.kivilcim(10 if uzak < 20.0 else 4, 0.45, Vector3.UP, 60.0, 2.0, 5.0, ["8A8F96", "4C5058"])
		(kv.process_material as ParticleProcessMaterial).gravity = Vector3(0, -9.0, 0)
		kv.lifetime = 0.7
		O.sahne().add_child(kv)
		kv.global_position = q + Vector3.UP * 0.1
		kv.get_tree().create_timer(1.0).timeout.connect(kv.queue_free)
	O.YI.ekle(q, 1.0, O.YI.YARIK, 4.8)
	Sfx.play("earth", q, 0.9 + 0.08 * k, 0.6)


## Perde: üstten aşağı 0.25 sn'de açılır; kilit anında parlar + içe kıvrılır; hedef ölünce ya da 4.0 sn sonunda 0.3 sn'de söner
static func _perde(v: Dictionary, a: Vector3, b: Vector3, tw: WeakRef, kilit: Dictionary) -> void:
	var d := Vector3(b.x - a.x, 0.0, b.z - a.z)
	if d.length() < 0.1:
		return
	var m := O.mi(v, "sert_perde", O.simsek("G", 1.8), {"titre": 0.06, "sik": 16.0, "yuru": 0.0, "guc": 0.7})
	O.sahne().add_child(m)
	m.global_transform = Transform3D(Basis.looking_at(d.normalized(), Vector3.UP), a)
	m.scale = Vector3(1, 1, d.length() / (3.0 * sqrt(2.0)))
	var dur := {"son": 4.0}
	O.surec(m, 4.35, func(x: float):
		var tx = tw.get_ref()
		if (tx == null or not is_instance_valid(tx) or not tx.has_method("is_dead") or tx.is_dead()) and x < float(dur["son"]):
			dur["son"] = x
		var kt: float = Time.get_ticks_msec() / 1000.0 - float(kilit["t"])
		var p := 1.0 - clampf(kt / 0.3, 0.0, 1.0)
		m.set_instance_shader_parameter("yuru", clampf(x / 0.25, 0.0, 2.0))
		m.set_instance_shader_parameter("guc", 0.65 + 0.35 * p)
		m.set_instance_shader_parameter("titre", 0.06 + 0.14 * p)
		m.set_instance_shader_parameter("sonum", clampf((x - float(dur["son"])) / 0.3, 0.0, 1.0)))


static func _tepe(v: Dictionary, q: Vector3, kilit: Dictionary) -> void:
	if O.kamera_uzak(q) > 50.0:
		return
	var m := O.mi(v, "sert_tepe", O.simsek("G", 2.0), {"titre": 0.04, "sik": 30.0, "yuru": 0.0})
	O.sahne().add_child(m)
	m.global_position = q
	O.surec(m, 4.3, func(x: float):
		var kt: float = Time.get_ticks_msec() / 1000.0 - float(kilit["t"])
		m.set_instance_shader_parameter("yuru", clampf(x / 0.1, 0.0, 2.0))
		m.scale = Vector3.ONE * (1.0 + 0.5 * (1.0 - clampf(kt / 0.25, 0.0, 1.0)))
		m.set_instance_shader_parameter("sonum", clampf((x - 4.0) / 0.3, 0.0, 1.0)))


## Hedefte içe kıvrılan kısa yaylar (0.45 sn)
static func _isabet(v: Dictionary, e: Node3D) -> void:
	if not is_instance_valid(e) or O.kamera_uzak(e.global_position) > 45.0:
		return
	var b = e.get("height")
	var m := O.mi(v, "sert_isabet", O.simsek("G", 1.7), {"titre": 0.03, "sik": 24.0})
	e.add_child(m)
	m.scale = Vector3.ONE * (float(b) if b != null else 1.75) / 1.75
	O.surec(m, 0.45, func(x: float):
		m.rotation.y = -x * 5.0
		m.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.2, 0.0, 1.0)))
