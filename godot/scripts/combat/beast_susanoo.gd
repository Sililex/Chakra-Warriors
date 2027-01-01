class_name BeastSus
extends Node3D
## Bijū + Susanoo: tam dönüşümdeki kuyruklu canavar, kullanıcının KENDİ Susanoo'sunu (seçtiği zırh / yüz / silah / renk, ulaştığı kademe)
## zırh olarak giyer. Susanoo'nun parça ağları (Susanoo._parts_cache) canavarın bağlantı noktalarına (baş, göğüs, kalça, kol, bacak)
## oturtulur; kuyruklar Susanoo plakasına bürünür. Kolu olmayan canavarda (Kurama, Matatabi, Kokuō, Chōmei) sırttan iki Susanoo
## kolu çıkar ve silahı onlar tutar. Bu düğüm canavar iskeletinin çocuğudur; silinince her şey eski hâline döner.

const SusanooSaldiri = preload("res://scripts/combat/fx/susanoo_saldiri.gd")   # Susanoo silahının kendi yer yarığı / taşı
const ARM_BONES := ["UpperArm", "LowerArm", "Hand", "Thumb", "Index", "Middle", "Ring", "Little"]

var rig: BeastRig
var sn: Susanoo
var made: Array = []          # kurduğumuz düğümler
var restored: Array = []      # [MeshInstance3D, eski malzeme]
var back_arms: Array = []     # [{"sh": Node3D, "el": Node3D, "side": ±1, "base": Basis}]
var pmat: ShaderMaterial
var wmats: Array = []         # giyilen zırhın malzemeleri (et silik, plaka dolgun)
var t := 0.0
var stops: Array = []         # canavarın bağlantı noktaları (köşe toplarken sınır)
var sahip: Node3D             # canavarı süren (oyuncu ya da kuyruklu canavarın kendisi): çarpma belirtisi onun düşmanlarında çıkar
# zırhın oturduğu noktalar: eski canavarlarda iskeletin kendisi, Blender modelinde kemiğin altına konan düz eksenli nokta (_bl_kur)
var n_hips: Node3D
var n_chest: Node3D
var n_head: Node3D
var n_arms: Array = []
var n_legs: Array = []
var kose := {}                # nokta -> kemiğin derisi (köşeler, nokta uzayında)
var bl_nokta: Array = []
var plaka: ShaderMaterial     # gövde plakası (yüz açıkta kalsın diye başın yeri her kare verilir)
var yuz := []                 # [nokta, merkez, yarıçap]
var silahlar := {}            # yan (+1 sağ / -1 sol) -> silah ağı
var eller := {}               # yan -> [ön kol noktası, elin ucu]: silahsız elin izi
var bilekler: Array = []      # [{"n", "eks", "side"}]
var izler: Array = []         # süren kesik izleri
var son_act := ""
var son_t := 0.0
var vurdu := true


## Oyuncunun durumuna göre giydir / çıkar (Susanoo ya da tam dönüşüm açılıp kapanınca çağrılır)
static func sync(p: Node3D) -> void:
	if p == null or not is_instance_valid(p) or p.combat == null or p.combat.modes == null:
		return
	var eyes = p.combat.modes.eyes
	var cloak = p.combat.modes.cloak
	var rg: BeastRig = cloak.rig if cloak and is_instance_valid(cloak.rig) else null
	var s: Susanoo = eyes.susanoo_node if eyes and eyes.susanoo and is_instance_valid(eyes.susanoo_node) else null
	var cur: BeastSus = rg.get_node_or_null("BeastSus") if rg else null
	if rg and s:
		if cur and cur.sn == s:
			return
		if cur:
			cur.take_off()
		var b = BeastSus.new()
		b.name = "BeastSus"
		b.sahip = p
		rg.add_child(b)
		b.wear(rg, s)
	else:
		if cur:
			cur.take_off()
		if eyes and is_instance_valid(eyes.susanoo_node):
			eyes.susanoo_node.visible = true


## Kamera tek yerden: canavar açıksa onun boyuna, yalnız Susanoo açıksa onun boyuna göre; ikisi de kapalıysa dev kipe girmeden
## önceki uzaklığa döner. (İki kip kendi başına kaydedip geri yükleyince, biri kapanırken öbürünün dev uzaklığı "eski" sanılıyordu.)
static func cam(p: Node3D) -> void:
	if p == null or not is_instance_valid(p) or p.combat == null or p.combat.modes == null:
		return
	var eyes = p.combat.modes.eyes
	var cloak = p.combat.modes.cloak
	var rg: BeastRig = cloak.rig if cloak and is_instance_valid(cloak.rig) and not cloak.rig.is_queued_for_deletion() else null
	var s: Susanoo = eyes.susanoo_node if eyes and eyes.susanoo and is_instance_valid(eyes.susanoo_node) else null
	var big = rg != null or (s != null and s.tier >= 2)
	if big and not p.has_meta("base_cam"):
		p.set_meta("base_cam", [p.cam_dist, p.cam_lift])
	if rg:
		var h = float(rg.get_meta("cam_h", 30.0))
		p.cam_range = Vector2(h * 1.2, h * 3.5)
		p.cam_dist = h * 1.8
		p.cam_lift = h * (1.2 if rg.id in ["kurama", "matatabi", "isobu", "kokuo"] else 0.8)   # yatay uzun gövde: kuyrukların üstünden önünü görür
		p.cam_giant = true
	elif s and s.tier >= 2:
		var h2 = float(Susanoo.TIER_HEIGHT[s.tier])
		p.cam_range = Vector2(maxf(3.0, h2 * 0.7), maxf(14.0, h2 * 3.0))
		p.cam_dist = h2 * 1.5 + 3.0
		p.cam_lift = h2 * (0.55 if s.tier >= 3 else 0.3)
		p.cam_giant = s.tier >= 3
	elif p.has_meta("base_cam"):
		var bc: Array = p.get_meta("base_cam")
		p.remove_meta("base_cam")
		p.cam_range = Player.CAM_RANGE
		p.cam_dist = clampf(float(bc[0]), Player.CAM_RANGE.x, 14.0)
		p.cam_lift = float(bc[1])
		p.cam_giant = false


func take_off() -> void:
	for r in restored:
		if is_instance_valid(r[0]):
			r[0].material_overlay = r[1]
	for n in made + bl_nokta:
		if is_instance_valid(n):
			n.queue_free()
	for z in izler:
		if is_instance_valid(z["mi"]):
			z["mi"].queue_free()
	if is_instance_valid(sn):
		sn.visible = true
	name = "BeastSusOld"
	queue_free()


