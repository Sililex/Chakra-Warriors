extends RefCounted
## Ōdama Rasenshuriken v2 (Fūton rehberi kart 005, palet R): geniş çekirdekli ağır Ōdama diski.
## Oynanış eskisiyle birebir (futon_fx_e.odama_rasenshuriken): meşguliyet 1.6, hedef 40 m, başın 4.5 m üstünde 0.8 sn büyür; sonra
## mermi (hız 26, güdümlü, ömür 2.0, yarıçap 1.6, çarpan 2.0, savurma 10, ağır); çarpınca 1.4 sn boyunca 0.2 sn'de bir 9 m kesme
## (çarpan 0.5, kanama 2), sarsıntı 1.6; rüzgâr yanan zemini büyütür, yarık zemin (eski _ground: 9 × ölçek × 1.8 / 1.3).
## Görsel: plan/blender/futon/v2/odama_rasenshuriken.py → data/fx_odama_rasenshuriken.bin. Çekirdek oranı büyük, kanatlar geniş ve kısa
## (ağır döner, kare başı ~5°), iç lifler hızlı akar; hazırlıkta yatay elipslerden çekirdeğe çekilen çizgiler. Patlama: basık kubbe,
## yatay kesme halkaları, ikinci katta ince beyaz kesikler; dış kenar genişler.

const ID := "odama_rasenshuriken"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f0110_yardim.gd")
const FL := preload("res://scripts/combat/fx/lib/futon_lib.gd")
const CEK := ["E0FCFF", "B6F0FB", "65CCED", "3E9BD0", "236AA3", "173F6A"]


static func _disk(v: Dictionary, uzak: float) -> Node3D:
	var d := Node3D.new()
	var R := O.akim("R")
	var ck := O.mi(v, "cekirdek", O.kutle(CEK, 1.25), {"dalga": 0.03, "akis": 2.5})
	ck.name = "ck"
	d.add_child(ck)
	for n in ["lif", "kanat", "hale"]:
		if n == "hale" and uzak > 60.0:
			continue
		var m := O.mi(v, n, R, {"bosluk": {"lif": 0.3, "kanat": 0.06, "hale": 0.35}[n], "akis": {"lif": 12.0, "kanat": 3.0, "hale": 4.0}[n]})
		m.name = n
		d.add_child(m)
	return d


## dönüş: kanat ağır (5 rad/sn), lifler hızlı (13 rad/sn), hale ters yavaş
static func _don(d: Node3D, x: float) -> void:
	var kn := d.get_node_or_null("kanat")
	if kn:
		kn.rotation.y = x * 5.0
	var lf := d.get_node_or_null("lif")
	if lf:
		lf.rotation.y = x * 13.0
	var hl := d.get_node_or_null("hale")
	if hl:
		hl.rotation.y = -x * 2.0


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.6)
	var tt = pj.tg(c, t, 40.0)
	var over = c.global_position + Vector3.UP * 4.5
	var v := O.yukle(ID)
	var big := Node3D.new()
	pj.scene_add(big, over)
	var fdv: Vector3 = c.face_dir()
	big.global_basis = Basis(fdv.cross(Vector3.UP).normalized(), 0.35)
	big.scale = Vector3.ONE * 0.1
	if not v.is_empty():
		var dk := _disk(v, O.kamera_uzak(over))
		big.add_child(dk)
		var el := O.mi(v, "elips", O.akim("R"), {"bosluk": 0.4, "akis": -6.0, "yuru": 0.0})
		var ek := Node3D.new()
		O.sahne().add_child(ek)
		ek.global_position = over
		ek.add_child(el)
		O.surec(ek, 0.9, func(x: float):
			el.set_instance_shader_parameter("yuru", clampf(x / 0.6, 0.0, 1.0) * 1.05)
			el.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.3, 0.0, 1.0))
			ek.rotation.y = x * 1.5)
		O.surec(dk, 0.8, func(x: float):
			_don(dk, x))
	Sfx.play("wind", over, 0.45, 0.6)   # düşük rezonans
	var hc := Y.zayif(c)
	var htt := Y.zayif(tt)
	var tw = big.create_tween()
	tw.tween_property(big, "scale", Vector3.ONE, 0.8)
	tw.tween_callback(func():
		big.queue_free()
		var cc = Y.al(hc)
		if not pj.live(cc):
			return
		var t2 = Y.al(htt)
		var core_n = Node3D.new()
		if not v.is_empty():
			var eg := Node3D.new()
			eg.rotation.x = 0.5
			var body := _disk(v, O.kamera_uzak(over))
			body.scale = Vector3.ONE * 0.8   # eski uçuş gövdesi 4.16 / 5.2
			eg.add_child(body)
			core_n.add_child(eg)
			O.surec(body, 6.0, func(x: float):
				_don(body, x + 0.8))
		var box = {}
		var pr = pj.shot(cc, over, pj.aim_at(cc, t2, over), 26.0, core_n, pj.inf(cc, "odama_rasenshuriken", 2.0, {"knock": 10.0, "kind": "heavy", "element": "fuuton"}), t2, false, 2.0, func(p, _h):
			var ep := 1.0
			var pp = (box.get("w") as WeakRef).get_ref() if box.has("w") else null
			if pp != null and is_instance_valid(pp):
				ep = float(pp.epic)
			_burst(v, p, ep)
			pj.every(1.4, 0.2, func(_i, _k):
				var c3 = Y.al(hc)
				if c3 != null:
					pj.hit(c3, p, 9.0, pj.inf(c3, "odama_rasenshuriken", 0.5, {"knock": 0.0, "kind": "light", "element": "fuuton", "bleed": 2.0})), Callable())
			pj.shake(1.6))
		box["w"] = weakref(pr)
		pr.radius = 1.6)


