extends RefCounted
## Issai Kaiku v2 (Katon rehberi ek kart 71, palet P). ANA BİÇİM MOKUTON: yerden kalkan dört ahşap büst, kıymıklar, yer yarıkları ve
## kömürleşme Mokuton kitaplığından eskisiyle aynen. Yeni olan yalnız ateş tarafı (bu tekniğin kendi Blender modelleri):
## büst gövdelerinin kabuk aralıklarında aşağıdan yukarı yürüyen kor damarları, üst dalların arasından çıkan ayrı turuncu diller,
## ağızlardan alev selleri, alanı süpüren alçak alev yelpazesi ve her yarıktan yükselen ateş damarı. Ateş sönerken büstler kömürleşmiş kalır.
## Oynanış eskisiyle birebir (mokuton_fx_a.issai_kaiku): meşguliyet 1.6, 0.2 sn salınım, 22 yarık (0.25 + k × 0.05 sn; 4 + k × 1.5 m,
## yana ±6 m), her yarıkta çatlak zemin 2.5 m 6 sn ve 2.6 m içindekilere 0.35 (knock 6, launch 8, yanma 2), alan vuruşu 34 m / 50° / 5 m
## 2.6 (knock 18, launch 5, yanma 4), sarsıntı 1.6.
## Görsel: plan/blender/katon/v2/issai_kaiku.py → data/fx_issai_kaiku.bin. Ateş hareketi her karede (60+ FPS).