## Bağlantı noktasına ait ağların köşeleri (nokta uzayında). Alt düğümlere iner; başka bir bağlantı noktasına (stops), zayıf nokta /
## çarpışma düğümüne ve kendi kurduğumuz parçalara girmez. Canavarların kuruluşu farklıdır (Kurama'nın başı "yuz" alt düğümünde,
## Shukaku'nun gövdesi tümüyle kalçada), bu yüzden yalnız doğrudan çocuklara bakmak yetmez.
func _verts(pv: Node3D, _unused := 0) -> PackedVector3Array:
	var out := PackedVector3Array()
	if pv == null:
		return out
	if kose.has(pv):
		return kose[pv]
	var inv = pv.global_transform.affine_inverse()
	var stack: Array = pv.get_children()
	while not stack.is_empty():
		var ch = stack.pop_back()
		if ch in stops or ch in made or not (ch is Node3D):
			continue
		var nm = String(ch.name).to_lower()
		if nm.begins_with("weak") or nm.begins_with("carpisma"):
			continue
		if ch is MeshInstance3D and ch.mesh and ch.mesh.get_surface_count() > 0:
			var vs: PackedVector3Array = ch.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
			var xf: Transform3D = inv * ch.global_transform
			var step = maxi(1, vs.size() / 500)
			for i in range(0, vs.size(), step):
				out.append(xf * vs[i])
		stack.append_array(ch.get_children())
	return out


## Köşelerin (ax) ekseni üzerindeki %8 - %92 aralığı: [merkez, yarı boy]
static func _span(vs: PackedVector3Array, ax: Vector3) -> Vector2:
	if vs.is_empty():
		return Vector2(0, 1)
	var a: Array = []
	for v in vs:
		a.append(v.dot(ax))
	a.sort()
	var lo: float = a[int(a.size() * 0.08)]
	var hi: float = a[mini(a.size() - 1, int(a.size() * 0.92))]
	return Vector2((lo + hi) * 0.5, maxf(0.05, (hi - lo) * 0.5))


func _put(parent: Node3D, mesh: Mesh, kind: int, xf: Transform3D) -> MeshInstance3D:
	var mi = MeshInstance3D.new()
	mi.mesh = mesh
	mi.transform = xf
	mi.material_override = wmats[kind]
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	made.append(mi)
	return mi


## Kutu eşlemesi: insan kutusu (merkez hc, yarı boy hh; eksenler X, Y, Z) -> canavar kutusu (eksenler rx, up, fr)
static func _box_xf(hc: Vector3, hh: Vector3, bc: Vector3, bh: Vector3, rx: Vector3, up: Vector3, fr: Vector3) -> Transform3D:
	var b = Basis(rx * (bh.x / hh.x), up * (bh.y / hh.y), fr * (bh.z / hh.z))
	return Transform3D(b, bc - b * hc)


## Uzuv eşlemesi: insan parçası A->B ekseni + dış yön ho -> canavar parçası (0 -> v), dış yön bo
static func _limb_xf(A: Vector3, B: Vector3, ho: Vector3, v: Vector3, bo: Vector3, sr: float, amax := 0.0) -> Transform3D:
	var a = (B - A).normalized()
	var o = (ho - a * ho.dot(a)).normalized()
	var tt = a.cross(o)
	var a2 = v.normalized()
	var o2 = bo - a2 * bo.dot(a2)
	if o2.length() < 0.05:
		o2 = Vector3.UP - a2 * a2.y
	o2 = o2.normalized()
	var t2 = a2.cross(o2)
	var sa = v.length() / maxf(0.001, (B - A).length())
	if amax > 0.0:
		sa = minf(sa, amax)   # omuz parçaları gövde ölçüsünü aşmaz: uzun kollu canavarda omuzluk kolun üst kısmını örter
	sr = minf(sr, sa * 1.3)   # uzuv kalın olsa da parça boyuna göre fazla genişlemez (omuz plakası pano gibi durmasın)
	var hb = Basis(a, o, tt)
	var b = Basis(a2 * sa, o2 * sr, t2 * sr) * hb.inverse()
	return Transform3D(b, -(b * A))


## Silahı kendi eliyle tutan canavarlar (elleri yerden yukarıda ve kavrar); öbürlerinde silahı sırttan çıkan Susanoo kolları taşır
const OZ_KOL := ["shukaku", "son_goku", "gyuki", "jubi", "jubi2", "jubi3"]

static func _grup(b: String) -> String:
	var y := ""
	if ".R" in b: y = ".R"
	elif ".L" in b: y = ".L"
	if b in ["head", "jaw", "mouth"]: return "head"
	if b.begins_with("upper_arm"): return "upper_arm" + y
	if b.begins_with("forearm"): return "forearm" + y
	for a in ["hand", "finger", "thumb", "toe_f", "claw_f"]:
		if b.begins_with(a): return "hand" + y
	if b.begins_with("thigh"): return "thigh" + y
	if b.begins_with("shin") or b.begins_with("hock"): return "shin" + y
	if b.begins_with("foot") or b.begins_with("toe") or b.begins_with("claw_h"): return "foot" + y
	if b in ["chest", "spine", "spine_02"] or b.begins_with("clavicle") or b.begins_with("scapula"): return "chest"
	if b in ["hips", "belly", "spine_01", "abd_01", "abd_02"]: return "hips"
	return ""


