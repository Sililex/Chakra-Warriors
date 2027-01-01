class_name SleeveSnake
extends Node3D
## Yenden çıkan yılan (Sen'ei Jashu / Tajashu; anime: kuyruğu yenin içinde kalır, gövde koldan hedefe uzanır).
## Gövde her kare çıkış noktasından (bilek) başa kıvrık bir eğri boyunca tüp olarak çizilir; hedefe varınca
## son kısmı hedefin gövdesine sarmal sarılır, baş omuza/boyna ısırır. extend 0→1 uzanma, retract geri çekilme.

var sahip: WeakRef = null   # yilani atan
var anchor: Callable          # -> Vector3: yenin ağzı (her kare)
var aim_dir := Vector3.FORWARD
var target: Node3D = null     # sarılacak hedef (yoksa free_to'ya uzanır)
var free_to := Vector3.ZERO
var radius := 0.085           # önkol kalınlığına yakın (Anko'nun yılanları kolundan biraz ince)
var side := 0.0               # eğrinin yana açılması (-1..1): dört yılan yelpaze gibi ayrılsın
var lift := 0.0               # eğrinin yukarı/aşağı kavisi
var phase := 0.0
var coil_turns := 1.4
var coil_y0 := 0.35           # sarmalın hedef boyuna göre alt/üst sınırı
var coil_y1 := 0.72
var reach := 0.0              # 0..1 görünen uzunluk
var wrapped := false
var back_col := Color(0.24, 0.26, 0.17)
var belly_col := Color(0.86, 0.8, 0.64)

## görünüş ayarları (varsayılanlar eski kullanımla uyumlu)
var sarma := true             # false: sarılmaz, hedefe düz kama gibi saplanır
var gergin := 0.0             # 1: kavrayışta gövde gerilir, dalga biter
var gez := 0.0                # başın kendi başına bakınması
var sikma := 0.0              # 1: boğumlar hedefe oturur
var bitis := Vector3.ZERO     # sarılma ekseninin kayması (tek bacak)

const RING := 12
const YL = preload("res://scripts/combat/fx/lib/yilan_v2.gd")

var _mi: MeshInstance3D
var _am := ArrayMesh.new()
var _head: Node3D
var _mat: ShaderMaterial
var _t := 0.0


func _ready() -> void:
	top_level = true
	global_transform = Transform3D.IDENTITY
	_mat = YL.deri(YL.palet(back_col, belly_col))
	_mi = MeshInstance3D.new()
	_mi.mesh = _am
	_mi.material_override = _mat
	_mi.extra_cull_margin = 60.0
	add_child(_mi)


func set_head(h: Node3D) -> void:
	_head = h
	add_child(h)
	h.top_level = true
	h.scale = Vector3.ONE * _bas_s


var _bas_s := 1.0
func boya(pal: Array) -> void:   # klan rengi: [koyu, orta, karın]
	_mi.material_override = YL.deri(pal)
	if _head:
		for x in _head.find_children("*", "MeshInstance3D", true, false):
			x.material_override = YL.mal(YL.BAS_SH, "bas", pal)


func aga(s: float) -> void:   # baş ölçeği
	_bas_s = s


