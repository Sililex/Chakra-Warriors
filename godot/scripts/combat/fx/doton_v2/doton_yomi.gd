extends RefCounted
## Doton: Yomi Numa v2 (Doton rehberi kart 003): geniş, ağır kabarcıklı bataklık.
## Oynanış eskisiyle birebir (DotonFXD.yomi): 8 m önde yer (nişan), 6 m yarıçap; 20 vuruş x 0.3 sn: 6 m içindeki her düşmana yavaşlama 0.6.
## Gerçek çekiş yok: hedef kaydırılmaz. Görsel: plan/blender/doton/v2/doton_yomi.py -> data/fx_doton_yomi.bin.
## Hazırlık: alan kenarında kuru toprak koyulaşır. Etkin: zemine oturan (köşe köşe arazi yüksekliğine uydurulmuş) sarmal çamur 0.7 sn'de
## açılır, dilleri merkeze doğru yavaş kıvrılır, ağır kabarcıklar kabarıp delinir; içindeki düşmanın topuğundan kalın zar uzar, kopar,
## yüzeye geri gömülür. Kenardan kopan çimli levhalar merkeze kayıp batar (çim yüzü eğilir, altından koyu balçık görünür).
## Bitiş: sınır kenardan içe kurur (çözülme sırası); kalıntı yeni tetik gibi görünmez.

const ID := "doton_yomi"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const DL := preload("res://scripts/combat/fx/lib/doton_lib.gd")   # yalnız zemin rengi sorgusu (pal)
const ISLAK := ["8C6747", "5E4130", "2E221E"]   # ıslak ağır çamur (M paletinin ıslak hali)
const KURU := ["7A5A45", "5A4033", "3A2A22"]    # koyulaşan kuru sınır
const RAD := 6.0
const OMUR := 0.7 + 4.6 + 0.65


## Mühür sırasında: hedef alanın kenarında kuru toprak koyulaşır (atış yerine taşınır)
static func form(pj, c: Node3D, rt: float) -> void:
	O.yukle(ID)
	pj.after(maxf(0.0, rt - 0.45), func():
		if not pj.live(c):
			return
		var v := O.yukle(ID)
		if v.is_empty():
			return
		var p := Game.jutsu_floor_at(c.global_position + c.face_dir() * 8.0)
		var k := O.mi(v, "kenar", O.camur(KURU, 0.0), {"dalga": 0.0, "akis": 0.0, "sonum": 1.0}, false)
		O.sahne().add_child(k)
		k.global_position = p + Vector3.UP * 0.03
		c.set_meta("yomi_kenar", k)
		O.surec(k, 0.45 + OMUR, func(x: float):
			var gir := 1.0 - clampf(x / 0.45, 0.0, 1.0)
			var cik := clampf((x - 0.45 - OMUR + 0.8) / 0.8, 0.0, 1.0)
			k.set_instance_shader_parameter("sonum", maxf(gir, cik))))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var pos = Jutsu._aim_ground(c, t, 8.0)
	pos.y = Game.jutsu_floor_at(pos).y + 0.05
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = pos
	if c.has_meta("yomi_kenar"):
		var k = c.get_meta("yomi_kenar")
		c.remove_meta("yomi_kenar")
		if is_instance_valid(k):
			k.global_position = pos + Vector3.UP * 0.02
	var izgara := _izgara(pos)
	if not v.is_empty():
		_gorsel(v, kok, pos, izgara)
	Sfx.play("earth", pos, 0.7)
	Sfx.play("water", pos, 0.5, 0.5)
	# oynanış: 20 x 0.3 sn (eski kabarcık / yavaşlatma döngüsü birebir)
	var gt := kok.create_tween()
	for i in 20:
		gt.tween_callback(func():
			if i % 2 == 0 and not v.is_empty():
				var a := randf() * TAU
				_kabarcik(v, kok, pos, izgara, Vector3(cos(a), 0, sin(a)) * randf_range(0.3, 3.5))
			for f in Jutsu.get_tree().get_nodes_in_group("fighters"):
				if Combat.hostile(c, f) and f.global_position.distance_to(pos) < 6.0 and f.has_method("apply_status"):
					f.apply_status("slow", 0.6)
					if i % 2 == 1 and not v.is_empty():
						_zar(v, f))
		gt.tween_interval(0.3)
	gt.tween_callback(kok.queue_free)


