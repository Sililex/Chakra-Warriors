extends RefCounted
## Fūton rehberi kart 075 · Fūton: Rasenrenshuriken v2: iki elde birer disk; soldaki yakında bıçak gibi keser, sonra ikisi ard arda atılır.
## Oynanış eskisiyle birebir (futon_fx_e.futon_rasenrenshuriken): menzil 34, meşguliyet 1.3, "cast" 0.9; 0.45 sn'de "slash_c" 1.3 ile
## 2.2 m önde 2.6 m kesik (0.6 hasar, knock 8, heavy, bleed 3) + zemine rüzgâr 2.6; 0.75 ve 1.00 sn'de sağ / sol disk atılır: hız 30, ömür 2.0,
## hedefe güdümlü, 0.2 hasar (knock 2, light); isabette yarıçap 6.5 * destan, 0.15 sn sonra 9 kez 0.12 sn arayla kesme (8 * güç * 0.9,
## fuuton, knock 0.5), zemine rüzgâr (r * 1.8 * destan) + yarık (r * 1.3 * destan * 0.6, 5 sn), sarsıntı 1.0.
## Görsel: plan/blender/futon/v2/futon_rasenrenshuriken.py → data/fx_futon_rasenrenshuriken.bin. Orak kanatlı iki küçük disk (sağ buz mavisi,
## sol açık turkuaz), yakın kesişte tek ince yay; uçuşta ayrı kökte kısa yay izi; uzak isabette ayrı ayrı açılan altı düz sarmal kol.
## El boşalınca eldeki disk aynı karede silinir, uçan disk aynı yerden doğar (üst üste iki disk görünmez).

const ID := "futon_rasenrenshuriken"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const TUR := ["1F7A8C", "7FE3E0", "E8FFFC"]
const CEK := ["F2FEFF", "CDF5FF", "8FDDF4", "56B8E4", "3183BE", "1F5A92"]
const DR := 1.1   # disk yarıçapı (m)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 34.0)
	pj.busy(c, 1.3)
	pj.anim(c, "cast", 0.9)
	# gecikmeli işlerde düğümler doğrudan yakalanmaz (silinmiş yakalama hatası): tutucu sözlük + is_instance_valid
	var h := {"c": c, "t": tt, "b0": null, "b1": null, "kes": -1.0}
	for k in 2:
		var b := _disk(v, k)
		O.sahne().add_child(b)
		b.global_position = pj.hand_pos(c, k == 0) + Vector3.UP * 0.6
		h["b%d" % k] = b
	var tk := Node3D.new()
	O.sahne().add_child(tk)
	O.surec(tk, 1.05, func(x: float):
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		for k in 2:
			var b = h["b%d" % k]
			if not is_instance_valid(b):
				continue
			b.global_position = pj.hand_pos(cc, k == 0) + Vector3.UP * 0.7 + cc.face_dir() * 0.3
			b.scale = Vector3.ONE * DR * clampf(x / 0.2, 0.15, 1.0)
			var e: Node3D = b.get_node("e")
			e.rotation = Vector3(0.25, 0.0, 0.0)
			# soldaki disk kesişte eğilip bıçak gibi savrulur (0.45 - 0.62 sn)
			if k == 1 and x > 0.4 and x < 0.66:
				var u := clampf((x - 0.4) / 0.22, 0.0, 1.0)
				var fd: Vector3 = cc.face_dir()
				var sd := fd.cross(Vector3.UP).normalized()
				b.global_position += fd * sin(u * PI) * 1.4 + sd * lerpf(-0.9, 0.9, u)
				e.rotation = Vector3(0.25, 0.0, lerpf(-1.2, 1.2, u))
			_don(b, x))
	Sfx.play("wind", c.global_position, 0.6)
	pj.after(0.45, func():
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		pj.anim(cc, "slash_c", 1.3)
		var at: Vector3 = cc.global_position + Vector3.UP * 1.2 + cc.face_dir() * 2.2
		_kesik(v, at, cc.face_dir())
		GroundFX.wind(at, 2.6)
		pj.hit(cc, at, 2.6, pj.inf(cc, ID, 0.6, {"knock": 8.0, "kind": "heavy", "bleed": 3.0}))
		Sfx.play("swing_blade", at, 0.9, 0.7))
	for k in 2:
		pj.after(0.75 + k * 0.25, func():
			var cc = h["c"]
			var b = h["b%d" % k]
			if not is_instance_valid(cc) or not pj.live(cc) or not is_instance_valid(b):
				if is_instance_valid(b):
					b.queue_free()
				return
			var from: Vector3 = b.global_position
			b.queue_free()
			var hedef = h["t"] if is_instance_valid(h["t"]) else null
			var body := _disk(v, k)
			body.scale = Vector3.ONE * DR
			(body.get_node("e") as Node3D).rotation.x = 0.4
			var bh := {"b": body}
			var pr = pj.shot(cc, from, pj.aim_at(cc, hedef, from), 30.0, body, pj.inf(cc, ID, 0.2, {"knock": 2.0, "kind": "light"}), hedef, false, 2.0, func(p, _h):
				var c2 = h["c"]
				if is_instance_valid(c2):
					_patla(pj, v, h, p, pj._mult_of(c2) * 0.9, VFX.epic, k))
			var yas := [0.0, 0.0]
			pr.on_tick = func(p, dt: float) -> void:
				var bd = bh["b"]
				if not is_instance_valid(bd):
					return
				yas[0] += dt
				yas[1] += dt
				_don(bd, 1.0 + yas[0])
				if yas[1] > 0.06 and O.kamera_uzak(p.global_position) < 60.0:
					yas[1] = 0.0
					_iz(v, p.global_position, (bd.get_node("e") as Node3D).global_basis, k)
			Sfx.play("whoosh", from, 0.8))


