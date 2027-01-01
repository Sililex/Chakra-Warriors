extends RefCounted
## Suiton: Suijinchū v2 (Suiton rehberi kart 049): yukarı taşıyan geniş, köpüklü su sütunu.
## Oynanış eskisiyle birebir (suiton_g4.suijinchu): hedef 20 m (yoksa 8 m ileri, zemin), meşguliyet 0.8; 0.2 sn'de 3 m içine
## hasar 1.4, knock 3, launch 20, heavy; sarsıntı 0.6.
## Görsel: plan/blender/suiton/v2/suiton_suijinchu.py → data/fx_suiton_suijinchu.bin. Yapandan hedefe yerde su dili koşar, zemin halkası
## merkeze kapanırken ortası kubbe gibi şişer; 0.2 sn'de sütun 7 m'ye fışkırır (fırlatılan hedefin yüksekliği), çevresinde geri akan
## kalın yan perdeler; tepede geniş taç açılır, su etek halinde aşağı döner; yerde ıslak iz.

const ID := "suiton_suijinchu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 0.8)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 8.0)
	var g0 = pj.gp(c.global_position)
	var yol: Vector3 = at - g0
	yol.y = 0.0
	_hazirlik(v, g0, at, yol)
	pj.after(0.2, func():
		_sutun(v, at)
		pj.hit(c, at + Vector3.UP, 3.0, pj.inf(c, "suiton_suijinchu", 1.4, {"knock": 3.0, "launch": 20.0, "kind": "heavy", "element": "suiton"}))
		pj.shake(0.6))
	Sfx.play("water", at, 0.6)


## 0-0.2 sn: yerde koşan su dili + merkeze kapanan halka + şişen kubbe (dip gümbürtüsü)
static func _hazirlik(v: Dictionary, g0: Vector3, at: Vector3, yol: Vector3) -> void:
	var W := O.su("W", 0.6)
	var L := yol.length()
	if L > 1.0:
		var ak := O.mi(v, "akim", W, {"akis": 4.0, "dalga": 0.05, "kopuk": 1.0})
		O.sahne().add_child(ak)
		ak.global_position = g0 + Vector3.UP * 0.02
		ak.look_at(ak.global_position + yol / L, Vector3.UP)
		O.surec(ak, 0.45, func(x: float):
			var u := clampf(x / 0.2, 0.0, 1.0)
			ak.scale = Vector3(1.0, 1.0, maxf(0.05, L * u))
			ak.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.25, 0.0, 1.0)))
	var hl := O.mi(v, "halka", W, {"akis": 1.5, "dalga": 0.04, "kopuk": 1.0})
	var kb := O.mi(v, "kubbe", W, {"akis": 1.0, "dalga": 0.06, "kopuk": 1.0})
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at + Vector3.UP * 0.02
	kok.add_child(hl)
	kok.add_child(kb)
	O.surec(kok, 0.3, func(x: float):
		var u := clampf(x / 0.2, 0.0, 1.0)
		var r := lerpf(4.0, 1.0, u * u)
		hl.scale = Vector3(r, 1.0 + u, r)
		kb.scale = Vector3(0.6 + 0.4 * u, maxf(0.05, u * 1.3), 0.6 + 0.4 * u)
		var s := clampf((x - 0.2) / 0.1, 0.0, 1.0)
		hl.set_instance_shader_parameter("sonum", s)
		kb.set_instance_shader_parameter("sonum", s))
	Sfx.play("earth", at, 0.5, 0.4)


## Sütun: 0-0.2 fışkırır → yan perdeler geri akar → 0.35'te taç açılır → etek aşağı döner → 1.7 sn'de biter
static func _sutun(v: Dictionary, at: Vector3) -> void:
	var W := O.su("W", 0.6)
	var uzak := O.kamera_uzak(at)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.rotation.y = randf() * TAU
	var st := O.mi(v, "sutun", W, {"akis": 5.0, "dalga": 0.08, "salinim": 0.08, "kopuk": 1.0})
	var yn := O.mi(v, "yan", W, {"akis": 3.0, "dalga": 0.06, "kopuk": 1.0})
	var tc := O.mi(v, "tac", W, {"akis": 2.0, "dalga": 0.06, "salinim": 0.1, "kopuk": 1.0})
	var et := O.mi(v, "etek", W, {"akis": 3.0, "dalga": 0.05, "kopuk": 1.0})
	for m in [st, yn, tc, et]:
		kok.add_child(m)
	yn.set_instance_shader_parameter("sonum", 1.0)
	et.set_instance_shader_parameter("sonum", 1.0)
	tc.scale = Vector3.ONE * 0.01
	O.surec(kok, 1.7, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.2, 0.0, 1.0), 2.0)
		st.scale = Vector3(0.8 + 0.2 * u, maxf(0.03, u), 0.8 + 0.2 * u)
		st.set_instance_shader_parameter("sonum", clampf((x - 0.75) / 0.55, 0.0, 1.0))
		# yan perdeler: tepeden aşağı akar (0.12-0.45), sonra çözülür
		if x < 0.8:
			yn.set_instance_shader_parameter("sonum", 1.0 - clampf((x - 0.12) / 0.33, 0.0, 1.0) * 0.87)
		else:
			yn.set_instance_shader_parameter("sonum", 0.13 + 0.87 * clampf((x - 0.8) / 0.5, 0.0, 1.0))
		# taç: sütun tepesinde açılır
		var k := clampf((x - 0.2) / 0.25, 0.0, 1.0)
		tc.position = Vector3(0, 7.0 * u - 0.2, 0)
		tc.scale = Vector3(0.3 + 0.8 * k, 0.3 + 0.7 * k, 0.3 + 0.8 * k) if k > 0.0 else Vector3.ONE * 0.01
		tc.set_instance_shader_parameter("sonum", clampf((x - 0.7) / 0.4, 0.0, 1.0))
		# etek: taçtan aşağı döner (0.45-0.9), sonra çözülür
		if x < 1.0:
			et.set_instance_shader_parameter("sonum", 1.0 - clampf((x - 0.45) / 0.45, 0.0, 1.0) * 0.87)
		else:
			et.set_instance_shader_parameter("sonum", 0.13 + 0.87 * clampf((x - 1.0) / 0.6, 0.0, 1.0)))
	var d := O.damla(70 if uzak < 20.0 else 24, 1.0, Vector3.UP, 40.0, 6.0, 12.0, ["C3F4FA", "289BBF"], true)
	(d.process_material as ParticleProcessMaterial).scale_min = 1.2
	(d.process_material as ParticleProcessMaterial).scale_max = 2.8
	O.sahne().add_child(d)
	d.global_position = at + Vector3.UP * 3.0
	d.get_tree().create_timer(2.0).timeout.connect(d.queue_free)
	var wl := WaterWaves.surface_at(at, 1.5)
	if not is_nan(wl):
		WaterWaves.react(Vector3(at.x, wl, at.z), 3.5, "water")
	else:
		O.YI.ekle(at, 3.5, O.YI.SU, 5.0)
		O.YI.ekle(at, 4.5, O.YI.RUZGAR, 0.8, Vector3.ZERO, 1.0)
	Sfx.play("water", at, 0.4, 1.0)
	kok.get_tree().create_timer(0.8).timeout.connect(func(): Sfx.play("water", at, 0.7, 0.6))