## Blender modelli canavar: kemik noktası kemiğin KENDİ eksenindedir ve derisi tek ağdır (nokta altında parça yoktur). Zırh, dinlenmede
## canavarla aynı eksende duran noktalara ve o kemiğin kendi derisine göre oturur; ikisini de iskeletin dinlenme pozundan çıkarır.
static var _deri := {}   # model -> {grup: köşeler (tasarım uzayı)}
func _bl_kur() -> void:
	var sk: Skeleton3D = rig.bl_sk
	var inst: Node3D = sk
	while inst.get_parent() != null and not String(inst.name).begins_with("BL_"):
		inst = inst.get_parent()
	var X: Transform3D = (inst.get_parent() as Node3D).global_transform.affine_inverse() * sk.global_transform
	var key := String(inst.name)
	var ms0 := Time.get_ticks_msec()
	if not _deri.has(key):
		var g := {}
		for mi in inst.find_children("*", "MeshInstance3D", true, false):
			var sf := (mi as MeshInstance3D).skin
			if sf == null or mi.mesh == null:
				continue
			for si in mi.mesh.get_surface_count():
				var ar: Array = mi.mesh.surface_get_arrays(si)
				var vs: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]
				if ar[Mesh.ARRAY_BONES] == null or vs.is_empty():
					continue
				var bs = ar[Mesh.ARRAY_BONES]
				var ws = ar[Mesh.ARRAY_WEIGHTS]
				var kk: int = bs.size() / vs.size()
				var bx: Array = []   # bağ -> [grup, dönüşüm]
				for bi in sf.get_bind_count():
					var bn := String(sf.get_bind_name(bi))
					var sb := sk.find_bone(bn) if bn != "" else sf.get_bind_bone(bi)
					bx.append([_grup(sk.get_bone_name(sb)), X * sk.get_bone_global_rest(sb) * sf.get_bind_pose(bi)] if sb >= 0 else ["", X])
				for i in range(0, vs.size(), maxi(1, vs.size() / 6000)):
					var en := 0
					for q in range(1, kk):
						if ws[i * kk + q] > ws[i * kk + en]:
							en = q
					var e: Array = bx[bs[i * kk + en]]
					if e[0] == "":
						continue
					if not g.has(e[0]):
						g[e[0]] = PackedVector3Array()
					g[e[0]].append((e[1] as Transform3D) * vs[i])
		_deri[key] = g
		print("BeastSus: ", key, " derisi ", Time.get_ticks_msec() - ms0, " ms")
	var deri: Dictionary = _deri[key]
	var kur := func(att: Node3D, kemik: String) -> Node3D:
		var rb: Transform3D = X * sk.get_bone_global_rest(sk.find_bone(kemik))
		var n := Node3D.new()
		n.name = "zirh_" + kemik.replace(".", "_")
		att.add_child(n)
		n.transform = rb.affine_inverse() * Transform3D(Basis.IDENTITY, rb.origin)
		n.set_meta("yer", rb.origin)
		var vs := PackedVector3Array()
		for v in deri.get(kemik, PackedVector3Array()):
			vs.append(v - rb.origin)
		kose[n] = vs
		bl_nokta.append(n)
		return n
	n_hips = kur.call(rig.hips, "hips")
	n_chest = kur.call(rig.chest, "chest")
	n_head = kur.call(rig.head, "head")
	for a in rig.arms:
		var y := ".R" if float(a["side"]) > 0.0 else ".L"
		var sh: Node3D = kur.call(a["sh"], "upper_arm" + y)
		var el: Node3D = kur.call(a["el"], "forearm" + y)
		var ha: Node3D = kur.call(a["hand"], "hand" + y)
		el.set_meta("v1", el.get_meta("yer") - sh.get_meta("yer"))
		el.set_meta("v2", ha.get_meta("yer") - el.get_meta("yer"))
		n_arms.append({"sh": sh, "el": el, "hand": ha, "side": a["side"]})
	for l in rig.legs:
		var y2 := ".R" if float(l["side"]) > 0.0 else ".L"
		var hi: Node3D = kur.call(l["hip"], "thigh" + y2)
		var kn: Node3D = kur.call(l["kn"], "shin" + y2)
		var ft: Node3D = kur.call(l["foot"], "foot" + y2)
		kn.set_meta("v1", kn.get_meta("yer") - hi.get_meta("yer"))
		kn.set_meta("v2", ft.get_meta("yer") - kn.get_meta("yer"))
		n_legs.append({"hip": hi, "kn": kn, "side": l["side"]})


static func _v1(n: Node3D) -> Vector3:
	return n.get_meta("v1") if n.has_meta("v1") else n.position


static func _orta(vs: PackedVector3Array) -> Vector3:
	var m := Vector3.ZERO
	for v in vs:
		m += v
	return m / maxf(1.0, vs.size())


