extends RefCounted
## Fūton rehberi kart 072 · Oyako Rasengan v2: iki bedenin birlikte ittiği TEK dev Rasengan (ayrı küre yok, ikinci klon yok).
## Oynanış eskisiyle birebir (futon_fx_e.oyako_rasengan): hedef menzili 12, meşguliyet 1.4; küre gövdenin 1.1 m üstünde, 0.9 m önde,
## 0.45 m yanda doğar, 0.7 sn'de 4 katına büyür; 0.8 sn'de hedefe (yoksa 10 m öne) 0.25 sn'de itilir; varışta 3.5 m alanda hasar 2.6
## (knock 24, launch 3, heavy, hitstop 0.12), zemine rüzgâr (5 m) + yarık zemin (2.1 m, 5 sn), sarsıntı 0.7; küre 0.25 sn'de söner.
## Görsel: plan/blender/futon/v2/oyako_rasengan.py → data/fx_oyako_rasengan.bin. Yumak gibi saran sarmal lifler + parlak iç kütle + dışa ışınlar;
## kullanıcının iki avucundan ve yandaki ebeveynin avucundan (klonun durduğu yer) küreye lif akar; temasta lifler itiş ekseni etrafında
## dışa kıvrılarak açılır (öğüten sarmal) + basınç halkası; yerde rüzgâr izi ve yarık.

const ID := "oyako_rasengan"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const IC := ["F6FFFF", "D8F7FF", "9EE2F7", "62C0EA", "3A8FCB", "23639F"]
const R0 := 0.33   # eski çekirdek yarıçapı (ölçek 1); 4 katına büyür


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 1.4)
	var d: Vector3 = pj._face(c, tt)
	var side := d.cross(Vector3.UP).normalized()
	var ebeveyn: Vector3 = c.global_position + side * 0.9 + Vector3.UP * 1.1   # klonun avucu
	var ras := _kure(v)
	O.sahne().add_child(ras)
	ras.global_position = c.global_position + Vector3.UP * 1.1 + d * 0.9 + side * 0.45
	ras.look_at(ras.global_position + d, Vector3.UP)
	ras.scale = Vector3.ONE * R0
	var akis: Array = []
	for i in 3:
		var a := O.mi(v, "el_akis", O.akim("R"), {"akis": 8.0, "bosluk": 0.3, "yuru": 0.0})
		O.sahne().add_child(a)
		akis.append(a)
	# gecikmeli işlerde düğümler doğrudan yakalanmaz (silinmiş yakalama hatası): tutucu sözlük + is_instance_valid
	var h := {"c": c, "t": tt, "ras": ras}
	var tk := Node3D.new()   # her kare güncelleyici (küre büyür, döner, eller beslenir)
	O.sahne().add_child(tk)
	O.surec(tk, 0.8, func(x: float):
		var r = h["ras"]
		if not is_instance_valid(r):
			return
		var k := clampf(x / 0.7, 0.0, 1.0)
		r.scale = Vector3.ONE * R0 * lerpf(1.0, 4.0, k * k * (3.0 - 2.0 * k) * 0.35 + k * 0.65)
		_don(r, x, 1.0)
		var cp: Vector3 = r.global_position
		var rr: float = r.scale.x
		var cc = h["c"]
		var kaynak := [pj.hand_pos(cc, true), pj.hand_pos(cc, false), ebeveyn] if is_instance_valid(cc) and pj.live(cc) else []
		for i in akis.size():
			var a = akis[i]
			if not is_instance_valid(a):
				continue
			if i >= kaynak.size():
				a.visible = false
				continue
			var hp: Vector3 = kaynak[i]
			var uc: Vector3 = cp + (hp - cp).normalized() * rr * 0.85
			_ger(a, hp, uc)
			a.set_instance_shader_parameter("yuru", clampf(x / 0.25, 0.0, 1.0) * 1.1)
			a.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.2, 0.0, 1.0)))
	tk.tree_exiting.connect(func():
		for a in akis:
			if is_instance_valid(a):
				a.queue_free())
	pj.after(0.8, func():
		var r = h["ras"]
		var cc = h["c"]
		if not is_instance_valid(r):
			return
		if not is_instance_valid(cc) or not pj.live(cc):
			r.queue_free()
			return
		var hedef = h["t"]
		var from: Vector3 = r.global_position
		var dest: Vector3 = (hedef.global_position + Vector3.UP if is_instance_valid(hedef) else from + d * 10.0)
		var ileri := (dest - from).normalized() if dest.distance_to(from) > 0.1 else d
		r.look_at(r.global_position + ileri, Vector3.UP if absf(ileri.y) < 0.95 else Vector3.RIGHT)
		var tw: Tween = r.create_tween()
		tw.tween_method(func(u: float):
			var r2 = h["ras"]
			if is_instance_valid(r2):
				r2.global_position = from.lerp(dest, u)
				_don(r2, 0.8 + u * 0.25, 1.6), 0.0, 1.0, 0.25)
		tw.tween_callback(func():
			var c2 = h["c"]
			if is_instance_valid(c2):
				pj.hit(c2, dest, 3.5, pj.inf(c2, ID, 2.6, {"knock": 24.0, "launch": 3.0, "kind": "heavy", "hitstop": 0.12}))
			_ogut(v, dest, ileri)
			GroundFX.wind(dest, 5.0)
			GroundFX.add(FutonLib.floor_at(dest), "cracked", 3.5 * 0.6, 5.0)
			pj.shake(0.7))
		tw.tween_method(func(u: float):
			var r2 = h["ras"]
			if not is_instance_valid(r2):
				return
			r2.scale = Vector3.ONE * R0 * 4.0 * maxf(0.0125, 1.0 - u)
			_don(r2, 1.05 + u * 0.25, 2.0)
			for m in r2.get_children():
				(m as GeometryInstance3D).set_instance_shader_parameter("sonum", u), 0.0, 1.0, 0.25)
		tw.tween_callback(r.queue_free))
	Sfx.play("rasengan", c.global_position, 0.8)
	Sfx.play("wind", c.global_position, 0.7, 0.5)    # iki nefes
	pj.after(0.18, func(): Sfx.play("wind", ebeveyn, 0.8, 0.45))


