extends RefCounted
## Doton: Retsudo Tenshō v2 (Doton rehberi kart 023, palet T): avuç merkezli basamaklı çöküş.
## Oynanış eskisiyle birebir (DotonFXA.retsudo_tensho): meşguliyet 1.0, çömelme 1.2; 1 m önde, 0.2 sn'de (atan yaşıyorsa) yarık zemin
## (10, süre 8→5), sarsıntı 1.0, 7 m içine hasar 0.6 (itme 3, fırlatma 4, ağır, doton) + vurulana sersemletme 1.4.
## Görsel: plan/blender/doton/v2/doton_retsudo_tensho.py → data/fx_doton_retsudo_tensho.bin.
##   0.00-0.20 avuç temasından SONRA merkezden ışınsal ince damarlar açılır (temastan önce kırık yok)
##   0.20-0.60 dört halka büyük çokgen plaka: iç kenarları aşağı döner, dış kenarlar kısa süre kalkar; iç halkalar daha çok çöker
##             (basamak); aralarındaki koyu derinlik açılır. MERKEZ EN SON oturur (0.65)
##   sonra     toz yarıklardan yukarı süzülür; 2.6-3.2 plakalar yatıp silinir

const ID := "doton_retsudo_tensho"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const D := preload("res://scripts/combat/fx/doton_v2/d1724_ortak.gd")
const EGIM := [0.0, 13.0, 10.0, 7.0]       # halka başına en çok eğim (derece)
const COK := [0.2, 0.12, 0.07, 0.03]       # halka başına çöküş (m): basamak
const SON := 3.25


## eski yarık zemin izi (DotonFXA, destan ölçeksiz, birebir)
static func _crack_zone(pos: Vector3, size: float, dur := 6.0) -> void:
	if size >= 1.5:
		GroundFX.add(pos, "cracked", size * 0.6, clampf(dur, 3.0, 5.0))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.0)
	pj.anim(c, "crouch", 1.2)
	var at = pj.gp(c.global_position + c.face_dir() * 1.0)
	_damar(v, at)
	pj.after(0.2, func():
		_crack_zone(at, 10.0, 8.0)
		_coku(v, at)
		pj.shake(1.0)
		for e in pj.hit(c, at + Vector3.UP * 0.5, 7.0, pj.inf(c, ID, 0.6, {"knock": 3.0, "launch": 4.0, "kind": "heavy", "element": "doton"})):
			pj.st(e, "stun", 1.4))
	Sfx.play("earth", at, 0.7)


## avuç teması: ışınsal damarlar merkezden dışa 0.2 sn'de açılır (zemine yatırılmış)
static func _damar(v: Dictionary, at: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.rotation.y = randf() * TAU
	var m := D.yer_mi(v, "damar", D.yer_mat("T", at, 7.8), 8.5)
	m.set_instance_shader_parameter("sonum", 1.0)
	kok.add_child(m)
	O.surec(kok, SON + 0.2, func(x: float):
		m.set_instance_shader_parameter("sonum", 1.0 - D.ss(0.02, 0.2, x) + D.ss(2.4, 2.9, x)))
	Sfx.play("hit_heavy", at, 0.5, 0.6)


## çöküş: plakalar halka halka döner ve çöker, koyu derinlik açılır, merkez en son oturur; yarıklardan toz süzülür
static func _coku(v: Dictionary, at: Vector3) -> void:
	var uzak := O.kamera_uzak(at)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.rotation.y = randf() * TAU
	var tb := D.yer_mi(v, "taban", D.yer_mat("T", at, 7.8), 8.5)
	kok.add_child(tb)
	var tas := O.tas("T")
	var plak := []
	var ms: Dictionary = v.get("m", {})
	for ad in ms:
		if not String(ad).begins_with("tas_plaka_"):
			continue
		var mesh: Mesh = ms[ad]
		var mc := mesh.get_aabb().get_center()
		mc.y = 0.0
		var r := mc.length()
		var hi := 0 if r < 1.0 else (1 if r < 3.2 else (2 if r < 5.2 else 3))
		var radyal := (kok.global_basis * mc).normalized() if r > 0.1 else Vector3.RIGHT
		var dunya := kok.global_transform * mc
		var pv := Node3D.new()
		O.sahne().add_child(pv)
		pv.global_position = Vector3(dunya.x, Game.jutsu_floor_at(dunya + Vector3.UP).y, dunya.z)
		var bas := D.egim_baz(pv.global_position, 0.9)
		var m := O.mi(v, ad, tas)
		pv.add_child(m)
		m.basis = Basis(Vector3.UP, kok.rotation.y)
		m.position = -(m.basis * mc)
		m.set_instance_shader_parameter("sonum", 1.0)
		var gec := 0.45 if hi == 0 else (hi - 1) * 0.07
		plak.append({"pv": pv, "m": m, "bas": bas, "eks": radyal.cross(Vector3.UP).normalized(), "hi": hi, "gec": gec,
			"eg": deg_to_rad(EGIM[hi]) * randf_range(0.8, 1.2), "y": pv.global_position})
	var toz_n := [0]
	O.surec(kok, SON, func(x: float):
		var ac := D.ss(0.0, 0.3, x)
		tb.scale = Vector3(0.25 + 0.75 * ac, 1.0, 0.25 + 0.75 * ac)
		tb.set_instance_shader_parameter("sonum", 1.0 - D.ss(0.0, 0.05, x) + D.ss(SON - 0.55, SON - 0.05, x))
		var yat := D.ss(SON - 0.65, SON - 0.2, x)
		for e in plak:
			var pv = e["pv"]
			if not is_instance_valid(pv):
				continue
			var g: float = e["gec"]
			var hi: int = e["hi"]
			# dış kenar kısa süre kalkar (tepe), sonra yarıya oturur; iç halkalar daha çok çöker (basamak)
			var tepe := D.geri(g, g + 0.18, x, 1.8)
			var otur := D.ss(g + 0.18, g + 0.6, x)
			var aci: float = e["eg"] * tepe * (1.0 - 0.45 * otur) * (1.0 - yat)
			if hi == 0:
				aci = 0.0
			var cok: float = COK[hi] * D.ss(g, g + 0.25, x) * (1.0 - yat)
			pv.global_basis = Basis(e["eks"], aci) * (e["bas"] as Basis)
			pv.global_position = (e["y"] as Vector3) + Vector3.DOWN * cok
			var m = e["m"]
			m.set_instance_shader_parameter("sonum", maxf(1.0 - D.ss(g - 0.02, g + 0.04, x), D.ss(SON - 0.35, SON, x)))
			m.set_instance_shader_parameter("titre", 0.02 * (1.0 - D.ss(g, g + 0.2, x)) * float(x > g))
		# yarıklardan süzülen toz (halka halka, yavaş, ayak hizasında)
		if toz_n[0] < 3 and x > 0.3 + toz_n[0] * 0.25:
			var hr: float = [1.1, 3.2, 5.2][toz_n[0]]
			toz_n[0] += 1
			for k in 3:
				var a := randf() * TAU
				D.toz(at + Vector3(cos(a), 0.1, sin(a)) * hr, 8, 0.6, Vector3.UP, 20.0, 0.6, 1.6, "T", 1.4, uzak, -0.8)
		if x >= SON - 0.02:
			for e in plak:
				if is_instance_valid(e["pv"]):
					(e["pv"] as Node).queue_free())
	Sfx.play("boom", at, 0.6, 0.6)
	D.toz(at + Vector3.UP * 0.2, 14, 0.5, Vector3.UP, 30.0, 1.0, 2.5, "T", 1.0, uzak, -1.5)
