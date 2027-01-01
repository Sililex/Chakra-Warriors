extends RefCounted
## Katon: Gōen no Jutsu v2 (Katon rehberi kart 19): ağızdan çıkan KALIN, SÜREKLİ ve DÜZ alev huzmesi.
## Etkin gönderici: PathJutsu (p_katon_goen_no_jutsu → katon_g1.goen). Oynanış birebir: meşguliyet 1.6, 1.5 sn boyunca 0.25 sn'de bir
## yapanın baktığı yöne 20 m / 30° / 4.5 m alan isabeti 0.4 (itme 3, hafif, yanma 1.5).
## Görsel: plan/blender/katon/v2/katon_goen_no_jutsu.py. Huzme 2.5 m'lik kesitlerden dizilir; boyu gerçek temasla (ışın + arazi)
## sınırlanır, kısalırken doku sıkışmaz (son kesit geriye bindirilir). Çekirdek + kanallı kılıf + akan damarlar + yana açılan diller;
## engelde iki yana ayrılan yaka; nefes kesilince son damar ileri süzülür, huzme ağızdan ileri doğru çözülür.

const ID := "katon_goen_no_jutsu"
const BOYA := {
	"huzme": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.7, 6), "kontrast": 1.8, "yirt": 0.45, "delik": 0.05, "kontur": 0.1}],
	"damar": [Vector3(0.45, 0.035, 0.02), Vector3(2, 0.42, 0.02), Vector3(3.2, 1.6, 0.08), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.5, 8), "kontrast": 1.3, "yirt": 0.4, "kontur": 0.06}],
	"agiz": [Vector3(0.17, 0.008, 0.035), Vector3(1.2, 0.12, 0.018), Vector3(2.4, 0.75, 0.04), Vector3(4.6, 3.2, 0.7), {"sik": Vector2(0.8, 7), "kontrast": 1.8, "yirt": 0.55, "delik": 0.2, "kontur": 0.12}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/katon_v2/yardim_16_22.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (zorlanan), 0.9 sn toparlanma; kendi 60 kare/sn klibi (gövde süpürür)
const PANIM := {"base": "breath", "bl": "k_katon_goen_no_jutsu", "pre": 0.7, "post": 0.9, "kendi": true}
const SUR := 1.5        # nefes süresi (oynanış döngüsüyle aynı)
const MENZIL := 20.0
const KL := 2.5         # kesit boyu (Blender)
const HIZ := 40.0       # huzme ucunun ilerleme hızı (m/sn)


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


## Mühürden sonra: çene ve göğüs hedefe kilitli, dudak kenarında dar sıcak kıvılcım; derin nefes (son 0.3 sn)
static func form(pj, c: Node3D, rt: float) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	O.yukle(ID)
	pj.after(maxf(0.0, rt - 0.3), func():
		var c_l0: Node3D = __cw.get_ref()
		if not pj.live(c_l0):
			return
		Sfx.play("wind", c_l0.global_position, 0.6, 0.5)
		var k := O.kor(6, 0.03, Vector3(0, 0, -1), 25.0, 0.8, 2.0, false, true)
		O.sahne().add_child(k)
		k.global_position = KA.agiz(pj, c_l0)
		var k_kutu := [k]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(0.3, 0.03, func(_i, _k):
			var k_can = VFX.canli(k_kutu)
			var c_l1: Node3D = __cw.get_ref()
			if is_instance_valid(k_can) and pj.live(c_l1):
				k_can.global_position = KA.agiz(pj, c_l1), func():
			var k_can = VFX.canli(k_kutu)
			if is_instance_valid(k_can):
				k_can.emitting = false
				k_can.get_tree().create_timer(0.7).timeout.connect(k_can.queue_free)))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.6)
	var d = pj.fwd(c, t)
	pj.anim(c, "push", 1.5)
	_huzme(pj, c, v, d)
	# --- oynanış (katon_g1.goen'den birebir)
	pj.every(1.5, 0.25, func(_i, _k):
		var c_l0: Node3D = __cw.get_ref()
		if pj.live(c_l0):
			Combat.hit_zone(c_l0, c_l0.global_position, c_l0.face_dir(), 20.0, 30.0, 4.5, pj.inf(c_l0, ID, 0.4, {"knock": 3.0, "kind": "light", "element": "katon", "burn": 1.5})), Callable())
	Sfx.play("fire", c.global_position, 0.7)


