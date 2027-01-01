extends RefCounted
## Suien: Wakimizu Hashira v2 (Suiton rehberi kart 108): ön uyarı halkalarını izleyen kademeli yeşil sütunlar. Palet G.
## Oynanış eskisiyle birebir (suiton_g22.wakimizu_hashira): hedef menzili 22, nokta = hedefin ayağı ya da önde 10 m, meşguliyet 0.8,
## "crouch" 1.3; merkez + 5 m uzakta altı çevre noktası (rastgele başlangıç açısı); k = 0..6 için uyarı 0.15 + k × 0.16 sn, yükseliş
## 0.55 + k × 0.16 sn (her noktada 0.40 sn kaçış payı); yükselişte sarsıntı 0.12, +2 m'de 2.9 yarıçaplı isabet (hasar 0.3 × klan çarpanı,
## savurma 2, fırlatma 13, ağır, duraklama 0.05) + ıslak 5 sn, SavasSuyu 1.0. Merkez sütun biraz daha dolgun (1.0 / 0.85).
## Görsel: plan/blender/suiton/v2/suien_wakimizu_hashira.py → data/fx_suien_wakimizu_hashira.bin. Her nokta kendi kaynayan uyarı halkası
## (isabet yarıçapında) → kendi burgulu sütunu; tepe içi boş taça açılır; ağır damlalar dışa düşer (sonraki uyarıları örtmez). Uyarılar
## meşguliyet bitse de kendi zamanında sürer.

const ID := "suien_wakimizu_hashira"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _S():
	return LazyFx.g("SuienFX")


static func _wet(pj, hits: Array, d := 5.0) -> void:
	for e in hits:
		pj.st(e, "wet", d)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 22.0)
	var at: Vector3 = _S()._spot(pj, c, tt, 10.0)
	pj.busy(c, 0.8)
	_S()._face(c, at)
	pj.anim(c, "crouch", 1.3)
	var m: float = _S()._mult(c)
	var spots: Array = [at]
	var a0 := randf() * TAU
	for k in 6:
		var a := a0 + k * TAU / 6.0
		spots.append(pj.gp(at + Vector3(cos(a), 0, sin(a)) * 5.0))
	var h := {"c": c}   # sonra çalışan işlevler yapanı sözlükten alır (silinmiş yakalama hatası olmasın)
	var rh: float = 2.9 * sqrt(maxf(1.0, VFX.yog))   # görsel uyarı = gerçek isabet yarıçapı
	for k in spots.size():
		var p: Vector3 = spots[k]
		pj.after(0.15 + k * 0.16, func():
			_uyari(v, p, rh))
		pj.after(0.55 + k * 0.16, func():
			var cc = h["c"]
			if not is_instance_valid(cc) or not pj.live(cc):
				return
			var s := 1.0 if k == 0 else 0.85
			_sutun(v, p, s)
			pj.shake(0.12)
			_wet(pj, pj.hit(cc, p + Vector3.UP * 2.0, 2.9, pj.inf(cc, ID, 0.3 * m, {"knock": 2.0, "launch": 13.0, "kind": "heavy", "element": "suiton", "hitstop": 0.05})))
			SavasSuyu.bas(p, 1.0)
			Sfx.play("water", p, randf_range(1.0, 1.25), 0.7))


## Uyarı: 0.40 sn kaynayan halka (açılır, kenar dişleri döner); sütun yükselince söner
static func _uyari(v: Dictionary, p: Vector3, rh: float) -> void:
	Sfx.play("clink", p, randf_range(2.0, 2.3), 0.15)   # hafif çınlama
	if v.is_empty():
		return
	var u0 := O.mi(v, "uyari", O.su("G", 0.6), {"dalga": 0.01, "kopuk": 1.0})
	O.sahne().add_child(u0)
	u0.global_position = p + Vector3.UP * 0.03
	u0.rotation.y = randf() * TAU
	O.surec(u0, 0.5, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 2.0)
		var r := rh * (0.35 + 0.65 * u)
		u0.scale = Vector3(r, 1.0 + 0.6 * sin(x * 40.0) * u, r)
		u0.rotation.y += 1.5 / 60.0
		u0.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.1, 0.0, 1.0)))


## Sütun: 0.12 sn'de fışkırır, 0.3 sn durur, tepeden 0.45 sn'de söner; taç dışa açılır; dip halkası kabarır; ağır damlalar dışa düşer
static func _sutun(v: Dictionary, p: Vector3, s: float) -> void:
	if v.is_empty():
		return
	var uzak := O.kamera_uzak(p)
	var mt := O.su("G", 0.6)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	kok.rotation.y = randf() * TAU
	var su := O.mi(v, "sutun", mt, {"dalga": 0.08, "akis": 6.0, "salinim": 0.15, "kopuk": 1.0})
	var tc := O.mi(v, "tac", mt, {"dalga": 0.06, "salinim": 0.1, "kopuk": 1.0})
	var dp := O.mi(v, "kok", mt, {"dalga": 0.05, "kopuk": 1.0})
	kok.add_child(su)
	kok.add_child(tc)
	kok.add_child(dp)
	O.surec(kok, 0.95, func(x: float):
		var c1 := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 3.0)
		var son := clampf((x - 0.42) / 0.45, 0.0, 1.0)
		su.scale = Vector3(s * (0.7 + 0.3 * c1), maxf(0.02, c1), s * (0.7 + 0.3 * c1))
		su.rotation.y = x * 3.0
		su.set_instance_shader_parameter("sonum", son)
		var ta := clampf((x - 0.08) / 0.2, 0.0, 1.0)
		tc.scale = Vector3(s * (0.4 + 0.8 * ta), maxf(0.02, c1), s * (0.4 + 0.8 * ta))
		tc.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.4, 0.0, 1.0))
		dp.scale = Vector3.ONE * s * (0.5 + 0.7 * c1)
		dp.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.5, 0.0, 1.0)))
	if uzak < 45.0:
		var dm := O.damla(10 if uzak < 25.0 else 4, 1.6 * s, Vector3.UP, 55.0, 3.0, 6.0, ["C6FFDB", "27BC8A"])
		O.sahne().add_child(dm)
		dm.global_position = p + Vector3.UP * 6.5 * s
		dm.get_tree().create_timer(1.6).timeout.connect(dm.queue_free)
	Sfx.play("whoosh", p, 0.7, 0.5)   # sert jet
