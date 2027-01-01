extends RefCounted
## Mujin Meisai v2 (Suiton rehberi kart 016): arka plana doğru kaybolan kırık silüet.
## Oynanış eskisiyle birebir (suiton_g17.mujin_meisai): süre 8 + rütbe × 2, gizlilik bufu, 30 m içindeki düşmanlar süre/2 iz kaybeder,
## görünmezlik en çok 4 sn; beden 0.35 sn sonra 0.5 sn'de saydamlaşıp gizlenir, sonra 0.45 sn'de geri gelir.
## Görsel: plan/blender/suiton/v2/mujin_meisai.py → data/fx_mujin_meisai.bin. Bedeni ince kırık su zarı dilimleri sarar, üstten (saç,
## parmak uçları) çözülür; yakında küçük bir kırılma. Gizliyken dışarıda iz / halka / yansıma kalmaz. Dönüşte güncel konumda
## iki ince kırılma çizgisi birleşir.

const ID := "mujin_meisai"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _gorunus(m: Node) -> Array:
	var o := []
	var st := [m]
	while not st.is_empty():
		var n = st.pop_back()
		if n is GeometryInstance3D:
			o.append(n)
		st.append_array(n.get_children())
	return o


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	var d: Dictionary = Data.jutsu.get("mujin_meisai", {})
	if d.is_empty():
		return
	var tier = int(d.get("tier", 2))
	var dur = 8.0 + tier * 2.0
	Buffs.add("stealth_" + String(d.get("id", "")), dur, {"stealth": 1.0})
	for f in pj.get_tree().get_nodes_in_group("fighters"):
		if Combat.hostile(c, f) and f.global_position.distance_to(c.global_position) < 30 and f.has_method("lose_target"):
			f.lose_target(dur * 0.5)
	var hide_t := minf(dur, 4.0)
	Sfx.play("wind", c.global_position, 1.4, 0.35)   # tek soluk emiş
	_zar(v, c)
	var m = c.get("model")
	if not m:
		return
	var geos = _gorunus(m)
	var orig = {}
	for gi in geos:
		orig[gi.get_instance_id()] = gi.transparency
	var cw: WeakRef = weakref(c)
	var mw: WeakRef = weakref(m)
	var tw = m.create_tween()
	tw.tween_interval(0.35)
	tw.tween_method(func(x: float):
		for gi in geos:
			if is_instance_valid(gi):
				gi.transparency = lerpf(float(orig.get(gi.get_instance_id(), 0.0)), 1.0, x), 0.0, 1.0, 0.5).set_ease(Tween.EASE_IN)
	tw.tween_callback(func():
		var mm = mw.get_ref()
		if mm != null:
			mm.visible = false)
	pj.get_tree().create_timer(hide_t).timeout.connect(func():
		var cc = cw.get_ref()
		var mm = mw.get_ref()
		if cc != null and mm != null:
			mm.visible = true
			_cizgi(v, cc)
			var tb = mm.create_tween()
			tb.tween_method(func(x: float):
				for gi in geos:
					if is_instance_valid(gi):
						gi.transparency = lerpf(1.0, float(orig.get(gi.get_instance_id(), 0.0)), x), 0.0, 1.0, 0.45).set_ease(Tween.EASE_OUT))


## Gizlenme: kırık zar dilimleri bedene oturur (0-0.35), beden saydamlaşırken üstten çözülür (0.35-0.85); yakında küçük kırılma
static func _zar(v: Dictionary, c: Node3D) -> void:
	var kok := Node3D.new()
	c.add_child(kok)
	var boy := float(c.get("height")) if c.get("height") != null else 1.8
	kok.scale = Vector3.ONE * maxf(0.6, boy / 1.8)
	var z := O.mi(v, "zar", O.su("K", 0.7), {"akis": 0.6, "dalga": 0.01, "kopuk": 0.8, "sonum": 1.0})
	kok.add_child(z)
	var kr: MeshInstance3D = null
	if O.kamera_uzak(c.global_position) < 15.0:
		kr = MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(1.1, 2.0)
		kr.mesh = q
		kr.material_override = O.kirilma_mat()
		kr.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		kr.position = Vector3(0, 0.95, 0)
		kok.add_child(kr)
	O.surec(kok, 0.9, func(x: float):
		var gel := clampf(x / 0.3, 0.0, 1.0)
		var git := clampf((x - 0.35) / 0.5, 0.0, 1.0)
		z.set_instance_shader_parameter("sonum", maxf(1.0 - gel, git))
		z.scale = Vector3(1.25 - 0.25 * gel, 1.0, 1.25 - 0.25 * gel)
		z.rotation.y += 0.4 / 60.0
		if kr:
			kr.set_instance_shader_parameter("guc", 0.8 * sin(clampf(x / 0.9, 0.0, 1.0) * PI)))


## Geri dönüş: güncel konumda iki ince dikey kırılma çizgisi yanlardan gelip birleşir
static func _cizgi(v: Dictionary, c: Node3D) -> void:
	var kok := Node3D.new()
	c.add_child(kok)
	var cizler: Array = []
	for s in [-1.0, 1.0]:
		var m := O.mi(v, "cizgi", O.su("K", 0.3), {"akis": 0.0, "dalga": 0.0, "kopuk": 1.0})
		kok.add_child(m)
		cizler.append([m, s])
	Sfx.play("water", c.global_position, 1.7, 0.2)
	O.surec(kok, 0.45, func(x: float):
		var u := clampf(x / 0.3, 0.0, 1.0)
		u = u * u * (3.0 - 2.0 * u)
		for e in cizler:
			var m: MeshInstance3D = e[0]
			m.position = Vector3(float(e[1]) * 0.7 * (1.0 - u), 0.0, 0.0)
			m.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.15, 0.0, 1.0)))
