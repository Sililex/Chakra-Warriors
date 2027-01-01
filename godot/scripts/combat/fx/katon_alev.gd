extends RefCounted
## Blender'dan çıkan Katon kare dizilerinin oynatıcısı (görünüş içermez): her tekniğin kendi modeli assets/fx_bl/katon/<id>.glb,
## kendi akış / renk / dil ayarı data/katon_alev.json. Üretim: plan/blender/katon/grup*.py. Birim metre, ileri = -Z.

static var _veri := {}
static var _kare := {}
static var _mat := {}
static var _hale_mat: ShaderMaterial


static var _kuchi := {}
static var _su := {}
static var _ra := {}
static var _tj := {}
static var _fu := {}


static func _yukle() -> void:
	if _veri.is_empty():
		_veri = JSON.parse_string(FileAccess.get_file_as_string("res://data/katon_alev.json"))
		_kuchi = JSON.parse_string(FileAccess.get_file_as_string("res://data/kuchiyose_madde.json"))   # Kuchiyose sahneleri: plan/blender/kuchiyose/kgrup*.py
		for k in _kuchi:
			_veri[k] = _kuchi[k]
		_su = JSON.parse_string(FileAccess.get_file_as_string("res://data/suiton_madde.json"))   # Suiton: plan/blender/suiton/grup*.py, kendi su boyaları shaders/suiton
		for k in _su:
			_veri[k] = _su[k]
		if FileAccess.file_exists("res://data/raiton_madde.json"):   # Raiton: plan/blender/raiton/grup*.py, kendi şimşek boyası shaders/raiton
			_ra = JSON.parse_string(FileAccess.get_file_as_string("res://data/raiton_madde.json"))
			for k in _ra:
				_veri[k] = _ra[k]
		if FileAccess.file_exists("res://data/futon_madde.json"):   # Fūton (Storm tarzı): plan/blender/futon/grup_*.py, kendi boyası shaders/futon
			_fu = JSON.parse_string(FileAccess.get_file_as_string("res://data/futon_madde.json"))
			for k in _fu:
				_veri[k] = _fu[k]
		if FileAccess.file_exists("res://data/taijutsu_madde.json"):   # Taijutsu: plan/blender/taijutsu/grup_*.py, kendi boyası shaders/taijutsu
			_tj = JSON.parse_string(FileAccess.get_file_as_string("res://data/taijutsu_madde.json"))
			for k in _tj:
				_veri[k] = _tj[k]


## Gölgelendirici ısıtması (menü): modelin parçalarına oyundaki boyası takılır; ilk atışta madde gölgelendiricisi derlenip donmasın
## (2026-12-21 ölçüm: Haisekishō 705 ms, Suyaki 620 ms — glb kendi malzemesiyle ısınıyordu, oyundaki boya hiç)
static func isit_boya(id: String, n: Node) -> void:
	_yukle()
	if id.begins_with("gokakyu_"):   # Gōkakyū'nün kendi boyası, kor ve hale
		var g := id.substr(8)
		if KatonGokakyu.KARE.has(g):
			for m in n.find_children("*", "MeshInstance3D", true, false):
				(m as MeshInstance3D).material_override = KatonGokakyu.boya(g)
			if g == "top":
				n.add_child(KatonGokakyu._kor(4, 0.4, Vector3.UP, 30.0, 1.0, 2.0, 0.2, 0.2, false, 0.0))
		return
	if not _veri.has(id):
		return
	var ilk := ""
	for m in n.find_children("*", "MeshInstance3D", true, false):
		var k := String(m.name)
		var ad := k.left(k.rfind("_"))
		if _veri[id].has(ad):
			(m as MeshInstance3D).material_override = boya(id, ad)
			if ilk == "" and ad != "kor":
				ilk = ad
	if ilk != "":   # oyundaki gibi kurulmuş tek parça: katmanlar + hale
		n.add_child(kur(id, ilk, 1.0, {"hale": 1.0, "hale_guc": 0.2}))
	if not n.find_children("kor_*", "MeshInstance3D", true, false).is_empty():
		n.add_child(kor(id, 4, 0.4, {"bir": false}))


static func veri(id: String) -> Dictionary:
	_yukle()
	return _veri[id]