static func _kure(v: Dictionary) -> Node3D:
	var k := Node3D.new()
	var ic := O.mi(v, "ic", O.kutle(IC, 1.35), {"akis": 4.0, "dalga": 0.02})
	ic.name = "ic"
	k.add_child(ic)
	var lf := O.mi(v, "lif", O.akim("R"), {"akis": 7.0, "bosluk": 0.25})
	lf.name = "lif"
	k.add_child(lf)
	var isn := O.mi(v, "isin", O.akim("R"), {"akis": 10.0, "bosluk": 0.4})
	isn.name = "isin"
	k.add_child(isn)
	return k


## Tek merkez dönmeye devam eder (mutlak zamanla); hız = itişte artar
static func _don(k: Node3D, t: float, hiz: float) -> void:
	var lf: Node3D = k.get_node_or_null("lif")
	if lf:
		lf.rotation = Vector3(0.4 * sin(t * 1.3), -11.0 * t * hiz, 0.0)
	var ic: Node3D = k.get_node_or_null("ic")
	if ic:
		ic.rotation.y = -6.0 * t * hiz
	var isn: Node3D = k.get_node_or_null("isin")
	if isn:
		isn.rotation.y = 4.0 * t
		isn.scale = Vector3.ONE * (1.0 + 0.12 * sin(t * 31.0))


## el_akis lifi (modelde 0 → +X 1 m) a noktasından b noktasına gerilir
static func _ger(m: MeshInstance3D, a: Vector3, b: Vector3) -> void:
	var x := b - a
	var L := maxf(0.05, x.length())
	var xn := x / L
	var up := Vector3.UP if absf(xn.y) < 0.95 else Vector3.FORWARD
	var z := xn.cross(up).normalized()
	var y := z.cross(xn).normalized()
	m.global_transform = Transform3D(Basis(xn * L, y * L * 0.5, z * L * 0.5), a)


## Temas: lifler itiş ekseni etrafında dışa kıvrılarak açılır + basınç halkası + yerde iz / toz
static func _ogut(v: Dictionary, p: Vector3, ileri: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	kok.look_at(p + ileri, Vector3.UP if absf(ileri.y) < 0.95 else Vector3.RIGHT)
	var og := O.mi(v, "ogut", O.akim("R"), {"akis": 10.0, "bosluk": 0.2, "yuru": 0.0})
	kok.add_child(og)
	var hl := O.mi(v, "halka", O.akim("R"), {"akis": 6.0, "bosluk": 0.1})
	kok.add_child(hl)
	O.surec(kok, 0.65, func(x: float):
		var ac := 1.0 - pow(1.0 - clampf(x / 0.3, 0.0, 1.0), 3.0)
		var son := clampf((x - 0.3) / 0.35, 0.0, 1.0)
		og.scale = Vector3(1.0, 1.0, 1.0) * lerpf(0.6, 4.5, ac)
		og.rotation.z = 9.0 * x
		og.set_instance_shader_parameter("yuru", ac * 1.1)
		og.set_instance_shader_parameter("sonum", son)
		hl.scale = Vector3.ONE * lerpf(0.8, 5.0, ac)
		hl.rotation.y = 0.0
		hl.rotation.z = -3.0 * x
		hl.set_instance_shader_parameter("sonum", clampf(x / 0.45, 0.0, 1.0)))
	var g: Vector3 = FutonLib.floor_at(p)
	if p.y - g.y < 4.0:
		var yon := Vector3(ileri.x, 0.0, ileri.z).normalized()
		O.YI.ekle(g, 5.0, O.YI.RUZGAR, 1.5, yon, 1.2)
		O.YI.ekle(g, 2.2, O.YI.YARIK, 8.0)
		if O.kamera_uzak(p) < 50.0:
			var gc: Color = FutonLib.ground_col(g)
			var toz := O.zerre(18, 1.0, Vector3.UP + yon, 55.0, 3.0, 7.0, [gc, gc.darkened(0.35)])
			O.sahne().add_child(toz)
			toz.global_position = g + Vector3.UP * 0.3
			toz.get_tree().create_timer(1.5).timeout.connect(toz.queue_free)
	Sfx.play("rasengan", p, 0.6)