## Arazi yüksekliği ızgarası (9 x 9, 1.5 m aralık; merkeze göre fark)
static func _izgara(pos: Vector3) -> Array:
	var g := []
	for iz in 9:
		var satir := []
		for ix in 9:
			var q := Vector3(pos.x + (ix - 4) * 1.5, pos.y, pos.z + (iz - 4) * 1.5)
			satir.append(Game.jutsu_floor_at(q).y - (pos.y - 0.05))
		g.append(satir)
	return g


static func _yuk(g: Array, x: float, z: float) -> float:
	var fx := clampf(x / 1.5 + 4.0, 0.0, 7.999)
	var fz := clampf(z / 1.5 + 4.0, 0.0, 7.999)
	var ix := int(fx)
	var iz := int(fz)
	var u := fx - ix
	var w := fz - iz
	var a: float = lerpf(g[iz][ix], g[iz][ix + 1], u)
	var b: float = lerpf(g[iz + 1][ix], g[iz + 1][ix + 1], u)
	return lerpf(a, b, w)


## Diski arazinin şekline uydur (köşe köşe; eğimde kenar havada kalmaz, gömülmez)
static func _uydur(m: ArrayMesh, g: Array) -> ArrayMesh:
	var arr := m.surface_get_arrays(0)
	var pv: PackedVector3Array = (arr[Mesh.ARRAY_VERTEX] as PackedVector3Array).duplicate()
	for k in pv.size():
		var p := pv[k]
		pv[k] = Vector3(p.x, p.y + _yuk(g, p.x, p.z), p.z)
	arr[Mesh.ARRAY_VERTEX] = pv
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return am


## En uygun eğim düzlemi (diller bu düzlemde döner)
static func _duzlem(g: Array) -> Basis:
	var sx := (float(g[4][8]) - float(g[4][0])) / 12.0
	var sz := (float(g[8][4]) - float(g[0][4])) / 12.0
	var n := Vector3(-sx, 1.0, -sz).normalized()
	var x := Vector3(1, sx, 0).normalized()
	return Basis(x, n, x.cross(n).normalized())


