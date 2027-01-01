extends RefCounted
## Suiton: Mizu Shibari v2 (Suiton rehberi kart 063): eller kapanırken iki su ucu yay çizerek hedefin iki yanına ulaşır; şeritler gövdede
## çaprazlanıp sarılır (yanlardan önde düğüme doğru belirir; bedene / bileğe yakın yassı, düğümden sarkan uçlar yuvarlak); 3 sn gerili
## durur (nabız gibi sıkar); kurtuluşta düğüm gevşer, kuşak açılıp düşer, sarkan uçlardan su akar, yerde kısa ıslak leke.
## Oynanış eskisiyle birebir (suiton_g19.mizu_shibari): menzil 16, meşguliyet 0.6, hedef yoksa çıkar, bağ 3.0 sn, 3 sn boyunca 0.5 sn'de
## bir 0.12 hasar (itme 0, hafif). Kuşak hedefin çocuğu: itilen / taşınan hedefle gider, hedef silinince birlikte silinir.
## Görsel: plan/blender/suiton/v2/suiton_mizu_shibari.py → data/fx_suiton_mizu_shibari.bin

const ID := "suiton_mizu_shibari"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const SO := preload("res://scripts/combat/fx/suiton_v2/s6170_ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 0.6)
	if tt == null:
		return
	var v := O.yukle(ID)
	var at = tt.global_position
	var bs = ClanJutsu.body_scale(tt)
	if not v.is_empty():
		for sag in [true, false]:
			_uc(pj, c, tt, v, sag, bs)
		_kusak(pj, tt, v, bs, c.global_position)
	pj.st(tt, "bind", 3.0)
	var cw = weakref(c)
	var tw2 = weakref(tt)
	pj.every(3.0, 0.5, func(_i, _k):
		var cc = cw.get_ref()
		var x = tw2.get_ref()
		if cc != null and x != null and pj.live(x):
			x.take_hit(pj.inf(cc, ID, 0.12, {"knock": 0.0, "kind": "light", "element": "suiton"})), Callable())
	Sfx.play("water", at, 0.9)


## Bir su ucu: elden çıkıp yana yay çizerek hedefin o yanına uzanır (0.38 sn, eski kamçı ritmi), sonra kuyruğu elden kopup sarmala akar
static func _uc(pj, c: Node3D, tt: Node3D, v: Dictionary, sag: bool, bs: float) -> void:
	var ip := SO.yol_govde(v, "ip", "W", 1.0, 0.6, {"dalga": 0.02, "akis": 4.0, "salinim": 0.04})
	var h0: Vector3 = pj.hand_pos(c, sag)
	var sgn := 1.0 if sag else -1.0
	var h := {"c": c, "t": tt}   # sonra çalışan lambda düğümleri sözlükten alır
	O.surec(ip, 0.38, func(x: float):
		var tt2 = SO.al(h, "t")
		if tt2 == null or SO.al(h, "c") == null:
			ip.visible = false
			return
		var k := x / 0.38
		var chest: Vector3 = tt2.global_position + Vector3.UP * tt2.height * 0.55
		var sd: Vector3 = (chest - h0).cross(Vector3.UP).normalized() * sgn
		var hedef := chest + sd * 0.42 * bs   # hedefin o yanı
		var mid := h0.lerp(hedef, 0.5) + Vector3.UP * 1.3 + sd * 1.2
		var u1 := clampf(k * 2.2, 0.02, 1.0)
		var u0 := clampf(k * 2.2 - 1.2, 0.0, u1 - 0.02)
		var o := PackedVector3Array()
		o.resize(24)
		for s in 24:
			var u := lerpf(u0, u1, s / 23.0)
			o[s] = h0.lerp(mid, u).lerp(mid.lerp(hedef, u), u)
		SO.yol_ver(ip, o)
		ip.set_instance_shader_parameter("sonum", clampf((k - 0.8) / 0.2, 0.0, 1.0) * 0.6))
	Sfx.play("water", h0, 1.4, 0.4)


## Kuşak: hedefin çocuğu (boy / gövde ölçeğine göre), yanlardan düğüme doğru belirir; 3 sn gerili; sonra gevşeyip çözülür
static func _kusak(pj, tt: Node3D, v: Dictionary, bs: float, yapan: Vector3) -> void:
	var root := Node3D.new()
	tt.add_child(root)
	var hy: float = tt.height / 1.75
	var ks := O.mi(v, "kusak", O.su("W"), {"dalga": 0.015, "akis": 1.6, "salinim": 0.0, "sonum": 1.0})
	root.add_child(ks)
	var yon: Vector3 = yapan - tt.global_position
	yon.y = 0.0
	if yon.length() > 0.1:   # düğüm (modelde -Z) yapana bakar
		root.global_basis = Basis.looking_at(yon.normalized(), Vector3.UP)
	var bitti := {"t": -1.0, "p": Vector3.ZERO, "tt": tt}
	O.surec(root, 3.6, func(x: float):
		var tt2 = SO.al(bitti, "tt")
		if tt2 == null:
			return
		if bitti["t"] < 0.0 and (x >= 3.0 or not pj.live(tt2)):   # kurtuluş (süre ya da hedef düştü)
			bitti["t"] = x
			bitti["p"] = root.global_position
			_coz(pj, v, root, bs, hy)
		if bitti["t"] < 0.0:
			var ac := clampf(x / 0.3, 0.0, 1.0)
			ks.set_instance_shader_parameter("sonum", 1.0 - ac)   # yanlardan (A yüksek) düğüme (A düşük) doğru sarılır
			var sik := 1.0 - 0.035 * (0.5 + 0.5 * sin(x * 9.0)) * ac   # gerilim nabzı
			var kap := 1.0 + 0.35 * (1.0 - ac) * (1.0 - ac)               # dıştan içe kapanır
			root.scale = Vector3(bs * sik * kap, hy, bs * sik * kap)
		else:
			var u := clampf((x - bitti["t"]) / 0.55, 0.0, 1.0)
			root.scale = Vector3(bs * (1.0 + 0.3 * u), hy * (1.0 - 0.12 * u), bs * (1.0 + 0.3 * u))   # düğüm gevşer, kuşak açılır
			root.position.y = -0.25 * u * u * hy
			ks.set_instance_shader_parameter("sonum", u)
			if u >= 1.0:
				root.queue_free())


## Kurtuluş: sarkan iki uçtan su akar, damlalar; yerde kısa ıslak leke
static func _coz(pj, v: Dictionary, root: Node3D, bs: float, hy: float) -> void:
	var p: Vector3 = root.global_position
	var fd: Vector3 = -root.global_basis.z.normalized()
	var sd: Vector3 = root.global_basis.x.normalized()
	for sx in [-1.0, 1.0]:
		var ak := O.mi(v, "akinti", O.su("W"), {"dalga": 0.02, "akis": -5.0, "salinim": 0.03})
		O.sahne().add_child(ak)
		var bas: Vector3 = p + Vector3.UP * 0.68 * hy + fd * 0.38 * bs + sd * 0.1 * sx * bs
		ak.global_position = bas
		O.surec(ak, 0.7, func(x: float):
			var u := clampf(x / 0.25, 0.0, 1.0)
			ak.scale = Vector3(bs, maxf(0.02, u) * 0.68 * hy, bs)
			ak.global_position = bas - Vector3.UP * clampf((x - 0.3) / 0.4, 0.0, 1.0) * 0.5
			ak.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.35, 0.0, 1.0)))
	if O.kamera_uzak(p) < 35.0:
		var d := O.damla(10, 0.3 * bs, Vector3.DOWN, 40.0, 0.5, 2.0, ["C3F4FA", "289BBF"])
		O.sahne().add_child(d)
		d.global_position = p + Vector3.UP * 1.0 * hy
		d.get_tree().create_timer(1.3).timeout.connect(d.queue_free)
	var g: Vector3 = pj.gp(p)
	SO.islak(v, "islak", g, 1.4 * bs, 5.0)
	O.YI.ekle(g, 1.4 * bs, O.YI.SU, 5.0)
	Sfx.play("water", p, 1.0)
