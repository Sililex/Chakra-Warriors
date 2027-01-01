extends RefCounted
## Suiton: Bakusui Shōha (Hoshigaki) v2 (Suiton rehberi kart 069): ağızdan taşan su geniş bir yay çizip zemine yük bindirir; dışa kırılan
## dev halka dalga 20 m'ye koşar, arkasında kalıcı su seviyesi yükselir (sığ deniz zemine oturur: tümsekte ince, çukurda dolu); kıyıda
## sıçrama taçları; içindeki hedeflerin dibinden yüzeye kabarcık yükselir; suda hızlanan yapanın ardında uzun yarık açılır; alan bitince
## kıyı geri çekilir (önce kenar çözülür). Normal Bakusui'den yüzme yarığı ve su altı kabarcıklarıyla ayrılır.
## Oynanış eskisiyle birebir (suiton_g21.bakusui_shoha): meşguliyet 1.4, 0.4 sn'de: SavasSuyu.bas(10), 12 taç 10 m çemberde 0.2 + k*0.04 sn,
## 5 sn boyunca 0.5 sn'de bir 20 m içindeki rakiplere yavaşlama 0.6 + hasar 0.3 (itme 0, hafif), oyuncuya 5 sn hız 1.4, sarsıntı 0.8.
## Görsel: plan/blender/suiton/v2/hoshigaki_bakusui_shoha.py → data/fx_hoshigaki_bakusui_shoha.bin

const ID := "hoshigaki_bakusui_shoha"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const SO := preload("res://scripts/combat/fx/suiton_v2/s6170_ortak.gd")
const R := 20.0
const OMUR := 4.6   # eski deniz: 0.6 doğuş, 4.0 ömür, 0.6 sönme


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.4)
	var at = c.global_position
	var h := {"c": c}   # sonra çalışan lambdalar düğümü sözlükten alır
	pj.after(0.4, func():
		var cc = SO.al(h, "c")
		var g0 = pj.gp(at)
		var mouth = pj._mouth_pos(cc) if (cc != null and pj.live(cc)) else at + Vector3.UP * 1.55
		var fd = cc.face_dir() if cc != null else Vector3.FORWARD
		fd.y = 0.0
		fd = fd.normalized() if fd.length() > 0.01 else Vector3.FORWARD
		if not v.is_empty():
			_dokul(v, mouth, g0, fd)
			_halka(v, g0)
			_deniz(v, g0, h)
		SavasSuyu.bas(g0, 10.0)
		for k in 12:
			var a = k * TAU / 12.0
			pj.after(0.2 + k * 0.04, func():
				if not v.is_empty():
					_tac(v, pj.gp(at + Vector3(cos(a), 0, sin(a)) * 10.0), Vector3(cos(a), 0, sin(a))))
		var tik := func(_i, _k):
			var c2 = SO.al(h, "c")
			if c2 == null:
				return
			for e in pj.enemies_near(c2, at, 20.0):
				if not is_instance_valid(e) or e.is_dead():
					continue
				pj.st(e, "slow", 0.6)
				e.take_hit(pj.inf(c2, ID, 0.3, {"knock": 0.0, "kind": "light", "element": "suiton"}))
				if not v.is_empty():
					_kabarcik(v, e.global_position)
		pj.every(5.0, 0.5, tik, Callable())
		if cc is Player:
			Buffs.add("bakusui", 5.0, {"speed": 1.4, "_name": "Patlayan Su Dalgası", "_desc": "suda hızlanırsın"})
		pj.shake(0.8))
	Sfx.play("water", at, 0.5)


## Ağızdan zemine yay çizen kalın akış (eski ömür 1.2, sönme 0.3): ağızdan uca doğru belirir
static func _dokul(v: Dictionary, mouth: Vector3, g0: Vector3, fd: Vector3) -> void:
	var dk := O.mi(v, "dokul", O.su("W"), {"dalga": 0.05, "akis": 4.0, "salinim": 0.06, "sonum": 1.0})
	O.sahne().add_child(dk)
	dk.global_position = Vector3(mouth.x, g0.y, mouth.z)
	dk.look_at(dk.global_position + fd, Vector3.UP)
	dk.scale = Vector3(1.0, maxf(0.3, (mouth.y - g0.y) / 1.45), 1.0)
	O.surec(dk, 1.2, func(x: float):
		var ac := clampf(x / 0.25, 0.0, 1.0)
		dk.set_instance_shader_parameter("sonum", (1.0 - ac) if x < 0.9 else clampf((x - 0.9) / 0.3, 0.0, 1.0)))
	Sfx.play("water", mouth, 0.7, 0.8)


## İlk dev dalga: dışa kırılan halka 0.9 sn'de 1 → 20 m, yükseklik giderek alçalır
static func _halka(v: Dictionary, g0: Vector3) -> void:
	var hl := O.mi(v, "dalga", O.su("W"), {"dalga": 0.1, "akis": 3.0, "salinim": 0.0})
	O.sahne().add_child(hl)
	hl.global_position = g0
	hl.rotation.y = randf() * TAU
	O.surec(hl, 1.3, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.9, 0.0, 1.0), 2.0)
		var r := 1.0 + (R - 1.0) * u
		hl.scale = Vector3(r, 34.0 - 20.0 * u, r)
		hl.set_instance_shader_parameter("sonum", clampf((x - 0.85) / 0.45, 0.0, 1.0)))
	if O.kamera_uzak(g0) < 60.0:
		var d := O.damla(18, 2.0, Vector3.UP, 60.0, 3.0, 6.0, ["C3F4FA", "289BBF"])
		O.sahne().add_child(d)
		d.global_position = g0 + Vector3.UP * 0.5
		d.get_tree().create_timer(1.4).timeout.connect(d.queue_free)


