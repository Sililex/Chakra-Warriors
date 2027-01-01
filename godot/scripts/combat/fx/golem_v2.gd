extends RefCounted
## Doton: Gōremu no Jutsu v2: yontma taş bloklardan, eklemleri boşluklu golem (plan/blender/kuchiyose/yol_golem.py).
## Önce ayak tabanları, sonra kalça ve göğüs topraktan kalkar, eller yerden destek alır. Yürürken ağırlık basan yana kayar, kol ters
## yönde sallanır; ayak yere değerken topuktan parmağa toz çıkar. İki yumruk yere iner; dağılırken önce dizler çözülür.
## Yaşam, hız, hasar ClanConstruct'ın kendisinde (değişmedi); burası yalnız görünüş.

const I := preload("res://scripts/combat/fx/lib/inton_lib.gd")
const J := preload("res://scripts/combat/fx/jugo_v2.gd")
const K := preload("res://scripts/combat/fx/kuchi_fx.gd")
const Y := preload("res://scripts/combat/fx/yang_v2.gd")
const KP := preload("res://scripts/combat/fx/kapi_v2.gd")
const DL := preload("res://scripts/combat/fx/lib/doton_lib.gd")
const UP := Vector3.UP
const KALCA := 1.62      # kalça merkezi (m)

## Boyalı taş: köşe rengi R blok arası yarık, G yüzün tonu, B kırık kenar. Üst yüzlere çağrıldığı yerin toprağı oturur.
const TAS_SH := """
shader_type spatial;
render_mode diffuse_toon, specular_disabled;
uniform vec3 c0 : source_color = vec3(0.3);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.8);
uniform vec3 ust : source_color = vec3(0.4, 0.5, 0.3);
varying vec3 op;
varying vec3 wn;
varying vec4 vc;
""" + I.GUR + """
void vertex() { op = VERTEX; vc = COLOR; wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); }
void fragment() {
	float n = ivn(op * 3.2 + vc.g * 17.0), n2 = ivn(op * vec3(4.0, 11.0, 4.0) + 9.0);
	float t = vc.g * 0.55 + n * 0.45;
	vec3 c = mix(c1 * 0.80, c1, step(0.42, t));
	c = mix(c, mix(c1, c2, 0.45), step(0.66, t));
	c = mix(c, c0, step(0.735, n2) * 0.55);                                          // ince tabaka çizgileri
	float kb = vc.b + (ivn(op * 9.0) - 0.5) * 0.7;
	c = mix(c, c2, step(0.62, kb));                                                 // kırık kenar ışığı, kesik kesik
	float to = wn.y + (ivn(op * 4.5 + 31.0) - 0.5) * 0.85;
	c = mix(c, ust * 0.82, step(0.72, to));
	c = mix(c, ust, step(0.92, to));
	c = mix(c, c0 * 0.42, step(0.5, vc.r));
	ALBEDO = c;
	ROUGHNESS = 1.0;
}
"""


static func _p(ad: String, m: Material, ay := 1.0) -> MeshInstance3D:
	var x: MeshInstance3D = K.parca("yol_golem", ad, 0)
	x.material_override = m
	x.scale.x *= ay
	return x


static func _yay(u: float) -> float:   # hafif taşıp oturan yükseliş
	u = clampf(u, 0.0, 1.0)
	return 1.0 + 1.9 * pow(u - 1.0, 3.0) + 0.9 * pow(u - 1.0, 2.0)


