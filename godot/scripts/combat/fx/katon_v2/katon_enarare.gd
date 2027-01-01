extends RefCounted
## Katon: En'arare v2 (Katon rehberi kart 57): koyu aralıklar arasından yağan kısa ve ufak ateş dolusu.
## Oynanış eskisiyle birebir (katon_g8.enarare): meşguliyet 0.8; hedef 26 m (yoksa 12 m ileri); 1.8 sn boyunca 0.08 sn'de bir alanda
## (±4 m) rastgele nokta, 1.5 m içindekilere hasar 0.15 (geri itme 0.5, hafif, yanma 1.0); "fire" sesi.
## Görsel: plan/blender/katon/v2/katon_enarare.py → data/fx_katon_enarare.bin. Ağızdan göğe birkaç tane; hedef alanın üstünde koyu kül dilimleri
## arasında kesik sıcak çizgiler; ufak taneler çok kısa damla iziyle farklı evrelerde eğik düşer; zeminde anlık nokta parlaması + minik sekme,
## ara sıra kavruk benek; alanın kenarı yerde kesik sıcak çizgiyle uzaktan seçilir. Tane başına ışık / ses yok (tek ışık, adım başına bir tıkırtı).

const ID := "katon_enarare"
const BOYA := {
	"tane": [Vector3(0.45, 0.035, 0.02), Vector3(2, 0.42, 0.02), Vector3(3.2, 1.6, 0.08), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.2, 3), "kontrast": 1.3, "yirt": 0.35, "kontur": 0.1}],
	"bulut": [Vector3(0.045, 0.016, 0.018), Vector3(0.17, 0.055, 0.035), Vector3(0.95, 0.2, 0.03), Vector3(2.6, 1.2, 0.12), {"sik": Vector2(1.6, 4.5), "kontrast": 1.5, "yirt": 0.62, "delik": 0.12, "kontur": 0.08}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/katon_v2/yardim_k51.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (kendi 60 kare/sn klibi: bilek döner, avuç aşağı), 0.5 sn bırakış
const PANIM := {"base": "breath", "bl": "k_katon_enarare", "pre": 0.7, "post": 0.5, "kendi": true}
const BULUT := ["FFE458", "FFB21C", "EF390C", "4A2A26", "2A1E1E", "1A1416"]
const YUK := 7.0


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 26.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	var egim: Vector3 = c.face_dir() * 0.35 + Vector3(randf_range(-0.15, 0.15), 0, randf_range(-0.15, 0.15))
	var cok := O.kamera_uzak(at) > 55.0
	if not v.is_empty():
		_hazirlik(pj, c, v, at)
	# --- oynanış (katon_g8.enarare'den birebir)
	var cw = O.zb(c)   # gecikmeli geri çağrılar silinen atanı doğrudan yakalamasın
	pj.every(1.8, 0.08, func(_i, _k):
		var c2 = cw.get_ref()
		if c2 == null:
			return
		var q = at + Vector3(randf_range(-4, 4), 0, randf_range(-4, 4))
		if not v.is_empty():
			for j in (1 if cok else 3):
				var yer: Vector3 = pj.gp(q + Vector3(randf_range(-0.8, 0.8), 0, randf_range(-0.8, 0.8)))
				_tane(v, yer, egim, j * 0.06 + randf() * 0.03, cok)
			if randf() < 0.6:
				Sfx.play("clink", q, randf_range(1.6, 2.2), 0.25)   # çatıya dolu gibi düzensiz tıkırtı
		for e in pj.enemies_near(c2, q, 1.5):
			if pj.live(e):
				pj.hit(c2, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c2, ID, 0.15, {"knock": 0.5, "kind": "light", "element": "katon", "burn": 1.0})), Callable())
	Sfx.play("fire", at, 1.1)