static func dizin(id: String) -> String:
	_yukle()
	if _fu.has(id):
		return "res://assets/fx_bl/futon/"
	if _su.has(id):
		return "res://assets/fx_bl/suiton/"
	if _ra.has(id):
		return "res://assets/fx_bl/raiton/"
	if _tj.has(id):
		return "res://assets/fx_bl/taijutsu/"
	return "res://assets/fx_bl/kuchiyose/" if _kuchi.has(id) else "res://assets/fx_bl/katon/"


static func yol(id: String) -> String:
	return dizin(id) + id + ".glb"


static var _ps := {}        # arka planda yüklenmiş model: id -> PackedScene
static var _sira: Array = []   # yüklenmeyi bekleyenler
static var _su_an := ""      # şu an iş parçacığında yüklenen (tek seferde tek dosya)


## Arka planda hazırla (mühür sırasında ve çubuktaki teknikler için çağrılır; ilk atışta donma olmasın).
## Tek seferde tek dosya iş parçacığında yüklenir; ana iş parçacığı yalnız bitmiş olanı alır (ilerlet).
## 2026-12-21 ölçüm: çubuktaki dokuz model aynı anda istenince oyunda 174-243 ms kareler oluyordu.
static func hazirla(id: String, once := false) -> void:
	_KV.hazirla(id, once)   # yenilenmiş teknikler: betik + şekil verisi
	if _kare.has(id) or _ps.has(id) or id == "kor" or id == _su_an:
		return
	_yukle()
	if not _veri.has(id):
		return
	if once:   # mühür başladı: sıranın başına (çubuk / düşman listesi beklesin)
		_sira.erase(id)
		_sira.push_front(id)
	elif not id in _sira:
		_sira.append(id)
	ilerlet()


## Kısa aralıkla çağrılır (oyuncunun savaş düğümü): biten yüklemeyi alır, sıradakini başlatır.
## Modelden sonra yerde kalan iz resimleri de aynı yoldan ("#" + yol) gelir (2026-12-21: ilk isabette iz resmi 20-26 ms).
static func _yp(x: String) -> String:
	return x.substr(1) if x.begins_with("#") else yol(x)


static var _tx := {}   # arka planda yüklenmiş iz resimleri (tutulur: önbellekte kalsın)


## Yükleme ekranında (oyun dünyası kurulurken) çubuktaki tekniklerin boyaları hazırlanır.
## 2026-12-21 ölçüm: oturumda bir su / ateş boyasının ilk malzemesi kurulurken gölgelendirici ana iş parçacığında 50-80 ms tutuyor
## (disk önbelleği dolu olsa da; model yüklemesi takmıyor, iş parçacığına alınınca da yine ana karede koşuyor). Oyun içinde değil burada olsun.
static func cubuk_boya(ids: Array) -> void:
	_yukle()
	for id in ids:
		if id == null or not _veri.has(String(id)):
			continue
		for ad in _veri[String(id)]:
			if ad != "kor":
				boya(String(id), ad)


const _KV := preload("res://scripts/combat/fx/katon_v2/kayit.gd")
static func ilerlet() -> void:
	_KV.ilerlet()
	if _su_an != "":
		var st := ResourceLoader.load_threaded_get_status(_yp(_su_an))
		if st == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			return
		if st == ResourceLoader.THREAD_LOAD_LOADED:
			var r = ResourceLoader.load_threaded_get(_yp(_su_an))
			if _su_an.begins_with("#"):
				_tx[_su_an] = r
			else:
				_ps[_su_an] = r
				for ad in veri(_su_an):   # boyası da (gölgelendirici yüklemesi): her yoklamada biri, atışta hepsi birden olmasın
					if ad != "kor" and not _mat.has(_su_an + "/" + ad):
						_sira.push_front("@%s/%s" % [_su_an, ad])
				for e in ["_iz.png", "_iz_kor.png"]:
					var tp: String = dizin(_su_an) + _su_an + e
					if ResourceLoader.exists(tp) and not _tx.has("#" + tp):
						_sira.push_front("#" + tp)
				if _ps.size() > 14:   # atılmamış hazır modeller birikmesin (ekran kartı belleği): çubukta olmayan en eskisi bırakılır
					var cb: Array = Game.profile.get("slots", []) if Game.profile else []
					for k in _ps.keys():
						if not k in cb:
							_ps.erase(k)
							break
		_su_an = ""
	while not _sira.is_empty() and _su_an == "":
		var id: String = _sira.pop_front()
		if id.begins_with("@"):
			var q := id.substr(1).split("/")
			if not _mat.has(id.substr(1)):
				boya(q[0], q[1])
				return
			continue
		if _kare.has(id) or _ps.has(id) or _tx.has(id):
			continue
		if ResourceLoader.has_cached(_yp(id)):
			if id.begins_with("#"):
				_tx[id] = load(_yp(id))
			else:
				_ps[id] = load(_yp(id))
			continue
		if ResourceLoader.load_threaded_request(_yp(id)) == OK:
			_su_an = id


