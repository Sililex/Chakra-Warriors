extends RefCounted
## Suiton: Suigadan v2 (Suiton rehberi kart 039, palet J): hedefin çevresinde altı kuyudan burgulu su dişleri, merkezde diş çiçeği.
## Oynanış eskisiyle birebir (suiton_g2.suigadan): 20 m hedef, meşguliyet 0.8; hedef (yoksa 8 m ön) çevresinde 3 m'de 6 kuyu;
## 0.2 + k × 0.03 sn'de her kuyudan merkeze 0.25 sn'de hızlanan diş; 0.45 sn'de merkezde 2.4 m vuruş (çarpan 1.5, itme 6,
## kaldırma 6, kanama 2), ıslak iz 6 m.
## Görsel: plan/blender/suiton/v2/suiton_suigadan.py → data/fx_suiton_suigadan.bin. Yerde çentikli kuyu ağızları döner; dişler
## burgularak merkeze saplanır; merkezde dışa açılan diş çiçeği patlar ve damlalar saçılır.

const ID := "suiton_suigadan"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const S := preload("res://scripts/combat/fx/suiton_v2/s3140.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 0.8)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 8.0)
	var cw: WeakRef = weakref(c)
	for k in 6:
		var a = k * TAU / 6.0
		var q = at + Vector3(cos(a), 0, sin(a)) * 3.0
		if not v.is_empty():
			_kuyu(v, pj.gp(q), k)
		pj.after(0.2 + k * 0.03, func(): _dis(pj, v, q, at + Vector3.UP))
	pj.after(0.45, func():
		if not v.is_empty():
			_cicek(v, at + Vector3.UP)
			S.islak(v, "islak", at, Vector2.ONE * 6.0, 4.0)
		S.damla(at + Vector3.UP, 40, 0.8, Vector3.UP, 180.0, 4.0, 9.0, "J")
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc):
			pj.hit(cc, at + Vector3.UP, 2.4, pj.inf(cc, "suiton_suigadan", 1.5, {"knock": 6.0, "launch": 6.0, "kind": "heavy", "element": "suiton", "bleed": 2.0}))
		Sfx.play("water", at, 1.3, 0.6))
	Sfx.play("water", at, 0.8)


## Kuyu ağzı: 0.12 sn'de açılır, çentikler döner, diş çıkınca 0.3 sn'de kapanır
static func _kuyu(v: Dictionary, g: Vector3, k: int) -> void:
	var p := S.parca(g + Vector3.UP * 0.03, Vector3.FORWARD)
	var m := S.mi(v, "kuyu", "J", {"akis": 2.0, "dalga": 0.03, "kopuk": 1.0})
	p.add_child(m)
	var yon := 1.0 if k % 2 == 0 else -1.0
	p.tik = func(n: S.Parca, _dt: float) -> void:
		var a := S.ease_out(n.t / 0.12)
		m.rotation.y = n.t * 6.0 * yon
		m.scale = Vector3(a, maxf(0.05, a), a)
	p.son = func(_n: S.Parca, x: float) -> void:
		m.set_instance_shader_parameter("sonum", x)
	p.omur = 0.35 + k * 0.03
	p.sonme = 0.3


## Diş: kuyudan doğar, burgularak merkeze 0.25 sn'de hızlanarak saplanır (eski izle aynı yol)
static func _dis(pj, v: Dictionary, q: Vector3, goal: Vector3) -> void:
	var g = pj.gp(q)
	var dir = (goal - g).normalized()
	S.damla(g, 14, 0.6, Vector3.UP + dir * 0.4, 30.0, 3.0, 6.5, "J")
	if v.is_empty():
		return
	var p0: Vector3 = g - dir * 0.6
	var p1: Vector3 = goal - dir * 2.0
	var n := S.parca(p0, dir)
	var m := S.mi(v, "dis", "J", {"akis": -3.0, "dalga": 0.0, "kopuk": 1.0})
	n.add_child(m)
	n.tik = func(x: S.Parca, _dt: float) -> void:
		var k := clampf(x.t / 0.25, 0.0, 1.0)
		x.global_position = p0.lerp(p1, k * k)
		m.rotation.z = x.t * 14.0   # burgu
		m.scale = Vector3.ONE * maxf(0.05, S.ease_out(x.t / 0.06))
		m.set_instance_shader_parameter("sonum", clampf((x.t - 0.25) / 0.08, 0.0, 1.0))
	n.omur = 0.33
	n.sonme = 0.01


## Diş çiçeği: 0.12 sn'de dışa açılır, 0.5 sn'de dişler uçtan kopar
static func _cicek(v: Dictionary, p: Vector3) -> void:
	var n := S.parca(p, Vector3.FORWARD)
	var m := S.mi(v, "cicek", "J", {"akis": -2.5, "dalga": 0.02, "salinim": 0.05, "kopuk": 1.0})
	n.add_child(m)
	n.rotate_y(randf() * TAU)
	n.tik = func(x: S.Parca, _dt: float) -> void:
		var a := S.ease_out(x.t / 0.12)
		m.scale = Vector3(maxf(0.05, a), maxf(0.05, a * (1.0 + 0.15 * sin(x.t * 30.0) * (1.0 - a))), maxf(0.05, a))
		m.set_instance_shader_parameter("sonum", clampf((x.t - 0.2) / 0.35, 0.0, 1.0))
	n.omur = 0.6
	n.sonme = 0.01