## Ağızdan göğe birkaç tane; alanın üstünde kül dilimi + kesik sıcak çizgiler; yerde alan kenarı
static func _hazirlik(pj, c: Node3D, v: Dictionary, at: Vector3) -> void:
	var mo: Vector3 = KA.agiz(pj, c)
	for q in 5:
		var up: Vector3 = (Vector3.UP + c.face_dir() * 0.35 + Vector3(randf_range(-0.2, 0.2), 0, randf_range(-0.2, 0.2))).normalized()
		var m := O.mi(v, "tane", _boya("tane"), {"dalga": 0.0, "salinim": 0.02, "akis": 5.0, "ton_kay": 0.2})
		O.sahne().add_child(m)
		m.global_position = mo
		m.look_at(mo + up, Vector3.RIGHT)
		m.scale = Vector3.ONE * 1.6
		var gec := q * 0.04
		O.surec(m, 0.55 + gec, func(x: float):
			var u := clampf((x - gec) / 0.5, 0.0, 1.0)
			m.visible = x >= gec
			m.global_position = mo + up * 13.0 * (1.0 - (1.0 - u) * (1.0 - u))
			m.set_instance_shader_parameter("sonum", clampf((u - 0.6) / 0.4, 0.0, 1.0)))
	var b := O.mi(v, "bulut", _boya("bulut"), {"dalga": 0.03, "salinim": 0.0, "akis": 1.2})
	O.sahne().add_child(b)
	b.global_position = at + Vector3.UP * YUK
	b.rotation.y = randf() * TAU
	var l := O.isik(b, 2.5, 12.0)
	if l:
		l.position = Vector3.DOWN * 2.0
	var dc: Decal = null
	var tx: Dictionary = v.get("t", {})
	if tx.has("sinir"):
		dc = Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = tx["sinir"]
		dc.texture_emission = tx["sinir"]
		dc.emission_energy = 1.4
		dc.size = Vector3(11.0, 4.0, 11.0)
		dc.cull_mask = 0xFFFFF
		dc.modulate = Color(1, 1, 1, 0)
		O.sahne().add_child(dc)
		dc.global_position = at + Vector3.UP * 0.5
	Y.dongu_ses(b, "fire", 2.3, 0.25, 1.5)
	var dcw = O.zb(dc)   # alan kenarı bitmeden silinir: doğrudan yakalanmaz
	O.surec(b, 2.4, func(x: float):
		var dc2 = dcw.get_ref()
		var g := 1.0 - pow(1.0 - clampf(x / 0.3, 0.0, 1.0), 3.0)
		var son := clampf((x - 1.9) / 0.45, 0.0, 1.0)
		b.scale = Vector3(5.6 * (0.3 + 0.7 * g), 1.0 + 0.6 * g, 5.6 * (0.3 + 0.7 * g))
		b.rotation.y += 0.002
		b.set_instance_shader_parameter("sonum", son)
		b.set_instance_shader_parameter("ton_kay", 0.15 * sin(x * 13.0))   # çizgiler titreşir
		if l:
			l.light_energy = (2.5 + 0.8 * sin(x * 21.0)) * (1.0 - son)
		if dc2 and is_instance_valid(dc2):
			dc2.modulate = Color(1, 1, 1, g * (1.0 - son))
			if son >= 1.0:
				dc2.queue_free())


## Tek tane: bulut katından eğik, ivmeli düşüş (0.2 sn) → nokta parlaması + minik sekme; ara sıra kavruk benek
static func _tane(v: Dictionary, yer: Vector3, egim: Vector3, gec: float, cok: bool) -> void:
	var d := (Vector3.DOWN + egim).normalized()
	var bas := yer - d * YUK
	var m := O.mi(v, "tane", _boya("tane"), {"dalga": 0.0, "salinim": 0.02, "akis": 5.0})
	O.sahne().add_child(m)
	m.global_position = bas
	m.look_at(bas + d, Vector3.RIGHT if absf(d.y) > 0.95 else Vector3.UP)
	m.scale = Vector3.ONE * randf_range(1.3, 1.8)
	m.visible = false
	var sek := {"v": false}
	O.surec(m, gec + 0.42, func(x: float):
		if x < gec:
			return
		m.visible = true
		var u := clampf((x - gec) / 0.2, 0.0, 1.0)
		if u < 1.0:
			m.global_position = bas.lerp(yer + Vector3.UP * 0.08, u * u)
			return
		if not sek["v"]:
			sek["v"] = true
			if not cok:
				_sek(v, yer)
			if randf() < 0.3:
				Y.iz(v, "benek", yer, randf_range(0.8, 1.3), 4.0)
			m.look_at(m.global_position + Vector3(d.x, 0.6, d.z), Vector3.RIGHT)
		# minik sekme: kısa bir sıçrayış ve sönüş
		var s := clampf((x - gec - 0.2) / 0.22, 0.0, 1.0)
		m.global_position = yer + Vector3(d.x * 0.5 * s, 0.08 + 0.35 * sin(s * PI), d.z * 0.5 * s)
		m.scale = Vector3.ONE * 0.9 * (1.0 - 0.5 * s)
		m.set_instance_shader_parameter("isi", 1.0 - 0.7 * s)
		m.set_instance_shader_parameter("sonum", s))


static func _sek(v: Dictionary, p: Vector3) -> void:
	var m := O.mi(v, "sek", _boya("tane"), {"dalga": 0.0, "salinim": 0.03, "ton_kay": 0.6})
	O.sahne().add_child(m)
	m.global_position = p + Vector3.UP * 0.03
	m.rotation.y = randf() * TAU
	O.surec(m, 0.14, func(x: float):
		var u := x / 0.14
		m.scale = Vector3.ONE * (1.0 + 1.4 * u)
		m.set_instance_shader_parameter("ton_kay", 0.6 * (1.0 - u))
		m.set_instance_shader_parameter("sonum", clampf((u - 0.4) / 0.6, 0.0, 1.0)))