const ID := "issai_kaiku"
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const ML = preload("res://scripts/combat/fx/lib/mokuton_lib.gd")
## kabuk aralığı koru: koyu kömürden akkor sarıya (ahşabın içinde yanan damar)
const KOR := ["FFE9A0", "FFC040", "FF8A1E", "E8501A", "8A2A12", "3A140C"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	var MA = LazyFx.g("MokutonFXA")
	pj.busy(c, 1.6)
	var d = pj.fwd(c, t)
	var side = d.cross(Vector3.UP)
	var at = c.global_position
	var bust: Dictionary = MA._clone_bust()
	var mouths: Array = []
	var uzak := O.kamera_uzak(at)
	# --- Mokuton biçimi (eskisiyle aynen): dört büst yerden kalkar, kıymık saçar, sonra kömürleşip geri çekilir
	for s in [-3.4, -2.1, 2.1, 3.4]:
		var base = pj.gp(at + side * s + d * 0.3)
		var mi = ML.inst(pj, bust["mesh"], base, {"ow": 0.035, "shadow": true, "seed": s * 3.0})
		mi.global_basis = Basis.looking_at(d, Vector3.UP).scaled(Vector3.ONE * 1.2)
		ML.life(mi, float(bust["len"]), 0.3, 1.5, 0.5)
		ML.wither_to(mi, 0.0, 0.95, 0.6, 1.25)
		mouths.append(base + mi.global_basis * (bust["mouth"] as Vector3))
		ML.chips(pj, base + Vector3.UP * 0.3, 8, 6.0, {"col": ML.soil_col(base), "size": 0.3})
		if not v.is_empty():
			_kabuk(v, mi, absf(s) < 3.0, uzak)
	Sfx.play("th_wood", at, 0.7, 0.9)   # kalın lif kırılması
	if not v.is_empty():
		var bl := Node3D.new()
		O.sahne().add_child(bl)
		bl.global_position = at + Vector3.UP * 2.9 + d * 0.5
		var l0 := O.isik(bl, 1.5, 4.0)
		O.surec(bl, 0.6, func(x: float):
			if l0:
				l0.light_energy = 1.5 * (1.0 - x / 0.6))
	pj.after(0.2, func():
		var c_l1: Node3D = __cw.get_ref()
		if not pj.live(c_l1):
			return
		pj.anim(c_l1, "push", 1.4)
		if not v.is_empty():
			for j in mouths.size():
				var sg = -1.0 if j < 2 else 1.0
				var dirv = (d + side * sg * 0.08 - Vector3.UP * 0.05).normalized()
				_akim(v, mouths[j], dirv, uzak)
			_dalga(v, pj, at, d, uzak)
		for k in 22:
			pj.after(0.25 + k * 0.05, func():
				var c_l2: Node3D = __cw.get_ref()
				var q = pj.gp(at + d * (4.0 + k * 1.5) + side * randf_range(-6.0, 6.0) * (0.4 + k / 22.0))
				ML.scar(pj, q, 2.3, 6.0, {"lines": 7.0, "pit": 0.5, "glow": Color(1.0, 0.55, 0.12), "soil": Color(0.2, 0.12, 0.08), "t_open": 0.15})
				MA._crack_zone(q, 2.5, 6.0)
				if not v.is_empty():
					_damar(v, q, k, O.kamera_uzak(q))
				for e in pj.enemies_near(c_l2, q, 2.6):
					if not is_instance_valid(e) or e.is_dead():
						continue
					e.take_hit(pj.inf(c_l2, "issai_kaiku", 0.35, {"knock": 6.0, "launch": 8.0, "kind": "heavy", "element": "katon", "burn": 2.0})))
		Combat.hit_zone(c_l1, at, d, 34.0, 50.0, 5.0, pj.inf(c_l1, "issai_kaiku", 2.6, {"knock": 18.0, "launch": 5.0, "kind": "heavy", "element": "katon", "burn": 4.0}))
		pj.shake(1.6)
		Sfx.play("boom", at + d * 10.0, 0.5)
		pj.after(0.4, func():   # reçine çıtırtısı
			Sfx.play("fire", at + d * 6.0, 1.6, 0.5)))
	Sfx.play("fire", c.global_position, 0.5)


## Büstün kabuk aralıklarında kor yürür (büst büyürken aşağıdan yukarı belirir), başın arkasında dallar arasından diller;
## 1.25 sn'de büst kömürleşirken söner (geometri büstle birlikte gider)
static func _kabuk(v: Dictionary, mi: Node3D, ic: bool, uzak: float) -> void:
	var kb := O.mi(v, "kabuk", O.alev(KOR, 1.25), {"dalga": 0.0, "salinim": 0.0, "akis": 5.5, "sonum": 1.0})
	var kok := Node3D.new()
	mi.add_child(kok)
	kok.scale = Vector3.ONE / 1.2   # modeller 1.2 ölçeğe göre kuruldu; büst düğümü zaten 1.2
	kok.add_child(kb)
	var tp: MeshInstance3D = null
	if uzak < 40.0:
		tp = O.mi(v, "tepe", O.alev("F"), {"dalga": 0.02, "salinim": 0.1, "akis": 3.0, "sonum": 1.0, "kivir": 0.12})
		kok.add_child(tp)
	var l: OmniLight3D = O.isik(kok, 1.5, 4.0) if ic else null
	if l:
		l.position = Vector3(0, 3.0, 0.4)
	O.surec(kok, 1.9, func(x: float):
		var gor := clampf((x - 0.1) / 0.35, 0.0, 1.0)
		var son := clampf((x - 1.25) / 0.45, 0.0, 1.0)
		kb.set_instance_shader_parameter("sonum", maxf(1.0 - gor, son))   # köşe R = yükseklik: aşağıdan yukarı yürür
		kb.set_instance_shader_parameter("isi", 1.0 - 0.7 * son)
		if tp:
			var tg := clampf((x - 0.3) / 0.15, 0.0, 1.0)
			tp.scale = Vector3(1, 1, 1) * (0.3 + 0.7 * tg)
			tp.set_instance_shader_parameter("sonum", maxf(1.0 - tg, clampf((x - 1.15) / 0.4, 0.0, 1.0)))
		if l:
			l.light_energy = 1.5 * gor * (1.0 - son))


## Ağız alev seli: 0.15 sn'de ~14 m'ye uzanır, 1.2 sn akar, uçtan söner
static func _akim(v: Dictionary, from: Vector3, dirv: Vector3, uzak: float) -> void:
	var n := O.mi(v, "akim", O.alev("F"), {"dalga": 0.12, "salinim": 0.35, "akis": 6.0, "kivir": 0.6})
	O.sahne().add_child(n)
	n.global_position = from
	n.global_basis = Basis.looking_at(dirv, Vector3.UP)
	var kr: GPUParticles3D = null
	var __krw = O.zb(kr)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if uzak < 30.0:
		kr = O.kor(10 if uzak < 15.0 else 4, 0.5, dirv + Vector3.UP * 0.3, 20.0, 6.0, 14.0)
		__krw = O.zb(kr)
		O.sahne().add_child(kr)   # ölçekli selin çocuğu değil (köz boyu bozulmasın)
		kr.global_position = from + dirv * 6.0
		kr.get_tree().create_timer(2.4).timeout.connect(kr.queue_free)
	O.surec(n, 1.65, func(x: float):
		var kr_l0: GPUParticles3D = __krw.get_ref()
		var u := 1.0 - pow(1.0 - clampf(x / 0.15, 0.0, 1.0), 2.0)
		var son := clampf((x - 1.2) / 0.45, 0.0, 1.0)
		n.scale = Vector3(12.0 * (0.6 + 0.4 * u), 12.0 * (0.6 + 0.4 * u), 14.0 * maxf(0.02, u))
		n.set_instance_shader_parameter("ton_kay", 0.3 * (1.0 - clampf(x / 0.3, 0.0, 1.0)))
		n.set_instance_shader_parameter("isi", 1.0 - 0.6 * son)
		n.set_instance_shader_parameter("sonum", son)
		if kr_l0 and son > 0.0:
			kr_l0.emitting = false)


## Alçak alev yelpazesi: 5 m'den başlayıp yarıklarla birlikte ileri süpürür (genişler, yükselir), 1.2 sn sonra söner
static func _dalga(v: Dictionary, pj, at: Vector3, d: Vector3, uzak: float) -> void:
	var n := O.mi(v, "dalga", O.alev("F"), {"dalga": 0.08, "salinim": 0.25, "akis": 4.0, "kivir": 0.2})
	O.sahne().add_child(n)
	var bas := at + d * 5.0
	n.global_basis = Basis.looking_at(d, Vector3.UP)
	n.global_position = bas
	var l := O.isik(n, 10.0, 30.0)
	if l:
		l.position = Vector3(0, 0.6, 0)   # düğüm ölçekli (boy 3-5 m): ~2-3 m yukarıda
	O.surec(n, 1.6, func(x: float):
		var ileri := clampf(x / 1.35, 0.0, 1.0)
		var mesafe := lerpf(0.0, 28.0, ileri)
		var p := bas + d * mesafe
		p.y = pj.gp(p).y
		n.global_position = p
		var gen := 7.0 + 2.0 * (5.0 + mesafe) * tan(deg_to_rad(25.0)) * 0.9
		var boy := 3.0 + 2.0 * sin(ileri * PI)
		n.scale = Vector3(gen, boy, 6.0)
		var son := clampf((x - 1.15) / 0.45, 0.0, 1.0)
		n.set_instance_shader_parameter("isi", 1.0 - 0.6 * son)
		n.set_instance_shader_parameter("sonum", son)
		if l:
			l.light_energy = 10.0 * (1.0 - son))


## Yarıktan yükselen ateş damarı (0.8 sn)
static func _damar(v: Dictionary, q: Vector3, k: int, uzak: float) -> void:
	if uzak > 60.0 and k % 2 == 1:
		return
	var n := O.mi(v, "damar", O.alev("F"), {"dalga": 0.04, "salinim": 0.1, "akis": 3.6})
	O.sahne().add_child(n)
	n.global_position = q + Vector3.UP * 0.1
	n.rotation.y = randf() * TAU
	var boy := randf_range(1.8, 2.8)
	O.surec(n, 0.85, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.1, 0.0, 1.0), 3.0)
		var son := clampf((x - 0.35) / 0.5, 0.0, 1.0)
		n.scale = Vector3(1.6, boy * maxf(0.03, u) * (1.0 + 0.2 * son), 1.6)
		n.set_instance_shader_parameter("ton_kay", 0.35 * (1.0 - clampf(x / 0.15, 0.0, 1.0)))
		n.set_instance_shader_parameter("kivir", 0.3 * son)
		n.set_instance_shader_parameter("isi", 1.0 - 0.6 * son)
		n.set_instance_shader_parameter("sonum", son))
	if uzak < 25.0 and k % 3 == 0:
		var kk := O.kor(8, 0.5, Vector3.UP, 30.0, 3.0, 8.0, true, true)
		O.sahne().add_child(kk)
		kk.global_position = q + Vector3.UP * 0.5
		kk.get_tree().create_timer(0.8).timeout.connect(kk.queue_free)
