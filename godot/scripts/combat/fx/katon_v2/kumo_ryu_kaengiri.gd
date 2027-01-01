extends RefCounted
## Kumo-Ryū Kaengiri v2 (Katon rehberi kart 13): kılıcın ağzı boyunca ince, sıcak kesme çizgisi.
## Oynanış eskisiyle birebir (katon_fx_a.kumo_ryu_kaengiri → katon_g10.kaengiri): hedef 8 m, hedefe atılış (yukarı 0, ileri 14; hedefsiz 4),
## meşguliyet 0.8, kılıç elde 0.85 sn; 0.25 sn'de "slash_b" (1.6) ve önde 1 m'de 3 m küre: hasar 1.4, savurma 10, ağır, yanma 3.
## Görsel: plan/blender/katon/v2/kumo_ryu_kaengiri.py → data/fx_kumo_ryu_kaengiri.bin. Hazırlıkta ateş balçaktan uca yürür; vuruş şeridi
## kılıcın kabza ve uç noktalarının GERÇEK geçmiş konumlarından tek eğri yüzey (en geniş yeri vuruşun ortası, bilek durunca ilerlemez);
## temasta yarım ay ikiye ayrılır, korlar kesme yönünde akar. Iskada iz yok; hasar penceresi dışında temas parlaması yok.

const ID := "kumo_ryu_kaengiri"
const BOYA := {
	"yay": [Vector3(0.3, 0.018, 0.03), Vector3(1.8, 0.26, 0.02), Vector3(3.2, 1.5, 0.08), Vector3(6, 5, 2), {"sik": Vector2(0.55, 11), "kontrast": 1.7, "yirt": 0.5, "kontur": 0.1}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const SERIT_N := 26          # şeritteki en çok örnek
const SERIT_OMUR := 0.2      # bir örneğin şeritte kalma süresi (sn)


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 8.0)
	var d = pj._jump_at(c, tt, 0.0, 14.0 if tt else 4.0)
	pj.busy(c, 0.8)
	var ba = pj.bone_attach(c, "RightHand")
	var kl: Node3D = null
	if ba:
		if not v.is_empty():
			kl = _kilic(v)
			ba.add_child(kl)
			kl.rotation.y = PI   # kılıç elde +Z boyunca uzanır
			_serit(kl)
		pj.free_after(0.85, ba)
	Sfx.play("whoosh", c.global_position, 1.6, 0.4)
	pj.after(0.25, func():
		var c_l0: Node3D = __cw.get_ref()
		if not pj.live(c_l0):
			return
		pj.anim(c_l0, "slash_b", 1.6)
		var at = c_l0.global_position + Vector3.UP * 1.0
		Sfx.play("whoosh", at, 1.1, 0.8)
		# --- oynanış (eski kayıttan birebir)
		for e in pj.hit(c_l0, at + d * 1.0, 3.0, pj.inf(c_l0, ID, 1.4, {"knock": 10.0, "kind": "heavy", "element": "katon", "burn": 3.0})):
			if is_instance_valid(e) and not v.is_empty():
				_temas(v, e, at, d)
		Sfx.play("fire", at, 1.0))


## Kılıç: çelik + kabza + ağız boyunca ince sıcak çizgi; çizgi 0.18 sn'de balçaktan uca yürür, 0.65 sn'den sonra söner
static func _kilic(v: Dictionary) -> Node3D:
	var k := Node3D.new()
	k.add_child(O.mi(v, "celik", O.duz_mat(Color(0.78, 0.8, 0.84))))
	k.add_child(O.mi(v, "sap", O.duz_mat(Color(0.12, 0.08, 0.07))))
	var ke := O.mi(v, "kenar", _boya("yay"), {"akis": 5.0, "salinim": 0.02, "dalga": 0.004})
	ke.name = "ke"
	ke.scale = Vector3(1, 1, 0.01)
	k.add_child(ke)
	var l := O.isik(k, 0.0, 2.2)   # ağızdaki küçük ısı (gölgesiz, ortak sınır)
	if l:
		l.position = Vector3(0, 0, -0.55)
	k.tree_entered.connect(func(): O.surec(k, 0.85, func(x: float):
		var u := clampf(x / 0.18, 0.0, 1.0)
		ke.scale = Vector3(1, 1, maxf(0.01, u * u * (3.0 - 2.0 * u)))
		ke.set_instance_shader_parameter("sonum", clampf((x - 0.65) / 0.2, 0.0, 1.0))
		ke.set_instance_shader_parameter("ton_kay", 0.25 * sin(x * 40.0) * (1.0 - u))
		if l:
			l.light_energy = 1.2 * u * (1.0 - clampf((x - 0.6) / 0.25, 0.0, 1.0))), CONNECT_ONE_SHOT)
	return k


## Vuruş şeridi: kılıcın kabza ve uç örneklerinin geçmiş konumları arasına tek şerit; yalnız uç hareket ettikçe örnek eklenir
static func _serit(kl: Node3D) -> void:
	var mi := MeshInstance3D.new()
	var am := ArrayMesh.new()
	mi.mesh = am
	mi.material_override = _boya("yay")
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.set_instance_shader_parameter("dalga", 0.0)
	mi.set_instance_shader_parameter("salinim", 0.02)
	mi.set_instance_shader_parameter("akis", 3.0)
	mi.top_level = true
	O.sahne().add_child(mi)
	mi.global_transform = Transform3D.IDENTITY
	var orn: Array = []   # [kabza, uç, zaman]
	var son := {"t": 0.0}
	var kl_kutu := [kl]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(mi, 0.85, func(x: float):
		var kl_can = VFX.canli(kl_kutu)
		son["t"] = x
		if is_instance_valid(kl_can) and x > 0.12 and x < 0.62:
			var gt = kl_can.global_transform
			var kb: Vector3 = gt * Vector3(0, 0, -0.25)
			var uc: Vector3 = gt * Vector3(0, 0, -1.05)
			if orn.is_empty() or (orn[-1][1] as Vector3).distance_to(uc) > 0.035:
				orn.append([kb, uc, x])
				if orn.size() > SERIT_N:
					orn.pop_front()
		while not orn.is_empty() and x - float(orn[0][2]) > SERIT_OMUR:
			orn.pop_front()
		am.clear_surfaces()
		var n := orn.size()
		if n < 2:
			return
		var P := PackedVector3Array()
		var N := PackedVector3Array()
		var C := PackedColorArray()
		var U := PackedVector2Array()
		var I := PackedInt32Array()
		for i in n:
			var o: Array = orn[i]
			var yas := clampf((x - float(o[2])) / SERIT_OMUR, 0.0, 1.0)
			var w := sin(PI * float(i) / float(n - 1)) if n > 2 else 1.0   # en geniş yer vuruşun ortası
			var uc: Vector3 = o[1]
			var kb: Vector3 = uc.lerp(o[0], clampf(0.25 + 0.75 * w, 0.0, 1.0))
			var nr: Vector3 = (uc - kb).cross((orn[mini(i + 1, n - 1)][1] as Vector3) - (orn[maxi(i - 1, 0)][1] as Vector3)).normalized()
			for j in 2:
				P.append(kb if j == 0 else uc)
				N.append(nr)
				C.append(Color(yas, 0.3, 0.55 if j == 0 else 0.95))   # R yaş (uç erir), B ton: ağız tarafı sıcak
				U.append(Vector2(float(i) / float(n - 1), float(j)))
		for i in n - 1:
			var a := i * 2
			I.append_array(PackedInt32Array([a, a + 2, a + 1, a + 1, a + 2, a + 3]))
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = P
		arr[Mesh.ARRAY_NORMAL] = N
		arr[Mesh.ARRAY_COLOR] = C
		arr[Mesh.ARRAY_TEX_UV] = U
		arr[Mesh.ARRAY_INDEX] = I
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr))


