extends RefCounted
## Suiton: Mizurappa v2 (Suiton rehberi kart 040, palet W): ağızdan borazan gibi yayılan alçak, dalgalı su örtüsü.
## Oynanış eskisiyle birebir (suiton_g2.mizurappa + _trumpet): meşguliyet 1.0; yapanın 2 m önünden 1 sn'de 16 m ilerleyen 7 m enli
## dalga, her karede 3.5 m küre vuruşu (çarpan 0.9, itme 14, ağır; vurulan bir kez); 6 karede bir ıslak iz; sarsıntı 0.4.
## Görsel: plan/blender/suiton/v2/suiton_mizurappa.py → data/fx_suiton_mizurappa.bin. Ağızdan yere borazan gibi genişleyen akış
## (ağzı izler); önde iki yanı yukarı kıvrık, ortası açık alçak örtü sırtlarıyla ilerler; yol sonunda ikiye ayrılıp ayağa dökülür.

const ID := "suiton_mizurappa"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const S := preload("res://scripts/combat/fx/suiton_v2/s3140.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var d = pj.fwd(c, t)
	var from: Vector3 = KA.agiz(pj, c)
	S.damla(from + d * 0.5, 20, 0.35, d, 20.0, 8.0, 14.0, "W")
	_dalga(pj, v, c, pj.gp(c.global_position + d * 2.0), d, 7.0, 16.0, pj.inf(c, ID, 0.9, {"knock": 14.0, "kind": "heavy", "element": "suiton", "dir": d}))
	pj.shake(0.4)
	Sfx.play("water", c.global_position, 0.8)


## Eski su dalgası oynanışı aynen: 1 sn'de start → start + d*dist, her karede hit_sphere(p + UP, w*0.5) (vurulan bir kez)
static func _dalga(pj, v: Dictionary, c: Node3D, start: Vector3, d: Vector3, w: float, dist: float, info: Dictionary) -> void:
	Sfx.play("water", start)
	var hit_list = []
	var cw: WeakRef = weakref(c)
	var st = {"i": 0, "son": false}
	var dz := S.duz(d)
	var tepe := S.parca(start, dz)
	var tm: MeshInstance3D = null
	var bh := {"b": null, "m": null}   # boru düğümleri tutucuda (gecikmeli çağrı serbest düğüm yakalamasın)
	if not v.is_empty():
		tm = S.mi(v, "tepe", "W", {"akis": 3.0, "dalga": 0.1, "salinim": 0.12, "kopuk": 1.0})
		tepe.add_child(tm)
		var boru := S.parca(KA.agiz(pj, c), dz)
		var bm := S.mi(v, "boru", "W", {"akis": 5.0, "dalga": 0.04, "salinim": 0.1, "kopuk": 1.0})
		boru.add_child(bm)
		boru.omur = 1.0
		boru.sonme = 0.25
		bh["b"] = boru
		bh["m"] = bm
		boru.son = func(_n: S.Parca, x: float) -> void:
			bm.set_instance_shader_parameter("sonum", x)
		boru.tree_exiting.connect(func():
			bh["b"] = null
			bh["m"] = null)
	tepe.tik = func(n: S.Parca, _dt: float) -> void:
		var k := clampf(n.t, 0.0, 1.0)
		st["i"] += 1
		var p = start + d * k * dist
		var pg: Vector3 = DotonLib.floor_at(p)
		n.global_position = pg
		var cc = cw.get_ref()
		if tm:
			var dog := S.ease_out(n.t / 0.15)
			tm.scale = Vector3(w / 7.0 * lerpf(0.4, 1.0, dog), maxf(0.05, dog * (1.0 + 0.12 * sin(n.t * 18.0))), 1.0)
		var boru = bh["b"]
		if boru != null and is_instance_valid(boru) and cc != null and is_instance_valid(cc):
			var mo: Vector3 = KA.agiz(pj, cc)
			var hd: Vector3 = pg + Vector3.UP * 0.6 - d * 0.8 - mo
			boru.global_position = mo
			S.yonelt(boru, hd)
			(bh["m"] as MeshInstance3D).scale = Vector3(1.0, 1.0, hd.length() / 8.0) * maxf(0.05, S.ease_out(n.t / 0.12))
		if st["i"] % 6 == 0 and n.t <= 1.0 and not v.is_empty():
			S.islak(v, "islak", pg - d * 1.2, Vector2(w * 0.7, w * 0.9), 2.5, dz)
		if n.t <= 1.0 and cc != null and is_instance_valid(cc):
			hit_list.append_array(Combat.hit_sphere(cc, p + Vector3.UP, w * 0.5, info, hit_list))
		if n.t >= 1.0 and not st["son"]:
			st["son"] = true
			if tm:
				tm.visible = false
				_yarik(v, pg, dz, w)
	tepe.omur = 1.0
	tepe.sonme = 0.02


## Yol sonu: örtü ikiye ayrılır, iki yarı yanlara kalkıp ayağa dökülür (0.45 sn)
static func _yarik(v: Dictionary, at: Vector3, dz: Vector3, w: float) -> void:
	var n := S.parca(at, dz)
	var m := S.mi(v, "yarik", "W", {"akis": 3.0, "dalga": 0.06, "kopuk": 1.0})
	n.add_child(m)
	n.tik = func(x: S.Parca, _dt: float) -> void:
		var a := S.ease_out(x.t / 0.15)
		var dus := clampf((x.t - 0.15) / 0.3, 0.0, 1.0)
		m.scale = Vector3(w / 7.0 * (0.6 + 0.5 * a), maxf(0.05, a * (1.0 - 0.8 * dus)), 1.0 + 0.4 * dus)
		m.set_instance_shader_parameter("sonum", dus * dus)
	n.omur = 0.45
	n.sonme = 0.01
	S.damla(at + Vector3.UP * 0.8, 24, w * 0.3, Vector3.UP + dz * 0.3, 60.0, 3.0, 7.0, "W")
	Sfx.play("water", at, 1.3, 0.5)
