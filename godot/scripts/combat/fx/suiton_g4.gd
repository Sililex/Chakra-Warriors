extends RefCounted
## Suiton grup 4: Daibakuryū, Amearare, Suiben, Takitsubo no Jutsu, Suijinchū. Görünen su, köpük, damla ve ıslaklık Blender'dan
## (plan/blender/suiton/grup4.py; boya plan/blender/suiton/madde.py + shaders/suiton). Kare dizisi oynatıcısı katon_alev.gd;
## hasar, süre, menzil, mermi satırları eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/suiton_g1.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


# ================================================================ Daibakuryū
## Yapanın önünden koyu deniz suyu akıntısı 1,1 sn'de 28 m ileri yayılır (beş kabaran dil hedefleri sürükler), yüzeyinde beyaz sarmal
## kollar döner; ucunda girdap. 2,3 sn sonra çekilir.
static func daibakuryu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_daibakuryu"
	pj.busy(c, 1.0)
	var d = pj.fwd(c, t)
	var f := _duz(d)
	var side = d.cross(Vector3.UP).normalized()
	var g0 = pj.gp(c.global_position)
	KA.koy(pj, KA.kur(ID, "yatak"), g0, f)
	pj.after(1.1, func():
		KA.koy(pj, KA.kur(ID, "akis", 1.0, {"omur": 2.3, "sonme": 1.0}), g0, f)
		KA.koy(pj, KA.kur(ID, "girdap", 1.0, {"omur": 2.3, "sonme": 1.0}), pj.gp(g0 + f * 25.0), f)
		KA.iz(pj, ID, g0 + f * 15.0, Vector2(10.0, 28.0), 6.0, f))
	for k in 5:
		var off = (k - 2) * 1.6
		pj.after(k * 0.05, func():
			if pj.live(c):
				var pr = LazyFx.g("SuitonFXD")._jet(pj, c, c.global_position + Vector3.UP * 0.8 + side * off, d, 24.0, 1.2, pj.inf(c, "suiton_daibakuryu", 0.35, {"knock": 14.0, "launch": 2.0, "kind": "heavy", "element": "suiton", "dir": d}), null, 1.1, func(p, _h):
					KA.kor_at(pj, ID, p, 30, 0.8, {"yon": Vector3.UP + d * 0.5, "ac": 50.0, "v0": 3.0, "v1": 6.0, "ya": 0.6, "boy": 0.35, "gy": -10.0}))
				var lb := KA.kur(ID, "lob", 1.0, {"dogus": 0.1})
				lb.position = Vector3(0, -0.8, 0)
				pr.add_child(lb))
	Sfx.play("water", c.global_position, 0.6)


# ================================================================ Amearare
## Göğe fırlatılan su öbeği 0,4 sn'de patlayıp yuvarlak su toplarına bölünür; toplar 2 sn hedefin 6 m çevresine dolu gibi yağar.
static func amearare(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_amearare"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 26.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	var bas := Node3D.new()
	bas.add_child(KA.kur(ID, "firlat", 1.0, {"dogus": 0.06}))
	bas.add_child(KA.kor(ID, 24, 0.5, {"bir": false, "yon": Vector3(0, 0.2, 1), "ac": 12.0, "v0": 0.5, "v1": 2.0, "ya": 0.3, "boy": 0.3, "gy": -14.0}))
	var pr = pj.shot(c, c.global_position + Vector3.UP * 1.5, Vector3.UP, 30.0, bas, pj.inf(c, "suiton_amearare", 0.1, {"element": "suiton"}), null, false, 0.4, func(p, _h):
		KA.koy(pj, KA.kur(ID, "patla"), p, _duz(at - p)))
	pr.radius = maxf(0.5, 0.6)
	pj.after(0.5, func(): _dolu(pj, c, at, 6.0, 2.0))
	Sfx.play("water", c.global_position, 1.0)


static func _dolu(pj, c: Node3D, at: Vector3, r: float, dur: float) -> void:
	const ID := "suiton_amearare"
	var p: GPUParticles3D = KA.kor(ID, 110, 0.78, {"bir": false, "kutu": Vector3(r, 0.4, r), "yon": Vector3.DOWN, "ac": 3.0, "v0": 18.0, "v1": 24.0, "boy": 0.5, "gy": -10.0, "savur": 0.3})
	p.visibility_aabb = AABB(Vector3(-r - 2.0, -20.0, -r - 2.0), Vector3(r * 2.0 + 4.0, 24.0, r * 2.0 + 4.0))
	KatonLib.put(pj, p, at + Vector3.UP * 16.0)
	pj.after(dur, func():
		if is_instance_valid(p):
			p.emitting = false)
	KatonLib.kill(pj, dur + 1.2, p)
	pj.after(0.75, func(): KA.iz(pj, ID, at, Vector2.ONE * r * 2.2, dur + 3.0))
	pj.every(dur, 0.12, func(i, _k):
		if i % 2 == 0:
			var q = at + Vector3(randf_range(-r, r), 0, randf_range(-r, r))
			KA.koy(pj, KA.kur(ID, "carp", randf_range(0.8, 1.3)), pj.gp(q), Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
		if i % 4 == 0:
			for e in pj.enemies_near(c, at, r):
				if pj.live(e):
					pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, "suiton_amearare", 0.35, {"knock": 0.5, "kind": "light", "element": "suiton"})), Callable())


