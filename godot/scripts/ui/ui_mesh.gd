extends RefCounted
## Arayüz çizimlerini tek üçgen listesinde toplar: motor her çokgeni ayrı, yumuşatılmış her çizgiyi üç ayrı çizim çağrısı yapar.
## Aynı köşe ve renkler aynı sırayla tek dizide verilince görüntü değişmez, çağrı bire iner. Köşe hesapları motorun
## renderer_canvas_cull.cpp dosyasından (4.7.2) birebir alındı. Dokulu çizim ve yazı buraya girmez (doku değişimi ayrı çağrıdır).

const FEATHER := 1.25
static var _fan := PackedVector2Array()   # birim daire: 64 dilim (motorun dolu dairesi)
static var _arcs := {}                    # yumuşatılmamış yaylar, merkez 0,0

var pts := PackedVector2Array()
var cols := PackedColorArray()


func clear() -> void:
	pts = PackedVector2Array()
	cols = PackedColorArray()


func draw(c: CanvasItem) -> void:
	if not pts.is_empty():
		RenderingServer.canvas_item_add_triangle_array(c.get_canvas_item(), PackedInt32Array(), pts, cols)


func _solid(p: PackedVector2Array, col: Color) -> void:
	var a := PackedColorArray()
	a.resize(p.size())
	a.fill(col)
	pts.append_array(p)
	cols.append_array(a)


func circle(c: Vector2, r: float, col: Color) -> void:
	if _fan.is_empty():
		for i in 64:
			_fan.append(Vector2.ZERO)
			_fan.append(Vector2.from_angle(i * TAU / 64.0))
			_fan.append(Vector2.from_angle((i + 1) * TAU / 64.0))
	_solid(Transform2D(Vector2(r, 0), Vector2(0, r), c) * _fan, col)


func rect(r: Rect2, col: Color) -> void:
	var a := r.position
	var b := r.end
	_solid(PackedVector2Array([a, Vector2(b.x, a.y), b, a, b, Vector2(a.x, b.y)]), col)


## Köşe başına renkli ya da (tek renkli dizi) düz çokgen
func poly(p: PackedVector2Array, pc: PackedColorArray) -> void:
	var one := pc.size() == 1
	for i in Geometry2D.triangulate_polygon(p):
		pts.append(p[i])
		cols.append(pc[0] if one else pc[i])


func fill(p: PackedVector2Array, col: Color) -> void:
	poly(p, PackedColorArray([col]))


func _quad(a: Vector2, b: Vector2, c: Vector2, d: Vector2, ca: Color, cb: Color, cc: Color, cd: Color) -> void:
	pts.append_array(PackedVector2Array([a, b, c, a, c, d]))
	cols.append_array(PackedColorArray([ca, cb, cc, ca, cc, cd]))


static func _aa_width(w: float) -> float:
	if w <= 0.0:
		return w
	if w <= FEATHER * 2.0 + 0.00001:
		return w * 0.5
	if w <= FEATHER * 4.0 + 0.00001:
		return remap(w, FEATHER * 2.0, FEATHER * 4.0, w * 0.5, w - FEATHER * 0.5)
	return w - FEATHER * 0.5


func line(from: Vector2, to: Vector2, col: Color, w: float, aa := false) -> void:
	var diff := from - to
	var dir := diff.orthogonal().normalized()
	if aa:
		w = _aa_width(w)
	var t := dir * w * 0.5
	var bl := from + t
	var br := from - t
	var el := to + t
	var er := to - t
	_quad(bl, br, er, el, col, col, col, col)
	if not aa:
		return
	var bs := FEATHER * (w if w < 1.0 else 1.0)
	var b := dir * bs
	var b2 := diff.normalized() * bs
	var o := Color(col, 0.0)
	_quad(bl, bl + b, el + b, el, col, o, o, col)
	_quad(br, br - b, er - b, er, col, o, o, col)
	_quad(bl, bl + b2, br + b2, br, col, o, o, col)
	_quad(el, el - b2, er - b2, er, col, o, o, col)
	_quad(bl, bl + b2, bl + b + b2, bl + b, col, o, o, o)
	_quad(br, br + b2, br - b + b2, br - b, col, o, o, o)
	_quad(el, el - b2, el + b - b2, el + b, col, o, o, o)
	_quad(er, er - b2, er - b - b2, er - b, col, o, o, o)


