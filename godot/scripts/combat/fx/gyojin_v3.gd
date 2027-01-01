class_name GyojinV3
## Samehada Yūgō (köpekbalığı-insan): kılıcın pulları sağ elden koşup kola ve sırt hattına geçer, omurgadan üç, dirseklerden birer
## yüzgeç çıkar; bitince pullar geri çekilir. Can çalma, güç, süre ve suda hız eskisiyle aynı (suiton_g20.gyojin).

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const H = preload("res://scripts/combat/fx/hiden_v2.gd")
const YB = preload("res://scripts/combat/fx/yilan_yolu_v2b.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const PUL := [Color("1C2740"), Color("4E6C8E"), Color("BBD4DE")]
const PUL_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.1);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.9);
uniform float bas = 0.0;
uniform float kap = 0.0;
""" + I.GUR + YB.YOL + """
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; }
void fragment() {
	float u; vec2 q; float par;
	if (!yol(wp, u, q, par)) { discard; }
	float yer;                                                               // koşunun sırası: sağ el 0 → omuz → sırt → sol kol
	float kap_ = 1.0;
	if (par > 1.5) {
		bool sag = (k[3] * vec4(wp, 1.0)).y > -0.05 && length((k[3] * vec4(wp, 1.0)).xz) < 0.105 || length((k[2] * vec4(wp, 1.0)).xz) < 0.105;
		yer = sag ? 0.45 - u * 0.45 : 0.55 + u * 0.45;
	} else if (par < 0.5) {
		if (q.x > -0.01 && (k[0] * vec4(wp, 1.0)).z > -0.02) { discard; }       // yüz açık, ense ve şakak pullu
		yer = 0.62 + q.x;
	} else {
		vec3 g = (k[1] * vec4(wp, 1.0)).xyz;
		float sirt = 1.0 - smoothstep(-0.03, 0.05, g.z);                        // sırt hattı dolu, göğse doğru seyrelir
		kap_ = max(sirt, smoothstep(0.10, 0.20, abs(g.x)));
		yer = 0.50 - g.y * 0.9;
	}
	vec2 s = vec2(q.x / 0.030, q.y / 0.022);
	s.y += mod(floor(s.x), 2.0) * 0.5;
	vec2 id = floor(s);
	vec2 f = fract(s) - vec2(0.0, 0.5);
	float h = ih(vec3(id, par));
	if (h > kap_ * 1.15) { discard; }
	float dis = abs(f.y) - 0.52 * (1.0 - f.x) - 0.04;                           // sivri dişli köpekbalığı pulu
	float sir = yer + (h - 0.5) * 0.12;
	if (dis > 0.0 || sir > bas * 1.25 - 0.05 || sir < kap * 1.3 - 0.08) { discard; }
	float is = clamp(dot(normalize(wn), normalize(vec3(0.45, 0.80, 0.40))) * 0.5 + 0.5, 0.0, 1.0);
	float t = is * 0.75 + (f.x - 0.4) * 0.35 + (h - 0.5) * 0.2;
	vec3 c = mix(c0, c1, smoothstep(0.28, 0.50, t));
	c = mix(c, c2, smoothstep(0.72, 0.95, t));
	c = mix(c, c0 * 0.7, smoothstep(-0.10, -0.01, dis));
	c = mix(c, c2 * 1.1, smoothstep(0.10, 0.0, bas * 1.25 - 0.05 - sir) * step(bas, 0.99));
	ALBEDO = c;
}
"""


static func _yuzgec(pj, c: Node3D, bone: String, ad: String, p: Vector3, yukari: Vector3, ileri: Vector3, olc: float, bekle: float) -> Node3D:
	var n := Node3D.new()
	var g := I.mi(H._model(ad, "suiton/yuzgec"), H._m(PUL, 0.35, 0.80))
	n.add_child(g)
	var y := yukari.normalized()
	var z := -(ileri - y * ileri.dot(y)).normalized()   # modelde yüzgecin arkası +Z
	var ba = pj._bone_world_attach(c, bone, n, Transform3D(Basis(y.cross(z), y, z), p))
	if ba == null:
		return null
	g.scale = Vector3(0.3, 0.01, 0.6) * olc
	var tw := g.create_tween()
	tw.tween_interval(bekle)
	tw.tween_property(g, "scale", Vector3(1.15, 1.18, 1.05) * olc, 0.13).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(g, "scale", Vector3.ONE * olc, 0.12)
	ba.set_meta("yz", g)
	return ba


static func gyojin(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.9)
	var kr := {"RightUpperArm": Vector3(-0.35, -0.35, 0.85), "RightLowerArm": Vector3(0.35, 0.45, 0.80)}
	var ar := {"RightUpperArm": Vector3(-0.80, -0.35, -0.30), "RightLowerArm": Vector3(-0.45, -0.40, 0.75)}
	var al := {"LeftUpperArm": Vector3(0.80, -0.35, -0.30), "LeftLowerArm": Vector3(0.45, -0.40, 0.75)}
	J.poz(pj, c, 1.25, 0.55, [J.K(0.0, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.16, 0.34, 18, 16, kr, J.G_L, LG.FIGHT), J.K(0.48, 0.46, 10, 34, ar, al, LG.LOW), J.K(0.62, 0.26, 0, -10, ar, al, LG.LOW), J.K(1.25, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	SavasSuyu.bas(pj.gp(c.global_position), 1.5)
	var m = c.get("model")
	if m == null or not is_instance_valid(m) or m.skel == null:
		return
	var SKIN = Color(0.55, 0.62, 0.72)
	var ratio: Color = m._skin_ratio()   # ten: gri-mavi
	var skin_mats = []
	for sm in m.materials:
		if sm is ShaderMaterial and sm.get_shader_parameter("tint") == ratio:
			skin_mats.append(sm)
	var tw0 = m.create_tween()
	tw0.tween_method(func(u: float):
		for sm in skin_mats:
			CharacterModel.ten_yaz(sm, "tint", ratio.lerp(SKIN, u)), 0.0, 1.0, 0.6)
	var dur: float = LazyFx.g("Modes").mode_s("gyojin")
	var kc := [c]
	var ms := YB._golge(PUL_SH, "gyojin", PUL)
	var bit := {"b": false}
	YB._giy(pj, c, ms, dur + 30.0, 0.62, 0.6, func() -> bool: return VFX.canli(kc) != null and not bit["b"])
	m.overlay.bulk["LeftUpperArm"] = 1.45   # iri kollar (kemik)
	m.overlay.bulk["RightUpperArm"] = 1.45
	var fd: Vector3 = c.face_dir()
	var bs: float = pj.body_scale(c)
	var bp = func(b: String) -> Vector3:
		return m.skel.global_transform * m.skel.get_bone_global_pose(m.skel.find_bone(b)).origin
	var parts = []
	var gg: Vector3 = bp.call("UpperChest")
	var bl: Vector3 = bp.call("Hips")
	for q in [["UpperChest", gg - fd * 0.115 * bs + UP * 0.10 * bs, 1.0, 0.36], ["UpperChest", gg.lerp(bl, 0.42) - fd * 0.115 * bs, 1.25, 0.43], ["Hips", bl - fd * 0.105 * bs + UP * 0.07 * bs, 0.8, 0.50]]:
		var p = _yuzgec(pj, c, q[0], "sirt", q[1], -fd + UP * 0.25, UP, float(q[2]) * bs, q[3])
		if p:
			parts.append(p)
	for side in ["Left", "Right"]:
		if m.skel.find_bone(side + "LowerArm") < 0:
			continue
		var d0: Vector3 = bp.call(side + "LowerArm")
		var e0: Vector3 = bp.call(side + "Hand")
		var kol := (e0 - d0).normalized()
		var o0: Vector3 = bp.call(side + "UpperArm")
		var dis := (d0 - (o0 + e0) * 0.5)
		dis = (dis - kol * dis.dot(kol))
		dis = dis.normalized() if dis.length() > 0.01 else -fd
		var p2 = _yuzgec(pj, c, side + "LowerArm", "dirsek", d0 + kol * 0.075 * bs + dis * 0.030 * bs, dis, kol, 0.95 * bs, 0.24 if side == "Right" else 0.50)
		if p2:
			parts.append(p2)
	if c is Player:
		Buffs.add("gyojin", dur, {"melee": 1.4, "speed": 1.18, "armor": 0.7, "lifesteal": 0.15, "_name": "Samehada Yūgō", "_desc": "köpekbalığı-insan: ısırık can ve chakra çalar, suda çok hızlı"})
	elif c.has_method("add_buff"):
		c.add_buff("gyojin", dur, {"melee": 1.4, "speed": 1.18, "armor": 0.7})
	c.set_meta("gyojin", true)   # Combat.hit_sphere: Samehada ısırığı chakra emer (oyuncu + NPC)
	LazyFx.g("Modes").watch(c, "gyojin", dur, 0.5, func(_i):
		# kanon: suda köpekbalığı hızı (Kisame, Suirō Same Odori içinde)
		if is_instance_valid(c) and (c.get("swimming") == true or Game.terrain_height(c.global_position.x, c.global_position.z) < -0.3):
			if c is Player:
				Buffs.add("gyojin_su", 0.7, {"speed": 1.6, "melee": 1.2, "_name": "Köpekbalığı hızı", "_desc": "suda çok hızlı"})
			elif c.has_method("add_buff"):
				c.add_buff("gyojin_su", 0.7, {"speed": 1.6, "melee": 1.2}), func():
		bit["b"] = true
		if is_instance_valid(c):
			c.remove_meta("gyojin")
		for pp in parts:
			if is_instance_valid(pp):
				var g: Node3D = pp.get_meta("yz")
				var tw: Tween = pp.create_tween()   # yüzgeçler sırta iner
				tw.tween_property(g, "scale", Vector3(g.scale.x * 0.3, 0.01, g.scale.z * 0.6), 0.22).set_ease(Tween.EASE_IN)
				tw.tween_callback(pp.queue_free)
		if is_instance_valid(m):
			m.overlay.bulk.erase("LeftUpperArm")
			m.overlay.bulk.erase("RightUpperArm")
			for sm in skin_mats:
				CharacterModel.ten_yaz(sm, "tint", m._skin_ratio()))
	Sfx.play("roar", c.global_position, 1.2)
	Sfx.play("th_bone", c.global_position, 0.8, 0.7)
	Sfx.play("water", c.global_position, 0.7, 0.5)