func wear(r: BeastRig, s: Susanoo) -> void:
	rig = r
	if rig.bl_sk != null and rig.is_inside_tree():
		_bl_kur()
	else:
		n_hips = rig.hips; n_chest = rig.chest; n_head = rig.head; n_arms = rig.arms; n_legs = rig.legs
	sn = s
	sn.visible = false
	var am: ShaderMaterial = sn.mat.duplicate()
	am.set_shader_parameter("flesh_a", 0.3)
	am.set_shader_parameter("density", 1.5)
	wmats = [am, sn.gmat, Susanoo._eye_mat]
	pmat = sn.bmat.duplicate()
	pmat.set_shader_parameter("force_kind", 0.8)
	var recs: Array = Susanoo._parts_cache.get(sn.parts_key, [])
	if n_hips == null or n_chest == null or n_head == null:
		return
	stops = [n_chest, n_head]
	for a0 in n_arms:
		stops.append(a0["sh"]); stops.append(a0["el"])
	for l0 in n_legs:
		stops.append(l0["hip"]); stops.append(l0["kn"])
	for tl0 in rig.tails:
		if not tl0.is_empty():
			stops.append(tl0[0])
	# ---- gövde çerçevesi: omurga yönü (kalça -> göğüs), ön yüz (dik canavarda ileri, dört ayaklıda karın)
	var dv: Vector3 = (n_chest.get_meta("yer") - n_hips.get_meta("yer")) if n_chest.has_meta("yer") else n_chest.position
	var d = dv.normalized() if dv.length() > 0.01 else Vector3.UP
	var fw = Vector3(0, 0, -1)
	var f = fw - d * fw.dot(d)
	if f.length() < 0.35:
		f = Vector3(0, -1, 0) - d * (-d.y)
	f = f.normalized()
	var rx = d.cross(f).normalized()
	# göğüs kutusu
	var cv = _verts(n_chest)
	var torso: Node3D = n_chest
	var round_body = cv.size() < 30
	if round_body:
		torso = n_hips
		cv = _verts(n_hips)
	var sx_ = _span(cv, rx); var sy_ = _span(cv, d); var sz_ = _span(cv, f)
	var cc = rx * sx_.x + d * sy_.x + f * sz_.x
	var chh = Vector3(sx_.y, sy_.y, sz_.y) * 1.1
	var chest_xf = _box_xf(Vector3(0, 1.24, 0.0), Vector3(0.3, 0.24, 0.19), cc, chh, rx, d, f)
	# kalça kutusu
	var hv = _verts(n_hips)
	var hx_ = _span(hv, rx); var hy_ = _span(hv, d); var hz_ = _span(hv, f)
	var hc = rx * hx_.x + d * (hy_.x + hy_.y * (-0.55 if round_body else 0.3)) + f * hz_.x
	var hsx = hx_.y / 0.25 * 1.12; var hsz = hz_.y / 0.19 * 1.12
	var csm = pow(chh.x / 0.3 * chh.y / 0.24 * chh.z / 0.19, 1.0 / 3.0) * 1.25   # etek gövde ölçüsünü aşmaz (kabuklu / yuvarlak canavarda boru gibi durmasın)
	hsx = minf(hsx, csm); hsz = minf(hsz, csm)
	var hb = Basis(rx * hsx, d * (hsx + hsz) * 0.5, f * hsz)
	var hips_xf = Transform3D(hb, hc - hb * Vector3(0, 0.99, 0))
	# baş kutusu (baş her canavarda dik: yukarı Y, ileri -Z)
	var kv = _verts(n_head)
	var kx = _span(kv, Vector3.RIGHT); var ky = _span(kv, Vector3.UP); var kz = _span(kv, Vector3(0, 0, -1))
	var ks = Vector3(kx.y / 0.12, ky.y / 0.175, kz.y / 0.135)
	var ku = pow(ks.x * ks.y * ks.z, 1.0 / 3.0)
	ks = Vector3(clampf(ks.x, 0.8 * ku, 1.4 * ku), clampf(ks.y, 0.8 * ku, 1.4 * ku), clampf(ks.z, 0.8 * ku, 1.4 * ku)) * 1.12
	yuz = [n_head, Vector3(kx.x, ky.x, -kz.x), minf(maxf(kx.y, maxf(ky.y, kz.y)) * 1.15, BeastRig.D * 0.16)]
	var kb = Basis(Vector3.LEFT * ks.x, Vector3.UP * ks.y, Vector3(0, 0, -1) * ks.z)
	var head_xf = Transform3D(kb, Vector3(kx.x, ky.x, -kz.x) - kb * Vector3(0, 1.67, 0.015))
	if OS.get_environment("BSDBG") != "":
		print("BSDBG %s d=%s f=%s rx=%s | gogus n=%d c=%s h=%s | kalca n=%d c=%s | bas n=%d c=(%.2f,%.2f,%.2f) h=(%.2f,%.2f,%.2f) ks=%s" % [rig.id, d, f, rx, cv.size(), cc, chh, hv.size(), hc, kv.size(), kx.x, ky.x, -kz.x, kx.y, ky.y, kz.y, ks])
		for ch in rig.head.get_children():
			print("BSDBG   bas cocuk %s %s" % [ch.name, ch.get_class()])
	# ---- uzuvlar: kol (varsa gerçek kol; yoksa sırttan çıkan Susanoo kolları) ve bacaklar
	var arm_seg := {}    # "Left"/"Right" -> [üst düğüm, üst eşleme, alt düğüm, alt eşleme]
	var leg_seg: Array = []
	var arm_len := 0.0
	var cs = pow(chh.x / 0.3 * chh.y / 0.24 * chh.z / 0.19, 1.0 / 3.0)   # gövdenin insan Susanoo'suna göre ölçüsü
	var own_arms: bool = OZ_KOL.has(rig.id) if rig.bl_sk != null else rig.id != "chomei"   # Chōmei'nin "kolları" böcek bacağı: silahı sırt kolları tutar
	for sd in ["Left", "Right"]:
		var hsx2 = 1.0 if sd == "Left" else -1.0
		var bside = -hsx2   # insan solu (+X) canavarın -X yanına düşer (baş / gövde 180° dönük)
		var ua = sn._bp(sd + "UpperArm"); var la = sn._bp(sd + "LowerArm"); var lh = sn._bp(sd + "Hand")
		var sh: Node3D = null
		var el: Node3D = null
		var han: Node3D = null
		for a in (n_arms if own_arms else []):
			if signf(float(a["side"])) == bside:
				sh = a["sh"]; el = a["el"]; han = a.get("hand")
		if sh == null:
			# sırttan çıkan Susanoo kolu: omuz kürek kemiğinin üstünde; gövdeyle aynı ölçüde (insan Susanoo'sunun kol oranı),
			# dinlenirken dirsek yukarı-dışa, ön kol ileri-yukarı: silah omuz üstünde hazır tutulur
			var S = Vector3(bside, 0, 0)
			var U0 = (Vector3.UP * 0.75 + S * 0.6 + Vector3(0, 0, 0.15)).normalized()
			var W0 = (Vector3(0, 0, -0.75) + Vector3.UP * 0.45 - S * 0.2).normalized()
			sh = Node3D.new()
			torso.add_child(sh)
			made.append(sh)
			sh.position = cc - f * chh.z * 0.9 + d * chh.y * 0.5 + S * chh.x * 0.7
			el = Node3D.new()
			sh.add_child(el)
			el.position = U0 * (la - ua).length() * cs * 1.15
			el.set_meta("v2", W0 * (lh - la).length() * cs * 1.15)
			back_arms.append({"sh": sh, "el": el, "side": bside, "u": U0, "w": W0})
		var v1b: Vector3 = _v1(el)
		var v2b: Vector3 = el.get_meta("v2") if el.has_meta("v2") else _lower_vec(el, v1b)
		var out1 = Vector3(bside, 0, 0)
		var r1 = _radius(sh, v1b) if not sh in made else v1b.length() * 0.19
		var r2 = _radius(el, v2b) if not sh in made else v2b.length() * 0.17
		var x1 = _limb_xf(ua, la, Vector3.UP, v1b, out1, maxf(r1 / 0.085, v1b.length() / 0.22 * 0.45) * 1.1, cs * 0.8)
		var x2 = _limb_xf(la, lh, Vector3.UP, v2b, out1, maxf(r2 / 0.08, v2b.length() / 0.25 * 0.45) * 1.1)
		if sh in made:
			x1 = _limb_xf(ua, la, Vector3.UP, v1b, out1, cs * 1.15)
			x2 = _limb_xf(la, lh, Vector3.UP, v2b, out1, cs * 1.15)
		arm_seg[sd] = [sh, x1, el, x2, han if not sh in made else null, v2b]
		eller[int(bside)] = [el, v2b * 1.35]
		arm_len = maxf(arm_len, v2b.length())
		if sn.tier >= 4:
			for lg in n_legs:
				if signf(float(lg["side"])) != bside:
					continue
				var hipn: Node3D = lg["hip"]; var kn: Node3D = lg["kn"]
				var ul = sn._bp(sd + "UpperLeg"); var ll = sn._bp(sd + "LowerLeg"); var ft = sn._bp(sd + "Foot")
				var lv1: Vector3 = _v1(kn)
				var lv2 = _lower_vec(kn, lv1)
				var lx1 = _limb_xf(ul, ll, Vector3(0, 0, 1), lv1, Vector3(0, 0, -1), maxf(_radius(hipn, lv1) / 0.125, 0.2) * 1.08)
				var lx2 = _limb_xf(ll, ft, Vector3(0, 0, 1), lv2, Vector3(0, 0, -1), maxf(_radius(kn, lv2) / 0.095, 0.2) * 1.08)
				leg_seg.append([sd, hipn, lx1, kn, lx2])
	# ---- parçaları yerleştir
	for rc in recs:
		var bone: String = rc[0]
		var mesh: Mesh = rc[1]
		var kind: int = rc[2]
		if bone == "Head":
			_put(n_head, mesh, kind, head_xf)
		elif bone in ["Chest", "UpperChest", "Neck", ""]:
			if rig.id == "isobu" and rig.bl_sk != null:
				continue   # kabuk göğsün yerini tutar: insan göğüslüğü kabuğun çevresinde boş küre gibi kalıyordu
			_put(torso, mesh, kind, chest_xf)
		elif bone == "Hips":
			if rig.bl_sk != null and not rig.id in ["shukaku", "son_goku"]:
				continue   # etek yalnız dik duran iki bacaklıda: yatay gövdede kuyruk dibinde kara halka, bacaksız Gyūki'de altta fıçı gibi duruyordu
			_put(n_hips, mesh, kind, hips_xf)
		else:
			var sd = "Left" if bone.begins_with("Left") else "Right"
			var rest = bone.substr(sd.length())
			if _is_arm(rest) and arm_seg.has(sd):
				if arm_seg[sd][4] != null and not rest.contains("Arm"):
					continue   # canavarın kendi eli plakaya bürünür; insan eldiveni pençenin üstünde havada duruyordu
				var up_ = rest.begins_with("UpperArm")
				var pm = _put(arm_seg[sd][0 if up_ else 2], mesh, kind, arm_seg[sd][1 if up_ else 3])
				if arm_seg[sd][0] in made:   # sırt kolunun altında canavar uzvu yok: Susanoo'nun kendi dolgun eti
					pm.material_override = [sn.mat, sn.gmat, Susanoo._eye_mat][kind]
			else:
				for ls in leg_seg:
					if ls[0] != sd:
						continue
					if rest.begins_with("UpperLeg"):
						_put(ls[1], mesh, kind, ls[2])
					elif rest.begins_with("LowerLeg"):
						_put(ls[3], mesh, kind, ls[4])
	# ---- silah: Susanoo'nun silahı kolun ucunda (kolu olmayan canavarda sırt kollarında)
	var wm: Array = Susanoo.W_MODEL.get(String(sn.cfg.get("weapon", "kilic")), ["", ""])
	if sn.tier >= 3:
		for k in 2:
			if String(wm[k]) == "":
				continue
			var sd = "Right" if k == 0 else "Left"
			if not arm_seg.has(sd):
				continue
			var el2: Node3D = arm_seg[sd][2]
			var x2b: Transform3D = arm_seg[sd][3]
			var hand = x2b * sn._bp(sd + "Hand")
			var yan := 1 if sd == "Right" else -1
			var wmesh: Mesh = CharacterModel.weapon_mesh(String(wm[k]))
			if wmesh == null:
				continue
			var ws = cs * 1.5 if arm_seg[sd][0] in made else maxf(arm_len / 0.25 * 0.5, cs * 0.9)
			# silah ağının namlusu +Z: dinlenirken yukarı (hafif öne) bakar, vuruşta ön kolla birlikte öne iner
			var blade = (Vector3(0, 0, -1) * 0.25 + Vector3.UP).normalized()
			var wx = Vector3.RIGHT
			var wy = blade.cross(wx).normalized()
			var han2: Node3D = arm_seg[sd][4]
			if han2 != null:   # kendi eli: sap avucun ortasında, ağız ön kola dik ve öne bakar; kesme yönü kolun indiği yön
				var vn: Vector3 = (arm_seg[sd][5] as Vector3).normalized()
				blade = Vector3(0, 0, -1) - vn * -vn.z
				if blade.length() < 0.2:
					blade = Vector3.UP - vn * vn.y
				blade = (blade.normalized() + vn * 0.3).normalized()
				wy = (vn - blade * vn.dot(blade)).normalized()
				wx = wy.cross(blade)
				var bl := Node3D.new()
				bl.name = "bilek"
				han2.add_child(bl)
				made.append(bl)
				bl.position = _orta(_verts(han2))
				bilekler.append({"n": bl, "eks": blade.cross(vn).normalized(), "side": yan})
				el2 = bl
				hand = Vector3.ZERO
				ws *= 1.7   # dev bedende silah, kolun değil gövdenin ölçüsünde
			var wi = MeshInstance3D.new()
			wi.mesh = wmesh
			wi.transform = Transform3D(Basis(wx * ws, wy * ws, blade * ws), hand)
			silahlar[yan] = wi
			wi.material_override = pmat
			wi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			el2.add_child(wi)
			made.append(wi)
	# ---- zırh canavarın bütün bedenini kaplar: gövde, uzuvlar ve kuyruklar Susanoo lamel plakasına bürünür (plaka canavarın
	# kendi biçimine oturur); yalnız yüz ince enerji katmanında kalır ki canavar tanınsın, üstüne kask gelir
	var film: ShaderMaterial = sn.bmat.duplicate()
	film.set_shader_parameter("all_a", 0.3)
	var plate: ShaderMaterial = pmat.duplicate()
	plate.set_shader_parameter("grid_k", 5.0)
	plate.set_shader_parameter("density", 1.4)
	if rig.bl_sk != null:   # tek parça deri: ağ kendi metresinde (ızgara ona göre), yüz başın yerinden ayrılır
		plate.set_shader_parameter("grid_k", 9.0 / maxf(0.001, (rig.bl_sk.global_transform.basis.get_scale().x / (n_hips.global_transform.basis.get_scale().x))))
		plaka = plate
		if sahip is Player:   # kendi canavarın: kameraya yakın plaka da gövdeyle birlikte şeffaflaşır
			plate.set_shader_parameter("near_fade", float(rig.get_meta("near_fade", rig.height_m * 1.1)))
	var tail_nodes: Array = []
	for tl in rig.tails:
		for seg in tl:
			if is_instance_valid(seg):
				tail_nodes.append(seg)
	for mi in rig.find_children("*", "MeshInstance3D", true, false):
		if mi in made or not mi.is_visible_in_tree():
			continue
		var nm = String(mi.get_parent().name).to_lower()
		if nm.begins_with("weak") or nm.begins_with("carpisma"):
			continue
		if rig.bl_sk != null:   # göz, ağız, diş, alev / sümük katmanı kendi görünüşünde kalır
			var ad := String(mi.name).to_lower()
			if ["eye", "mouth", "teeth", "fang", "flame", "slime", "lava", "fire", "sparks", "mane", "temple", "muzzle", "maw"].any(func(q2): return ad.contains(q2)):
				continue
		var in_head = false
		var q: Node = mi.get_parent()
		while q != null and q != rig:
			if q == rig.head:
				in_head = true
				break
			q = q.get_parent()
		if mi.has_meta("beast_head"):   # tek parça derili canavarın ayrı baş ağı
			in_head = true
		restored.append([mi, mi.material_overlay])
		mi.material_overlay = film if in_head else plate