static func kareler(id: String, ad: String) -> Array:
	if not _kare.has(id):
		var ps: PackedScene = _ps.get(id)
		if ps == null and id == _su_an:   # tam o yükleniyor: bitmesini bekle
			ps = ResourceLoader.load_threaded_get(yol(id))
			_su_an = ""
		if ps == null:
			_sira.erase(id)
			ps = load(yol(id))
		_ps.erase(id)
		var n := ps.instantiate()
		var top := {}
		for m in n.find_children("*", "MeshInstance3D", true, false):
			var k := String(m.name)
			var i := k.rfind("_")
			if not top.has(k.left(i)):
				top[k.left(i)] = []
			top[k.left(i)].append([int(k.substr(i + 1)), (m as MeshInstance3D).mesh])
		n.free()
		for k in top:
			top[k].sort_custom(func(a, b): return a[0] < b[0])
			top[k] = top[k].map(func(a): return a[1])
		_kare[id] = top
	return _kare[id][ad]


## tekniğin o parçasının gölgelendiricisi: suyun kendi boyası plan/blender/suiton/madde.py + shader_uret.py, ateşinki plan/blender/katon/madde.py
static func _golge(id: String, ad: String) -> String:
	var v: Dictionary = veri(id).get(ad, {})
	if _fu.has(id):
		return "res://shaders/futon/futon_%s.gdshader" % v.get("madde", "ark")
	if _su.has(id):
		return "res://shaders/suiton/suiton_%s.gdshader" % v.get("madde", "ejder")
	if _ra.has(id):
		return "res://shaders/raiton/raiton_%s.gdshader" % v.get("madde", "ark")
	if _tj.has(id):
		return "res://shaders/taijutsu/taijutsu_%s.gdshader" % v.get("madde", "ark")
	return "res://shaders/katon/katon_%s.gdshader" % v.get("madde", "alev")


static func boya(id: String, ad: String) -> ShaderMaterial:
	var k := id + "/" + ad
	if _mat.has(k):
		return _mat[k]
	var v: Dictionary = veri(id)[ad]
	var m := ShaderMaterial.new()
	m.shader = load(_golge(id, ad))
	m.set_shader_parameter("dil_boy", float(v["dil_boy"]))
	m.set_shader_parameter("akis", int(v.get("akis", 0)))
	for a in ["eksen", "c_beyaz", "c_sari", "c_turuncu", "c_kizil", "c_kor"]:
		if v.has(a):
			m.set_shader_parameter(a, Vector3(v[a][0], v[a][1], v[a][2]))
	for a in ["sik", "yat", "boya", "ek"]:
		if v.has(a):
			m.set_shader_parameter(a, Vector4(v[a][0], v[a][1], v[a][2], v[a][3]))
	_mat[k] = m
	return m


