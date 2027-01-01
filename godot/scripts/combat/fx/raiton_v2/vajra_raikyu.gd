extends RefCounted
## Bashura Raikyū v2 (Raiton rehberi kart 087, palet L): altın beyaz küreden açılan kısa kafes.
## Oynanış eskisiyle birebir (raiton_g9.vajra_raikyu): meşguliyet 0.8, hedef 30 m, 0.45 sn avuçta yoğunlaşma; sağ elden hız 28 güdümlü
## mermi (1.6, itme 10, sersem 1.0; ömür 2.0, dönüş 3.0); çarpınca 4 m vuruş (0.6, itme 6, sersem 0.8).
## Görsel: plan/blender/raiton/v2/vajra_raikyu.py → data/fx_vajra_raikyu.bin. Avuçta altın halkalar küçük beyaz merkeze çekilir;
## uçuşta dış kaburgalar kapalı, altın kenar çekirdeğin çevresinde döner (yön gerçek hızdan: mermi kendini hıza çevirir);
## YALNIZ isabette küre yarılır: 8 kaburga açılır ve hedef çevresinde kapanır.

const ID := "vajra_raikyu"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r81_90_ortak.gd")
const ALTIN := Color(1.0, 0.85, 0.45)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 30.0)
	if not v.is_empty():
		_avuc(pj, c, v, 0.45)
	var h := {"c": c, "tt": tt}   # sonradan çalışan işlevler silinmiş düğümü doğrudan yakalamaz (tutucu sözlük)
	pj.after(0.45, func(): _at(pj, v, h))
	Sfx.play("chidori", c.global_position, 1.3)


static func _gecerli(h: Dictionary, ad: String) -> Node3D:
	return h[ad] if is_instance_valid(h[ad]) else null


static func _at(pj, v: Dictionary, h: Dictionary) -> void:
	var c := _gecerli(h, "c")
	if not pj.live(c):
		return
	var tt := _gecerli(h, "tt")
	var from: Vector3 = pj.hand_pos(c, true)
	var kok := _govde(v) if not v.is_empty() else Node3D.new()
	var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 28.0, kok, pj.inf(c, ID, 1.6, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 1.0}), tt, false, 2.0, func(p, hd):
		if not v.is_empty():
			_kafes(v, p, hd if (is_instance_valid(hd) and hd is Node3D and hd.has_method("take_hit")) else null)
		var cx := _gecerli(h, "c")
		if cx != null:
			pj.hit(cx, p, 4.0, pj.inf(cx, ID, 0.6, {"knock": 6.0, "kind": "heavy", "element": "raiton", "stun": 0.8})))
	pr.homing_turn = 3.0
	R.isik(from, 4.0, 8.0, 0.12, ALTIN)


## Avuç: üç altın halka küçük beyaz merkeze çekilir (elle gider)
static func _avuc(pj, c: Node3D, v: Dictionary, sn: float) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	var hl := R.kanal(v, "halka", "L", {"titre": 0.01, "sik": 18.0})
	var ck := R.kanal(v, "cekirdek", "L", {"titre": 0.01, "sik": 26.0}, 2.0)
	n.add_child(hl)
	n.add_child(ck)
	var cw: WeakRef = weakref(c)
	Sfx.play("rai_eda_topla", c.global_position, 1.4, 0.5)
	O.surec(n, sn + 0.05, func(x: float):
		var cx = cw.get_ref()
		if cx == null or not is_instance_valid(cx) or not cx.is_inside_tree():
			n.visible = false
			return
		n.global_position = pj.live_hand(cx, true)
		var u := clampf(x / sn, 0.0, 1.0)
		hl.scale = Vector3.ONE * (1.4 - 1.1 * u * u)
		hl.rotation += Vector3(0.05, 0.11, 0.03)
		ck.scale = Vector3.ONE * (0.3 + 0.7 * u)
		hl.set_instance_shader_parameter("sonum", clampf((u - 0.8) / 0.2, 0.0, 1.0)))


