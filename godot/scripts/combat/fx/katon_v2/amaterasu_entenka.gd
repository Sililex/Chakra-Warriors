extends RefCounted
## Amaterasu: Entenka v2 (Katon rehberi kart 08, 2026-12-22): omuz ve kalçayı çevreleyen dışa kıvrık kara alev zırhı (gerçek Susanoo'nun üstünde).
## Oynanış eskisiyle birebir (Jutsu.j_amaterasu_entenka + PathJutsu._mangekyo yerine yalnız göz bedeli): Susanoo yoksa olmaz (Susanoo.of);
## 8 sn; oyuncuya "entenka" etkisi, düşmana add_buff; Susanoo'ya en yüksek canın %30'u kalkan; 0.4 sn'de bir (20 kez) 2.2 + Susanoo boyu*0.12
## yarıçapta vuruş (0.12, itme 16, kaldırma 2) ve vurulan 5 sn kara alevle tutuşur (0.08; Amaterasu ortak kaydı, görünüşü Amaterasu v2).
## Görsel: plan/blender/katon/v2/amaterasu_entenka.py → data/fx_amaterasu_entenka.bin. İlk kıvrım sırt çizgisinden yükselir, sonra göğüs / omuz
## kafesi, kalça eteği ve kolluklar açılır; önü seyrek (eller ve bakış açık), dışı dikenli; dönüşte uçlar gövdeyi birkaç kare geriden izler;
## vuruşta yalnız o yöndeki sektörde diken açılır; kalkan düşerken uçlar sökülüp içeri çekilir.

