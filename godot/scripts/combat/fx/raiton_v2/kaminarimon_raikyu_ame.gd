extends RefCounted
## Raiton: Raikyū no Ame v2 (Raiton rehberi kart 069, palet G): gökten inen ayrı yıldırım küreleri.
## Oynanış eskisiyle birebir (raiton_g4.kaminarimon_raikyu_ame): meşguliyet 0.9; nişan noktası (10-20 m) çevresinde 10 küre, k. küre
## 0.2 + k*0.1 sn'de ±5 m rastgele noktanın 14 m üstünde doğar, 0.35 sn'de zemin + 0.4'e iner; inişte (kullanıcı yaşıyorsa) 2.2 m'lik vuruş:
## hasar 0.6, savurma 4, sersemletme 0.3. Rastgele noktalar atışta seçilir (ön uyarı aynı yeri gösterir), zemin yüksekliği eskisi gibi doğuşta.
## Görsel: plan/blender/raiton/v2/kaminarimon_raikyu_ame.py → data/fx_kaminarimon_raikyu_ame.bin. Ön uyarı: alanın üstünde seyrek küçük düğümler;
## etkin: düşen kürenin alt yarısı basık, üstünde kısa tel kuyruk; iniş: küre tabandan ayrılıp çevresel dişler açar; art iz: kısa yanık.
## Küreler tek sütuna birleşmez (her biri kendi kökü).

const ID := "kaminarimon_raikyu_ame"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var at: Vector3 = pj.gp(Jutsu._aim_ground(c, t, 10.0, 20.0))
	var ofs: Array = []
	for k in 10:
		ofs.append(Vector3(randf_range(-5, 5), 0, randf_range(-5, 5)))
	if not v.is_empty():
		for k in 10:
			_dugum(v, at + ofs[k] + Vector3.UP * 14.0, 0.2 + k * 0.1)
	var cw: WeakRef = weakref(c)   # geç işlev serbest düğüm yakalamaz
	for k in 10:
		pj.after(0.2 + k * 0.1, func():
			var q: Vector3 = pj.gp(at + ofs[k])
			_kure(pj, v, cw, q))
	Sfx.play("thunder", at, 0.9)


## Ön uyarı düğümü: gökte sönük döner, kendi küresi doğunca söner
static func _dugum(v: Dictionary, p: Vector3, omur: float) -> Node3D:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var m := O.mi(v, "sert_dugum", O.simsek("G", 1.1), {"yuru": 0.0, "titre": 0.02, "sik": 10.0, "guc": 0.6})
	kok.add_child(m)
	O.surec(kok, omur + 0.05, func(x: float):
		kok.rotation.y = x * 4.0
		m.set_instance_shader_parameter("yuru", clampf(x / 0.15, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("sonum", clampf((x - omur + 0.05) / 0.1, 0.0, 1.0)))
	return kok


## Küre: 14 m'den 0.35 sn'de iner (eski zamanlama), inişte vuruş + çevresel dişler
static func _kure(pj, v: Dictionary, cw: WeakRef, q: Vector3) -> void:
	var top := Node3D.new()
	O.sahne().add_child(top)
	top.global_position = q + Vector3.UP * 14.0
	var tm: MeshInstance3D = null
	var km: MeshInstance3D = null
	if not v.is_empty():
		tm = O.mi(v, "sert_top", O.simsek("G", 1.7), {"yuru": 2.0, "titre": 0.03, "sik": 22.0})
		km = O.mi(v, "sert_kuyruk", O.simsek("G", 1.6), {"titre": 0.04, "sik": 26.0})
		top.add_child(tm)
		top.add_child(km)
	var l := O.isik(top, 2.5, 6.0, Color(0.55, 0.75, 1.0))
	var tw := top.create_tween()
	tw.tween_method(func(x: float):
		var u := x / 0.35
		top.global_position = (q + Vector3.UP * 14.0).lerp(q + Vector3.UP * 0.4, u * u)
		if tm:
			tm.rotation.y = x * 11.0
			km.scale = Vector3(1, 0.6 + 1.2 * u, 1), 0.0, 0.35, 0.35)
	tw.tween_callback(func():
		if not v.is_empty():
			_inis(v, q)
		O.YI.ekle(q, 1.5, O.YI.YANIK, 6.0)
		var cx = cw.get_ref()
		if pj.live(cx):
			pj.hit(cx, q + Vector3.UP, 2.2, pj.inf(cx, ID, 0.6, {"knock": 4.0, "kind": "heavy", "element": "raiton", "stun": 0.3}))
		Sfx.play("zap", q, randf_range(0.8, 1.6), 0.6)
		top.queue_free())


## İniş: küre tabandan ayrılır (yukarı süzülüp söner), çevresel dişler yerde açılır
static func _inis(v: Dictionary, q: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = q
	kok.rotation.y = randf() * TAU
	var dm := O.mi(v, "sert_dis", O.simsek("G", 1.8), {"yuru": 0.0, "titre": 0.04, "sik": 20.0})
	kok.add_child(dm)
	var tm := O.mi(v, "sert_top", O.simsek("G", 1.7), {"titre": 0.03, "sik": 22.0})
	kok.add_child(tm)
	var l := O.isik(kok, 4.0, 8.0, Color(0.55, 0.75, 1.0))
	if l:
		l.position = Vector3(0, 1.0, 0)
	var uzak := O.kamera_uzak(q)
	if uzak < 30.0:
		var k := O.kivilcim(8, 0.3, Vector3.UP, 70.0, 2.0, 5.0, ["D9F5FF", "559CED"])
		O.sahne().add_child(k)
		k.global_position = q + Vector3.UP * 0.2
		k.get_tree().create_timer(0.6).timeout.connect(k.queue_free)
	O.surec(kok, 0.45, func(x: float):
		dm.set_instance_shader_parameter("yuru", clampf(x / 0.07, 0.0, 1.0) * 1.05)
		dm.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.33, 0.0, 1.0))
		tm.position = Vector3(0, 0.4 + 1.2 * x, 0)
		tm.scale = Vector3.ONE * (1.0 - 0.6 * clampf(x / 0.2, 0.0, 1.0))
		tm.set_instance_shader_parameter("sonum", clampf(x / 0.2, 0.0, 1.0))
		if l:
			l.light_energy = 4.0 * (1.0 - clampf(x / 0.3, 0.0, 1.0)))
