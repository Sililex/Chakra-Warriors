extends RefCounted
## Wind Release: Air Bullets v2 (Fūton rehberi kart 034, palet H): ağızdan çıkan patlayıcı sıkıştırılmış mermiler.
## Oynanış eskisiyle birebir (futon_g4.wind_release_air_bullets): meşguliyet 0.9, hedef 26 m, 0.08 + k * 0.18 sn'de üç mermi ağızdan,
## hız 30, ömür 1.6, yarıçap 0.75, hasar 0.5, savurma 16 (ağır), vuruş duraklaması 0.05.
## Görsel: plan/blender/futon/v2/wind_release_air_bullets.py → data/fx_wind_release_air_bullets.bin.
## Her atış: ağızda kısa nefes darbesi (küçük yarım halka). Mermi: arka yarıküreyi saran üç basınç yayı, ön yüz saydam kırılma merceği;
## arkasında dünyada kalan, genişleyip sönen yarım halkalar (izin gövdeden ayrı kökü; mermi erken çarparsa iz orada kesilir).
## İsabet: her çarpmada mermi yönüne dik, dışa açılan ayrı itiş diski (savrulma yönüyle aynı) + kısa kırılma; yerde çim dışa yatar.

const ID := "wind_release_air_bullets"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var tut := {"c": c, "tt": pj.tg(c, t, 26.0)}   # gecikmeli lambdalar düğümü doğrudan yakalamaz (silinmiş yakalama hatası)
	for k in 3:
		pj.after(0.08 + k * 0.18, func():
			if not is_instance_valid(tut["c"]) or not pj.live(tut["c"]):
				return
			var cc = tut["c"]
			var hd: Node3D = tut["tt"] if is_instance_valid(tut["tt"]) else null
			var from: Vector3 = pj._mouth_pos(cc)
			var ad: Vector3 = pj.aim_at(cc, hd, from)
			var holder := Node3D.new()
			holder.name = "h"
			if not v.is_empty():
				_govde(v, holder, from)
				_nefes(v, from, ad)
			Sfx.play("whoosh", from, 1.5 + k * 0.12, 0.55)
			var pr = pj.shot(cc, from, ad, 30.0, holder, pj.inf(cc, ID, 0.5, {"knock": 16.0, "kind": "heavy", "element": "fuuton", "hitstop": 0.05}), null, false, 1.6, func(p, _h):
				if not v.is_empty():
					_disk(v, p, ad))
			pr.radius = 0.75
			if not v.is_empty():
				var st := {"iz": 0.0, "yas": 0.0}
				pr.on_tick = func(p, dt: float) -> void:
					st["yas"] = float(st["yas"]) + dt
					st["iz"] = float(st["iz"]) + dt
					var aralik := 0.045 if O.kamera_uzak(p.global_position) < 20.0 else 0.09
					if float(st["iz"]) >= aralik:
						st["iz"] = 0.0
						_yarim(v, p.global_position + p.global_basis.z * 0.35, -p.global_basis.z)
					var kb: Node3D = p.get_node_or_null("h/kb")
					if kb:
						kb.rotation.z += dt * 9.0
						kb.scale = Vector3.ONE * (1.0 + 0.08 * sin(float(st["yas"]) * 40.0)))
	Sfx.play("wind", c.global_position, 1.0)


## Gövde: arka yarıküre basınç yayları (dönerek titrer) + ön kırılma merceği
static func _govde(v: Dictionary, holder: Node3D, from: Vector3) -> void:
	var kb := O.mi(v, "kabuk", O.akim("H"), {"akis": 6.0, "bosluk": 0.2, "salinim": 0.01})
	kb.name = "kb"
	holder.add_child(kb)
	if O.kamera_uzak(from) < 30.0:
		var mer := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(1.15, 1.15)
		mer.mesh = q
		mer.material_override = O.kirilma_mat()
		mer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mer.set_instance_shader_parameter("guc", 1.3)
		holder.add_child(mer)


