extends RefCounted
## Suiton: Suidan no Jutsu v2 (Suiton rehberi kart 038, palet J): kısa boyunlu tek ağız mermisi.
## Oynanış eskisiyle birebir (suiton_g3.suidan): meşguliyet 0.5; 0.16 sn sonra ağızdan 24 m hedefe nişanlı mermi (hız 30, çarpan 0.8,
## itme 8, ağır, ömür 1.6, yarıçap 0.71); temasta yelpaze dağılma, yere 2 m'den yakınsa ıslak iz.
## Görsel: plan/blender/suiton/v2/suiton_suidan_no_jutsu.py → data/fx_suiton_suidan_no_jutsu.bin. Dudak hizasında öne sivrilen dar
## damla; sonra yumurta çekirdek ve hızla kopan kısa kuyruk; çarpınca yelpaze biçimli sıçrama ve küçük damlalar.

const ID := "suiton_suidan_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const S := preload("res://scripts/combat/fx/suiton_v2/s3140.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.5)
	var from: Vector3 = KA.agiz(pj, c)
	var tt = pj.tg(c, t, 24.0)
	if not v.is_empty():
		_agiz(v, from, c.face_dir())
	var cw: WeakRef = weakref(c)
	var tw = weakref(tt) if tt else null
	pj.after(0.16, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		var dir = pj.aim_at(cc, x if x != null and is_instance_valid(x) else null, from)
		var info = {"knock": 8.0 * 1.0, "kind": "heavy", "element": "suiton", "hitstop": 0.05}
		var core := _cekirdek(v)
		var pr = pj.shot(cc, from, dir, 30.0, core, pj.inf(cc, ID, 0.8, info), null, false, 1.6, func(p, _h):
			_carp(pj, v, p, dir))
		pr.radius = 0.35 + 0.9 * 0.4)
	Sfx.play("water", c.global_position, 1.2)


## Ağız damlası: 0.16 sn'de öne sivrilir, mermi çıkınca söner
static func _agiz(v: Dictionary, from: Vector3, yon: Vector3) -> void:
	var p := S.parca(from, yon)
	var m := S.mi(v, "agiz", "J", {"akis": 3.0, "dalga": 0.0, "kopuk": 1.0})
	p.add_child(m)
	p.tik = func(n: S.Parca, _dt: float) -> void:
		m.scale = Vector3.ONE * maxf(0.05, S.ease_out(n.t / 0.16))
		m.set_instance_shader_parameter("sonum", clampf((n.t - 0.16) / 0.1, 0.0, 1.0))
	p.omur = 0.26
	p.sonme = 0.01


## Mermi görüntüsü: çekirdek (0.06 sn'de belirir) + kısa kuyruk (salınır, uçtan kopar)
static func _cekirdek(v: Dictionary) -> Node3D:
	var p := S.Parca.new()
	if v.is_empty():
		return p
	var m := S.mi(v, "cekirdek", "J", {"akis": 2.0, "dalga": 0.0, "kopuk": 1.0})
	p.add_child(m)
	var k := S.mi(v, "kuyruk", "J", {"akis": 6.0, "dalga": 0.0, "salinim": 0.1, "kopuk": 1.0})
	p.add_child(k)
	k.position = Vector3(0, 0, 0.27)
	p.tik = func(n: S.Parca, _dt: float) -> void:
		var a := S.ease_out(n.t / 0.06)
		m.scale = Vector3.ONE * maxf(0.05, a)
		k.scale = Vector3(a, a, a * (0.8 + 0.3 * sin(n.t * 40.0)))
		k.rotation.z = sin(n.t * 25.0) * 0.4
		k.set_instance_shader_parameter("evre", fmod(n.t * 4.0, 1.0))
	return p


## Temas: yelpaze dağılma (yerdeyse yerde), küçük damlalar, ıslak iz
static func _carp(pj, v: Dictionary, p: Vector3, dir: Vector3) -> void:
	var g: Vector3 = pj.gp(p)
	var yer: bool = p.y - g.y < 2.0
	var dz := S.duz(dir)
	if not v.is_empty():
		var n := S.parca(g if yer else p, dz)
		var m := S.mi(v, "yelpaze", "J", {"akis": -2.0, "dalga": 0.03, "kopuk": 1.0})
		n.add_child(m)
		n.tik = func(x: S.Parca, _dt: float) -> void:
			var a := S.ease_out(x.t / 0.18)
			m.scale = Vector3(maxf(0.05, a), maxf(0.05, a * (1.0 - 0.4 * clampf((x.t - 0.2) / 0.3, 0.0, 1.0))), maxf(0.05, a))
			m.set_instance_shader_parameter("sonum", clampf((x.t - 0.2) / 0.3, 0.0, 1.0))
		n.omur = 0.5
		n.sonme = 0.01
		if yer:
			S.islak(v, "islak", g + dz * 0.8, Vector2(3.0, 6.0), 5.0, dz)
	S.damla(p, 24, 0.5, Vector3(dir.x, 0.25, dir.z), 50.0, 6.0, 12.0, "J")
	Sfx.play("water", p, 1.4, 0.5)