static func _disk(v: Dictionary, k: int) -> Node3D:
	var d := Node3D.new()
	var e := Node3D.new()
	e.name = "e"
	d.add_child(e)
	var ck := O.mi(v, "cekirdek", O.kutle(CEK, 1.3), {"akis": 4.0, "dalga": 0.01})
	ck.name = "ck"
	e.add_child(ck)
	var kn := O.mi(v, "kanat", O.akim("R" if k == 0 else TUR), {"akis": 6.0, "bosluk": 0.12, "salinim": 0.004})
	kn.name = "kn"
	e.add_child(kn)
	return d


## Dönüş mutlak zamanla (kare hızından bağımsız); 14 rad/sn: 60 kare/sn'de kare başı 0.23 rad, dört katlı simetride ters dönme görünmez
static func _don(d: Node3D, t: float) -> void:
	var e := d.get_node_or_null("e")
	if e == null:
		return
	(e.get_node("kn") as Node3D).rotation.y = -14.0 * t
	(e.get_node("ck") as Node3D).rotation.y = -8.0 * t


## Yakın kesik: tek ince yay, gövde önünde yatay; 0.25 sn
static func _kesik(v: Dictionary, at: Vector3, fd: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at - fd * 1.6
	kok.look_at(at + fd, Vector3.UP)
	var m := O.mi(v, "kesik", O.akim(TUR), {"akis": 12.0, "bosluk": 0.0, "yuru": 0.0})
	kok.add_child(m)
	m.rotation = Vector3(0.0, PI * 0.5, 0.15)
	O.surec(kok, 0.28, func(x: float):
		m.scale = Vector3.ONE * lerpf(2.6, 3.0, x / 0.28)
		m.set_instance_shader_parameter("yuru", clampf(x / 0.07, 0.0, 1.0) * 1.1)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.18, 0.0, 1.0)))


## Uçuş izi (gövdeden ayrı kök): kısa yay, 0.2 sn'de söner; mermi bitince yenisi doğmaz
static func _iz(v: Dictionary, p: Vector3, b: Basis, k: int) -> void:
	var m := O.mi(v, "kesik", O.akim("R" if k == 0 else TUR), {"akis": 3.0, "bosluk": 0.4})
	O.sahne().add_child(m)
	m.global_transform = Transform3D(b.orthonormalized(), p)
	m.rotate_object_local(Vector3.UP, randf() * TAU)
	O.surec(m, 0.2, func(x: float):
		m.scale = Vector3.ONE * DR * (1.0 + 0.3 * x / 0.2)
		m.set_instance_shader_parameter("sonum", x / 0.2))