## İz: dünyada kalan yarım halka; 0.3 sn'de 0.35 → 1.0 m genişler, uçtan söner
static func _yarim(v: Dictionary, p: Vector3, d: Vector3) -> void:
	var y := O.mi(v, "yarim", O.akim("H"), {"akis": 3.0, "bosluk": 0.35, "yuru": 2.0})
	O.sahne().add_child(y)
	y.global_position = p
	var b := Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT).rotated(d, randf() * TAU)
	O.surec(y, 0.3, func(x: float):
		var u := x / 0.3
		y.global_basis = b.scaled(Vector3.ONE * lerpf(0.35, 1.0, 1.0 - (1.0 - u) * (1.0 - u)))
		y.set_instance_shader_parameter("sonum", clampf(u * 1.15, 0.0, 1.0)))


## Ağızda kısa nefes darbesi: iki küçük yarım halka 0.15 sn'de açılır
static func _nefes(v: Dictionary, from: Vector3, d: Vector3) -> void:
	for k in 2:
		var y := O.mi(v, "yarim", O.akim("H"), {"akis": 5.0, "bosluk": 0.15, "yuru": 2.0})
		O.sahne().add_child(y)
		y.global_position = from + d * 0.15
		var b := Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT).rotated(d, k * PI + randf_range(-0.4, 0.4))
		O.surec(y, 0.16, func(x: float):
			var u := x / 0.16
			y.global_position = from + d * (0.15 + 0.4 * u)
			y.global_basis = b.scaled(Vector3.ONE * lerpf(0.15, 0.45, u))
			y.set_instance_shader_parameter("sonum", clampf(u * 1.2 - 0.1, 0.0, 1.0)))


## İtiş diski: mermi yönüne dik, 0.32 sn'de dışa açılır (kalın iç bant önce söner, kesik dış halka sonra); kırılma; yerde çim dışa yatar
static func _disk(v: Dictionary, p: Vector3, d: Vector3) -> void:
	var uzak := O.kamera_uzak(p)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var b := Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT).rotated(d, randf() * TAU)
	var dk := O.mi(v, "disk", O.akim("H"), {"akis": 4.0, "bosluk": 0.2, "yuru": 2.0})
	kok.add_child(dk)
	var mer := MeshInstance3D.new()
	if uzak < 30.0:
		var q := QuadMesh.new()
		q.size = Vector2(2.4, 2.4)
		mer.mesh = q
		mer.material_override = O.kirilma_mat()
		mer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		kok.add_child(mer)
	O.surec(kok, 0.4, func(x: float):
		var u := clampf(x / 0.32, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - u, 3.0)
		dk.global_basis = b * Basis.from_scale(Vector3(lerpf(0.3, 2.5, e), lerpf(0.3, 2.5, e), 1.0 + e))
		dk.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.26, 0.0, 1.0))
		if mer.mesh:
			mer.set_instance_shader_parameter("guc", 1.8 * (1.0 - u)))
	var yer := Game.terrain_height(p.x, p.z)
	if p.y - yer < 1.8:
		var g := FutonLib.floor_at(p)
		O.YI.ekle(g, 2.6, O.YI.RUZGAR, 1.0, Vector3.ZERO, 1.0)
		if uzak < 40.0:
			var gc := FutonLib.ground_col(g)
			var z := O.zerre(8 if uzak < 15.0 else 3, 0.4, Vector3.UP * 0.3 + Vector3(d.x, 0.0, d.z).normalized() * 0.5, 70.0, 2.0, 4.5, [gc.to_html(false), gc.darkened(0.3).to_html(false)])
			O.sahne().add_child(z)
			z.global_position = g + Vector3.UP * 0.1
			z.get_tree().create_timer(1.2).timeout.connect(z.queue_free)
	Sfx.play("boom", p, 1.7, 0.4)
