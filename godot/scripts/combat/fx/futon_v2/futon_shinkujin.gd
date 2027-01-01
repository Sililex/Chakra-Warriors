extends RefCounted
## Fūton: Shinkūjin v2 (Fūton rehberi kart 017, palet VAKUM #B9EDB2): kunainin ağzını uzatan açık yeşil vakum pala (Danzō).
## Oynanış eskisiyle birebir (futon_g6.futon_shinkujin): hedef 6 m, anında atılış (ileri hız 12, hedef yoksa 3), meşguliyet 0.6,
## oyundaki kunai sağ elde 0.75 sn; 0.25 sn'de "slash_a" + göğüs önü 1.4 m'de 1.8 m vuruş (hasar 1.2, savurma 6, ağır, kanama 4.0;
## isabette eski sarsıntı formülü). Görsel: plan/blender/futon/v2/futon_shinkujin.py → data/fx_futon_shinkujin.bin.
## Film kunainin kendi düğümüne bağlı (silahla döner): sırttan uca akarak açılır (0-0.2 sn), metal ucunu aşıp tek ağızlı kavis alır.
## Savuruş izi kunainin son konumlarından kare kare üretilir (kalıp yay yok); yalnız gerçek isabette hedefte ince kesik açılır ve
## film yırtılıp metale geri akar.

const ID := "futon_shinkujin"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f11_20_yer.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 6.0)
	var d = pj._jump_at(c, tt, 0.0, 12.0 if tt else 3.0)
	pj.busy(c, 0.6)
	var m = c.get("model")
	var k = m.hold_temp("kunai", 0.75, "Right") if m != null and m.has_method("hold_temp") else null
	var h := {"c": c, "k": k}   # gecikmeli işlerde düğüm doğrudan yakalanmaz
	if k:
		h["pala"] = _pala(v, k)
		Sfx.play("wind", c.global_position, 1.9, 0.35)   # metal sırt boyunca üfleme
	pj.after(0.25, func():
		var cc = Y.al(h, "c")
		if cc == null or not pj.live(cc):
			return
		pj.anim(cc, "slash_a", 1.8)
		_iz(v, h)
		var info: Dictionary = pj.inf(cc, ID, 1.2, {"knock": 6.0, "kind": "heavy", "element": "fuuton", "bleed": 4.0})
		var hs = pj.hit(cc, cc.global_position + Vector3.UP + d * 1.4, 1.8, info)
		if not hs.is_empty():
			pj.shake(0.2 + 0.3 * clampf(0.8 + float(info.get("knock", 4.0)) * 0.04, 0.8, 1.8))
			for e in hs:
				if is_instance_valid(e):
					_yarik(v, e.global_position + Vector3.UP * 1.1, d)
			_yirt(Y.al(h, "pala"))
		Sfx.play("wind", cc.global_position, 1.8, 0.5)
		Sfx.play("whoosh", cc.global_position, 2.2, 0.5))   # uzun çelik sıyırması


## Film: kunai düğümüne bağlı (kunai ucu yerel +Z); 0.2 sn'de sırttan uca açılır, hafif titrer
static func _pala(v: Dictionary, k: Node3D) -> Node3D:
	if v.is_empty():
		return null
	var p := O.mi(v, "pala", O.akim("VAKUM"), {"yuru": 0.0, "akis": 6.0, "bosluk": 0.05, "salinim": 0.008})
	k.add_child(p)
	var ks: Vector3 = k.global_basis.get_scale()
	p.scale = Vector3.ONE / maxf(0.01, (ks.x + ks.y + ks.z) / 3.0)   # silah ölçeğinden bağımsız 1 m pala
	O.surec(p, 0.75, func(x: float):
		if x < 0.22:
			p.set_instance_shader_parameter("yuru", minf(2.0, x / 0.2 * 1.1)))
	return p


