extends RefCounted
## Nadeshiko-Ryū Kōha Reppūken v2 (Fūton rehberi kart 033, palet H): kalçadan güç alan sert rüzgâr yumruğu.
## Oynanış eskisiyle birebir (FutonFXB.nadeshiko_ryu_koha_reppuken): hedef 6 m, hedefe atılış (ileri 12 / hedefsiz 3), meşguliyet 0.6,
## 0.25 sn'de çapraz yumruk: 1.2 m önde 2.0 yarıçap isabet (hasar 1.5, savurma 18, ağır), saç / kumaş savrulması, yanan zemini
## rüzgâr büyütür (zemin ateşi), isabette 0.7 + her durumda 0.5 sarsıntı.
## Görsel: plan/blender/futon/v2/nadeshiko_ryu_koha_reppuken.py → data/fx_nadeshiko_ryu_koha_reppuken.bin.
## Hazırlık (0-0.25 sn): önkolun arkasındaki iki basınç şeridi boğumlarda birleşir (eli her karede izler).
## Temas: yumruktan doğrusal itişle geniş basınç levhası (kalın ön yay + arkada kesik ince halkalar + ortada kırılma merceği);
## gerçek isabette levha rakibin içinden geçip arkasına taşar, ıskada 2 m'de söner. Ayak dibinde toz iki yana ayrılır. Sargı / dönüş yok.

const ID := "nadeshiko_ryu_koha_reppuken"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 6.0)
	if not v.is_empty():
		_seritler(pj, c, v, 0.25)
	pj._jump_at(c, tt, 0.0, 12.0 if tt else 3.0)
	pj.busy(c, 0.6)
	var tut := {"c": c}   # gecikmeli lambdalar düğümü doğrudan yakalamaz (silinmiş yakalama hatası)
	pj.after(0.25, func():
		if not is_instance_valid(tut["c"]) or not pj.live(tut["c"]):
			return
		var cc = tut["c"]
		pj.anim(cc, "cross", 1.6)
		var d = cc.face_dir()
		var at = cc.global_position + Vector3.UP * 1.2 + d * 1.2
		Dangle.gust(at + d * 2.5, d * 28.0, 3.2, 0.7)   # yoldaki saç/kumaş savrulur
		GroundFX.wind(at + d * 1.2, 4.5)   # rüzgâr yanan zemini büyütür (eski patlamanın oyun etkisi)
		var hs = pj.hit(cc, at, 2.0, pj.inf(cc, ID, 1.5, {"knock": 18.0, "kind": "heavy", "element": "fuuton"}))
		var hedef: Node3D = hs[0] if not hs.is_empty() else null
		if hedef:
			pj.shake(0.7)
			Sfx.play("hit_heavy", hedef.global_position + Vector3.UP, 0.8, 0.8)
		pj.shake(0.5)
		Sfx.play("punch", at, 0.9)
		if not v.is_empty():
			_levha(pj, cc, v, at, d, hedef))


## İki basınç şeridi: el kemiğini her karede izler, yumruk yönüne bakar; 0.2 sn'de kökten boğuma uzar, vuruşta boğumda birleşmiş kalır
static func _seritler(pj, c: Node3D, v: Dictionary, sure: float) -> void:
	var s := O.mi(v, "serit", O.akim("H"), {"yuru": 0.0, "akis": 9.0, "bosluk": 0.25, "salinim": 0.01})
	O.sahne().add_child(s)
	s.global_position = pj.hand_pos(c, true)
	Sfx.play("whoosh", c.global_position, 1.4, 0.5)
	var tut := {"c": c}
	O.surec(s, sure + 0.12, func(x: float):
		if not is_instance_valid(tut["c"]) or not pj.live(tut["c"]):
			s.visible = false
			return
		var cc = tut["c"]
		var d: Vector3 = cc.face_dir()
		var hp: Vector3 = pj.hand_pos(cc, true)
		s.global_basis = Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT).scaled(Vector3.ONE * 1.25)
		s.global_position = hp + d * 0.06
		s.set_instance_shader_parameter("yuru", clampf(x / 0.2, 0.0, 1.0) * 1.1 + 0.05)
		s.set_instance_shader_parameter("sonum", clampf((x - sure) / 0.12, 0.0, 1.0)))


## Basınç levhası: doğrusal ilerler; isabette rakibin 2.5 m arkasına taşar ve genişler, ıskada 2 m'de söner
static func _levha(pj, c: Node3D, v: Dictionary, at: Vector3, d: Vector3, hedef: Node3D) -> void:
	var uzak := O.kamera_uzak(at)
	var H := O.akim("H")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var bas := at - d * 0.55
	var son := bas + d * 2.6
	var olc1 := 1.5
	if hedef and is_instance_valid(hedef):
		var hp := hedef.global_position + Vector3.UP * 1.0
		son = hp + d * 2.5
		olc1 = 2.3
	kok.global_position = bas
	kok.global_basis = Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT)
	var on := O.mi(v, "on_yay", H, {"yuru": 2.0, "akis": 2.0, "bosluk": 0.05})
	kok.add_child(on)
	var hl: Array = []
	for k in 2:
		var h := O.mi(v, "halka%d" % k, H, {"yuru": 2.0, "akis": 5.0 + k * 2.0, "bosluk": 0.55})
		kok.add_child(h)
		hl.append(h)
	var mer := MeshInstance3D.new()
	if uzak < 25.0:
		var q := QuadMesh.new()
		q.size = Vector2(1.6, 1.6)
		mer.mesh = q
		mer.material_override = O.kirilma_mat()
		mer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		kok.add_child(mer)
	var sure := 0.42 if hedef else 0.3
	O.surec(kok, sure + 0.2, func(x: float):
		var u := clampf(x / sure, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - u, 2.0)
		kok.global_position = bas.lerp(son, e)
		var o := lerpf(0.55, olc1, e)
		kok.scale = Vector3(o, o, 1.0 + 0.6 * e)
		var sn := clampf((x - sure * 0.75) / (sure * 0.25 + 0.2), 0.0, 1.0)
		on.set_instance_shader_parameter("sonum", sn)
		for k in hl.size():
			(hl[k] as MeshInstance3D).set_instance_shader_parameter("sonum", clampf(sn * 1.3 + k * 0.15 - 0.05, 0.0, 1.0))
		if mer.mesh:
			mer.set_instance_shader_parameter("guc", 1.6 * (1.0 - u)))
	# ayak dibinde toz iki yana ayrılır; çim itiş yönünde yatar
	var g: Vector3 = pj.gp(c.global_position + d * 0.6)
	if g.distance_to(at) < 3.0:
		var gc := FutonLib.ground_col(g)
		var yan := d.cross(Vector3.UP).normalized()
		if uzak < 40.0:
			for sx in [-1.0, 1.0]:
				var z := O.zerre(7 if uzak < 15.0 else 3, 0.3, yan * sx + d * 0.4 + Vector3.UP * 0.25, 22.0, 2.5, 5.0, [gc.to_html(false), gc.darkened(0.3).to_html(false)])
				O.sahne().add_child(z)
				z.global_position = g + Vector3.UP * 0.1
				z.get_tree().create_timer(1.3).timeout.connect(z.queue_free)
		O.YI.ekle(pj.gp(at + d * 1.5), 3.0, O.YI.RUZGAR, 1.2, d, 1.0)
