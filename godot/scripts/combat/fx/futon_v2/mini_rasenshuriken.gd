extends RefCounted
## Mini-Rasenshuriken v2 (Fūton rehberi kart 008, palet R): avuç içinde dar dört uçlu mini disk.
## Oynanış eskisiyle birebir (futon_fx_d.mini_rasenshuriken): meşguliyet 0.9, hedef 26 m, çıkış noktası atış anındaki sağ el; 0.35 sn sonra
## mermi (hız 28, güdümlü, dönüş 3, ömür 1.6, çarpan 0.6, savurma 4, ağır); çarpınca 0.8 sn boyunca 0.1 sn'de bir 3 m kesme (çarpan 0.2,
## kanama 1), sarsıntı 0.5. (0.9 sn meşguliyet atış gecikmesi değildir; çıkış 0.35 sn.)
## Görsel: plan/blender/futon/v2/mini_rasenshuriken.py → data/fx_mini_rasenshuriken.bin. Avuç üstünde küçük çekirdek, dört kısa düz uç
## (aralarda açık boşluk, parmaklar görünür); uçuşta yalnız ince halka izi; temasta küçük sıkı girdap açılıp hemen çözülür.

const ID := "mini_rasenshuriken"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f0110_yardim.gd")
const FL := preload("res://scripts/combat/fx/lib/futon_lib.gd")
const CEK := ["E0FCFF", "B6F0FB", "65CCED", "3E9BD0", "236AA3", "173F6A"]


static func _govde(v: Dictionary) -> Node3D:
	var d := Node3D.new()
	var ck := O.mi(v, "cekirdek", O.kutle(CEK, 1.25), {"dalga": 0.005, "akis": 3.0})
	ck.name = "ck"
	d.add_child(ck)
	var uc := O.mi(v, "uc", O.akim("R"), {"bosluk": 0.05, "akis": 5.0})
	uc.name = "uc"
	d.add_child(uc)
	return d


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 26.0)
	var from = pj.hand_pos(c, true)
	var v := O.yukle(ID)
	var hz := {"n": null}
	if not v.is_empty():
		hz["n"] = Y.zayif(_hazirlik(pj, c, v))
	Sfx.play("wind", from, 1.6, 0.5)
	var hc := Y.zayif(c)
	var htt := Y.zayif(tt)
	pj.after(0.35, func():
		if hz["n"] != null:
			var h = Y.al(hz["n"])
			if h != null:
				h.queue_free()
		var cc = Y.al(hc)
		if not pj.live(cc):
			return
		var t2 = Y.al(htt)
		var core := Node3D.new()
		if not v.is_empty():
			var g := _govde(v)
			g.rotation.x = 0.9
			core.add_child(g)
			O.surec(g, 4.0, func(x: float):
				g.rotation.y = x * 15.0)
		var pr = pj.shot(cc, from, pj.aim_at(cc, t2, from), 28.0, core, pj.inf(cc, "mini_rasenshuriken", 0.6, {"knock": 4.0, "kind": "heavy", "element": "fuuton"}), t2, false, 1.6, func(p, _h):
			if not v.is_empty():
				_girdap(v, p)
			pj.every(0.8, 0.1, func(_i, _k):
				var c3 = Y.al(hc)
				if c3 != null:
					pj.hit(c3, p, 3.0, pj.inf(c3, "mini_rasenshuriken", 0.2, {"knock": 0.0, "kind": "light", "element": "fuuton", "bleed": 1.0})), Callable())
			pj.shake(0.5))
		pr.homing_turn = 3.0
		if not v.is_empty() and O.kamera_uzak(from) < 50.0:
			var iz := Node3D.new()
			var izm := O.mi(v, "halka_iz", O.akim("R"), {"bosluk": 0.0, "akis": 6.0, "yuru": 0.0})
			var ik := Node3D.new()
			ik.position = Vector3(0, 0, 0.5)
			ik.rotation.x = PI / 2   # halka uçuş yönüne dik
			ik.add_child(izm)
			iz.add_child(ik)
			Y.iz_takip(pr, iz, 0.04, 0.12, [izm]))


## Avuç üstünde 0.35 sn: çekirdek büyür, uçlar dışa uzar (kemiğe bağlı)
static func _hazirlik(pj, c: Node3D, v: Dictionary) -> Node3D:
	var ba = pj.bone_attach(c, "RightHand")
	if ba == null:
		return null
	var k := Node3D.new()
	ba.add_child(k)
	k.position = Vector3(0.0, 0.16, 0.0)
	var g := _govde(v)
	k.add_child(g)
	var ck: Node3D = g.get_node("ck")
	var uc: MeshInstance3D = g.get_node("uc")
	uc.set_instance_shader_parameter("yuru", 0.0)
	O.surec(k, 0.6, func(x: float):
		ck.scale = Vector3.ONE * clampf(x / 0.15, 0.2, 1.0)
		uc.set_instance_shader_parameter("yuru", clampf((x - 0.12) / 0.2, 0.0, 1.0) * 1.02)
		g.rotation.y = x * 14.0)
	pj.free_after(0.6, ba)
	return k


static func _girdap(v: Dictionary, p: Vector3) -> void:
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_position = p
	var m := O.mi(v, "girdap", O.akim("R"), {"bosluk": 0.25, "akis": -9.0, "yuru": 0.0})
	k.add_child(m)
	O.surec(k, 0.5, func(x: float):
		m.scale = Vector3.ONE * 1.6 * (1.0 - 0.6 * clampf(x / 0.3, 0.0, 1.0))
		m.rotation.y = x * 16.0
		m.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 2.0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.25, 0.0, 1.0)))
	if Y.yerde(p, 1.5):
		Y.zemin(p, 1.4, Vector3.ZERO, 6, 0.9, true)
	Sfx.play("wind", p, 2.2, 0.4)