static func _is_arm(rest: String) -> bool:
	for a in ARM_BONES:
		if rest.begins_with(a):
			return true
	return false


## Alt uzuv parçasının yönü ve boyu: düğümün kendi ağlarının en uzak ucuna doğru
func _lower_vec(n: Node3D, upper: Vector3) -> Vector3:
	if n.has_meta("v2"):
		return n.get_meta("v2")
	var vs = _verts(n)
	if vs.is_empty():
		return upper
	var m = Vector3.ZERO
	for v in vs:
		m += v
	m /= vs.size()
	if m.length() < 0.01:
		return upper
	var ax = m.normalized()
	var sp = _span(vs, ax)
	return ax * maxf(0.2, sp.x + sp.y)


## Uzuv parçasının kalınlığı: köşelerin eksene ortalama uzaklığı
func _radius(n: Node3D, v: Vector3) -> float:
	var vs = _verts(n)
	if vs.is_empty():
		return v.length() * 0.2
	var ax = v.normalized()
	var s := 0.0
	var c := 0
	for q in vs:
		var along = q.dot(ax)
		if along < 0.0 or along > v.length():
			continue
		s += (q - ax * along).length()
		c += 1
	return s / c if c > 0 else v.length() * 0.2


func _process(dt: float) -> void:
	t += dt
	if not is_instance_valid(rig) or not is_instance_valid(sn):
		return
	if sn.visible:
		sn.visible = false
	if plaka != null and not yuz.is_empty() and is_instance_valid(yuz[0]):
		var yn: Node3D = yuz[0]
		var ym: Vector3 = yn.to_global(yuz[1])
		plaka.set_shader_parameter("yuz", Vector4(ym.x, ym.y, ym.z, float(yuz[2]) * yn.global_transform.basis.get_scale().x))
	_vurus_izle()
	_iz_tik(dt)
	# sırt kolları: nefesle salınır; canavarın düz vuruşunda silahı geri çeker, hızla öne-aşağı indirir, ağırlıkla toplar
	var k = rig.action_k() if rig.action != "" else -1.0
	var FW = Vector3(0, 0, -1)
	for a in back_arms:
		var sh: Node3D = a["sh"] if is_instance_valid(a["sh"]) else null
		var el: Node3D = a["el"] if is_instance_valid(a["el"]) else null
		if not is_instance_valid(sh) or not is_instance_valid(el):
			continue
		var sd = float(a["side"])
		var S = Vector3(sd, 0, 0)
		var U: Vector3 = a["u"]
		var W: Vector3 = a["w"]
		var br = sin(t * 1.4 + sd * 0.8)
		var run = float(rig.run)
		var U1 = (U + Vector3.UP * 0.05 * br + S * 0.04 * br - FW * 0.25 * run).normalized()
		var W1 = (W + Vector3.UP * (0.08 * sin(t * 1.4 + sd * 0.8 - 0.7) + 0.2 * run * sin(t * 9.0 + sd))).normalized()
		var act = rig.action
		var on = k >= 0.0 and (act in ["bite", "slam", "charge"] or (act == "swipe_l" and sd < 0.0) or (act == "swipe_r" and sd > 0.0))
		if on:
			var Uw = (Vector3.UP * 0.6 + S * 0.5 - FW * 0.6).normalized()     # geri çekiş: silah başın arkasında
			var Ww = (Vector3.UP * 0.9 - FW * 0.45).normalized()
			var Us = (FW * 0.8 + Vector3.UP * 0.25 + S * 0.35).normalized()   # vuruş: kol öne uzanır, silah öne-aşağı iner
			var Ws = (FW * 0.9 - Vector3.UP * 0.5 - S * 0.25).normalized()
			if act.begins_with("swipe"):   # tek kol: omuzdan çaprazlama biçer (iki kolun birden indirmesinden ayrı görünür)
				Uw = (Vector3.UP * 0.35 + S * 1.0 - FW * 0.45).normalized()
				Ww = (Vector3.UP * 0.8 + S * 0.7 - FW * 0.2).normalized()
				Us = (FW * 0.85 + Vector3.UP * 0.1 - S * 0.15).normalized()
				Ws = (FW * 0.75 - Vector3.UP * 0.45 - S * 0.75).normalized()
			if k < 0.3:
				var e = 1.0 - pow(1.0 - k / 0.3, 2.0)
				U1 = U1.slerp(Uw, e); W1 = W1.slerp(Ww, e)
			elif k < 0.46:
				var e2 = pow((k - 0.3) / 0.16, 1.6)
				U1 = Uw.slerp(Us, e2); W1 = Ww.slerp(Ws, e2)
			elif k < 0.62:
				U1 = Us; W1 = (Ws - Vector3.UP * 0.25 * (k - 0.46) / 0.16).normalized()
			else:
				var e3 = smoothstep(0.0, 1.0, (k - 0.62) / 0.38)
				U1 = Us.slerp(U1, e3); W1 = (Ws - Vector3.UP * 0.25).normalized().slerp(W1, e3)
		var rs = Basis(Quaternion(U, U1))
		sh.basis = rs
		el.basis = Basis(Quaternion(W, (rs.inverse() * W1).normalized()))


