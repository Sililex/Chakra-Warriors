extends RefCounted
## Katon: Tenka v2 (Katon rehberi kart 70, palet F): mermi yok, yapan kolunu savurmaz; mühür biter bitmez hedefte bir kıvılcım çakar,
## 0.12 sn sonra tam hedefin yerinde ince sarı çentik bir anda yukarı açılır, kısa kızıl diller hedefin alt çevresine yapışır.
## İlk parlama çabuk söner; uzun yanma boyunca hedefle yürüyen küçük, aralıklı diller ve közler kalır.
## Oynanış eskisiyle birebir (tenro_clan_fx.katon_tenka): menzil 22, hedef yoksa uyarı, meşguliyet 0.4, 0.12 sn sonra
## 0.35 × çarpan (knock 0.5, light, yanma 7).
## Görsel: plan/blender/katon/v2/katon_tenka.py → data/fx_katon_tenka.bin. Her şey her karede (60+ FPS).

const ID := "katon_tenka"
const BOYA := {
	"centik": [Vector3(1.2, 0.22, 0.03), Vector3(2.8, 1.2, 0.06), Vector3(4, 3, 0.5), Vector3(6.5, 5.8, 3), {"sik": Vector2(0.8, 3), "kontrast": 0.9, "yirt": 0.2, "kontur": 0.05}],
	"dil": [Vector3(0.16, 0.004, 0.022), Vector3(1.15, 0.05, 0.018), Vector3(2.2, 0.42, 0.04), Vector3(4.4, 2.7, 0.6), {"sik": Vector2(1, 4.5), "kontrast": 1.7, "yirt": 0.58, "delik": 0.04, "kontur": 0.13}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const YANMA := 7.0
## eski etkin zamanlama (seal stili, 0.35 / 0.3); kendi 60 kare/sn klibi (yapan.py anahtarları aynen)
const PANIM := {"base": "seal", "bl": "k_katon_tenka", "pre": 0.35, "post": 0.3, "kendi": true}


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 22.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if tt == null or not pj.live(tt):
		if c is Player:
			Hud.msg(LazyFx.g("Lang").t("Tenka: tutuşturacak hedef yok."), Color(1.0, 0.8, 0.5))
		return
	pj.busy(c, 0.4)
	if c.has_method("face_to"):
		c.face_to(tt.global_position)
	var at: Vector3 = pj.gp(tt.global_position)
	if not v.is_empty():
		_kivilcim(v, tt.global_position + Vector3.UP * 1.0)
	Sfx.play("clink", tt.global_position, 1.8, 0.5)   # keskin çakma
	pj.after(0.12, func():
		var c_l0: Node3D = __cw.get_ref()
		var tt_l0 = __ttw.get_ref()
		if not pj.live(tt_l0):
			return
		if not v.is_empty():
			_ocak(v, at, tt_l0)
		var m: float = Jutsu._mult(c_l0) * Jutsu._elem_bonus(c_l0, "katon")
		tt_l0.take_hit(pj.inf(c_l0, "katon_tenka", 0.35 * m, {"knock": 0.5, "kind": "light", "burn": 7.0}))
		Sfx.play("fire", at, 1.3, 0.8)
		Sfx.play("fire", at, 1.9, 0.35))   # ince uzun cızırtı


## Hedefte çakan kıvılcım (0.12 sn; uçuş yok)
static func _kivilcim(v: Dictionary, p: Vector3) -> void:
	var n := O.mi(v, "kivilcim", _boya("centik"), {"dalga": 0.0, "salinim": 0.0, "ton_kay": 0.3})
	O.sahne().add_child(n)
	n.global_position = p
	n.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	O.surec(n, 0.14, func(x: float):
		var b := sin(clampf(x / 0.14, 0.0, 1.0) * PI)
		n.scale = Vector3.ONE * (0.4 + 0.9 * b)
		n.rotate_object_local(Vector3.UP, 0.12)
		n.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.04, 0.0, 1.0)))


