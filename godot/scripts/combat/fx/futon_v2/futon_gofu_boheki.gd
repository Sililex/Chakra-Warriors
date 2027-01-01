extends RefCounted
## Fūton: Gōfū Bōheki v2 (Fūton rehberi kart 030, palet V). Oynanış eskisiyle birebir (futon_g7.futon_gofu_boheki):
## meşguliyet 0.7; siper 4 m önde (yerde); 5 sn boyunca 0.2 sn'de bir siperin ±2 m derinliği / ±7.5 m genişliği içindeki düşman
## mermisi yutulur, siperin 6 m içindeki düşmanlar ileri itilir (hız +5·yön).
## Görsel: plan/blender/futon/v2/futon_gofu_boheki.py → data/fx_futon_gofu_boheki.bin. Önce ön merkezde küçük kırılma merceği açılır,
## sonra planda dışbükey iki kavis katmanı (ön / arka) ters yönlerde akan yatay ince çizgilerle ve belirgin çevre çerçevesiyle
## yükselir; mermi yutulan yerde halka çukur çepere doğru yayılıp düzelir.

const ID := "futon_gofu_boheki"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/yardim_f21.gd")


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.7)
	var d := _yatay(pj.fwd(c, t))
	var at: Vector3 = pj.gp(c.global_position + d * 4.0)
	var side := d.cross(Vector3.UP)
	_siper(v, at, d)
	pj.every(5.0, 0.2, func(_i, _k):
		for pr in pj.get_tree().get_nodes_in_group("projectiles"):
			if pr.get("shooter") != c and absf((pr.global_position - at).dot(d)) < 2.0 and absf((pr.global_position - at).dot(side)) < 7.5:
				_cukur(v, pr.global_position, d)
				pr.queue_free()
		for e in pj.enemies_near(c, at, 6.0):
			if e.get("velocity") != null:
				e.velocity += d * 5.0, Callable())
	Sfx.play("wind", at, 0.6)
	Sfx.play("wind", at, 0.45, 0.4)   # gerilmiş zar


## Siper (5 sn): 0-0.25 mercek, 0.15-0.55 kavisler ve çerçeve aşağıdan yukarı açılır; ön ve arka katman ters yönde akar; sonda söner
static func _siper(v: Dictionary, at: Vector3, d: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_transform = Transform3D(Y.taban(d), at)
	var on := Y.serit(v, "kavis_on", "V", {"akis": 4.0, "bosluk": 0.4, "yuru": 0.0})
	var ar := Y.serit(v, "kavis_arka", "V", {"akis": -3.0, "bosluk": 0.5, "yuru": 0.0})
	var ce := Y.serit(v, "cerceve", "V", {"akis": 2.0, "bosluk": 0.0, "yuru": 0.0})
	for m in [on, ar, ce]:
		kok.add_child(m)
	var mc: MeshInstance3D = null
	if O.kamera_uzak(at) < 40.0:
		mc = Y.mercek(2.2)
		kok.add_child(mc)
		mc.position = Vector3(0, 1.6, -1.3)
	O.YI.ekle(at, 7.0, O.YI.RUZGAR, 5.0, d, 0.8)
	Y.toz(at + Vector3.UP * 0.15, 16, 3.0, Vector3.UP + d * 0.4, 50.0, 2.0, 5.0, 1.0)
	O.surec(kok, 5.0, func(x: float):
		if mc:
			mc.set_instance_shader_parameter("guc", 1.8 * sin(clampf(x / 0.35, 0.0, 1.0) * PI))
			mc.scale = Vector3.ONE * (0.3 + 1.2 * clampf(x / 0.35, 0.0, 1.0))
		var ac := clampf((x - 0.15) / 0.4, 0.0, 1.0)
		var s := clampf((x - 4.6) / 0.4, 0.0, 1.0)
		kok.scale = Vector3(0.55 + 0.45 * ac, 0.25 + 0.75 * ac, 1.0)
		on.set_instance_shader_parameter("yuru", 2.0 * ac)
		ar.set_instance_shader_parameter("yuru", 2.0 * clampf((x - 0.25) / 0.4, 0.0, 1.0))
		ce.set_instance_shader_parameter("yuru", 2.0 * clampf((x - 0.1) / 0.25, 0.0, 1.0))
		for m in [on, ar, ce]:
			m.set_instance_shader_parameter("sonum", s))


## Yutulan mermi: siper yüzeyinde halka çukur açılıp çepere doğru yayılır ve düzelir (0.4 sn)
static func _cukur(v: Dictionary, p: Vector3, d: Vector3) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_transform = Transform3D(Y.taban(d), p)
	var m := Y.serit(v, "cukur", "V", {"akis": 6.0, "bosluk": 0.1})
	n.add_child(m)
	Y.oynat(n, [m], 0.05, 0.1, 0.25, func(x: float):
		n.scale = Vector3(0.5 + 1.6 * x, 0.5 + 1.6 * x, 1.0 - 0.7 * x))   # çukur (derinlik) düzelir, halka çepere yayılır
	Sfx.play("whoosh", p, 1.1, 0.4)
