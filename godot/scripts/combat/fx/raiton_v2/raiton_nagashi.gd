extends RefCounted
## Raiton: Chidori Nagashi v2 (Raiton rehberi kart 001): kalça hizasından yayılan yıldız biçimli elektrik.
## Oynanış eskisiyle birebir (raiton_g1.raiton_nagashi, PathJutsu yolu): anında isabet küresi kalça (+1 m) yarıçap 4, hasar 16 × çarpan,
## knock 8, heavy, stun 1.5, hitstop 0.06; yarık zemin (GroundFX cracked) yarıçap 2.4, 5 sn; "chidori" sesi 1.3. Meşguliyet yok (eskisi gibi).
## Görsel: plan/blender/raiton/v2/raiton_nagashi.py → data/fx_raiton_nagashi.bin. Beş kalın kol 0.1 sn'de dışa koşar, bel hizasında kırık
## halka 4 m'ye büyür (erişim sınırı), gövde örtüsü 0.8 sn, yerel ışık 0.3 sn; değen rakipte uç kısa çatallara ayrılıp kapanır; yerde yıldız yanığı.

const ID := "raiton_nagashi"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r01_yardim.gd")


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	var m = Jutsu._mult(c) * Jutsu._elem_bonus(c, "raiton")
	var g: Vector3 = pj.gp(c.global_position)
	var y: Vector3 = c.face_dir()
	Sfx.play("chidori", c.global_position, 1.3)
	var hits = Combat.hit_sphere(c, c.global_position + Vector3.UP, 4.0, {"dmg": 16.0 * m, "element": "raiton", "knock": 8.0, "kind": "heavy", "stun": 1.5, "hitstop": 0.06})
	GroundFX.add(g, "cracked", 2.4, 5.0)
	if v.is_empty():
		return
	_yildiz(v, c, g, y)
	for e in hits:
		if is_instance_valid(e) and e is Node3D:
			_uc(v, c, e)


static func _yildiz(v: Dictionary, c: Node3D, g: Vector3, y: Vector3) -> void:
	var uzak := O.kamera_uzak(g)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	# kollar kalça yüksekliğinde üretildi: köken = yapanın ayağı (havadaysa havada boşalır, yere iz yalnız yakınsa)
	kok.global_transform = Transform3D(Basis.looking_at(R.yassi(y), Vector3.UP), c.global_position)
	var kol := R.kanal(v, "sert_kol", "E", {"titre": 0.06, "sik": 16.0, "yuru": 0.0})
	kok.add_child(kol)
	var hl := R.kanal(v, "sert_halka", "E", {"titre": 0.05, "sik": 14.0})
	kok.add_child(hl)
	var l := O.isik(kok, 3.0, 9.0)
	if l:
		l.position = Vector3.UP * 1.2
	O.surec(kok, 0.6, func(x: float):
		kol.set_instance_shader_parameter("yuru", clampf(x / 0.1, 0.0, 2.0))
		kol.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.35, 0.0, 1.0))
		var s := minf(1.0, 0.15 + x / 0.12)
		hl.scale = Vector3(s, 1.0, s)
		hl.set_instance_shader_parameter("sonum", clampf((x - 0.14) / 0.3, 0.0, 1.0))
		if l:
			l.light_energy = 3.0 * (1.0 - clampf(x / 0.3, 0.0, 1.0)))
	# gövde örtüsü 0.8 sn: yapana bağlı
	if uzak < 45.0:
		var ort := R.kanal(v, "sert_ortu", "E", {"titre": 0.04, "sik": 22.0, "yuru": 0.0})
		var h = c.get("height")
		ort.scale = Vector3.ONE * ((float(h) / 1.75) if h != null else 1.0)
		c.add_child(ort)
		O.surec(ort, 0.8, func(x: float):
			ort.rotation.y = floorf(x * 9.0) * 1.9
			ort.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 2.0))
			ort.set_instance_shader_parameter("sonum", clampf((x - 0.55) / 0.25, 0.0, 1.0)))
	if c.global_position.y - g.y < 2.0:
		R.iz(v, "yildiz", g, 9.2 * VFX.yog, 9.2 * VFX.yog, 9.0, y)
		R.kivilcim(g + Vector3.UP * 0.1, 10, Vector3.UP, 80.0)


## Değen rakipte kolun ucu kısa çatallara ayrılıp kapanır (beden yayları 1.5 sn = sersemletme)
static func _uc(v: Dictionary, c: Node3D, e: Node3D) -> void:
	var p: Vector3 = e.global_position + Vector3.UP * 1.0
	var d := R.yassi(p - c.global_position)
	var u := R.kanal(v, "sert_uc", "E", {"titre": 0.03, "sik": 24.0, "yuru": 0.0})
	O.sahne().add_child(u)
	u.global_transform = Transform3D(R.bakis(d), p - d * 0.35)
	O.surec(u, 0.32, func(x: float):
		u.set_instance_shader_parameter("yuru", clampf((x - 0.04) / 0.05, 0.0, 2.0))
		u.set_instance_shader_parameter("sonum", clampf((x - 0.14) / 0.18, 0.0, 1.0)))
	R.sars(v, "sert_ortu", e, 1.5)
