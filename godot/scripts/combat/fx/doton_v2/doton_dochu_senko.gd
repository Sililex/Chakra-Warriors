extends RefCounted
## Doton: Dochū Senkō v2 (Doton rehberi kart 022, palet Y): toprakta güçlü yüzme kulaçları.
## Oynanış eskisiyle birebir (StrikeFX.doton_dochu_senko + _burrow_cast): genel gizlenme kuralı aynen — gizlilik etkisi
## (8 + 2 x kademe sn), 30 m içindeki düşmanlar hedefi yarı süre kaybeder, beden en çok 4 sn görünmez; 4 sn boyunca 0.2 sn'de bir iz,
## 4. sn'de çıkış. Meşguliyet / hasar yok (eskisi gibi).
## Görsel: plan/blender/doton/v2/doton_dochu_senko.py → data/fx_doton_dochu_senko.bin.
##   dalış : ayak altında koyu ağız açılır, çevresinde kırık zemin kabukları kalkar, kısa toz
##   yolda : ilerledikçe dönüşümlü sol / sağ kulaç yarığı (kulaç yönünde açılır) ve ortada sıkı koyu iz
##           (iz yalnız beden gerçekten gizliyken çıkar: gizlilik bitince iz de biter; rakip olarak görülen iz daha kısa ömürlü)
##   çıkış : ağız yeniden açılır, iri topaklar geniş omuz savuruşuyla İKİ YANA atılır, iki yana toz