class Dizi extends Node3D:
	var mi := MeshInstance3D.new()
	var hepsi: Array = []
	var kl: Array = []
	var zaman: Array = []
	var sure := 1.0
	var dongu := false
	var t := 0.0
	var hiz := 1.0
	var isi := 0.0
	var yirt_bas := 0.74
	var omur := -1.0           # döngülü parça: bu kadar yaşar, sonra 'sonme' süresinde yırtılıp biter
	var sonme := 0.35
	var dogus := 0.0           # bu sürede küçükten büyür
	var boy := Vector3.ONE
	var hale: MeshInstance3D
	var hale_guc := 0.0
	var tik := Callable()      # (dizi, dt): tekniğin kendi ek hareketi

	var yol_mat: ShaderMaterial   # yol boyunca bükülen gövdenin kendi boyası

	## 24 nokta (dünya): gövde başından kuyruğa bu yola oturur; düğüm dünya merkezinde durur
	func yol_ver(p: PackedVector3Array) -> void:
		var k := boy.x
		var q := PackedVector3Array()
		var kutu := AABB(p[0], Vector3.ZERO)
		for v in p:
			q.append(v / k)
			kutu = kutu.expand(v)
		yol_mat.set_shader_parameter("yol", q)
		kutu = AABB(kutu.position / k, kutu.size / k).grow(3.0)
		for m in hepsi:
			m.custom_aabb = kutu

	func ver(ad: String, v: float) -> void:
		for m in hepsi:
			m.set_instance_shader_parameter(ad, v)

	func bitir(sn := 0.3) -> void:
		if omur < 0.0 or omur > t:
			omur = t
			sonme = sn

	func _process(dt: float) -> void:
		ilerle(dt)

	func ilerle(dt: float) -> void:
		t += dt
		var u := t * hiz
		var yir := 0.0
		if dongu:
			u = fmod(u, sure)
			if omur >= 0.0 and t > omur:
				yir = (t - omur) / maxf(0.01, sonme)
				if yir >= 1.0:
					queue_free()
					return
		else:
			if u >= sure:
				queue_free()
				return
			yir = pow(clampf((u / sure - yirt_bas) / (1.0 - yirt_bas), 0.0, 1.0), 1.5)
		var i := 0
		while i + 1 < zaman.size() and float(zaman[i + 1]) <= u:
			i += 1
		if mi.mesh != kl[i]:
			for m in hepsi:
				m.mesh = kl[i]
		ver("ara", maxf(0.0, u - float(zaman[i])))
		ver("yirt", yir)
		ver("isi", isi - 0.25 * yir)
		if dogus > 0.0:
			var b := clampf(t / dogus, 0.0, 1.0)
			mi.scale = boy * lerpf(0.12, 1.0, 1.0 - pow(1.0 - b, 2.4))
		if hale:
			hale.set_instance_shader_parameter("guc", hale_guc * (1.0 + 0.1 * sin(t * 27.0)) * (1.0 - yir) * (1.0 if dongu else 1.0 - smoothstep(0.45, 1.0, u / sure)))
		if tik.is_valid():
			tik.call(self, dt)


## Tekniğin bir parçası. o: hale (yarıçap), hale_guc, hale_yer, omur, sonme, dogus, hiz, kor
static func kur(id: String, ad: String, olcek := 1.0, o := {}) -> Dizi:
	olcek *= VFX.yog   # yoğrulan chakra (tuş basılı) her Blender parçasını büyütür; sonradan zamanlanan parçalar ClanJutsu.after ile aynı çarpanı taşır
	var v: Dictionary = veri(id)[ad]
	var d := Dizi.new()
	d.name = "Katon_" + ad
	d.kl = kareler(id, ad)
	d.zaman = v["zaman"]
	d.sure = float(v["sure"])
	d.dongu = bool(v["dongu"])
	d.isi = float(v.get("isi", 0.0)) + float(o.get("isi", 0.0))
	d.yirt_bas = float(v.get("yirt_bas", 0.74))
	for k in ["omur", "sonme", "dogus", "hiz", "hale_guc"]:
		if o.has(k):
			d.set(k, float(o[k]))
	d.boy = (o["boy"] as Vector3) * olcek if o.has("boy") else Vector3.ONE * olcek
	var kat := int(v["katman"])
	var kutu: AABB = (d.kl[0] as Mesh).get_aabb()
	for m in d.kl:
		kutu = kutu.merge((m as Mesh).get_aabb())
	kutu = kutu.grow(float(v["dil_boy"]) * 2.0)
	var bm := boya(id, ad)
	if o.get("yol", false):
		bm = bm.duplicate()
		bm.set_shader_parameter("yol_n", 24)
		bm.set_shader_parameter("yol_boy", float(v["yol_boy"]))
		d.yol_mat = bm
		var bos := PackedVector3Array()
		bos.resize(24)
		bm.set_shader_parameter("yol", bos)
	for k in kat + 1:
		var m := d.mi if k == 0 else MeshInstance3D.new()
		m.material_override = bm
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.custom_aabb = kutu
		m.set_instance_shader_parameter("katman", float(k) / maxi(1, kat))
		if k > 0:
			d.mi.add_child(m)
		d.hepsi.append(m)
	d.mi.scale = d.boy
	d.add_child(d.mi)
	d.ver("tohum", randf())
	if o.has("hale"):
		if _hale_mat == null:
			_hale_mat = ShaderMaterial.new()
			_hale_mat.shader = load("res://shaders/katon/gokakyu_hale.gdshader")
			_hale_mat.render_priority = -1
		var q := MeshInstance3D.new()
		q.mesh = QuadMesh.new()
		q.material_override = _hale_mat
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		q.scale = Vector3.ONE * float(o["hale"]) * 2.0
		q.position = o.get("hale_yer", Vector3.ZERO)
		if not o.has("hale_guc"):
			d.hale_guc = 0.3
		d.hale = q
		d.add_child(q)
	d.ilerle(0.0)
	return d


