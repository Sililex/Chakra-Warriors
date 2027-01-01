extends RefCounted
## 032 Raiton: Raigen Raikōchū v2 (Raiton rehberi kart 032, palet F): sahte yıldırım arkasında çift görüntü (genjutsu).
## Oynanış eskisiyle birebir (raiton_g5.raigen_raikochu): menzil 16 sorgusu, meşguliyet 0.6; 12 m içindeki her düşman 2.5 sn sersem
## ve hedefini 2.5 sn kaybeder; gök gürültüsü sesi.
## Görsel: plan/blender/raiton/v2/raiton_raigen_raikochu.py → data/fx_raiton_raigen_raikochu.bin. Önce el önünde küçük ışık merceği,
## yanına soluk çift konturlu sahte yıldırım iner (tam ekran flaş / ekran filtresi yok); her yakalanan hedefe özel görüş katmanı:
## göz hizasında iki soluk yay demeti yarım adım kayık durur, yanılsama çözülünce birleşip söner.

const ID := "raiton_raigen_raikochu"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const A := preload("res://scripts/combat/fx/raiton_v2/r3140_arac.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var _tt = pj.tg(c, t, 16.0)
	pj.busy(c, 0.6)
	var o: Vector3 = c.global_position
	var g: Vector3 = pj.gp(o)
	if not v.is_empty():
		_mercek(pj, v, {"c": c})
		_sahte(v, g + c.face_dir().cross(Vector3.UP) * 1.6 - c.face_dir() * 0.5)
	O.YI.ekle(g, 2.2 * VFX.yog, O.YI.YANIK, 8.0)
	A.isik(o + Vector3.UP * 2.0, 6.0, 18.0, 0.45, Color(0.85, 0.9, 1.0))   # yerel ışık (eski 12 → yarı: tam ekran parlama yok)
	for e in pj.enemies_near(c, c.global_position, 12.0):
		pj.st(e, "stun", 2.5)
		if e.has_method("lose_target"):
			e.lose_target(2.5)
		if not v.is_empty():
			_goz(v, e)
	Sfx.play("thunder", c.global_position, 1.5)
	Sfx.play("genjutsu", c.global_position, 1.3, 0.5)


## El önünde açılan küçük mercek (0.15 sn açılır, 0.3 sn kalır)
static func _mercek(pj, v: Dictionary, tut: Dictionary) -> void:
	var m := A.kanal(v, "mercek", "F", {"yuru": 2.0, "titre": 0.004, "sik": 14.0, "guc": 0.8})
	O.sahne().add_child(m)
	O.surec(m, 0.45, func(x: float):
		var cx := A.gecerli(tut, "c")
		if cx == null:
			m.visible = false
			return
		var f: Vector3 = cx.face_dir()
		m.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP).scaled(Vector3.ONE * clampf(x / 0.15, 0.05, 1.0)), pj.live_hand(cx, true) + f * 0.2)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.15, 0.0, 1.0)))


## Gökten inen soluk sahte yıldırım (tepeden yere 0.06 sn, 0.4 sn'de söner)
static func _sahte(v: Dictionary, g: Vector3) -> void:
	var m := A.kanal(v, "sahte", "F", {"yuru": 0.0, "titre": 0.06, "sik": 16.0})
	O.sahne().add_child(m)
	m.global_position = g
	m.rotation.y = randf() * TAU
	O.surec(m, 0.5, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 1.2)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.38, 0.0, 1.0)))
	A.kivilcim(g + Vector3.UP * 0.1, 8, Vector3.UP, 70.0, 2.0, 5.0, ["DDEBFF", "8497BF"])


## Hedefe özel görüş katmanı: iki kayık kopya 2.5 sn'de birleşir ve söner (hedefle gider)
static func _goz(v: Dictionary, e: Node3D) -> void:
	var boy: float = float(e.get("height")) if e.get("height") != null else 1.8
	var kok := Node3D.new()
	e.add_child(kok)
	kok.position = Vector3(0, boy * 0.88, 0)
	kok.scale = Vector3.ONE * boy / 1.8
	var a := A.kanal(v, "goz", "F", {"titre": 0.01, "sik": 12.0, "guc": 0.7})
	var b := A.kanal(v, "goz", "F", {"titre": 0.01, "sik": 12.0, "guc": 0.5})
	kok.add_child(a)
	kok.add_child(b)
	b.rotation.y = 0.5
	O.surec(kok, 2.5, func(x: float):
		var k := 1.0 - clampf(x / 2.3, 0.0, 1.0)
		var kay := 0.22 * k * (0.8 + 0.2 * sin(x * 7.0))
		a.position = Vector3(kay, 0, 0)
		b.position = Vector3(-kay, 0.02 * sin(x * 5.0), 0)
		a.rotation.y = x * 0.6
		b.rotation.y = 0.5 + x * 0.6
		var son := clampf((x - 2.2) / 0.3, 0.0, 1.0)
		a.set_instance_shader_parameter("sonum", son)
		b.set_instance_shader_parameter("sonum", maxf(son, 0.25 * k)))