# ================================================================ Suiben
## Elden uzanan beyaz burgulu su ipi 0,35 sn'de 80° soldan sağa yay çizerek savrulur (7 m), ucu en sonda şaklar. Bırakış anında doğar:
## yapanın klibinde (yapan_su.py) kol o an solda kurulu, savuruş kırbaçla birlikte sonra; kökü savuruş boyunca eldedir.
static func suiben(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_suiben"
	var tt = pj.tg(c, t, 9.0)
	var d = pj._face(c, tt)
	pj.busy(c, 0.7)
	var f := _duz(d)
	var k := KA.koy(pj, KA.kur(ID, "kirbac"), pj.hand_pos(c, true), f)
	var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	pj.create_tween().tween_method(func(_v: float): if is_instance_valid(k) and is_instance_valid(VFX.canli(c_k)): k.global_position = pj.hand_pos(VFX.canli(c_k), true), 0.0, 1.0, 0.4)
	pj.after(0.33, func():
		var uc = c.global_position + Vector3.UP * 1.2 + f * clampf(Vector3(tt.global_position - c.global_position).length() if tt else 7.0, 2.0, 7.0)   # şaklama hedefin üstünde (kullanıcı 2026-12-21: boş araziye patlıyordu)
		KA.koy(pj, KA.kur(ID, "sak"), uc, f)
		KA.kor_at(pj, ID, uc, 24, 0.6, {"yon": Vector3.UP, "ac": 80.0, "v0": 2.0, "v1": 5.0, "ya": 0.4, "boy": 0.22, "gy": -10.0}))
	pj.after(0.2, func():
		Combat.hit_zone(c, c.global_position, d, 7.0, 90.0, 2.5, pj.inf(c, "suiton_suiben", 0.9, {"knock": 9.0, "kind": "heavy", "element": "suiton", "bleed": 1.0})))
	Sfx.play("whoosh", c.global_position, 1.2)


# ================================================================ Takitsubo no Jutsu
## Hedefin 9,5 m üstünde su ağzı açılır; bantlı beyaz şelale 0,18 sn'de iner, dipte sivri köpük patlar, hedefi havaya atar; şelale
## kesilince kuyruğu düşer.
static func takitsubo(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_takitsubo_no_jutsu"
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 0.8)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 8.0)
	var f := _duz(at - c.global_position)
	KA.koy(pj, KA.kur(ID, "dok"), at, f)
	pj.after(0.25, func():
		pj.after(0.15, func():
			KA.koy(pj, KA.kur(ID, "patla"), at, f)
			KA.kor_at(pj, ID, at + Vector3.UP * 0.5, 90, 1.0, {"yon": Vector3.UP, "ac": 70.0, "v0": 5.0, "v1": 11.0, "ya": 1.8, "boy": 0.45, "gy": -12.0})
			KA.iz(pj, ID, at, Vector2.ONE * 9.0, 6.0, f))
		pj.hit(c, at + Vector3.UP, 3.5, pj.inf(c, "suiton_takitsubo_no_jutsu", 1.2, {"knock": 6.0, "launch": 15.0, "kind": "heavy", "element": "suiton"}))
		pj.shake(0.5))
	Sfx.play("water", at, 0.6)


# ================================================================ Suijinchū
## Soluk camgöbeği dev su kütlesi yapanın önünden hedefe 0,2 sn'de boşalır; hedefte dikilip yukarı fışkırır, içindekini havaya atar.
static func suijinchu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_suijinchu"
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 0.8)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 8.0)
	var g0 = pj.gp(c.global_position)
	var yol: Vector3 = at - g0
	yol.y = 0.0
	var f := _duz(yol)
	KA.koy(pj, KA.kur(ID, "kutle", 1.0, {"boy": Vector3(1.0, 1.0, clampf(yol.length() / 10.0, 0.4, 2.2))}), g0, f)
	pj.after(0.2, func():
		KA.koy(pj, KA.kur(ID, "fiskir"), at, f)
		KA.kor_at(pj, ID, at + Vector3.UP * 3.0, 70, 1.0, {"yon": Vector3.UP, "ac": 40.0, "v0": 6.0, "v1": 12.0, "ya": 1.2, "boy": 0.4, "gy": -12.0})
		KA.iz(pj, ID, at, Vector2.ONE * 7.0, 5.0, f)
		pj.hit(c, at + Vector3.UP, 3.0, pj.inf(c, "suiton_suijinchu", 1.4, {"knock": 3.0, "launch": 20.0, "kind": "heavy", "element": "suiton"}))
		pj.shake(0.6))
	Sfx.play("water", at, 0.6)
