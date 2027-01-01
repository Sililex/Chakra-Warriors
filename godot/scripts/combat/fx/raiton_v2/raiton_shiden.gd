extends RefCounted
## 033 Raiton: Shiden v2 (Raiton rehberi kart 033, palet V): uzun menzilli mor şimşek akımı.
## Oynanış eskisiyle birebir (raiton_g11.raiton_shiden): meşguliyet 0.8, menzil 30, 0.3 sn sonra elden hedefe (yoksa 28 m ileri);
## yalnız hedef varsa uçta 1.6 m vuruş, hasar 1.8 (geri itme 8, ağır, sersemletme 0.8).
## Görsel: plan/blender/raiton/v2/raiton_shiden.py → data/fx_raiton_shiden.bin. Parmaklardan leylak damarlar avuç önünde birleşir;
## genişçe kırılan mor kanal 4 m'lik parçalardan döşenir (kısa mesafede parça sayısı azalır, damar sıkışmaz), ince pembe lifler
## kanal boyunca ileri süzülür; hedefte mor yan kollar yüzeyi tarar. Gecikmeli işler düğüm yakalamaz (tutucu sözlük).

const ID := "raiton_shiden"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const A := preload("res://scripts/combat/fx/raiton_v2/r3140_arac.gd")
const MOR := Color(0.7, 0.45, 1.0)
const LIF := ["7A2E8E", "FF9BE8", "FFE6FA"]   # ince pembe lifler (V paletinin uç tonu)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 30.0)
	var tut := {"c": c, "t": tt}
	if not v.is_empty():
		_topla(pj, v, tut, 0.6)
	pj.after(0.3, func():
		_akim(pj, v, tut))


## Parmaklardaki leylak damarlar avuç önündeki odağa yürür (el nereye giderse)
static func _topla(pj, v: Dictionary, tut: Dictionary, sn: float) -> void:
	var m := A.kanal(v, "topla", "V", {"yuru": 0.0, "titre": 0.01, "sik": 24.0, "guc": 0.5})
	O.sahne().add_child(m)
	O.surec(m, sn, func(x: float):
		var cx := A.gecerli(tut, "c")
		if cx == null:
			m.visible = false
			return
		var h: Vector3 = pj.live_hand(cx, true)
		var f: Vector3 = cx.face_dir()
		m.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP).scaled(Vector3.ONE * 1.6), h)
		m.set_instance_shader_parameter("yuru", clampf(x / 0.25, 0.0, 1.0) * 1.2)
		m.set_instance_shader_parameter("guc", 0.5 + 0.5 * clampf(x / 0.3, 0.0, 1.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.32) / (sn - 0.32), 0.0, 1.0)))


static func _akim(pj, v: Dictionary, tut: Dictionary) -> void:
	var c := A.gecerli(tut, "c")
	if c == null or not pj.live(c):
		return
	var tt := A.gecerli(tut, "t")
	var from: Vector3 = pj.hand_pos(c, true)
	var end: Vector3 = (tt.global_position + Vector3.UP if tt else from + c.face_dir() * 28.0)
	if not v.is_empty():
		_kanal(v, from, end)
		if A.yerde(end, 2.2):
			A.yanik(v, "yanik", pj.gp(end), 2.8 * VFX.yog, 8.0)
	A.isik(end, 7.0, 12.0, 0.35, MOR)
	if tt:
		for e in pj.hit(c, end, 1.6, pj.inf(c, ID, 1.8, {"knock": 8.0, "kind": "heavy", "element": "raiton", "stun": 0.8})):
			if is_instance_valid(e) and e is Node3D and not v.is_empty():
				_tara(v, e)
	Sfx.play("chidori", from, 1.0)


## Kanal: L / 4 m parça (en az 1), her parça uçtan uca eksende buluşur; kökten uca 0.08 sn'de açılır, 0.45 sn'de söner
static func _kanal(v: Dictionary, from: Vector3, end: Vector3) -> void:
	var L := from.distance_to(end)
	if L < 0.1:
		return
	var dir := (end - from) / L
	var n := clampi(ceili(L / 4.0), 1, 10)
	var seg := L / n
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = from
	var up := Vector3.UP if absf(dir.y) < 0.97 else Vector3.RIGHT
	var parcalar: Array = []
	var lifler: Array = []
	var uzak := O.kamera_uzak((from + end) * 0.5)
	for i in n:
		var b := Basis.looking_at(dir, up) * Basis(Vector3.BACK, randf() * TAU)
		var p := A.kanal(v, "parca%d" % (i % 4), "V", {"yuru": 0.0, "titre": 0.05, "sik": 16.0})
		kok.add_child(p)
		p.global_transform = Transform3D(b.scaled(Vector3(1, 1, seg / 4.0)), from + dir * seg * i)
		parcalar.append(p)
		if uzak < 40.0:
			var lf := O.mi(v, "lif", O.simsek(LIF, 1.3), {"titre": 0.03, "sik": 30.0, "yuru": 2.0})
			kok.add_child(lf)
			lf.global_transform = Transform3D(b.scaled(Vector3(1, 1, seg / 4.0)), from + dir * seg * i)
			lifler.append([lf, from + dir * seg * i, b, seg])
	O.surec(kok, 0.45, func(x: float):
		for i in parcalar.size():
			var p: MeshInstance3D = parcalar[i]
			var t0 := 0.08 * float(i) / float(n)
			p.set_instance_shader_parameter("yuru", clampf((x - t0) / 0.03, 0.0, 1.0) * 1.2)
			p.set_instance_shader_parameter("sonum", clampf((x - 0.18) / 0.27, 0.0, 1.0))
		for e in lifler:   # lifler kanal boyunca ileri süzülür (parça içinde kayar)
			var lf: MeshInstance3D = e[0]
			lf.global_position = (e[1] as Vector3) + dir * fmod(x * 14.0, 1.0) * float(e[3]) * 0.35
			lf.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.25, 0.0, 1.0)))


## Hedefte mor yan kollar yüzeyi tarar (gövdeyle gider, 0.5 sn)
static func _tara(v: Dictionary, e: Node3D) -> void:
	var m := A.kanal(v, "tarama", "V", {"yuru": 0.0, "titre": 0.04, "sik": 26.0})
	e.add_child(m)
	var boy: float = float(e.get("height")) if e.get("height") != null else 1.8
	m.position = Vector3(0, boy * 0.55, 0)
	m.scale = Vector3.ONE * boy / 1.8 * 1.2
	O.surec(m, 0.5, func(x: float):
		m.rotation.z = x * 4.0
		m.set_instance_shader_parameter("yuru", clampf(x / 0.1, 0.0, 1.0) * 1.2)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.3, 0.0, 1.0)))
