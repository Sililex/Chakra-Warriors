extends RefCounted
## Fūton: Sasandan v2 (Fūton rehberi 066, palet S): yelpaze halinde sert kum bilyeleri.
## Oynanış eskisiyle birebir (FutonFXC.futon_sasandan): meşguliyet 0.8, menzil 28; 0.2 + k × 0.035 sn'de 14 bilye ağızdan
## (±14° yelpaze, -4..6° dikey sapma), hız 42, ömür 1.0, vuruş 0.12 (savurma 1.5, hafif); yoldaki saç / kumaş savrulur.
## Görsel: plan/blender/futon/v2/futon_sasandan.py → data/fx_futon_sasandan.bin. Ağız önünde kum birkaç küçük koyu odakta sıkışır;
## ağızdan beş kısa kum akımı yelpaze açılır; her bilye önü sivri-keskin katı kum, arkasında ayrı kökte kısa dağınık granül izi;
## çarpınca taneler küçük koni halinde geri sıçrar, iz son geçerli noktada kesilir. Dekoratif tanelerde fizik yok.

const ID := "futon_sasandan"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const KUM := ["F2DDAE", "E9CF98", "D0AE78", "B88E5E", "93704B", "76543D"]
const KOYU := ["B88E5E", "93704B", "76543D", "5E4330", "4A3426", "3A291E"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 28.0)
	var h := {"c": c, "tt": tt}   # geç çalışan işlevler silinebilen düğümü doğrudan yakalamasın (tutucu + geçerlilik)
	for k in 14:
		pj.after(0.2 + k * 0.035, func():
			var cc = h["c"]
			if not is_instance_valid(cc) or not pj.live(cc):
				return
			var hd = h["tt"] if is_instance_valid(h["tt"]) else null
			var from: Vector3 = pj._mouth_pos(cc) + cc.face_dir() * 0.6
			var box := {"b": _bilye(v)}
			var dir: Vector3 = pj.aim_at(cc, hd, from).rotated(Vector3.UP, deg_to_rad(randf_range(-14.0, 14.0))).rotated(cc.face_dir().cross(Vector3.UP).normalized(), deg_to_rad(randf_range(-4.0, 6.0)))
			var pr = pj.shot(cc, from, dir, 42.0, box["b"], pj.inf(cc, ID, 0.12, {"knock": 1.5, "kind": "light", "element": "fuuton"}), null, false, 1.0, func(p, _h):
				var vel := Vector3.ZERO
				if box.has("pr") and is_instance_valid(box["pr"]):
					vel = box["pr"].vel
				if is_instance_valid(box["b"]):
					_iz_kes(box["b"])
				if not v.is_empty():
					_sicra(v, p, vel))
			box["pr"] = pr
			if k % 4 == 0:
				Sfx.play("whoosh", from, 1.8, 0.25))
	var mo: Vector3 = pj._mouth_pos(c)
	var fd: Vector3 = c.face_dir()
	Dangle.gust(mo + fd * 5.0, fd * 28.0, 6.0, 0.7)   # yoldaki saç/kumaş savrulur (eski hamlenin oyun etkisi)
	if not v.is_empty():
		_odak(v, mo + fd * 0.45, fd)
		_nefes(v, mo, fd)
	Sfx.play("wind", c.global_position, 1.3)


## Hazırlık (0-0.2 sn): ağız önünde üç küçük koyu odak, kum içlerine sıkışarak küçülür
static func _odak(v: Dictionary, at: Vector3, fd: Vector3) -> void:
	var yan := fd.cross(Vector3.UP).normalized()
	for k in 3:
		var m := O.mi(v, "odak", O.kutle(KOYU, 1.0), {"akis": 4.0, "dalga": 0.01, "salinim": 0.0})
		O.sahne().add_child(m)
		m.global_position = at + yan * (k - 1) * 0.16 + Vector3.UP * (0.05 * (k % 2))
		O.surec(m, 0.24, func(x: float):
			var u := x / 0.24
			m.scale = Vector3.ONE * lerpf(0.13, 0.04, u * u)
			m.rotation.y = u * 4.0
			m.set_instance_shader_parameter("sonum", clampf((u - 0.8) / 0.2, 0.0, 1.0)))


