extends RefCounted
## Suiton: Suiryūdan v2 (Suiton rehberi kart 003): yerden yükselen uzun boynuzlu su ejderi; kaynak yerde kalır.
## Oynanış eskisiyle birebir (suiton_g1.suiryuudan): kaynak yapanın 2.5 m önünde yerde, mermi 2.6 m yukarıda; hız yukarı 12 + ileri 8,
## yarıçap 1.8, ömür 3.5, takip 3.0 → 0.55 sn sonra 6.0; ilk 0.55 sn yanda kıvrılarak yükselir, hedef kaybolursa nişana döner, hız 30'a kadar artar;
## hasar 30 × (çarpan × element), itme 16, kaldırma 9, ağır, duraklama 0.08; çarpmada 4.5 m küre (hasar 12 ×, itme 14, kaldırma 6), sarsıntı 0.6.
## Görsel: plan/blender/suiton/v2/suiton_suiryuudan.py → data/fx_suiton_suiryuudan.bin. Gövde tek parça düz omurga; gölgelendirici onu
## başın GERÇEK geçtiği yola büker (33 yol noktası, her kare; yol eskidikçe kıvrım boyundan kuyruğa gecikerek yürür). Yol bitince gövde kaynağın
## içinden yere dalar: boyun yere gerili hortum değil, uzunluk sabit (22 m), ejder ilerledikçe kuyruk kaynaktan çıkar.
## Çarpma: burun yassılaşır, yele iki yana dökülür, omurga baştan kuyruğa sırayla çöker ve çözülür; yolu boyunca ıslak iz.

const ID := "suiton_suiryuudan"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const X := preload("res://scripts/combat/fx/stil5_fx.gd")   # görünüş
const UZ := 22.0
const MENTESE := Vector3(0.0, -0.28, -0.15)
const YELE_P := Vector3(0.42, 0.25, 0.25)
const BIYIK_P := Vector3(0.3, -0.12, -2.05)

static var _sh: Shader = null

const EK_UNI := """
uniform vec3 yol[33];
uniform vec3 ytan[33];
uniform vec3 yup[33];
uniform float uz = 22.0;
uniform float olcek = 1.0;
uniform float kes = -1.0;
varying float zz;
"""
const EK_VTX := """
	{
		zz = VERTEX.z;
		float f_ = clamp(VERTEX.z / uz * 32.0, 0.0, 31.999);
		int i_ = int(f_);
		float w_ = f_ - float(i_);
		vec3 p_ = mix(yol[i_], yol[i_ + 1], w_);
		vec3 T_ = normalize(mix(ytan[i_], ytan[i_ + 1], w_) + vec3(0.0, 1e-5, 0.0));
		vec3 U_ = normalize(mix(yup[i_], yup[i_ + 1], w_) + vec3(1e-5, 0.0, 0.0));
		vec3 B_ = normalize(cross(U_, T_));
		vec3 n_ = NORMAL;
		VERTEX = p_ + (B_ * VERTEX.x + U_ * VERTEX.y) * olcek;
		NORMAL = normalize(B_ * n_.x + U_ * n_.y + T_ * n_.z);
	}
"""
const EK_FRG := """
	if (zz < kes + sin(UV.y * 25.0) * 0.35) { discard; }
"""


static func _govde_mat(vs: float) -> ShaderMaterial:
	var m := X.boya("su", {"uboy": 99.0, "bicak": 0.0, "yirt": 0.0, "sik": 6.0, "hiz": 1.4})
	if _sh == null:
		var kod: String = m.shader.code.replace("varying vec3 dn;", "varying vec3 dn;\n" + EK_UNI)
		kod = kod.replace("void vertex() {", "void vertex() {\n" + EK_VTX).replace("void fragment() {", "void fragment() {\n" + EK_FRG)
		_sh = Shader.new()
		_sh.code = Game.sh(kod)
	m.shader = _sh   # her ejderin kendi yolu var: malzeme ejder başına
	m.set_shader_parameter("uz", UZ)
	m.set_shader_parameter("olcek", vs)
	return m


