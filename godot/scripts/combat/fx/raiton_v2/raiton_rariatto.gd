extends RefCounted
## Raiton: Rariatto v2 (Raiton rehberi kart 030, palet A): kol önde değil yanda; önkola sarılı kalın kısa bant ve kolun arkasında kalın kısa
## kuyruk; temasta yük omuzdan önkola, oradan hedefe doğru yelpaze gibi yayılır; koşunun yerde bıraktığı iki kayma çizgisi.
## Oynanış eskisiyle birebir (raiton_g15.raiton_rariatto): 0.6 sn / 30 m/sn atılış, her karede koşu animasyonu ve sağ yandan (0.6 m) 1.8 m
## isabet x1.8 (knock 18, launch 9, hitstop 0.08), her hedefe bir kez; 0.62 sn'de iz (1 m'den uzunsa).
## Görsel: plan/blender/raiton/v2/raiton_rariatto.py → data/fx_raiton_rariatto.bin. Gecikmeli işler yapanı yalnız tutucuyla görür.

const ID := "raiton_rariatto"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		var m := O.mi(v, "sert_kol", O.simsek("A", 1.6), {"yuru": 0.0, "titre": 0.015, "sik": 22.0})
		m.rotation.x = PI * 0.5   # model -Z (bilek) → kemik +Y
		m.scale = Vector3.ONE / maxf(1.0, VFX.yog)
		ba.add_child(m)
		O.isik(m, 2.0, 5.0)
		O.surec(m, 0.8, func(x: float):
			m.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 2.0))
			m.set_instance_shader_parameter("guc", 0.85 + 0.15 * sin(x * 30.0))
			m.set_instance_shader_parameter("sonum", clampf((x - 0.7) / 0.1, 0.0, 1.0)))
		pj.free_after(0.9, ba)
	var g0: Vector3 = pj.gp(c.global_position)
	var hits = []
	var h := {"c": c}
	# kaymadan koşar: koşu animasyonu, sağ kol yana açık (lariat); gövde koşu yönüne bakar
	var tick = func(pt):
		var cc = h["c"]
		if not is_instance_valid(cc):
			return
		if cc.get("model"):
			cc.model.play("run", 0.06, 2.1)
		for e in pj.hit(cc, pt + cc.global_transform.basis.x * 0.6, 1.8, pj.inf(cc, ID, 1.8, {"knock": 18.0, "launch": 9.0, "kind": "heavy", "element": "raiton", "hitstop": 0.08}), hits):
			hits.append(e)
			if e is Node3D:
				_carp(v, cc, (e as Node3D).global_position + Vector3.UP * 1.5)
	Jutsu._dash(c, t, 0.6, 30.0, tick)
	pj.after(0.62, func():   # koşunun yerde bıraktığı iki kayma çizgisi
		var cc = h["c"]
		if not is_instance_valid(cc):
			return
		var g1: Vector3 = pj.gp(cc.global_position)
		var L := g0.distance_to(g1)
		if L > 1.0:
			_iz(v, (g0 + g1) * 0.5, L, g1 - g0))
	Sfx.play("chidori", c.global_position, 1.2)


## Çarpma: omuzdan önkola, oradan hedefe yelpaze (model omzu -X'te; yapanın sağ yanına bakar)
static func _carp(v: Dictionary, c: Node3D, p: Vector3) -> void:
	var m := O.mi(v, "sert_carp", O.simsek("A", 1.8), {"yuru": 0.0, "titre": 0.02, "sik": 24.0})
	O.sahne().add_child(m)
	m.global_position = p
	var d: Vector3 = Vector3(p.x - c.global_position.x, 0.0, p.z - c.global_position.z)
	d = d.normalized() if d.length() > 0.05 else -c.global_basis.z
	m.global_basis = Basis.looking_at(d, Vector3.UP)
	var l := O.isik(m, 6.0, 9.0, Color(1.0, 0.9, 0.6))
	O.surec(m, 0.3, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.2, 0.0, 1.0))
		if l:
			l.light_energy = 6.0 * (1.0 - clampf(x / 0.15, 0.0, 1.0)))


static func _iz(v: Dictionary, at: Vector3, L: float, d: Vector3) -> void:
	var tx = (v.get("t", {}) as Dictionary).get("kayma")
	if tx == null:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.size = Vector3(1.2, 2.0, L)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.4
	dc.rotation.y = atan2(d.x, d.z)
	var tw := dc.create_tween()
	tw.tween_interval(6.0)
	tw.tween_property(dc, "modulate:a", 0.0, 1.0)
	tw.tween_callback(dc.queue_free)