## Tam yol: yenden hedefin yanına kavisli uzanış (+ sarılıyorsa sarmal)
func _path() -> PackedVector3Array:
	var pts := PackedVector3Array()
	var a: Vector3 = anchor.call()
	var tgt_ok = target != null and is_instance_valid(target) and target.is_inside_tree()
	var c_axis := Vector3.ZERO
	var rr := 0.0
	var h := 1.7
	var end: Vector3
	if tgt_ok:
		h = float(target.get("height")) if target.get("height") != null else 1.7
		rr = (float(target.get("radius")) if target.get("radius") != null else 0.4) * (0.75 - 0.18 * sikma) + radius * 1.3
		if bitis != Vector3.ZERO:   # tek bacak: dar sarım
			rr = 0.10 + radius
		c_axis = target.global_position + bitis
		# sarmalın başladığı nokta: hedefin bize bakan yanı, belden biraz aşağı
		var to_me = (a - c_axis)
		to_me.y = 0
		to_me = to_me.normalized() if to_me.length() > 0.01 else -aim_dir
		var a0 = atan2(to_me.z, to_me.x) + phase
		end = c_axis + Vector3(cos(a0) * rr, h * coil_y0, sin(a0) * rr)
		if not sarma:
			end = c_axis + to_me * rr + Vector3.UP * h * (0.42 + 0.30 * fposmod(phase * 0.37, 1.0))
	else:
		end = free_to
	var d = end - a
	var L = d.length()
	var dn = d / maxf(L, 0.001)
	var sd = dn.cross(Vector3.UP).normalized()
	if sd.length() < 0.1:
		sd = Vector3.RIGHT
	var up = sd.cross(dn).normalized()
	var n_reach = clampi(int(L / 0.18), 10, 40)
	for i in n_reach + 1:
		var k = float(i) / n_reach
		# kavis: yenden çıkınca önce dışa açılır, hedefe yaklaşırken toplanır; kıvrım dalgası sürünme hissi verir
		var bow = sin(k * PI)
		# S eğrisi: yola çıkarken geniş, son yaklaşmada düz kama; kıvrımın tepesi baştan kuyruğa taşınır
		var wig = sin(k * TAU * 1.5 + _t * 9.0 + phase * 3.0) * (0.10 + 0.26 * (1.0 - reach * reach)) * bow * (0.4 if wrapped else 1.0) * (1.0 - 0.92 * gergin)
		var p = a.lerp(end, k) + sd * (side * L * 0.16 * bow + wig) + up * (lift * L * 0.1 * bow + absf(wig) * 0.3)
		pts.append(p)
	if tgt_ok and sarma:
		var n_coil = 30
		var to_me2 = (a - c_axis)
		to_me2.y = 0
		to_me2 = to_me2.normalized() if to_me2.length() > 0.01 else -aim_dir
		var a0 = atan2(to_me2.z, to_me2.x) + phase
		var dir = 1.0 if int(phase * 10.0) % 2 == 0 else -1.0
		for i in range(1, n_coil + 1):
			var k = float(i) / n_coil
			var ang = a0 + dir * k * coil_turns * TAU
			pts.append(c_axis + Vector3(cos(ang) * rr, h * lerpf(coil_y0, coil_y1, k), sin(ang) * rr))
	return pts


# geri çekme komutu atana bağlı zamanlayıcıdan gelir: atan ölür / devre dışı kalırsa hiç çalışmaz, yılan hedefin üstünde kalırdı
const AZAMI_OMUR := 5.0   # en uzun teknik 3,5 sn'de kendisi çeker
var _zorla := false


func _process(dt: float) -> void:
	_t += dt
	if _t > AZAMI_OMUR and not _zorla:
		_zorla = true
		retract(0.3)
	if not anchor.is_valid() or (sahip != null and sahip.get_ref() == null):
		queue_free()
		return
	var full = _path()
	# görünen kısım: yol uzunluğunun reach kadarı (baş yolun ucunda)
	var lens := [0.0]
	for i in range(1, full.size()):
		lens.append(lens[i - 1] + full[i].distance_to(full[i - 1]))
	var total: float = lens[-1]
	var want = total * clampf(reach, 0.0, 1.0)
	var pts := PackedVector3Array()
	for i in full.size():
		if lens[i] <= want:
			pts.append(full[i])
		else:
			if i > 0:
				var seg = lens[i] - lens[i - 1]
				pts.append(full[i - 1].lerp(full[i], (want - lens[i - 1]) / maxf(seg, 0.001)))
			break
	_build(pts)


