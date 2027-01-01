extends RefCounted
## Uzun yürüyüş rotası (eskort): düz hat dağın / kayanın / surun içinden geçiyorsa çevresinden dolaşan yolu bulur.
## Neden: Iwa'yı saran kaya dağları arazi yüksekliğinde yok, yalnız çarpışmada var; düz rota içlerinden geçiyordu ve eskort dağın
## içinde kalıyordu (Discord 2026-12-30, Kos). Izgarada en kısa yol aranır (CELL m); arama karelere bölünür: step(us) true olana dek çağrılır.

const CELL := 8.0
const MAX_NODES := 14000
const POCKET := 1500          # hedefin çevresinde bu kadar hücre gezilebiliyorsa hedef kapalı cepte değildir
const STALE := 1500           # hedef kapalı cepteyse: bu kadar hücrede hedefe yaklaşılamayınca aramayı bırak
const GREED := 1.25          # hedefe yönelme ağırlığı: 1 = en kısa yol, büyüdükçe az nokta gezilir
const DIRS := [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(-1, -1)]

var done := false
var reached := false         # hedefe varıldı; değilse path ulaşılabilen en yakın noktada biter
var path: Array = []
var _a: Vector3
var _b: Vector3
var _gb: Vector2i
var _heap: Array = []        # [öncelik, hücre, geldiği hücre, maliyet]
var _from := {}
var _closed := {}
var _free := {}
var _best := Vector2i.ZERO
var _best_h := INF
var _best_n := 0             # en yakın noktanın bulunduğu sıradaki gezilen hücre sayısı
var _bq: Array = []          # hedeften geriye tarama (hedef dağların arasındaki kapalı cepte mi)
var _bseen := {}
var _bi := 0
var _pocket := 0             # 0 bilinmiyor, 1 kapalı, -1 açık


static func _space():
	return Game.world.get_world_3d().direct_space_state if Game.world and Game.world.is_inside_tree() else null


static func _gnd(p: Vector3) -> Vector3:
	return Vector3(p.x, Game.ground_height(p.x, p.z), p.z)


## İki nokta arasında gövde boyunda katı bir şey yok mu (zemini izleyen ışınlar; arazi kendisi engel sayılmaz)
static func clear(a: Vector3, b: Vector3, side := 0.0) -> bool:
	var space = _space()
	if space == null:
		return true
	var d := Vector2(b.x - a.x, b.z - a.z)
	var n := maxi(1, ceili(d.length() / 2.7))
	var sd := Vector3(-d.y, 0, d.x).normalized() * side
	for o in ([Vector3.ZERO] if side <= 0.0 else [Vector3.ZERO, sd, -sd]):
		var p := _gnd(a + o)
		for k in range(1, n + 1):
			var q := _gnd(a.lerp(b, float(k) / n) + o)
			var h: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP, q + Vector3.UP, 1))
			if not h.is_empty() and not (h["collider"] is CharacterBody3D):
				return false
			p = q
	return true


## Rota parçası kapalı mı: ağaç gövdesi, çit, küçük ev gibi yanından geçilenler sayılmaz (yürüyen onları kendisi dolaşır)
static func blocked(a: Vector3, b: Vector3) -> bool:
	if clear(a, b):
		return false
	var d := b - a
	d.y = 0.0
	var sd := d.normalized().cross(Vector3.UP)
	for o in [5.0, -5.0, 10.0, -10.0]:
		var m1: Vector3 = a + d * 0.2 + sd * o
		var m2: Vector3 = a + d * 0.8 + sd * o
		if clear(a, m1) and clear(m1, m2) and clear(m2, b):
			return false
	return true


## path[i0 - 1] .. path[i1] arasında kapalı parça var mı
static func path_blocked(p: Array, i0 := 1, i1 := 1 << 30) -> bool:
	for i in range(maxi(1, i0), mini(p.size() - 1, i1) + 1):
		if blocked(p[i - 1], p[i]):
			return true
	return false


static func find(a: Vector3, b: Vector3):
	var r = new()
	r._a = a
	r._b = b
	r._gb = Vector2i(roundi((b.x - a.x) / CELL), roundi((b.z - a.z) / CELL))
	r._free[Vector2i.ZERO] = true
	r._push([0.0, Vector2i.ZERO, Vector2i.ZERO, 0.0])
	return r


func _pos(c: Vector2i) -> Vector3:
	return _gnd(Vector3(_a.x + c.x * CELL, 0, _a.z + c.y * CELL))


func _h(c: Vector2i) -> float:
	var dx := absi(c.x - _gb.x)
	var dy := absi(c.y - _gb.y)
	return (maxi(dx, dy) + 0.414 * mini(dx, dy)) * CELL


