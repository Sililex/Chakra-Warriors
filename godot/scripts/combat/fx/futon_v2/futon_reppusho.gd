extends RefCounted
## Fūton: Reppūshō v2 (Fūton rehberi kart 014, palet H): iki avucun buluştuğu düzlemden kopan dar basınç halkası.
## Oynanış eskisiyle birebir (futon_g2.futon_reppusho): meşguliyet 0.5, "push" hareketi, hedef 24 m, 0.16 sn sonra mermi
## (hız 30, ömür 1.6, yarıçap 0.35 + 1.3*0.4, hasar 0.8, savurma 18 + kaldırma 4, ağır, hitstop 0.05), isabette sarsıntı 0.35.
## Görsel: plan/blender/futon/v2/futon_reppusho.py → data/fx_futon_reppusho.bin. Alkış yayları ellerin arasında kapanır →
## halka (kalın ön yay + arkada kesik ince halka) uçar; iz ayrı kökte, el tarafında kısa boşlukla başlar, erken çarpışmada
## son geçerli noktada kalıp söner; temasta halka genişleyip çeperden dağılır. Her hareket kare kare (60+ FPS).

const ID := "futon_reppusho"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f11_20_yer.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.5)
	pj.anim(c, "push", 1.6)
	var tt = pj.tg(c, t, 24.0)
	var from = pj.hand_pos(c, true)
	var h := {"c": c, "tt": tt}   # gecikmeli işlerde düğüm doğrudan yakalanmaz
	_cirp(pj, h, v)
	pj.after(0.16, func():
		var cc = Y.al(h, "c")
		if cc == null or not pj.live(cc):
			return
		var info = {"knock": 8.0 * 1.3, "kind": "heavy", "element": "fuuton", "hitstop": 0.05}
		info.merge({"knock": 18.0, "launch": 4.0}, true)
		var ad = pj.aim_at(cc, Y.al(h, "tt"), from)
		var kok := _govde(v)
		var pr = pj.shot(cc, from, ad, 30.0, kok, pj.inf(cc, ID, 0.8, info), null, false, 1.6, func(p, _h):
			_acil(v, p, ad)
			pj.shake(0.35))
		pr.radius = 0.35 + 1.3 * 0.4
		_iz(pr, v, from))
	Sfx.play("wind", c.global_position, 1.3)


## Alkış: iki basınç yayı ellerin arasında birbirine kapanır (0-0.16 sn), buluşma karesinde kısa kırılma + kuru alkış
static func _cirp(pj, h: Dictionary, v: Dictionary) -> void:
	if v.is_empty():
		return
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var yaylar: Array = []
	for s in [1.0, -1.0]:
		var m := O.mi(v, "cirp", O.akim("H"), {"bosluk": 0.0, "akis": 6.0, "yuru": 0.0})
		m.scale = Vector3(s, 1.0, 1.0)
		kok.add_child(m)
		yaylar.append(m)
	var c0 = Y.al(h, "c")
	if c0:
		kok.global_position = (pj.hand_pos(c0, true) + pj.hand_pos(c0, false)) * 0.5
	var kh := {"k": kok}
	O.surec(kok, 0.3, func(x: float):
		var cc = Y.al(h, "c")
		if cc:
			kok.global_position = (pj.hand_pos(cc, true) + pj.hand_pos(cc, false)) * 0.5
			Y.yonle(kok, cc.face_dir())
		var u := clampf(x / 0.16, 0.0, 1.0)
		for i in 2:
			var m: MeshInstance3D = yaylar[i]
			var s := 1.0 if i == 0 else -1.0
			m.position = Vector3(s * 0.3 * (1.0 - u * u), 0, 0)
			m.set_instance_shader_parameter("yuru", minf(2.0, u * 3.0))
			m.set_instance_shader_parameter("sonum", clampf((x - 0.16) / 0.14, 0.0, 1.0)))
	pj.after(0.16, func():
		var k = Y.al(kh, "k")
		if k:
			Y.mercek(k.global_position, 0.9, 0.12, 1.4)
			Sfx.play("guard", k.global_position, 1.6, 0.5))


## Mermi gövdesi (-Z ileri): halka; dönüş yavaş (60 FPS'de ters dönüş yanılsaması yok), ön yay ilk 3 karede açılır
static func _govde(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	if v.is_empty():
		return kok
	var h := O.mi(v, "halka", O.akim("H"), {"bosluk": 0.0, "akis": 5.0, "yuru": 0.0})
	kok.add_child(h)
	var yas := [0.0]
	O.surec(h, 1.6 * 1.8, func(x: float):
		yas[0] = x
		h.set_instance_shader_parameter("yuru", minf(2.0, x / 0.05 * 2.0))
		h.rotation.z = x * 2.6
		var n := 1.0 + 0.06 * sin(x * 31.0)
		h.scale = Vector3(n, n, 1.0) * (0.55 + 0.45 * minf(1.0, x / 0.08)))
	return kok


## İz: ayrı kök (dünyada), halkanın arkasından uzar; el tarafında 0.5 m boşluk. Mermi bitince son yerinde söner.
static func _iz(pr, v: Dictionary, from: Vector3) -> void:
	if v.is_empty() or O.kamera_uzak(from) > 70.0:
		return
	var iz := O.mi(v, "iz", O.akim("H"), {"bosluk": 0.35, "akis": 9.0})
	O.sahne().add_child(iz)
	iz.visible = false
	var h := {"iz": iz, "t": 0.0}
	pr.on_tick = func(p, dt: float) -> void:
		var z = Y.al(h, "iz")
		if z == null:
			return
		var L: float = clampf(p.global_position.distance_to(from) - 0.5, 0.0, 2.6)
		z.global_transform = p.global_transform
		z.global_basis = z.global_basis.orthonormalized()
		z.scale = Vector3(1.0, 1.0, maxf(0.01, L))
		z.visible = L > 0.02
		h["t"] += dt
		if h["t"] > 0.1:   # alçak uçuşta altındaki zemin gecikmeli tepki verir
			h["t"] = 0.0
			Y.tepki(p.global_position, p.vel, 1.2, 0.35, 1.4)
	pr.tree_exiting.connect(func():
		var z = Y.al(h, "iz")
		if z == null or not z.is_inside_tree():
			return
		O.surec(z, 0.22, func(x: float):
			z.set_instance_shader_parameter("sonum", x / 0.22)))


## Temas: halka genişleyip çeperden dağılır (0.3 sn), kısa kırılma, yere yakınsa toz / çimen / su
static func _acil(v: Dictionary, p: Vector3, ad: Vector3) -> void:
	Sfx.play("wind", p, 1.7, 0.6)
	if v.is_empty():
		return
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = p
	Y.yonle(n, ad)
	var a := O.mi(v, "acil", O.akim("H"), {"bosluk": 0.2, "akis": 7.0})
	n.add_child(a)
	a.rotation.z = randf() * TAU
	O.surec(n, 0.32, func(x: float):
		var u := x / 0.32
		var e := 1.0 - pow(1.0 - u, 3.0)
		a.scale = Vector3(0.5 + 1.6 * e, 0.5 + 1.6 * e, 1.0 + 0.6 * e)
		a.position = Vector3(0, 0, -0.5 * e)
		a.set_instance_shader_parameter("sonum", clampf((u - 0.3) / 0.7, 0.0, 1.0)))
	Y.mercek(p, 1.6, 0.14, 1.2)
	Y.tepki(p, ad, 2.2, 0.8)
