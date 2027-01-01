extends RefCounted
## Shī Fō (C4 Karura) v2 (Doton rehberi kart 079, palet K): gözden kaybolan ince kil zerreleri; soluyanın bedeni içten patlar.
## Oynanış eskisiyle birebir (bakuton_fx_a.shi_fo): meşguliyet 1.4, hedef 26 m; dev kopya 5 m önde zeminde 0.4 sn'de büyür (geri yaylanan),
## 0.7 sn'de dağılmaya başlar, 1.25 sn'de biter. 1.2 sn'de hedef noktasının (hedef yoksa kopyanın 10 m önü) 9 m içindeki her düşmana
## hasar 3.0, savurma 0, ağır, kanama 6, duraksama 0.1 (büyük patlama YOK). "smoke" sesi.
## Görsel (kanon C4 Karura mekaniği): dev, kullananın KENDİ bedeninin o anki pozundan kopyasıdır (renkleriyle); büyür, karnı balon gibi şişer, titrer,
## Katsu'da bir anda dağılır; gövdeden kopan zerreler gözle zor görülen ince toz olarak hedefe akar ve yolda küçülerek kaybolur.
## Etkide: kurbanın bedeninden gri pullar kopar, gövdesinin içinde art arda minik sıcak çakmalar (iri mermi / büyük patlama yok).

const ID := "shi_fo"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const SOLUK := ["FBF8EE", "E6DCC4", "A8977A"]
const DEV := 4.5                                                                             # kullananın ~4.5 katı


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.4)
	var tt = pj.tg(c, t, 26.0)
	var at: Vector3 = pj.gp(c.global_position + c.face_dir() * 5.0)
	var giant := Node3D.new()
	O.sahne().add_child(giant)
	var kop := _karura(c, giant)                                                    # kullananın kendisi: dev kil kopya
	giant.global_position = at
	giant.look_at(at - c.face_dir(), Vector3.UP)                                     # model önü +Z: kullananla aynı yöne bakar
	giant.scale = Vector3.ONE * 0.05
	var goal: Vector3 = pj.gp(tt.global_position if tt else at + c.face_dir() * 10.0)
	var tw := giant.create_tween()
	tw.tween_property(giant, "scale", Vector3.ONE * DEV, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_method(func(x: float):                                                  # karın balon gibi şişer, dev titrer
		for e in kop:
			if is_instance_valid(e) and (e as MeshInstance3D).mesh.get_blend_shape_count() > 0:
				(e as MeshInstance3D).set_blend_shape_value(0, x * x)
		var tit := 0.04 * x * sin(x * 40.0)
		giant.scale = Vector3(DEV * (1.0 + 0.10 * x + tit), DEV * (1.0 + 0.04 * x), DEV * (1.0 + 0.10 * x - tit)), 0.0, 1.0, 0.6)
	tw.tween_callback(func(): _dagil(giant, at, goal))
	pj.after(1.5, func():
		if not pj.live(c):
			return
		for e in pj.enemies_near(c, goal, 9.0):
			if not is_instance_valid(e) or e.is_dead():
				continue
			_icten(e)
			e.take_hit(pj.inf(c, ID, 3.0, {"knock": 0.0, "kind": "heavy", "element": "bakuton", "bleed": 6.0, "hitstop": 0.1})))
	Sfx.play("smoke", at, 0.6)


## Karura (kullananın kendisinin dev kopyası, renkleriyle): kullananın o anki pozu donmuş bedenleri, kendi malzemeleriyle;
## her parçaya karnı balon gibi şişiren bir biçim anahtarı eklenir ("sis", 0..1).
static func _karura(c: Node3D, root: Node3D) -> Array:
	var out := []
	var m = c.get("model")
	if m == null or not is_instance_valid(m):
		return out
	var ters: Transform3D = (m as Node3D).global_transform.affine_inverse()
	for x in (m as Node).find_children("*", "MeshInstance3D", true, false):
		var src := x as MeshInstance3D
		if src.mesh == null or not src.is_visible_in_tree() or src.mesh is QuadMesh or src.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY or String(src.name) == "UzakYuz":
			continue
		var ms: Mesh = src.mesh
		if src.skin != null or src.get_node_or_null(src.skeleton) is Skeleton3D:
			var b = src.bake_mesh_from_current_skeleton_pose()
			if b == null:
				continue
			ms = b
		var xf: Transform3D = ters * src.global_transform
		var e := MeshInstance3D.new()
		e.mesh = _sisir(ms, xf, src)
		root.add_child(e)
		e.transform = xf
		out.append(e)
	return out


## Biçim anahtarı: model uzayında (ayak 0, yukarı +y) karın hizasındaki köşeler gövde ekseninden dışa itilir, gerisi hafifçe kabarır
static func _sisir(ms: Mesh, xf: Transform3D, src: MeshInstance3D) -> Mesh:
	var am := ArrayMesh.new()
	am.blend_shape_mode = Mesh.BLEND_SHAPE_MODE_NORMALIZED
	am.add_blend_shape("sis")
	var bi: Basis = xf.basis.inverse()
	for i in ms.get_surface_count():
		var arr: Array = ms.surface_get_arrays(i)
		if arr.is_empty() or arr[Mesh.ARRAY_VERTEX] == null or ms.surface_get_primitive_type(i) != Mesh.PRIMITIVE_TRIANGLES:
			continue
		arr[Mesh.ARRAY_BONES] = null
		arr[Mesh.ARRAY_WEIGHTS] = null
		arr[Mesh.ARRAY_TANGENT] = null                                                    # biçim anahtarıyla uyumlu kalsın (toon boyada teğet yok)
		var fmt: int = ms.surface_get_format(i)
		var ozel := 0                                                                      # kendi veri kanalları (boya bunları okuyabilir) aynı biçimde kalır
		for k in 4:
			ozel |= Mesh.ARRAY_FORMAT_CUSTOM_MASK << (Mesh.ARRAY_FORMAT_CUSTOM_BASE + k * Mesh.ARRAY_FORMAT_CUSTOM_BITS)
		var V: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var N: PackedVector3Array = arr[Mesh.ARRAY_NORMAL] if arr[Mesh.ARRAY_NORMAL] != null else PackedVector3Array()
		var V2 := PackedVector3Array(V)
		for j in V.size():
			var p: Vector3 = xf * V[j]
			var gob := exp(-pow((p.y - 1.0) / 0.40, 2.0))                                # karın (1 m)
			var yat := Vector3(p.x, 0.0, p.z + 0.05)
			var dis: Vector3 = bi * (yat.normalized() if yat.length() > 0.01 else Vector3.FORWARD)
			var nr: Vector3 = N[j] if j < N.size() else Vector3.ZERO
			V2[j] = V[j] + dis * 0.55 * gob + nr * 0.05
		var bs := []
		bs.resize(Mesh.ARRAY_MAX)
		bs[Mesh.ARRAY_VERTEX] = V2
		bs[Mesh.ARRAY_NORMAL] = arr[Mesh.ARRAY_NORMAL]
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [bs], {}, fmt & ozel)
		am.surface_set_material(am.get_surface_count() - 1, src.get_active_material(i))
	return am


