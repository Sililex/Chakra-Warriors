extends RefCounted
## Suiton: Gōshokuzame v2 (Suiton rehberi kart 004): farklı derinliklerde avlanan küçük köpekbalığı sürüsü.
## Oynanış eskisiyle birebir (SuitonFXE.hoshigaki_same, PathJutsu yolu): 30 m içindeki düşmanlar (hedef başa), 7 avcı; her biri
## sıradaki düşmanı kovalar; yön nişan × (k-3)·0.28 rad; çıkış yapanın 1.2 m üstü + yön; hız 22, ömür 3.0, takip (atış yardımcısının 3.0),
## hasar çarpanı 0.5, itme 8, ağır. Eski el kılıcı görüntüsü yok (kartta yok; sürü kendi modelinden doğar).
## Görsel: plan/blender/suiton/v2/hoshigaki_same.py → data/fx_hoshigaki_same.bin. İnce gövde, orak sırt yüzgeci, hilal kuyruk.
## Her avcı farklı derinlikte yüzer (yalnız görüntü kayar; vuruş merkezi aynı), kuyruk S çizer, dönüşte gövde yola bükülür; dıştaki avcının
## köpük izi dönüşte genişler. Temasta burundan çözülür; ıskalayanın sırt yüzgeci bir süre suyun üstünde kalıp batar.

const ID := "hoshigaki_same"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const DERIN := [0.0, 0.38, -0.32, 0.22, -0.2, 0.5, -0.45]

static var _m: ShaderMaterial = null

const EK_UNI := """
instance uniform float yuz = 0.0;
instance uniform float yuz_g = 0.11;
instance uniform float bukum = 0.0;
"""
const EK_VTX := """
	float s_ = max(VERTEX.z + 0.3, 0.0);
	float w_ = s_ / 1.6;
	VERTEX.x += yuz_g * w_ * w_ * sin(yuz - s_ * 3.5) + bukum * s_ * s_;
"""


static func _mat() -> ShaderMaterial:
	if _m == null:
		var taban := O.su("D")
		var kod: String = O.SU_SH.replace("varying vec4 vc;", "varying vec4 vc;\n" + EK_UNI)
		kod = kod.replace("\tVERTEX += NORMAL * n * dalga * (0.3 + vc.r);", "\tVERTEX += NORMAL * n * dalga * (0.3 + vc.r);\n" + EK_VTX)
		var sh := Shader.new()
		sh.code = Game.sh(kod)
		_m = ShaderMaterial.new()
		_m.shader = sh
		for k in O.UNI:
			_m.set_shader_parameter(k, taban.get_shader_parameter(k))
	return _m


