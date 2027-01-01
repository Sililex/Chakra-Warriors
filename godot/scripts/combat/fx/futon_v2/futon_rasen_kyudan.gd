extends RefCounted
## Fūton: Rasen Kyūdan v2 (Fūton rehberi kart 057): avuçta döndürülen rüzgâr topu fırlatılır, yolda büyüyüp hedefleri delerek geçer.
## Oynanış eskisiyle birebir (futon_g8.futon_rasen_kyudan): meşguliyet 0.8, hedef 30 m, 0.45 sn sonra sağ elden mermi (hız 34, delip geçer,
## ömür 1.4, yarıçap 0.9, çarpan 1.0, savurma 10, ağır, kanama 2); görsel boy 1.4 sn'de 1 → 2.2 (eskisi 0.1 sn adımlı, artık her kare).
## Görsel: plan/blender/futon/v2/futon_rasen_kyudan.py → data/fx_futon_rasen_kyudan.bin.
## Avuçta lifler farklı eksenlerde döner; uçuşta dış çizgiler açılır, uzunlamasına iz incelir; her geçişte (vurulan her hedefte) dış katman
## kısa süre yırtılır ve arkada tekrar kapanır, top ilk hedefte yok olmaz. Ömrü bitince / duvara çarpınca lifler dağılır.

const ID := "futon_rasen_kyudan"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const CEK := ["E0FCFF", "B6F0FB", "65CCED", "3E9BD0", "236AA3", "173F6A"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 30.0)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		if not v.is_empty():
			_avuc(v, ba)
		pj.free_after(0.45, ba)
	pj.after(0.45, func():
		if not pj.live(c):
			return
		var ball = Node3D.new()
		var from = pj.hand_pos(c, true)
		var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 34.0, ball, pj.inf(c, ID, 1.0, {"knock": 10.0, "kind": "heavy", "element": "fuuton", "bleed": 2.0}), null, true, 1.4, func(p, h):
			if not v.is_empty():
				if h != null:
					_yirtik(v, p)
				else:
					_dagil(v, p))
		pr.radius = 0.9
		if not v.is_empty():
			_top(v, ball))
	Sfx.play("rasengan", c.global_position, 1.5)


## Avuç: küçük lifler üç ayrı eksende döner, 0.45 sn'de büyür
static func _avuc(v: Dictionary, ba: Node3D) -> void:
	var k := Node3D.new()
	ba.add_child(k)
	k.position = Vector3(0, 0.08, 0.05)
	var R := O.akim("R")
	var ck := O.mi(v, "cekirdek", O.kutle(CEK, 1.2), {"dalga": 0.01, "salinim": 0.0})
	var l1 := O.mi(v, "lif", R, {"yuru": 0.0, "akis": 8.0, "bosluk": 0.2})
	var l2 := O.mi(v, "lif", R, {"yuru": 0.0, "akis": -8.0, "bosluk": 0.3})
	k.add_child(ck)
	k.add_child(l1)
	k.add_child(l2)
	O.surec(k, 0.45, func(x: float):
		var u := x / 0.45
		k.scale = Vector3.ONE * lerpf(0.15, 0.45, u)
		l1.rotation = Vector3(x * 13.0, x * 7.0, 0.0)
		l2.rotation = Vector3(0.0, -x * 11.0, x * 9.0)
		l1.set_instance_shader_parameter("yuru", minf(1.05, u * 2.0))
		l2.set_instance_shader_parameter("yuru", clampf(u * 2.0 - 0.3, 0.0, 1.05)))


## Uçan top: çekirdek + iki lif katmanı (farklı eksen) + açılan dış çizgiler + ince iz; her kare büyür.
## Model ekseni: Blender +Y uçuş = Godot -Z (merminin önü), dönüşe gerek yok.
static func _top(v: Dictionary, ball: Node3D) -> void:
	var g := Node3D.new()
	ball.add_child(g)
	var R := O.akim("R")
	var ck := O.mi(v, "cekirdek", O.kutle(CEK, 1.25), {"dalga": 0.015, "salinim": 0.0, "akis": 4.0})
	var l1 := O.mi(v, "lif", R, {"akis": 9.0, "bosluk": 0.2})
	var l2 := O.mi(v, "lif", R, {"akis": -9.0, "bosluk": 0.3})
	var ds := O.mi(v, "dis", R, {"yuru": 0.2, "akis": 10.0, "bosluk": 0.3})
	var iz := O.mi(v, "iz", R, {"yuru": 0.0, "akis": 14.0, "bosluk": 0.4})
	for m in [ck, l1, l2, ds, iz]:
		g.add_child(m)
	l2.scale = Vector3.ONE * 1.15
	O.surec(g, 3.0, func(x: float):
		var u := clampf(x / 1.4, 0.0, 1.0)
		g.scale = Vector3.ONE * (1.0 + u * 1.2)
		l1.rotation = Vector3(x * 9.0, x * 14.0, 0.0)
		l2.rotation = Vector3(x * -7.0, 0.0, x * 12.0)
		ds.rotation.z = x * 10.0   # dış kollar uçuş ekseni etrafında
		ds.set_instance_shader_parameter("yuru", 0.2 + 0.85 * minf(1.0, x / 0.25))
		iz.set_instance_shader_parameter("yuru", minf(1.05, x / 0.2))
		iz.scale = Vector3(1.0 - 0.4 * u, 1.0 - 0.4 * u, 1.0))


## Geçiş: dış katman kısa süre yırtılır (parçalar dışa açılır) ve 0.22 sn'de tekrar kapanıp söner
static func _yirtik(v: Dictionary, p: Vector3) -> void:
	if O.kamera_uzak(p) > 50.0:
		return
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_position = p
	k.rotation = Vector3(randf() * TAU, randf() * TAU, 0.0)
	var m := O.mi(v, "yirtik", O.akim("R"), {"akis": 12.0, "bosluk": 0.15})
	k.add_child(m)
	Sfx.play("wind", p, 1.8, 0.5)
	O.surec(k, 0.22, func(x: float):
		var u := x / 0.22
		k.scale = Vector3.ONE * (1.3 + 1.0 * sin(u * PI))
		m.set_instance_shader_parameter("sonum", clampf((u - 0.5) / 0.5, 0.0, 1.0)))


## Ömür sonu / duvar: lifler dışa açılıp dağılır (0.35 sn), zemine yakınsa çim yatar
static func _dagil(v: Dictionary, p: Vector3) -> void:
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_position = p
	var R := O.akim("R")
	var l := O.mi(v, "lif", R, {"akis": 10.0, "bosluk": 0.4})
	var y := O.mi(v, "yirtik", R, {"akis": 12.0, "bosluk": 0.3})
	k.add_child(l)
	k.add_child(y)
	O.surec(k, 0.35, func(x: float):
		var u := x / 0.35
		k.scale = Vector3.ONE * (2.0 + 2.0 * u)
		l.rotation.y = x * 12.0
		l.set_instance_shader_parameter("sonum", u)
		y.set_instance_shader_parameter("sonum", u))
	var g: Vector3 = FutonLib.floor_at(p)
	if p.y - g.y < 2.0:
		O.YI.ekle(g, 2.5, O.YI.RUZGAR, 0.7, Vector3.ZERO, 1.0)