static func gorunus(pj, u) -> void:
	var pl: Dictionary = DL.pal(u.global_position)
	var m: ShaderMaterial = Y._mal(TAS_SH, "golem_tas", [(pl["stone"] as Color).darkened(0.45), (pl["stone"] as Color).lerp(pl["body"], 0.35), (pl["dust"] as Color).lerp(pl["stone"], 0.25)])
	m.set_shader_parameter("ust", pl["top"])
	var kok := Node3D.new()
	u.vis.add_child(kok)
	var klc := Node3D.new()
	kok.add_child(klc)
	klc.add_child(_p("kalca", m))
	var gv := Node3D.new()
	klc.add_child(gv)
	gv.add_child(_p("govde", m))
	gv.add_child(_p("sirt", m))
	var bs := Node3D.new()
	bs.position = Vector3(0, 1.86, -0.34)
	gv.add_child(bs)
	bs.add_child(_p("bas", m))
	var goz := StandardMaterial3D.new()
	goz.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	goz.albedo_color = Color(1.0, 0.72, 0.30)
	for s in [-1.0, 1.0]:                                      # oyuk gözde küçük kor
		var g := MeshInstance3D.new()
		var q := SphereMesh.new()
		q.radius = 0.040
		q.height = 0.055
		q.radial_segments = 8
		q.rings = 4
		g.mesh = q
		g.material_override = goz
		g.position = Vector3(0.15 * s, 0.075, -0.455)
		bs.add_child(g)
	var U := {}
	for w in [1.0, -1.0]:
		var yn := "R" if w > 0.0 else "L"
		var om := Node3D.new()
		om.position = Vector3(1.36 * w, 1.42, 0.06)             # omuz ekleminde boşluk
		gv.add_child(om)
		om.add_child(_p("omuz", m, w))
		var ok := Node3D.new()
		ok.position = Vector3(0.12 * w, -1.02, 0)
		om.add_child(ok)
		ok.add_child(_p("onkol", m, w))
		var eli := Node3D.new()
		eli.position = Vector3(0.03 * w, -1.12, -0.05)
		ok.add_child(eli)
		eli.add_child(_p("el", m, w))
		var bt := Node3D.new()
		kok.add_child(bt)
		bt.add_child(_p("but", m, w))
		var bl := Node3D.new()
		bl.position = Vector3(0, -0.74, 0)
		bt.add_child(bl)
		bl.add_child(_p("baldir", m, w))
		var ay := Node3D.new()
		ay.position = Vector3(0, -0.70, 0)
		bl.add_child(ay)
		ay.add_child(_p("ayak", m, w))
		U[yn] = [om, ok, eli, bt, bl, ay]
	var ku := [u]
	var S := {"el": 0.0, "v": -9.0, "o": u.global_position, "h": 0.0, "f": 0.0, "bas": 0}
	u.olay = func(ne: String, _pp) -> void:
		var x = VFX.canli(ku)
		if ne == "hamle":
			S["v"] = S["el"]
		elif ne == "vurus" and x != null:
			_vurus(pj, _pp)
		elif ne == "git" and x != null and is_instance_valid(kok):
			_dagil(pj, kok, klc, gv, U)
	var omur: float = float(u.life) + 0.5
	var tw := kok.create_tween()
	tw.tween_method(func(el: float):
		var x = VFX.canli(ku)
		if x == null:
			return
		var dt: float = maxf(el - float(S["el"]), 0.0001)
		S["el"] = el
		var hz: float = ((x.global_position - (S["o"] as Vector3)) * Vector3(1, 0, 1)).length() / dt
		S["o"] = x.global_position
		S["h"] = lerpf(S["h"], clampf(hz / 7.5, 0.0, 1.0), 1.0 - exp(-dt * 8.0))
		var ko: float = S["h"]
		S["f"] += dt * lerpf(0.0, 4.4, ko)                       # adım evresi gerçek yola bağlı: ayak kaymaz
		var f: float = S["f"]
		# doğuş: tabanlar yerleşir (0-0.25), kalça kalkar (0.2-0.6), göğüs eller yerdeyken doğrulur (0.45-1.0)
		var ayk := smoothstep(0.0, 0.25, el)
		var kal := _yay((el - 0.18) / 0.42)
		var gog := _yay((el - 0.42) / 0.55)
		# iki yumruk: 0.30 sn kaldırır, 0.35'te yerde, sonra doğrulur
		var z: float = el - float(S["v"])
		var kd := smoothstep(0.0, 0.24, z) * (1.0 - smoothstep(0.27, 0.35, z)) if z < 1.2 else 0.0
		var in_ := smoothstep(0.27, 0.35, z) * (1.0 - smoothstep(0.60, 1.15, z)) if z < 1.2 else 0.0
		var agr := sin(f) * ko                                  # ağırlık basan yana
		var alc := 0.10 * ko + 0.30 * in_ + 0.06 * kd + 0.03 * (0.5 + 0.5 * sin(el * 1.6)) * (1.0 - ko)
		var hy := lerpf(-0.5, KALCA - alc + 0.05 * absf(cos(f)) * ko, kal)
		klc.position = Vector3(0.17 * agr, hy, 0.10 * in_ - 0.06 * kd)
		klc.rotation = Vector3(-0.05 * ko, 0.12 * cos(f) * ko, -0.07 * agr)
		gv.position = Vector3(0, 0.26, 0)
		gv.rotation = Vector3(lerpf(-1.05, -0.10 - 0.10 * ko + 0.32 * kd - 0.62 * in_ + 0.015 * sin(el * 1.6), gog), -0.22 * cos(f) * ko, 0.10 * agr)
		bs.rotation = Vector3(0.10 * ko - 0.25 * kd + 0.35 * in_ + 0.5 * (1.0 - gog), 0.20 * sin(el * 0.7) * (1.0 - ko) + 0.12 * cos(f) * ko, 0)
		for yn in ["R", "L"]:
			var w := 1.0 if yn == "R" else -1.0
			var P: Array = U[yn]
			var e := f + (0.0 if w > 0.0 else PI)
			# bacak: iki kemikli IK, taban yerde kalır; havadaki ayak öne taşınır
			var hava := maxf(0.0, cos(e)) * ko
			var ada := -sin(e) * 0.62 * ko
			var tb := Vector3((0.60 + 0.03) * w, 0.20 + 0.34 * hava, ada + 0.02)
			var kc := klc.position + klc.basis * Vector3(0.52 * w, -0.20, 0.0)
			var fk := tb - kc
			var L := clampf(fk.length(), 0.45, 1.43)
			var a1 := acos(clampf((0.74 * 0.74 + L * L - 0.70 * 0.70) / (2.0 * 0.74 * L), -1.0, 1.0))
			var a2 := acos(clampf((0.74 * 0.74 + 0.70 * 0.70 - L * L) / (2.0 * 0.74 * 0.70), -1.0, 1.0))
			var eg := atan2(-fk.z, -fk.y)
			var bt: Node3D = P[3]
			bt.position = kc
			bt.rotation = Vector3(eg + a1, 0, atan2(fk.x, -fk.y))
			(P[4] as Node3D).rotation.x = -(PI - a2)
			(P[5] as Node3D).rotation.x = -(eg + a1) + (PI - a2) + 0.35 * hava * sin(e) 
			bt.scale = Vector3.ONE * maxf(0.03, ayk)
			# kol: bacağın tersine; doğuşta eller yerden destek alır
			var des := 1.0 - gog
			var kol: float = 0.42 * sin(e) * ko + 2.55 * kd + 0.95 * in_ + 1.25 * des + 0.06
			(P[0] as Node3D).rotation = Vector3(kol, 0, w * (0.10 + 0.10 * ko + 0.18 * kd - 0.16 * in_))
			(P[1] as Node3D).rotation.x = 0.30 + 0.22 * ko + 0.55 * kd - 0.10 * in_ - 0.10 * des
			(P[2] as Node3D).rotation.x = 0.12 + 0.35 * kd - 0.45 * in_ + 0.05 * sin(el * 1.6 + w)
			(P[0] as Node3D).scale = Vector3.ONE * clampf(kal * 1.2, 0.03, 1.0)
		var adim := int(floor((f + PI * 0.5) / PI))
		if adim != int(S["bas"]) and ko > 0.25:                  # basan ayak: topuktan parmağa toz, kalın vuruş
			S["bas"] = adim
			var sag := adim % 2 == 0
			var t2: Vector3 = (U["L" if sag else "R"][5] as Node3D).global_position
			_topuk(pj, t2, x.face_dir())
			Sfx.play("earth", t2, 0.55, 0.45), 0.0, omur, omur)