## Dünyaya koy: yer + bakış yönü (modelin ilerisi -Z o yöne döner)
static func koy(pj: Node, d: Node3D, yer: Vector3, yon := Vector3.FORWARD) -> Node3D:
	KatonLib.put(pj, d, yer)
	var y := yon.normalized()
	if y.length() > 0.5:
		d.look_at(yer + y, Vector3.UP if absf(y.y) < 0.98 else Vector3.RIGHT)
	egime_yatir(d, yer)
	return d


## Yere serili DÜZ parça (deniz, sel, iz, birikinti: boyu eninin %30'undan az) yokuşta yatay kalınca bir yanı havada, öbürü toprakta
## kalıyordu (kullanıcı 2026-12-21: "skilleri terraine göre ayarla, skill düz atılıyor"). Kare kare değişen Blender modeli zemin örtüsüne
## (ground_drape) girmez: parça yerleştirildiği anda kapladığı alanın eğim düzlemine yatırılır. Dikey parçalar (sütun, duvar, kapı) dik kalır.
static func egime_yatir(d: Node3D, yer: Vector3) -> void:
	var mi = d.get("mi")
	if not (mi is MeshInstance3D) or mi.mesh == null:
		return
	var bb: AABB = mi.get_aabb()
	var sc: Vector3 = d.global_transform.basis.get_scale() * mi.scale
	var w := minf(bb.size.x * sc.x, bb.size.z * sc.z)
	if bb.size.y * sc.y > w * 0.3 or w < 2.0:
		return
	var zy := Game.terrain_height(yer.x, yer.z)
	if absf(yer.y - zy) > 1.0:
		return   # havada / köprüde / suyun üstünde: dokunma
	var r := w * 0.45
	var hx := Game.terrain_height(yer.x + r, yer.z) - Game.terrain_height(yer.x - r, yer.z)
	var hz := Game.terrain_height(yer.x, yer.z + r) - Game.terrain_height(yer.x, yer.z - r)
	var n := Vector3(-hx, 2.0 * r, -hz).normalized()
	if n.dot(Vector3.UP) > 0.995 or n.dot(Vector3.UP) < 0.7:
		return   # düz zemin ya da uçurum
	var b := d.global_transform.basis
	var q := Quaternion(Vector3.UP, n)
	d.global_transform = Transform3D(Basis(q) * b, d.global_position)


## Alevin titreyen ışığı (geçici); güç eğrisi çıkış → sönüş
static func isik(pj: Node, yer: Vector3, guc: float, menzil: float, sn: float) -> OmniLight3D:
	var l := KatonGokakyu.isik_kur(guc, menzil, sn)
	KatonLib.put(pj, l, yer)
	return l


## Yapanın gerçek ağzı: kafa kemiği, poz katmanları uygulandıktan sonraki hâliyle (kısa / uzun boy, eğilme, geri yaslanma). Atış
## başlarken bağlanır; insan iskeleti yoksa ya da gizliyse (dev biçimler) eski sabit yer
static func agiz_bagla(c: Node3D) -> BoneAttachment3D:
	var e = c.get_meta("katon_agiz") if c.has_meta("katon_agiz") else null
	if e != null and is_instance_valid(e) and (e as Node3D).is_inside_tree():
		return e
	var m = c.get("model")
	if not (m is Node):
		return null
	var s = m.get("skel")
	if s is Skeleton3D and (s as Skeleton3D).find_bone("Head") >= 0:
		var ba := BoneAttachment3D.new()
		ba.bone_name = "Head"
		s.add_child(ba)
		c.set_meta("katon_agiz", ba)
		return ba
	return null


