class_name ClanConstruct
extends CharacterBody3D
## Klan çağrıları (hayvan sözleşmesi olmayanlar): savaş kuklası (chakra iplikleriyle), mürekkep canavarı,
## taş golem, dev eşek arısı. Sahibinin yanında durur, en yakın düşmana saldırır, süresi bitince dağılır.

const KL = preload("res://scripts/combat/fx/lib/kukla_lib.gd")
var cokuk := false
var kukla: Node3D = null   # eklemli savaş kuklası (yalnız "puppet")
var ari: Node3D = null   # dev arı modeli (yalnız "bee")
var kind := "puppet"
var team = "player"
var radius = 0.45
var height = 1.6
var max_hp = 120.0
var hp = 120.0
var dead = false
var owner_f: Node3D = null
var tgt: Node3D = null
var dmg := 10.0
var life := 22.0
var cd := 0.5
var facing := 0.0
var speed := 13.0
var vis: Node3D
var threads: Array = []
var limp_t := 0.0   # kukla: ipler kopunca / kuklacı yönetemeyince çöker
var lunge_t := 0.0
var slot := 0
var kendi := false   # model, belirme ve dağılma jutsunun kendi kodunda
var olay := Callable()   # (ne: "vurus" / "git", nokta ya da null)


## c: çağıran, kind: puppet/ink/golem/bee, n: adet, d: jutsu verisi (hasar/kademe için)
static var _mesh_cache := {}


## Önce sahibinin kilitlediği hedef, sonra en yakın gerçek düşman; talim mankenine yalnız sahibi onu kilitlediyse vurur
func _hedef_sec() -> Node3D:
	var cb = owner_f.get("combat") if is_instance_valid(owner_f) else null
	var kl = cb.get("lock_target") if cb is Object and is_instance_valid(cb) else null
	if kl is Node3D and is_instance_valid(kl) and not kl.is_dead() and Combat.hostile(self, kl) and kl.global_position.distance_to(global_position) < 32.0:
		return kl
	var en: Node3D = null
	var ed := 32.0 * 32.0
	for f in get_tree().get_nodes_in_group("fighters"):
		if not is_instance_valid(f) or f == self or str(f.get("team")) in ["dummy", "koylu"]:
			continue
		var d2: float = f.global_position.distance_squared_to(global_position)
		if d2 < ed and Combat.hostile(self, f) and not f.is_dead():
			ed = d2
			en = f
	return en


static func spawn(c: Node3D, k: String, n: int, d: Dictionary, kendi := false) -> Array:   # kendi: görünüşü çağıran jutsu kurar
	var out = []
	var tier = int(d.get("tier", 2))
	var base = LazyFx.g("JutsuEngine").base_dmg(c, d)
	var fd: Vector3 = c.face_dir() if c.has_method("face_dir") else -c.global_transform.basis.z
	var side = fd.cross(Vector3.UP).normalized()
	for i in n:
		var u = ClanConstruct.new()
		u.kind = k
		u.owner_f = c
		u.team = c.team
		u.slot = i
		u.kendi = kendi
		u.dmg = base * {"puppet": 0.45, "ink": 0.35, "golem": 0.9, "bee": 0.25, "beetle": 0.3, "clam": 0.0}.get(k, 0.4)
		u.life = 18.0 + tier * 3.0
		c.get_tree().current_scene.add_child(u)
		var off = side * ((i - (n - 1) * 0.5) * 2.4) + fd * (2.5 + (2.0 if k == "golem" else 0.0))
		var p = c.global_position + off
		p.y = Game.ayak_yeri(p) + (2.5 if k == "bee" else 0.0)
		u.global_position = p
		u.facing = atan2(-fd.x, -fd.z)
		u._appear()
		out.append(u)
	return out


func _ready() -> void:
	add_to_group("fighters")
	add_to_group("clan_construct")
	collision_layer = 4
	collision_mask = 1
	match kind:
		"golem":
			radius = 1.3; height = 4.6; max_hp = 420.0; speed = 7.5
		"bee":
			radius = 0.5; height = 1.0; max_hp = 50.0; speed = 17.0
		"ink":
			radius = 0.6; height = 1.4; max_hp = 70.0; speed = 16.0
		"beetle":
			radius = 0.7; height = 1.0; max_hp = 90.0; speed = 12.0
		"clam":   # Gengetsu'nun dev istiridyesi: kıpırdamaz, saldırmaz; buhar yanılsamasının kaynağı (ölünce yanılsama biter)
			radius = 1.3; height = 1.3; max_hp = 160.0; speed = 0.0
		_:
			max_hp = 150.0
	hp = max_hp
	var cs = CollisionShape3D.new()
	var cap = CapsuleShape3D.new()
	cap.radius = radius
	cap.height = maxf(height, radius * 2.0 + 0.01)
	cs.shape = cap
	cs.position.y = height * 0.5
	add_child(cs)
	vis = Node3D.new()
	add_child(vis)
	if kendi:
		return
	var mi = MeshInstance3D.new()
	# aynı tür (kukla: iki yüz tipi) her çağrıda aynı model: bir kez kurulur (Hyakki no Sōen 100 kukla tek karede donuyordu);
	# golem yosunu rastgele -> 4 çeşit
	var mkey = kind + ("_%d" % (slot % 2) if kind == "puppet" else ("_%d" % (randi() % 4) if kind == "golem" else ""))
	if kind == "puppet":
		kukla = KL.kur(slot % 2, 1.0)
		vis.add_child(kukla)
		mi.free()
	else:
		if not _mesh_cache.has(mkey):
			_mesh_cache[mkey] = _build_mesh()
		mi.mesh = _mesh_cache[mkey]
		vis.add_child(mi)
	if kind == "bee":   # dev eşek arısı: karnı ve bacakları ayrı oynayan model
		mi.visible = false
		ari = LazyFx.g("KamizuruV2").dev_ari(0.78)
		ari.position.y = 0.35
		vis.add_child(ari)
	if kind == "puppet":
		# chakra iplikleri: kuklacının parmak uçlarından kuklanın eklemlerine ince, parlak, hafif sarkan iplikler (tek ağ, her kare çizilir)
		var th = MeshInstance3D.new()
		th.mesh = ImmediateMesh.new()
		th.material_override = _string_mat()
		th.top_level = true
		th.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		th.extra_cull_margin = 16384.0
		add_child(th)
		threads.append(th)