const ID := "amaterasu_entenka"
const BOYA := {
	"zirh": [Vector3(0.004, 0.002, 0.007), Vector3(0.018, 0.009, 0.034), Vector3(0.12, 0.055, 0.21), Vector3(0.32, 0.19, 0.44), {"sik": Vector2(1.2, 5.5), "kontrast": 1.3, "yirt": 0.52, "delik": 0.1, "kontur": 0.05}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const AM := preload("res://scripts/combat/fx/katon_v2/amaterasu.gd")
## kemik → parça, ölçek (Susanoo kemik uzayında, insan boyu birimi)
const PARCA := [["UpperChest", "sirt", Vector3(0.2, 0.2, 0.2)], ["Chest", "omuz", Vector3(0.26, 0.32, 0.22)], ["Hips", "kalca", Vector3(0.24, 0.3, 0.2)],
	["LeftUpperArm", "kol", Vector3(0.075, 0.16, 0.075)], ["RightUpperArm", "kol", Vector3(0.075, 0.16, 0.075)],
	["LeftLowerArm", "kol", Vector3(0.065, 0.14, 0.065)], ["RightLowerArm", "kol", Vector3(0.065, 0.14, 0.065)]]


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	# --- oynanış (Jutsu.j_amaterasu_entenka'dan birebir)
	var sn = Susanoo.of(c, "amaterasu_entenka")
	if sn == null:
		return
	var DUR = 8.0
	Sfx.play("genjutsu", c.global_position, 0.7)
	var zirh := _zirh(v, c, sn)
	if c is Player:
		Buffs.add("entenka", DUR, {"_name": "Amaterasu: Entenka", "_desc": "Susanoo kara alevle kaplı: ek kalkan, yaklaşan tutuşur"})
	elif c.has_method("add_buff"):
		c.add_buff("entenka", DUR, {})
	Combat.set_shield(c, "entenka", float(c.get("max_hp")) * 0.3)
	var inf = Jutsu._inf(c, "amaterasu_entenka", 0.12, {"knock": 16.0, "launch": 2.0, "kind": "heavy", "hitstop": 0.0, "element": "katon"})
	var tick_inf = Jutsu._inf(c, "amaterasu_entenka", 0.08, {"knock": 0.0, "kind": "light", "hitstop": 0.0, "element": "katon"})
	var reach = 2.2 + sn.h() * 0.12
	Jutsu._ticks(int(DUR / 0.4), 0.4, func(_i):
		var c_l0: Node3D = __cw.get_ref()
		if not is_instance_valid(c_l0):
			return
		for h in Combat.hit_sphere(c_l0, c_l0.global_position + Vector3.UP, reach, inf):
			AM.yak(c_l0, h, h.global_position, 5.0, tick_inf)
			_diken(v, c_l0, sn, h), func():
		_sok(zirh))


## Zırh: her parça kendi Susanoo kemiğinde; sırt kıvrımı önce (0-0.3 sn), diğerleri sırayla açılır. Dönen: [[parça, kemik_eki, ölçek], ...]
static func _zirh(v: Dictionary, c: Node3D, sn) -> Array:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var K := AM.kara()
	var out := []
	var n := 0
	for p in PARCA:
		var ba: Node3D = sn.attach(p[0])
		if ba == null and p[0] == "Hips":
			ba = sn.attach("Spine")
		if ba == null:
			continue
		var mi := O.mi(v, p[1], K, {"dalga": 0.015, "salinim": 0.08 if p[1] != "kol" else 0.05, "akis": 1.8})
		ba.add_child(mi)
		var s: Vector3 = p[2]
		mi.scale = Vector3(s.x, 0.02, s.z)
		var gec := 0.0 if p[1] == "sirt" else 0.18 + n * 0.04
		n += 1
		var tw := mi.create_tween()
		tw.tween_interval(gec)
		tw.tween_property(mi, "scale", s, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		out.append([mi, s, p[1] != "kol"])
	# dönüşte uçlar birkaç kare geriden izler (gövde parçaları kemik ekseni çevresinde gecikir); 60+ kare/sn
	var izci := Node3D.new()
	O.sahne().add_child(izci)
	var st := {"yaw": c.global_rotation.y, "gecik": 0.0}
	O.surec(izci, 8.6, func(_x: float):
		var c_l0: Node3D = __cw.get_ref()
		if not is_instance_valid(c_l0):
			return
		var y := c_l0.global_rotation.y
		var d := wrapf(y - float(st["yaw"]), -PI, PI)
		st["yaw"] = y
		st["gecik"] = clampf(float(st["gecik"]) * 0.86 - d * 0.6, -0.5, 0.5)
		for e in out:
			var mi: MeshInstance3D = e[0] if is_instance_valid(e[0]) else null
			if is_instance_valid(mi) and e[2]:
				mi.rotation.y = float(st["gecik"])
				mi.set_instance_shader_parameter("kivir", absf(float(st["gecik"])) * 0.3))
	Sfx.play("wind", c.global_position, 0.4, 0.5)   # düşük hışırtı
	return out


## Temas: yalnız vurulan yöndeki sektörde diken demeti açılır (0.35 sn), yerel kesik sesi
static func _diken(v: Dictionary, c: Node3D, sn, h) -> void:
	if not is_instance_valid(h) or not is_instance_valid(c):
		return
	var yon: Vector3 = h.global_position - c.global_position
	yon.y = 0.0
	if yon.length() < 0.05:
		return
	yon = yon.normalized()
	var H: float = sn.h()
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = c.global_position + Vector3.UP * H * 0.5 + yon * H * 0.16
	var z := yon.cross(Vector3.UP).normalized()
	kok.global_basis = Basis(yon, Vector3.UP, -z)   # +X = dışa
	var d := O.mi(v, "diken", _boya("zirh"), {"dalga": 0.0, "salinim": 0.04, "akis": 2.0})
	kok.add_child(d)
	var b := H * 0.18
	O.surec(kok, 0.35, func(x: float):
		var u := clampf(x / 0.06, 0.0, 1.0)
		d.scale = Vector3(b * (0.2 + 0.8 * u), b, b) * (1.0 - 0.3 * clampf((x - 0.15) / 0.2, 0.0, 1.0))
		d.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.15, 0.0, 1.0)))
	Sfx.play("hit_claw", h.global_position, 0.8, 0.35)


## Kalkan düşer: uçlar sökülüp içeri (kemik eksenine) çekilir, kesik kenarla erir
static func _sok(zirh: Array) -> void:
	for e in zirh:
		var mi: MeshInstance3D = e[0] if is_instance_valid(e[0]) else null
		if not is_instance_valid(mi):
			continue
		var s: Vector3 = e[1]
		O.surec(mi, 0.35, func(x: float):
			var u := x / 0.35
			mi.scale = Vector3(s.x * (1.0 - 0.85 * u), s.y * (1.0 - 0.5 * u), s.z * (1.0 - 0.85 * u))
			mi.set_instance_shader_parameter("kivir", -0.3 * u)
			mi.set_instance_shader_parameter("sonum", u * u))
