extends RefCounted
## Raitōjutsu: Rakurai v2 (Raiton rehberi kart 081, palet J): tepeden inen yıldırım kılıcı.
## Oynanış eskisiyle birebir (raiton_g9.rakurai): hedef 10 m, sıçrama (yukarı 9, ileri 8 / hedefsiz 2), meşguliyet 1.0, katana elde 1.2 sn,
## 0.55 sn dalış (slash_a 1.8, düşüş hızı -40, yatay x0.3), +0.18 sn iniş: kılıç ucu = yer + yüz yönü 0.8 m, 4 m vuruş (1.8, itme 6,
## kaldırma 3, sersem 0.8), sarsıntı 1.0.
## Görsel: plan/blender/raiton/v2/raitojutsu_rakurai.py → data/fx_raitojutsu_rakurai.bin. Önce metal silüet (oyundaki katana), akım bıçağa
## dolanır ve sıçrayışta yüklenir; dalışta bıçağın arkasından dik tel kuyruğu sarkar (dalışın başladığı yüksekliğe kadar);
## inişte uç çevresinden keskin taç + zemin halkası (vuruş yarıçapı), pahlı taşlar, çatlak izi. Taç ve halka yalnız gerçek iniş noktasında.

const ID := "raitojutsu_rakurai"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r81_90_ortak.gd")
const TAS := ["9C9AA0", "66656D", "34333A"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 10.0)
	pj._jump_at(c, tt, 9.0, 8.0 if tt else 2.0)
	pj.busy(c, 1.0)
	var m = c.get("model")
	var k: Node3D = m.hold_temp("katana", 1.2, "Right") if m != null and m.has_method("hold_temp") else null   # oyundaki katana elde
	var akim: MeshInstance3D = null
	if k and not v.is_empty():
		akim = R.kanal(v, "akim", "J", {"titre": 0.012, "sik": 22.0, "guc": 0.3, "yuru": 0.0})
		akim.rotation_degrees = Vector3(90, 0, 0)
		k.add_child(akim)
		# sıçrayış: akım kökten uca yürür ve yüklenir (0.55 sn), dalışta tam güç
		O.surec(akim, 1.1, func(x: float):
			akim.set_instance_shader_parameter("yuru", clampf(x / 0.3, 0.0, 1.0) * 1.05)
			akim.set_instance_shader_parameter("guc", clampf(0.3 + x / 0.55 * 0.7, 0.3, 1.0))
			akim.set_instance_shader_parameter("sonum", clampf((x - 0.85) / 0.25, 0.0, 1.0)))
	Sfx.play("chidori", c.global_position, 1.1)
	Sfx.play("swing_sword", c.global_position, 0.7, 0.5)   # yükselen çelik sesi
	var h := {"c": c, "k": k}   # sonradan çalışan işlevler silinmiş düğümü doğrudan yakalamaz (tutucu sözlük)
	pj.after(0.55, func(): _dalis(pj, v, h))


static func _canli(h: Dictionary, ad: String) -> Node3D:
	return h[ad] if is_instance_valid(h[ad]) else null


## +0.55 sn dalış (eski oynanış satırları), +0.18 sn iniş
static func _dalis(pj, v: Dictionary, h: Dictionary) -> void:
	var c := _canli(h, "c")
	if not pj.live(c):
		return
	pj.anim(c, "slash_a", 1.8)
	c.velocity = Vector3(c.velocity.x * 0.3, -40.0, c.velocity.z * 0.3)
	var tepe: Vector3 = c.global_position + Vector3.UP * 1.6
	if not v.is_empty():
		_kuyruk(v, c, _canli(h, "k"), tepe)
	pj.after(0.18, func(): _inis_vurus(pj, v, h))


static func _inis_vurus(pj, v: Dictionary, h: Dictionary) -> void:
	var c := _canli(h, "c")
	if not pj.live(c):
		return
	var g: Vector3 = pj.gp(c.global_position)
	var sp: Vector3 = pj.gp(g + c.face_dir() * 0.8)
	var yon: Vector3 = c.face_dir()
	if not v.is_empty():
		_inis(v, sp, yon)
	pj.hit(c, sp + Vector3.UP, 4.0, pj.inf(c, ID, 1.8, {"knock": 6.0, "launch": 3.0, "kind": "heavy", "element": "raiton", "stun": 0.8}))
	pj.shake(1.0)


