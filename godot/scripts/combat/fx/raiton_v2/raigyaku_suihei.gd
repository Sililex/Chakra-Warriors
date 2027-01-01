extends RefCounted
## 093 Raigyaku Suihei v2 (Raiton rehberi, palet A): hat boyunca biçen yatay önkol (Raiton Chakra Modu şartı veri tarafında).
## Oynanış eskisiyle birebir (raiton_g14.raigyaku_suihei): meşguliyet 0.8, 0.3 sn sonra slash_a (1.6) + hit_zone(5 m, 160°, 2 m yükseklik)
## hasar 1.8, knock 14, stun 1.0, dir; sarsıntı 0.4; ses chidori.
## Görsel: plan/blender/raiton/v2/raigyaku_suihei.py → data/fx_raigyaku_suihei.bin. Dirsek → bilek kemikleri arasında kalın kısa önkol izi
## (el bıçağından ayrı), göğüs hizasında soldan sağa açılan 160° yay (elektrik dış kavisteki 5 m sınırda yoğun, sınır = gerçek menzil),
## yalnız gerçek isabet alan hedeflerde kısa yatay kesik çizgileri.

const ID := "raigyaku_suihei"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const I := preload("res://scripts/combat/fx/lib/inton_lib.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var d: Vector3 = pj.fwd(c, t)
	if not v.is_empty():
		_onkol(pj, c, v)
	var cw: WeakRef = weakref(c)
	pj.after(0.3, func():
		var c2 = cw.get_ref()
		if c2 == null or not pj.live(c2):
			return
		pj.anim(c2, "slash_a", 1.6)
		var at: Vector3 = c2.global_position + Vector3.UP * 1.3
		if not v.is_empty():
			_yay(v, at, d)
		pj.shake(0.4)
		var hs: Array = Combat.hit_zone(c2, c2.global_position, d, 5.0, 160.0, 2.0, pj.inf(c2, ID, 1.8, {"knock": 14.0, "kind": "heavy", "element": "raiton", "stun": 1.0, "dir": d}))
		if not v.is_empty():
			for e in hs:
				if e is Node3D:
					_kesik(v, c2, e)
		var g: Vector3 = pj.gp(c2.global_position)
		if c2.global_position.y - g.y < 1.5:
			O.YI.ekle(g, 5.0, O.YI.RUZGAR, 0.6, Vector3.ZERO, 0.9))
	Sfx.play("chidori", c.global_position, 1.0)


## Önkol yükü: dirsek (RightForeArm) → bilek (RightHand) arasında her karede; arka omuzdan yük alırken kısık, salınımda (0.3 sn) tam güç
static func _onkol(pj, c: Node3D, v: Dictionary) -> void:
	var dr = pj.bone_attach(c, "RightForeArm")
	var bl = pj.bone_attach(c, "RightHand")
	if dr == null or bl == null:
		for b in [dr, bl]:
			if b:
				b.queue_free()
		return
	var k := O.mi(v, "kol", O.simsek("A"), {"titre": 0.02, "sik": 22.0})
	O.sahne().add_child(k)
	var dw: WeakRef = weakref(dr)
	var bw: WeakRef = weakref(bl)
	O.surec(k, 0.7, func(x: float):
		var dn = dw.get_ref()
		var bn = bw.get_ref()
		if dn == null or bn == null or not is_instance_valid(dn) or not is_instance_valid(bn) or not dn.is_inside_tree() or not bn.is_inside_tree():
			k.visible = false
			return
		var a: Vector3 = dn.global_position
		var b: Vector3 = bn.global_position
		var L := maxf(0.1, a.distance_to(b))
		var z := (a - b) / L
		var up := Vector3.UP if absf(z.y) < 0.95 else Vector3.RIGHT
		var bs := Basis.looking_at(-z, up)
		var guc := clampf(x / 0.3, 0.0, 1.0)
		k.global_transform = Transform3D(bs * Basis.from_scale(Vector3(1.0 + 0.6 * guc, 1.0 + 0.6 * guc, L)), a)
		k.set_instance_shader_parameter("yuru", 0.2 + guc * 1.0)
		k.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.25, 0.0, 1.0)))
	pj.free_after(0.75, dr)
	pj.free_after(0.75, bl)