## Ağızdan yelpaze açılan beş kısa kum akımı (bilyeler çıkarken, 0.5 sn)
static func _nefes(v: Dictionary, mo: Vector3, fd: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = mo
	kok.look_at(mo + fd, Vector3.UP)
	var m := O.mi(v, "nefes", O.akim("S"), {"yuru": 0.0, "akis": 9.0, "bosluk": 0.5})
	kok.add_child(m)
	kok.visible = false
	O.surec(kok, 0.7, func(x: float):
		if x < 0.18:
			return
		kok.visible = true
		var u := x - 0.18
		m.set_instance_shader_parameter("yuru", clampf(u / 0.12, 0.0, 1.0) * 2.0)
		m.set_instance_shader_parameter("sonum", clampf((u - 0.3) / 0.22, 0.0, 1.0)))


## Bilye: önü sivri katı kum + ayrı kökte dağınık granül izi (merminin arkası +Z)
static func _bilye(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	if v.is_empty():
		return kok
	var b := O.mi(v, "bilye", O.kutle(KUM, 1.05), {"akis": 2.0, "dalga": 0.0, "salinim": 0.0})
	b.rotation.z = randf() * TAU
	kok.add_child(b)
	var iz := Node3D.new()
	iz.name = "iz"
	kok.add_child(iz)
	iz.add_child(O.mi(v, "tas_iz", O.kutle(KUM, 1.0), {"akis": 1.0, "dalga": 0.0, "salinim": 0.0}))
	return kok


static func _iz_kes(kok: Node3D) -> void:
	var iz := kok.get_node_or_null("iz")
	if iz == null:
		return
	var yeni := Node3D.new()
	O.sahne().add_child(yeni)
	yeni.global_transform = iz.global_transform
	for m in iz.get_children():
		m.reparent(yeni)
	O.surec(yeni, 0.15, func(x: float):
		yeni.scale = Vector3(1.0, 1.0, 1.0 - 0.8 * x / 0.15)
		for m in yeni.get_children():
			(m as MeshInstance3D).set_instance_shader_parameter("sonum", x / 0.15))


## Çarpma: taneler yüzeyden küçük koni halinde geri sıçrar (yerde yukarı, havada gelişin tersine), 0.35 sn'de düşüp söner
static func _sicra(v: Dictionary, p: Vector3, vel: Vector3) -> void:
	if O.kamera_uzak(p) > 45.0:
		return
	var g := FutonLib.floor_at(p)
	var n := Vector3.UP
	if p.y - g.y > 0.6 and vel.length() > 0.1:
		n = (-vel.normalized() + Vector3.UP * 0.3).normalized()
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var yan := n.cross(Vector3.RIGHT if absf(n.x) < 0.9 else Vector3.FORWARD).normalized()
	kok.global_basis = Basis(yan, n, yan.cross(n).normalized())   # model ekseni (Blender +Z = Godot +Y) yüzey normaline
	kok.rotate_object_local(Vector3.UP, randf() * TAU)
	var m := O.mi(v, "tas_sicrama", O.kutle(KUM, 1.0), {"akis": 1.0, "dalga": 0.0, "salinim": 0.0})
	kok.add_child(m)
	O.surec(kok, 0.35, func(x: float):
		var u := x / 0.35
		m.scale = Vector3.ONE * (0.4 + 1.4 * (1.0 - pow(1.0 - u, 2.0)))
		m.position = Vector3(0.0, -0.5 * u * u, 0.0)
		m.set_instance_shader_parameter("sonum", clampf((u - 0.55) / 0.45, 0.0, 1.0)))
