extends RefCounted
## Raiton: Bakurai v2 (Raiton rehberi kart 084, palet G): gecikmeli yer altı elektrik yükü.
## Oynanış eskisiyle birebir (raiton_g5.raiton_bakurai): meşguliyet 0.6, hedef 24 m (yoksa önde 10 m), yük yere gömülür;
## +0.6 sn patlama: 4.5 m vuruş (1.4, itme 6, kaldırma 10, sersem 0.8; yapan yaşıyorsa), sarsıntı 0.8.
## Görsel: plan/blender/raiton/v2/raiton_bakurai.py → data/fx_raiton_bakurai.bin. Elden yere kanal, parlak düğüm zemine küçülerek girer,
## yüzeyde vuruş sınırına kadar ince çatlaklar nabız atar, merkez kısa süre kararır (gecikme boyunca kaldırma görseli YOK);
## patlamada zemin plakaları aşağıdan açılır, elektrik yukarı fırlar, pahlı taşlar uçar, krater izi kalır.

const ID := "raiton_bakurai"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r81_90_ortak.gd")
const DO := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const TAS := ["A39C92", "6B655F", "36322F"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 24.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	if not v.is_empty():
		_gom(v, pj.hand_pos(c, true), at)
	var h := {"c": c}   # sonradan çalışan işlev silinmiş düğümü doğrudan yakalamaz (tutucu sözlük)
	pj.after(0.6, func(): _ates(pj, v, h, at))
	Sfx.play("chidori", at, 1.4)


static func _ates(pj, v: Dictionary, h: Dictionary, at: Vector3) -> void:
	if not v.is_empty():
		_patla(v, at)
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if pj.live(c):
		pj.hit(c, at + Vector3.UP, 4.5, pj.inf(c, ID, 1.4, {"knock": 6.0, "launch": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.8}))
	pj.shake(0.8)
	Sfx.play("thunder", at, 1.0)


## Gömme: elden kanal → düğüm zemine küçülerek girer → çatlaklar sınıra yürür ve nabız atar; son 0.15 sn merkez kararır
static func _gom(v: Dictionary, el: Vector3, at: Vector3) -> void:
	R.kopru(v, "at", "G", el, at + Vector3.UP * 0.3, 0.25, 1.0, 0.05)
	var dg := R.kanal(v, "dugum", "G", {"titre": 0.02, "sik": 30.0}, 1.9)
	O.sahne().add_child(dg)
	dg.global_position = at + Vector3.UP * 0.5
	O.surec(dg, 0.35, func(x: float):
		var u := clampf(x / 0.35, 0.0, 1.0)
		dg.global_position = at + Vector3.UP * (0.5 - 0.85 * u * u)
		dg.scale = Vector3.ONE * (1.0 - 0.7 * u)
		dg.rotation.y += 0.3)
	var su := WaterWaves.surface_at(at + Vector3.UP * 0.3, 1.2)
	var cat := R.kanal(v, "catlak", "G", {"titre": 0.0, "sik": 10.0, "yuru": 0.0, "guc": 0.6})
	O.sahne().add_child(cat)
	cat.global_position = Vector3(at.x, (su if not is_nan(su) else at.y) + 0.03, at.z)
	cat.rotation.y = randf() * TAU
	cat.scale = Vector3(4.5, 1.0, 4.5)   # sınır = gerçek vuruş yarıçapı
	O.surec(cat, 0.75, func(x: float):
		cat.set_instance_shader_parameter("yuru", clampf((x - 0.15) / 0.3, 0.0, 1.0) * 1.05)
		var nabiz := 0.55 + 0.45 * pow(absf(sin(x * 18.0)), 4.0)
		if x > 0.45 and x < 0.6:
			nabiz = 0.15   # merkez kısa süre kararır
		cat.set_instance_shader_parameter("guc", nabiz)
		cat.set_instance_shader_parameter("sonum", clampf((x - 0.62) / 0.13, 0.0, 1.0)))
	Sfx.play("rai_eda_topla", at, 0.7, 0.6)   # kısık sayım


## Patlama: plakalar aşağıdan açılır (0.08 sn), elektrik yukarı fırlar, taşlar uçar; plakalar ~6 sn durur, sonra iner ve çözülür
static func _patla(v: Dictionary, at: Vector3) -> void:
	var uzak := O.kamera_uzak(at)
	var su := WaterWaves.surface_at(at + Vector3.UP * 0.3, 1.2)
	var yon := randf() * TAU
	if is_nan(su):
		var k := DO.mi(v, "kaya_ac", O.govde(TAS), {}, true)
		O.sahne().add_child(k)
		k.global_position = at + Vector3.DOWN * 0.7
		k.rotation.y = yon
		O.surec(k, 7.0, func(x: float):
			var u := 1.0 - pow(1.0 - clampf(x / 0.08, 0.0, 1.0), 3.0)
			var in_ := clampf((x - 6.2) / 0.8, 0.0, 1.0)
			k.global_position = at + Vector3.UP * (-0.7 + 0.72 * u - 0.6 * in_)
			k.set_instance_shader_parameter("titre", 0.03 if x < 0.25 else 0.0)
			k.set_instance_shader_parameter("sonum", in_))
		R.iz(v, "iz", at, 7.2, 10.0, yon)
		R.taslar(v, ["tas0", "tas1", "tas2"], at, 9 if uzak < 20.0 else 4, 6.0, TAS, 1.8)
		R.toz(at, 18, 2.2, 6.0)
	else:
		WaterWaves.react(Vector3(at.x, su, at.z), 4.0, "water")
	var p := R.kanal(v, "patla", "G", {"titre": 0.08, "sik": 28.0, "yuru": 0.0}, 1.9)
	O.sahne().add_child(p)
	p.global_position = at
	p.rotation.y = yon
	O.surec(p, 0.55, func(x: float):
		p.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 1.05)
		p.scale = Vector3(1.0, 0.7 + 0.3 * clampf(x / 0.1, 0.0, 1.0), 1.0)
		p.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.43, 0.0, 1.0)))
	R.isik(at + Vector3.UP, 10.0, 16.0, 0.3)
	R.kivilcim(at + Vector3.UP * 0.3, 18, Vector3.UP)
	Sfx.play("boom", at, 0.6, 0.8)   # kalın bas
