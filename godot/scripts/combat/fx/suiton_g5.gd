extends RefCounted
## Suiton grup 5: Suichū, Daikaisuidan, Haran Banshō, Ja no Kuchi, Mizudeppō Nichō. Görünen su, köpük, damla ve ıslaklık Blender'dan
## (plan/blender/suiton/grup5.py; boya plan/blender/suiton/madde.py + shaders/suiton). Kare dizisi oynatıcısı katon_alev.gd;
## hasar, süre, menzil, mermi, bağlama satırları eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


# ================================================================ Suichū
## Hedefin altında koyu su kabarır, köpük halkası içe büzülür (0,3 sn); sonra dimdik 10,5 m'lik dikine çizgili su sütunu fışkırır,
## dibinde beyaz taç sıçrar, 0,5 sn durup tepeden çöker; içindekini havaya atar.
static func suichu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_suichu"
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 22.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	var f := _duz(at - c.global_position)
	KA.koy(pj, KA.kur(ID, "kabar"), at, f)
	pj.after(0.3, func():
		KA.koy(pj, KA.kur(ID, "sutun"), at, f)
		KA.koy(pj, KA.kur(ID, "etek", 1.0, {"omur": 1.0, "sonme": 0.3}), at, f)
		pj.after(0.85, func(): KA.kor_at(pj, ID, at + Vector3.UP * 9.8, 46, 1.1, {"yon": Vector3.UP, "ac": 75.0, "v0": 3.0, "v1": 7.0, "ya": 0.8, "boy": 0.4, "gy": -12.0}))
		KA.kor_at(pj, ID, at + Vector3.UP * 0.3, 30, 0.7, {"yon": Vector3.UP, "ac": 70.0, "v0": 3.0, "v1": 6.0, "ya": 1.6, "boy": 0.3, "gy": -12.0})
		pj.after(1.0, func(): KA.iz(pj, ID, at, Vector2.ONE * 6.8, 5.0, f))
		for e in pj.enemies_near(c, at, 2.4):
			if pj.live(e):
				pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.4, pj.inf(c, "suiton_suichu", 1.3, {"knock": 2.0, "launch": 14.0, "kind": "heavy", "element": "suiton"})))
	Sfx.play("water", at, 0.9)


# ================================================================ Daikaisuidan
## Ağız önünde su toplanıp 0,4 sn'de küreye döner; gri-beyaz dev küre (yarıçap 2,4 m) halka çizgileriyle döner, ardında damla kuyruğu;
## hedefe güdümlü uçar. Çarpınca basık kubbe ve yere ışınsal sivri dillerle yayılır, 13 m ıslaklık.
static func daikaisuidan(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_daikaisuidan"
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 28.0)
	var mo0 = pj._mouth_pos(c)
	var fd: Vector3 = c.face_dir()
	var tp := KA.kur(ID, "topla")
	KA.koy(pj, tp, mo0 + fd * 1.8, fd)
	pj.after(0.4, func():
		if not pj.live(c):
			return
		var mo = pj._mouth_pos(c)
		var d = pj.aim_at(c, tt, mo)
		var pr = LazyFx.g("SuitonFXD")._jet(pj, c, mo, d, 18.0, 2.6, pj.inf(c, "suiton_daikaisuidan", 1.6, {"knock": 18.0, "launch": 4.0, "kind": "heavy", "element": "suiton"}), tt, 2.0, func(p, _h):
			var g = pj.gp(p)
			KA.koy(pj, KA.kur(ID, "patla"), g, _duz(d))
			KA.kor_at(pj, ID, g + Vector3.UP * 1.5, 70, 1.0, {"yon": Vector3.UP, "ac": 75.0, "v0": 5.0, "v1": 10.0, "ya": 2.0, "boy": 0.5, "gy": -12.0})
			KA.iz(pj, ID, g, Vector2.ONE * 13.0, 6.0, _duz(d))
			pj.hit(c, p, 6.0, pj.inf(c, "suiton_daikaisuidan", 0.6, {"knock": 14.0, "kind": "heavy", "element": "suiton"}))
			pj.shake(0.8))
		pr.homing_turn = 1.5
		var kr := KA.kur(ID, "kure")
		pr.add_child(kr))
	Sfx.play("water", c.global_position, 0.6)