func _build_mesh() -> ArrayMesh:
	var b = MB.new()
	match kind:
		"clam":
			var shellc = Color(0.75, 0.68, 0.6)
			b.add("sphere", Vector3(0, 0.45, 0), Vector3(2.6, 0.9, 2.2), shellc, Vector3.ZERO, 14)
			b.add("sphere", Vector3(0, 0.95, -0.2), Vector3(2.5, 0.7, 2.1), shellc.lightened(0.1), Vector3(-12, 0, 0), 14)
			for k in 7:   # kabuk çizgileri
				var a = (k - 3) * 0.32
				b.add("box", Vector3(sin(a) * 0.9, 1.05, -0.2 + cos(a) * 0.2), Vector3(0.06, 0.05, 1.6), shellc.darkened(0.25), Vector3(0, rad_to_deg(a), 0), 1)
			b.add("sphere", Vector3(0, 0.62, 0.95), Vector3(1.6, 0.25, 0.4), Color(0.92, 0.75, 0.72), Vector3.ZERO, 10)   # aralık: pembe et
			return b.build(null)
		"ink":
			# mürekkep aslanı (Chōjū Giga): fırça darbesiyle çizilmiş gibi kara gövde, beyaz kontur çizgileri,
			# sivri yele tutamları, açık ağız ve dişler, damlayan mürekkep, kıvrık fırça kuyruğu
			var ink = Color(0.04, 0.04, 0.06)
			var paper = Color(0.96, 0.95, 0.9)
			# gövde: öne yüklenmiş, karnı içe çekik yırtıcı silueti
			LazyFx.g("Loft").tube(b, [Vector3(0, 0.82, 0.62), Vector3(0, 0.88, 0.25), Vector3(0, 0.95, -0.15), Vector3(0, 1.05, -0.45)], [Vector2(0.3, 0.3), Vector2(0.26, 0.27), Vector2(0.34, 0.36), Vector2(0.32, 0.34)], ink, 16, 3, true, true)
			# yele: başın çevresinde dışa savrulan sivri fırça tutamları
			var hc = Vector3(0, 1.22, -0.72)
			for k in 16:
				var a = k * TAU / 16.0
				var d = Vector3(cos(a), sin(a), 0.35).normalized()
				b.add_xf("cone", Transform3D(Basis(Quaternion(Vector3.UP, d)) * Basis.from_scale(Vector3(0.12, 0.55 + 0.15 * (k % 2), 0.08)), hc + d * 0.32 + Vector3(0, 0, 0.12)), ink, 4)
			# baş + çene: geniş burun, açık ağız
			LazyFx.g("Loft").tube(b, [hc + Vector3(0, 0.02, 0.12), hc + Vector3(0, 0.02, -0.12), hc + Vector3(0, -0.04, -0.35)], [Vector2(0.27, 0.25), Vector2(0.25, 0.22), Vector2(0.16, 0.13)], ink, 14, 3, true, true)
			b.add("box", hc + Vector3(0, -0.2, -0.2), Vector3(0.24, 0.07, 0.3), ink, Vector3(18, 0, 0))   # alt çene (açık)
			for sx in [-1.0, 1.0]:
				b.add("sphere", hc + Vector3(0.13 * sx, 0.1, -0.24), Vector3(0.1, 0.06, 0.04), paper, Vector3(0, 0, -18 * sx), 6)   # beyaz göz
				b.add("box", hc + Vector3(0.13 * sx, 0.1, -0.265), Vector3(0.02, 0.05, 0.01), ink)
				b.add("box", hc + Vector3(0.14 * sx, 0.17, -0.2), Vector3(0.16, 0.02, 0.02), paper, Vector3(0, 0, 22 * sx))   # kaş fırça çizgisi
				for t in 2:
					b.add("cone", hc + Vector3((0.06 + t * 0.05) * sx, -0.1, -0.36), Vector3(0.025, 0.08, 0.025), paper, Vector3(180, 0, 0), 4)   # üst diş
				b.add("cone", hc + Vector3(0.18 * sx, 0.34, -0.02), Vector3(0.09, 0.2, 0.05), ink, Vector3(0, 0, -20 * sx), 4)   # kulak
			# gövdede beyaz fırça kontur çizgileri (kâğıt boşluğu)
			for k in 4:
				b.add("box", Vector3(0, 1.08 - k * 0.04, 0.4 - k * 0.3), Vector3(0.012, 0.025, 0.22), paper, Vector3(0, 0, 0))
			for sx in [-1.0, 1.0]:
				b.add("box", Vector3(0.335 * sx, 0.95, -0.1), Vector3(0.008, 0.025, 0.42), paper, Vector3(12, 0, 0))   # ince fırça kontur çizgisi
				b.add("box", Vector3(0.3 * sx, 0.88, 0.48), Vector3(0.008, 0.025, 0.28), paper, Vector3(-18, 0, 0))
				# bacaklar: kaslı üst bacak, ince bilek, pençe; uçlarından mürekkep damlası
				for fz in [-0.42, 0.52]:
					var top = Vector3(0.22 * sx, 0.85, fz)
					var knee = top + Vector3(0.03 * sx, -0.35, -0.05 if fz < 0 else 0.1)
					var paw = Vector3(0.24 * sx, 0.06, fz - 0.06)
					LazyFx.g("Loft").tube(b, [top, knee, paw], [0.16, 0.09, 0.08], ink, 10, 2, true, true)
					for f in 3:
						b.add("cone", paw + Vector3((f - 1) * 0.04, -0.03, -0.09), Vector3(0.025, 0.08, 0.025), paper, Vector3(-80, 0, 0), 4)   # pençe
					b.add("sphere", paw + Vector3(0, -0.04, 0.02), Vector3(0.12, 0.03, 0.12), ink, Vector3.ZERO, 8)   # damlayan mürekkep göleti
			# kuyruk: S kıvrımlı fırça darbesi, ucu dağınık püskül
			LazyFx.g("Loft").tube(b, [Vector3(0, 0.9, 0.62), Vector3(0, 1.15, 0.85), Vector3(0, 1.45, 0.8), Vector3(0, 1.6, 0.55)], [0.06, 0.05, 0.045, 0.03], ink, 8, 3, true, false)
			for k in 5:
				var a = deg_to_rad(-60 + k * 30)
				b.add_xf("cone", Transform3D(Basis(Vector3.RIGHT, -0.8) * Basis(Vector3.BACK, a) * Basis.from_scale(Vector3(0.05, 0.25, 0.05)), Vector3(0, 1.7, 0.5)), ink, 4)
		"golem":
			# taş dev (özgün Doton golemi): kambur kaslı gövde, yere değen dev kollar, omuzlara gömülü küçük baş,
			# üst üste binen kaya zırh plakaları, plakalar arasında parlayan chakra lav çatlakları, sırtta yosun ve dikitler
			var st = Color(0.58, 0.54, 0.48)
			var st2 = Color(0.46, 0.43, 0.38)
			var dk = Color(0.3, 0.28, 0.25)
			var mo = Color(0.36, 0.5, 0.26)
			var lava = Color(1.0, 0.62, 0.18)
			var rock = func(_t: float, a: float, d: Vector3) -> Color:
				# kaya dokusu: üstte açık, altta koyu; dağınık koyu benekler
				var band = floor((d.y + 1.0) * 2.5) / 5.0   # sert cel kademeleri (bulanık leke yok)
				var c = st2.lerp(st, band)
				if absf(sin(a * 5.0 + _t * 11.0)) < 0.05:
					return dk   # ince kaya çatlağı çizgisi
				return c
			# gövde: geniş göğüs kafesi, öne kambur sırt, dar bel, ağır kalça (pürüzsüz tek parça kütle)
			LazyFx.g("Loft").tube(b, [Vector3(0, 1.35, 0.05), Vector3(0, 1.75, 0.0), Vector3(0, 2.45, -0.15), Vector3(0, 3.2, -0.05), Vector3(0, 3.55, 0.25)],
				[Vector2(0.62, 0.5), Vector2(0.52, 0.44), Vector2(0.85, 0.66), Vector2(0.95, 0.75), Vector2(0.6, 0.5)], st, 22, 4, true, true, rock)
			# omuzlara gömülü küçük baş: alnı çıkık, çene kalın, parlayan göz yarıkları ve ağız çatlağı
			var hc = Vector3(0, 3.62, -0.6)
			LazyFx.g("Loft").tube(b, [hc + Vector3(0, -0.25, 0.2), hc + Vector3(0, 0.0, 0.0), hc + Vector3(0, 0.1, -0.2)], [Vector2(0.42, 0.38), Vector2(0.4, 0.36), Vector2(0.3, 0.24)], st2, 16, 3, true, true, rock)
			b.add("boulder", hc + Vector3(0, 0.24, -0.2), Vector3(0.82, 0.26, 0.38), st, Vector3(-10, 0, 0), 3)   # çıkık alın
			for sx in [-1.0, 1.0]:
				b.add("box", hc + Vector3(0.14 * sx, 0.06, -0.36), Vector3(0.18, 0.05, 0.04), lava, Vector3(0, 0, 12 * sx))   # göz yarığı
				b.add("sphere", hc + Vector3(0.14 * sx, 0.06, -0.33), Vector3(0.12, 0.08, 0.05), lava.lightened(0.3), Vector3.ZERO, 6)
			b.add("box", hc + Vector3(0, -0.2, -0.34), Vector3(0.36, 0.035, 0.04), lava.darkened(0.15))   # ağız çatlağı
			b.add("boulder", hc + Vector3(0, -0.3, -0.25), Vector3(0.5, 0.25, 0.3), st2, Vector3(15, 0, 0), 4)   # kalın çene
			# omuz zırhları: üst üste 3 kaya plakası + sivri dikit
			for sx in [-1.0, 1.0]:
				var sh = Vector3(1.05 * sx, 3.15, 0.0)
				for k in 3:
					b.add("boulder", sh + Vector3((0.3 + 0.14 * k) * sx, 0.25 - k * 0.22, k * 0.1), Vector3(1.15 - k * 0.2, 0.6 - k * 0.08, 1.05 - k * 0.15), st.lerp(st2, k * 0.3), Vector3(k * 12, k * 30 * sx, -20 * sx), k + 1)
				b.add("cone", sh + Vector3(0.1 * sx, 0.55, 0.15), Vector3(0.22, 0.7, 0.22), dk, Vector3(-15, 0, -25 * sx), 6)
				b.add("cone", sh + Vector3(-0.25 * sx, 0.45, 0.35), Vector3(0.16, 0.5, 0.16), dk, Vector3(-30, 0, -10 * sx), 6)
				# dev kol: kalın üst kol, dirsek kayası, aşağı genişleyen ön kol, yere değen dev yumruk
				var el = sh + Vector3(0.35 * sx, -1.05, -0.2)
				var wr = el + Vector3(0.05 * sx, -1.0, -0.35)
				LazyFx.g("Loft").tube(b, [sh, sh.lerp(el, 0.5) + Vector3(0.1 * sx, 0, 0), el], [0.42, 0.46, 0.36], st, 16, 3, true, true, rock)
				b.add("boulder", el + Vector3(0.1 * sx, 0, 0.1), Vector3(0.55, 0.5, 0.55), st2, Vector3(0, 0, 0), 5)
				LazyFx.g("Loft").tube(b, [el, el.lerp(wr, 0.5), wr], [0.38, 0.5, 0.58], st, 16, 3, true, true, rock)
				for f in 4:
					var fp = wr + Vector3((f - 1.5) * 0.24, -0.35, -0.2 + absf(f - 1.5) * 0.08)
					b.add("boulder", fp, Vector3(0.28, 0.4, 0.3), st2.lerp(dk, 0.2), Vector3(-20, 0, 0), 6 + f)   # kalın parmaklar
				b.add("boulder", wr + Vector3(0.0, -0.1, 0.15), Vector3(0.75, 0.55, 0.6), st, Vector3.ZERO, 7)   # yumruk sırtı
				# kolda lav çatlakları
				for k in 3:
					b.add("box", sh.lerp(wr, 0.25 + k * 0.25) + Vector3(0.05 * sx, 0, -0.42), Vector3(0.04, 0.35, 0.03), lava, Vector3(0, 0, 25 * sx * (1 if k % 2 else -1)))
				# kısa, kalın bacaklar + ayak kayası
				var hp = Vector3(0.55 * sx, 1.35, 0.1)
				var kn = hp + Vector3(0.12 * sx, -0.65, -0.1)
				LazyFx.g("Loft").tube(b, [hp, kn, Vector3(0.7 * sx, 0.25, 0.05)], [0.5, 0.42, 0.45], st2, 16, 3, true, true, rock)
				b.add("boulder", Vector3(0.72 * sx, 0.18, -0.12), Vector3(0.85, 0.4, 1.05), st2.darkened(0.1), Vector3.ZERO, 8)
				b.add("boulder", kn + Vector3(0, 0, -0.3), Vector3(0.5, 0.45, 0.35), st, Vector3.ZERO, 9)   # diz kayası
			# göğüs: büyük plaka + ortada parlayan chakra çekirdeği ve ondan yayılan çatlaklar
			b.add("boulder", Vector3(0, 2.75, -0.72), Vector3(1.35, 1.0, 0.55), st, Vector3(-8, 0, 0), 10)
			b.add("sphere", Vector3(0, 2.7, -0.98), Vector3(0.36, 0.36, 0.14), lava.lightened(0.2), Vector3.ZERO, 12)
			for k in 6:
				var a = k * TAU / 6.0 + 0.3
				b.add("box", Vector3(cos(a) * 0.42, 2.7 + sin(a) * 0.36, -0.99), Vector3(0.34, 0.035, 0.03), lava, Vector3(0, 0, rad_to_deg(a)))
			b.add("boulder", Vector3(0, 1.75, -0.6), Vector3(0.9, 0.5, 0.35), st2, Vector3.ZERO, 11)   # karın plakası
			# sırt: yosun örtüsü + sırt dikitleri
			b.add("sphere", Vector3(0, 3.3, 0.55), Vector3(1.6, 0.5, 0.9), mo, Vector3(25, 0, 0), 12)
			for k in 5:
				b.add("cone", Vector3((k - 2) * 0.32, 3.35 - absf(k - 2) * 0.12, 0.65 - absf(k - 2) * 0.05), Vector3(0.22, 0.6 - absf(k - 2) * 0.1, 0.22), dk, Vector3(35, 0, (k - 2) * -10), 6)
			for k in 7:
				b.add("sphere", Vector3(randf_range(-1.0, 1.0), randf_range(2.2, 3.4), randf_range(0.3, 0.75)), Vector3(0.25, 0.12, 0.2), mo.lightened(0.1), Vector3.ZERO, 6)
		"beetle":
			# dev parazit kınkanatlı (Kidaichū): ortadan ayrılan parlak kanat kınları, iri çatallı boynuz, segmentli altı bacak, antenler
			var sh = Color(0.1, 0.13, 0.09)
			var hi = Color(0.32, 0.42, 0.24)
			var dk = Color(0.05, 0.05, 0.04)
			var shell = func(_t: float, a: float, d: Vector3) -> Color:
				return hi if d.y > 0.75 else (sh if d.y > -0.2 else dk)
			for sx in [-1.0, 1.0]:   # iki ayrı kanat kını, aralarında yarık
				LazyFx.g("Loft").tube(b, [Vector3(0.2 * sx, 0.55, 0.85), Vector3(0.28 * sx, 0.7, 0.35), Vector3(0.27 * sx, 0.7, -0.15), Vector3(0.18 * sx, 0.6, -0.4)], [Vector2(0.24, 0.24), Vector2(0.3, 0.3), Vector2(0.3, 0.3), Vector2(0.22, 0.2)], sh, 14, 3, true, true, shell)
			b.add("box", Vector3(0, 0.88, 0.2), Vector3(0.03, 0.04, 1.2), dk)   # orta yarık
			LazyFx.g("Loft").tube(b, [Vector3(0, 0.5, -0.4), Vector3(0, 0.55, -0.62), Vector3(0, 0.52, -0.8)], [Vector2(0.4, 0.28), Vector2(0.38, 0.27), Vector2(0.28, 0.22)], sh, 14, 2, true, true, shell)   # göğüs kalkanı
			LazyFx.g("Loft").tube(b, [Vector3(0, 0.45, -0.8), Vector3(0, 0.42, -1.0)], [Vector2(0.24, 0.18), Vector2(0.2, 0.15)], dk, 12, 1)   # baş
			# çatallı boynuz
			LazyFx.g("Loft").tube(b, [Vector3(0, 0.5, -1.0), Vector3(0, 0.75, -1.35), Vector3(0, 1.05, -1.45)], [0.08, 0.06, 0.035], sh, 8, 3, true, false)
			for sx in [-1.0, 1.0]:
				b.add("cone", Vector3(0.08 * sx, 1.12, -1.45), Vector3(0.035, 0.18, 0.035), sh, Vector3(0, 0, -35 * sx), 5)
				b.add("sphere", Vector3(0.16 * sx, 0.48, -0.98), Vector3(0.07, 0.06, 0.05), Color(0.95, 0.3, 0.1), Vector3.ZERO, 6)   # göz
				LazyFx.g("Loft").tube(b, [Vector3(0.1 * sx, 0.5, -1.02), Vector3(0.22 * sx, 0.62, -1.25), Vector3(0.32 * sx, 0.6, -1.4)], [0.015, 0.012, 0.008], dk, 5, 2, true, false)   # anten
				b.add("cone", Vector3(0.12 * sx, 0.32, -1.06), Vector3(0.04, 0.16, 0.04), dk, Vector3(-60, 0, 25 * sx), 4)   # kıskaç
				for fz in [-0.6, -0.25, 0.15]:   # segmentli bacaklar (yukarı kıvrık diz)
					var hip = Vector3(0.28 * sx, 0.42, fz)
					var knee = hip + Vector3(0.32 * sx, 0.22, fz * 0.15)
					var foot = Vector3(0.75 * sx, 0.02, fz + fz * 0.25)
					LazyFx.g("Loft").tube(b, [hip, knee], [0.045, 0.035], dk, 6, 1)
					LazyFx.g("Loft").tube(b, [knee, foot], [0.035, 0.015], dk, 6, 1)
					b.add("sphere", knee, Vector3.ONE * 0.06, sh, Vector3.ZERO, 6)
		"bee":
			# dev eşek arısı: tüylü toraks, ince bel, sarı-siyah çizgili sivri karın, iğne, iri bileşik gözler, damarlı yarı saydam kanatlar
			var y = Color(0.98, 0.78, 0.12)
			var k = Color(0.08, 0.06, 0.05)
			LazyFx.g("Loft").tube(b, [Vector3(0, 0, -0.68), Vector3(0, 0.02, -0.5)], [Vector2(0.2, 0.18), Vector2(0.18, 0.17)], k, 12, 1)   # baş
			for sx in [-1.0, 1.0]:
				b.add("sphere", Vector3(0.14 * sx, 0.04, -0.62), Vector3(0.13, 0.17, 0.14), Color(0.55, 0.1, 0.06), Vector3(0, 0, -10 * sx), 8)   # bileşik göz
				LazyFx.g("Loft").tube(b, [Vector3(0.05 * sx, 0.14, -0.74), Vector3(0.12 * sx, 0.35, -0.88), Vector3(0.2 * sx, 0.42, -0.95)], [0.014, 0.012, 0.01], k, 5, 2, true, false)   # anten
				b.add("cone", Vector3(0.06 * sx, -0.12, -0.78), Vector3(0.03, 0.1, 0.03), y.darkened(0.3), Vector3(-30, 0, 20 * sx), 4)   # çene
			b.add_grad("sphere", Vector3(0, 0.03, -0.25), Vector3(0.42, 0.4, 0.46), y.darkened(0.25), k, Vector3.ZERO, 12)   # tüylü toraks
			b.add("cyl", Vector3(0, 0, 0.02), Vector3(0.1, 0.12, 0.1), k, Vector3(90, 0, 0), 8)   # ince bel
			var bands = 6
			for i in bands:
				var t = float(i) / (bands - 1)
				var r = lerpf(0.26, 0.07, t * t)
				b.add("sphere", Vector3(0, -0.04 - t * 0.12, 0.2 + t * 0.68), Vector3(r * 1.9, r * 1.8, 0.24), y if i % 2 == 0 else k, Vector3(-12, 0, 0), 10)
			b.add("cone", Vector3(0, -0.2, 1.02), Vector3(0.04, 0.3, 0.04), k, Vector3(100, 0, 0), 5)   # iğne
			for sx in [-1.0, 1.0]:
				for wi in 2:   # ön ve arka kanat çifti
					var wl = 0.85 - wi * 0.25
					b.add("box", Vector3((0.15 + wl * 0.5) * sx, 0.22 - wi * 0.02, -0.25 + wi * 0.22), Vector3(wl, 0.012, 0.3 - wi * 0.06), Color(0.82, 0.92, 1.0), Vector3(0, (8 + wi * 14) * sx, 12 * sx))
					b.add("box", Vector3((0.15 + wl * 0.5) * sx, 0.23 - wi * 0.02, -0.25 + wi * 0.22), Vector3(wl * 0.9, 0.014, 0.012), Color(0.35, 0.3, 0.25), Vector3(0, (8 + wi * 14) * sx, 12 * sx))   # damar
				for fz in [-0.35, -0.2, -0.05]:
					LazyFx.g("Loft").tube(b, [Vector3(0.12 * sx, -0.12, fz), Vector3(0.22 * sx, -0.3, fz + 0.05), Vector3(0.2 * sx, -0.5, fz + 0.15)], [0.025, 0.02, 0.012], k, 5, 2, true, false)
	return b.build(LazyFx.g("Props").toon())