static func agiz(pj: Node, c: Node3D) -> Vector3:
	var ba := agiz_bagla(c)
	if ba == null or not ba.is_visible_in_tree():
		return pj._mouth_pos(c)
	var p := ba.global_position
	if p.distance_to(c.global_position) > 4.0 or p.y < c.global_position.y + 0.3:   # kemik henüz güncellenmedi
		return pj._mouth_pos(c)
	return p + ba.global_basis.y.normalized() * 0.06 + c.face_dir() * 0.2


## Ağızdan çıkan gövde yere göre modellendi (ağız 1.5 m): boy farkını dikeyde gider
static func agiz_boy(_pj: Node, c: Node3D, m: Vector3, yuk := 1.5) -> float:
	return clampf((m.y - c.global_position.y) / yuk, 0.7, 2.5)


## Yerde kalan iz: tekniğin kendi kavruk deseni + sönen korları. boy = en x uzunluk (m), yon = resmin yukarısı
static func iz(pj: Node, id: String, yer: Vector3, boy: Vector2, sn: float, yon := Vector3.ZERO, kor := 1.0, ad := "iz") -> void:
	var g := KatonLib.floor_at(yer)
	if WaterWaves.ground_on_water(g, maxf(boy.x, boy.y) * 0.5, "water" if _su.has(id) else "fire"):
		return
	var d := Decal.new()
	d.texture_albedo = load(dizin(id) + "%s_%s.png" % [id, ad])
	d.texture_emission = load(dizin(id) + "%s_%s_kor.png" % [id, ad])
	d.size = Vector3(boy.x, 3.0, boy.y)
	d.upper_fade = 0.6
	d.lower_fade = 0.6
	d.emission_energy = 5.0 * kor
	d.distance_fade_enabled = true
	d.distance_fade_begin = 70.0
	d.distance_fade_length = 20.0
	KatonLib.put(pj, d, g)
	d.rotation.y = randf() * TAU if yon == Vector3.ZERO else atan2(-yon.x, -yon.z)
	var tw := d.create_tween()
	tw.tween_property(d, "emission_energy", 0.0, sn * 0.45)
	tw.tween_interval(sn * 0.25)
	tw.tween_property(d, "modulate:a", 0.0, sn * 0.3)
	tw.tween_callback(d.queue_free)


## Yerde yanan parça (döngülü dizi): su üstünde yanmaz
static func yer_atesi(pj: Node, id: String, ad: String, yer: Vector3, olcek: float, sn: float, yon := Vector3.ZERO) -> Dizi:
	var g := KatonLib.floor_at(yer)
	if WaterWaves.ground_on_water(g, olcek, "fire"):
		return null
	var d := kur(id, ad, olcek, {"omur": sn, "sonme": 0.6, "dogus": 0.25, "hiz": randf_range(0.9, 1.1)})
	koy(pj, d, g, yon if yon != Vector3.ZERO else Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
	isik(pj, g + Vector3.UP * 1.2, 2.2, 5.0 + olcek * 5.0, sn + 0.5)
	return d


## Savrulan parçalar: tekniğin kendi kor modeli; sayı, hız, yön ve düşüşü teknik verir.
## o: yon, ac, v0, v1, ya (çıkış yarıçapı), boy, gy, bir (tek patlama), kutu (Vector3 çıkış kutusu)
static func kor(id: String, n: int, omur: float, o := {}) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = n
	p.lifetime = omur
	p.one_shot = bool(o.get("bir", true))
	p.explosiveness = float(o.get("ani", 0.92)) if p.one_shot else 0.0
	p.local_coords = false
	p.draw_pass_1 = kareler(id, "kor")[0]
	var mk := "kor_su" if _su.has(id) else "kor"   # Suiton: savrulan su damlası, Katon: kıvılcım
	if not _mat.has(mk):
		var sm := ShaderMaterial.new()
		sm.shader = load("res://shaders/suiton/suiton_damla.gdshader" if mk == "kor_su" else "res://shaders/katon/gokakyu_kor.gdshader")
		_mat[mk] = sm
	p.material_override = _mat[mk]
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.visibility_aabb = AABB(Vector3.ONE * -20, Vector3.ONE * 40)
	p.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Y_TO_VELOCITY
	var pm := ParticleProcessMaterial.new()
	if o.has("kutu"):
		pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		pm.emission_box_extents = o["kutu"]
	else:
		pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
		pm.emission_sphere_radius = float(o.get("ya", 0.3))
	pm.direction = o.get("yon", Vector3.UP)
	pm.spread = float(o.get("ac", 60.0))
	pm.initial_velocity_min = float(o.get("v0", 3.0))
	pm.initial_velocity_max = float(o.get("v1", 9.0))
	pm.gravity = Vector3(0, float(o.get("gy", -6.0)), 0)
	pm.damping_min = 1.0
	pm.damping_max = 4.0
	pm.turbulence_enabled = true
	pm.turbulence_noise_strength = float(o.get("savur", 2.5))
	pm.turbulence_noise_scale = 3.0
	pm.turbulence_influence_min = 0.04
	pm.turbulence_influence_max = 0.15
	var boy_ := float(o.get("boy", 0.25))
	pm.scale_min = boy_ * 0.45
	pm.scale_max = boy_ * 1.5
	var c := Curve.new()
	c.add_point(Vector2(0, 0.6)); c.add_point(Vector2(0.15, 1.0)); c.add_point(Vector2(1, 0.0))
	var ct := CurveTexture.new(); ct.curve = c
	pm.scale_curve = ct
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1)); g.set_color(1, Color(1, 1, 1, 0))
	var gt := GradientTexture1D.new(); gt.gradient = g
	pm.color_ramp = gt
	p.process_material = pm
	p.emitting = true
	return p


