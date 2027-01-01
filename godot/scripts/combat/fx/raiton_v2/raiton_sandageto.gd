extends RefCounted
## Raiton: Sandāgēto v2 (Raiton rehberi kart 053, palet G): gökyüzünü kaplayan geniş yıldırım yağışı.
## Oynanış eskisiyle birebir (raiton_g17.sandageto): meşguliyet 1.6, menzil 34; 0.35 + k*0.22 sn'de (k = 0..4) hedefin o anki yerinin
## ±2.5 m çevresinde beş iniş: 4 m küre hasar 1.0 (knock 8, launch 6, heavy, stun 0.5), her inişte sarsıntı 0.8. Hedef yoksa 14 m önü.
## Görsel: plan/blender/raiton/v2/raiton_sandageto.py → data/fx_raiton_sandageto.bin. Hazırlık: hedef bölgenin üstünde farklı
## yükseklikte üç bulut alt yüzü belirir; ellerden göğe ince bağ (1.5 sn). Her inişten hemen önce bulutta sönük ön uyarı ışığı;
## iniş: 26 m kanal yukarıdan aşağı koşar (koyu boşluklu seyrek çatallar), zeminde yere yatık kökler — her iniş kendi hızında söner.
## Son inişten sonra bulut delik delik seyrelir. Tam ekran flaş yok; ışık en çok bir iniş başına kısa.

const ID := "raiton_sandageto"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const H := preload("res://scripts/combat/fx/raiton_v2/_r51_yardim.gd")
const BULUT := ["8FA6C8", "3A4A6E", "1B2338"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.6)
	var tt = pj.tg(c, t, 34.0)
	for side in ["RightHand", "LeftHand"]:
		_el(pj, v, c, side, 1.5)
	var merkez: Vector3 = pj.gp(tt.global_position if tt and pj.live(tt) else c.global_position + c.face_dir() * 14.0)
	var bl := _bulut(v, merkez)
	var tut := {"tt": tt, "bl": bl}   # sonra çalışan işlevler düğümü doğrudan tutmaz (silinmiş yakalama hatası)
	for k in 5:
		pj.after(0.30 + k * 0.22, func():   # ön uyarı: bulutun içinde sönük kısa ışık (yalnız görsel)
			var b = tut["bl"]
			if b != null and is_instance_valid(b):
				var il := Node3D.new()
				b.add_child(il)
				il.position = Vector3(randf_range(-4, 4), 24.0, randf_range(-4, 4))
				var l := O.isik(il, 2.0, 16.0, Color(0.55, 0.7, 1.0))
				O.surec(il, 0.06, func(x: float):
					if l:
						l.light_energy = 2.0 * (1.0 - x / 0.06)))
		pj.after(0.35 + k * 0.22, func():
			if not pj.live(c):
				return
			var x = tut["tt"]
			var at: Vector3 = pj.gp((x.global_position if x != null and is_instance_valid(x) and pj.live(x) else c.global_position + c.face_dir() * 14.0) + Vector3(randf_range(-2.5, 2.5), 0, randf_range(-2.5, 2.5)))
			_inis(pj, v, at, merkez, k)
			for e in pj.hit(c, at + Vector3.UP, 4.0, pj.inf(c, ID, 1.0, {"knock": 8.0, "launch": 6.0, "kind": "heavy", "element": "raiton", "stun": 0.5})):
				if e is Node3D:
					_isabet(v, e)
			pj.shake(0.8))
	Sfx.play("thunder", c.global_position, 0.7)
	Sfx.play("wind", merkez + Vector3.UP * 20.0, 0.5, 0.5)   # derin sürekli hava


## Ellerden göğe dik ince bağ (kemik dönse de göğe dik kalır)
static func _el(pj, v: Dictionary, c: Node3D, kemik: String, sn: float) -> void:
	var ba = pj.bone_attach(c, kemik)
	if ba == null:
		return
	var m := O.mi(v, "sert_el", O.simsek("G", 1.6), {"titre": 0.05, "sik": 22.0, "yuru": 0.0})
	ba.add_child(m)
	m.top_level = true
	var ba_kutu := [ba]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(m, sn, func(x: float):
		var ba_can = VFX.canli(ba_kutu)
		if is_instance_valid(ba_can) and ba_can.is_inside_tree():
			m.global_transform = Transform3D(Basis.IDENTITY, ba_can.global_position)
		m.set_instance_shader_parameter("yuru", clampf(x / 0.25, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - sn + 0.15) / 0.15, 0.0, 1.0)))
	pj.free_after(sn + 0.1, ba)


