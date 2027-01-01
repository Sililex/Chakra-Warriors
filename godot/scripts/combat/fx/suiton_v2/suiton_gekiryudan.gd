extends RefCounted
## Suiton: Gekiryūdan v2 (Suiton rehberi kart 102): ağızdan açılan geniş süpürme akıntısı. Palet W.
## Oynanış eskisiyle birebir (suiton_g21.gekiryudan): hedef menzili 24, yön _face, meşguliyet 1.5, "cast" hareketi, 0.35 sn sonra
## ağız + 0.5 ileriden 20 m; 1.05 sn boyunca 0.03 sn'de bir: uzanım = 20 × clamp(k / 0.22), k < 0.85 iken her 2.2 m'de 2.0 yarıçaplı
## isabet (hasar 1.0, savurma 14, kaldırma 4, ağır, yön d; aynı hedef bir kez), sarsıntı 0.3; bitişte uçta SavasSuyu 4.0.
## Görsel: plan/blender/suiton/v2/suiton_gekiryudan.py → data/fx_suiton_gekiryudan.bin. Çene önünde kalınlaşan boyun → iki yana açılıp
## yere inen tabaka → yerde çok kollu sel; önde kıvrılan köpük dudağı; yanında sarmal yörüngede sürüklenen kayalar; zeminden sökülen
## sıçramalar; uçta geniş taç; geride ince su filmi (kenardan merkeze söner) + ıslak leke. Kalıcı göl yok. Görsel hareket her kare (60+).

const ID := "suiton_gekiryudan"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const S := preload("res://scripts/combat/fx/suiton_v2/s101_110_ortak.gd")
const LEN := 20.0


static func _ss(a: float, b: float, x: float) -> float:
	return smoothstep(a, b, x)


## Blender gövdesiyle aynı profil: u (0..1) noktasında yarı en ve merkez yüksekliği
static func _en(u: float) -> float:
	return 0.32 + 2.05 * pow(_ss(0.02, 1.0, u), 0.75)


static func _zc(u: float) -> float:
	return -1.15 * _ss(0.0, 0.4, u)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 24.0)
	var d = pj._face(c, tt)
	pj.busy(c, 1.5)
	pj.anim(c, "cast", 1.0)
	var h := {"c": c}   # sonra çalışan işlevler düğümleri sözlükten alır (silinmiş yakalama hatası olmasın)
	pj.after(0.35, func():
		var c0 = h["c"]
		if not is_instance_valid(c0) or not pj.live(c0):
			return
		var from = pj._mouth_pos(c0) + d * 0.5
		var len_m = LEN
		var root := Node3D.new()
		pj.get_tree().current_scene.add_child(root)
		root.global_position = from
		root.look_at(from + d, Vector3.UP)
		h["root"] = root
		var vis := _kur(v, root, from, pj)
		Sfx.play("water", from, 0.7)
		S.ses(root, "water", 0.55, 0.55, 8.0)   # basınçlı uzun gürültü
		pj.shake(0.3)
		var seen = []
		pj.every(1.05, 0.03, func(i, k):
			if not is_instance_valid(h["root"]):
				return
			var grow = clampf(k / 0.22, 0.05, 1.0)   # ileri fışkırır
			var reach = len_m * grow
			if i % 3 == 0:
				var gt = pj.gp(from + d * randf_range(2.0, reach))
				_yirt(v, gt, d)
			var cc = h["c"]
			if is_instance_valid(cc) and pj.live(cc) and k < 0.85:
				var n = int(reach / 2.2)
				for q in n:
					for e in pj.hit(cc, from + d * (1.2 + q * 2.2), 2.0, pj.inf(cc, ID, 1.0, {"knock": 14.0, "launch": 4.0, "kind": "heavy", "element": "suiton", "dir": d}), seen):
						seen.append(e), func():
			var r0 = h["root"]
			if is_instance_valid(r0):
				var endp = pj.gp(from + d * len_m)
				r0.queue_free()
				_son(pj, v, from, endp, d)
				SavasSuyu.bas(endp, 4.0))
		_oynat(vis, h, len_m))


