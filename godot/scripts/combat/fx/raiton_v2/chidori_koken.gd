extends RefCounted
## 096 Chidori Kōken v2 (Raiton rehberi, palet J): kılıca akıtılan Chidori ışıktan bıçak gibi uzar.
## Oynanış eskisiyle birebir (raiton_g12.chidori_koken): meşguliyet 0.9, chokuto 0.85 sn elde (karakter modelinin kendi silah tutuşu),
## 0.35 sn sonra slash_c (1.5) + hit_zone(5 m değil 4.5 m, 120°, 2 m yükseklik) hasar 1.8, knock 10, stun 0.8, dir; ses chidori.
## Görsel: plan/blender/raiton/v2/chidori_koken.py → data/fx_chidori_koken.bin. Teller kabzadan uca çeliği sarar (çeliğin gerçek boyu
## görünür kalır), uzantı çeliğin bittiği yerden AYNI eksende 4.5 m menzile dek uzar ve her karede kılıcı izler; salınımda uç 120° yay
## çizer, sınırda bir an parlar, sonra uzantı çeliğe geri toplanır. Kıvılcım yalnız gerçek isabette.

const ID := "chidori_koken"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var d: Vector3 = pj.fwd(c, t)
	var w := _tut(c, "chokuto", 0.85)   # oyundaki chokuto elde
	if not v.is_empty():
		_kilic(pj, c, v, w, d)
	var cw: WeakRef = weakref(c)
	pj.after(0.35, func():
		var c2 = cw.get_ref()
		if c2 == null or not pj.live(c2):
			return
		pj.anim(c2, "slash_c", 1.5)
		var at: Vector3 = c2.global_position + Vector3.UP * 1.2
		if not v.is_empty():
			_yay(v, at, d)
		var hs: Array = Combat.hit_zone(c2, c2.global_position, d, 4.5, 120.0, 2.0, pj.inf(c2, ID, 1.8, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.8, "dir": d}))
		for e in hs:
			if is_instance_valid(e) and e is Node3D and O.kamera_uzak(e.global_position) < 30.0:
				var k := O.kivilcim(10, 0.2, d, 70.0, 3.0, 8.0, ["EDFAFF", "6AD4FF"])
				O.sahne().add_child(k)
				k.global_position = e.global_position + Vector3.UP * 1.2
				k.get_tree().create_timer(0.6).timeout.connect(k.queue_free))
	Sfx.play("chidori", c.global_position, 1.1)
	var sp: Vector3 = c.global_position
	pj.after(0.33, func(): Sfx.play("swing_sword", sp, 0.8, 0.7))


static func _tut(c: Node3D, id: String, sn: float) -> Node3D:   # karakter modelinin geçici silah tutuşu (eskisiyle aynı çağrı)
	var m = c.get("model")
	return m.hold_temp(id, sn, "Right") if m != null and m.has_method("hold_temp") else null


## Kılıcın kabza ve uç noktası (dünya): silah düğümündeki meshlerin uzun ekseni; uç = elden uzak olan
static func _uclar(w: Node3D, el: Vector3) -> Array:
	var ms: Array = w.find_children("*", "MeshInstance3D", true, false)
	if w is MeshInstance3D:
		ms.append(w)
	var en := 0.0
	var a := Vector3.ZERO
	var b := Vector3.ZERO
	for mi in ms:
		if (mi as MeshInstance3D).mesh == null:
			continue
		var bb: AABB = mi.mesh.get_aabb()
		var xf: Transform3D = mi.global_transform
		var orta := bb.get_center()
		for ax in 3:
			var off := Vector3.ZERO
			off[ax] = bb.size[ax] * 0.5
			var p0: Vector3 = xf * (orta - off)
			var p1: Vector3 = xf * (orta + off)
			var L := p0.distance_to(p1)
			if L > en:
				en = L
				a = p0
				b = p1
	if en < 0.1:
		return []
	return [a, b] if a.distance_to(el) < b.distance_to(el) else [b, a]


## Teller (kabzadan uca, 0-0.3 sn yürür) + uzantı (0.2-0.35 sn uzar, salınım boyunca tam, 0.6 sn'den sonra çeliğe geri toplanır);
## her karede kılıcın gerçek kabza → uç eksenine oturur. Silah yoksa (model yok) sağ elden nişan yönüne.
static func _kilic(pj, c: Node3D, v: Dictionary, w: Node3D, d: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var tel := O.mi(v, "tel", O.simsek("J"), {"titre": 0.012, "sik": 26.0, "yuru": 0.0})
	var uz := O.mi(v, "uzanti", O.simsek("J", 1.8), {"titre": 0.03, "sik": 22.0, "yuru": 0.0})
	kok.add_child(tel)
	kok.add_child(uz)
	var l := O.isik(uz, 2.0, 4.0)
	var ww: WeakRef = weakref(w) if w else weakref(null)
	var cw: WeakRef = weakref(c)
	O.surec(kok, 0.85, func(x: float):
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc):
			return
		var el: Vector3 = pj.hand_pos(cc, true)
		var u: Array = []
		var wn = ww.get_ref()
		if wn != null and is_instance_valid(wn) and wn.is_inside_tree():
			u = _uclar(wn, el)
		if u.is_empty():
			u = [el, el + d * 0.9]
		var a: Vector3 = u[0]
		var b: Vector3 = u[1]
		var L := maxf(0.2, a.distance_to(b))
		var ek := (b - a) / L
		var up := Vector3.UP if absf(ek.y) < 0.95 else Vector3.RIGHT
		var bs := Basis.looking_at(ek, up)
		tel.global_transform = Transform3D(bs * Basis.from_scale(Vector3(1, 1, L)), a)
		tel.set_instance_shader_parameter("yuru", clampf(x / 0.3, 0.0, 1.0) * 1.05)
		tel.set_instance_shader_parameter("sonum", clampf((x - 0.65) / 0.2, 0.0, 1.0))
		# uzantı: gövde merkezinden 4.5 m'ye (gerçek menzil) varacak boy
		var yatay := Vector3(b.x - cc.global_position.x, 0.0, b.z - cc.global_position.z).length()
		var tam := clampf(4.5 - yatay, 0.8, 4.0)
		var buyu := clampf((x - 0.2) / 0.15, 0.0, 1.0)
		var topla := clampf((x - 0.6) / 0.2, 0.0, 1.0)
		var boy := maxf(0.02, tam * buyu * (1.0 - topla))
		uz.global_transform = Transform3D(bs * Basis.from_scale(Vector3(1, 1, boy)), b)
		uz.visible = boy > 0.05
		if l:
			l.position = Vector3(0, 0, -0.5)
			l.light_energy = 2.0 * buyu * (1.0 - topla))


## Uç yayı: göğüs hizasında, sağdan sola 0.1 sn'de açılır; 4.5 m sınırda ince hat bir an parlar (guc), 0.35 sn'de söner
static func _yay(v: Dictionary, at: Vector3, d: Vector3) -> void:
	var y := O.mi(v, "yay", O.simsek("J"), {"titre": 0.03, "sik": 20.0, "yuru": 0.0})
	O.sahne().add_child(y)
	y.global_position = at
	y.global_basis = Basis.looking_at(d, Vector3.UP)
	O.surec(y, 0.45, func(x: float):
		y.set_instance_shader_parameter("yuru", clampf(x / 0.1, 0.0, 1.0) * 1.05)
		y.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.33, 0.0, 1.0)))
