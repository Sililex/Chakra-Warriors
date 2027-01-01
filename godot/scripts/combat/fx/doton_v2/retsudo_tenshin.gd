extends RefCounted
## Retsudo Tenshin v2 (Doton rehberi kart 065): yerden göğe fışkıran ÇAMUR iğneleri.
## Oynanış eskisiyle birebir (path_jutsu p_retsudo_tenshin): meşguliyet 0.8, hedef 22 m (yoksa önde 9 m), 14 iğne ±3 m karede,
## iğne k 0.25 + k*0.03 sn'de 0.1 sn'de 3.2 m'ye çıkar, 1.2 sn durur, 0.3 sn'de iner; 0.3 sn'de 3.4 m içindeki her düşmana
## hasar 1.4 (savurma 2, kaldırma 8, ağır, kanama 3). Çarpışma gövdesi yok (eskisinde de yoktu).
## Görsel: plan/blender/doton/v2/retsudo_tenshin.py → data/fx_retsudo_tenshin.bin. Hazırlıkta koyu damla yuvaları, kalın ıslak kökten
## çok ince uca uzayan iğneler, alanın arkasından kalkan ana kütle; çözülmede uçlar havada boncuklara ayrılıp aşağı yağar, yerde leke kalır.

const ID := "retsudo_tenshin"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 22.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	var uzak := O.kamera_uzak(at)
	O.YI.ekle(at, 3.6, O.YI.RUZGAR, 0.8, Vector3.ZERO, 0.7)   # çimen dışa yatar
	var ileri: Vector3 = at - c.global_position
	ileri.y = 0.0
	ileri = ileri.normalized() if ileri.length() > 0.1 else c.face_dir()
	if not v.is_empty():
		var cm := O.camur("M", 1.0)
		for k in 14:
			var q: Vector3 = at + Vector3(randf_range(-3, 3), 0, randf_range(-3, 3))
			q = pj.gp(q)
			_igne(v, cm, q, k, uzak)
		if uzak < 70.0:
			_kutle(v, cm, at, ileri)
	var tut := {"c": c}   # gecikmeli lambda düğüm yakalamaz
	pj.after(0.3, func():
		var ca = tut["c"]
		if not is_instance_valid(ca):
			return
		for e in pj.enemies_near(ca, at, 3.4):
			if pj.live(e):
				pj.hit(ca, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(ca, "retsudo_tenshin", 1.4, {"knock": 2.0, "launch": 8.0, "kind": "heavy", "element": "doton", "bleed": 3.0})))
	Sfx.play("earth", at, 1.2)
	pj.after(0.25, func(): Sfx.play("water", at, 1.5, 0.5))   # keskin çoklu ıslak püskürme
	pj.after(0.34, func(): Sfx.play("water", at, 1.8, 0.4))


## Bir iğne: yuva (0..0.25 sn belirir) → fışkırma 0.1 sn (geri tepmeli) → 1.2 sn ağır kıpırtı → 0.3 sn uç sarkar, boncuklara ayrılır
static func _igne(v: Dictionary, cm: Material, q: Vector3, k: int, uzak: float) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = q
	kok.rotation.y = randf() * TAU
	var yuva := O.mi(v, "yuva", cm, {"dalga": 0.015, "akis": 0.8}, false)
	yuva.scale = Vector3.ONE * 0.01
	kok.add_child(yuva)
	var eg := Node3D.new()
	eg.rotation = Vector3(randf_range(-0.3, 0.3), 0, randf_range(-0.3, 0.3))   # eskisi gibi eğik
	kok.add_child(eg)
	var ig := O.mi(v, "igne%d" % (k % 4), cm, {"dalga": 0.03, "akis": 2.2, "sark": 0.0})
	ig.scale = Vector3(1, 0.02, 1)
	ig.visible = false
	eg.add_child(ig)
	var yk: MeshInstance3D = null
	if uzak < 45.0:
		yk = O.mi(v, "kok", cm, {"dalga": 0.03, "akis": 1.5}, false)
		yk.scale = Vector3.ONE * 0.01
		kok.add_child(yk)
	var t0 := 0.25 + k * 0.03
	var boncuk_atildi := [false]
	O.surec(kok, t0 + 0.1 + 1.2 + 0.3 + 0.35, func(x: float):
		# yuva: hazırlığın başında koyu damla izi olarak belirir, iğne çıkınca altında kalır
		var yu := clampf(x / 0.15, 0.0, 1.0)
		yuva.scale = Vector3.ONE * maxf(0.01, yu * (2.0 - yu))
		if x < t0:
			return
		var u := x - t0
		ig.visible = true
		var boy := 1.0
		if u < 0.1:
			var w := u / 0.1
			# TRANS_BACK benzeri: hızla aşıp geri oturur
			boy = 1.0 + 2.70158 * pow(w - 1.0, 3) + 1.70158 * pow(w - 1.0, 2)
		elif u > 1.3:
			boy = 1.0 - clampf((u - 1.3) / 0.3, 0.0, 1.0) * 0.55
		ig.scale = Vector3(1.0 + 0.25 * maxf(0.0, 1.0 - u / 0.15), maxf(0.02, boy), 1.0 + 0.25 * maxf(0.0, 1.0 - u / 0.15))
		if yk:
			var ku := clampf(u / 0.12, 0.0, 1.0)
			yk.scale = Vector3.ONE * maxf(0.01, ku)
		if u > 1.3:
			# çözülme: uç ağırlaşıp sarkar, A sırasıyla (uç önce) kesik kenarla kopar
			var d := clampf((u - 1.3) / 0.35, 0.0, 1.0)
			ig.set_instance_shader_parameter("sark", 0.35 * d)
			ig.set_instance_shader_parameter("sonum", d)
			if yk:
				yk.set_instance_shader_parameter("sonum", clampf((u - 1.45) / 0.3, 0.0, 1.0))
			yuva.set_instance_shader_parameter("sonum", clampf((u - 1.4) / 0.35, 0.0, 1.0))
			if not boncuk_atildi[0] and uzak < 55.0:
				boncuk_atildi[0] = true
				_boncuklar(v, cm, ig.global_transform, q, uzak))


