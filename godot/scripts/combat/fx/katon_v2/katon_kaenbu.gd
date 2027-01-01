extends RefCounted
## Katon: Kaenbu no Jutsu v2 (Katon rehberi kart 51): dönen bedenin arkasında kalan katmanlı sıcak sis.
## Oynanış eskisiyle birebir (katon_g4.kaenbu): meşguliyet 1.0; yer = atanın ayağı; 3 sn boyunca 0.2 sn'de bir 4.5 m içindekiler
## hedefini 0.6 sn kaybeder + hasar 0.15 (geri itme 0, hafif, yanma 1.0); "fire" sesi.
## Görsel: plan/blender/katon/v2/katon_kaenbu.py → data/fx_katon_kaenbu.bin. Bileklerden sarmal kızıl kurdele (dönüş), yere yakın dışa
## yuvarlanan kızıl kıvrımlar (sınır), üstte kesik kenarlı gri kül katları (hacim), içeride gerçek yanma vuruşunda yerel parlama,
## sonunda sis yukarı açılıp seyrelir; halka biçimli kavruk iz (artık). Atanı aydınlatan ışık yok (hedef kaybı bozulmasın).

const ID := "katon_kaenbu"
const BOYA := {
	"kizil": [Vector3(0.15, 0.008, 0.02), Vector3(1, 0.12, 0.025), Vector3(2, 0.62, 0.05), Vector3(3.8, 2.4, 0.5), {"sik": Vector2(0.9, 5), "kontrast": 1.7, "yirt": 0.65, "delik": 0.16, "kontur": 0.12}],
	"sis": [Vector3(0.1, 0.075, 0.075), Vector3(0.24, 0.18, 0.16), Vector3(0.46, 0.35, 0.28), Vector3(0.68, 0.52, 0.38), {"sik": Vector2(1, 5), "kontrast": 1.0, "yirt": 0.7, "delik": 0.34, "kontur": 0.03}],
	"yanma": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.2, 4), "kontrast": 1.5, "yirt": 0.5, "kontur": 0.12}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/katon_v2/yardim_k51.gd")
## eski etkin zamanlama: güç duruşu, 0.3 sn hazırlık, 0.6 sn bırakış; kendi 60 kare/sn klibi (kollar iki yana açık dönüş)
const PANIM := {"base": "power", "bl": "k_katon_kaenbu", "pre": 0.3, "post": 0.6, "kendi": true}
const KIZIL := ["FFB321", "FF7214", "D83812", "C42A10", "8E1E0E", "5A1410"]
const KUL := ["CCA079", "A98B74", "796458", "5E4E48", "382F34", "2A2428"]
const R := 4.5


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var at = pj.gp(c.global_position)
	if not v.is_empty():
		_gorsel(c, v, at)
	# --- oynanış (katon_g4.kaenbu'dan birebir)
	pj.every(3.0, 0.1, func(_i, _k):
		var c_l0: Node3D = __cw.get_ref()
		if _i % 2 == 1:
			return
		for e in pj.enemies_near(c_l0, at, 4.5):
			if pj.live(e):
				if e.has_method("lose_target"):
					e.lose_target(0.6)
				pj.hit(c_l0, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c_l0, ID, 0.15, {"knock": 0.0, "kind": "light", "element": "katon", "burn": 1.0}))
				if not v.is_empty():
					_yanma(v, e.global_position), Callable())
	Sfx.play("fire", at, 0.9)


