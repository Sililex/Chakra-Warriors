extends RefCounted
## Doton: Nentsuchi Otoshi v2 (Doton rehberi kart 064): gökten inen yapışkan kil parçaları.
## Oynanış eskisiyle birebir (PathJutsu.p_doton_nentsuchi_otoshi): meşguliyet 0.8, menzil 24 (hedef yoksa 10 m ileri); 0.2 + k*0.08 sn'de
## (k 0-9) alan merkezinin +-3 m'sine birer kil parçası 12 m yukarıdan 0.35 sn'de iner; inince o noktanın 1 m üstünde 1.4 m küre
## 0.25 hasar (knock 1, light); 0.6 sn'de alan merkezinde çamur zemini (4 m, 5 sn, sahibi kullanıcı). Toprak sesi 1.0.
## Görsel: plan/blender/doton/v2/doton_nentsuchi_otoshi.py -> data/fx_doton_nentsuchi_otoshi.bin (palet K, mat kil). Alanın üstünde kalın
## kil tabakası belirir, altından iri damlalar sarkar; her parça uzun boyunla koparak düşer, düşerken uzar; yere yapışıp loblanır,
## loblar etkin kil zeminine birleşir. Zemin, çamur alanı süresince görünür kalır; üstünde yürüyenlerin ayağından kısa kil telleri uzar.

const ID := "doton_nentsuchi_otoshi"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const ZEMIN_SON := 5.6   # çamur zemini 0.6 + 5 sn


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 24.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	if not v.is_empty():
		_katman(v, at)
	var h := {"c": c}   # sonra çalışan lambda silinmiş düğümü doğrudan tutmaz
	for k in 10:
		pj.after(0.2 + k * 0.08, func():
			var q = at + Vector3(randf_range(-3, 3), 0, randf_range(-3, 3))
			if not v.is_empty():
				_dus(pj, v, q, 0.2 + k * 0.08)
			pj.after(0.35, func():
				var c2 = h["c"]
				if is_instance_valid(c2):
					pj.hit(c2, q + Vector3.UP, 1.4, pj.inf(c2, ID, 0.25, {"knock": 1.0, "kind": "light", "element": "doton"}))))
	pj.after(0.6, func():
		var c3 = h["c"]
		GroundFX.add(at, "mud", 4.0, 5.0, c3 if is_instance_valid(c3) else null)
		if not v.is_empty():
			_zemin(pj, v, at))
	Sfx.play("earth", at, 1.0)


## Üstte kalın kil tabakası: belirir, damlalar koptukça incelir, son damladan sonra kesik kenarla çözülür
static func _katman(v: Dictionary, at: Vector3) -> void:
	if O.kamera_uzak(at) > 90.0:
		return
	var k := O.mi(v, "katman", O.camur("K", 0.4), {"akis": 1.2, "dalga": 0.06, "sark": 0.0})
	O.sahne().add_child(k)
	k.global_position = at + Vector3.UP * 12.4
	k.rotation.y = randf() * TAU
	O.surec(k, 1.6, func(x: float):
		var u := clampf(x / 0.22, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - u, 3.0)
		k.scale = Vector3(0.4 + 0.6 * e, (0.4 + 0.6 * e) * (1.0 - 0.35 * clampf((x - 0.2) / 0.9, 0.0, 1.0)), 0.4 + 0.6 * e)
		k.set_instance_shader_parameter("sark", 0.25 * clampf((x - 0.1) / 0.3, 0.0, 1.0))
		k.set_instance_shader_parameter("sonum", clampf((x - 1.0) / 0.6, 0.0, 1.0)))


