extends RefCounted
## Fūton: Shinkū Taigyoku v2 (Fūton rehberi kart 018, palet H): tek derin nefesten ağır vakum topu (Danzō).
## Oynanış eskisiyle birebir (futon_g6.futon_shinku_taigyoku): meşguliyet 1.0, hedef 28 m, 0.4 sn sonra ağız + 1.2 m önden
## tek mermi (hız 24, ömür 1.6, yarıçap 1.4, hasar 1.8, savurma 24, kaldırma 6, ağır, hitstop 0.05), isabette sarsıntı 0.75.
## Görsel: plan/blender/futon/v2/futon_shinku_taigyoku.py → data/fx_futon_shinku_taigyoku.bin. Nefes: hava dıştan ağza
## çekilir (0-0.4 sn), yerdeki toz içe yönelir. Top: kalın çeper + önde bombe, ardında öne sıkışan ince halkalar; ortası açık.
## İz ayrı kökte. Temas: önce merkeze kısa çekilme (0.08 sn), sonra güçlü dış halka. Küçük mermi serisine bölünmez.

const ID := "futon_shinku_taigyoku"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f11_20_yer.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var h := {"c": c}   # gecikmeli işlerde düğüm doğrudan yakalanmaz
	_cek(pj, h, v)
	h["tt"] = pj.tg(c, t, 28.0)
	pj.after(0.4, func():
		var cc = Y.al(h, "c")
		if cc == null or not pj.live(cc):
			return
		var from = pj._mouth_pos(cc) + cc.face_dir() * 1.2
		var ad: Vector3 = pj.aim_at(cc, Y.al(h, "tt"), from)
		var kok := _govde(v)
		var pr = pj.shot(cc, from, ad, 24.0, kok, pj.inf(cc, ID, 1.8, {"knock": 24.0, "launch": 6.0, "kind": "heavy", "element": "fuuton", "hitstop": 0.05}), null, false, 1.6, func(p, _h):
			_patla(v, p, ad)
			pj.shake(0.75))
		pr.radius = 1.4
		_iz(pr, v, from)
		Y.mercek(from, 2.2, 0.12, 1.5)
		Sfx.play("boom", from, 1.6, 0.4))   # tek tok atış
	Sfx.play("wind", c.global_position, 0.5)


## Derin nefes: on şerit dıştan ağza akar (kökten uca açılır), son 0.1 sn'de söner; önündeki toz içe yönelir
static func _cek(pj, h: Dictionary, v: Dictionary) -> void:
	var c0 = Y.al(h, "c")
	if c0 == null:
		return
	Sfx.play("wind", c0.global_position, 0.35, 0.6)   # uzun emiş
	if v.is_empty():
		return
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var m := O.mi(v, "cek", O.akim("H"), {"yuru": 0.0, "akis": 7.0, "bosluk": 0.4})
	kok.add_child(m)
	kok.global_position = pj._mouth_pos(c0)
	O.surec(kok, 0.42, func(x: float):
		var cc = Y.al(h, "c")
		if cc:
			kok.global_position = pj._mouth_pos(cc)
			Y.yonle(kok, cc.face_dir())
		m.set_instance_shader_parameter("yuru", minf(2.0, x / 0.3 * 1.1))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.32) / 0.1, 0.0, 1.0))
		m.scale = Vector3.ONE * (1.15 - 0.3 * x / 0.42))
	pj.after(0.1, func():
		var cc = Y.al(h, "c")
		if cc:
			Y.tepki(cc.global_position + cc.face_dir() * 2.5, -cc.face_dir(), 2.5, 0.3, 2.6))