func _open(c: Vector2i) -> bool:
	if not _free.has(c):
		_free[c] = Missions._og_ok(_pos(c), _space())
	return _free[c]


## Hedeften geriye bir hücre tarar; tarama tükenirse hedefe yürünerek varılamaz
func _pocket_step() -> void:
	if _bseen.is_empty():
		for y in range(-1, 2):
			for x in range(-1, 2):
				var s := _gb + Vector2i(x, y)
				if _open(s) and clear(_pos(s), _b):
					_bseen[s] = true
					_bq.append(s)
		_bseen[_gb] = true
	if _bi >= _bq.size():
		_pocket = 1
		return
	if _bq.size() >= POCKET:
		_pocket = -1
		return
	var c: Vector2i = _bq[_bi]
	_bi += 1
	for d in DIRS:
		var n: Vector2i = c + d
		if not _bseen.has(n) and _open(n) and clear(_pos(n), _pos(c)):
			_bseen[n] = true
			_bq.append(n)


## us mikrosaniye kadar arar; bittiyse true
func step(us: int) -> bool:
	var t0 := Time.get_ticks_usec()
	while not done:
		if _heap.is_empty() or _closed.size() >= MAX_NODES:
			_finish(_best)
			break
		if _pocket == 0:
			_pocket_step()
		elif _pocket == 1 and _closed.size() - _best_n > STALE:
			_finish(_best)
			break
		if Time.get_ticks_usec() - t0 > us:
			return false
		var e: Array = _pop()
		var c: Vector2i = e[1]
		if _closed.has(c):
			continue
		var pc := _pos(c)
		# ışınlar yalnız sırası gelen hücrede atılır (her komşuda atmak aramayı ~10 sn'ye çıkarıyordu)
		if c != e[2] and (not _open(c) or not clear(_pos(e[2]), pc)):
			continue
		_closed[c] = true
		_from[c] = e[2]
		var gc: float = e[3]
		var hc := _h(c)
		if hc < _best_h:
			_best_h = hc
			_best = c
			_best_n = _closed.size()
		if hc <= CELL * 1.5 and clear(pc, _b):
			reached = true
			_finish(c)
			break
		for d in DIRS:
			var n: Vector2i = c + d
			if _closed.has(n) or not _free.get(n, true):
				continue
			var pn := _pos(n)
			var l := CELL * (1.414 if d.x != 0 and d.y != 0 else 1.0)
			# dik yamaç ve su yerine etrafından: yasak değil, pahalı
			var cost := l * (1.0 + 3.0 * maxf(0.0, absf(pn.y - pc.y) / l - 0.5))
			if Game.water_level(pn.x, pn.z, pn.y) > pn.y + 0.4:
				cost += l * 3.0
			_push([gc + cost + _h(n) * GREED, n, c, gc + cost])
	return done


func _finish(c: Vector2i) -> void:
	done = true
	var raw: Array = [_b] if reached else []
	while c != Vector2i.ZERO:
		raw.append(_pos(c))
		c = _from[c]
	raw.append(_a)
	raw.reverse()
	# basamaklı ızgara yolu düzleşir: 30 m'ye kadar iki yanı da açık, eğimi yumuşak en uzak noktaya düz gidilir
	path = [raw[0]]
	var i := 0
	while i < raw.size() - 1:
		var j := i + 1
		for k in range(mini(raw.size() - 1, i + 4), i + 1, -1):
			var p: Vector3 = raw[i]
			var q: Vector3 = raw[k]
			if absf(q.y - p.y) < 0.6 * Vector2(q.x - p.x, q.z - p.z).length() and clear(p, q, 1.5):
				j = k
				break
		path.append(raw[j])
		i = j


# ikili yığın
func _push(e: Array) -> void:
	_heap.append(e)
	var i := _heap.size() - 1
	while i > 0:
		var p := (i - 1) >> 1
		if _heap[p][0] <= _heap[i][0]:
			break
		var t = _heap[p]
		_heap[p] = _heap[i]
		_heap[i] = t
		i = p


func _pop() -> Array:
	var top: Array = _heap[0]
	var last = _heap.pop_back()
	var n := _heap.size()
	if n > 0:
		var i := 0
		while true:
			var k := i * 2 + 1
			if k >= n:
				break
			if k + 1 < n and _heap[k + 1][0] < _heap[k][0]:
				k += 1
			if _heap[k][0] >= last[0]:
				break
			_heap[i] = _heap[k]
			i = k
		_heap[i] = last
	return top
