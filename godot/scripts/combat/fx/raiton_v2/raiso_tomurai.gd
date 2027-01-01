extends RefCounted
## Raiton kart 014 · Raisō Tomurai v2 (palet E): açık avuçtan en yakın rakibe tek sivri hat; her sıçrama önceki hedefte başlar, kalınlık ve
## çatallanma kademe kademe azalır; eski kollar hemen söner, son bağlantı küçük bir kıvılcımla biter. Hedef yoksa hiçbir dal çıkmaz.
## Oynanış eskisiyle birebir (raiton_g7.raiso_tomurai): meşguliyet 0.7, menzil 18, hedef yoksa biter; ilk hedef + en çok 4 sıçrama (9 m içinde
## en yakın vurulmamış), vuruşlar 0.1 + k·0.1 sn'de, hasar 1.2·0.8^k (knock 3, sersem 0.35, hitstop 0.05).
## Görsel: plan/blender/raiton/v2/raiso_tomurai.py → data/fx_raiso_tomurai.bin (kemer0-4 kalından inceye, yas, son).

const ID := "raiso_tomurai"
const RO := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const RY := preload("res://scripts/combat/fx/raiton_v2/r1120_yardim.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := RO.yukle(ID)
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 18.0)
	pj._face(c, tt)
	pj.anim(c, "push", 1.8)
	if tt == null:
		return
	var cw: WeakRef = weakref(c)
	var chain = [tt]
	var cur = tt
	for k in 4:   # en yakın vurulmamış rakibe sıçrar
		var best = null
		var bd = 9.0
		for e in pj.enemies_near(c, cur.global_position, 9.0):
			if e in chain:
				continue
			var dd = e.global_position.distance_to(cur.global_position)
			if dd < bd:
				bd = dd
				best = e
		if best == null:
			break
		chain.append(best)
		cur = best
	var prev: Vector3 = pj.hand_pos(c)
	var son_k: int = chain.size() - 1
	var onceki: WeakRef = null
	for k in chain.size():
		var ew: WeakRef = weakref(chain[k])
		var from: Vector3 = prev
		var ow: WeakRef = onceki
		prev = chain[k].global_position + Vector3.UP * 1.1
		onceki = ew
		pj.after(0.1 + k * 0.1, func():
			var cc = cw.get_ref()
			var e = ew.get_ref()
			if cc == null or e == null or not pj.live(cc) or not pj.live(e):
				return
			var to: Vector3 = e.global_position + Vector3.UP * 1.1
			var bas := from
			if k == 0:
				bas = pj.hand_pos(cc)   # avuç (kök kaynağı izler)
			elif ow != null and ow.get_ref() != null and is_instance_valid(ow.get_ref()):
				bas = (ow.get_ref() as Node3D).global_position + Vector3.UP * 1.1   # önceki hedefin şimdiki yeri
			if not v.is_empty():
				_kol(v, bas, to, k, e, k == son_k)
			Sfx.play("zap", to, 1.25 - k * 0.09)   # azalan perdeli seri tık
			e.take_hit(pj.inf(cc, ID, 1.2 * pow(0.8, k), {"knock": 3.0, "kind": "heavy", "element": "raiton", "stun": 0.35, "hitstop": 0.05})))


## Bir sıçrama: kökten uca açılır (0.03), kısa tutar, hemen söner (önce lifler); gövdede kısa yaylar; ışık yalnız ilk ve son halkada
static func _kol(v: Dictionary, a: Vector3, b: Vector3, k: int, e: Node3D, son: bool) -> void:
	var E := RO.simsek("E", 1.75 - k * 0.08)
	var mi := RO.mi(v, "kemer%d" % mini(k, 4), E)
	RO.sahne().add_child(mi)
	RY.ara(mi, a, b, 6.0, Vector2(0.75, 1.25))
	RY.oynat(mi, 0.03, 0.06, 0.1, 0.06 - k * 0.008, 24.0)
	var h = e.get("height")
	var bs: float = float(h) / 1.75 if h != null else 1.0
	var y := RO.mi(v, "yas", E)
	e.add_child(y)
	y.scale = Vector3.ONE * bs * (1.0 - k * 0.1)
	y.rotation.y = randf() * TAU
	RY.oynat(y, 0.02, 0.3, 0.25, 0.04, 26.0)
	if k == 0 or son:
		RY.flas(b, 3.0, 6.0, 0.15)
	if son:
		var s := RO.mi(v, "son", E)
		RO.sahne().add_child(s)
		s.global_position = b
		s.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
		RY.oynat(s, 0.02, 0.05, 0.1, 0.03, 30.0)
		RY.kivil(b, 8, (b - a).normalized(), 60.0)
