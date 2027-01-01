extends RefCounted
## 035 Raiton: Jinraisen v2 (Raiton rehberi kart 035, palet E): ok başlı hızlı elektrik atışı.
## Oynanış eskisiyle birebir (raiton_g3.jinraisen): meşguliyet 0.5, menzil 30, el konumu atışta alınır; 0.15 sn sonra 26 m'lik
## dar hat (yarım açı 5°, yükseklik 2.5) hasar 1.3 (geri itme 8, ağır, sersemletme 0.5); hedef varsa göğsünde ıslak zemin şoku 1.0.
## Görsel: plan/blender/raiton/v2/raiton_jinraisen.py → data/fx_raiton_jinraisen.bin. El önünde küçük üçgen uç + dar kuyruk;
## ok (üçgen uç, açık düz gövde, arka kanatlarda ince zikzak) 0.1 sn'de hatta uçar, ardında dünyada kalan düz iz; darbede tek sivri çentik.

const ID := "raiton_jinraisen"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const A := preload("res://scripts/combat/fx/raiton_v2/r3140_arac.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.5)
	var tt = pj.tg(c, t, 30.0)
	var from: Vector3 = pj.hand_pos(c, true)
	var tut := {"c": c, "t": tt}
	if not v.is_empty():
		_topla(pj, v, tut, 0.18)
	pj.after(0.15, func():
		_at(pj, v, tut, from))


static func _topla(pj, v: Dictionary, tut: Dictionary, sn: float) -> void:
	var m := A.kanal(v, "topla", "E", {"yuru": 0.0, "titre": 0.008, "sik": 26.0})
	O.sahne().add_child(m)
	O.surec(m, sn, func(x: float):
		var cx := A.gecerli(tut, "c")
		if cx == null:
			m.visible = false
			return
		var f: Vector3 = cx.face_dir()
		m.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP).scaled(Vector3.ONE * (0.6 + 0.6 * x / sn)), pj.live_hand(cx, true) + f * 0.12)
		m.set_instance_shader_parameter("yuru", clampf(x / 0.1, 0.0, 1.0) * 1.2))


static func _at(pj, v: Dictionary, tut: Dictionary, from: Vector3) -> void:
	var c := A.gecerli(tut, "c")
	if c == null or not pj.live(c):
		return
	var tt := A.gecerli(tut, "t")
	var ad: Vector3 = pj.aim_at(c, tt, from)
	A.isik(from, 6.0, 10.0, 0.15)
	Combat.hit_zone(c, c.global_position, ad, 26.0, 5.0, 2.5, pj.inf(c, ID, 1.3, {"knock": 8.0, "kind": "heavy", "element": "raiton", "stun": 0.5}))
	var son: Vector3 = from + ad.normalized() * 26.0
	if tt:
		var ip: Vector3 = tt.global_position + Vector3.UP
		son = ip
		RaitonLib.wet_shock(ip, 1.0)
	if not v.is_empty():
		_ok(v, from, son, tt != null)
	Sfx.play("thunder", from, 1.8, 0.6)


## Ok kökü hatta uçar (0.1 sn), iz dünyada kalıp söner; hedefte tek çentik
static func _ok(v: Dictionary, from: Vector3, son: Vector3, isabet: bool) -> void:
	var L := from.distance_to(son)
	if L < 0.2:
		return
	var d := (son - from) / L
	var up := Vector3.UP if absf(d.y) < 0.97 else Vector3.RIGHT
	var b := Basis.looking_at(d, up)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var ok := A.kanal(v, "ok", "E", {"titre": 0.01, "sik": 30.0})
	kok.add_child(ok)
	var iz := A.kanal(v, "sap", "E", {"titre": 0.0, "sik": 10.0})
	kok.add_child(iz)
	var ucus := 0.1
	var hal := {"vardi": false}
	O.surec(kok, ucus + 0.3, func(x: float):
		var u := clampf(x / ucus, 0.0, 1.0)
		var p := from + d * L * u
		ok.global_transform = Transform3D(b.scaled(Vector3.ONE * 1.1), p)
		ok.visible = u < 1.0
		iz.global_transform = Transform3D(b.scaled(Vector3(1, 1, maxf(0.01, L * u))), from)
		iz.set_instance_shader_parameter("sonum", clampf((x - ucus) / 0.3, 0.0, 1.0))
		if u >= 1.0 and not hal["vardi"]:
			hal["vardi"] = true
			if isabet:
				_centik(v, son, d)
			A.kivilcim(son, 8, -d, 50.0, 2.0, 6.0))


static func _centik(v: Dictionary, at: Vector3, d: Vector3) -> void:
	var m := A.kanal(v, "centik", "E", {"yuru": 0.0, "titre": 0.0})
	O.sahne().add_child(m)
	m.global_transform = Transform3D(Basis.looking_at(-d, Vector3.UP if absf(d.y) < 0.97 else Vector3.RIGHT), at)
	O.surec(m, 0.4, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.04, 0.0, 1.0) * 1.2)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.28, 0.0, 1.0)))