## Uçtan kopan 2-4 ağır boncuk: kendi ağırlığıyla düşer, zemine değince yassı leke olur ve kurur
static func _boncuklar(v: Dictionary, cm: Material, tf: Transform3D, q: Vector3, uzak: float) -> void:
	var n := 3 if uzak < 25.0 else 1
	for i in n:
		var h := randf_range(1.6, 2.9)
		var p0: Vector3 = tf * Vector3(0, h, 0)
		var b := O.mi(v, "boncuk%d" % (i % 2), cm, {"dalga": 0.01, "akis": 3.0}, false)
		O.sahne().add_child(b)
		b.global_position = p0
		var s := randf_range(0.8, 1.3)
		b.scale = Vector3.ONE * s
		var hiz := Vector3(randf_range(-0.8, 0.8), randf_range(0.3, 1.5), randf_range(-0.8, 0.8))
		var yer := q.y
		var durum := [p0, hiz, false, 0.0]
		O.surec(b, 1.6, func(x: float):
			var dt: float = x - durum[3]
			durum[3] = x
			if durum[2]:
				return
			durum[1] += Vector3(0, -16.0, 0) * dt
			durum[0] += durum[1] * dt
			var p: Vector3 = durum[0]
			b.global_position = p
			var vv: Vector3 = durum[1]
			b.scale = Vector3(s * 0.85, s * (1.0 + clampf(-vv.y * 0.04, 0.0, 0.5)), s * 0.85)   # düşerken uzar
			if p.y <= yer + 0.03:
				durum[2] = true
				b.visible = false
				_leke(v, cm, Vector3(p.x, yer + 0.01, p.z), s))


static func _leke(v: Dictionary, cm: Material, p: Vector3, s: float) -> void:
	var l := O.mi(v, "leke", cm, {"dalga": 0.0}, false)
	O.sahne().add_child(l)
	l.global_position = p
	l.rotation.y = randf() * TAU
	O.surec(l, 2.6, func(x: float):
		var u := clampf(x / 0.08, 0.0, 1.0)
		l.scale = Vector3(s * (0.4 + 0.8 * u), s * (1.0 - 0.6 * u + 0.1), s * (0.4 + 0.8 * u))
		l.set_instance_shader_parameter("sonum", clampf((x - 1.6) / 1.0, 0.0, 1.0)))


## Ana kütle: alanın arkasından (atana göre uzak kenar) ağır bir çamur sırtı kalkar, iğnelerle birlikte çöker
static func _kutle(v: Dictionary, cm: Material, at: Vector3, ileri: Vector3) -> void:
	var k := O.mi(v, "kutle", cm, {"dalga": 0.06, "akis": 1.1})
	O.sahne().add_child(k)
	var p := at + ileri * 3.4
	var yer := Game.jutsu_floor_at(p)
	k.global_position = Vector3(p.x, minf(yer.y, at.y), p.z)
	k.global_basis = Basis(Vector3.UP, atan2(ileri.x, ileri.z) + PI)
	k.scale = Vector3(1, 0.02, 1)
	O.surec(k, 2.3, func(x: float):
		var y := 0.02
		if x > 0.15 and x < 0.5:
			var w := (x - 0.15) / 0.35
			y = w * w * (3.0 - 2.0 * w)
		elif x >= 0.5:
			y = 1.0 - 0.6 * clampf((x - 1.6) / 0.6, 0.0, 1.0)
		k.scale = Vector3(1.0, maxf(0.02, y), 1.0 + 0.15 * y)
		k.set_instance_shader_parameter("sark", 0.25 * clampf((x - 1.5) / 0.5, 0.0, 1.0))
		k.set_instance_shader_parameter("sonum", clampf((x - 1.6) / 0.65, 0.0, 1.0)))