# ================================================================== VURUŞ: iz, yer yarığı, çarpma
## Zırhın gücü: Susanoo'nun kademesi canavarın pençesine eklenir (oyuncu ve jinchūriki düşman aynı)
static func guc(r: BeastRig) -> float:
	var b = r.get_node_or_null("BeastSus") if is_instance_valid(r) else null
	return 1.0 + 0.16 * float(b.sn.tier) if b != null and is_instance_valid(b.sn) else 1.0


const VUR_K := {"swipe_l": 0.46, "swipe_r": 0.46, "bite": 0.46, "slam": 0.5, "tail": 0.46, "charge": 0.46}

## Canavarın hareketini izler: vuruş başlayınca silahın / pençenin izini, indiği anda çarpmayı çıkarır. Vuran oyuncu da olsa canavarın
## kendisi de olsa aynı yer.
func _vurus_izle() -> void:
	var a: String = rig.action
	if a != son_act or rig.action_t < son_t - 0.02:
		vurdu = not VUR_K.has(a)
		if VUR_K.has(a):
			var D: float = rig.action_dur
			var yanlar := [1] if a == "swipe_r" else ([-1] if a == "swipe_l" else ([1, -1] if a != "tail" else []))
			for y in yanlar:
				_iz_ac(y, D * 0.2, D * 0.62)
			if a == "tail":
				for i in range(0, rig.tails.size(), maxi(1, rig.tails.size() / 3)):
					_iz_ac(100 + i, D * 0.12, D * 0.8)
	son_act = a
	son_t = rig.action_t
	for b in bilekler:   # bilek: kalkarken geri kırık, inerken kolun doğrultusuna açılır (ağız hedefe varır)
		if not is_instance_valid(b["n"]):
			continue
		var hedef := 0.0
		if a == "slam" or a == "bite" or (a == "swipe_r" and b["side"] > 0) or (a == "swipe_l" and b["side"] < 0):
			var k := rig.action_k()
			hedef = lerpf(0.0, -0.45, smoothstep(0.0, 0.28, k)) if k < 0.3 else lerpf(-0.45, 0.85, smoothstep(0.3, 0.46, k)) if k < 0.62 else 0.85 * (1.0 - smoothstep(0.62, 1.0, k))
		(b["n"] as Node3D).basis = Basis(b["eks"], hedef)
	if not vurdu and rig.action_k() >= float(VUR_K.get(a, 0.46)):
		vurdu = true
		_vurus_ani(a)


