extends RefCounted
## 099 Senrai no Senshu v2 (Raiton rehberi, palet L): sennin şimşeği elde toplanır, tek delici el darbesi (sennin modu şartı veri tarafında).
## Oynanış eskisiyle birebir (raiton_g15.senrai_no_senshu): hedef 9 m, meşguliyet 0.9; 0.35 sn sonra hedefe dönüp boşluk - 1.4 m
## (en çok 9 m, engelde durur) 0.14 sn atılış; 0.16 sn sonra göğüs hizası + 1.3 m önde küre 1.6: hasar 2.2, knock 16, hitstop 0.12,
## stun 0.8; ses chidori.
## Görsel: plan/blender/raiton/v2/senrai_no_senshu.py → data/fx_senrai_no_senshu.bin. Hazırlıkta açık elin çevresinden avuca içe yürüyen
## altın çizgiler; atılışta çizgiler dirsekten parmak ucuna tek beyaz uca birleşir (dirsek → el kemiğini izler); temasta dar delme izi
## ve tek soluk çember. Vuruştan sonra aktif mızrak kalmaz.

const ID := "senrai_no_senshu"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 9.0)
	pj.busy(c, 0.9)
	if not v.is_empty():
		_el(pj, c, v)
	Sfx.play("wind", c.global_position, 0.6, 0.4)
	var cw: WeakRef = weakref(c)
	var tw: WeakRef = weakref(tt) if tt else weakref(null)
	pj.after(0.35, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var hd = tw.get_ref()
		var hv = hd if hd != null and is_instance_valid(hd) else null
		var d0: Vector3 = pj._face(cc, hv)   # tek hamlede hedefin dibine atılır (en çok 9 m)
		var gap: float = cc.global_position.distance_to(hv.global_position) if hv != null else 3.0
		var dist: float = minf(maxf(0.0, gap - 1.4), MsArts._free_dist(cc.global_position + Vector3.UP, d0, 9.0))
		MsArts._dash_to(cc, Jutsu._ground(cc.global_position + d0 * dist) + Vector3.UP * 0.05, 0.14)
		pj.after(0.16, func():
			var c2 = cw.get_ref()
			if c2 != null and pj.live(c2):
				var h2 = tw.get_ref()
				_vur(pj, c2, v, h2 if h2 != null and is_instance_valid(h2) else null)))


## Elde: 0-0.35 sn dışarıdan avuca toplanan çizgiler (sağ el kemiğinde); 0.3-0.6 sn dirsek → el boyunca birleşen mızrak el
static func _el(pj, c: Node3D, v: Dictionary) -> void:
	var el = pj.bone_attach(c, "RightHand")
	var dr = pj.bone_attach(c, "RightForeArm")
	if el == null:
		if dr:
			dr.queue_free()
		return
	var tp := O.mi(v, "topla", O.simsek("L", 1.7), {"titre": 0.01, "sik": 20.0, "yuru": 0.0})
	el.add_child(tp)
	tp.scale = Vector3.ONE * 0.9
	O.surec(tp, 0.42, func(x: float):
		tp.set_instance_shader_parameter("yuru", clampf(x / 0.3, 0.0, 1.0) * 1.05)
		tp.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.12, 0.0, 1.0))
		tp.rotate_object_local(Vector3.UP, 0.03))
	var l := O.isik(tp, 1.5, 3.5, Color(1.0, 0.85, 0.45))
	if dr:
		var k := O.mi(v, "kol", O.simsek("L", 1.8), {"titre": 0.008, "sik": 18.0, "yuru": 0.0})
		O.sahne().add_child(k)
		k.visible = false
		var ew: WeakRef = weakref(el)
		var dw: WeakRef = weakref(dr)
		O.surec(k, 0.65, func(x: float):
			var en = ew.get_ref()
			var dn = dw.get_ref()
			if en == null or dn == null or not is_instance_valid(en) or not is_instance_valid(dn) or not en.is_inside_tree() or not dn.is_inside_tree():
				k.visible = false
				return
			var a: Vector3 = dn.global_position
			var b: Vector3 = en.global_position
			var L := maxf(0.1, a.distance_to(b)) / 0.85   # mesh: y=0.85 bilek, y=1 parmak ucu, 1.35 tek uç
			var ek := (b - a).normalized()
			k.global_transform = Transform3D(Basis.looking_at(ek, Vector3.UP if absf(ek.y) < 0.95 else Vector3.RIGHT) * Basis.from_scale(Vector3.ONE * clampf(L, 0.2, 0.6) + Vector3(0, 0, L - clampf(L, 0.2, 0.6))), a)
			k.visible = x > 0.28
			k.set_instance_shader_parameter("yuru", clampf((x - 0.28) / 0.1, 0.0, 1.0) * 1.05)
			k.set_instance_shader_parameter("sonum", clampf((x - 0.53) / 0.12, 0.0, 1.0)))
		pj.free_after(0.7, dr)
	pj.free_after(0.7, el)


## Temas: dar delme izi ileri saplanır (0.05 sn), çevresinde tek soluk çember açılır; ikisi 0.3 sn'de söner
static func _vur(pj, c: Node3D, v: Dictionary, tt) -> void:
	var d: Vector3 = pj._face(c, tt)
	var at: Vector3 = c.global_position + Vector3.UP * 1.1 + d * 1.3
	if not v.is_empty():
		var kok := Node3D.new()
		O.sahne().add_child(kok)
		kok.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT), at - d * 0.6)
		var dl := O.mi(v, "delis", O.simsek("L", 1.9), {"titre": 0.01, "sik": 20.0, "yuru": 0.0})
		kok.add_child(dl)
		var cm := O.mi(v, "cember", O.simsek("L", 1.2), {"titre": 0.0, "sik": 6.0})
		kok.add_child(cm)
		cm.position = Vector3(0, 0, -0.6)
		var l := O.isik(kok, 5.0, 7.0, Color(1.0, 0.9, 0.6))
		O.surec(kok, 0.4, func(x: float):
			dl.scale = Vector3(1, 1, 2.6)
			dl.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 1.05)
			dl.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.3, 0.0, 1.0))
			cm.scale = Vector3.ONE * (0.25 + 0.6 * (1.0 - pow(1.0 - clampf(x / 0.15, 0.0, 1.0), 2.0)))
			cm.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.3, 0.0, 1.0))
			if l:
				l.light_energy = 5.0 * maxf(0.0, 1.0 - x / 0.2))
	pj.hit(c, at, 1.6, pj.inf(c, ID, 2.2, {"knock": 16.0, "kind": "heavy", "element": "raiton", "hitstop": 0.12, "stun": 0.8}))
	Sfx.play("chidori", at, 1.1)
