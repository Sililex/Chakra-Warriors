extends RefCounted
## Kyodai Sensu: Sanban Boshi v2 (Fūton rehberi kart 049, palet D): dev yelpaze üç kez savrulur; her yıldızda rüzgâr genişler ve güçlenir.
## Oynanış eskisiyle birebir (futon_g5.kyodai_sensu): meşguliyet 1.6, savuruşlar 0.25 / 0.67 / 1.09 sn; elde savaş yelpazesi yoksa
## oyundaki Temari yelpazesi k+1 ay açık tutulur (0.42 / 0.42 / 0.8 sn); animasyon slash_c / slash_b / slash_c; s = 1 + 0.6k;
## saç / kıyafet savrulması (Dangle.gust); hit_zone(ileri, 14*s m, ±(25 + 10k)°, 3 + k m), hasar 0.4 + 0.25k
## (savurma 8 + 6k, kaldırma 2 + 2k, ağır); sarsıntı 0.3 + 0.2k.
## Görsel: plan/blender/futon/v2/kyodai_sensu.py → data/fx_kyodai_sensu.bin. 1. yıldız kısa dar yelpaze, 2. geniş iki katlı,
## 3. en geniş + 12 m ileride dönerek yükselen kalın cephe; cephe önce ince çizgileri içine çeker, sonra kuvvetle dağıtır.
## Her yelpaze tehlike konisinin menziline ve açısına ölçeklenir; yerde çevre tozu tehlike alanından silik.

const ID := "kyodai_sensu"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const FANS := ["temari_ogi", "temari_ogi_1", "temari_ogi_2", "temari_ogi_3", "yelpaze", "bashosen", "gunbai"]


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


static func _yelpaze(pj, c: Node3D, id: String, sn: float) -> void:   # elde yelpaze yoksa oyundaki Temari yelpazesi
	if FANS.has(pj._held_or(c, "")):
		return
	var m = c.get("model")
	if m != null and m.has_method("hold_temp"):
		m.hold_temp(id, sn, "Right")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.6)
	var d: Vector3 = pj.fwd(c, t)
	var tut: bool = not FANS.has(pj._held_or(c, ""))
	var h := {"c": c}   # gecikmeli çağrılar düğümü doğrudan tutmaz (silinirse hata yağmuru)
	for k in 3:
		pj.after(0.25 + k * 0.42, func(): _savur(pj, v, h, d, k, tut))
	Sfx.play("wind", c.global_position, 0.9)


static func _savur(pj, v: Dictionary, h: Dictionary, d: Vector3, k: int, tut: bool) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if c == null or not pj.live(c):
		return
	if tut:   # oyundaki Temari yelpazesi: k+1 ay açık
		_yelpaze(pj, c, "temari_ogi_%d" % (k + 1), 0.42 if k < 2 else 0.8)
	pj.anim(c, "slash_c" if k % 2 == 0 else "slash_b", 1.4)
	var s = 1.0 + k * 0.6
	var o = c.global_position + Vector3.UP * 1.3 + d * 0.8
	Dangle.gust(o + d * 7.0 * s, d * 28.0, maxf(14.0 * s * 0.6, 6.0 * s), 0.7)
	if not v.is_empty():
		_yay(v, c.global_position, _yatay(d), k, 14.0 * s, 25.0 + k * 10.0)
		if k == 2:
			_cephe(v, pj.gp(c.global_position + d * 12.0), _yatay(d))
	Combat.hit_zone(c, c.global_position, d, 14.0 * s, 25.0 + k * 10.0, 3.0 + k, pj.inf(c, ID, 0.4 + k * 0.25, {"knock": 8.0 + k * 6.0, "launch": 2.0 + k * 2.0, "kind": "heavy", "element": "fuuton", "dir": d}))
	pj.shake(0.3 + k * 0.2)
	Sfx.play("swing_fan", c.global_position, 1.1 - 0.2 * k, 0.6 + 0.2 * k)
	Sfx.play("whoosh", o, 0.9 - 0.15 * k, 0.5 + 0.2 * k)