static func _topuk(pj, p: Vector3, d: Vector3) -> void:
	for k in 2:
		pj.after(0.07 * k, func(): KP._alcak_toz(pj, pj.gp(p + d * (-0.35 + 0.85 * k)), 3, 0.6 + 0.2 * k, 0.45))


## İki yumruk: hat boyunca yarılan yer, yumruk altından kalkan taş dilimleri
static func _vurus(pj, at) -> void:
	if at == null:
		return
	var g: Vector3 = pj.gp(at)
	J.catlak(pj, g, 3.4, 5.0, 0.0)
	KP._dilim(pj, g, 9, 1.5, 0.9, 1.6)
	KP._dilim(pj, g, 6, 2.6, 0.5, 1.4)
	KP._alcak_toz(pj, g, 9, 3.0, 0.9)
	Y._tas(pj, g + UP * 0.3, 12, 7.0, 0.16)


## Dağılma: önce dizler çözülür, beden dizüstü çöker, sonra bloklar yukarıdan aşağı ayrılıp yuvarlanır
static func _dagil(pj, kok: Node3D, klc: Node3D, gv: Node3D, U: Dictionary) -> void:
	var gt := kok.global_transform
	kok.get_parent().remove_child(kok)
	pj.get_tree().current_scene.add_child(kok)
	kok.global_transform = gt
	var kk := [kok]
	var y0 := klc.position.y
	var g0 := gv.rotation.x
	var tw := kok.create_tween()
	tw.tween_method(func(e: float):
		if VFX.canli(kk) == null:
			return
		var c := e * e
		klc.position.y = lerpf(y0, 0.62, c)
		gv.rotation.x = lerpf(g0, -0.55, c)
		for yn in U:
			var P: Array = U[yn]
			(P[3] as Node3D).position.y = lerpf((P[3] as Node3D).position.y, 0.55, c)
			(P[3] as Node3D).rotation.x = lerpf((P[3] as Node3D).rotation.x, 0.25, c)
			(P[4] as Node3D).rotation.x = lerpf((P[4] as Node3D).rotation.x, -1.75, c), 0.0, 1.0, 0.42)
	tw.tween_callback(func():
		if VFX.canli(kk) == null:
			return
		var yr: float = pj.gp(kok.global_position).y
		KP._alcak_toz(pj, pj.gp(kok.global_position), 9, 2.4, 0.9)
		Sfx.play("earth", kok.global_position, 0.6, 0.9)
		var B: Array = []
		for x in kok.find_children("*", "MeshInstance3D", true, false):
			var t: Transform3D = x.global_transform
			var d: Vector3 = (t.origin - kok.global_position) * Vector3(1, 0, 1)
			d = d.normalized() if d.length() > 0.1 else Vector3(sin(B.size() * 2.4), 0, cos(B.size() * 2.4))
			B.append([x, t, d * (1.0 + 1.6 * fposmod(B.size() * 0.618, 1.0)) + UP * (0.8 + 1.0 * fposmod(B.size() * 0.37, 1.0)), Vector3(cos(B.size() * 1.9), sin(B.size() * 2.3), sin(B.size() * 1.1)).normalized(), clampf((3.6 - (t.origin.y - yr)) * 0.05, 0.0, 0.18)])
		for q in B:
			(q[0] as Node3D).top_level = true
		var t2 := kok.create_tween()
		t2.tween_method(func(el: float):
			if VFX.canli(kk) == null:
				return
			for q in B:
				var e := maxf(0.0, el - float(q[4]))
				var t: Transform3D = q[1]
				var p: Vector3 = t.origin + (q[2] as Vector3) * minf(e, 0.9) + Vector3.DOWN * 9.0 * e * e
				var dn := minf(e, 0.75) * 2.6
				p.y = maxf(p.y, yr + 0.22 - 0.9 * smoothstep(1.5, 2.6, el))                 # yere oturur, sonra toprağa gömülür
				(q[0] as Node3D).global_transform = Transform3D(Basis(q[3], dn) * t.basis, p), 0.0, 2.6, 2.6)
		t2.tween_callback(kok.queue_free))