static func _burst(v: Dictionary, p: Vector3, ep: float) -> void:
	var rad = 9.0 * ep
	var gw := FL.floor_at(p) + Vector3.UP * 0.5
	GroundFX.wind(gw, rad * 1.8 * ep)
	if rad * 1.3 * ep >= 1.5:
		GroundFX.add(FL.floor_at(gw), "cracked", rad * 1.3 * ep * 0.6, 5.0)
	Sfx.play("wind", p, 0.6)
	Sfx.play("rasengan", p, 0.7)
	if v.is_empty():
		return
	var R := O.akim("R")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var kb := O.mi(v, "kubbe", R, {"bosluk": 0.25, "akis": 10.0, "yuru": 0.0})
	var ks := O.mi(v, "kesik", R, {"bosluk": 0.1, "akis": 8.0, "yuru": 0.0})
	var ck := O.mi(v, "cekirdek", O.kutle(CEK, 1.3), {"dalga": 0.03})
	kok.add_child(kb)
	kok.add_child(ks)
	kok.add_child(ck)
	var g := FL.floor_at(p)
	if p.y - g.y < rad:
		Y.zemin(Vector3(p.x, g.y, p.z), rad * 0.9, Vector3.ZERO, 16, 1.5, true)
		O.YI.ekle(g, rad * 0.8, O.YI.YARIK, 6.0)
	O.surec(kok, 1.85, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.2, 0.0, 1.0), 3.0)
		var son := clampf((x - 1.4) / 0.4, 0.0, 1.0)
		kb.scale = Vector3.ONE * rad * maxf(0.05, u) * (1.0 + 0.15 * clampf((x - 0.2) / 1.2, 0.0, 1.0))   # dış kenar genişler
		kb.rotation.y = x * 2.0
		kb.set_instance_shader_parameter("yuru", minf(2.0, x / 0.1 * 2.0))
		kb.set_instance_shader_parameter("sonum", son)
		ks.scale = Vector3.ONE * rad * maxf(0.05, u) * 1.02
		ks.rotation.y = -x * 3.5
		ks.set_instance_shader_parameter("yuru", clampf((x - 0.1) / 0.08, 0.0, 1.0) * 2.0)
		ks.set_instance_shader_parameter("sonum", clampf((x - 1.1) / 0.3, 0.0, 1.0))
		ck.scale = Vector3.ONE * maxf(0.01, 1.6 * (1.0 - clampf(x / 1.0, 0.0, 1.0)))
		ck.set_instance_shader_parameter("sonum", clampf((x - 0.7) / 0.3, 0.0, 1.0)))