## Dalış: kök kılıçta, tel dalışın başladığı yüksekliğe kadar dik uzanır (dünyada dik kalır, kılıçla iner); inişten sonra söner
static func _kuyruk(v: Dictionary, c: Node3D, k: Node3D, tepe: Vector3) -> void:
	var ky := R.kanal(v, "kuyruk", "J", {"titre": 0.05, "sik": 26.0, "yuru": 2.0})
	O.sahne().add_child(ky)
	var cw: WeakRef = weakref(c)
	var kw: WeakRef = weakref(k) if k else null
	var st := {"kok": tepe}
	O.surec(ky, 0.55, func(x: float):
		var cx = cw.get_ref()
		var kx = kw.get_ref() if kw else null
		if x < 0.2 and cx != null and is_instance_valid(cx):
			# kök = bıçak ortası (katana varsa), yoksa elin önü
			if kx != null and is_instance_valid(kx) and kx.is_inside_tree():
				st["kok"] = kx.global_position + kx.global_basis.y.normalized() * 0.5
			else:
				st["kok"] = cx.global_position + Vector3.UP * 1.0 + cx.face_dir() * 0.6
		var kok: Vector3 = st["kok"]
		var boy := maxf(0.4, tepe.y - kok.y)
		if ky.is_inside_tree():
			ky.global_transform = Transform3D(Basis.IDENTITY.scaled(Vector3(1.0, boy, 1.0)), kok)
		ky.set_instance_shader_parameter("guc", 1.0 - clampf((x - 0.18) / 0.3, 0.0, 0.6))
		ky.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.35, 0.0, 1.0)))


## İniş: uçtan taç (0.05 sn yürür, 0.45 sn'de söner) + zemin halkası (vuruş yarıçapına 0.12 sn'de açılır) + taş + çatlak + kıvılcım
static func _inis(v: Dictionary, sp: Vector3, yon: Vector3) -> void:
	var uzak := O.kamera_uzak(sp)
	var tac := R.kanal(v, "tac", "J", {"titre": 0.06, "sik": 30.0, "yuru": 0.0}, 1.9)
	O.sahne().add_child(tac)
	tac.global_position = sp
	tac.rotation.y = atan2(-yon.x, -yon.z)
	O.surec(tac, 0.5, func(x: float):
		tac.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 1.05)
		tac.scale = Vector3.ONE * (0.8 + 0.5 * clampf(x / 0.1, 0.0, 1.0))
		tac.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.35, 0.0, 1.0)))
	var su := WaterWaves.surface_at(sp + Vector3.UP * 0.3, 1.2)
	var hl := R.kanal(v, "halka", "J", {"titre": 0.03, "sik": 20.0})
	O.sahne().add_child(hl)
	hl.global_position = Vector3(sp.x, (su if not is_nan(su) else sp.y) + 0.04, sp.z)
	hl.rotation.y = randf() * TAU
	O.surec(hl, 0.55, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 2.0)
		hl.scale = Vector3(4.0 * (0.15 + 0.85 * u), 1.0, 4.0 * (0.15 + 0.85 * u))
		hl.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.4, 0.0, 1.0)))
	R.isik(sp + Vector3.UP * 2.0, 8.0, 14.0, 0.3, Color(0.55, 0.85, 1.0))
	if is_nan(su):
		R.iz(v, "iz", sp, 8.0, 10.0, atan2(yon.x, yon.z))
		R.taslar(v, ["tas0", "tas1", "tas2"], sp, 7 if uzak < 20.0 else 3, 7.0, TAS, 1.0)
		R.toz(sp, 14, 1.6, 5.0)
	else:
		WaterWaves.react(Vector3(sp.x, su, sp.z), 3.0, "water")
	R.kivilcim(sp + Vector3.UP * 0.2, 16, Vector3.UP, ["EDFAFF", "6AD4FF"])
	Sfx.play("thunder", sp, 1.3, 0.8)
	Sfx.play("land", sp, 0.7, 1.0)   # ağır iniş