## Yelpaze akımı: kökü atanın önünde, 0.22 sn'de kökten uca açılır (menzile ölçekli; model ±25/35/45° → koninin açısına), sonra söner
static func _yay(v: Dictionary, c0: Vector3, d: Vector3, k: int, menzil: float, yari: float) -> void:
	var m := O.mi(v, "yay%d" % k, O.akim("D"), {"bosluk": 0.3 - 0.1 * k, "akis": 7.0 + 2.0 * k, "yuru": 0.0})
	O.sahne().add_child(m)
	m.global_position = c0 + Vector3.UP * (1.1 + 0.15 * k) + d * 0.6
	var model_yari := [25.0, 35.0, 45.0][k] as float
	var en := tan(deg_to_rad(yari)) / tan(deg_to_rad(model_yari))
	var yon := -1.0 if k == 1 else 1.0   # ikinci savuruş ters yönden (kalça yeniden kurulur)
	m.global_basis = Basis.looking_at(d, Vector3.UP) * Basis.from_scale(Vector3(menzil * en * yon, menzil * 0.45, menzil))
	O.surec(m, 0.5 + 0.1 * k, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.22, 0.0, 1.0) * 1.15)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.3 - 0.05 * k) / 0.2, 0.0, 1.0)))
	var uzak := O.kamera_uzak(c0)
	for i in 2 + k:
		var r := menzil * (0.3 + 0.6 * float(i) / float(1 + k))
		var g := c0 + d * r
		g.y = Game.terrain_height(g.x, g.z)
		O.YI.ekle(g, 2.0 + r * 0.15, O.YI.RUZGAR, 0.8, d, 0.5 + 0.25 * k)
		if uzak < 40.0:
			var gc: Color = FutonLib.ground_col(g)
			var z := O.zerre(5 + 3 * k, 1.0 + 0.3 * k, d + Vector3.UP * 0.4, 30.0, 3.0, 6.0 + 2.0 * k, [gc.to_html(false), gc.darkened(0.3).to_html(false)])
			O.sahne().add_child(z)
			z.global_position = g + Vector3.UP * 0.15
			z.get_tree().create_timer(1.1).timeout.connect(z.queue_free)


## Üçüncü yıldızın cephesi: 0-0.3 sn ince çizgiler içe çekilir, cephe dönerek yükselir; 0.3 sn'de dağılır (genişleyip söner)
static func _cephe(v: Dictionary, g: Vector3, d: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = g
	var sa := O.mi(v, "sarmal", O.akim("D"), {"bosluk": 0.1, "akis": 6.0, "yuru": 0.0})
	var ce := O.mi(v, "cek", O.akim("D"), {"bosluk": 0.4, "akis": 9.0})
	kok.add_child(sa)
	kok.add_child(ce)
	O.surec(kok, 0.9, func(x: float):
		var dag := clampf((x - 0.3) / 0.6, 0.0, 1.0)
		var yuk := clampf(x / 0.3, 0.0, 1.0)
		sa.basis = Basis(Vector3.UP, -x * 9.0) * Basis.from_scale(Vector3(3.2 + 5.0 * dag, 2.2 * (0.4 + 0.6 * yuk) + 1.5 * dag, 3.2 + 5.0 * dag))
		sa.set_instance_shader_parameter("yuru", yuk * 2.0)
		sa.set_instance_shader_parameter("sonum", clampf((dag - 0.3) / 0.7, 0.0, 1.0))
		var ic := clampf(x / 0.3, 0.0, 1.0)
		ce.basis = Basis(Vector3.UP, -x * 5.0) * Basis.from_scale(Vector3.ONE * (3.0 * (1.0 - 0.5 * ic) + 6.0 * dag))
		ce.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.15, 0.0, 1.0)))
	O.YI.ekle(g, 6.0, O.YI.RUZGAR, 1.4, d, 1.2)
	var uzak := O.kamera_uzak(g)
	if uzak < 45.0:
		var gc: Color = FutonLib.ground_col(g)
		var z := O.zerre(20 if uzak < 20.0 else 8, 2.5, Vector3.UP, 80.0, 4.0, 9.0, [gc.to_html(false), gc.darkened(0.3).to_html(false)])
		(z.process_material as ParticleProcessMaterial).tangential_accel_min = 14.0
		(z.process_material as ParticleProcessMaterial).tangential_accel_max = 22.0
		O.sahne().add_child(z)
		z.global_position = g + Vector3.UP * 0.3
		z.get_tree().create_timer(1.3).timeout.connect(z.queue_free)
	Sfx.play("wind", g, 0.6, 0.9)