## Hazırlık: açılan parmakların yönünde yedi ayrı sırt yüzgeci havada belirir
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tut := {"c": weakref(c)}
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var yz: Array = []
	for k in 7:
		var y := O.mi(v, "yuzgec", O.su("D"), {"dalga": 0.02, "akis": 2.0, "sonum": 1.0})
		kok.add_child(y)
		yz.append(y)
	O.surec(kok, rt + 0.1, func(x: float):
		var cc: Node3D = (tut["c"] as WeakRef).get_ref()
		if cc == null:
			kok.visible = false
			return
		var f: Vector3 = cc.face_dir()
		for k in 7:
			var d := f.rotated(Vector3.UP, (k - 3) * 0.28)
			var y: MeshInstance3D = yz[k]
			var u := clampf((x - k * 0.025) / maxf(rt * 0.7, 0.05), 0.0, 1.0)
			y.global_position = cc.global_position + Vector3.UP * (1.0 + DERIN[k] * 0.5) + d * (0.6 + 0.5 * u)
			y.global_basis = Basis.looking_at(d, Vector3.UP).scaled(Vector3(0.9, maxf(0.05, u), 0.9))
			y.set_instance_shader_parameter("sonum", 1.0 - u if x < rt else clampf((x - rt) / 0.1, 0.0, 1.0)))
	Sfx.play("water", c.global_position, 1.3, 0.35)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	# --- oynanış (eski kayıttan birebir)
	var list = pj.enemies_near(c, c.global_position, 30.0)
	var tt = pj.tg(c, t, 30.0)
	if tt and not tt in list:
		list.push_front(tt)
	var uzak := O.kamera_uzak(c.global_position)
	for k in 7:
		var target = list[k % list.size()] if not list.is_empty() else null
		var d = (Jutsu._aim(c, t)).rotated(Vector3.UP, (k - 3) * 0.28)
		var sk := Node3D.new()
		var pr = pj.shot(c, c.global_position + Vector3.UP * 1.2 + d, d, 22.0, sk, pj.inf(c, "hoshigaki_same", 0.5, {"knock": 8.0, "kind": "heavy"}), target, false, 3.0)
		if v.is_empty():
			continue
		var b := O.mi(v, "balik", _mat(), {"dalga": 0.02, "akis": 2.5, "yuz_g": 0.11})
		b.name = "b"
		b.position = Vector3(0.12 * (k - 3) * 0.3, DERIN[k], 0)
		sk.add_child(b)
		sk.scale = Vector3.ONE * 0.3   # yapanın önünden çıkarken büyür
		var stw := sk.create_tween()
		stw.tween_property(sk, "scale", Vector3.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		if uzak < 30.0 and k % 2 == 0:
			var dm := O.damla(8, 0.12, Vector3(0, 0.4, 1), 35.0, 0.5, 1.8, ["C3F4FA", "258BAA"], false)
			dm.position = Vector3(0, DERIN[k], 0.7)
			pr.add_child(dm)
		var ck := {"t": randf() * 3.0, "yon": Vector3.ZERO, "buk": 0.0, "iz": 0.0, "dis": absf(k - 3) / 3.0}
		pr.on_tick = func(p, dt: float) -> void:
			ck["t"] += dt
			var hz: float = p.vel.length()
			var f := Vector3(p.vel.x, 0, p.vel.z).normalized()
			var w := 0.0
			if ck["yon"] != Vector3.ZERO and dt > 0.0:
				w = (ck["yon"] as Vector3).signed_angle_to(f, Vector3.UP) / dt
			ck["yon"] = f
			ck["buk"] = lerpf(ck["buk"], clampf(-0.5 * w / maxf(hz, 1.0), -0.2, 0.2), minf(1.0, dt * 10.0))
			b.set_instance_shader_parameter("yuz", ck["t"] * 13.0)
			b.set_instance_shader_parameter("bukum", ck["buk"])
			b.position.y = DERIN[k] + sin(ck["t"] * 2.5) * 0.08
			ck["iz"] += dt
			if ck["iz"] > 0.08 and O.kamera_uzak(p.global_position) < 35.0:
				ck["iz"] = 0.0
				var iz := O.mi(v, "iz", O.su("D"), {"dalga": 0.02, "akis": -2.5})
				O.sahne().add_child(iz)
				var gen: float = 1.0 + absf(float(ck["buk"])) * 6.0 * (0.4 + float(ck["dis"]))   # dıştaki avcı dönüşte daha geniş iz
				iz.global_transform = Transform3D(p.global_basis.orthonormalized().scaled(Vector3(gen, 1, 1)), b.global_position + p.global_basis.z * 0.85)
				var y0: Vector3 = iz.global_position
				O.surec(iz, 0.35, func(x: float):
					iz.global_position = y0 + Vector3.DOWN * x * 0.5
					iz.set_instance_shader_parameter("sonum", clampf(x / 0.35, 0.0, 1.0)))
		pr.on_hit = func(pos: Vector3, h: Node3D) -> void:
			_temas(v, sk, pos, d, h != null)
	Sfx.play("water", c.global_position, 0.8)


## Temas: avcı burnundan çözülür (isabet); ıskalayanın sırt yüzgeci kalır, yavaşça batar; burun önünde küçük taç
static func _temas(v: Dictionary, sk: Node3D, pos: Vector3, d: Vector3, vurdu: bool) -> void:
	Sfx.play("water", pos, 1.2 + randf() * 0.3, 0.7)
	if not is_instance_valid(sk) or not sk.is_inside_tree():
		return
	var sc := O.sahne()
	var gt := sk.global_transform
	sk.get_parent().remove_child(sk)
	sc.add_child(sk)
	sk.global_transform = gt
	var b: MeshInstance3D = sk.get_node_or_null("b")
	var p0 := sk.global_position
	var sure := 0.45 if vurdu else 1.5
	O.surec(sk, sure, func(x: float):
		if b == null:
			return
		if vurdu:
			b.set_instance_shader_parameter("sonum", clampf(x / 0.4, 0.0, 1.0))
		else:   # gövde gider (A < 0.6), yüzgeç kalır; sonra batarak çözülür
			b.set_instance_shader_parameter("sonum", minf(0.6, x / 0.2) + clampf((x - 0.9) / 0.6, 0.0, 1.0) * 0.4)
			sk.global_position = p0 + Vector3.DOWN * maxf(0.0, x - 0.4) * 0.8 + d * minf(x, 0.3) * 4.0)
	if not vurdu:
		return
	var ts := O.mi(v, "isir", O.su("D"), {"dalga": 0.02, "akis": 2.0})
	sc.add_child(ts)
	var yan := d.cross(Vector3.UP).normalized() if absf(d.y) < 0.95 else Vector3.RIGHT
	var n := -d.normalized()
	var tb := Basis(yan, n, yan.cross(n))
	O.surec(ts, 0.45, func(x: float):
		var s := 1.2 * (0.3 + 0.7 * pow(clampf(x / 0.12, 0.0, 1.0), 0.6))
		ts.global_transform = Transform3D(tb.scaled(Vector3(s, s, s)), pos)
		ts.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.3, 0.0, 1.0)))
	if O.kamera_uzak(pos) < 35.0:
		var dm := O.damla(10, 0.25, n + Vector3.UP * 0.4, 60.0, 2.5, 6.0)
		sc.add_child(dm)
		dm.global_position = pos
		dm.emitting = true
		dm.get_tree().create_timer(1.0).timeout.connect(dm.queue_free)
	var yer := Game.jutsu_floor_at(pos)
	if pos.y - yer.y < 2.0:
		O.YI.ekle(yer, 1.2, O.YI.SU, 4.0, d, 0.6)
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v["t"] as Dictionary).get("islak")
		dc.size = Vector3(1.8, 1.5, 1.8)
		dc.cull_mask = 0xFFFFF
		sc.add_child(dc)
		dc.global_position = yer + Vector3.UP * 0.3
		var tw := dc.create_tween()
		tw.tween_interval(3.0)
		tw.tween_property(dc, "modulate:a", 0.0, 1.5)
		tw.tween_callback(dc.queue_free)
