extends RefCounted
## Katon: Ryūka no Jutsu v2 (Katon rehberi kart 52): ipe sarılarak hızla hedefe koşan ince ateş düğümü.
## Oynanış eskisiyle birebir (katon_g2.ryuka): meşguliyet 1.0; hedef 26 m; tel ağızdan hedefin göğsüne (hedef yoksa / ölürse ağızdan 20 m ileri)
## ikinci derece eğri (orta nokta 0.3 m aşağıda); her 0.03 sn'de ilerleme +0.075 (ilk adım hemen); uca varınca uçta 2.8 m yarıçapa
## hasar 1.8 (geri itme 10, ağır, yanma 3.0); toplam 1.0 sn; "fire" sesi.
## Görsel: plan/blender/katon/v2/katon_ryuka.py → data/fx_katon_ryuka.bin. Çelik tel gerçek eğriye bükülür (gölgelendiricide, her kare);
## düğüm telin EĞRİSİNİ izler (kestirme düz çizgi yok), ardında tele dolanan ince kor sarmalı ve kısa kül; alevin geçtiği tel kızarır;
## uçta düğüm çözülüp tel yönüne dik küçük yelpaze açar. Uzunluk gerçek temasla sınırlı; kısalırken doku sıkışmaz (sarmal kendi aralığına bükülür).

const ID := "katon_ryuka"
const BOYA := {
	"dugum": [Vector3(0.45, 0.035, 0.02), Vector3(2, 0.42, 0.02), Vector3(3.2, 1.6, 0.08), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.4, 3.5), "kontrast": 1.4, "yirt": 0.45, "kontur": 0.1}],
	"yelpaze": [Vector3(0.17, 0.008, 0.035), Vector3(1.2, 0.12, 0.018), Vector3(2.4, 0.75, 0.04), Vector3(4.6, 3.2, 0.7), {"sik": Vector2(0.9, 5), "kontrast": 1.8, "yirt": 0.6, "delik": 0.06, "kontur": 0.14}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/katon_v2/yardim_k51.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (zorlanan Gōkakyū hareketi yerine kendi 60 kare/sn klibi), 0.6 sn bırakış
const PANIM := {"base": "breath", "bl": "k_katon_ryuka", "pre": 0.7, "post": 0.6, "kendi": true}


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 26.0)
	var wtt = weakref(tt) if tt else null   # hedef silinince yakalanmış düğüm her adımda hata basıyordu
	var wc0 = weakref(c)
	var last_end = {"p": c.global_position}
	var end_of = func() -> Vector3:
		var t2 = wtt.get_ref() if wtt != null else null
		if t2 != null and pj.live(t2):
			return t2.global_position + Vector3.UP
		var c2 = wc0.get_ref()
		if c2 != null and is_instance_valid(c2):
			last_end["p"] = KA.agiz(pj, c2) + c2.face_dir() * 20.0 if pj.live(c2) else c2.global_position
		return last_end["p"]
	var st = {"u": 0.0, "done": false, "kuy": 0.0}
	var gor := {} if v.is_empty() else _kur(pj, c, v)
	# --- oynanış (katon_g2.ryuka'dan birebir)
	var tick = func(_i, _k):
		var c2 = wc0.get_ref()
		if not pj.live(c2):
			return
		var mo = KA.agiz(pj, c2)
		var end: Vector3 = end_of.call()
		var mid = mo.lerp(end, 0.5) - Vector3.UP * 0.3
		if not st["done"]:
			st["u"] = minf(1.0, float(st["u"]) + 0.075)
		else:
			st["kuy"] = minf(0.93, float(st["kuy"]) + 0.1)
		if not gor.is_empty():
			gor["p"] = [mo, mid, end]   # görselin anlık eğrisi (kare kare aradeğer)
		if st["done"] or st["u"] < 1.0:
			return
		st["done"] = true
		pj.hit(c2, end, 2.8, pj.inf(c2, ID, 1.8, {"knock": 10.0, "kind": "heavy", "element": "katon", "burn": 3.0}))
		if not gor.is_empty():
			_cicek(v, end, end - Y.bez(mo, mid, end, 0.9))
	var done = func():
		if not gor.is_empty():
			gor["bitti"] = true
	tick.call(0, 0.0)
	pj.every(1.0, 0.03, tick, done)
	Sfx.play("fire", c.global_position, 0.8)
	if not gor.is_empty():
		_yuru(c, v, gor, st)


