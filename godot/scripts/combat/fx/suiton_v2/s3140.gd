extends RefCounted
## Suiton v2 kart 031-040 ortak yardımcıları (yalnız yerleştirme / zamanlama / dünya tepkisi; görünen her şey tekniğin kendi
## Blender meshinden: data/fx_<id>.bin). Su malzemesi suiton_v2/ortak.gd. Hazır efekt (sıçrama / dalga / sis) yok.

const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


## Süreli parça: kök dünya noktasında, -Z = yon. Döngülü yaşar; SavasSuyu ile uyumlu (t / omur / sonme / bitir)
class Parca extends Node3D:
	var t := 0.0
	var omur := -1.0
	var sonme := 0.5
	var tik := Callable()   # (p: Parca, dt)
	var son := Callable()   # (p: Parca, x 0..1) sönerken
	func bitir(sn := 0.5) -> void:
		if omur < 0.0 or omur > t:
			omur = t
			sonme = sn
	func _process(dt: float) -> void:
		t += dt
		if tik.is_valid():
			tik.call(self, dt)
		if omur >= 0.0 and t > omur:
			var x := (t - omur) / maxf(0.01, sonme)
			if son.is_valid():
				son.call(self, minf(x, 1.0))
			if x >= 1.0:
				queue_free()


static func parca(yer: Vector3, yon := Vector3.FORWARD) -> Parca:
	var p := Parca.new()
	O.sahne().add_child(p)
	p.global_position = yer
	yonelt(p, yon)
	return p


static func yonelt(n: Node3D, yon: Vector3, yukari := Vector3.UP) -> void:
	if yon.length() < 0.001:
		return
	var y := yon.normalized()
	n.global_basis = Basis.looking_at(y, yukari if absf(y.dot(yukari)) < 0.98 else Vector3.RIGHT).scaled(n.global_basis.get_scale())


static func duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


static func ease_out(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return 1.0 - (1.0 - x) * (1.0 - x) * (1.0 - x)


## Toprakta koyulaşan ıslak leke (tekniğin kendi dokusu) + çimen suya yatar; su üstündeyse yalnız halka. sn sonra kurur.
static func islak(v: Dictionary, doku: String, yer: Vector3, boy: Vector2, sn: float, yon := Vector3.ZERO) -> void:
	var g: Vector3 = Game.jutsu_floor_at(yer)
	if WaterWaves.ground_on_water(g, maxf(boy.x, boy.y) * 0.5, "decal"):
		return
	O.YI.ekle(g, maxf(boy.x, boy.y) * 0.5, O.YI.SU, sn, yon, 0.8)
	var tex = (v.get("t", {}) as Dictionary).get(doku)
	if tex == null or O.kamera_uzak(g) > 90.0:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tex
	dc.size = Vector3(boy.x, 2.0, boy.y)
	dc.cull_mask = 0xFFFFF
	dc.upper_fade = 0.3
	dc.lower_fade = 0.3
	O.sahne().add_child(dc)
	dc.global_position = g + Vector3.UP * 0.3
	if yon.length() > 0.01:
		var f := duz(yon)
		dc.global_basis = Basis.looking_at(f, Vector3.UP)
	else:
		dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(maxf(0.1, sn - 1.5))
	tw.tween_property(dc, "modulate:a", 0.0, 1.5)
	tw.tween_callback(dc.queue_free)


## Damla serpintisi (opak, iki ton), uzaklığa göre azalır; ömür sonunda silinir
static func damla(yer: Vector3, adet: int, yaricap: float, yon: Vector3, ac: float, v0: float, v1: float, aile := "W") -> void:
	var u := O.kamera_uzak(yer)
	if u > 70.0:
		return
	var n := adet if u < 18.0 else (adet / 2 if u < 40.0 else adet / 4)
	if n < 1:
		return
	var r: Array = O.AILE.get(aile, O.AILE["W"])
	var p := O.damla(n, yaricap, yon, ac, v0, v1, [r[2], r[1]])
	O.sahne().add_child(p)
	p.global_position = yer
	p.get_tree().create_timer(1.6).timeout.connect(p.queue_free)


## Mesh örneği (yoksa null): v = O.yukle(id)
static func mi(v: Dictionary, ad: String, aile := "W", prm := {}, esik := 0.6) -> MeshInstance3D:
	if not (v.get("m", {}) as Dictionary).has(ad):
		return null
	return O.mi(v, ad, O.su(aile, esik), prm)