## Geçmiş (eskiden yeniye) → baştan geriye 33 eşit aralıklı nokta; geçmiş biterse dümdüz aşağı (kaynağın içine) uzar. Paralel taşınan üst yön.
static func _yol(gec: Array, ds: float, m: ShaderMaterial) -> void:
	var P := PackedVector3Array()
	var k := gec.size() - 1
	var cur: Vector3 = gec[k]
	P.append(cur)
	var kalan := ds
	while P.size() < 33:
		if k > 0:
			var nx: Vector3 = gec[k - 1]
			var L := cur.distance_to(nx)
			if L >= kalan:
				cur = cur + (nx - cur) / maxf(L, 1e-5) * kalan
				P.append(cur)
				kalan = ds
			else:
				kalan -= L
				cur = nx
				k -= 1
		else:
			cur = cur + Vector3.DOWN * kalan
			P.append(cur)
			kalan = ds
	# yolun köşeleri yuvarlanır: gövde kırılmaz, kıvrılır (iki uç yerinde kalır)
	for _tur in 5:
		var Q := P.duplicate()
		for i in range(1, 32):
			P[i] = Q[i] * 0.5 + (Q[i - 1] + Q[i + 1]) * 0.25
	var T := PackedVector3Array()
	var U := PackedVector3Array()
	T.resize(33)
	U.resize(33)
	var u := Vector3.ZERO
	for i in 33:
		var t := (P[mini(i + 1, 32)] - P[maxi(i - 1, 0)]).normalized()
		if t.length() < 0.5:
			t = Vector3.DOWN
		if i == 0:
			u = Vector3.UP - t * t.y
			u = u.normalized() if u.length() > 0.01 else Vector3.FORWARD
		u = (u - t * u.dot(t)).normalized()
		T[i] = t
		U[i] = u
	m.set_shader_parameter("yol", P)
	m.set_shader_parameter("ytan", T)
	m.set_shader_parameter("yup", U)
	m.set_meta("P", P)


static func _bas(_v: Dictionary) -> Node3D:
	var bas := Node3D.new()
	var ic := Node3D.new()
	ic.scale = Vector3.ONE * 1.25
	bas.add_child(ic)
	X.ejder_bas(ic)
	return bas


