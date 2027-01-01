extends RefCounted
## Fūton: Uzukaze v2 (Fūton rehberi 067, palet V): hedef altında küçük çekim gözü.
## Oynanış eskisiyle birebir (futon_g3.futon_uzu): meşguliyet 0.5, menzil 22; merkez hedefin ayağı (yoksa 8 m önde, yere oturtulmuş);
## 0.2 sn'de 2.4 m içindeki düşmanlar 0.8 sn boyunca 3 m döndürülerek kaldırılır (sersem) + vuruş 0.9 (savurma 2, kaldırma 4, ağır);
## 1.0 sn'de çakılma: rüzgâr yanan zemini büyütür (2.5 m).
## Görsel: plan/blender/futon/v2/futon_uzu.py → data/fx_futon_uzu.bin. Ayak hizasında merkeze kıvrılan yassı kollar, taban ortası
## koyulaşır; 0.2 sn'de hedefin çevresinde kısa sıkı spiral yükselir ve döner (geniş yürüyen tayfun değil); 1.0 sn'de sarmal bir anda
## yassılaşır, yerde kesik halka ve toz dışa atılır.

const ID := "futon_uzu"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const GOZ := ["94C3C4", "6E9BA5", "4D727F", "3A5762", "2B3F47", "1F2E35"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.5)
	var tt = pj.tg(c, t, 22.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 8.0)
	if not v.is_empty():
		_girdap(v, at)
	var h := {"c": c}   # geç çalışan işlevler silinebilen düğümü doğrudan yakalamasın (tutucu + geçerlilik)
	pj.after(0.2, func():
		var cc = h["c"]
		if not is_instance_valid(cc):
			return
		for e in pj.enemies_near(cc, at, 2.4):
			if not pj.live(e):
				continue
			pj._wind_lift(cc, e, 3.0, 0.8)
			pj.hit(cc, e.global_position + Vector3.UP, e.radius + 0.4, pj.inf(cc, ID, 0.9, {"knock": 2.0, "launch": 4.0, "kind": "heavy", "element": "fuuton"})))
	pj.after(1.0, func():
		GroundFX.wind(at + Vector3.UP * 0.3, 2.5)   # rüzgâr yanan zemini büyütür
		Sfx.play("land", at, 0.7, 0.8))   # sert düşüş
	Sfx.play("wind", at, 1.2)
	Sfx.play("whoosh", at, 0.7, 0.5)   # kısa emiş


static func _girdap(v: Dictionary, at: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at + Vector3.UP * 0.03
	var V := O.akim("V")
	var tb := O.mi(v, "taban", V, {"yuru": 0.0, "akis": -4.0, "bosluk": 0.3})
	var gz := O.mi(v, "goz", O.kutle(GOZ, 1.0), {"akis": 3.0, "dalga": 0.0, "salinim": 0.0})
	var sr := O.mi(v, "sarmal", V, {"yuru": 0.0, "akis": 6.0, "bosluk": 0.25, "salinim": 0.04})
	var ys := O.mi(v, "yassi", V, {"akis": 3.0, "bosluk": 0.1})
	for m in [tb, gz, sr, ys]:
		kok.add_child(m)
	sr.visible = false
	ys.visible = false
	gz.scale = Vector3.ONE * 0.05
	var st := {"son": 0.0, "cikti": false}
	O.surec(kok, 1.45, func(x: float):
		var dt := maxf(0.0, x - float(st["son"]))
		st["son"] = x
		# 0-0.2: kollar merkeze kıvrılır, taban ortası koyulaşır
		var u0 := clampf(x / 0.2, 0.0, 1.0)
		tb.scale = Vector3.ONE * lerpf(1.35, 1.0, u0)
		tb.rotation.y += 5.0 * dt
		tb.set_instance_shader_parameter("yuru", u0 * 2.0)
		tb.set_instance_shader_parameter("sonum", clampf((x - 0.9) / 0.15, 0.0, 1.0))
		gz.scale = Vector3.ONE * maxf(0.05, clampf((x - 0.05) / 0.15, 0.0, 1.0))
		gz.rotation.y += 4.0 * dt
		gz.set_instance_shader_parameter("sonum", clampf((x - 1.0) / 0.12, 0.0, 1.0))
		# 0.2-1.0: kısa sıkı spiral yükselir ve döner (üç kol: kare başı ~9.5°)
		if x >= 0.2:
			sr.visible = true
			sr.rotation.y += 10.0 * dt
			sr.set_instance_shader_parameter("yuru", clampf((x - 0.2) / 0.18, 0.0, 1.0) * 2.0)
		# 1.0: sarmal bir anda yassılaşır, yerde kesik halka dışa açılır, toz dışa atılır
		if x >= 1.0:
			var u := clampf((x - 1.0) / 0.08, 0.0, 1.0)
			sr.scale = Vector3(1.0 + 0.6 * u, lerpf(1.0, 0.04, u), 1.0 + 0.6 * u)
			sr.set_instance_shader_parameter("sonum", clampf((x - 1.06) / 0.1, 0.0, 1.0))
			ys.visible = true
			var w := clampf((x - 1.0) / 0.32, 0.0, 1.0)
			ys.scale = Vector3.ONE * (0.8 + 2.0 * (1.0 - pow(1.0 - w, 3.0)))
			ys.rotation.y += 3.0 * dt
			ys.set_instance_shader_parameter("sonum", clampf((w - 0.5) / 0.5, 0.0, 1.0))
			if not st["cikti"]:
				st["cikti"] = true
				_toz(at))


static func _toz(at: Vector3) -> void:
	O.YI.ekle(at, 3.0, O.YI.RUZGAR, 0.8, Vector3.ZERO, 1.0)
	var uzak := O.kamera_uzak(at)
	if uzak > 45.0:
		return
	var yc := FutonLib.ground_col(at)
	var renk := ["5E8A3A", "3E5F2A"] if FutonLib.has_leaves(at) else [yc.to_html(false), yc.darkened(0.3).to_html(false)]
	var z := O.zerre(16 if uzak < 15.0 else 6, 0.6, Vector3.UP, 80.0, 1.0, 2.5, renk)
	var pm := z.process_material as ParticleProcessMaterial
	pm.radial_velocity_min = 4.0
	pm.radial_velocity_max = 7.0
	O.sahne().add_child(z)
	z.global_position = at + Vector3.UP * 0.15
	z.get_tree().create_timer(1.2).timeout.connect(z.queue_free)