## Patlayış (Katsu): dev bir anda dağılır, gövdesinden çıkan gözle zor görülen kil zerreleri bulut olup hedefe akar, yolda incelir
static func _dagil(giant: Node3D, at: Vector3, goal: Vector3) -> void:
	if not is_instance_valid(giant):
		return
	giant.visible = false
	giant.get_tree().create_timer(0.1).timeout.connect(giant.queue_free)
	Sfx.play("pop", at + Vector3.UP * 4.0, 0.5, 0.8)
	var d := goal - at
	var uz := d.length()
	var yon := (d.normalized() if uz > 0.5 else Vector3.FORWARD) + Vector3.UP * 0.12
	var uzak := O.kamera_uzak(at)
	if uzak > 90.0:
		return
	for k in 2:
		var p := O.toz(140 if k == 0 else 90, 1.6 if k == 0 else 2.4, yon.normalized(), 18.0 if k == 0 else 35.0,
			clampf(uz / 1.0, 3.0, 22.0) * 0.8, clampf(uz / 1.0, 3.0, 22.0) * 1.15, ["FFFDF6", "E9E4D8"], false, 1.15)
		var pm := p.process_material as ParticleProcessMaterial
		pm.gravity = Vector3(0, -0.4, 0)
		pm.damping_min = 0.2
		pm.damping_max = 0.6
		pm.scale_min = 0.12
		pm.scale_max = 0.28
		pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		pm.emission_box_extents = Vector3(2.2, 3.5, 0.8)
		var cv := Curve.new()
		cv.add_point(Vector2(0, 1))
		cv.add_point(Vector2(0.6, 0.6))
		cv.add_point(Vector2(1, 0))
		var ct := CurveTexture.new()
		ct.curve = cv
		pm.scale_curve = ct
		O.sahne().add_child(p)
		p.global_position = at + Vector3.UP * (4.5 if k == 0 else 3.0)
		p.emitting = true
		var tw := p.create_tween()
		tw.tween_interval(0.45)
		tw.tween_callback(func(): p.emitting = false)
		tw.tween_interval(1.4)
		tw.tween_callback(p.queue_free)
	Sfx.play("wind", at, 1.6, 0.35)


## Kurbanın içinden: gri pullar kopar, gövdede art arda minik sıcak çakmalar (büyük patlama yok)
static func _icten(e: Node3D) -> void:
	var base := e.global_position
	if O.kamera_uzak(base) > 60.0:
		return
	var pul := O.toz(20, 0.45, Vector3.UP, 180.0, 1.5, 5.0, ["9E9A98", "6A6766"], true, 1.3)
	(pul.process_material as ParticleProcessMaterial).gravity = Vector3(0, -2.5, 0)
	O.sahne().add_child(pul)
	pul.global_position = base + Vector3.UP * 1.0
	pul.emitting = true
	pul.get_tree().create_timer(1.6).timeout.connect(pul.queue_free)
	for j in 5:
		var q := base + Vector3(randf_range(-0.3, 0.3), randf_range(0.3, 1.6), randf_range(-0.3, 0.3))
		e.get_tree().create_timer(j * 0.06).timeout.connect(func():
			var ck := O.toz(6, 0.05, Vector3.UP, 180.0, 2.0, 5.0, ["FFF4D0", "FFB860"], true, 0.3)
			(ck.process_material as ParticleProcessMaterial).scale_min = 0.25
			(ck.process_material as ParticleProcessMaterial).scale_max = 0.5
			O.sahne().add_child(ck)
			ck.global_position = q
			ck.emitting = true
			ck.get_tree().create_timer(0.5).timeout.connect(ck.queue_free)
			Sfx.play("pop", q, 2.2, 0.25))