## Temas (yalnız gerçek isabette): yarım ay iki yarıya ayrılır, korlar kesme yönünde akar
static func _temas(v: Dictionary, e: Node3D, at: Vector3, d: Vector3) -> void:
	var boy := float(e.get("height")) if e.get("height") != null else 1.8
	var p: Vector3 = e.global_position + Vector3.UP * boy * 0.55
	var yan := d.cross(Vector3.UP).normalized()
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	kok.look_at(p + d, Vector3.UP)
	kok.rotate_object_local(Vector3.FORWARD, randf_range(-0.35, 0.35))   # kesik hafif eğik
	var F := _boya("yay")
	var ya := O.mi(v, "yarim_a", F, {"akis": 4.0, "salinim": 0.04, "dalga": 0.02, "ton_kay": 0.3})
	var yb := O.mi(v, "yarim_b", F, {"akis": 4.0, "salinim": 0.04, "dalga": 0.02, "ton_kay": 0.3})
	kok.add_child(ya)
	kok.add_child(yb)
	O.surec(kok, 0.5, func(x: float):
		# +0-0.06 birlikte parlar, sonra iki yarı ayrılır ve kesme yönünde kayar
		var ac := clampf((x - 0.05) / 0.3, 0.0, 1.0)
		ya.position = Vector3(-0.5 * ac, 0.12 * ac, 0.15 * ac)
		yb.position = Vector3(0.5 * ac, -0.12 * ac, -0.15 * ac)
		ya.rotation.z = 0.35 * ac
		yb.rotation.z = -0.35 * ac
		var s := 0.8 + 0.5 * clampf(x / 0.08, 0.0, 1.0)
		ya.scale = Vector3.ONE * s
		yb.scale = Vector3.ONE * s
		var tk := 0.6 * (1.0 - clampf(x / 0.15, 0.0, 1.0))
		for m in [ya, yb]:
			m.set_instance_shader_parameter("ton_kay", tk)
			m.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.3, 0.0, 1.0)))
	var uzak := O.kamera_uzak(p)
	if uzak < 45.0:
		for sx in [-1.0, 1.0]:
			var kr := O.kor(8 if uzak < 20.0 else 4, 0.25, yan * sx + d * 0.3, 25.0, 3.0, 8.0, true)
			(kr.process_material as ParticleProcessMaterial).gravity = Vector3(0, -5.0, 0)
			O.sahne().add_child(kr)
			kr.global_position = p
			kr.get_tree().create_timer(0.9).timeout.connect(kr.queue_free)
	var l := O.isik(kok, 3.5, 5.0)
	if l:
		O.surec(l, 0.3, func(x: float): l.light_energy = 3.5 * (1.0 - x / 0.3))
	Sfx.play("hit_blade", p, 1.1, 0.7)