static func _gorsel(c: Node3D, v: Dictionary, at: Vector3) -> void:
	var uzak := O.kamera_uzak(at)
	var orta := uzak > 18.0
	var cok := uzak > 45.0
	Sfx.play("wind", at, 0.7, 0.6)   # dönen nefes
	# 1) kurdele: bileklerden çıkan sarmal şerit, beden dönerken arkada savrulur (0-1.1 sn)
	if not cok:
		var kk := Node3D.new()
		O.sahne().add_child(kk)
		kk.global_position = c.global_position
		var kd := O.mi(v, "kurdele", _boya("kizil"), {"dalga": 0.05, "salinim": 0.08, "akis": 3.5})
		kk.add_child(kd)
		var wc: WeakRef = weakref(c)
		O.surec(kk, 1.1, func(x: float):
			var cc = wc.get_ref()
			if cc != null and is_instance_valid(cc):
				kk.global_position = (cc as Node3D).global_position
			kk.rotation.y = -x * 11.0
			var g := 1.0 - pow(1.0 - clampf(x / 0.35, 0.0, 1.0), 2.0)
			kk.scale = Vector3(0.45 + 0.75 * g, 1.0, 0.45 + 0.75 * g)
			kd.set_instance_shader_parameter("isi", 1.0 - 0.5 * clampf(x / 1.1, 0.0, 1.0))
			kd.set_instance_shader_parameter("sonum", clampf((x - 0.7) / 0.4, 0.0, 1.0)))
	# 2) sis: 0.3 sn'de dönüşün ardında belirir, alanda asılı kalır, 3.0 sn'de yukarı açılıp seyrelir
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	var alt := O.mi(v, "sis_alt", _boya("kizil"), {"dalga": 0.05, "salinim": 0.05, "akis": 1.6, "isi": 0.85})
	kok.add_child(alt)
	var ust: Array = []
	for i in (1 if orta else 2):
		var u := O.mi(v, "sis_ust%d" % i, _boya("sis"), {"dalga": 0.06, "salinim": 0.06, "akis": 0.9, "sonum": 0.12})
		kok.add_child(u)
		ust.append(u)
	if not orta:
		var kl := Y.kor_renk(O.kor(26, R * 0.8, Vector3.UP, 25.0, 0.4, 1.4, false, false), ["CCA079", "796458", "382F34"])
		(kl.process_material as ParticleProcessMaterial).gravity = Vector3(0, 0.6, 0)
		kl.lifetime = 1.4
		O.sahne().add_child(kl)
		kl.global_position = at + Vector3(0, 0.6, 0)
		Y.birak(kl, 3.3)
	Y.dongu_ses(kok, "fire", 3.4, 0.35, 0.6)   # boğuk çıtırdama
	kok.scale = Vector3.ONE * 0.01
	var olc := R / 0.95
	O.surec(kok, 4.0, func(x: float):
		var s := x - 0.3
		if s < 0.0:
			kok.scale = Vector3.ONE * 0.01
			return
		var g := 1.0 - pow(1.0 - clampf(s / 0.45, 0.0, 1.0), 3.0)
		var son := clampf((x - 3.0) / 0.8, 0.0, 1.0)
		kok.scale = Vector3(olc * (0.35 + 0.65 * g) * (1.0 + 0.15 * son), 2.0 * (0.5 + 0.5 * g), olc * (0.35 + 0.65 * g) * (1.0 + 0.15 * son))
		alt.rotation.y = x * 0.9
		alt.set_instance_shader_parameter("sonum", son * 1.1)
		alt.set_instance_shader_parameter("isi", 0.85 - 0.4 * son)
		for i in ust.size():
			var u: MeshInstance3D = ust[i]
			u.rotation.y = -x * (0.5 + 0.3 * i)
			u.position.y = son * (1.4 + 0.5 * i) / 2.0
			u.set_instance_shader_parameter("sonum", 0.12 + 0.88 * son * son))
	# 3) artık: halka biçimli kavruk iz
	var wk: WeakRef = weakref(kok)
	kok.get_tree().create_timer(0.5).timeout.connect(func():
		if wk.get_ref() != null:
			Y.iz(v, "iz", at, R * 2.3, 7.0))


## İçerideki gerçek yanma vuruşu: hedefin üstünde kısa yerel parlama (ışık ve ses yok)
static func _yanma(v: Dictionary, p: Vector3) -> void:
	if O.kamera_uzak(p) > 45.0:
		return
	var m := O.mi(v, "yanma", _boya("yanma"), {"ton_kay": 0.5, "salinim": 0.05})
	O.sahne().add_child(m)
	m.global_position = p + Vector3(randf_range(-0.25, 0.25), randf_range(0.5, 1.3), randf_range(-0.25, 0.25))
	m.rotation.y = randf() * TAU
	O.surec(m, 0.3, func(x: float):
		var u := x / 0.3
		m.scale = Vector3.ONE * (0.6 + 0.6 * u)
		m.set_instance_shader_parameter("ton_kay", 0.5 * (1.0 - u))
		m.set_instance_shader_parameter("sonum", clampf((u - 0.3) / 0.7, 0.0, 1.0)))