func _vurus_ani(a: String) -> void:
	var h: float = rig.height_m
	var o := rig.global_position
	var f := -rig.global_transform.basis.z
	f.y = 0.0
	f = f.normalized()
	if a in ["slam", "bite"]:   # iki silah birden yere: önde yarık açılır, taş kalkar
		SusanooSaldiri.yarik(sn, o + f * h * 0.3, f, h * 0.7, h * 0.05, 0.25, 30.0)
		SusanooSaldiri.tas(sn, o + f * h * 0.5, 14, 9.0 + h * 0.2, h * 0.018)
	elif a.begins_with("swipe"):   # tek silah: ağzın yere değdiği yerde enine kesik
		var yn := f.cross(Vector3.UP).normalized() * (1.0 if a == "swipe_r" else -1.0)
		SusanooSaldiri.yarik(sn, o + f * h * 0.55 + yn * h * 0.22, (-yn + f * 0.25).normalized(), h * 0.45, h * 0.022, 0.12, 20.0)
		SusanooSaldiri.tas(sn, o + f * h * 0.55, 7, 6.0 + h * 0.15, h * 0.012)
	_dalga(a, o, f, h)
	if Game.world:
		Game.world.env.add_shake(0.55 if a in ["slam", "bite"] else 0.3)
	Sfx.play("whoosh", o + f * h * 0.4 + Vector3.UP * h * 0.3, 0.55, 0.6)
	if not is_instance_valid(sahip):
		return
	var n := 0
	for e in get_tree().get_nodes_in_group("fighters"):
		if n >= 8:
			break
		if not is_instance_valid(e) or e == sahip or not (e is Node3D) or e.is_dead() or not Combat.hostile(sahip, e):
			continue
		var v: Vector3 = e.global_position - o
		v.y = 0.0
		if v.length() > h * 0.92 or (a != "tail" and v.length() > h * 0.12 and v.normalized().dot(f) < 0.5):
			continue
		n += 1
		var eb := float(e.height) if "height" in e else 1.8
		_carpma(e.global_position + Vector3.UP * maxf(eb * 0.5, h * 0.05), f, clampf(h * 0.2, 4.0, 24.0) + eb * 0.3, 1.0 if a == "swipe_l" else -1.0)
	if n > 0:
		Sfx.play("hit_heavy", o + f * h * 0.45, 0.8, 0.75)


# ---- kesik izi: silahın gerçek ağzını (silahsız elde pençeyi, kuyrukta ucunu) kare kare izler; içi renk, ağzı beyaza yakın, geride söner
static var _iz_sh: Shader
func _iz_ac(yan: int, t0: float, t1: float) -> void:
	if _iz_sh == null:
		_iz_sh = Shader.new()
		_iz_sh.code = Game.sh("""shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
uniform vec4 renk : source_color = vec4(1.0);
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float g = 1.0 - UV.x;
	float ag = exp(-pow((UV.y - 0.88) / 0.075, 2.0));
	float ic = smoothstep(0.0, 0.9, UV.y);
	ALBEDO = mix(renk.rgb * 1.5, vec3(1.7), clamp(ag * g * 1.4, 0.0, 1.0));
	ALPHA = clamp(ic * ic * 0.5 * g * g + ag * g, 0.0, 1.0) * (1.0 - hd_sm(0.95, 1.0, UV.y));
}
""")
	var m := ShaderMaterial.new()
	m.shader = _iz_sh
	m.set_shader_parameter("renk", sn.color())
	var mi := MeshInstance3D.new()
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	get_tree().current_scene.add_child(mi)
	izler.append({"mi": mi, "yan": yan, "t": 0.0, "t0": t0, "t1": t1, "o": []})


func _uclar(yan: int) -> Array:
	if yan >= 100:
		var tl: Array = rig.tails[yan - 100]
		var u: Node3D = tl[tl.size() - 1]
		var q: Node3D = tl[maxi(0, tl.size() - 2)]
		return [q.global_position, u.global_position]
	var w = silahlar.get(yan)
	if w is MeshInstance3D and is_instance_valid(w):
		var bb: AABB = w.mesh.get_aabb()
		if bb.size.z >= maxf(bb.size.x, bb.size.y) * 0.6:
			return [w.to_global(Vector3(0, 0, bb.position.z + bb.size.z * 0.35)), w.to_global(Vector3(0, 0, bb.end.z))]
		return [w.to_global(Vector3.ZERO), w.to_global(Vector3(maxf(bb.size.x, bb.size.y) * 0.5, 0, 0))]
	var e: Array = eller.get(yan, [])
	if e.is_empty() or not is_instance_valid(e[0]):
		return []
	return [e[0].to_global(e[1] * 0.45), e[0].to_global(e[1])]


func _iz_tik(dt: float) -> void:
	const OMUR := 0.3
	for z in izler.duplicate():
		var mi: MeshInstance3D = z["mi"]
		if not is_instance_valid(mi):
			izler.erase(z)
			continue
		z["t"] += dt
		var t: float = z["t"]
		var o: Array = z["o"]
		if t >= z["t0"] and t <= z["t1"]:
			var u := _uclar(z["yan"])
			if not u.is_empty():
				o.append([t, u[0], u[1]])
		while not o.is_empty() and t - float(o[0][0]) > OMUR:
			o.pop_front()
		if t > z["t1"] + OMUR:
			mi.queue_free()
			izler.erase(z)
			continue
		if o.size() < 2:
			mi.mesh = null
			continue
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for i in o.size() - 1:   # kareler arası eğri: hızlı savuruşta köşeli çokgen görünmesin
			var p0: Array = o[maxi(0, i - 1)]; var p1: Array = o[i]; var p2: Array = o[i + 1]; var p3: Array = o[mini(o.size() - 1, i + 2)]
			for s in (5 if i == o.size() - 2 else 4):
				var w := s / 4.0
				st.set_uv(Vector2(clampf((t - lerpf(p1[0], p2[0], w)) / OMUR, 0.0, 1.0), 0.0))
				st.add_vertex((p1[1] as Vector3).cubic_interpolate(p2[1], p0[1], p3[1], w))
				st.set_uv(Vector2(clampf((t - lerpf(p1[0], p2[0], w)) / OMUR, 0.0, 1.0), 1.0))
				st.add_vertex((p1[2] as Vector3).cubic_interpolate(p2[2], p0[2], p3[2], w))
		mi.mesh = st.commit()