func _strip(p: PackedVector2Array, pc: PackedColorArray) -> void:
	for i in p.size() - 2:
		pts.append(p[i]); pts.append(p[i + 1]); pts.append(p[i + 2])
		cols.append(pc[i]); cols.append(pc[i + 1]); cols.append(pc[i + 2])


static func _edge_offset(seg: Vector2, prev: Vector2) -> Vector2:
	var bis := (prev * seg.length() - seg * prev.length()).normalized()
	var s := sin(atan2(bis.cross(prev), bis.dot(prev)))
	var length := 1.0
	if not is_zero_approx(s) and not seg.is_equal_approx(prev):
		length = clampf(1.0 / s, -3.0, 3.0)
	else:
		bis = seg.orthogonal()
	if bis.is_zero_approx():
		bis = seg.orthogonal()
	return bis * length


func polyline(p: PackedVector2Array, col: Color, w: float, aa := false) -> void:
	var n := p.size()
	if n < 2:
		return
	if aa:
		w = _aa_width(w)
	var loop := p[0].is_equal_approx(p[n - 1])
	var first := Vector2.ZERO
	var last := Vector2.ZERO
	for i in range(1, n):
		first = (p[i] - p[i - 1]).normalized()
		if not first.is_zero_approx():
			break
	for i in range(n - 1, 0, -1):
		last = (p[i] - p[i - 1]).normalized()
		if not last.is_zero_approx():
			break
	var bs := FEATHER * (w if w < 1.0 else 1.0)
	var o := Color(col, 0.0)
	var mid := PackedVector2Array()
	var left := PackedVector2Array()
	var right := PackedVector2Array()
	var cm := PackedColorArray()
	var cs := PackedColorArray()
	var prev := Vector2.ZERO
	for i in n:
		var seg := prev
		if i < n - 1:
			seg = (p[i + 1] - p[i]).normalized()
			if seg.is_zero_approx():
				seg = prev
		if i == 0 and loop:
			prev = last
		elif i == n - 1 and loop:
			prev = first
		var e: Vector2
		if i == 0 and not loop:
			e = first.orthogonal()
		elif i == n - 1 and not loop:
			e = last.orthogonal()
		else:
			e = _edge_offset(seg, prev)
		var eo := e * (w * 0.5)
		var b := e * bs
		var a := p[i] + eo
		var z := p[i] - eo
		if aa and not loop and i == 0:
			var bb := -seg * bs
			mid.append(a + bb); mid.append(z + bb)
			left.append(a + bb); left.append(a + bb + b)
			right.append(z + bb); right.append(z + bb - b)
			cm.append(o); cm.append(o)
			cs.append(o); cs.append(o)
		mid.append(a); mid.append(z)
		cm.append(col); cm.append(col)
		if aa:
			left.append(a); left.append(a + b)
			right.append(z); right.append(z - b)
			cs.append(col); cs.append(o)
		if aa and not loop and i == n - 1:
			var eb := prev * bs
			mid.append(a + eb); mid.append(z + eb)
			left.append(a); left.append(a + eb + b); left.append(a + eb)
			right.append(z); right.append(z + eb - b); right.append(z + eb)
			cm.append(o); cm.append(o)
			cs.append(col); cs.append(o); cs.append(o)
		prev = seg
	_strip(mid, cm)
	if aa:
		_strip(left, cs)
		_strip(right, cs)


func arc(c: Vector2, r: float, a0: float, a1: float, n: int, col: Color, w: float, aa := false) -> void:
	var key := [r, a0, a1, n, w]
	if not aa and _arcs.has(key):
		_solid(Transform2D(0.0, c) * (_arcs[key] as PackedVector2Array), col)
		return
	var o := Vector2.ZERO if not aa else c
	var p := PackedVector2Array()
	for i in n:
		p.append(o + Vector2.from_angle(float(i) / (n - 1) * clampf(a1 - a0, -TAU, TAU) + a0) * r)
	if aa:
		polyline(p, col, w, true)
		return
	var m = get_script().new()
	m.polyline(p, col, w)
	_arcs[key] = m.pts
	_solid(Transform2D(0.0, c) * m.pts, col)