static func _gorsel(v: Dictionary, kok: Node3D, pos: Vector3, g: Array) -> void:
	var uzak := O.kamera_uzak(pos)
	var C := O.camur(ISLAK, 1.0)
	var disk := O.mi(v, "camur_disk", C, {"akis": 0.35, "dalga": 0.035}, false)
	disk.mesh = _uydur(disk.mesh, g)
	disk.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	kok.add_child(disk)
	disk.scale = Vector3(0.01, 1, 0.01)
	# merkeze kıvrılan diller (eğim düzleminde döner)
	var don := Node3D.new()
	kok.add_child(don)
	don.basis = _duzlem(g)
	don.position.y = float(g[4][4])
	var diller: Array = []
	var nd := 5 if uzak < 40.0 else 3
	for i in nd:
		var dl := O.mi(v, "kol%d" % (i % 3), C, {"akis": 0.6, "dalga": 0.05}, false)
		var pv := Node3D.new()
		pv.rotation.y = TAU * i / nd + randf_range(-0.3, 0.3)
		pv.set_meta("a0", pv.rotation.y)
		pv.add_child(dl)
		don.add_child(pv)
		diller.append(dl)
	# kenar levhaları: çim üst yüz + koyu toprak gövde; merkeze kayıp batar
	var pl: Dictionary = DL.pal(pos)
	var ust: Color = pl["top"]
	var cim := O.tas([ust.lightened(0.04), ust.darkened(0.12), ust.darkened(0.55)])
	var toprak := O.tas("T")
	var levhalar: Array = []
	for i in 9:
		var a := TAU * (i + randf_range(-0.3, 0.3)) / 9.0
		var dv := Vector3(cos(a), 0.0, sin(a))
		var r0 := randf_range(4.6, 5.6)
		var p0 := Game.jutsu_floor_at(pos + dv * r0)
		var lv := Node3D.new()
		O.sahne().add_child(lv)
		lv.global_position = p0 - Vector3.UP * 0.12
		lv.rotation.y = atan2(-dv.x, -dv.z)
		var e := i % 2
		lv.add_child(O.mi(v, "tas_levha_ust%d" % e, cim))
		lv.add_child(O.mi(v, "tas_levha_alt%d" % e, toprak))
		lv.rotation.x = -randf_range(0.15, 0.35)
		levhalar.append([lv, p0, dv, randf_range(0.6, 2.2), randf_range(1.2, 2.2), lv.rotation.x])
	# kenar dudağı topakları (yarı gömülü)
	var topaklar: Array = []
	if uzak < 45.0:
		var M := O.camur("M", 0.3)
		for i in 14:
			var a := TAU * (i + randf_range(-0.3, 0.3)) / 14.0
			var tp := O.mi(v, "topak%d" % (i % 3), M, {"akis": 0.2, "dalga": 0.02})
			O.sahne().add_child(tp)
			var gp := Game.jutsu_floor_at(pos + Vector3(cos(a), 0, sin(a)) * randf_range(5.7, 6.1))
			tp.global_position = gp - Vector3.UP * 0.35
			tp.rotation.y = randf() * TAU
			topaklar.append([tp, gp, 0.3 + randf() * 0.3])
		var tz := O.toz(14 if uzak < 20.0 else 6, 4.5, Vector3.UP, 50.0, 1.0, 2.2, ["8C6A4A", "4E3A2C"], true, 0.9)
		O.sahne().add_child(tz)
		tz.global_position = pos + Vector3.UP * 0.2
		tz.get_tree().create_timer(1.2).timeout.connect(tz.queue_free)
	O.surec(_sur(kok), OMUR, func(x: float):
		var g0 := clampf(x / 0.7, 0.0, 1.0)
		g0 = 1.0 - pow(1.0 - g0, 3.0)
		var son := clampf((x - 5.3) / 0.65, 0.0, 1.0)
		disk.scale = Vector3(maxf(0.01, g0), 1, maxf(0.01, g0))
		disk.set_instance_shader_parameter("sonum", son)
		for k in diller.size():
			var dl: MeshInstance3D = diller[k]
			var pv: Node3D = dl.get_parent()
			pv.rotation.y = float(pv.get_meta("a0")) - x * 0.3   # yavaş kıvrılma (dil ucu önde, merkeze doğru)
			dl.scale = Vector3(g0, 1.0, g0) * (1.0 - 0.15 * sin(x * 0.8 + k))
			dl.set_instance_shader_parameter("sonum", maxf(son * 1.2, 0.0))
		for e in levhalar:
			var lv: Node3D = e[0] if is_instance_valid(e[0]) else null
			if not is_instance_valid(lv):
				continue
			var dl: float = e[3]
			var u := clampf((x - dl) / (5.8 - dl), 0.0, 1.0)
			u = u * u
			var p0: Vector3 = e[1]
			var dv: Vector3 = e[2]
			lv.global_position = p0 - Vector3.UP * 0.12 - dv * float(e[4]) * u - Vector3.UP * 0.75 * u
			lv.rotation.x = lerpf(float(e[5]), -0.9, u)
		for e in topaklar:
			var tp: MeshInstance3D = e[0] if is_instance_valid(e[0]) else null
			if not is_instance_valid(tp):
				continue
			var gp: Vector3 = e[1]
			var u := clampf((x - float(e[2])) / 0.4, 0.0, 1.0)
			var c1 := 1.70158
			var bk := 1.0 + (c1 + 1.0) * pow(u - 1.0, 3.0) + c1 * pow(u - 1.0, 2.0)
			var inis := clampf((x - 5.4) / 0.5, 0.0, 1.0)
			tp.global_position = gp - Vector3.UP * (0.35 - 0.25 * bk + 0.4 * inis)
			tp.set_instance_shader_parameter("sonum", inis))
	kok.tree_exiting.connect(func():
		for e in levhalar:
			if is_instance_valid(e[0]):
				e[0].queue_free()
		for e in topaklar:
			if is_instance_valid(e[0]):
				e[0].queue_free())


