extends RefCounted
## Raiton: Kuro Ikazuchi Uchi v2 (Raiton rehberi kart 071, palet B): avuçta ince soğuk kenarlı siyah kütle sıkışır → kalın kara kol hedefe
## uzanır, yanından beyaz iğneler sıçrar → temasta yerel kara çentik → felç boyunca hedefin eklemlerinde düşük yoğunluklu kara bağlar (tek kez,
## tekrar tekrar büyük darbe yok). Görsel: plan/blender/raiton/v2/kaminarimon_kuro_ikazuchi.py → data/fx_kaminarimon_kuro_ikazuchi.bin
## Oynanış eskisiyle birebir (raiton_g9.kuro_ikazuchi): meşguliyet 0.8, menzil 28, 0.3 sn sonra el → hedef göğsü; uçta 2.2 m küre
## (hasar 2.0, geri itme 8, felç 2.2), yol boyunca 5 m geniş / 3 m yüksek alan (hasar 0.6, geri itme 4, felç 1.0), sarsıntı 0.5.

const ID := "kaminarimon_kuro_ikazuchi"
const R := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const KARA := ["090B16", "202344", "B9E6FF"]
const IGNE := ["202344", "B9E6FF", "F2FBFF"]
const SOGUK := Color(0.72, 0.88, 1.0)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := R.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 28.0)
	_topla(pj, c, v)
	var ref := {"c": weakref(c), "t": weakref(tt) if tt != null else null}   # sonra çalışan işlev silinmiş düğüm yakalamasın
	pj.after(0.3, func():
		var cx = ref["c"].get_ref()
		if cx == null or not pj.live(cx):
			return
		var from: Vector3 = pj.hand_pos(cx, true)
		var tx = ref["t"].get_ref() if ref["t"] != null else null
		var tv = tx if tx != null and is_instance_valid(tx) else null
		var end: Vector3 = (tv.global_position + Vector3.UP) if tv else from + pj.aim_at(cx, tv, from) * 28.0
		_kol(v, from, end)
		var vurulan: Array = pj.hit(cx, end, 2.2, pj.inf(cx, ID, 2.0, {"knock": 8.0, "kind": "heavy", "element": "raiton", "stun": 2.2}))
		Combat.hit_zone(cx, cx.global_position, pj.aim_at(cx, tv, from), from.distance_to(end), 5.0, 3.0, pj.inf(cx, ID, 0.6, {"knock": 4.0, "kind": "heavy", "element": "raiton", "stun": 1.0}))
		pj.shake(0.5)
		_temas(v, from, end)
		for e in vurulan:
			if is_instance_valid(e) and e is Node3D:
				_bag(v, e, 2.2))
	Sfx.play("thunder", c.global_position, 0.8)


## Hazırlık (0.3 sn): avuçta kara düğüm sıkışır (ölçek 1.4 → 0.8), kenar soğuk; ince kıvılcım yok, kütle okunur
static func _topla(pj, c: Node3D, v: Dictionary) -> void:
	var ba = pj.bone_attach(c, "RightHand")
	if ba == null:
		return
	var m := R.mi(v, "topla", R.simsek(KARA, 1.3), {"titre": 0.012, "sik": 22.0})
	ba.add_child(m)
	m.position = Vector3(0, 0.08, 0)
	Sfx.play("charge", c.global_position, 0.7, 0.35)
	R.surec(m, 0.34, func(x: float):
		var u := clampf(x / 0.3, 0.0, 1.0)
		m.scale = Vector3.ONE * lerpf(1.4, 0.8, u * u)
		m.rotate_y(0.12)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.04, 0.0, 1.0)))
	pj.free_after(0.4, ba)