## Tel, sarmal, düğüm, kül; görsel durum sözlüğü
static func _kur(pj, c: Node3D, v: Dictionary) -> Dictionary:
	var mo: Vector3 = KA.agiz(pj, c)
	var g := {"p": [mo, mo, mo], "bitti": false}
	g["tel"] = Y.egri_mi(v, "tel", Y.egri_mat("F", true), {"dalga": 0.0})
	g["sarmal"] = Y.egri_mi(v, "sarmal", Y.egri_mat("F"), {"dalga": 0.02, "akis": 6.0})
	var dg := Node3D.new()
	O.sahne().add_child(dg)
	dg.global_position = mo
	var dm := O.mi(v, "dugum", _boya("dugum"), {"dalga": 0.03, "salinim": 0.06, "akis": 6.0, "ton_kay": 0.1})
	dg.add_child(dm)
	g["dg"] = dg
	g["dm"] = dm
	if O.kamera_uzak(mo) < 35.0:
		var kl := Y.kor_renk(O.kor(18, 0.08, Vector3.UP, 70.0, 0.5, 2.0, false, false), ["FFB321", "796458", "382F34"])
		(kl.process_material as ParticleProcessMaterial).gravity = Vector3(0, -2.0, 0)
		O.sahne().add_child(kl)
		kl.global_position = mo
		g["kul"] = kl
	var l := O.isik(dg, 2.2, 6.0)
	if l:
		l.position = Vector3(0, 0.2, 0)
	Sfx.play("clink", mo, 1.9, 0.35)   # ince tel ötüşü
	Y.dongu_ses(dg, "fire", 0.5, 0.5, 1.9)   # hızlı fitil
	return g