## Bulut: 0.35 sn'de aşağı doğru kabarıp belirir, son inişten (1.23 sn) sonra 1.2 sn'de delik delik seyrelir
static func _bulut(v: Dictionary, merkez: Vector3) -> Node3D:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = merkez
	kok.rotation.y = randf() * TAU
	var m := O.mi(v, "bulut", O.govde(BULUT))
	kok.add_child(m)
	m.set_instance_shader_parameter("sonum", 1.0)
	O.surec(kok, 2.6, func(x: float):
		var gel := clampf(x / 0.35, 0.0, 1.0)
		m.scale = Vector3(0.7 + 0.3 * gel, 1.0, 0.7 + 0.3 * gel)
		m.position = Vector3(0, (1.0 - gel) * 3.0, 0)
		var son := clampf((x - 1.35) / 1.2, 0.0, 1.0)
		m.set_instance_shader_parameter("sonum", (1.0 - gel) * 1.05 if x < 0.35 else son * 1.05))
	return kok


## Tek iniş: kanal yukarıdan aşağı 0.05 sn'de koşar, 0.08 sn tutar, 0.2 sn'de söner; zemin kökleri ayrı sönümle (0.6 sn)
static func _inis(pj, v: Dictionary, at: Vector3, merkez: Vector3, k: int) -> void:
	var uzak := O.kamera_uzak(at)
	var kn := O.mi(v, "sert_kanal%d" % (k % 2), O.simsek("G", 1.9), {"titre": 0.18, "sik": 26.0, "yuru": 0.0})
	O.sahne().add_child(kn)
	var ust := merkez + Vector3.UP * 26.0
	kn.global_position = at
	kn.rotation.y = randf() * TAU
	# kanalın tepesi bulutun altına: yükseklik farkı kadar boy
	kn.scale = Vector3(1.0, maxf(0.4, (ust.y - at.y) / 26.0), 1.0)
	H.cak(kn, 0.05, 0.08, 0.22)
	var zm := O.mi(v, "sert_zemin", O.simsek("G", 1.7), {"titre": 0.04, "sik": 20.0, "yuru": 0.0})
	O.sahne().add_child(zm)
	zm.global_position = at
	zm.rotation.y = randf() * TAU
	zm.scale = Vector3.ONE * 1.3
	O.surec(zm, 0.05 + 0.75 + randf_range(0.0, 0.2), func(x: float):
		zm.set_instance_shader_parameter("yuru", clampf((x - 0.04) / 0.08, 0.0, 2.0))
		zm.set_instance_shader_parameter("guc", 1.0 - 0.5 * clampf((x - 0.15) / 0.3, 0.0, 1.0))
		zm.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.6, 0.0, 1.0)))
	H.iz(v, "yanik", at, Vector2(6.0, 6.0), 9.0)
	O.YI.ekle(at, 3.0, O.YI.YANIK, 9.0)
	if uzak < 50.0:
		var kv := O.kivilcim(12 if uzak < 20.0 else 5, 0.3, Vector3.UP, 70.0, 3.0, 8.0, ["D9F5FF", "559CED"])
		O.sahne().add_child(kv)
		kv.global_position = at + Vector3.UP * 0.1
		kv.get_tree().create_timer(0.6).timeout.connect(kv.queue_free)
	var il := Node3D.new()
	O.sahne().add_child(il)
	il.global_position = at + Vector3.UP * 2.0
	var l := O.isik(il, 8.0, 14.0, Color(0.6, 0.8, 1.0))
	O.surec(il, 0.2, func(x: float):
		if l:
			l.light_energy = 8.0 * (1.0 - x / 0.2))
	Sfx.play("rai_kaminari_yer", at, 0.75 + 0.05 * k, 0.6)   # dağınık baslar


static func _isabet(v: Dictionary, e: Node3D) -> void:
	if not is_instance_valid(e) or O.kamera_uzak(e.global_position) > 45.0:
		return
	var m := O.mi(v, "sert_zemin", O.simsek("G", 1.5), {"titre": 0.05, "sik": 24.0, "guc": 0.6})
	e.add_child(m)
	m.position = Vector3(0, 0.05, 0)
	m.scale = Vector3.ONE * 0.45
	O.surec(m, 0.5, func(x: float):
		m.rotation.y = x * 3.0
		m.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.25, 0.0, 1.0)))