## Biçme yayı: 0.08 sn'de soldan sağa açılır, 0.35 sn'de içten dışa söner (dış kavis en son)
static func _yay(_v: Dictionary, at: Vector3, d: Vector3) -> void:
	var pj = LazyFx.g("PathJutsu").get_pinst()
	var UP := Vector3.UP
	var sg := d.cross(UP).normalized()
	const PAL := [Color("244F9B"), Color("54B6FF"), Color("E1FAFF")]
	var yol := func(u: float, rr: float, geri: float, dal: float) -> Array:               # ön uç soldan sağa koşar, kuyruk arkadan toplanır
		var on := 1.0 - pow(1.0 - clampf(u / 0.30, 0.0, 1.0), 2.0)
		var ar := smoothstep(0.30, 1.0, u)
		var P := []
		for i in 26:
			var s := i / 25.0
			var a := lerpf(-1.40 + 2.2 * ar, -1.40 + 2.8 * on, s) - geri
			P.append(at + (d * cos(a) + sg * sin(a)) * (rr + 0.45 * u) + UP * (0.16 * sin(a * 1.3) + dal * sin(s * 31.0 + floorf(u * 14.0) * 2.3)))
		return P
	var son := func(u: float, s: float) -> float: return (1.0 - smoothstep(0.55, 1.0, u)) * smoothstep(0.0, 0.25, s)
	I.serit(pj, 0.42, 0.34, PAL, func(u: float) -> Array: return yol.call(u, 3.5, 0.0, 0.0), {"incel": 1.0, "sa": son})      # önkolun ince ana yayı
	var EM: Material = LazyFx.g("MurekkepV2")._elek_m()
	for k in 3:                                                                          # elektrik dış kaviste yoğun: 4.4-5 m sınırında kırık teller
		var x: MeshInstance3D = I.serit(pj, 0.46 + 0.05 * k, 0.62 - 0.10 * k, PAL, func(u: float) -> Array: return yol.call(u, 4.05 + 0.38 * k, 0.10 * k, 0.05 + 0.03 * k), {"incel": 0.8, "sa": son})
		x.material_override = EM
	for k in 7:                                                                          # yayın ucu geçtikçe dışa çatallanan kısa kollar
		var a := -1.15 + 0.38 * k
		pj.after(0.02 + 0.016 * k, func():
			var o := at + (d * cos(a) + sg * sin(a)) * 4.3
			var yn := (d * cos(a + 0.5) + sg * sin(a + 0.5) + UP * (0.55 if k % 2 == 0 else -0.45)).normalized()
			var q: MeshInstance3D = I.serit(pj, 0.20, 0.34, PAL, func(u: float) -> Array:
				var P := []
				for i in 8:
					var s := i / 7.0
					P.append(o + yn * 1.15 * s * minf(1.0, u * 5.0) + UP * 0.12 * sin(i * 2.4 + k) * s)
				return P, {"incel": 0.9, "sa": func(u: float, _s: float) -> float: return 1.0 - u * u})
			q.material_override = EM)
	var l := O.isik(O.sahne(), 5.0, 9.0)
	if l:
		l.global_position = at + d * 2.5
		var tw: Tween = l.create_tween()
		tw.tween_property(l, "light_energy", 0.0, 0.25)
		tw.tween_callback(l.queue_free)


## Gerçek isabet: hedefin göğsünde yaya teğet kısa yatay çizgiler (ayrı açılır, ana yaydan bağımsız söner) + kıvılcım
static func _kesik(v: Dictionary, c: Node3D, e: Node3D) -> void:
	var boy := float(e.get("height")) if e.get("height") != null else 1.75
	var p := e.global_position + Vector3.UP * boy * 0.6
	var r := Vector3(p.x - c.global_position.x, 0.0, p.z - c.global_position.z)
	r = r.normalized() if r.length() > 0.1 else Vector3.FORWARD
	var ks := O.mi(v, "kesik", O.simsek("A"), {"titre": 0.02, "sik": 26.0, "yuru": 0.0})
	O.sahne().add_child(ks)
	ks.global_position = p - r * 0.3
	ks.global_basis = Basis.looking_at(r, Vector3.UP)
	O.surec(ks, 0.4, func(x: float):
		ks.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 1.05)
		ks.scale = Vector3(1.0 + 0.4 * x, 1, 1)
		ks.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.28, 0.0, 1.0)))
	if O.kamera_uzak(p) < 30.0:
		var k := O.kivilcim(8, 0.15, r, 60.0, 3.0, 7.0, ["CBF9FF", "4FAFFF"])
		O.sahne().add_child(k)
		k.global_position = p
		k.get_tree().create_timer(0.6).timeout.connect(k.queue_free)