static func kor_at(pj: Node, id: String, yer: Vector3, n: int, omur: float, o := {}) -> void:
	var p := kor(id, n, omur, o)
	KatonLib.put(pj, p, yer)
	KatonLib.kill(pj, omur + 0.6, p)


## Uçan başın izinden giden gövde (ejder boynu): bas = izlenen düğüm, boy = gövde boyu (m), geri = boynun başın içine girdiği pay.
## Baş gidince gövde son yolunda kısa sürede yanıp biter.
class Iz extends Node3D:
	var bas: Node3D
	var govde: Dizi
	var boy := 16.0
	var geri := 0.6
	var dalga := 0.0           # gövdenin yana salınımı (m)
	var izler: Array = []      # en yeni önde
	var bitti := -1.0
	var t := 0.0

	func _process(dt: float) -> void:
		t += dt
		if bitti < 0.0 and is_instance_valid(bas) and not bas.is_queued_for_deletion():
			var p := bas.global_position
			if izler.is_empty() or izler[0].distance_to(p) > 0.35:
				izler.push_front(p)
				while izler.size() > 160:
					izler.pop_back()
			_dos(p)
			return
		if bitti < 0.0:
			bitti = 0.0
			if is_instance_valid(govde):
				govde.bitir(0.45)
		bitti += dt
		if bitti > 0.5 or not is_instance_valid(govde):
			queue_free()
			return
		if not izler.is_empty():
			_dos(izler[0])

	func _dos(p: Vector3) -> void:
		if not is_instance_valid(govde):
			return
		var top := 0.0
		for i in izler.size():
			top += (p if i == 0 else izler[i - 1]).distance_to(izler[i])
		var L := minf(boy, maxf(0.6, top - geri)) * (1.0 - clampf(bitti, 0.0, 0.5) * 1.6)
		var out := PackedVector3Array()
		var i := 0
		var a := p
		var b: Vector3 = izler[0] if not izler.is_empty() else p
		var ge := 0.0
		for k in 24:
			var s := geri + k / 23.0 * L
			while ge + a.distance_to(b) < s and i + 1 < izler.size():
				ge += a.distance_to(b)
				a = b
				i += 1
				b = izler[i]
			var m := a.distance_to(b)
			var q := a.lerp(b, clampf((s - ge) / m, 0.0, 1.0)) if m > 0.001 else a - Vector3(0, 0.001 * k, 0)
			if dalga > 0.0 and m > 0.001:
				var y := (a - b).normalized().cross(Vector3.UP)
				q += y * sin(s * 0.9 - t * 9.0) * dalga * minf(1.0, k / 6.0)
			out.append(q)
		govde.yol_ver(out)


static func iz_govde(pj, id: String, ad: String, bas: Node3D, olcek: float, L: float, geri: float, dalga := 0.0) -> Iz:
	var z := Iz.new()
	z.bas = bas
	z.boy = L
	z.geri = geri
	z.dalga = dalga
	z.govde = kur(id, ad, olcek, {"yol": true})
	z.add_child(z.govde)
	pj.get_tree().current_scene.add_child(z)
	return z