# ---- biçen hilal: ağzın süpürdüğü yay, gövdenin iki yanından taşar ve vuruşun yetiştiği yere kadar öne süzülür
static var _dl_sh: Shader
static var _dl_mesh: ArrayMesh
func _dalga(a: String, o: Vector3, f: Vector3, h: float) -> void:
	if _dl_sh == null:
		_dl_sh = Shader.new()
		_dl_sh.code = Game.sh("""shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
uniform vec4 renk : source_color = vec4(1.0);
uniform float t = 0.0;
void fragment() {
	float x = UV.x;                                   // yay boyunca 0..1
	float ac = smoothstep(0.0, 0.22, t * 1.6 - x * 0.35);   // bir uçtan öbürüne çizilir
	float son = 1.0 - smoothstep(0.45, 1.0, t);
	float uc = pow(max(0.0, sin(x * 3.14159)), 0.55);
	float ag = exp(-pow((1.0 - UV.y) / 0.13, 2.0));
	float ic = pow(UV.y, 1.7);
	float tel = 0.75 + 0.25 * sin(UV.y * 46.0 + x * 9.0);   // içte ağza koşut ince akış telleri
	ALBEDO = mix(renk.rgb * 1.6, vec3(1.9), clamp(ag * 1.3, 0.0, 1.0));
	ALPHA = clamp((ag + ic * 0.75 * tel) * uc * ac * son, 0.0, 1.0);
}
""")
		# kama kesitli hilal: iki kanat ağızda birleşir, geriye doğru açılır (düz halka olunca oyuncunun kamerasından çizgi kalıyordu)
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for s: float in [-1.0, 1.0]:
			for i in 40:
				var q: Array = []
				for x: float in [i / 40.0, (i + 1) / 40.0]:
					var an := lerpf(-1.25, 1.25, x)
					var kal := sin(x * PI)   # ortası kalın, uçları sivri
					var r0 := Vector3(sin(an), 0.0, -cos(an))
					q.append([Vector2(x, 0.0), r0 * (1.0 - 0.45 * kal) + Vector3.UP * s * 0.32 * kal])
					q.append([Vector2(x, 1.0), r0])
				for k in [0, 1, 3, 0, 3, 2]:
					st.set_uv(q[k][0])
					st.add_vertex(q[k][1])
		_dl_mesh = st.commit()
	var egimler: Array = {"swipe_r": [-0.5], "swipe_l": [0.5], "slam": [-0.95, 0.95], "bite": [-0.95, 0.95], "charge": [0.0]}.get(a, [])
	for e in egimler:
		var mi := MeshInstance3D.new()
		mi.mesh = _dl_mesh
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var m := ShaderMaterial.new()
		m.shader = _dl_sh
		m.set_shader_parameter("renk", sn.color())
		mi.material_override = m
		get_tree().current_scene.add_child(mi)
		var b := Basis.looking_at(f, Vector3.UP) * Basis(Vector3(0, 0, 1), float(e))
		var r := h * 1.7   # canavarı iki yandan sarar: arkadan bakan oyuncu gövdenin iki yanında görür
		mi.global_transform = Transform3D(b.scaled(Vector3.ONE * r), o + Vector3.UP * h * 0.85 - f * (r - h * 0.7))
		var isik := OmniLight3D.new()
		isik.light_color = sn.color().lerp(Color.WHITE, 0.3)
		isik.omni_range = h * 0.9
		isik.light_energy = 4.0
		mi.add_child(isik)
		isik.position = Vector3(0, 0, -0.9)
		var tw := mi.create_tween().set_parallel(true)
		tw.tween_method(func(x: float): m.set_shader_parameter("t", x), 0.0, 1.0, 0.5)
		tw.tween_property(mi, "global_position", mi.global_position + f * h * 0.42, 0.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_property(isik, "light_energy", 0.0, 0.4)
		tw.chain().tween_callback(mi.queue_free)


# ---- çarpma: hedefin üstünde biçen parlak kesik + saçılan kıvılcım + bir anlık ışık
static var _cp_sh: Shader
static var _cp_mesh: ArrayMesh
func _carpma(p: Vector3, yon: Vector3, boy: float, egim: float) -> void:
	if _cp_sh == null:
		_cp_sh = Shader.new()
		_cp_sh.code = Game.sh("""shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
uniform vec4 renk : source_color = vec4(1.0);
uniform float t = 0.0;
uniform float boy = 4.0;
uniform float egim = 1.0;
varying float tur;
void vertex() {
	tur = COLOR.r;
	vec3 cam = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
	if (tur < 0.5) {
		vec3 f = normalize(cam);
		vec3 r = normalize(cross(vec3(0.0, 1.0, 0.0), f));
		vec3 u = cross(f, r);
		vec3 ax = normalize(r * egim + u * 0.75);
		vec3 dk = cross(f, ax);
		float ac = 1.0 - pow(1.0 - clamp(t * 3.2, 0.0, 1.0), 3.0);
		VERTEX = ax * (UV.x * 2.0 - 1.0) * boy * 1.5 * ac + dk * (UV.y * 2.0 - 1.0) * boy * 0.2 + f * boy * 0.3;
	} else {
		vec3 d = NORMAL;
		float hz = COLOR.g;
		float r0 = boy * (0.25 + 1.7 * hz * (1.0 - exp(-4.5 * t)));
		vec3 q = d * (r0 + boy * 0.55 * hz * (1.0 - t) * UV.x) - vec3(0.0, boy * 1.3 * t * t, 0.0);
		vec3 yn = normalize(cross(d, cam - q) + vec3(0.0001));
		VERTEX = q + yn * (UV.y - 0.5) * boy * 0.06 * (1.0 - t);
	}
}
void fragment() {
	float y = abs(UV.y * 2.0 - 1.0);
	if (tur < 0.5) {
		float x = abs(UV.x * 2.0 - 1.0);
		float en = (1.0 - x * x) * (1.0 - smoothstep(0.35, 1.0, t));
		float oz = 1.0 - smoothstep(en * 0.12, en * 0.3 + 0.001, y);
		float hl = 1.0 - smoothstep(0.0, en + 0.001, y);
		ALBEDO = mix(renk.rgb * 1.7, vec3(2.0), oz);
		ALPHA = clamp(oz + hl * hl * 0.6, 0.0, 1.0);
	} else {
		ALBEDO = mix(vec3(1.9), renk.rgb * 1.8, clamp(t * 1.6 + 0.2, 0.0, 1.0));
		ALPHA = (1.0 - y) * (1.0 - t);
	}
}
""")
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var rng := RandomNumberGenerator.new()
		rng.seed = 7
		for i in 27:
			var d := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.25, 1), rng.randf_range(-1, 1)).normalized()
			for q in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
				st.set_color(Color(0.0 if i == 0 else 1.0, 0.4 + 0.6 * float((i * 7) % 26) / 26.0, 0))
				st.set_normal(d)
				st.set_uv(q)
				st.add_vertex(Vector3.ZERO)
		_cp_mesh = st.commit()
	var mi := MeshInstance3D.new()
	mi.mesh = _cp_mesh
	mi.custom_aabb = AABB(Vector3.ONE * -boy * 2.5, Vector3.ONE * boy * 5.0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := ShaderMaterial.new()
	m.shader = _cp_sh
	m.set_shader_parameter("renk", sn.color())
	m.set_shader_parameter("boy", boy)
	m.set_shader_parameter("egim", egim)
	mi.material_override = m
	get_tree().current_scene.add_child(mi)
	mi.global_position = p - yon * 0.4
	var isik := OmniLight3D.new()
	isik.light_color = sn.color().lerp(Color.WHITE, 0.35)
	isik.omni_range = boy * 3.5
	isik.light_energy = 5.0
	mi.add_child(isik)
	var tw := mi.create_tween().set_parallel(true)
	tw.tween_method(func(x: float): m.set_shader_parameter("t", x), 0.0, 1.0, 0.5)
	tw.tween_property(isik, "light_energy", 0.0, 0.35)
	tw.chain().tween_callback(mi.queue_free)