## Sığ deniz: ızgaranın her köşesi zemine göre oturtulur (seviye g0 + 0.6; zemin seviyeden yüksekse 12 cm ince su örtüsü);
## 0.6 sn'de yükselir, OMUR sonunda kıyı (kenar köşeleri) önce çözülür. Yapan içinde hızla giderken ardında yarık açılır.
static func _deniz(v: Dictionary, g0: Vector3, h: Dictionary) -> void:
	var src = (v.get("m", {}) as Dictionary).get("deniz")
	if src == null:
		return
	var arr: Array = (src as ArrayMesh).surface_get_arrays(0)
	var pv: PackedVector3Array = (arr[Mesh.ARRAY_VERTEX] as PackedVector3Array).duplicate()
	var don := randf() * TAU
	var bz := Basis(Vector3.UP, don)
	var seviye: float = g0.y + 0.6
	for i in pv.size():
		var lp: Vector3 = pv[i] * R
		var w: Vector3 = g0 + bz * Vector3(lp.x, 0.0, lp.z)
		var zemin := Game.terrain_height(w.x, w.z)
		pv[i] = Vector3(lp.x, maxf(zemin + 0.12, seviye) - g0.y + pv[i].y * 6.0, lp.z)
	arr[Mesh.ARRAY_VERTEX] = pv
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var dn := MeshInstance3D.new()
	dn.mesh = am
	dn.material_override = O.su("W", 0.62, O.FR.al(ID, "deniz"))
	dn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	dn.set_instance_shader_parameter("dalga", 0.12)
	dn.set_instance_shader_parameter("akis", 0.6)
	dn.set_instance_shader_parameter("evre", randf() * 10.0)
	O.sahne().add_child(dn)
	dn.global_transform = Transform3D(bz, g0)
	var yk := O.mi(v, "yarik", O.su("W"), {"dalga": 0.02, "akis": 5.0, "sonum": 1.0})
	O.sahne().add_child(yk)
	var iz := {"onceki": Vector3.INF, "ac": 0.0, "yk": yk}
	O.surec(dn, OMUR, func(x: float):
		dn.global_position.y = g0.y - 0.7 * (1.0 - clampf(x / 0.6, 0.0, 1.0))
		dn.set_instance_shader_parameter("sonum", clampf((x - (OMUR - 0.6)) / 0.6, 0.0, 1.0) * 0.95)
		var y = SO.al(iz, "yk")
		if y == null:
			return
		var cc = SO.al(h, "c")
		var hiz := 0.0
		var yon := Vector3.ZERO
		if cc != null and x < OMUR - 0.4:
			var p: Vector3 = cc.global_position
			if iz["onceki"] != Vector3.INF:
				yon = p - iz["onceki"]
				yon.y = 0.0
				hiz = yon.length() * 60.0
			iz["onceki"] = p
			var ic: bool = Vector2(p.x - g0.x, p.z - g0.z).length() < R * 0.95
			iz["ac"] = clampf(float(iz["ac"]) + (0.08 if (ic and hiz > 3.0) else -0.05), 0.0, 1.0)
			if yon.length() > 0.001 and hiz > 3.0:
				y.global_position = Vector3(p.x, seviye + 0.03, p.z)
				y.look_at(y.global_position + yon.normalized(), Vector3.UP)
		else:
			iz["ac"] = maxf(0.0, float(iz["ac"]) - 0.05)
		y.scale = Vector3(0.5 + 0.5 * float(iz["ac"]), 1.0, 0.3 + 0.7 * float(iz["ac"]))
		y.set_instance_shader_parameter("sonum", 1.0 - float(iz["ac"]))
		pass)
	yk.get_tree().create_timer(OMUR + 0.1).timeout.connect(yk.queue_free)


## Kıyı tacı: dışa bakan dik sıçrama
static func _tac(v: Dictionary, p: Vector3, dis: Vector3) -> void:
	if O.kamera_uzak(p) > 70.0:
		return
	var tc := O.mi(v, "tac", O.su("W"), {"dalga": 0.04, "salinim": 0.12, "akis": 3.0})
	O.sahne().add_child(tc)
	tc.global_position = p
	tc.look_at(p + dis, Vector3.UP)
	var s := randf_range(0.85, 1.15)
	O.surec(tc, 0.8, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.2, 0.0, 1.0), 2.0)
		tc.scale = Vector3(s, s * (0.15 + 0.85 * u) * (1.0 - 0.4 * clampf((x - 0.35) / 0.45, 0.0, 1.0)), s)
		tc.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.45, 0.0, 1.0)))


## Su altındaki hedefin dibinden yüzeye kabarcık öbeği (yalnız görüntü)
static func _kabarcik(v: Dictionary, p: Vector3) -> void:
	if O.kamera_uzak(p) > 40.0:
		return
	var kb := O.mi(v, "kabarcik", O.su("W"), {"dalga": 0.01, "akis": 1.0})
	O.sahne().add_child(kb)
	var b0 := p + Vector3(randf_range(-0.3, 0.3), 0.05, randf_range(-0.3, 0.3))
	kb.global_position = b0
	O.surec(kb, 0.5, func(x: float):
		kb.global_position = b0 + Vector3.UP * x * 1.4
		kb.scale = Vector3.ONE * (0.6 + 0.8 * x)
		kb.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.2, 0.0, 1.0)))
