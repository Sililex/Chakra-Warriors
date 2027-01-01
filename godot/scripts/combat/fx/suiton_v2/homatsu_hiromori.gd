extends RefCounted
## Suiton: Hōmatsu no Jutsu — Hiromori v2 (Suiton rehberi kart 080): ön cephede iri kabarcık mozaiği. Ağızdan kısa bir köpük öbeği çıkar,
## önce alt sıra kurulur, üst sıralar boşluklara oturur. Zarlar yalnız kenarlarıyla görünür (içi boş, her birinde tek yansıma); hafifçe
## salınır. Gelen mermi yutulduğunda yalnız en yakın kabarcık patlar, komşuları esner ve patlayan yer kısa sürede yeniden şişer;
## süre bitince perde baştan sona patlayarak dağılır.
## Oynanış eskisiyle birebir (suiton_g10.homatsu_hiromori): meşguliyet 0.5, perde yapanın önünde 2.2 m, yakalama merkezi 1.4 m yukarıda;
## 5 sn boyunca 0.1 sn'de bir, merkeze 2.8 m'den yakın ve yapana ait olmayan her mermi silinir; "water" sesi.
## Görsel: plan/blender/suiton/v2/homatsu_hiromori.py → data/fx_homatsu_hiromori.bin

const ID := "homatsu_hiromori"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const SIRA := [[0.5, 7, 0.5, 0.0], [0.47, 6, 1.42, 0.1], [0.43, 7, 2.28, 0.2], [0.37, 6, 3.02, 0.28]]   # yarıçap, adet, yükseklik, kuruluş


static func _yum(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.5)
	var d = pj.fwd(c, t)
	var root: Vector3 = c.global_position + d * 2.2
	var mer: Vector3 = root + Vector3.UP * 1.4   # mermi yakalama merkezi (eski kayıtla aynı)
	var h := {"c": c}   # gecikmeli işlerde silinmiş düğüm yakalanmasın
	var perde := {} if v.is_empty() else _perde(pj, v, c, root, d)
	pj.every(5.0, 0.1, func(_i, _k):
		var cc = h["c"]
		if not is_instance_valid(cc):
			return
		for pr in cc.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(pr) and pr.get("shooter") != cc and pr.global_position.distance_to(mer) < 2.8:
				if not perde.is_empty():
					_yut(v, perde, pr.global_position)
				pr.queue_free(), func():
		if not perde.is_empty():
			perde["bitis"] = true)
	Sfx.play("water", c.global_position, 1.5)