static func cast(_pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var m = Jutsu._mult(c) * Jutsu._elem_bonus(c, "suiton")
	Sfx.play("water", c.global_position)
	Sfx.play("water", c.global_position, 0.45, 0.8)   # dipten yükselen homurtu
	var fd = Jutsu._aim_flat(c, t)
	var start = Jutsu._ground(c.global_position + fd * 2.5) + Vector3.UP * 2.6
	var src = start - Vector3.UP * 2.6
	# --- oynanış (eski kayıttan birebir)
	var pr = Projectile.new()
	pr.shooter = c
	pr.vel = Vector3.UP * 12.0 + fd * 8.0
	pr.radius = 1.8
	pr.life = 3.5
	pr.homing = t
	pr.homing_turn = 3.0
	pr.info = {"dmg": 30.0 * m, "element": "suiton", "knock": 16.0, "launch": 9.0, "kind": "heavy", "hitstop": 0.08}
	var vs := sqrt(maxf(1.0, float(pr.yog)))
	var bas := _bas(v) if not v.is_empty() else Node3D.new()
	bas.scale = Vector3.ONE * vs
	pr.add_child(bas)
	# gövde: sahnede birim dönüşümlü tek parça (yol dünya koordinatında)
	var gm: ShaderMaterial = null
	var govde := MeshInstance3D.new()
	if not v.is_empty():
		gm = _govde_mat(vs)
		govde = O.mi(v, "govde", gm)
		govde.mesh = X.ejder_govde(UZ)
		govde.custom_aabb = Game.yol_kutusu()
	O.sahne().add_child(govde)
	govde.global_transform = Transform3D.IDENTITY
	var gec := [src + Vector3.DOWN * (UZ * vs + 2.0), src, start]   # eskiden yeniye: kaynağın altından yükselir
	if gm:
		_yol(gec, UZ * vs / 32.0, gm)
	var kaynak := _kaynak(v, src, fd, vs)
	var age = {"t": 0.0, "prev": start, "yol": 0.0, "w": 0.0, "fd": Vector3(fd)}
	var tw_ = weakref(t) if t else null   # hedef / yapan uçuş sırasında ölebilir
	var cw_ = weakref(c)
	var gk := {"g": weakref(govde), "k": weakref(kaynak)}
	pr.on_tick = func(p: Projectile, dt: float) -> void:
		var hd: Node3D = tw_.get_ref() if tw_ else null
		var cs: Node3D = cw_.get_ref()
		age["t"] += dt
		# baş: hedefe dalarken üstünde kemer çizip yukarıdan iner (yalnız görünüş; çarpma mermide)
		var lift = 0.0
		if age["t"] > 0.55 and hd != null:
			lift = clampf((p.global_position.distance_to(hd.global_position) - 3.0) * 0.5, 0.0, 6.5) * clampf((age["t"] - 0.55) / 0.3, 0.0, 1.0)
		var vp = p.global_position + Vector3.UP * lift
		var mv = vp - (age["prev"] as Vector3)
		bas.global_position = vp
		if mv.length() > 0.05:
			var yn: Vector3 = mv.normalized()
			var f2 := Vector3(yn.x, 0, yn.z)
			if f2.length() > 0.05 and (age["fd"] as Vector3).length() > 0.05:
				age["w"] = lerpf(age["w"], (age["fd"] as Vector3).signed_angle_to(f2, Vector3.UP) / maxf(dt, 1e-3), minf(1.0, dt * 8.0))
				age["fd"] = f2.normalized()
			bas.look_at(vp + mv, Vector3.UP if absf(yn.y) < 0.98 else Vector3.RIGHT)
			age["yol"] += mv.length()
			gec.append(vp)
			if gec.size() > 400:
				gec.pop_front()
		age["prev"] = vp
		_bas_canli(bas, age["t"], age["w"])
		var g: Node3D = (gk["g"] as WeakRef).get_ref()
		if gm and g:
			_yol(gec, UZ * vs / 32.0, gm)
		var kk: Node3D = (gk["k"] as WeakRef).get_ref()
		if kk and age["yol"] > UZ * vs + 2.6 and not kk.has_meta("bit"):   # kuyruk kaynaktan çıktı: kaynak söner
			kk.set_meta("bit", age["t"])
		if age["t"] < 0.55:   # kullanıcının önünde kıvrılarak yükselir, sonra hedefe dalar
			p.vel = (Vector3.UP * 14.0 + fd.cross(Vector3.UP) * cos(age["t"] * 8.0) * 12.0 + fd * 6.0)
			return
		p.homing_turn = 6.0
		if hd == null and cs != null and p.life < 2.8:
			p.vel = p.vel.lerp(Jutsu._aim(cs, null) * 26.0, 0.05)
		p.vel = p.vel.normalized() * minf(30.0, p.vel.length() + 0.6)
	pr.on_hit = func(pos: Vector3, _tg: Node3D) -> void:
		var cs: Node3D = cw_.get_ref()
		var g = Jutsu._ground(pos)
		var at = g if pos.y - g.y < 5.0 else pos - Vector3.UP * 1.5
		if cs != null:
			Combat.hit_sphere(cs, pos, 4.5, {"dmg": 12.0 * m, "element": "suiton", "knock": 14.0, "launch": 6.0, "kind": "heavy"}, pr.hit_list)
		Sfx.play("water", pos, 0.8)
		if Game.world: Game.world.env.add_shake(0.6)
		if not v.is_empty():
			_carpma(v, bas, (gk["g"] as WeakRef).get_ref(), gm, at, pos.y - g.y < 5.0, vs, minf(pr.epic, 1.5))
		var kk: Node3D = (gk["k"] as WeakRef).get_ref()
		if kk and not kk.has_meta("bit"):
			kk.set_meta("bit", age["t"])
	O.sahne().add_child(pr)
	pr.global_position = start
	bas.global_position = start
	# mermi kesilirse (çarpışma, engel) gövde sahipsiz kalmasın
	var bekci := Timer.new()
	bekci.wait_time = 0.25
	bekci.autostart = true
	govde.add_child(bekci)
	var pw = weakref(pr)
	bekci.timeout.connect(func():
		var g2: MeshInstance3D = (gk["g"] as WeakRef).get_ref()
		if g2 and pw.get_ref() == null and not g2.has_meta("cok"):
			g2.set_meta("cok", true)
			var tw2 := g2.create_tween()
			tw2.tween_method(func(x: float): g2.set_instance_shader_parameter("sonum", x), 0.0, 1.0, 0.4)
			tw2.tween_callback(g2.queue_free))


## Uçuşta baş canlılığı: çene hafif açılıp kapanır, bıyıklar dış virajda açılır, yele dalgalanır
static func _bas_canli(bas: Node3D, t: float, w: float) -> void:
	var cp := bas.get_node_or_null("cene") as Node3D
	if cp:
		cp.rotation.x = deg_to_rad(-30.0 + 4.0 * sin(t * 5.0))
	var ac := clampf(w * 0.12, -0.6, 0.6)
	for i in 2:
		var b := bas.get_node_or_null("biyik%d" % i) as Node3D
		if b:
			var dis := ac if i == 1 else -ac   # sola dönüşte sağ bıyık dış viraj
			b.rotation.y = 0.15 * sin(t * 3.0 + i) + maxf(0.0, dis) * (1.0 if i == 0 else -1.0)


## Yerdeki kaynak: kabarır, ejder içinden çıktıkça çalkanır, kuyruk ayrılınca söner
static func _kaynak(v: Dictionary, src: Vector3, fd: Vector3, vs: float) -> Node3D:
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_position = src
	k.rotation.y = atan2(fd.x, fd.z)
	if v.is_empty():
		k.queue_free()
		return k
	var mi := O.mi(v, "kaynak", X.boya("su", {"bicak": 0.0, "yirt": 1.9, "sik": 30.0, "hiz": 0.9, "kontrast": 1.7}), {"erime": 0.30})
	mi.mesh = X.K.mesh("aotsubaki", "halka")
	mi.scale = Vector3(1.7, 0.95, 1.7)
	mi.position.y = 0.05
	k.add_child(mi)
	O.YI.ekle(src, 3.0 * vs, O.YI.SU, 6.0, Vector3.ZERO, 0.9)
	var wl := WaterWaves.surface_at(src, 2.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(src.x, wl, src.z), 3.0, "water")
	if O.kamera_uzak(src) < 45.0:
		var dm := O.damla(30, 1.4 * vs, Vector3.UP, 45.0, 4.0, 9.0, ["C3F4FA", "258BAA"], false)
		k.add_child(dm)
		dm.position = Vector3.UP * 0.4
	O.surec(k, 4.2, func(x: float):
		var s := (0.2 + 0.8 * pow(clampf(x / 0.2, 0.0, 1.0), 0.6)) * vs
		var bit := float(k.get_meta("bit", 99.0))
		var son := clampf((x - bit) / 0.5, 0.0, 1.0) if bit < 90.0 else clampf((x - 3.6) / 0.5, 0.0, 1.0)
		k.scale = Vector3(s, s * (1.0 + 0.12 * sin(x * 9.0)) * (1.0 - 0.6 * son), s)
		mi.set_instance_shader_parameter("sonum", son)
		for ch in k.get_children():
			if ch is GPUParticles3D:
				ch.emitting = son < 0.2)
	return k


## Çarpma: burun yassılaşır, yele iki yana dökülür; omurga baştan kuyruğa sırayla iner ve çözülür; taç, ıslak iz
static func _carpma(v: Dictionary, bas: Node3D, govde, gm: ShaderMaterial, at: Vector3, yerde: bool, vs: float, ep: float) -> void:
	var sc := O.sahne()
	if is_instance_valid(bas) and bas.is_inside_tree():
		var gt := bas.global_transform
		bas.get_parent().remove_child(bas)
		sc.add_child(bas)
		bas.global_transform = gt
		var b0 := bas.scale
		O.surec(bas, 0.55, func(x: float):
			var u := clampf(x / 0.1, 0.0, 1.0)
			bas.scale = b0 * Vector3(1.0 + 0.3 * u, 1.0 - 0.3 * u, 1.0 - 0.45 * u)
			for i in 2:
				var yp := bas.get_node_or_null("yele%d" % i) as Node3D
				if yp:
					yp.rotation.y = deg_to_rad(50.0) * clampf(x / 0.15, 0.0, 1.0) * (1.0 if i == 0 else -1.0)
			_sonum(bas, clampf((x - 0.08) / 0.4, 0.0, 1.0)))
	if govde != null and is_instance_valid(govde) and gm and gm.has_meta("P"):
		var P0: PackedVector3Array = gm.get_meta("P")
		var yer := PackedFloat32Array()
		yer.resize(33)
		for i in 33:
			yer[i] = Game.jutsu_floor_at(P0[i]).y
		var gn: MeshInstance3D = govde
		gn.set_meta("cok", true)
		var izli := {}
		O.surec(gn, 1.25, func(x: float):
			var P := PackedVector3Array()
			P.resize(33)
			for i in 33:
				var g2 := maxf(0.0, x - i * 0.022)
				var p := P0[i]
				p.y = maxf(minf(p.y, yer[i] - 0.4), p.y - 9.0 * g2 * g2) if p.y > yer[i] - 0.4 else p.y
				P[i] = p
				if g2 > 0.05 and not izli.has(i) and i % 3 == 0 and P0[i].y - yer[i] < 4.0 and P0[i].y > yer[i] - 0.5:
					izli[i] = true
					_iz(v, Vector3(P0[i].x, yer[i], P0[i].z), P0[mini(i + 1, 32)] - P0[i], vs)
			gm.set_shader_parameter("yol", P)
			gm.set_shader_parameter("kes", x * 30.0 / vs)
			gn.set_instance_shader_parameter("sonum", clampf((x - 0.9) / 0.35, 0.0, 1.0)))
	# taç
	var tc := O.mi(v, "tac", X.boya("su", {"bicak": 0.0, "yirt": 1.15, "sik": 13.0, "hiz": 0.9, "kontrast": 1.6}))
	tc.mesh = X.sekil("perde")   # başın şekli iki yana açılan dalga perdesine döner
	sc.add_child(tc)
	tc.global_position = at
	if is_instance_valid(bas):
		tc.rotation.y = bas.global_rotation.y
	var R := 4.5 * ep / 1.5 * vs if ep > 0.0 else 4.5 * vs
	R = clampf(R, 3.0, 7.0)
	O.surec(tc, 0.75, func(x: float):
		var s := R * (0.25 + 0.75 * pow(clampf(x / 0.18, 0.0, 1.0), 0.6))
		tc.scale = 0.40 * Vector3(s, s * (1.0 - 0.3 * clampf((x - 0.25) / 0.5, 0.0, 1.0)), s)
		tc.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.45, 0.0, 1.0)))
	if O.kamera_uzak(at) < 50.0:
		var dm := O.damla(60, R * 0.4, Vector3.UP, 65.0, 6.0, 15.0)
		sc.add_child(dm)
		dm.global_position = at + Vector3.UP * 1.0
		dm.emitting = true
		dm.get_tree().create_timer(1.6).timeout.connect(dm.queue_free)
	if yerde:
		O.YI.ekle(at, R * 1.4, O.YI.SU, 9.0, Vector3.ZERO, 1.0)
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v["t"] as Dictionary).get("iz")
		dc.size = Vector3(R * 2.6, 3.0, R * 2.6)
		dc.cull_mask = 0xFFFFF
		sc.add_child(dc)
		dc.global_position = at + Vector3.UP * 0.5
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(7.0)
		tw.tween_property(dc, "modulate:a", 0.0, 2.0)
		tw.tween_callback(dc.queue_free)
	var wl := WaterWaves.surface_at(at, 2.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(at.x, wl, at.z), R, "water")


## Çöken omurganın yere bıraktığı uzun ıslak leke
static func _iz(v: Dictionary, p: Vector3, yon: Vector3, vs: float) -> void:
	O.YI.ekle(p, 1.8 * vs, O.YI.SU, 7.0, yon, 0.8)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("iz")
	dc.size = Vector3(2.4 * vs, 2.5, 4.0 * vs)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = p + Vector3.UP * 0.5
	var f := Vector3(yon.x, 0, yon.z)
	if f.length() > 0.01:
		dc.rotation.y = atan2(f.x, f.z)
	var tw := dc.create_tween()
	tw.tween_interval(5.0)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)


static func _sonum(n: Node, x: float) -> void:
	for ch in n.get_children():
		if ch is MeshInstance3D:
			if ch.material_override is StandardMaterial3D:
				ch.visible = x < 0.25
			else:
				ch.set_instance_shader_parameter("sonum", x)
		_sonum(ch, x)