## Mermi gövdesi (mermi kökü −Z'ye, hıza bakar): çekirdek + dönen altın kenar + kapalı kaburgalar
static func _govde(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	var eksen := Node3D.new()
	eksen.rotation_degrees = Vector3(-90, 0, 0)   # vajra ekseni uçuş yönünde
	kok.add_child(eksen)
	var ck := R.kanal(v, "cekirdek", "L", {"titre": 0.012, "sik": 26.0}, 2.1)
	ck.scale = Vector3.ONE * 1.5
	eksen.add_child(ck)
	var ds := R.kanal(v, "dis", "L", {"titre": 0.01, "sik": 20.0})
	eksen.add_child(ds)
	var kab := Node3D.new()
	kab.position = Vector3(0, -0.38, 0)
	eksen.add_child(kab)
	for i in 8:
		var kp := Node3D.new()
		kp.rotation.y = i * TAU / 8.0
		kab.add_child(kp)
		var r := R.kanal(v, "kaburga", "L", {"titre": 0.015, "sik": 20.0, "guc": 0.7})
		r.scale = Vector3.ONE * 0.38
		kp.add_child(r)
	O.isik(kok, 2.5, 5.0, ALTIN)
	kok.ready.connect(func():
		var tw := Game.safe_loops(kok.create_tween())
		tw.tween_method(func(x: float):
			ds.rotation.y = x * TAU * 2.0
			kab.rotation.y = -x * TAU * 0.6, 0.0, 1.0, 1.0), CONNECT_ONE_SHOT)
	return kok


## İsabet: küre yarılır; 8 kaburga alt kutup çevresinde açılır (0.1 sn), hedefin çevresinde kapanır (0.35 sn), söner (0.8 sn)
static func _kafes(v: Dictionary, p: Vector3, hedef: Node3D) -> void:
	var boy := 1.8
	if hedef:
		var hh = hedef.get("height")
		if hh != null:
			boy = float(hh)
	var Rk := clampf(boy * 0.55, 0.7, 4.0)
	var mrk: Vector3 = p
	if hedef:
		mrk = hedef.global_position + Vector3.UP * boy * 0.5
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = mrk - Vector3.UP * Rk
	var ribs := []
	for i in 8:
		var kp := Node3D.new()
		kp.rotation.y = i * TAU / 8.0 + randf_range(-0.1, 0.1)
		kok.add_child(kp)
		var r := R.kanal(v, "kaburga", "L", {"titre": 0.03, "sik": 24.0}, 1.9)
		kp.add_child(r)
		ribs.append(r)
	var ck := R.kanal(v, "cekirdek", "L", {"titre": 0.05, "sik": 30.0}, 2.2)
	O.sahne().add_child(ck)
	ck.global_position = mrk
	O.surec(ck, 0.25, func(x: float):
		ck.scale = Vector3.ONE * (1.5 + 8.0 * x)
		ck.set_instance_shader_parameter("sonum", x / 0.25))
	O.surec(kok, 0.85, func(x: float):
		var ac := clampf(x / 0.1, 0.0, 1.0)
		var kapa := clampf((x - 0.12) / 0.23, 0.0, 1.0)
		kapa = kapa * kapa * (3.0 - 2.0 * kapa)
		var egim := deg_to_rad(75.0) * ac * (1.0 - kapa)
		var olc := lerpf(0.4, Rk * 1.6, ac) if kapa <= 0.0 else lerpf(Rk * 1.6, Rk, kapa)
		for r in ribs:
			var rr: MeshInstance3D = r
			rr.rotation.z = -egim
			rr.scale = Vector3.ONE * olc
			rr.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.4, 0.0, 1.0))
		kok.rotation.y += 0.04)
	R.isik(mrk, 8.0, 14.0, 0.3, ALTIN)
	R.kivilcim(mrk, 12, Vector3.UP, ["FFF6D0", "FFD647"])
	Sfx.play("clink", mrk, 1.6, 0.8)   # çınlama
	Sfx.play("chain", mrk, 1.4, 0.5)   # çoklu tel
	Sfx.play("thunder", mrk, 1.5, 0.6)