## Görsel kök: g (dikey ölçek = ağız yüksekliği / 1.5), gövde, kollar, ön dudak, kayalar
static func _kur(v: Dictionary, root: Node3D, from: Vector3, pj) -> Dictionary:
	var out := {}
	if v.is_empty():
		return out
	var uzak := O.kamera_uzak(from)
	var g := Node3D.new()
	root.add_child(g)
	var h: float = from.y - pj.gp(from).y
	g.scale = Vector3(1.0, clampf(h / 1.5, 0.5, 2.5), 1.0)
	var m := O.su("W", 0.6)
	var gv := O.mi(v, "govde", m, {"akis": 3.2, "dalga": 0.09, "salinim": 0.04, "kopuk": 1.0, "sonum": 0.85})
	g.add_child(gv)
	out["g"] = g
	out["govde"] = gv
	if uzak < 70.0:
		var kl := O.mi(v, "kollar", m, {"akis": 2.6, "dalga": 0.06, "salinim": 0.1, "kopuk": 1.0, "sonum": 0.85})
		g.add_child(kl)
		out["kollar"] = kl
	var on := O.mi(v, "on", m, {"akis": 4.0, "dalga": 0.05, "salinim": 0.05, "kopuk": 1.0})
	g.add_child(on)
	out["on"] = on
	var rocks := []
	if uzak < 50.0:
		for k in 9:   # sütunun yanında sarmal yörüngede sürüklenen kayalar (eski sayı ve yörünge)
			var rk := O.mi(v, "kaya%d" % (k % 3), S.kaya_mat())
			rk.scale = Vector3.ONE * randf_range(0.6, 1.4)
			root.add_child(rk)
			rk.set_meta("a", randf() * TAU)
			rk.set_meta("z", randf_range(2.0, LEN - 2.0))
			rk.set_meta("r", randf_range(1.35, 1.9))
			rk.set_meta("w", Vector3(randf_range(-6, 6), randf_range(-6, 6), randf_range(-6, 6)))
			rk.visible = false
			rocks.append(rk)
	out["rocks"] = rocks
	return out


## Her kare: önden açılma (A sırası), sonda incelip kesilme, ön dudak uçta, kayalar sarmalda
static func _oynat(vis: Dictionary, h: Dictionary, len_m: float) -> void:
	if vis.is_empty():
		return
	var g = vis["g"]
	var sy: float = g.scale.y
	O.surec(g, 1.05, func(x: float):
		if not is_instance_valid(h.get("root")):
			return
		var k := x / 1.05
		var grow := clampf(k / 0.22, 0.05, 1.0)
		var thin := 1.0 - smoothstep(0.82, 1.0, k)
		var reach := len_m * grow
		var son := (1.0 - grow) / 1.15
		(vis["govde"] as MeshInstance3D).set_instance_shader_parameter("sonum", son)
		if vis.has("kollar"):
			(vis["kollar"] as MeshInstance3D).set_instance_shader_parameter("sonum", son + 0.03)
		g.scale = Vector3(maxf(thin, 0.02), sy * maxf(thin, 0.02), 1.0)
		var on = vis["on"]
		var u := reach / LEN
		on.position = Vector3(0, _zc(u) + 0.1, -reach + 0.2)
		on.scale = Vector3(_en(u), 1.0 + 0.15 * sin(x * 30.0), 1.0)
		on.set_instance_shader_parameter("sonum", smoothstep(0.8, 0.97, k))
		for rk in vis["rocks"]:
			if not is_instance_valid(rk):
				continue
			var a = float(rk.get_meta("a")) - k * 9.0
			var z = fposmod(float(rk.get_meta("z")) + k * 26.0, len_m)
			rk.visible = z < reach and thin > 0.3
			rk.position = Vector3(cos(a), sin(a) * 0.6 - 0.5, 0) * float(rk.get_meta("r")) * maxf(thin, 0.4) + Vector3(0, 0, -z)
			rk.rotation += (rk.get_meta("w") as Vector3) / 60.0)