## Perde: kabarcık listesi + tek süreç (kuruluş, salınım, esneme, yeniden şişme, dağılış)
static func _perde(pj, v: Dictionary, c: Node3D, root: Vector3, d: Vector3) -> Dictionary:
	var B := O.su("B")
	var g: Vector3 = pj.gp(root)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var yd := Vector3(d.x, 0.0, d.z)
	yd = yd.normalized() if yd.length() > 0.05 else Vector3.FORWARD
	kok.global_transform = Transform3D(Basis.looking_at(yd, Vector3.UP), Vector3(root.x, g.y, root.z))
	var kab := []
	for s in SIRA:
		var r: float = s[0]
		var n: int = s[1]
		for i in n:
			var x := (i - (n - 1) * 0.5) * r * 2.0
			var z := O.mi(v, "zar", B, {"dalga": 0.0, "akis": 0.8, "salinim": 0.0, "kopuk": 1.0, "sonum": 1.0})
			var y := O.mi(v, "yansima", B, {"dalga": 0.0, "akis": 0.0, "sonum": 1.0})
			var b := Node3D.new()
			b.add_child(z)
			b.add_child(y)
			kok.add_child(b)
			var p := Vector3(x + randf_range(-0.04, 0.04), float(s[2]) + randf_range(-0.04, 0.04), randf_range(-0.12, 0.12))
			b.position = p
			b.scale = Vector3.ONE * 0.01
			kab.append({"b": b, "z": z, "y": y, "p": p, "r": r, "t0": float(s[3]) + absf(x) * 0.03, "es": -9.0, "pat": -9.0, "ph": randf() * TAU})
	var drm := {"kab": kab, "bitis": false, "son": -1.0, "x": 0.0, "kok": kok, "v": v}
	# ağızdan çıkan köpük öbeği (0-0.3 sn) perde merkezine akar
	var ob := O.mi(v, "boru", B, {"dalga": 0.0, "akis": 1.0})
	O.sahne().add_child(ob)
	var agiz: Vector3 = c.global_position + Vector3.UP * 1.55 + c.face_dir() * 0.4
	var hedef: Vector3 = kok.global_position + Vector3.UP * 1.0
	O.surec(ob, 0.32, func(x: float):
		ob.global_position = agiz.lerp(hedef, _yum(x / 0.32))
		ob.scale = Vector3.ONE * (0.5 + 2.0 * x)
		ob.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.12, 0.0, 1.0)))
	O.surec(kok, 6.6, func(x: float):
		drm["x"] = x
		if bool(drm["bitis"]) and float(drm["son"]) < 0.0:
			drm["son"] = x
		var son: float = drm["son"]
		for k in kab:
			var b = k["b"]
			var r: float = k["r"]
			# dağılış: ortadan kenara sırayla patlar
			if son >= 0.0 and float(k["pat"]) < son and x > son + absf((k["p"] as Vector3).x) * 0.05 + (k["p"] as Vector3).y * 0.02:
				k["pat"] = x
				k["son_pat"] = true
				_patla(v, kok, k)
			var ac := _yum((x - float(k["t0"])) / 0.22)
			var pu := (x - float(k["pat"])) / 0.9
			var yeni := 1.0 if pu >= 1.0 else _yum((pu - 0.35) / 0.65)   # patlayan yer yeniden şişer
			if k.get("son_pat", false):
				yeni = 0.0
			var es: float = (x - float(k["es"]))
			var esn := 0.0 if es > 0.4 or es < 0.0 else sin(es / 0.4 * PI) * (1.0 - es / 0.4) * 0.18
			var nb := 1.0 + 0.025 * sin(x * 3.1 + float(k["ph"]))
			var olc := r * ac * yeni * nb
			b.visible = olc > 0.005
			b.scale = Vector3(olc * (1.0 + esn), olc * (1.0 - esn * 0.7), olc)
			b.position = (k["p"] as Vector3) + Vector3(0, 0.03 * sin(x * 2.3 + float(k["ph"])), 0)
			var sn := 1.0 - ac
			(k["z"] as MeshInstance3D).set_instance_shader_parameter("sonum", sn)
			(k["y"] as MeshInstance3D).set_instance_shader_parameter("sonum", sn))
	return drm


## Mermi yutuldu: en yakın kabarcık patlar, komşuları esner
static func _yut(v: Dictionary, drm: Dictionary, p: Vector3) -> void:
	var kok = drm["kok"]
	if not is_instance_valid(kok):
		return
	var x: float = drm["x"]
	var lp: Vector3 = kok.to_local(p)
	var en = null
	var ed := 1e9
	for k in drm["kab"]:
		if x - float(k["pat"]) < 0.9:
			continue
		var dd := Vector2(lp.x - (k["p"] as Vector3).x, lp.y - (k["p"] as Vector3).y).length()
		if dd < ed:
			ed = dd
			en = k
	if en == null:
		return
	en["pat"] = x
	_patla(v, kok, en)
	Sfx.play("water", p, 2.2, 0.5)
	for k in drm["kab"]:
		if k != en and ((k["p"] as Vector3) - (en["p"] as Vector3)).length() < float(en["r"]) * 2.6:
			k["es"] = x


static func _patla(v: Dictionary, kok: Node3D, k: Dictionary) -> void:
	var m := O.mi(v, "patla", O.su("B"), {"dalga": 0.0, "akis": 2.0, "kopuk": 1.0})
	kok.add_child(m)
	var p: Vector3 = k["p"]
	var r: float = k["r"]
	m.position = p
	O.surec(m, 0.3, func(x: float):
		m.scale = Vector3.ONE * r * (1.0 + 0.9 * _yum(x / 0.3))
		m.position = p + Vector3.DOWN * 0.8 * x * x
		m.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.22, 0.0, 1.0)))