## Savuruş izi: kunainin kök (0.1) ve pala ucu (1.0) dünya konumları her karede kaydedilir, şerit bunlardan kurulur
static func _iz(v: Dictionary, h: Dictionary) -> void:
	var k0 = Y.al(h, "k")
	if k0 == null or O.kamera_uzak(k0.global_position) > 50.0:
		return
	var im := ImmediateMesh.new()
	var mi := MeshInstance3D.new()
	mi.mesh = im
	mi.material_override = O.akim("VAKUM")
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.set_instance_shader_parameter("bosluk", 0.1)
	mi.set_instance_shader_parameter("akis", 3.0)
	O.sahne().add_child(mi)
	var ks: Vector3 = k0.global_basis.get_scale()
	var olc := 1.0 / maxf(0.01, (ks.x + ks.y + ks.z) / 3.0)
	var gec: Array = []   # [kök, uç]
	O.surec(mi, 0.45, func(x: float):
		var k = Y.al(h, "k")
		if k and x < 0.2:
			gec.append([k.to_global(Vector3(0, 0, 0.1 * olc)), k.to_global(Vector3(0.1 * olc, 0, 1.0 * olc))])
			if gec.size() > 14:
				gec.pop_front()
		im.clear_surfaces()
		var n := gec.size()
		if n < 2:
			return
		# uç yolu eğriyle sıklaştırılır (kare atlasa da kırık levha olmaz); iz yalnız pala ağzının dış yayıdır, eskidikçe uca incelir
		var Y2: Array = []
		for i in n - 1:
			for s in 6:
				var w := s / 6.0
				var i0 := maxi(0, i - 1)
				var i3 := mini(n - 1, i + 2)
				var ko: Vector3 = (gec[i][0] as Vector3).cubic_interpolate(gec[i + 1][0], gec[i0][0], gec[i3][0], w)
				var uc: Vector3 = (gec[i][1] as Vector3).cubic_interpolate(gec[i + 1][1], gec[i0][1], gec[i3][1], w)
				Y2.append([ko, uc])
		Y2.append(gec[n - 1])
		var N := Y2.size()
		im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in N - 1:
			var ua := float(i) / (N - 1)
			var ub := float(i + 1) / (N - 1)
			var a: Array = [(Y2[i][0] as Vector3).lerp(Y2[i][1], 1.0 - 0.42 * sin(PI * pow(ua, 0.8)) - 0.02), Y2[i][1]]
			var c: Array = [(Y2[i + 1][0] as Vector3).lerp(Y2[i + 1][1], 1.0 - 0.42 * sin(PI * pow(ub, 0.8)) - 0.02), Y2[i + 1][1]]
			# R: yaş (en yeni 0 → en eski 1; eski uç incelir), G: uç tarafı keskin
			var ra := 1.0 - ua
			var rb := 1.0 - ub
			var q := [[a[0], Vector2(ua, 0.0), ra, 0.0], [c[0], Vector2(ub, 0.0), rb, 0.0], [c[1], Vector2(ub, 1.0), rb, 1.0],
				[a[0], Vector2(ua, 0.0), ra, 0.0], [c[1], Vector2(ub, 1.0), rb, 1.0], [a[1], Vector2(ua, 1.0), ra, 1.0]]
			for e in q:
				im.surface_set_color(Color(e[2], e[3], 0.5, 1.0))
				im.surface_set_uv(e[1])
				im.surface_add_vertex(mi.to_local(e[0]))
		im.surface_end()
		mi.set_instance_shader_parameter("sonum", clampf((x - 0.18) / 0.27, 0.0, 1.0)))


## Yalnız isabette: hedefte ince kesik, ortadan uçlara açılır
static func _yarik(v: Dictionary, at: Vector3, d: Vector3) -> void:
	if v.is_empty():
		return
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = at - d * 0.3
	Y.yonle(n, d)
	var m := O.mi(v, "yarik", O.akim("VAKUM"), {"yuru": 0.0, "akis": 3.0, "bosluk": 0.0})
	m.rotation.z = randf_range(0.3, 0.8)
	n.add_child(m)
	O.surec(n, 0.4, func(x: float):
		m.set_instance_shader_parameter("yuru", minf(2.0, x / 0.05 * 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.25, 0.0, 1.0)))


## İsabetten sonra film yırtılır ve metale geri akar (uçtan köke kapanır)
static func _yirt(p) -> void:
	if p == null:
		return
	var tw: Tween = p.create_tween()
	tw.tween_method(func(x: float):
		p.set_instance_shader_parameter("yuru", 2.0 - x * 2.0 / 0.25)
		p.set_instance_shader_parameter("sonum", x / 0.35), 0.0, 0.25, 0.25)