static func _huzme(pj, c: Node3D, v: Dictionary, d0: Vector3) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var F := _boya("huzme")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var mo: Vector3 = KA.agiz(pj, c)
	kok.global_position = mo
	var yaw := atan2(-d0.x, -d0.z)
	kok.rotation.y = yaw
	var uzak := O.kamera_uzak(mo)
	var ag := O.mi(v, "agiz", _boya("agiz"), {"dalga": 0.03, "salinim": 0.02, "akis": 5.0, "ton_kay": 0.1})
	kok.add_child(ag)
	var kes: Array = []
	var NK := int(ceil(MENZIL / KL))
	for i in NK:
		var n := Node3D.new()
		kok.add_child(n)
		n.add_child(O.mi(v, "kesit", F, {"dalga": 0.05, "salinim": 0.03, "akis": 4.2}))
		var dm := O.mi(v, "damar", _boya("damar"), {"dalga": 0.02, "salinim": 0.02, "akis": 7.0, "ton_kay": 0.1})
		dm.rotation.z = randf() * TAU
		n.add_child(dm)
		if uzak < 30.0 or i % 2 == 0:
			var dl := O.mi(v, "dil", F, {"dalga": 0.04, "salinim": 0.14, "akis": 3.5})
			dl.rotation.z = randf() * TAU
			n.add_child(dl)
		n.visible = false
		kes.append(n)
	var uc := O.mi(v, "uc", F, {"dalga": 0.06, "salinim": 0.12, "akis": 3.0})
	kok.add_child(uc)
	var yaka := O.mi(v, "yaka", F, {"dalga": 0.06, "salinim": 0.15, "akis": 3.2, "ton_kay": 0.15})
	O.sahne().add_child(yaka)
	yaka.visible = false
	var isk := O.isik(kok, 6.0, 24.0)
	var ses := Y.dongu_ses(kok, "fire", 0.65, 0.9)
	var kr: GPUParticles3D = null
	if uzak < 40.0:
		kr = O.kor(24 if uzak < 15.0 else 10, 0.6, Vector3(0, 0.6, -1), 45.0, 2.0, 6.0)
		(kr.process_material as ParticleProcessMaterial).emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		kok.add_child(kr)
	var bas: MeshInstance3D = null
	if uzak < 20.0:
		bas = Y.isi(Vector2(1, 1))
		kok.add_child(bas)
	var st := {"boy": 0.0, "son": false, "iz": 0.0, "yer": 0.0}
	O.surec(kok, SUR + 0.4, func(x: float):
		var c_l0: Node3D = __cw.get_ref()
		var dt := 1.0 / maxf(1.0, Engine.get_frames_per_second())
		var canli: bool = pj.live(c_l0) and x < SUR
		if canli:
			kok.global_position = KA.agiz(pj, c_l0)
			var f: Vector3 = c_l0.face_dir()
			yaw = lerp_angle(yaw, atan2(-f.x, -f.z), 1.0 - exp(-7.0 * dt))
			kok.rotation.y = yaw
		var yon := -kok.global_basis.z
		# gerçek temas: ışın (dünya) + arazi örneklemesi; ucun boyu bu sınıra kadar HIZ ile uzar
		var sinir := MENZIL
		var nrm := Vector3.ZERO
		var p0 := kok.global_position
		var q := PhysicsRayQueryParameters3D.create(p0, p0 + yon * MENZIL, 1)
		if is_instance_valid(c_l0) and c_l0 is CollisionObject3D:
			q.exclude = [(c_l0 as CollisionObject3D).get_rid()]
		var hit := kok.get_world_3d().direct_space_state.intersect_ray(q)
		if not hit.is_empty():
			sinir = p0.distance_to(hit["position"])
			nrm = hit["normal"]
		var s := 1.0
		while s < sinir:
			var pp := p0 + yon * s
			if pp.y < Y.zemin(pp) + 0.3:
				sinir = s
				nrm = Vector3.UP
				break
			s += 1.0
		st["boy"] = minf(float(st["boy"]) + HIZ * dt, sinir) if canli else float(st["boy"])
		var boy: float = st["boy"]
		var engel := boy >= sinir - 0.05 and sinir < MENZIL - 0.05
		# nefes kesildi: ağız tarafından ileri doğru çözülür, son damar ileri süzülür
		var coz := clampf((x - SUR) / 0.4, 0.0, 1.0) if x >= SUR or not pj.live(c_l0) else 0.0
		if (x >= SUR or not pj.live(c_l0)) and not st["son"]:
			st["son"] = true
			_son_damar(v, kok.global_position, yon, boy)
			Sfx.play("wind", kok.global_position, 1.1, 0.45)   # sonda kısa nefes
			Y.sus(ses, 0.3)
		for i in kes.size():
			var n: Node3D = kes[i]
			var bas_m := float(i) * KL
			n.visible = bas_m < boy - 0.2
			if not n.visible:
				continue
			# son kesit geriye bindirilir: doku sıkışmaz
			n.position = Vector3(0, 0, -minf(bas_m + 0.9, maxf(0.9, boy - KL)))   # uç temas noktasını geçmez
			var son_i := clampf(coz * 1.6 - float(i) / kes.size() * 0.6, 0.0, 1.0)
			for m in n.get_children():
				(m as MeshInstance3D).set_instance_shader_parameter("sonum", son_i)
				(m as MeshInstance3D).set_instance_shader_parameter("isi", 1.0 - 0.25 * float(i) / kes.size())
			(n.get_child(1) as Node3D).rotation.z += dt * 0.8   # damarlar akış ekseninde hafif dolanır
		ag.scale = Vector3(0.6, 0.6, 1.0)   # dudak dar: nişan açık kalır
		ag.set_instance_shader_parameter("sonum", clampf(coz * 2.0, 0.0, 1.0))
		ag.visible = boy > 0.3
		# ön uç: engel yokken yuvarlak itiş başı; engelde iki yana ayrılan yaka
		uc.visible = not engel and boy > 1.0
		uc.position = Vector3(0, 0, -boy + 0.6)
		uc.scale = Vector3.ONE * (0.9 + 0.1 * sin(x * 21.0))
		uc.set_instance_shader_parameter("sonum", coz)
		yaka.visible = engel and coz < 1.0
		if engel:
			var hp := p0 + yon * boy
			yaka.global_position = hp
			var n2 := nrm if nrm.length() > 0.1 else -yon
			var yan := n2.cross(Vector3.UP if absf(n2.y) < 0.9 else Vector3.RIGHT).normalized()
			# yaka: +X yana, +Y (Blender -Z → Godot +Y) yüzey normali; geri kıvrılan diller -Z'de (gelen yöne)
			yaka.global_basis = Basis(yan, yon.cross(yan).normalized(), -n2).orthonormalized()
			yaka.scale = Vector3.ONE * (1.0 + 0.1 * sin(x * 17.0))
			yaka.set_instance_shader_parameter("sonum", coz)
			st["iz"] += dt
			if st["iz"] > 0.3 and absf(n2.y) > 0.6:
				st["iz"] = 0.0
				Y.iz((v["t"] as Dictionary).get("yanik"), hp, 3.0, 5.0, 5.0, yon)
		if isk:
			isk.position = Vector3(0, 0.3, -boy * 0.6)
			isk.light_energy = 6.0 * (1.0 - coz)
		if kr:
			kr.position = Vector3(0, 0, -boy * 0.5)
			(kr.process_material as ParticleProcessMaterial).emission_box_extents = Vector3(0.6, 0.6, maxf(0.5, boy * 0.5))
			kr.emitting = coz < 0.3
		if bas:
			bas.position = Vector3(0, 0.4, -boy * 0.5)
			bas.scale = Vector3(maxf(1.0, boy * 0.9), 2.2, 1.0)
			bas.set_instance_shader_parameter("guc", 1.0 - coz)
		# yere yakın huzme: çim dışa yatar; su üstünde buhar halkası
		st["yer"] += dt
		if st["yer"] > 0.1 and coz < 0.5:
			st["yer"] = 0.0
			var orta := p0 + yon * boy * 0.6
			var wl := Y.su(orta, 2.0)
			if not is_nan(wl):
				if orta.y - wl < 2.5:
					WaterWaves.react(Vector3(orta.x, wl, orta.z), 1.2, "fire")
			elif orta.y - Y.zemin(orta) < 2.0:
				O.YI.ekle(Vector3(orta.x, Y.zemin(orta), orta.z), 2.0, O.YI.RUZGAR, 0.5, yon, 0.8))
	# eski yanık izi: 0.6 sn'de 15 m önde, 17 x 10, 5 sn
	pj.after(0.6, func():
		var c_l1: Node3D = __cw.get_ref()
		if pj.live(c_l1):
			var f: Vector3 = c_l1.face_dir()
			var ip: Vector3 = c_l1.global_position + f * 15.0
			if is_nan(Y.su(ip, 2.0)):
				Y.iz((v["t"] as Dictionary).get("yanik"), ip, 10.0, 17.0, 5.0, f))


## Nefes kesilince ağızdan ileri süzülen son damar (0.45 sn)
static func _son_damar(v: Dictionary, p0: Vector3, yon: Vector3, boy: float) -> void:
	if O.kamera_uzak(p0) > 50.0:
		return
	var s := O.mi(v, "son", _boya("damar"), {"dalga": 0.03, "salinim": 0.08, "akis": 5.0, "ton_kay": 0.2})
	O.sahne().add_child(s)
	s.global_position = p0
	s.global_basis = Basis.looking_at(yon, Vector3.UP if absf(yon.y) < 0.95 else Vector3.RIGHT)
	var git := minf(boy, 12.0)
	O.surec(s, 0.45, func(x: float):
		var u := x / 0.45
		s.global_position = p0 + yon * (git * (1.0 - pow(1.0 - u, 2.0)))
		s.scale = Vector3(1.0 - 0.4 * u, 1.0 - 0.4 * u, 1.0 + 0.8 * u)
		s.set_instance_shader_parameter("isi", 1.0 - u)
		s.set_instance_shader_parameter("sonum", clampf((u - 0.3) / 0.7, 0.0, 1.0)))
