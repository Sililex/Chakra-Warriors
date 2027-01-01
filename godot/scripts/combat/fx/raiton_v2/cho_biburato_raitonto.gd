extends RefCounted
## Chō Biburāto Raitontō v2 (Raiton rehberi kart 044): yüksek titreşimli çoklu kılıç dizisi. Palet J (silah).
## Oynanış eskisiyle birebir (raiton_g13.cho_biburato_raitonto): menzil 7, atılma (_jump_at ileri 10, hedef yoksa 3), meşguliyet 1.0,
## dört vuruş 0.15 + k*0.17 sn (slash_a / slash_b / slash_a / slash_c, hız 2.0), vuruş noktası göğüs + ileri 1.0 → küre at+d*0.6 r 1.8,
## hasar 0.5 (vuruş 4 + 2k, ağır, raiton), isabette sarsıntı 0.25.
## Görsel: plan/blender/raiton/v2/cho_biburato_raitonto.py → data/fx_cho_biburato_raitonto.bin.
## Elde tutulan gerçek silah(lar)ın kesici kenarına yakın ikinci ince ışık çizgisi (titreşim yalnız çizgide, bilek titremez);
## kesik yayları dönüşümlü sağ / sol açılır (tek parlak daire olmaz); isabette kısa metalik yıldızlar farklı yüksekliklerde.

const ID := "cho_biburato_raitonto"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 7.0)
	var d: Vector3 = pj._jump_at(c, tt, 0.0, 10.0 if tt else 3.0)
	pj.busy(c, 1.0)
	var vs := sqrt(maxf(1.0, VFX.yog))
	_kenarlar(pj, c, v, 1.0)
	Sfx.play("chidori", c.global_position, 1.6, 0.45)
	var hb := {"c": c}
	for k in 4:
		pj.after(0.15 + k * 0.17, func():
			var cc = hb["c"]
			if not pj.live(cc):
				return
			pj.anim(cc, ["slash_a", "slash_b", "slash_a", "slash_c"][k], 2.0)
			var at: Vector3 = cc.global_position + Vector3.UP * 1.1 + d * 1.0
			_yay(v, cc, at, d, k, vs)
			var hs = pj.hit(cc, at + d * 0.6, 1.8, pj.inf(cc, ID, 0.5, {"knock": 4.0 + k * 2.0, "kind": "heavy", "element": "raiton"}))
			if not hs.is_empty() and is_instance_valid(hs[0]):
				var h0: Node3D = hs[0]
				var boy := float(h0.get("height")) if h0.get("height") != null else 1.8
				_yildiz(v, h0.global_position + Vector3.UP * boy * [0.75, 0.45, 0.9, 0.6][k] - d * 0.3, d, vs, k)
				pj.shake(0.25)
			Sfx.play("clink", at, 1.2)
			Sfx.play("swing_sword", at, 1.3 + 0.1 * k, 0.5))


## Elde tutulan silahların kesici kenarına ince ışık çizgisi (gerçek silah düğümünün en uzun ekseni boyunca); silah yoksa sağ el kemiği
static func _kenarlar(pj, c: Node3D, v: Dictionary, sn: float) -> void:
	var m = c.get("model")
	var konan := 0
	if m != null and is_instance_valid(m) and m.get("weapons") != null:
		for w in m.weapons:
			var n = w.get("node")
			if n == null or not is_instance_valid(n) or not (n is Node3D) or String(w.get("kind", "")) in ["back", "pouch", "worn"]:
				continue
			var ab := _aabb(n)
			if ab.size.length() < 0.3:
				continue
			var ek := 0
			for i in 3:
				if ab.size[i] > ab.size[ek]:
					ek = i
			var ax := Vector3.ZERO
			ax[ek] = 1.0
			var L: float = ab.size[ek]
			var kok: Vector3 = ab.get_center() - ax * L * 0.5
			var yan := 1 if ek != 0 else 2
			kok[yan] += ab.size[yan] * 0.3
			_cizgi(v, n, kok, ax, L, sn)
			konan += 1
			if konan >= 2:
				break
	if konan == 0:
		var ba = pj.bone_attach(c, "RightHand")
		if ba:
			_cizgi(v, ba, Vector3.ZERO, Vector3.UP, 0.95, sn)
			pj.free_after(sn + 0.1, ba)