## Uzak isabet: altı ayrı sarmal kol dışa açılır, kesme süresince döner; oyun etkisi eski _ren_burst ile aynı
static func _patla(pj, v: Dictionary, h: Dictionary, p: Vector3, m: float, ep: float, k: int) -> void:
	var rad := 6.5 * ep
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var sr := O.mi(v, "sarmal", O.akim("R" if k == 0 else TUR), {"akis": 9.0, "bosluk": 0.2, "yuru": 0.0})
	kok.add_child(sr)
	var ck := O.mi(v, "cekirdek", O.kutle(CEK, 1.5), {"akis": 6.0, "dalga": 0.03})
	kok.add_child(ck)
	var sr2: MeshInstance3D = null
	if O.kamera_uzak(p) < 50.0:
		sr2 = O.mi(v, "sarmal", O.akim("R" if k == 0 else TUR), {"akis": 9.0, "bosluk": 0.35, "yuru": 0.0})
		sr2.rotation = Vector3(1.1, 0.5, 0.0)
		kok.add_child(sr2)
	O.surec(kok, 1.45, func(x: float):
		var a := 1.0 - pow(1.0 - clampf(x / 0.3, 0.0, 1.0), 3.0)
		var son := clampf((x - 1.05) / 0.4, 0.0, 1.0)
		sr.scale = Vector3.ONE * rad * lerpf(0.1, 0.85, a)
		sr.rotation.y = -6.0 * x
		sr.set_instance_shader_parameter("yuru", a * 1.1)
		sr.set_instance_shader_parameter("sonum", son)
		ck.scale = Vector3.ONE * clampf(rad * 0.16, 0.5, 2.0) * (1.0 - son) * (1.0 + 0.1 * sin(x * 30.0))
		ck.rotation.y = -9.0 * x
		if sr2:
			sr2.scale = Vector3.ONE * rad * lerpf(0.1, 0.6, a)
			sr2.set_instance_shader_parameter("yuru", a * 1.1)
			sr2.set_instance_shader_parameter("sonum", son))
	var gp: Vector3 = FutonLib.floor_at(p) + Vector3.UP * 0.5
	GroundFX.wind(gp, rad * 1.8 * ep)
	if rad * 1.3 * ep >= 1.5:
		GroundFX.add(FutonLib.floor_at(gp), "cracked", rad * 1.3 * ep * 0.6, 5.0)
	var g: Vector3 = FutonLib.floor_at(p)
	if p.y - g.y < 3.0:
		O.YI.ekle(g, rad, O.YI.RUZGAR, 1.5, Vector3.ZERO, 1.2)
		if O.kamera_uzak(p) < 45.0:
			var gc: Color = FutonLib.ground_col(g)
			var toz := O.zerre(16, rad * 0.4, Vector3.UP, 70.0, 3.0, 8.0, [gc, gc.darkened(0.35)])
			O.sahne().add_child(toz)
			toz.global_position = g + Vector3.UP * 0.3
			toz.get_tree().create_timer(1.5).timeout.connect(toz.queue_free)
	Sfx.play("wind", p, 0.6)
	Sfx.play("rasengan", p, 0.7)
	if Game.world:
		Game.world.env.add_shake(1.0)
	# 9 kesme vuruşu (eski _cut_ticks): 0.15 sn sonra, 0.12 sn arayla
	var tk := Node3D.new()
	O.sahne().add_child(tk)
	tk.global_position = p
	var ht := tk.create_tween()
	ht.tween_interval(0.15)
	for i in 9:
		ht.tween_callback(func():
			var c2 = h["c"]
			if is_instance_valid(c2):
				Combat.hit_sphere(c2, p, rad, {"dmg": 8.0 * m, "element": "fuuton", "knock": 0.5, "kind": "light", "hitstop": 0.02}))
		ht.tween_interval(0.12)
	ht.tween_callback(tk.queue_free)
