extends RefCounted
## Fūton: Mugen Sajin Daitoppa v2 (Fūton rehberi kart 024, palet S). Oynanış eskisiyle birebir (FutonFXD.futon_mugen_sajin_daitoppa):
## meşguliyet yok; anında 12 m öndeki 13 m'lik alanda önde kalan (yön çarpımı > 0.4) düşmanlara hasar 1.0, savurma 26, kaldırma 5,
## hedef kaybı 2.0; üç saç / kumaş savruluşu (biri 0.27 sn sonra).
## Görsel: plan/blender/futon/v2/futon_mugen_sajin_daitoppa.py → data/fx_futon_mugen_sajin_daitoppa.bin. Zeminden kullanıcıya çekilen
## ince kum damarları → iki yarıdan kum cephesi 24 m ilerler (altta koyu iri yumrular, üstte açık tepeler, arkasında hava çizgileri);
## yarılar yana savrulup ayrılır, merkez koridoru açılır, cephe çöküp söner. Yerinde duran fırtına değil: hep ilerler.

const ID := "futon_mugen_sajin_daitoppa"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/yardim_f21.gd")
const KUM := ["E9CF98", "E9CF98", "B88E5E", "B88E5E", "76543D", "76543D"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var d: Vector3 = pj.fwd(c, t)
	var mo: Vector3 = Jutsu._mouth(c)
	var v := O.yukle(ID)
	if not v.is_empty():
		_dalga(v, c, mo, d)
	# eski rüzgâr hamlelerinin saç/kumaş savurması (akış + koni)
	var hand_o: Vector3 = c.global_position + Vector3.UP * 1.2 + d
	Dangle.gust(hand_o + d * 9.0, d * 28.0, 10.8, 0.7)
	pj.after(0.27, func(): Dangle.gust(hand_o + d * 9.0, d * 28.0, 10.8, 0.7))
	Dangle.gust(mo + d * 12.0, d * 28.0, 14.4, 0.7)
	for e in pj.enemies_near(c, c.global_position + d * 12.0, 13.0):
		var w: Vector3 = e.global_position - c.global_position
		w.y = 0
		if w.normalized().dot(d) > 0.4:
			pj.hit(c, e.global_position + Vector3.UP, 1.0, pj.inf(c, ID, 1.0, {"knock": 26.0, "launch": 5.0, "kind": "heavy", "element": "fuuton"}))
			if e.has_method("lose_target"):
				e.lose_target(2.0)
	Sfx.play("wind", c.global_position, 0.5)


static func _dalga(v: Dictionary, c: Node3D, mo: Vector3, d: Vector3) -> void:
	var yd := Vector3(d.x, 0.0, d.z).normalized()
	var g0 := FutonLib.floor_at(c.global_position)
	var bas := Y.taban(yd)
	var uzak := O.kamera_uzak(g0)
	# 1) zeminden kullanıcıya akan kum damarları (0-0.27 sn)
	var dm := Node3D.new()
	O.sahne().add_child(dm)
	dm.global_transform = Transform3D(bas, g0 + Vector3.UP * 0.03)
	var dmm := Y.serit(v, "damar", "S", {"akis": 9.0, "bosluk": 0.4})
	dm.add_child(dmm)
	Y.oynat(dm, [dmm], 0.2, 0.1, 0.3)
	# 2) cephe: iki ayna yarı + hava çizgileri + yan savrulma
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_transform = Transform3D(bas, g0)
	var mat := O.toz_kutle(["76543D", "B88E5E", "E9CF98"], 0.92)
	var yarilar: Array = []
	for s in [-1.0, 1.0]:
		var yr := Node3D.new()
		kok.add_child(yr)
		var cm := O.mi(v, "kum_cephe", mat, {"dalga": 0.06, "salinim": 0.04, "akis": 3.0, "isi": 1.0})
		yr.add_child(cm)
		var hv: MeshInstance3D = null
		if uzak < 45.0:
			hv = Y.serit(v, "hava", "H", {"akis": 12.0, "bosluk": 0.45, "yuru": 0.0})
			yr.add_child(hv)
		var yn := Y.serit(v, "yan", "S", {"akis": 8.0, "bosluk": 0.25, "yuru": 0.0})
		yr.add_child(yn)
		yr.scale = Vector3(s, 1.0, 1.0)
		yarilar.append([yr, cm, hv, yn, s])
	var son := [0.0, 0.0]
	O.surec(kok, 1.35, func(x: float):
		var ilk := clampf(x / 0.9, 0.0, 1.0)
		var u := 1.0 - pow(1.0 - ilk, 2.2)
		var dist := 1.5 + 22.5 * u                         # 24 m'ye kadar ilerler
		var p := g0 + yd * dist
		var gy := FutonLib.floor_at(p).y
		kok.global_position = Vector3(p.x, lerpf(kok.global_position.y, gy, 0.35), p.z)
		var gen := 0.7 + 2.3 * u                           # cephe genişler (yön çarpımı 0.4 konisi)
		var boy := 0.55 + 0.6 * clampf(x / 0.25, 0.0, 1.0) - 0.45 * clampf((x - 0.85) / 0.5, 0.0, 1.0)
		var ac := clampf((x - 0.4) / 0.35, 0.0, 1.0)       # merkez koridoru hızlı açılır
		var sn := clampf((x - 0.75) / 0.6, 0.0, 1.0)
		for e in yarilar:
			var yr: Node3D = e[0]
			var s: float = e[4]
			yr.scale = Vector3(s * gen, boy, 1.0)
			yr.position = Vector3(s * (ac * ac) * 2.5 * gen * 0.5, 0.0, 0.0)
			yr.rotation.y = -s * 0.35 * ac
			(e[1] as MeshInstance3D).set_instance_shader_parameter("sonum", sn)
			if e[2]:
				(e[2] as MeshInstance3D).set_instance_shader_parameter("yuru", 2.0 * clampf((x - 0.05) / 0.25, 0.0, 1.0))
				(e[2] as MeshInstance3D).set_instance_shader_parameter("sonum", sn)
			(e[3] as MeshInstance3D).set_instance_shader_parameter("yuru", 2.0 * clampf((x - 0.35) / 0.3, 0.0, 1.0))
			(e[3] as MeshInstance3D).set_instance_shader_parameter("sonum", clampf((x - 0.8) / 0.45, 0.0, 1.0))
		# alçak iri koyu tane + yerde süpürülmüş iz (10 karede bir)
		son[0] += 1.0
		if int(son[0]) % 6 == 0 and x < 1.0:
			O.YI.ekle(Vector3(p.x, gy, p.z), 2.0 + gen * 1.5, O.YI.RUZGAR, 1.2, yd, 1.2)
			if uzak < 45.0:
				var z := O.zerre(6 if uzak < 25.0 else 3, 0.6 * gen, yd + Vector3.UP * 0.35, 30.0, 6.0, 12.0, ["8A6A4A", "5E4632"])
				O.sahne().add_child(z)
				z.global_position = Vector3(p.x, gy + 0.3, p.z) + yd.cross(Vector3.UP) * randf_range(-2.0, 2.0) * gen
				z.emitting = true
				z.get_tree().create_timer(1.5).timeout.connect(z.queue_free))
	Sfx.play("wind", g0 + yd * 6.0, 0.35, 0.7)   # kalın bas
	Sfx.play("earth", g0 + yd * 4.0, 1.4, 0.35)  # kum sürtünmesi
