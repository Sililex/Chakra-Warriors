extends RefCounted
## Amaterasu v2 (Katon rehberi kart 07, 2026-12-22): bakış noktasından yukarı kıvrılan düzensiz siyah alevler. Göz ile hedef arasında uçan şey YOK.
## Oynanış eskisiyle birebir (Jutsu.j_amaterasu + Amaterasu.ignite): hedef 40 m içinde (yoksa 15-40 m önde yer), odak anı (Amaterasu.focus_flash),
## 12 sn kara alev, 0.2 sn'de bir 0.12 hasar (Amaterasu tik sistemi: sıyrılma, ölünce yere düşme, yerdekinin yayılması aynen ortak kayıtta).
## Yalnız görünen alev bu tekniğin kendi modelinden (plan/blender/katon/v2/amaterasu.py → data/fx_amaterasu.bin): hedefin yüzeyine yapışan
## ince kara kökler, kancalı uçlar; merkez kara, kenar mor-gri. Her yanma tikinde bir kök kısaca daralır; söndürmede uçlar tabana çekilir
## (ortak kayıt düğümü dikey ezerek siler). Göz bedeli (kanama) yalnız ilgili durumda: Mangekyō zorlanması Jutsu._execute_impl'de.

const ID := "amaterasu"
const BOYA := {
	"kok": [Vector3(0.003, 0.002, 0.005), Vector3(0.012, 0.007, 0.022), Vector3(0.085, 0.04, 0.15), Vector3(0.26, 0.15, 0.36), {"sik": Vector2(1.6, 3), "kontrast": 1.0, "yirt": 0.4, "kontur": 0.05}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const TICK := 0.2
static var _m := {}


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


## Kara alev malzemesi: ortak bantlı alev + kenar (görüş açısına dik yüz) mor-gri; merkez kara. Parlama yok
static func kara() -> ShaderMaterial:
	if _m.has("m"):
		return _m["m"]
	var sh := Shader.new()
	sh.code = Game.sh(O.ALEV_SH.replace("float ton = vc.b", "float ton = vc.b + pow(1.0 - abs(dot(NORMAL, VIEW)), 2.5) * 0.75"))
	var m := ShaderMaterial.new()
	m.shader = sh
	for k in 6:
		m.set_shader_parameter("c%d" % k, Color(O.AILE["B"][k]))
	m.set_shader_parameter("parlak", 1.0)
	_m["m"] = m
	return m


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	# --- oynanış (Jutsu.j_amaterasu'dan birebir)
	var tg = Jutsu._tg(c, t, 40.0)
	var pos: Vector3 = (tg.global_position if tg else Jutsu._ground(Jutsu._aim_ground(c, t, 15.0, 40.0)))
	Amaterasu.focus_flash(c)
	var inf = Jutsu._inf(c, "amaterasu", 0.12, {"knock": 0.0, "launch": 0.0, "kind": "light", "hitstop": 0.0, "element": "katon"})
	yak(c, tg, pos, 12.0, inf)
	# bir an sessizlik, sonra kuru tıslama
	c.get_tree().create_timer(0.18).timeout.connect(func():
		Sfx.play("fire", pos, 1.7, 0.45))


## Amaterasu.ignite'ın birebir eşi (aynı ortak kayıt, aynı tik / söndürme / yere düşme); yalnız düğüm bu tekniğin kendi kara alevi.
## Kayda giren düğüm ortak sistemce taşınır (hedef ölünce yere), söndürmede dikey ezilerek silinir.
static func yak(owner: Node3D, target, pos: Vector3, dur: float, info: Dictionary) -> Dictionary:
	var spot = {"owner": owner, "target": null, "pos": pos, "until": Amaterasu._now() + dur, "node": null, "last": pos, "info": info}
	var v := O.yukle(ID)
	if Amaterasu._alive(target):
		for s in Amaterasu.spots:
			if s["target"] == target:
				s["until"] = maxf(s["until"], Amaterasu._now() + dur)
				target.apply_status("burn", dur)
				return s
		spot["target"] = target
		spot["last"] = target.global_position
		var boy: float = maxf(1.2, float(target.get("height"))) if target.get("height") != null else 1.6
		var fl := alev(v, boy, true)
		target.add_child(fl)
		fl.position = Vector3(0, 0.05, 0)
		spot["node"] = fl
		target.apply_status("burn", dur)
		target.set_meta("black_flame", true)
	else:
		var fl := alev(v, 1.6, false)
		O.sahne().add_child(fl)
		fl.global_position = pos
		spot["node"] = fl
	_tutus(v, pos, minf(dur, 8.0))
	Amaterasu.spots.append(spot)
	Amaterasu._schedule(spot)
	return spot


## Kara alev düğümü: yerde kökler (kok) + hedefteyse gövdeye sarılan kökler (sar, hedef boyunda). Her 0.2 sn bir kök kısaca daralır.
static func alev(v: Dictionary, boy: float, govde: bool) -> Node3D:
	var kok := Node3D.new()
	var K := _boya("kok")
	var yer := O.mi(v, "kok", K, {"dalga": 0.025, "salinim": 0.1, "akis": 1.6, "kivir": 0.05})
	yer.scale = Vector3.ONE * (0.55 if govde else 1.0) * clampf(boy / 1.6, 0.7, 2.5)
	kok.add_child(yer)
	var parca := [yer]
	if govde:
		var s := O.mi(v, "sar", K, {"dalga": 0.015, "salinim": 0.05, "akis": 2.0})
		var w := clampf(boy / 1.8, 0.8, 2.2)
		s.scale = Vector3(w, boy * 0.95, w)
		kok.add_child(s)
		parca.append(s)
	for p in parca:
		(p as Node3D).set_meta("s0", (p as Node3D).scale)
	# doğuş: kökler yüzeyde sürünür, uçlar 0.3 sn'de kalkar; sonra döngü: her 0.2 sn rastgele bir parça kısaca daralır (yanma tiki)
	kok.scale = Vector3(1.0, 0.05, 1.0)
	var tw := kok.create_tween()
	tw.tween_property(kok, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var dn := Game.safe_loops(kok.create_tween())
	var kok_kutu := [kok]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	dn.tween_method(func(x: float):
		var kok_can = VFX.canli(kok_kutu)
		if not is_instance_valid(kok_can):
			return
		var hedef: Node3D = parca[int(kok_can.get_meta("sec", 0))]
		var s0: Vector3 = hedef.get_meta("s0")
		var d := 1.0 - 0.28 * sin(x * PI)
		hedef.scale = Vector3(s0.x * d, s0.y * (1.0 + 0.06 * sin(x * PI)), s0.z * d), 0.0, 1.0, TICK)
	dn.tween_callback(func():
		if is_instance_valid(kok):
			kok.set_meta("sec", randi() % parca.size()))
	return kok


## Tutuşma anı: odakta ince kancalı kara diller fışkırır, yerde kara-mor kurum kalır (yalnız geçerli yüzeyde)
static func _tutus(v: Dictionary, pos: Vector3, iz_sn: float) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = pos
	kok.rotation.y = randf() * TAU
	var t := O.mi(v, "tutus", _boya("kok"), {"dalga": 0.02, "salinim": 0.15, "akis": 3.0})
	var __tw = O.zb(t)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	kok.add_child(t)
	O.surec(kok, 0.7, func(x: float):
		var t_l0 = __tw.get_ref()
		var u := clampf(x / 0.12, 0.0, 1.0)
		t_l0.scale = Vector3(1.0, 0.1 + 0.9 * (1.0 - pow(1.0 - u, 3.0)), 1.0) * 1.1
		t_l0.set_instance_shader_parameter("kivir", 0.2 * x)
		t_l0.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.4, 0.0, 1.0)))
	var yer := Game.terrain_height(pos.x, pos.z)
	if pos.y - yer < 1.0 and is_nan(WaterWaves.surface_at(pos, 1.0)):
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v["t"] as Dictionary).get("yanik")
		dc.size = Vector3(3.2, 2.0, 3.2)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = Vector3(pos.x, yer + 0.4, pos.z)
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(iz_sn)
		tw.tween_property(dc, "modulate:a", 0.0, 2.0)
		tw.tween_callback(dc.queue_free)