func _build(pts: PackedVector3Array) -> void:
	_am.clear_surfaces()
	if pts.size() < 2:
		if _head:
			_head.visible = false
		return
	_head.visible = true if _head else false
	var n = pts.size()
	var frames := []
	var prev_up := Vector3.UP
	var acc := 0.0
	var us := []
	for i in n:
		var tng = (pts[mini(i + 1, n - 1)] - pts[maxi(i - 1, 0)]).normalized()
		var b = tng.cross(prev_up)
		if b.length() < 0.05:
			b = tng.cross(Vector3.RIGHT)
		b = b.normalized()
		var u = b.cross(tng).normalized()
		prev_up = u
		frames.append([u, b])
		if i > 0:
			acc += pts[i].distance_to(pts[i - 1])
		us.append(acc)
	# 2026-12-10 FPS: her köşe ayrı çağrıyla (6x tekrar) çiziliyordu — Tajashu'nun 12 yılanı karede ~250 ms; halka
	# noktaları bir kez hesaplanır, üçgenler dizinle
	var vs := PackedVector3Array()
	var ns := PackedVector3Array()
	var uv := PackedVector2Array()
	vs.resize(n * (RING + 1))
	ns.resize(n * (RING + 1))
	uv.resize(n * (RING + 1))
	var w := 0
	for ii in n:
		var kk = float(ii) / (n - 1)
		# kuyruk ince, orta beden geniş, boyun çenede yine ince
		var r = radius * (0.38 + 0.82 * smoothstep(0.0, 0.35, kk) - 0.52 * smoothstep(0.62, 0.97, kk)) * (1.0 + 0.10 * gergin * sin(kk * 40.0))
		var fr: Array = frames[ii]
		var fu: Vector3 = fr[0]
		var fb: Vector3 = fr[1]
		var pc: Vector3 = pts[ii]
		var uu := float(us[ii])
		for jj in RING + 1:
			var ang = TAU * float(jj) / RING
			var nrm: Vector3 = fu * cos(ang) + fb * sin(ang)
			ns[w] = nrm
			uv[w] = Vector2(uu, float(jj) / RING)   # 0 sırt (yukarı), 0.5 karın (aşağı)
			vs[w] = pc + nrm * r
			w += 1
	var ix := PackedInt32Array()
	ix.resize((n - 1) * RING * 6)
	w = 0
	for i in n - 1:
		var r0 = i * (RING + 1)
		var r1 = r0 + RING + 1
		for j in RING:
			ix[w] = r0 + j; ix[w + 1] = r1 + j; ix[w + 2] = r0 + j + 1
			ix[w + 3] = r0 + j + 1; ix[w + 4] = r1 + j; ix[w + 5] = r1 + j + 1
			w += 6
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = vs
	arr[Mesh.ARRAY_NORMAL] = ns
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_INDEX] = ix
	_am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	if _head:
		var tip = pts[n - 1]
		var tng2 = (pts[n - 1] - pts[n - 2]).normalized()
		_head.global_position = tip + tng2 * radius * 1.2
		var upv = frames[n - 1][0]
		if absf(tng2.dot(upv)) > 0.95:
			upv = Vector3.UP
		if tng2.length_squared() > 0.25:   # son iki nokta üst üsteyse (yılan henüz uzamadı) yön yok: baş eski yönünde kalır
			var hd: Vector3 = tng2
			if gez > 0.0:
				hd = (tng2 + frames[n - 1][1] * sin(_t * 5.3 + phase * 4.0) * gez + frames[n - 1][0] * sin(_t * 3.7 + phase * 2.0) * gez * 0.6).normalized()
			_head.look_at(_head.global_position + hd, upv if absf(hd.dot(upv)) < 0.97 else Vector3.FORWARD)
			_head.scale = Vector3.ONE * _bas_s
		if _head.has_meta("cene"):   # çene yalnız son yaklaşmada açılır, ısırınca kapanır
			var ac := smoothstep(0.72, 0.95, reach) if not _isirdi else 0.0
			if reach >= 0.999:
				_isirdi = true
			_cn = lerpf(_cn, ac, 0.45)
			(_head.get_meta("cene") as Node3D).rotation.x = -0.12 - 0.95 * _cn


var _isirdi := false
var _cn := 0.0


## Uzan: reach 0→1 (sec); bitince done
func extend(sec: float, done := Callable()) -> void:
	var tw = create_tween()
	tw.tween_property(self, "reach", 1.0, sec).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	if done.is_valid():
		tw.tween_callback(done)


## Geri çekil ve yok ol
func retract(sec: float) -> void:
	var tw = create_tween()
	tw.tween_property(self, "reach", 0.0, sec).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(queue_free)
