extends RefCounted
## Suiton: Takitsubo no Jutsu v2 (Suiton rehberi kart 047): zeminden taşıp kenara doğru süpüren yapay şelale.
## Oynanış eskisiyle birebir (suiton_g4.takitsubo): hedef 20 m (yoksa 8 m ileri, zemin), meşguliyet 0.8; 0.25 sn'de 3.5 m içine
## hasar 1.2, knock 6, launch 15, heavy; sarsıntı 0.5.
## Görsel: plan/blender/suiton/v2/suiton_takitsubo_no_jutsu.py → data/fx_suiton_takitsubo_no_jutsu.bin. Önce düzensiz kaynak halkası
## kabarır, 0.25 sn'de sütun yukarı fışkırır, tepe dudağından kalın perdeler aralarında hava boşluklarıyla aşağı dökülür;
## perde yere vurunca yatay süpürme halkası + dipte alçak sis; yerde ıslak iz.

const ID := "suiton_takitsubo_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 0.8)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 8.0)
	_kaynak(v, at)
	pj.after(0.25, func():
		_fiskir(pj, v, at)
		pj.hit(c, at + Vector3.UP, 3.5, pj.inf(c, "suiton_takitsubo_no_jutsu", 1.2, {"knock": 6.0, "launch": 15.0, "kind": "heavy", "element": "suiton"}))
		pj.shake(0.5))
	Sfx.play("water", at, 0.6)


## 0-0.3 sn: düzensiz kaynak halkası alttan kabarır (fokurtu)
static func _kaynak(v: Dictionary, at: Vector3) -> void:
	var m := O.mi(v, "kaynak", O.su("W", 0.6), {"akis": 1.5, "dalga": 0.08, "kopuk": 1.0})
	O.sahne().add_child(m)
	m.global_position = at + Vector3.UP * 0.02
	m.rotation.y = randf() * TAU
	O.surec(m, 0.55, func(x: float):
		var u := clampf(x / 0.25, 0.0, 1.0)
		m.scale = Vector3(0.6 + 0.4 * u, (0.2 + 1.0 * u) * (1.0 + 0.15 * sin(x * 50.0)), 0.6 + 0.4 * u)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.25, 0.0, 1.0)))
	Sfx.play("water", at, 0.5, 0.6)


## Fışkırma (yukarı) → perdeler dökülür (aşağı) → dipte süpürme + sis
static func _fiskir(pj, v: Dictionary, at: Vector3) -> void:
	var W := O.su("W", 0.6)
	var uzak := O.kamera_uzak(at)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.rotation.y = randf() * TAU
	var fs := O.mi(v, "fiskiran", W, {"akis": 4.0, "dalga": 0.08, "salinim": 0.1, "kopuk": 1.0})
	var pd := O.mi(v, "perde", W, {"akis": 3.0, "dalga": 0.06, "salinim": 0.06, "kopuk": 1.0})
	kok.add_child(fs)
	kok.add_child(pd)
	pd.set_instance_shader_parameter("sonum", 1.0)
	var vurdu := [false]
	O.surec(kok, 1.5, func(x: float):
		# 0-0.2 fışkırma: sütun alttan yukarı uzar
		var u := 1.0 - pow(1.0 - clampf(x / 0.2, 0.0, 1.0), 2.0)
		fs.scale = Vector3(0.7 + 0.3 * u, maxf(0.05, u), 0.7 + 0.3 * u)
		fs.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.4, 0.0, 1.0))
		# 0.15-0.5 perdeler tepeden aşağı dökülür (A tepede yüksek); 0.9-1.5 çözülür
		if x < 0.9:
			pd.set_instance_shader_parameter("sonum", 1.0 - clampf((x - 0.15) / 0.35, 0.0, 1.0) * 0.87)
		else:
			pd.set_instance_shader_parameter("sonum", 0.13 + 0.87 * clampf((x - 0.9) / 0.6, 0.0, 1.0))
		if x > 0.5 and not vurdu[0]:
			vurdu[0] = true
			_dip(v, at, uzak))
	var d := O.damla(60 if uzak < 20.0 else 20, 1.2, Vector3.UP, 35.0, 7.0, 12.0, ["C3F4FA", "289BBF"], true)
	(d.process_material as ParticleProcessMaterial).scale_min = 1.2
	(d.process_material as ParticleProcessMaterial).scale_max = 2.8
	O.sahne().add_child(d)
	d.global_position = at + Vector3.UP * 0.5
	d.get_tree().create_timer(2.0).timeout.connect(d.queue_free)
	Sfx.play("water", at, 0.45, 1.0)


## Perde yere vurdu: yatay süpürme (3.5 → 6 m) + dipte alçak sis + ıslak iz (9 m)
static func _dip(v: Dictionary, at: Vector3, uzak: float) -> void:
	var W := O.su("W", 0.6)
	var sp := O.mi(v, "supurme", W, {"akis": 2.0, "dalga": 0.04, "kopuk": 1.0})
	O.sahne().add_child(sp)
	sp.global_position = at + Vector3.UP * 0.03
	O.surec(sp, 0.7, func(x: float):
		var u := 1.0 - pow(1.0 - x / 0.7, 2.0)
		var r := lerpf(3.3, 6.0, u)
		sp.scale = Vector3(r, 1.6 * (1.0 - 0.6 * u), r)
		sp.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.35, 0.0, 1.0)))
	if uzak < 45.0:
		var s := O.mi(v, "sis", O.su("K", 0.6), {"akis": 0.6, "dalga": 0.05})
		O.sahne().add_child(s)
		s.global_position = at
		s.rotation.y = randf() * TAU
		O.surec(s, 1.4, func(x: float):
			var u := clampf(x / 0.4, 0.0, 1.0)
			s.scale = Vector3(0.85 + 0.35 * x, 0.4 + 0.6 * u, 0.85 + 0.35 * x)
			s.rotation.y += 0.004
			s.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.9, 0.0, 1.0)))
	var wl := WaterWaves.surface_at(at, 1.5)
	if not is_nan(wl):
		WaterWaves.react(Vector3(at.x, wl, at.z), 4.5, "water")
	else:
		O.YI.ekle(at, 4.5, O.YI.SU, 6.0)
		O.YI.ekle(at, 6.0, O.YI.RUZGAR, 0.7, Vector3.ZERO, 1.0)
	Sfx.play("water", at, 0.7, 0.8)