# ================================================================ Haran Banshō
## Yapanın altında koyu gölet döner; 0,2 sn'den başlayarak 0,3 sn arayla dört kez gölden halka olup dışa yayılan, tepesi sivri açık
## mavi kırılan dalga fışkırır (her dalga dört yöne giden dört su atımı taşır); atımın sonunda taç sıçrar.
static func haran_bansho(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_haran_bansho"
	pj.busy(c, 1.2)
	var at = pj.gp(c.global_position)
	var f := _duz(pj.fwd(c, t))
	KA.koy(pj, KA.kur(ID, "havuz", 1.0, {"omur": 2.0, "sonme": 0.5}), at, f)
	KA.iz(pj, ID, at, Vector2.ONE * 9.0, 5.0, f)
	for k in 4:
		pj.after(0.2 + k * 0.3, func():
			var a0 = randf() * TAU
			KA.koy(pj, KA.kur(ID, "halka"), at, Vector3(cos(a0), 0, sin(a0)))
			for i in 4:
				var a = a0 + i * TAU / 4.0
				var dir = Vector3(cos(a), 0, sin(a))
				if pj.live(c):
					LazyFx.g("SuitonFXD")._jet(pj, c, at + dir * 1.5 + Vector3.UP * 0.6, (dir + Vector3.UP * 0.15).normalized(), 18.0, 1.3, pj.inf(c, "suiton_haran_bansho", 0.35, {"knock": 12.0, "launch": 4.0, "kind": "heavy", "element": "suiton", "dir": dir}), null, 0.7, func(p, _h):
						var g = pj.gp(p)
						KA.koy(pj, KA.kur(ID, "carp"), g, dir)
						KA.kor_at(pj, ID, p, 14, 0.6, {"yon": Vector3.UP, "ac": 70.0, "v0": 3.0, "v1": 6.0, "ya": 0.4, "boy": 0.3, "gy": -12.0})))
	pj.shake(0.9)
	Sfx.play("water", at, 0.6)


# ================================================================ Ja no Kuchi
## Hedefin çevresinden koyu kurşuni su yükselir, tepesi içe kıvrılıp çene gibi kapanır (0,7 sn); kubbe 3,2 sn boyunca hedefi
## hapseder (bağlı, yarım saniyede bir hafif vuruş, içinden kabarcık kaçar); sonra kubbe yıkılıp dalga olarak yayılır.
static func ja_no_kuchi(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_ja_no_kuchi"
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.9)
	if tt == null:
		return
	var at = pj.gp(tt.global_position)
	var f := _duz(at - c.global_position)
	KA.koy(pj, KA.kur(ID, "yut"), at, f)
	KA.kor_at(pj, ID, at + Vector3.UP * 0.4, 30, 0.8, {"yon": Vector3.UP, "ac": 45.0, "v0": 4.0, "v1": 8.0, "ya": 1.4, "boy": 0.35, "gy": -12.0})
	pj.after(0.7, func(): KA.koy(pj, KA.kur(ID, "tepe", 1.0, {"omur": 2.5, "sonme": 0.1}), at, f))
	pj.after(3.2, func():
		KA.koy(pj, KA.kur(ID, "yikil"), at, f)
		KA.kor_at(pj, ID, at + Vector3.UP * 1.8, 40, 0.8, {"yon": Vector3.UP, "ac": 110.0, "v0": 3.0, "v1": 7.0, "ya": 1.0, "boy": 0.35, "gy": -12.0})
		KA.iz(pj, ID, at, Vector2.ONE * 10.0, 5.0, f))
	pj.st(tt, "bind", 3.5)
	var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(3.5, 0.5, func(_i, _k):
		var tt_can = VFX.canli(tt_kutu)
		if pj.live(tt_can):
			tt_can.take_hit(pj.inf(c, "suiton_ja_no_kuchi", 0.2, {"knock": 0.0, "kind": "light", "element": "suiton"}))
			KA.kor_at(pj, ID, at + Vector3(randf_range(-0.3, 0.3), 1.6, randf_range(-0.3, 0.3)), 6, 0.5, {"yon": Vector3.UP, "ac": 25.0, "v0": 1.5, "v1": 3.0, "ya": 0.3, "boy": 0.2, "gy": 2.0}), Callable())
	Sfx.play("water", at, 0.6)


# ================================================================ Mizudeppō Nichō
## İki elin işaret parmağından sırayla dokuz su kurşunu (0,11 sn arayla); parmak ucunda kısa fışkırma, kurşunun ardında kopan
## damlalar; isabette atana bakan dikenli düz su yıldızı açılır, geri damlalar saçılır. Kurşun delip geçer.
static func mizudeppo_nicho(pj, c: Node3D, t: Node3D) -> void:
	const ID := "mizudeppo_nicho"
	pj.busy(c, 0.9)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(0.9, 0.11, func(i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not is_instance_valid(c_can):
			return
		var side = c_can.global_transform.basis.x * (0.35 if i % 2 == 0 else -0.35)
		var from = c_can.global_position + Vector3.UP * 1.3 + side + c_can.face_dir() * 0.5
		var d = Jutsu._aim(c_can, t)
		var pr = pj.shot(c_can, from, d, 46.0, KA.kur(ID, "mermi"), pj.inf(c_can, "mizudeppo_nicho", 0.2, {"knock": 3.0, "kind": "light"}), null, true, 1.2, func(p, _h):
			KA.koy(pj, KA.kur(ID, "yildiz"), p, d)
			KA.kor_at(pj, ID, p, 10, 0.5, {"yon": -d + Vector3.UP * 0.3, "ac": 50.0, "v0": 3.0, "v1": 6.0, "ya": 0.2, "boy": 0.14, "gy": -10.0}))
		KA.koy(pj, KA.kur(ID, "namlu"), from, d)
		Sfx.play("water", from, 1.6, 0.4))
