extends RefCounted
## Raiton kart 019 · Jigokuzuki v2 (palet A): parmak uçlarında yoğunlaşan şimşek; dört uç geniş tarak (Yonhon, 4 m), üç uç ortak kama
## (Sanbon, 5.5 m, yanda şok halkası), tek uç uzun ince mızrak (Ippon, 11 m). Görünen boy oyundaki erişimle birebir.
## Oynanış eskisiyle birebir (raiton_g6.jigokuzuki): parmak seçimi (mod + ustalık ≥ 40 → 1, mod ya da ustalık ≥ 25 → 3, yoksa 4),
## erişim 4 / 5.5 / 11, çarpan 0.9 / 1.2 / 2.0; meşguliyet 0.5; 0.2 sn'de 6 noktada 0.8 m küre (çarpan/2, knock 8, hitstop 0.05,
## 3 ve 1 parmakta savunma deler); Sanbon'da 4 m küre 0.4 (knock 18); başlık yazısı. Eski tam beden zırh görseli yerine kendi kol / parmak yayları.
## Görsel: plan/blender/raiton/v2/jigokuzuki.py → data/fx_jigokuzuki.bin.

const ID := "jigokuzuki"
const RO := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const RY := preload("res://scripts/combat/fx/raiton_v2/r1120_yardim.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := RO.yukle(ID)
	var d: Vector3 = pj.fwd(c, t)
	var modo = (c is Player and Buffs.has("raiton_chakura_modo")) or (not (c is Player) and c.get("buffs") != null and c.buffs.has("raiton_chakura_modo"))
	var mast = Mastery.get_v(Game.profile, "raiton") if c is Player else 50.0
	var fingers = 1 if (modo and mast >= 40.0) else (3 if modo or mast >= 25.0 else 4)
	var reach = {4: 4.0, 3: 5.5, 1: 11.0}[fingers]
	var mul = {4: 0.9, 3: 1.2, 1: 2.0}[fingers]
	if not v.is_empty():
		_yuk(pj, v, c, 1.0)
	pj.busy(c, 0.5)
	pj.anim(c, "cross", 1.6)
	var cw: WeakRef = weakref(c)
	pj.after(0.2, func():
		var x = cw.get_ref()
		if x == null or not pj.live(x):
			return
		var a: Vector3 = x.global_position + Vector3.UP * 1.2 + d * 0.6
		var b: Vector3 = a + d * reach
		if not v.is_empty():
			_saplama(v, a, b, fingers, reach)
		for k in 6:
			pj.hit(x, a.lerp(b, k / 5.0), 0.8, pj.inf(x, ID, mul / 2.0, {"knock": 8.0, "kind": "heavy", "element": "raiton", "hitstop": 0.05, "pierce_guard": fingers <= 3}))
		if fingers == 3:   # Sanbon: kolu savurunca çevreye şok dalgası
			if not v.is_empty():
				_supurme(v, pj.gp(x.global_position))
			pj.hit(x, x.global_position + Vector3.UP, 4.0, pj.inf(x, ID, 0.4, {"knock": 18.0, "kind": "heavy", "element": "raiton"}))
		Combat.popup_text(x.global_position + Vector3.UP * 2.5, {4: "Yonhon Nukite", 3: "Sanbon Nukite", 1: "Ippon Nukite!"}[fingers], Color(0.75, 0.9, 1.0))
		Sfx.play("chidori", a, 1.3 + (4 - fingers) * 0.12))   # parmak azaldıkça incelen tiz ses


## Yüklenme: ön kol boyunca ince yaylar + parmak uçlarında sıçrayan kısa yaylar (bileğin önünde)
static func _yuk(pj, v: Dictionary, c: Node3D, sn: float) -> void:
	var k := RO.mi(v, "parmak", RO.simsek("A", 1.8))
	RY.kemik_uc(pj, c, k, "RightHand", "RightLowerArm", 0.25, 0.25, sn)
	if is_instance_valid(k):
		RY.oynat(k, 0.06, sn - 0.25, 0.2, 0.02, 28.0)


## Saplama: kökten uca 0.05 sn'de uzar, kısa tutar, söner; uçta küçük kıvılcım, ortada ışık
static func _saplama(v: Dictionary, a: Vector3, b: Vector3, parmak: int, reach: float) -> void:
	var ad: String = {4: "yonhon", 3: "sanbon", 1: "ippon"}[parmak]
	var mi := RO.mi(v, ad, RO.simsek("A", 1.9))
	RO.sahne().add_child(mi)
	RY.ara(mi, a, b, reach, Vector2(1.0, 1.0))
	RY.oynat(mi, 0.05, 0.12 if parmak != 1 else 0.16, 0.15, 0.01 if parmak == 1 else 0.02, 26.0)
	RY.flas(a.lerp(b, 0.4), 5.0, reach, 0.2)
	RY.kivil(b, 6 if parmak == 1 else 10, (b - a).normalized(), 35.0 if parmak == 1 else 60.0, Vector2(2.0, 6.0), ["CBF9FF", "4FAFFF"])


## Sanbon savuruşu: ayak dibinde yatay kırık halka 0.4 → 1 yarıçapa açılır (gerçek alan 4 m)
static func _supurme(v: Dictionary, p: Vector3) -> void:
	var h := RO.mi(v, "supurme", RO.simsek("A", 1.7))
	RO.sahne().add_child(h)
	h.global_position = p
	h.rotation.y = randf() * TAU
	h.set_instance_shader_parameter("titre", 0.04)
	RO.surec(h, 0.35, func(x: float):
		var u := clampf(x / 0.16, 0.0, 1.0)
		h.scale = Vector3.ONE * (0.25 + 0.75 * (1.0 - pow(1.0 - u, 3.0)))
		h.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.2, 0.0, 1.0)))