static func _aabb(n: Node3D) -> AABB:
	var ab := AABB()
	var ilk := true
	for ch in n.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = ch
		if mi.mesh == null:
			continue
		var tr := n.global_transform.affine_inverse() * mi.global_transform
		var a := tr * mi.mesh.get_aabb()
		ab = a if ilk else ab.merge(a)
		ilk = false
	if n is MeshInstance3D and (n as MeshInstance3D).mesh:
		var a2 := (n as MeshInstance3D).mesh.get_aabb()
		ab = a2 if ilk else ab.merge(a2)
	return ab


## Kenar çizgisi: kökten uca yanar (0.08 sn), çizgi kendi içinde titrer, süre sonunda söner
static func _cizgi(v: Dictionary, ana: Node3D, kok: Vector3, ax: Vector3, L: float, sn: float) -> void:
	var cz := O.mi(v, "kenar", O.simsek("J", 1.8), {"titre": 0.012, "sik": 45.0, "yuru": 0.0})
	ana.add_child(cz)
	var up := Vector3.UP if absf(ax.y) < 0.95 else Vector3.RIGHT
	cz.transform = Transform3D(Basis.looking_at(ax, up).scaled(Vector3(1.0, 1.0, L)), kok)
	O.surec(cz, sn, func(x: float):
		cz.set_instance_shader_parameter("yuru", clampf(x / 0.08, 0.0, 1.0) * 1.05)
		cz.set_instance_shader_parameter("guc", 0.85 + 0.15 * sin(x * 90.0))
		cz.set_instance_shader_parameter("sonum", clampf((x - sn + 0.12) / 0.12, 0.0, 1.0)))


## Kesik yayı: dönüşümlü sağdan / soldan süpürülür (yuru), eğimi her vuruşta farklı; 0.22 sn'de söner
static func _yay(v: Dictionary, c: Node3D, at: Vector3, d: Vector3, k: int, vs: float) -> void:
	var y := O.mi(v, "kavis" if k % 2 == 0 else "kavis2", O.simsek("J", 1.7), {"titre": 0.015, "sik": 30.0, "yuru": 0.0})
	O.sahne().add_child(y)
	var dd := Vector3(d.x, 0, d.z).normalized() if Vector3(d.x, 0, d.z).length() > 0.1 else Vector3.FORWARD
	var b := Basis.looking_at(dd, Vector3.UP)
	b = b.rotated(dd, [0.6, -0.55, 0.3, -0.05][k])
	var ayna := -1.0 if k % 2 == 1 else 1.0
	y.global_transform = Transform3D(b.scaled(Vector3(ayna, 1, 1) * vs), at - dd * 0.7 + Vector3.UP * [0.1, -0.05, 0.2, 0.0][k])
	O.surec(y, 0.24, func(x: float):
		y.set_instance_shader_parameter("yuru", clampf(x / 0.07, 0.0, 1.0) * 1.05)
		y.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.16, 0.0, 1.0)))


## Metalik yıldız: kısa açılır, döner, söner (her vuruş kendi yüksekliğinde)
static func _yildiz(v: Dictionary, p: Vector3, d: Vector3, vs: float, k: int) -> void:
	var y := O.mi(v, "yildiz", O.simsek("J", 2.0), {"titre": 0.0, "sik": 10.0})
	O.sahne().add_child(y)
	var n := -d.normalized() if d.length() > 0.1 else Vector3.BACK
	var yan := n.cross(Vector3.UP).normalized() if absf(n.y) < 0.95 else Vector3.RIGHT
	y.global_transform = Transform3D(Basis(yan, n.cross(yan), n).orthonormalized().rotated(n, k * 0.7), p)
	O.surec(y, 0.18, func(x: float):
		var a := clampf(x / 0.035, 0.0, 1.0)
		y.scale = Vector3.ONE * vs * (0.3 + 0.7 * a) * (1.0 - 0.5 * clampf((x - 0.06) / 0.12, 0.0, 1.0))
		y.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.1, 0.0, 1.0)))
	if O.kamera_uzak(p) < 30.0:
		var kv := O.kivilcim(5, 0.05, n, 70.0, 3.0, 6.0, ["EDFAFF", "6AD4FF"])
		O.sahne().add_child(kv)
		kv.global_position = p
		kv.get_tree().create_timer(0.5).timeout.connect(kv.queue_free)