## Zeminden sökülen sıçrama (öne açık yelpaze) + birkaç ağır damla
static func _yirt(v: Dictionary, at: Vector3, d: Vector3) -> void:
	if v.is_empty():
		return
	var uzak := O.kamera_uzak(at)
	if uzak > 60.0:
		return
	var y := O.mi(v, "yirt", O.su("W", 0.6), {"dalga": 0.04, "salinim": 0.04, "kopuk": 1.0})
	O.sahne().add_child(y)
	y.global_position = at
	var fd := Vector3(d.x, 0, d.z).normalized()
	y.look_at(at + fd, Vector3.UP)
	var s := randf_range(0.7, 1.1) * 1.4
	O.surec(y, 0.45, func(x: float):
		var u := clampf(x / 0.12, 0.0, 1.0)
		y.scale = Vector3(s, s * (0.3 + 0.7 * u) * (1.0 - 0.5 * clampf((x - 0.2) / 0.25, 0.0, 1.0)), s)
		y.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.3, 0.0, 1.0)))
	if uzak < 30.0:
		var dm := O.damla(5, 0.4, Vector3(0, 1, 0) + fd * 0.5, 35.0, 3.0, 6.0)
		O.sahne().add_child(dm)
		dm.global_position = at + Vector3.UP * 0.3
		dm.get_tree().create_timer(1.2).timeout.connect(dm.queue_free)


## Bitiş: uçta geniş taç; geride ince su filmi (kenardan merkeze çekilir) + ıslak leke (eski iz boyları ve süreleri)
static func _son(pj, v: Dictionary, from: Vector3, endp: Vector3, d: Vector3) -> void:
	Sfx.play("water", endp, 0.8, 0.8)
	if v.is_empty():
		return
	var m := O.su("W", 0.6)
	var fd := Vector3(d.x, 0, d.z).normalized()
	if fd.length() < 0.1:
		fd = Vector3.FORWARD
	var tc := O.mi(v, "carp", m, {"dalga": 0.08, "salinim": 0.06, "kopuk": 1.0})
	O.sahne().add_child(tc)
	tc.global_position = endp
	tc.rotation.y = randf() * TAU
	O.surec(tc, 0.75, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.18, 0.0, 1.0), 3.0)
		var cek := clampf((x - 0.22) / 0.5, 0.0, 1.0)
		tc.scale = Vector3(3.6 * (0.4 + 0.6 * u) * (1.0 + 0.15 * cek), 3.0 * u * (1.0 - 0.6 * cek), 3.6 * (0.4 + 0.6 * u) * (1.0 + 0.15 * cek))
		tc.set_instance_shader_parameter("sonum", cek))
	if O.kamera_uzak(endp) < 35.0:
		var dm := O.damla(10, 1.2, Vector3.UP, 50.0, 4.0, 8.0)
		O.sahne().add_child(dm)
		dm.global_position = endp + Vector3.UP * 0.4
		dm.get_tree().create_timer(1.5).timeout.connect(dm.queue_free)
	var g0: Vector3 = pj.gp(from)
	var film := O.mi(v, "kalinti", O.su("W", 0.9), {"dalga": 0.01, "akis": 0.8, "kopuk": 0.0})
	O.sahne().add_child(film)
	film.global_position = g0 + fd * 1.0
	film.look_at(film.global_position + fd, Vector3.UP)
	film.scale = Vector3(4.4, 1.0, LEN - 1.0)
	O.surec(film, 3.2, func(x: float):
		film.set_instance_shader_parameter("sonum", clampf((x - 0.8) / 2.4, 0.0, 1.0)))
	S.islak(v, "islak", endp, Vector2(8.0, 8.0), 12.0, fd)
	S.islak(v, "islak", pj.gp(from + d * LEN * 0.5), Vector2(5.0, 16.0), 10.0, fd)