## Kalın kara kol: kökten uca 0.06 sn'de açılır, 0.14 sn'ye dek tutulur, sonra önce ince lifler, en son omurga söner.
## İğneler kolla aynı anda doğar, daha erken söner. Kol dünya konumunda kalır (yapan kaçsa da iz yerinde söner).
static func _kol(v: Dictionary, a: Vector3, b: Vector3) -> void:
	var L := a.distance_to(b)
	if L < 0.3:
		return
	var uzak := R.kamera_uzak(a.lerp(b, 0.5))
	var kok := Node3D.new()
	R.sahne().add_child(kok)
	kok.global_position = a
	kok.look_at(b, Vector3.UP if absf((b - a).normalized().y) < 0.97 else Vector3.RIGHT)
	kok.scale = Vector3(1.0, 1.0, L / 10.0)
	var kol := R.mi(v, "kol", R.simsek(KARA, 1.4), {"yuru": 0.0, "titre": 0.05, "sik": 16.0})
	kok.add_child(kol)
	var ig: MeshInstance3D = null
	if uzak < 45.0:
		ig = R.mi(v, "igne", R.simsek(IGNE, 1.8), {"yuru": 0.0, "titre": 0.02, "sik": 30.0})
		kok.add_child(ig)
	var l := R.isik(kok, 3.0, 7.0, SOGUK)
	if l:
		l.position = Vector3(0, 0, -minf(L * 0.5, 4.0))
	Sfx.play("thunder", a, 1.4, 0.7)
	R.surec(kok, 0.46, func(x: float):
		var yu := clampf(x / 0.06, 0.0, 1.0) * 1.05
		var so := clampf((x - 0.14) / 0.3, 0.0, 1.0)
		kol.set_instance_shader_parameter("yuru", yu)
		kol.set_instance_shader_parameter("sonum", so)
		if ig:
			ig.set_instance_shader_parameter("yuru", yu)
			ig.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.16, 0.0, 1.0))
		if l:
			l.light_energy = 3.0 * (1.0 - so))


## Temas +0-0.18 sn: yerel kara çentik (geri ve yanlara kısa çatallar), soğuk beyaz kıvılcım yalnız temas çevresinde; yerde kara iz
static func _temas(v: Dictionary, a: Vector3, b: Vector3) -> void:
	var d := (b - a).normalized()
	var kok := Node3D.new()
	R.sahne().add_child(kok)
	kok.global_position = b
	kok.look_at(b + d, Vector3.UP if absf(d.y) < 0.97 else Vector3.RIGHT)
	var m := R.mi(v, "carp", R.simsek(KARA, 1.6), {"yuru": 0.0, "titre": 0.03, "sik": 24.0})
	kok.add_child(m)
	R.surec(kok, 0.4, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 1.05)
		m.scale = Vector3.ONE * (0.7 + 0.5 * clampf(x / 0.08, 0.0, 1.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.28, 0.0, 1.0)))
	if R.kamera_uzak(b) < 40.0:
		var k := R.kivilcim(10, 0.25, -d + Vector3.UP * 0.3, 70.0, 3.0, 8.0, ["F2FBFF", "B9E6FF"])
		R.sahne().add_child(k)
		k.global_position = b
		k.get_tree().create_timer(0.6).timeout.connect(k.queue_free)
	Sfx.play("thunder", b, 0.65, 0.8)
	var yer := Game.terrain_height(b.x, b.z)
	if b.y - yer < 2.5:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v.get("t", {}) as Dictionary).get("yanik")
		dc.size = Vector3(3.6, 2.0, 3.6) * maxf(1.0, sqrt(VFX.yog))
		dc.cull_mask = 0xFFFFF
		R.sahne().add_child(dc)
		dc.global_position = Vector3(b.x, yer + 0.4, b.z)
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(7.0)
		tw.tween_property(dc, "modulate:a", 0.0, 2.0)
		tw.tween_callback(dc.queue_free)
		R.YI.ekle(Vector3(b.x, yer, b.z), 1.6, R.YI.YANIK, 8.0)


## Felç boyunca: diz, kalça ve göğüs hizasında gevşek kara halkalar; yavaş döner, seyrek titrer, son 0.4 sn'de söner (tek kez)
static func _bag(v: Dictionary, e: Node3D, sure: float) -> void:
	var boy := float(e.get("height")) if e.get("height") != null else 1.75
	var yr := float(e.get("radius")) if e.get("radius") != null else 0.4
	var kok := Node3D.new()
	e.add_child(kok)
	var halkalar: Array = []
	for k in 3:
		var m := R.mi(v, "bag", R.simsek(KARA, 1.0), {"titre": 0.015, "sik": 6.0})
		kok.add_child(m)
		m.position = Vector3(0, boy * [0.28, 0.52, 0.74][k], 0)
		m.scale = Vector3.ONE * yr * [0.85, 0.95, 1.0][k]
		m.rotation = Vector3(randf_range(-0.25, 0.25), randf() * TAU, randf_range(-0.25, 0.25))
		halkalar.append(m)
	var hz := [0.9, -1.2, 0.7]
	R.surec(kok, sure, func(x: float):
		for k in 3:
			var m: MeshInstance3D = halkalar[k]
			m.rotate_y(float(hz[k]) / 60.0)
			m.set_instance_shader_parameter("sonum", clampf((x - (sure - 0.4)) / 0.4, 0.0, 1.0)))