## Ocak: çentik (0.05 sn'de açılır, 0.35'te söner) + dibe yapışan diller (1.5 sn) + uzun yanmada aralıklı küçük diller ve közler
static func _ocak(v: Dictionary, at: Vector3, tt: Node3D) -> void:
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var uzak := O.kamera_uzak(at)
	var hgt: float = float(tt.get("height")) if tt.get("height") != null else 1.8
	var R: float = maxf(0.5, (float(tt.get("radius")) if tt.get("radius") != null else 0.5) * 1.3)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.rotation.y = randf() * TAU
	var ct := O.mi(v, "centik", _boya("centik"), {"dalga": 0.0, "salinim": 0.03, "akis": 4.0, "ton_kay": 0.35})
	kok.add_child(ct)
	# dibe yapışan kısa kızıl diller: her biri kendi ömrüyle ayaktan bele yalar, sönen yerine yenisi doğar; 1.4 sn sonra seyrelir
	var bas := [at, 0.0]
	LazyFx.g("KurbagaV2").diller(LazyFx.g("PathJutsu").get_pinst(), 30 if uzak < 40.0 else 12, YANMA, func(i: int, el: float) -> Array:
		var om := 0.26 + 0.14 * fposmod(i * 0.618, 1.0)
		var q := el / om + fposmod(i * 0.377, 1.0) - 0.35
		var z := fposmod(q, 1.0)
		var tur := floorf(q)
		var yok := float(bas[1])
		var az := smoothstep(0.9, 1.7, el)                                        # uzun yanma: aralıklı birkaç dil
		if q < 0.0 or yok >= 1.0 or fposmod(i * 0.71 + tur * 0.43, 1.0) < az * 0.80:
			return [Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), at), 0.5, 0.0]
		var a := i * 2.39996 + tur * 1.7
		var yn := Vector3(cos(a), 0, sin(a))
		var ic := 0.55 + 0.45 * fposmod(i * 0.53 + tur * 0.29, 1.0)
		var bu := (1.0 + 0.55 * exp(-el * 5.0)) * lerpf(1.0, 0.55, az) * (1.0 - yok)
		var y := hgt * (0.02 + 0.36 * z * bu)
		var eg := (Vector3.UP * 1.0 - yn * 0.38 * z + yn.cross(Vector3.UP) * 0.25 * sin(i * 3.1)).normalized()       # uç bedene doğru toplanır
		var x := yn.cross(eg).normalized()
		var s := hgt * (0.30 + 0.16 * ic) * bu * (0.45 + 0.75 * sin(minf(z * 1.5, 1.0) * PI * 0.5))
		return [Transform3D(Basis(x, eg, x.cross(eg)) * Basis.from_scale(Vector3(s * 0.62, s, s * 0.62)), (bas[0] as Vector3) + yn * R * ic * 0.85 + Vector3.UP * y), 0.10 + 0.85 * fposmod(i * 0.618 + tur * 0.31, 1.0), 1.0 - smoothstep(0.45, 1.0, z)])
	var kr: GPUParticles3D = null
	if uzak < 30.0:
		kr = O.kor(4, R * 0.6, Vector3.UP, 25.0, 0.5, 1.6, false, false)
		kr.position = Vector3(0, 0.3, 0)
		kok.add_child(kr)
	if uzak < 60.0:   # hedefin tabanında açılan küçük kor yarığı
		LazyFx.g("JugoV2").catlak(LazyFx.g("PathJutsu").get_pinst(), at + Vector3.UP * 0.04, maxf(0.75, R * 1.4), 3.0, 1.0)
	var l := O.isik(kok, 4.0, 7.0)
	if l:
		l.position = Vector3(0, 1.0, 0)
	var son := [-1.0]
	O.surec(kok, YANMA, func(x: float):
		var tt_l0: Node3D = __ttw.get_ref()
		if is_instance_valid(tt_l0) and not (tt_l0.has_method("is_dead") and tt_l0.is_dead()):
			kok.global_position = tt_l0.global_position   # hedefle yürür
			bas[0] = tt_l0.global_position
		elif son[0] < 0.0:
			son[0] = x
		var bit := 0.0 if son[0] < 0.0 else clampf((x - son[0]) / 0.3, 0.0, 1.0)
		bas[1] = bit
		# çentik: ince sarı, bir anda yukarı açılır, çabuk söner
		var ac := clampf(x / 0.05, 0.0, 1.0)
		ct.scale = Vector3(0.9 + 0.3 * ac, hgt * 0.9 * maxf(0.03, ac) * (1.0 + 0.2 * clampf((x - 0.05) / 0.3, 0.0, 1.0)), 0.9 + 0.3 * ac)
		ct.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.23, 0.0, 1.0))
		ct.set_instance_shader_parameter("ton_kay", 0.35 * (1.0 - clampf(x / 0.15, 0.0, 1.0)))
		if kr and x > YANMA - 0.6:
			kr.emitting = false
		if bit >= 1.0 and kr:
			kr.emitting = false
		if l:
			l.light_energy = 4.0 * (1.0 - clampf(x / 0.6, 0.0, 1.0)) + 0.6 * (1.0 - clampf((x - 0.6) / 1.0, 0.0, 1.0)))
	var kk := O.kor(10 if uzak < 15.0 else 4, 0.15, Vector3.UP, 20.0, 2.0, 5.0, true, true)
	O.sahne().add_child(kk)
	kk.global_position = at + Vector3.UP * 0.5
	kk.get_tree().create_timer(0.8).timeout.connect(kk.queue_free)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("iz")
	dc.size = Vector3(2.4, 2.0, 2.4)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.4
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(3.2)
	tw.tween_property(dc, "modulate:a", 0.0, 0.8)
	tw.tween_callback(dc.queue_free)
