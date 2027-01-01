extends RefCounted
## 034 Raiton: Kage Bunshin no Jutsu v2 (Raiton rehberi kart 034, palet E): dokunulduğunda boşalan gölge klon.
## Oynanış eskisiyle birebir (raiton_g12.kage_bunshin): meşguliyet 0.4; klon yapanın 2.5 m yanında (ortak yem klonu, 10 sn yedek
## süre, duman yok); klon dağılınca bulunduğu yerde 4 m vuruş, hasar 1.2 (geri itme 6, ağır) ve vurulanlara 2.0 sn sersemletme.
## Klonun kendisi ve dağılma kuralı ortak klon sisteminde (değişmedi).
## Görsel: plan/blender/raiton/v2/raiton_kage_bunshin_no_jutsu.py → data/fx_raiton_kage_bunshin_no_jutsu.bin. Klon tek yıldırımla
## iner; dururken yük gövdede saklı, yalnız eklemlerde ara sıra çok ince ışık; dağılınca dikine boşalma + yere yatan kollar +
## Lichtenberg yanığı ve temas noktasından vurulan her saldırgana tek kısa köprü.

const ID := "raiton_kage_bunshin_no_jutsu"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const A := preload("res://scripts/combat/fx/raiton_v2/r3140_arac.gd")
const EKLEM := ["LeftLowerArm", "RightLowerArm", "LeftLowerLeg", "RightLowerLeg", "LeftUpperArm", "RightUpperArm"]


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.4)
	var at: Vector3 = pj.gp(c.global_position + c.face_dir().cross(Vector3.UP) * 2.5)
	if not v.is_empty():
		_inis(v, at)
	A.isik(at + Vector3.UP, 5.0, 8.0, 0.3)
	var tut := {"c": c}
	var d = pj.decoy(c, at, 10.0, func(pos):
		_bosal(pj, v, tut, pos))
	if d:
		d.set_meta("no_smoke", true)   # dağılınca duman değil, kendi boşalması
		if not v.is_empty():
			_eklem(v, {"d": d})
	Sfx.play("chidori", at, 1.2)


static func _inis(v: Dictionary, at: Vector3) -> void:
	var m := A.kanal(v, "inis", "E", {"yuru": 0.0, "titre": 0.06, "sik": 18.0})
	O.sahne().add_child(m)
	m.global_position = at
	m.rotation.y = randf() * TAU
	O.surec(m, 0.4, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 1.2)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.3, 0.0, 1.0)))
	A.kivilcim(at + Vector3.UP * 0.1, 10, Vector3.UP, 70.0, 2.0, 6.0)


## Eklemlerde ara sıra çok ince ışık (klon yaşadıkça; klon yoksa temizlenir)
static func _eklem(v: Dictionary, tut: Dictionary) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var parca: Array = []
	for b in EKLEM:
		var m := A.kanal(v, "eklem", "E", {"titre": 0.01, "sik": 30.0, "sonum": 1.0})
		kok.add_child(m)
		parca.append([m, b, randf() * 3.0])
	O.surec(kok, 30.0, func(x: float):
		var d := A.gecerli(tut, "d")
		if d == null or bool(d.get("dead")):
			kok.queue_free()
			return
		for e in parca:
			var m: MeshInstance3D = e[0]
			var p = A.kemik(d, e[1])
			if p == null:
				m.visible = false
				continue
			m.visible = true
			m.global_position = p
			var faz := fmod(x + float(e[2]), 2.4)   # 2.4 sn'de bir, 0.12 sn görünür
			m.set_instance_shader_parameter("sonum", 0.0 if faz < 0.12 else 1.0))


## Klon dağıldı: dikine boşalma + yer kolları + yanık; vurulan her hedefe temas noktasından kısa köprü
static func _bosal(pj, v: Dictionary, tut: Dictionary, pos: Vector3) -> void:
	var g: Vector3 = pj.gp(pos)
	if not v.is_empty():
		var m := A.kanal(v, "bosal", "E", {"yuru": 0.0, "titre": 0.05, "sik": 22.0})
		O.sahne().add_child(m)
		m.global_position = g
		m.rotation.y = randf() * TAU
		m.scale = Vector3.ONE * clampf(float(VFX.yog), 1.0, 2.0)
		O.surec(m, 0.6, func(x: float):
			m.set_instance_shader_parameter("yuru", clampf(x / 0.08, 0.0, 1.0) * 1.2)
			m.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.45, 0.0, 1.0)))
		A.yanik(v, "yanik", g, 6.0 * VFX.yog, 9.0)
	O.YI.ekle(g, 2.5 * VFX.yog, O.YI.YANIK, 9.0)
	A.isik(pos + Vector3.UP, 9.0, 12.0, 0.35)
	Sfx.play("rai_eda_vurus", pos, 1.0, 0.9)
	var c := A.gecerli(tut, "c")
	if c == null:
		return
	var say := 0
	for e in pj.hit(c, pos + Vector3.UP, 4.0, pj.inf(c, ID, 1.2, {"knock": 6.0, "kind": "heavy", "element": "raiton"})):
		pj.st(e, "stun", 2.0)
		if not v.is_empty() and say < 4 and is_instance_valid(e) and e is Node3D:
			say += 1
			_kopru(v, pos + Vector3.UP * 1.1, (e as Node3D).global_position + Vector3.UP * 1.0)


static func _kopru(v: Dictionary, a: Vector3, b: Vector3) -> void:
	var m := A.kanal(v, "kopru", "E", {"yuru": 0.0, "titre": 0.04, "sik": 24.0})
	O.sahne().add_child(m)
	A.ara_koy(m, a, b, 1.0)
	O.surec(m, 0.3, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.04, 0.0, 1.0) * 1.2)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.22, 0.0, 1.0)))