const ID := "doton_dochu_senko"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const D := preload("res://scripts/combat/fx/doton_v2/d1724_ortak.gd")


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	var g = pj.gp(c.global_position)
	if not v.is_empty():
		_agiz(v, g, c.face_dir(), false)
	var stt := {"last": g, "yan": 0}
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(4.0, 0.2, func(_i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if pj.live(c_can):
			var p = pj.gp(c_can.global_position)
			var mv: Vector3 = p - stt["last"]
			mv.y = 0.0
			var dir = mv.normalized() if mv.length() > 0.15 else c_can.face_dir()
			if not v.is_empty() and mv.length() > 0.15 and _gizli(c_can):
				_kulac(v, c_can, p, dir, stt)
			stt["last"] = p, Callable())
	pj.after(4.0, func():
		if pj.live(c) and not v.is_empty():
			_agiz(v, pj.gp(c.global_position), c.face_dir(), true))
	_burrow_cast(pj, c)


## Dochū Senkō işleyişi (genel gizlenme kuralı, aynen): görünmezlik, düşman hedef kaybı, beden 4 sn görünmez
static func _burrow_cast(pj, c: Node3D) -> void:
	var d: Dictionary = Data.jutsu.get("doton_dochu_senko", {})
	if d.is_empty():
		return
	var tier = int(d.get("tier", 2))
	var dur = 8.0 + tier * 2.0
	Buffs.add("stealth_" + String(d.get("id", "")), dur, {"stealth": 1.0})
	for f in c.get_tree().get_nodes_in_group("fighters"):
		if Combat.hostile(c, f) and f.global_position.distance_to(c.global_position) < 30 and f.has_method("lose_target"):
			f.lose_target(dur * 0.5)
	if c.get("model"):
		c.model.visible = false
		c.get_tree().create_timer(minf(dur, 4.0)).timeout.connect(func():
			if is_instance_valid(c) and c.get("model"):
				c.model.visible = true)
	Sfx.play("earth", c.global_position)


## gerçek gizlilik: beden görünmezken (en çok 4 sn) iz çıkar
static func _gizli(c: Node3D) -> bool:
	var m = c.get("model")
	return m != null and is_instance_valid(m) and not m.visible


## bir kulaç: dönüşümlü sol / sağ hilal yarık + ortada sıkı iz parçası (zemin eğimine oturur)
static func _kulac(v: Dictionary, c: Node3D, p: Vector3, dir: Vector3, stt: Dictionary) -> void:
	var uzak := O.kamera_uzak(p)
	if uzak > 80.0:
		return
	var tas := O.tas("Y")
	var omur := 1.9 if c is Player else 1.2
	var yan: int = stt["yan"]
	stt["yan"] = 1 - yan
	var bas := D.zemin_baz(p, dir, 0.6)
	var parca := [O.mi(v, "kulac_%d" % yan, tas, {}, false), O.mi(v, "iz", tas, {}, false)]
	for m in parca:
		O.sahne().add_child(m)
		m.global_position = p + bas.y * 0.01
		m.global_basis = bas
		m.set_instance_shader_parameter("sonum", 1.0)
	(parca[1] as MeshInstance3D).global_position = p - dir * 0.45 + bas.y * 0.01
	var kok := parca[0] as MeshInstance3D
	O.surec(kok, omur, func(x: float):
		var s := 1.0 - D.ss(0.0, 0.16, x) + D.ss(omur - 0.4, omur, x)
		for m in parca:
			if is_instance_valid(m):
				(m as MeshInstance3D).set_instance_shader_parameter("sonum", s))
	(parca[1] as MeshInstance3D).get_tree().create_timer(omur + 0.05).timeout.connect((parca[1] as Node).queue_free)
	# kulaç dudağından yana hafif toz (ayak hizasında)
	var sd := dir.cross(Vector3.UP).normalized() * (1.0 if yan == 1 else -1.0)
	D.toz(p + sd * 0.7 + Vector3.UP * 0.05, 5, 0.3, (sd - dir * 0.5 + Vector3.UP * 0.6).normalized(), 25.0, 1.0, 2.2, "Y", 0.5, uzak)
	Sfx.play("step_dirt", p, 0.6, 0.45)


## dalış / çıkış ağzı: koyu ağız + kalkan kırık kabuklar; çıkışta iri topaklar iki yana atılır
static func _agiz(v: Dictionary, g: Vector3, ileri: Vector3, cikis: bool) -> void:
	var uzak := O.kamera_uzak(g)
	var tas := O.tas("Y")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = g
	kok.basis = D.zemin_baz(g, ileri, 1.0)
	var dl := O.mi(v, "delik", tas, {}, false)
	dl.position = Vector3.UP * 0.01
	kok.add_child(dl)
	var kab := []
	for i in 5:
		var a := TAU * i / 5.0 + randf_range(-0.2, 0.2)
		var h := Node3D.new()
		kok.add_child(h)
		h.position = Vector3(cos(a) * 0.9, 0.0, -sin(a) * 0.9)
		h.rotation.y = a
		var m := O.mi(v, "tas_kabuk_%d" % (i % 3), tas)
		h.add_child(m)
		kab.append([h, m, deg_to_rad(randf_range(25.0, 45.0)), a])
	var son := 2.2
	O.surec(kok, son, func(x: float):
		var ac := D.geri(0.0, 0.18, x, 1.4)
		dl.scale = Vector3(maxf(0.05, ac), 1.0, maxf(0.05, ac))
		dl.set_instance_shader_parameter("sonum", D.ss(son - 0.5, son, x))
		for e in kab:
			var h: Node3D = e[0]
			# kabuk dış kenarı kalkar (ağızdan dışa doğru devrilir), sonra yatıp gömülür
			var kalk: float = e[2] * D.geri(0.0, 0.2, x, 1.2) * (1.0 - D.ss(1.2, 1.8, x))
			h.basis = Basis(Vector3.UP, e[3]) * Basis(Vector3(0, 0, 1), kalk)
			h.position.y = -0.15 * D.ss(1.4, 2.0, x)
			(e[1] as MeshInstance3D).set_instance_shader_parameter("sonum", D.ss(son - 0.5, son, x)))
	D.toz(g + Vector3.UP * 0.1, 12, 0.6, Vector3.UP, 55.0, 1.5, 3.5, "Y", 0.7, uzak)
	Sfx.play("earth", g, 0.9 if cikis else 0.75, 0.6)
	if cikis:
		# geniş omuz hareketi: iri topaklar ve toz iki yana
		var sd := ileri.cross(Vector3.UP).normalized()
		for s in [-1.0, 1.0]:
			D.toz(g + Vector3.UP * 0.3, 10, 0.4, (sd * s + Vector3.UP * 0.7).normalized(), 25.0, 3.0, 6.0, "Y", 0.8, uzak)
			if uzak < 45.0:
				for i in 3:
					D.parca(v, "tas_topak_%d" % i, tas, g + Vector3.UP * 0.4, sd * s * randf_range(3.5, 6.0) + ileri * randf_range(-1.0, 1.0) + Vector3.UP * randf_range(3.5, 5.5), randf_range(0.8, 1.2), 1.2)