## Süreç düğümü (kökün çocuğu; kök silinince süreç de durur)
static func _sur(kok: Node3D) -> Node:
	var n := Node.new()
	kok.add_child(n)
	return n


## Ağır kabarcık: 0.7 sn yavaş kabarır, delinir; halka 0.35 sn'de çöküp yüzeye gömülür
static func _kabarcik(v: Dictionary, kok: Node3D, pos: Vector3, g: Array, off: Vector3) -> void:
	if O.kamera_uzak(pos) > 55.0:
		return
	var C := O.camur(ISLAK, 1.0)
	var b := O.mi(v, "kabarcik", C, {"akis": 0.8, "dalga": 0.03}, false)
	var p := Node3D.new()
	kok.add_child(p)
	p.position = off + Vector3.UP * (_yuk(g, off.x, off.z) + 0.1)
	p.rotation.y = randf() * TAU
	var s := randf_range(0.7, 1.2)
	p.add_child(b)
	var pt := O.mi(v, "patlak", C, {"akis": 0.5, "dalga": 0.02}, false)
	p.add_child(pt)
	pt.visible = false
	O.surec(p, 1.05, func(x: float):
		if x < 0.7:
			var u := x / 0.7
			b.scale = Vector3(s * (0.6 + 0.5 * u), s * maxf(0.05, sin(u * PI * 0.5)) * 0.9, s * (0.6 + 0.5 * u))
		else:
			if b.visible:
				b.visible = false
				pt.visible = true
				Sfx.play("water", kok.global_position + off, randf_range(0.45, 0.6), 0.35)
			var w := (x - 0.7) / 0.35
			pt.scale = Vector3(s * (1.0 + 0.2 * w), s * (1.0 - 0.8 * w), s * (1.0 + 0.2 * w))
			pt.set_instance_shader_parameter("sonum", w))


## Topuk zarı: düşmanın arkasında uzar (hareket yönünün tersine), kopar, yüzeye gömülür. Hedefi kaydırmaz.
static func _zar(v: Dictionary, f: Node3D) -> void:
	if O.kamera_uzak(f.global_position) > 40.0:
		return
	var vel = f.get("velocity")
	var geri := Vector3.ZERO
	if vel is Vector3 and Vector2(vel.x, vel.z).length() > 0.3:
		geri = -Vector3(vel.x, 0, vel.z).normalized()
	elif f.has_method("face_dir"):
		geri = -f.face_dir()
		geri.y = 0.0
	if geri.length() < 0.1:
		geri = Vector3.BACK
	geri = geri.normalized()
	var zp := Game.jutsu_floor_at(f.global_position)
	var z := O.mi(v, "zar", O.camur(ISLAK, 1.0), {"akis": 0.6, "dalga": 0.02, "sark": 0.0}, false)
	O.sahne().add_child(z)
	z.global_position = zp + Vector3.UP * 0.02
	# model zarı -Z'ye (Blender -Y) değil +Z'ye uzanır: Blender -Y = oyunda +Z; +Z'yi "geri"ye çevir
	z.rotation.y = atan2(geri.x, geri.z)
	O.surec(z, 0.75, func(x: float):
		var u := clampf(x / 0.4, 0.0, 1.0)
		z.scale = Vector3(1.0, 1.0 - 0.6 * clampf((x - 0.4) / 0.35, 0.0, 1.0), 0.2 + 1.0 * (1.0 - (1.0 - u) * (1.0 - u)))
		z.set_instance_shader_parameter("sark", 0.15 * clampf((x - 0.35) / 0.3, 0.0, 1.0))
		z.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.35, 0.0, 1.0)))
