extends RefCounted
## Raiton kart 012 · Raidō Hashiri v2 (palet G): avuç yere basar, dipte parlak düğüm; kısa çatallar arazinin kıvrımını izleyerek rakibe koşar,
## varışta son düğüm dik bir sütuna uzar (yerden göğe), eski yol geriden kararır (koyu yanık yarık).
## Oynanış eskisiyle birebir (raiton_g8.raido_hashiri): meşguliyet 0.8, menzil 22, 0.5 sn boyunca 0.04 sn adımlarla hedefe ilerleyen yol
## (hedef yoksa 12 m ileri), varışta 2.2 m içindekilere 1.5 hasar (knock 1, launch 9, sersem 0.6, hitstop 0.08, yukarı).
## Görsel: plan/blender/raiton/v2/raido_hashiri.py → data/fx_raido_hashiri.bin. Zemin sorgusu eskisiyle aynı (pj.gp).

const ID := "raido_hashiri"
const RO := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const RY := preload("res://scripts/combat/fx/raiton_v2/r1120_yardim.gd")
const YARIK := ["4A4550", "2A2730", "141218"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := RO.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 22.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "crouch", 1.6)
	var cw: WeakRef = weakref(c)
	var tw = weakref(tt) if tt else null
	var start: Vector3 = pj.gp(c.global_position + d * 1.0)
	var prev = {"p": start}
	Sfx.play("zap", start, 0.7)
	if not v.is_empty():
		var kk := RO.mi(v, "kok", RO.simsek("G", 1.7))
		RO.sahne().add_child(kk)
		kk.global_position = start
		kk.rotation.y = randf() * TAU
		RY.oynat(kk, 0.05, 0.45, 0.2, 0.03, 20.0)
		RY.flas(start + Vector3.UP * 0.3, 3.0, 6.0, 0.1, Color(0.55, 0.7, 1.0))
	var sira := [0]
	pj.every(0.5, 0.04, func(_i, k):
		var x = tw.get_ref() if tw else null
		var end: Vector3 = pj.gp(x.global_position) if x != null and is_instance_valid(x) else start + d * 12.0
		var p: Vector3 = pj.gp(start.lerp(end, k)) + Vector3(randf_range(-0.3, 0.3), 0.05, randf_range(-0.3, 0.3))
		var L: float = (prev["p"] as Vector3).distance_to(p)
		if L > 0.1 and not v.is_empty():
			_parca(v, prev["p"], p, sira[0], L > 0.2)
			sira[0] += 1
		prev["p"] = p, func():
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		var at: Vector3 = pj.gp(x.global_position) if x != null and is_instance_valid(x) else start + d * 12.0
		if not v.is_empty():
			_sutun(v, at)
		Sfx.play("thunder", at, 0.9)
		if cc == null or not pj.live(cc):
			return
		for e in pj.enemies_near(cc, at, 2.2):
			if is_instance_valid(e) and not e.is_dead():
				e.take_hit(pj.inf(cc, ID, 1.5, {"knock": 1.0, "launch": 9.0, "kind": "heavy", "element": "raiton", "stun": 0.6, "hitstop": 0.08, "dir": Vector3.UP}))
				_govde(v, e))


## Koşan parça: önce parlak kanal açılır ve söner; altında yanık yarık kalır, geriden kararıp silinir
static func _parca(v: Dictionary, a: Vector3, b: Vector3, k: int, iz: bool) -> void:
	var mi := RO.mi(v, "yol%d" % (k % 3), RO.simsek("G", 1.6))
	RO.sahne().add_child(mi)
	RY.ara(mi, a, b, 1.2, Vector2(0.75, 1.3))
	RY.oynat(mi, 0.03, 0.1, 0.28, 0.035, 24.0)
	if k % 4 == 0:
		RY.kivil(b + Vector3.UP * 0.1, 4, Vector3.UP, 60.0, Vector2(1.5, 4.0), ["D9F5FF", "559CED"])
	if iz and RO.kamera_uzak(b) < 50.0:
		var y := RO.mi(v, "sert_yarik%d" % (k % 2), RO.govde(YARIK))
		RO.sahne().add_child(y)
		RY.ara(y, a + Vector3.UP * 0.01, b + Vector3.UP * 0.01, 1.2, Vector2(0.8, 1.2))
		RO.surec(y, 4.0, func(x: float):
			y.set_instance_shader_parameter("sonum", clampf((x - 2.6) / 1.4, 0.0, 1.0)))


## Varış: son düğüm dik sütuna uzar (yerden göğe), dipte kökler, kırıntı fırlar
static func _sutun(v: Dictionary, at: Vector3) -> void:
	var s := RO.mi(v, "sutun", RO.simsek("G", 1.9))
	RO.sahne().add_child(s)
	RY.dik(s, at, 9.0, 9.0, randf() * TAU)
	RY.oynat(s, 0.08, 0.16, 0.3, 0.1, 18.0)
	RY.flas(at + Vector3.UP * 3.0, 6.0, 12.0, 0.2, Color(0.6, 0.75, 1.0))
	RY.kivil(at + Vector3.UP * 0.2, 14, Vector3.UP, 50.0, Vector2(3.0, 9.0), ["D9F5FF", "559CED"])
	if RO.kamera_uzak(at) > 40.0:
		return
	var G := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
	for k in 5:
		var tas := RO.mi(v, "tas%d" % (k % 3), RO.govde(G.AILE["T"]))
		RO.sahne().add_child(tas)
		var p0 := at + Vector3(randf_range(-0.4, 0.4), 0.1, randf_range(-0.4, 0.4))
		var hz := Vector3(randf_range(-2.5, 2.5), randf_range(5.0, 8.0), randf_range(-2.5, 2.5))
		var dn := Vector3(randf_range(-9, 9), randf_range(-9, 9), randf_range(-9, 9))
		tas.global_position = p0
		RO.surec(tas, 0.9, func(x: float):
			tas.global_position = p0 + hz * x + Vector3.DOWN * 9.0 * x * x
			tas.rotation = dn * x
			tas.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.3, 0.0, 1.0)))


## İsabet edenin gövdesinde kısa yukarı akan çıtırtı (dipteki düğüm parçasıyla)
static func _govde(v: Dictionary, e: Node3D) -> void:
	if v.is_empty() or not is_instance_valid(e):
		return
	var mi := RO.mi(v, "kok", RO.simsek("G", 1.5))
	e.add_child(mi)
	mi.position = Vector3(0, 0.9, 0)
	mi.rotation = Vector3(PI * 0.5, randf() * TAU, 0)
	mi.scale = Vector3.ONE * 0.8
	RY.oynat(mi, 0.0, 0.3, 0.25, 0.05, 26.0)