## Bir parça: uzun boyunla kopar, düşerken uzar (eski yol: 12 m -> 0.2 m, 0.35 sn, hızlanarak), yere yapışıp loblanır
static func _dus(pj, v: Dictionary, q: Vector3, t0: float) -> void:
	var uz := O.kamera_uzak(q)
	var K := O.camur("K", 0.4)
	var dm := O.mi(v, "damla", K, {"akis": 2.0, "dalga": 0.02})
	O.sahne().add_child(dm)
	dm.rotation.y = randf() * TAU
	var g: Vector3 = pj.gp(q + Vector3.UP * 1.0)
	var yer := g.y
	O.surec(dm, 0.35, func(x: float):
		var u := x / 0.35
		var y := q.y + 12.0 - (12.0 - 0.2) * u * u
		dm.global_position = Vector3(q.x, maxf(y, yer + 0.25), q.z)
		dm.scale = Vector3(1.0 - 0.25 * u, 1.0 + 0.9 * u, 1.0 - 0.25 * u))   # düşüşte uzar
	pj.after(0.35, func():
		Sfx.play("th_clay", g, randf_range(0.8, 1.1), 0.45)
		_yama(v, g, ZEMIN_SON - t0 - 0.35, uz)
		if uz < 30.0:
			var tz := O.toz(6, 0.3, Vector3.UP, 70.0, 1.5, 3.0, ["F3EDD3", "B9A684"], true, 0.4)
			(tz.process_material as ParticleProcessMaterial).gravity = Vector3(0, -12.0, 0)
			O.sahne().add_child(tz)
			tz.global_position = g + Vector3.UP * 0.1
			tz.get_tree().create_timer(0.6).timeout.connect(tz.queue_free))


## Yere yapışan loblu kil: ezilip yayılır, zemin süresince kalır
static func _yama(v: Dictionary, g: Vector3, kalan: float, uz: float) -> void:
	var y := O.mi(v, "yama", O.camur("K", 0.4), {"akis": 0.8, "dalga": 0.02}, uz < 25.0)
	O.sahne().add_child(y)
	y.global_position = g + Vector3.UP * 0.02
	y.rotation.y = randf() * TAU
	var s := randf_range(0.9, 1.25)
	O.surec(y, maxf(0.8, kalan) + 0.6, func(x: float):
		var u := clampf(x / 0.12, 0.0, 1.0)
		y.scale = Vector3(s * (0.35 + 0.65 * u), s * (2.2 - 1.2 * u), s * (0.35 + 0.65 * u))
		y.set_instance_shader_parameter("sonum", clampf((x - maxf(0.8, kalan)) / 0.6, 0.0, 1.0)))


## Etkin kil zemini (çamur alanı süresince) + üstünde yürüyenlerin ayağından kısa teller
static func _zemin(pj, v: Dictionary, at: Vector3) -> void:
	var z := O.mi(v, "zemin", O.camur("K", 0.4), {"akis": 0.5, "dalga": 0.015}, false)
	O.sahne().add_child(z)
	z.global_position = at + Vector3.UP * 0.015
	z.rotation.y = randf() * TAU
	var son := [0.0]
	O.surec(z, 5.0 + 0.7, func(x: float):
		var u := clampf(x / 0.4, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - u, 3.0)
		z.scale = Vector3(0.45 + 0.55 * e, 1.0, 0.45 + 0.55 * e)
		z.set_instance_shader_parameter("sonum", clampf((x - 5.0) / 0.7, 0.0, 1.0))
		if x - float(son[0]) >= 0.2 and x < 5.0 and z.is_inside_tree():
			son[0] = x
			if O.kamera_uzak(at) < 30.0:
				for f in z.get_tree().get_nodes_in_group("fighters"):
					if not is_instance_valid(f) or (f.has_method("is_dead") and f.is_dead()):
						continue
					var fp: Vector3 = f.global_position
					if Vector2(fp.x - at.x, fp.z - at.z).length() < 4.0 and absf(fp.y - at.y) < 1.0:
						var vel = f.get("velocity")
						if vel is Vector3 and Vector2(vel.x, vel.z).length() > 1.0:
							_tel(v, fp))


## Kısa kil teli: ayağın altından uzar, kopar
static func _tel(v: Dictionary, p: Vector3) -> void:
	var t := O.mi(v, "tel", O.camur("K", 0.4), {"akis": 2.0, "dalga": 0.01}, false)
	O.sahne().add_child(t)
	t.global_position = p + Vector3(randf_range(-0.15, 0.15), 0.0, randf_range(-0.15, 0.15))
	t.rotation = Vector3(randf_range(-0.3, 0.3), randf() * TAU, randf_range(-0.3, 0.3))
	O.surec(t, 0.45, func(x: float):
		var u := x / 0.45
		t.scale = Vector3(1.0 - 0.5 * u, 0.2 + 1.2 * sin(u * PI * 0.8), 1.0 - 0.5 * u)
		t.set_instance_shader_parameter("sonum", clampf((u - 0.55) / 0.45, 0.0, 1.0)))