func _appear() -> void:
	if kendi:
		return
	if kind == "puppet":   # katlı kukla telle çekilip açılır; duman topu yok
		KL.belir(PathJutsu.get_pinst(), kukla, 0.24)
		KL.ses(global_position, 1.0)
		return
	if kind == "clam":   # istiridye kendi yatay buharıyla açılır (YangV2), duman topu yok
		return
	var p = global_position + Vector3.UP * height * 0.5
	match kind:
		"ink":
			FX.burst(p, {"amount": 26, "life": 0.6, "size": 0.7, "vmin": 2, "vmax": 6, "add": false, "colors": [Color(0.05, 0.05, 0.08), Color(0.05, 0.05, 0.08, 0)]})
			VFX.shockwave(global_position + Vector3.UP * 0.05, Color(0.1, 0.1, 0.12), 5.0, 0.35, false)
		"golem":
			VFX.cracks(global_position, 5.0)
			FX.impact(global_position, Color(0.6, 0.5, 0.4), 1.6)
			if Game.world:
				Game.world.env.add_shake(0.8)
		"bee":
			pass   # çağrının kendi sürüsü bedene toplanır
		_:
			FX.smoke_puff(p, 1.2, 16)
			VFX.shockwave(global_position + Vector3.UP * 0.05, Color(0.5, 0.85, 1.0), 4.0, 0.3, false)
	vis.scale = Vector3.ONE * 0.2
	var tw = create_tween()
	tw.tween_property(vis, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func is_dead() -> bool:
	return dead


func face_dir() -> Vector3:
	return Vector3(-sin(facing), 0, -cos(facing))


func apply_status(_n: String, _d: float) -> void:
	pass


## yapı / kukla durum almaz (alev yayılması, uyutma iğnesi "uyudu mu" diye sorar)
func has_status(_n: String) -> bool:
	return false


func take_hit(info: Dictionary) -> void:
	if dead:
		return
	var d: float = info.get("dmg", 5.0)
	Combat.note_jutsu_dmg(info.get("attacker"), info, d)
	# kanon: böcekler (Kamizuru arıları, Aburame böcekleri) ateşte yanar
	if kind in ["bee", "beetle"] and String(info.get("element", "")) in ["katon", "yoton", "enton"]:
		d *= 3.0
		Combat.popup_text(global_position + Vector3.UP * (height + 0.6), "Yanıyor!", Color(1, 0.55, 0.2))
	# kanon (Shino–Kankurō): kikaichū kuklanın chakra iplerini yer — kukla 4 sn çöker
	if kind == "puppet" and info.get("kikai", false):
		limp_t = 4.0
		Combat.popup_text(global_position + Vector3.UP * (height + 0.6), "Böcekler ipleri yedi!", Color(0.7, 0.85, 1.0))
	# kanon: kesici darbe kuklanın chakra iplerini koparabilir — kukla 3 sn çöker
	if kind == "puppet" and info.get("blade", false) and randf() < 0.5:
		limp_t = 3.0
		Combat.popup_text(global_position + Vector3.UP * (height + 0.6), "İpler koptu!", Color(0.7, 0.85, 1.0))
	hp -= d
	Combat.damage_number(global_position + Vector3.UP * (height + 0.3), d, Color(1, 0.6, 0.5))
	if hp <= 0.0:
		vanish()


## Kikaichū kuklacıya isabet etti: ipler boyunca yürüyen böcekler sahibinin bütün kuklalarının iplerini yer (oyuncu/düşman aynı)
static func eat_strings(owner: Node3D) -> void:
	if owner == null or not is_instance_valid(owner):
		return
	var n = 0
	for cc in owner.get_tree().get_nodes_in_group("clan_construct"):
		if cc is ClanConstruct and cc.kind == "puppet" and cc.owner_f == owner and not cc.dead:
			cc.limp_t = 4.0
			n += 1
	if n > 0:
		Combat.popup_text(owner.global_position + Vector3.UP * 2.3, "Böcekler chakra iplerini yedi!", Color(0.7, 0.85, 1.0))


func vanish() -> void:
	if dead:
		return
	dead = true
	if kind == "puppet":
		_drive_puppeteer(false)
	if kendi:
		if olay.is_valid():
			olay.call("git", null)
		queue_free()
		return
	var p = global_position + Vector3.UP * height * 0.5
	match kind:
		"ink":   # mürekkep birikintisine dağılır
			FX.burst(p, {"amount": 30, "life": 0.7, "size": 0.8, "vmin": 2, "vmax": 7, "add": false, "colors": [Color(0.04, 0.04, 0.06), Color(0.04, 0.04, 0.06, 0)]})
		"golem":
			FX.impact(p, Color(0.55, 0.5, 0.42), 1.8)
			FX.smoke_puff(p, 2.0, 18)
		"puppet":
			if is_instance_valid(kukla) and is_inside_tree():   # ipler boşalır: eklemler düşer, kukla söner
				var gt := kukla.global_transform
				vis.remove_child(kukla)
				get_tree().current_scene.add_child(kukla)
				kukla.global_transform = gt
				KL.kiymik(PathJutsu.get_pinst(), p, 7, 3.4)
				KL.git(PathJutsu.get_pinst(), kukla)
		_:
			FX.smoke_puff(p, 0.6, 8)
	queue_free()


func _process(_dt: float) -> void:
	if kind == "puppet" and not dead:
		_update_threads()   # çizim karesinde: fizik karesinde çizilince ip koşan elin gerisinde kalıyordu


func _physics_process(dt: float) -> void:
	if Game.paused or dead:
		return
	life -= dt
	cd -= dt
	if life <= 0.0 or owner_f == null or not is_instance_valid(owner_f):
		vanish()
		return
	if kind == "clam":   # yerinde durur, yalnız yerçekimi
		velocity = Vector3(0, velocity.y - 30.0 * dt, 0)
		move_and_slide()
		return
	# kanon: kukla kuklacının chakra ipleriyle yürür — ip menzili (30 m) aşılır, ipler koparsa ya da kuklacı
	# sersemler/bağlanır/tenketsusu kapanırsa kukla yere çöker (oyuncu ve düşman kuklacı aynı)
	if kind == "puppet":
		limp_t = maxf(0.0, limp_t - dt)
		var od = owner_f.global_position.distance_to(global_position)
		var lost = limp_t > 0.0 or od > 30.0 or (owner_f.has_method("has_status") and (owner_f.has_status("stun") or owner_f.has_status("bind") or owner_f.has_status("sealed")))
		if lost:
			velocity.x = 0.0
			velocity.z = 0.0
			velocity.y -= 30.0 * dt
			move_and_slide()
			var gl = Game.ground_height(global_position.x, global_position.z)
			if global_position.y < gl:
				global_position.y = gl
			vis.rotation.z = lerpf(vis.rotation.z, 1.3, minf(1.0, dt * 8.0))   # yere yığılır
			vis.position.y = lerpf(vis.position.y, -0.3, minf(1.0, dt * 8.0))
			if is_instance_valid(kukla) and not cokuk:
				cokuk = true
				KL.poz(kukla, KL.KATLI, 0.2, 0.03)
			for th in threads:
				if is_instance_valid(th):
					th.visible = false
			_drive_puppeteer(false)
			return
		if cokuk:
			cokuk = false
			KL.poz(kukla, KL.DUR, 0.18, 0.05)
		for th in threads:
			if is_instance_valid(th):
				th.visible = true
		_drive_puppeteer(true)
	if tgt == null or not is_instance_valid(tgt) or tgt.is_dead() or String(str(tgt.get("team"))) == "dummy":
		tgt = _hedef_sec()
	var wish = Vector3.ZERO
	var reach = radius + (2.2 if kind == "golem" else 1.0)
	if lunge_t > 0.0:
		lunge_t -= dt
		wish = face_dir() * speed * 2.2
	elif tgt:
		var v = tgt.global_position - global_position
		v.y = 0
		var d = v.length() - tgt.radius - radius
		facing = atan2(-v.x, -v.z)
		if d > reach:
			wish = v.normalized() * speed
		elif cd <= 0.0:
			_attack(v.normalized())
	else:
		var side = owner_f.global_transform.basis.x
		var home = owner_f.global_position + side * (2.2 + slot * 1.6) * (1.0 if slot % 2 == 0 else -1.0)
		var v = home - global_position
		v.y = 0
		if v.length() > 2.0:
			wish = v.normalized() * minf(speed, v.length() * 3.0)
			facing = atan2(-v.x, -v.z)
	velocity.x = wish.x
	velocity.z = wish.z
	if kind == "bee":
		var gy = Game.ayak_yeri(global_position) + 2.3 + sin(Time.get_ticks_msec() * 0.006 + slot) * 0.3
		velocity.y = (gy - global_position.y) * 6.0
	else:
		velocity.y -= 30.0 * dt
	move_and_slide()
	if kind != "bee":
		var g = Game.ground_height(global_position.x, global_position.z)
		if global_position.y < g:
			global_position.y = g
			velocity.y = 0
	vis.rotation.y = facing
	# yürüyüş/kanat titreşimi
	var tm = Time.get_ticks_msec() * 0.001
	match kind:
		"golem":
			pass   # yürüyüş GolemV2'nin eklemlerinde
		"bee":
			vis.position.y = sin(tm * 30.0) * 0.03
		"puppet":
			vis.rotation.z = sin(tm * 9.0) * 0.08   # ipe asılı sallanma
			vis.position.y = 0.1 + sin(tm * 4.0) * 0.06
			if is_instance_valid(kukla):
				KL.salin(kukla, tm + slot * 1.7, clampf(wish.length() / speed, 0.0, 1.0), dt)
		_:
			vis.position.y = absf(sin(tm * 12.0)) * 0.14 if wish.length() > 1.0 and not kendi else 0.0


func _attack(dir: Vector3) -> void:
	var pt = global_position + Vector3.UP * height * 0.45 + dir * (radius + 0.9)
	match kind:
		"golem":
			# iki yumruğunu yere indirir: şok dalgası + çatlaklar
			cd = 1.8
			var at = global_position + dir * (radius + 1.6)
			get_tree().create_timer(0.35).timeout.connect(func():
				if dead:
					return
				if olay.is_valid():
					olay.call("vurus", at)
				Combat.hit_sphere(self, at + Vector3.UP * 0.8, 3.2, {"dmg": dmg, "knock": 12.0, "launch": 7.0, "kind": "heavy", "element": "doton", "hitstop": 0.06})
				Sfx.play("boom", at, 0.7)
				if Game.world:
					Game.world.env.add_shake(0.5))
			if olay.is_valid():
				olay.call("hamle", null)
		"bee":
			# dalış + iğne: zehir (yanma gibi sürekli hasar) ve yavaşlatma
			cd = 1.1
			lunge_t = 0.18
			if is_instance_valid(ari):
				LazyFx.g("KamizuruV2").sok(ari, 0.08)   # karın belden öne kıvrılır, iğne dalış eksenine gelir
			if not Combat.hit_sphere(self, pt, 1.0, {"dmg": dmg, "knock": 2.0, "kind": "light", "burn": 2.5}).is_empty():
				LazyFx.g("KamizuruV2")._sokum(PathJutsu.get_pinst(), pt)
		"ink", "beetle":
			cd = 0.9
			var iri := maxf(1.0, radius / 0.7)   # dev beden: yumruk durduğu yerden hedefe yetişir, atılışı hedefi aşmaz
			lunge_t = 0.22 if iri < 1.2 else 0.04
			var deg := not Combat.hit_sphere(self, pt, 1.2 * iri, {"dmg": dmg, "knock": 5.0, "kind": "light"}).is_empty()
			if kendi:
				if olay.is_valid():
					olay.call("vurus", pt if deg else null)
				if deg:
					Sfx.play("punch", pt, 1.2, 0.6)
			elif deg:
				FX.burst(pt, {"amount": 10, "life": 0.4, "size": 0.45, "vmin": 2, "vmax": 5, "add": false, "colors": [Color(0.04, 0.04, 0.06), Color(0.04, 0.04, 0.06, 0)]})
				Sfx.play("punch", pt, 1.2, 0.6)
		_:
			# kukla: bıçaklı kollarla çift kesik, arada zehirli senbon yaylımı
			cd = 0.8
			lunge_t = 0.15
			pluck = 1.0   # kuklacı parmaklarını sertçe çeker: ipler gerilip titrer
			var ovp = _owner_overlay()
			if ovp != null:
				ovp.pup_pull = 1.0
			var got = Combat.hit_sphere(self, pt, 1.2, {"dmg": dmg, "knock": 4.0, "kind": "light", "burn": 1.5})
			if is_instance_valid(kukla):
				LazyFx.g("ShiroganeV2").kes(PathJutsu.get_pinst(), self, kukla, not got.is_empty())
			if not got.is_empty():
				Sfx.play("slash", pt, 1.1, 0.6)
			if randf() < 0.3 and tgt:
				for i in 5:
					var a = (i - 2) * 0.12
					var dd = dir.rotated(Vector3.UP, a)
					var pr = Projectile.new()
					pr.shooter = self
					pr.vel = dd * 34.0
					pr.info = {"dmg": dmg * 0.3, "knock": 1.0, "kind": "light", "burn": 2.0}
					pr.life = 1.2
					pr.add_child(LazyFx.g("JutsuEngine").shape_mesh("needles", Color(0.6, 1.0, 0.45), 0.35, ""))
					get_tree().current_scene.add_child(pr)
					pr.global_position = global_position + Vector3.UP * 1.3 + dd * 0.6
					pr.look_at(pr.global_position + dd, Vector3.UP)


## Kuklacının poz katmanı (oyuncu ve yapay zekâ aynı model sistemi)
func _owner_overlay():
	if owner_f == null or not is_instance_valid(owner_f):
		return null
	var md = owner_f.get("model")
	if md == null or not is_instance_valid(md):
		return null
	return md.get("overlay")


## Kukla yönetilirken kuklacı kollarını öne kaldırır, parmakları iplerle oynar; son kukla düşünce / ipler kopunca eller iner
func _drive_puppeteer(on: bool) -> void:
	var ov = _owner_overlay()
	if ov == null:
		return
	if on:
		ov.set_pose("puppeteer", 1.0)
		return
	for cc in get_tree().get_nodes_in_group("clan_construct"):
		if cc != self and cc is ClanConstruct and cc.kind == "puppet" and cc.owner_f == owner_f and not cc.dead and cc.limp_t <= 0.0:
			return
	ov.set_pose("puppeteer", 0.0)


## Kukla iplerinin kendi gölgelendiricisi: ortası parlak ince çekirdek, kenara doğru sönen mavi ışıma, ip boyunca akan titrek parıltı
static var _smat: ShaderMaterial = null
static func _string_mat() -> ShaderMaterial:
	if _smat != null:
		return _smat
	var sh := Shader.new()
	sh.code = Game.sh("""shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 core_col = vec3(0.86, 0.97, 1.0);
uniform vec3 glow_col = vec3(0.28, 0.62, 1.0);
void fragment() {
	float x = abs(UV.x * 2.0 - 1.0);
	float core = pow(clamp(1.0 - x * 2.6, 0.0, 1.0), 1.5);
	float glow = pow(1.0 - x, 3.0) * 0.55;
	float run = 0.72 + 0.28 * sin(UV.y * 34.0 - TIME * 9.0 + COLOR.r * 20.0);
	float fade = smoothstep(0.0, 0.04, UV.y) * smoothstep(1.0, 0.96, UV.y);
	ALBEDO = (core_col * core + glow_col * glow) * run;
	ALPHA = clamp((core + glow) * run * fade * COLOR.a, 0.0, 1.0);
}
""")
	_smat = ShaderMaterial.new()
	_smat.shader = sh
	return _smat


## Kuklanın ip bağlantı noktaları (model uzayı, yüz -Z): baş tepesi, iki ön el, iki omuz, ikinci sıra eller, sırt
const PUP_ATT := ["bas", "elR0", "ustL0", "elL0", "ustR0", "onR1", "onL1", "govde"]
const FING := ["Thumb", "Index", "Middle", "Ring", "Little"]
var pluck := 0.0      # saldırı emri: ipler gerilip titrer
var _tense := 0.0


## Kuklacının parmak uçları (dünya): sağ el 0-4, sol el 5-9 (başparmak..serçe). Modelsizse elin yaklaşık yeri.
static func fingertips(o: Node3D) -> Array:
	var out := []
	var md = o.get("model")
	var sk: Skeleton3D = md.skel if md != null and is_instance_valid(md) and md.get("skel") != null else null
	# ekrana giden son duruştaki uçlar: kollar kukla duruşuyla (iskelet katmanı) kalkıyor, dışarıdan okunan kemik katmansız animasyon
	# yerini veriyordu -> ipler sarkan elin yerinden çıkıyordu (2026-12-31 kullanıcı: "ipler ele denk gelmiyor")
	if sk != null and sk.is_inside_tree():
		if not sk.has_meta("uc_son"):
			sk.set_meta("uc_son", {"t": 0, "p": []})
			sk.skeleton_updated.connect(_uc_al.bind(sk, float(md.scale.y)))
		var us: Dictionary = sk.get_meta("uc_son")
		us["t"] = Time.get_ticks_msec()
		if (us["p"] as Array).size() == 10:
			var sx: Transform3D = sk.global_transform if Engine.is_in_physics_frame() else sk.get_global_transform_interpolated()
			for q in us["p"]:
				out.append(sx * (q as Vector3))
			return out
	for sd in ["Right", "Left"]:
		for f in FING:
			var p := Vector3.INF
			if sk != null:
				var bi := sk.find_bone(sd + f + "Distal")
				if bi >= 0:
					var gp := sk.global_transform * sk.get_bone_global_pose(bi)
					p = gp.origin + gp.basis.y.normalized() * 0.022 * md.scale.y
			if p == Vector3.INF:
				var sx := -1.0 if sd == "Right" else 1.0
				p = o.global_position + Vector3.UP * 1.25 + o.global_transform.basis.x * 0.3 * sx * -1.0 - o.global_transform.basis.z * 0.4
			out.append(p)
	return out


## iskelet güncellenince (duruş katmanları uygulanmışken) parmak uçları iskelet uzayında; 2 sn kimse sormazsa hesaplanmaz
static func _uc_al(sk: Skeleton3D, _olc: float) -> void:
	var us: Dictionary = sk.get_meta("uc_son")
	if Time.get_ticks_msec() - int(us["t"]) > 2000:
		us["p"] = []
		return
	var o := []
	var k := 0.022 / maxf(0.01, sk.global_basis.get_scale().y) * _olc
	for sd in ["Right", "Left"]:
		for f in FING:
			var bi := sk.find_bone(sd + f + "Distal")
			if bi < 0:
				us["p"] = []
				return
			var g := sk.get_bone_global_pose(bi)
			o.append(g.origin + g.basis.y.normalized() * k)
	us["p"] = o


## Bu kuklanın ipleri hangi parmaklardan çıkar (kanon: tek kukla iki elden beş ip; iki kukla el başına bir kukla;
## daha çoğu on parmağa paylaştırılır — Chikamatsu'nun on kuklası parmak başına bir kukla)
func _my_fingers() -> Array:
	var mine := []
	for cc in get_tree().get_nodes_in_group("clan_construct"):
		if cc is ClanConstruct and cc.kind == "puppet" and cc.owner_f == owner_f and not cc.dead:
			mine.append(cc)
	mine.sort_custom(func(a, b): return a.slot < b.slot)
	var n := mine.size()
	var idx := mine.find(self)
	if n <= 1:
		return [1, 2, 3, 6, 7]   # sağ işaret/orta/yüzük + sol işaret/orta
	if n == 2:
		return [0, 1, 2, 3, 4] if idx == 0 else [5, 6, 7, 8, 9]
	var per := maxi(1, 10 / n)
	var out := []
	for k in per:
		out.append((idx * per + k) % 10)
	return out


## Kukla: sahibinin parmak uçlarından kuklanın eklemlerine chakra iplikleri. Kamera yüzlü ince şerit; yük altında hafif
## sarkar, saldırı emrinde gerilir ve titreşir (pluck), uzadıkça incelir.
func _update_threads() -> void:
	if threads.is_empty():
		return
	var th: MeshInstance3D = threads[0]
	var im: ImmediateMesh = th.mesh
	im.clear_surfaces()
	var cam := get_viewport().get_camera_3d()
	if cam == null or not is_instance_valid(owner_f):
		return
	var dt := get_process_delta_time()
	pluck = maxf(0.0, pluck - dt * 2.2)
	_tense = lerpf(_tense, 1.0 if (lunge_t > 0.0 or pluck > 0.3) else 0.0, minf(1.0, dt * 10.0))
	var tips := fingertips(owner_f)
	var fl := _my_fingers()
	var xf: Transform3D = vis.get_global_transform_interpolated()
	var tm := Time.get_ticks_msec() * 0.001
	var cp := cam.global_position
	var vb := []   # [konum, uv, renk]
	for k in fl.size():
		var a: Vector3 = tips[int(fl[k]) % tips.size()]
		var bn: Node3D = KL.p(kukla, PUP_ATT[k % PUP_ATT.size()])
		var b: Vector3 = bn.get_global_transform_interpolated().origin if bn != null else xf.origin + Vector3.UP
		var L := a.distance_to(b)
		if L < 0.05 or L > 60.0:
			continue
		var sag := clampf(L * 0.035, 0.02, 0.6) * (1.0 - 0.85 * _tense)
		var dirv := (b - a) / L
		var side0 := dirv.cross(Vector3.UP)
		if side0.length() < 0.01:
			side0 = Vector3.RIGHT
		side0 = side0.normalized()
		var amp := 0.06 * pluck * pluck * clampf(L / 6.0, 0.4, 1.5)
		var ph := float(k) * 1.7 + float(slot) * 2.3
		var segs := 16
		var w0 := clampf(0.006 + L * 0.0006, 0.006, 0.02)   # uzakta görünür kalsın
		var prev := Vector3.ZERO
		var pts := []
		for j in segs + 1:
			var t := float(j) / segs
			var p := a.lerp(b, t)
			var bow := 4.0 * t * (1.0 - t)
			p += Vector3.DOWN * sag * bow
			p += side0 * (amp * sin(t * PI * 3.0) * sin(tm * 38.0 + ph) + 0.004 * sin(tm * 5.0 + ph + t * 9.0) * bow)
			pts.append(p)
		for j in segs:
			var p0: Vector3 = pts[j]
			var p1: Vector3 = pts[j + 1]
			var sd := (p1 - p0).cross(cp - (p0 + p1) * 0.5)
			if sd.length() < 1e-6:
				continue
			sd = sd.normalized()
			var wa := w0 * maxf(1.0, p0.distance_to(cp) * 0.06)
			var wb := w0 * maxf(1.0, p1.distance_to(cp) * 0.06)
			var v0 := float(j) / segs
			var v1 := float(j + 1) / segs
			var col := Color(fposmod(ph * 0.13, 1.0), 0, 0, 0.9)
			for q in [[p0 - sd * wa, 0.0, v0], [p0 + sd * wa, 1.0, v0], [p1 + sd * wb, 1.0, v1], [p0 - sd * wa, 0.0, v0], [p1 + sd * wb, 1.0, v1], [p1 - sd * wb, 0.0, v1]]:
				vb.append([q[0], Vector2(q[1], q[2]), col])
	if vb.is_empty():
		return
	im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for e in vb:
		im.surface_set_color(e[2])
		im.surface_set_uv(e[1])
		im.surface_add_vertex(e[0])
	im.surface_end()
	th.global_transform = Transform3D.IDENTITY