## Top (-Z ileri): kabuk yavaş döner (60 FPS'de ters dönüş yanılsaması yok); üç iç halka arkadan öne sıkışıp küçülür (döngü)
static func _govde(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	if v.is_empty():
		return kok
	var k := O.mi(v, "kabuk", O.akim("H"), {"yuru": 0.0, "akis": 4.0, "bosluk": 0.15})
	kok.add_child(k)
	var icler: Array = []
	for i in 3:
		var r := O.mi(v, "ic%d" % i, O.akim("H"), {"akis": 6.0, "bosluk": 0.3})
		kok.add_child(r)
		icler.append(r)
	O.surec(k, 3.0, func(x: float):
		k.set_instance_shader_parameter("yuru", minf(2.0, x / 0.08 * 2.0))
		k.rotation.z = x * 1.4
		var gir := minf(1.0, x / 0.1)
		k.scale = Vector3.ONE * (0.5 + 0.5 * gir) * Vector3(1.0 + 0.04 * sin(x * 22.0), 1.0 - 0.04 * sin(x * 22.0), 1.0)
		for i in 3:
			var r: MeshInstance3D = icler[i]
			var f := fmod(x * 3.2 + i / 3.0, 1.0)   # 0 arkada → 1 önde
			r.position = Vector3(0, 0, lerpf(0.9, -0.7, f))
			r.scale = Vector3.ONE * lerpf(1.15, 0.7, f) * gir
			r.rotation.z = -x * 2.0 + i
			r.set_instance_shader_parameter("sonum", clampf((f - 0.75) / 0.25, 0.0, 1.0)))
	return kok


## İz: ayrı kök (dünyada), topun arkasından uzar; mermi bitince son geçerli yerinde söner. Alçakta yer tozu içe yönelir.
static func _iz(pr, v: Dictionary, from: Vector3) -> void:
	if v.is_empty() or O.kamera_uzak(from) > 80.0:
		return
	var iz := O.mi(v, "iz", O.akim("H"), {"bosluk": 0.4, "akis": 8.0})
	O.sahne().add_child(iz)
	iz.visible = false
	var h := {"iz": iz, "t": 0.0}
	pr.on_tick = func(p, dt: float) -> void:
		var z = Y.al(h, "iz")
		if z == null:
			return
		var L: float = clampf(p.global_position.distance_to(from) - 0.3, 0.0, 3.5)
		z.global_transform = p.global_transform
		z.global_basis = z.global_basis.orthonormalized()
		z.position += z.global_basis.z * 0.4
		z.scale = Vector3(1.0, 1.0, maxf(0.01, L))
		z.visible = L > 0.02
		h["t"] += dt
		if h["t"] > 0.09:
			h["t"] = 0.0
			Y.tepki(p.global_position, -p.vel, 2.0, 0.4, 2.2)
	pr.tree_exiting.connect(func():
		var z = Y.al(h, "iz")
		if z and z.is_inside_tree():
			O.surec(z, 0.25, func(x: float):
				z.set_instance_shader_parameter("sonum", x / 0.25)))


## Temas: içteki halkalar merkeze çekilir (0-0.08), sonra kalın dış halka açılır (0.08-0.45), kırılma + çevre tepkisi
static func _patla(v: Dictionary, p: Vector3, ad: Vector3) -> void:
	Sfx.play("boom", p, 1.1, 0.7)
	Sfx.play("wind", p, 0.6, 0.8)
	Y.mercek(p, 3.2, 0.25, 1.6)
	Y.tepki(p, ad, 4.5, 1.0, 3.0)
	if v.is_empty():
		return
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = p
	Y.yonle(n, ad)
	var ic := O.mi(v, "ic1", O.akim("H"), {"akis": 8.0, "bosluk": 0.2})
	var sk := O.mi(v, "sok", O.akim("H"), {"akis": 6.0, "bosluk": 0.1, "yuru": 0.0})
	n.add_child(ic)
	n.add_child(sk)
	sk.visible = false
	O.surec(n, 0.5, func(x: float):
		var u := clampf(x / 0.08, 0.0, 1.0)
		ic.scale = Vector3.ONE * lerpf(1.6, 0.15, u * u)
		ic.set_instance_shader_parameter("sonum", clampf((x - 0.06) / 0.04, 0.0, 1.0))
		if x >= 0.08:
			sk.visible = true
			var w := clampf((x - 0.08) / 0.37, 0.0, 1.0)
			var e := 1.0 - pow(1.0 - w, 3.0)
			sk.scale = Vector3(0.6 + 3.4 * e, 0.6 + 3.4 * e, 1.0)
			sk.rotation.z = x * 0.8
			sk.set_instance_shader_parameter("yuru", minf(2.0, w * 12.0))
			sk.set_instance_shader_parameter("sonum", clampf((w - 0.35) / 0.65, 0.0, 1.0)))