## Her kare: eğrinin uçlarını oynanış adımları arasında yumuşat, düğümü eğri üstünde ilerlet (adım hızıyla aynı: 0.075 / 0.03 sn)
static func _yuru(c: Node3D, v: Dictionary, g: Dictionary, st: Dictionary) -> void:
	var dg = g["dg"]
	var dm = g["dm"]
	var gp := {"p": (g["p"] as Array).duplicate(), "u": 0.075, "kuy": 0.0, "son": -1.0, "x": 0.0}
	O.surec(dg, 1.25, func(x: float):
		var tl = g["tel"]   # tel / sarmal / kül 1.2 sn'de silinir: sözlükten okunur, doğrudan yakalanmaz
		var sr = g["sarmal"]
		var kl2 = g.get("kul")
		var hedef: Array = g["p"]
		for i in 3:
			gp["p"][i] = (gp["p"][i] as Vector3).lerp(hedef[i], 0.5)
		var p0: Vector3 = gp["p"][0]
		var p1: Vector3 = gp["p"][1]
		var p2: Vector3 = gp["p"][2]
		# oynanış ilerlemesi her 0.03 sn'de +0.075 (bitince kuyruk +0.1) → kare kare sürekli, oynanışın bir adım önünü geçmez
		var dt := maxf(0.0, x - float(gp["x"]))
		gp["x"] = x
		gp["u"] = minf(minf(1.0, 0.075 * (1.0 + x / 0.03)), float(st["u"]) + 0.075)
		if st["done"]:
			gp["kuy"] = move_toward(float(gp["kuy"]), minf(0.93, float(st["kuy"]) + 0.1), dt * 0.1 / 0.03)
		var u: float = gp["u"]
		var kuy: float = gp["kuy"]
		var bit: bool = g["bitti"]
		if bit and gp["son"] < 0.0:
			gp["son"] = x
		var son := clampf((x - float(gp["son"])) / 0.2, 0.0, 1.0) if gp["son"] >= 0.0 else 0.0
		if is_instance_valid(tl):
			Y.egri_ver(tl, p0, p1, p2)
			tl.set_instance_shader_parameter("kor_a", maxf(0.0, kuy - 0.08))
			tl.set_instance_shader_parameter("kor_b", u)
			tl.set_instance_shader_parameter("sonum", son)
		if is_instance_valid(sr):
			Y.egri_ver(sr, p0, p1, p2, kuy, u)
			sr.set_instance_shader_parameter("sonum", clampf(son + kuy * 0.4, 0.0, 1.0))
		var w := minf(u, 0.999)
		var pos := Y.bez(p0, p1, p2, w)
		var ilr := Y.bez(p0, p1, p2, minf(1.0, w + 0.02)) - pos
		dg.global_position = pos
		if ilr.length() > 0.001:
			dg.look_at(pos + ilr, Vector3.UP if absf(ilr.normalized().y) < 0.95 else Vector3.RIGHT)
		dm.scale = Vector3.ONE * (1.0 + 0.08 * sin(x * 31.0))
		dm.visible = not st["done"]
		if kl2 and is_instance_valid(kl2):
			kl2.global_position = pos
			if st["done"]:
				kl2.emitting = false
		if x >= 1.2:
			if is_instance_valid(tl):
				tl.queue_free()
			if is_instance_valid(sr):
				sr.queue_free()
			if kl2 and is_instance_valid(kl2):
				kl2.queue_free())


## Uçta düğüm çözülür: tel yönüne dik yelpaze + kor + kavruk leke (yerdeyse)
static func _cicek(v: Dictionary, end: Vector3, yon: Vector3) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = end
	if yon.length() > 0.01:
		n.look_at(end + yon, Vector3.UP if absf(yon.normalized().y) < 0.95 else Vector3.RIGHT)
	var m := O.mi(v, "yelpaze", _boya("yelpaze"), {"dalga": 0.04, "salinim": 0.08, "akis": 4.0, "ton_kay": 0.4})
	n.add_child(m)
	var l := O.isik(n, 5.0, 9.0)
	O.surec(n, 0.6, func(x: float):
		var g := 1.0 - pow(1.0 - clampf(x / 0.1, 0.0, 1.0), 3.0)
		var son := clampf((x - 0.18) / 0.42, 0.0, 1.0)
		m.scale = Vector3.ONE * 1.6 * (0.2 + 0.8 * g) * (1.0 + 0.2 * son)
		m.set_instance_shader_parameter("ton_kay", 0.4 * (1.0 - clampf(x / 0.15, 0.0, 1.0)))
		m.set_instance_shader_parameter("kivir", 0.3 * son)
		m.set_instance_shader_parameter("isi", 1.0 - 0.6 * son)
		m.set_instance_shader_parameter("sonum", son * son)
		if l:
			l.light_energy = 5.0 * (1.0 - clampf(x / 0.4, 0.0, 1.0)))
	if O.kamera_uzak(end) < 40.0:
		var k := O.kor(16, 0.2, Vector3.UP, 90.0, 3.0, 8.0, true, true)
		(k.process_material as ParticleProcessMaterial).gravity = Vector3(0, -7.0, 0)
		O.sahne().add_child(k)
		k.global_position = end
		k.get_tree().create_timer(1.0).timeout.connect(k.queue_free)
	var yer := Game.terrain_height(end.x, end.z)
	if end.y - yer < 3.0:
		Y.iz(v, "iz", Vector3(end.x, yer, end.z), 3.2, 6.0)
	Sfx.play("boom", end, 1.4, 0.45)
