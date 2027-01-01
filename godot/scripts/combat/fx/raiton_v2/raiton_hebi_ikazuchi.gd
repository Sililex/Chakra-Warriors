extends RefCounted
## Raiton: Hebi Ikazuchi v2 (Raiton rehberi kart 041): yassı başlı takip yılanı. Palet D (canlı form).
## Oynanış eskisiyle birebir (raiton_g3.hebi_ikazuchi): meşguliyet 0.7, menzil 28, el noktası atış anında, 0.2 sn sonra mermi
## hız 22, ömür 2.4, hasar 1.4 (vuruş 10, ağır, sersemletme 0.8), güdüm 5.0, S kıvrımı (hız her tikte sin(yaş*14)*0.08 döner),
## çarpmada ıslak zemin şoku (1.0). Görsel: plan/blender/raiton/v2/raiton_hebi_ikazuchi.py → data/fx_raiton_hebi_ikazuchi.bin.
## Mermi kökü yalnız kafayı taşır (yön gerçek hızdan); beden dünyadaki gerçek izi omur omur izler (kuyruk virajı kesmez).
## Hazırlık: elde iki ince ışık gözü + aralarında üçgen alın. Hedefe yaklaşınca çene son anda açılır; ısırıkta iki sivri kıvılcım
## kapanır, kuyruk öne çekilir, beden kuyruktan başa söner.

const ID := "raiton_hebi_ikazuchi"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const OMUR := 12          # omur parçası
const ARA := 0.3          # omur aralığı (m, ölçek 1)
const BOYUN := 0.42       # kafa pivotundan ilk omura

## Canlı form gövdesi: kendi ışığıyla; ana renk, kenarda koyu kontur, sırtta açık omurga çizgisi, omurga boyunca kayan akım
const CANLI_SH := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.086, 0.337, 0.643);
uniform vec3 c1 : source_color = vec3(0.251, 0.788, 0.937);
uniform vec3 c2 : source_color = vec3(0.839, 1.0, 1.0);
instance uniform float sonum = 0.0;   // 0 tam, 1 söndü (kesik kenarla)
instance uniform float parla = 0.0;   // ısırık anı: tüm gövde bir an açılır
instance uniform float evre = 0.0;
instance uniform float kay = 0.0;     // omurun beden boyundaki yeri (akım dalgası buna göre kayar)
varying vec4 vc;
float h1(float n) { uint krm_h = floatBitsToUint(n) * 1597334677u; krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
void vertex() {
	vc = COLOR;
	// yüzey çıtırtısı: birkaç karede bir küçük kabarma (ana şekil sabit)
	float a = floor(TIME * 16.0 + evre);
	VERTEX += NORMAL * (h1(a + floor(vc.r * 6.0) * 3.1 + vc.b * 7.0) - 0.5) * 0.018;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float r = h1(floor(UV.x * 9.0) * 13.0 + floor(UV.y * 7.0) * 7.0 + evre);
	float d = vc.a * 0.55 + r * 0.45 - sonum * 1.05;
	float aw = max(fwidth(d), 1e-4);
	{ hd_k *= (hd_ken((d) - (-aw))); }
	ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
	
	float f = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float w = clamp(fwidth(f) * 0.75, 1e-4, 0.1);
	vec3 col = mix(c1, c0, smoothstep(0.66 - w, 0.66 + w, f));
	float wg = clamp(fwidth(vc.g) * 0.75, 1e-4, 0.1);
	float sirt = smoothstep(0.8 - wg, 0.8 + wg, vc.g) * (1.0 - smoothstep(0.6 - w, 0.6 + w, f));
	// akım: omurga boyunca baştan kuyruğa kayan açık dalga (kısa, keskin)
	float dal = fract(kay * 0.9 + vc.r * 0.3 - TIME * 2.6 + evre * 0.1);
	float dw = max(fwidth(dal), 1e-3);
	float ak = (1.0 - smoothstep(0.1 - dw, 0.1 + dw, dal)) * smoothstep(0.35 - wg, 0.35 + wg, vc.g);
	col = mix(col, c2 * 1.5, clamp(sirt + ak * (1.0 - smoothstep(0.66 - w, 0.66 + w, f)), 0.0, 1.0));
	ALBEDO = mix(col, c2 * 1.6, parla);

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""
static var _canli: ShaderMaterial


static func canli() -> ShaderMaterial:
	if _canli == null:
		var sh := Shader.new()
		sh.code = Game.sh(CANLI_SH)
		_canli = ShaderMaterial.new()
		_canli.shader = sh
		var r: Array = O.AILE["D"]
		for k in 3:
			_canli.set_shader_parameter("c%d" % k, Color(r[k]))
	return _canli


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 28.0)
	var from: Vector3 = pj.hand_pos(c, true)
	var vs := sqrt(maxf(1.0, VFX.yog))
	_hazirlik(pj, c, v, vs)
	Sfx.play("th_snake", from, 1.3, 0.7)
	var hb := {"c": c, "tt": tt}
	pj.after(0.2, func():
		var cc = hb["c"]
		var tt2 = hb["tt"] if is_instance_valid(hb["tt"]) else null
		if not pj.live(cc):
			return
		var bas := _kafa(v, vs)
		var pr = pj.shot(cc, from, pj.aim_at(cc, tt2, from), 22.0, bas, pj.inf(cc, ID, 1.4, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.8}), tt2, false, 2.4)
		var bd := Beden.new()
		bd.cm = canli()
		bd.kur(v, pr, bas, tt2, vs, from)
		O.sahne().add_child(bd)
		var bh := {"bd": bd}
		pr.on_hit = func(p: Vector3, h) -> void:
			if is_instance_valid(bh["bd"]):
				bh["bd"].isir(p)
			_carpma(pj, v, p, h, vs)
			RaitonLib.wet_shock(p, 1.0)
		pr.homing_turn = 5.0
		var age = {"t": 0.0}
		pr.on_tick = func(p: Projectile, dt: float) -> void:
			age["t"] += dt
			p.vel = p.vel.rotated(Vector3.UP, sin(age["t"] * 14.0) * 0.08)
		Sfx.play("chidori", from, 1.25, 0.8))


## Elde 0.2 sn: iki ince ışık gözü yanar, aralarında üçgen alın kapanır (kökten uca yürüyerek); el nereye giderse oraya
static func _hazirlik(pj, c: Node3D, v: Dictionary, vs: float) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	var gz := O.mi(v, "goz", O.simsek("D"), {"yuru": 0.0, "titre": 0.008, "sik": 22.0})
	var al := O.mi(v, "alin", O.simsek("D"), {"yuru": 0.0, "titre": 0.01, "sik": 22.0})
	n.add_child(gz)
	n.add_child(al)
	var cw: WeakRef = weakref(c)
	O.surec(n, 0.26, func(x: float):
		var cx = cw.get_ref()
		if cx == null or not is_instance_valid(cx):
			n.visible = false
			return
		var f: Vector3 = cx.face_dir() if cx.has_method("face_dir") else -cx.global_basis.z
		n.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP).scaled(Vector3.ONE * 0.75 * vs), pj.live_hand(cx, true) + Vector3.UP * 0.06 - f * 0.25)
		gz.set_instance_shader_parameter("yuru", clampf(x / 0.08, 0.0, 1.0) * 1.05)
		al.set_instance_shader_parameter("yuru", clampf((x - 0.06) / 0.12, 0.0, 1.0) * 1.05)
		var s := clampf((x - 0.2) / 0.06, 0.0, 1.0)
		gz.set_instance_shader_parameter("sonum", s)
		al.set_instance_shader_parameter("sonum", s))


## Mermi kökündeki kafa: üst kafa (pivot boyun) + çene (menteşe) + gözler + alın + ısırık kıvılcımları (gizli). -Z = burun
static func _kafa(v: Dictionary, vs: float) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	g.position = Vector3(0, 0, 0.45 * vs)
	g.scale = Vector3.ONE * vs
	kok.add_child(g)
	var bas := O.mi(v, "bas", canli())
	bas.name = "bas"
	g.add_child(bas)
	var cene := O.mi(v, "cene", canli())
	cene.name = "cene"
	cene.position = Vector3(0, -0.04, -0.05)
	cene.rotation.x = deg_to_rad(-6.0)
	g.add_child(cene)
	for ad in ["goz", "alin"]:
		g.add_child(O.mi(v, ad, O.simsek("D", 1.9), {"titre": 0.006, "sik": 20.0}))
	for ad in ["kiv_ust", "kiv_alt"]:
		var k := O.mi(v, ad, O.simsek("D", 2.0), {"titre": 0.02, "sik": 30.0})
		k.name = ad
		k.visible = false
		k.position = Vector3(0, 0.11 if ad == "kiv_ust" else -0.16, -0.72)
		g.add_child(k)
	var l := O.isik(g, 1.4, 4.5, Color(0.45, 0.8, 1.0))
	if l:
		l.position = Vector3(0, 0.25, -0.4)
	return kok


## Çarpma: yere yakınsa alçak yanık çatlağı (kendi meshi) + çimen yanığı; taşta / metalde kısa keskin kıvılcım; çift çıt
static func _carpma(pj, v: Dictionary, p: Vector3, h, vs: float) -> void:
	Sfx.play("zap", p, 1.35, 0.8)
	pj.after(0.07, func(): Sfx.play("zap", p, 1.6, 0.6))
	var uzak := O.kamera_uzak(p)
	if uzak < 45.0:
		var kv := O.kivilcim(10 if uzak < 18.0 else 4, 0.15, Vector3.UP, 70.0, 2.5, 6.0, ["D6FFFF", "40C9EF"])
		O.sahne().add_child(kv)
		kv.global_position = p
		kv.get_tree().create_timer(0.6).timeout.connect(kv.queue_free)
	var g: Vector3 = pj.gp(p)
	if p.y - g.y < 2.5:
		var iz := O.mi(v, "iz_yer", O.simsek("D", 1.3), {"titre": 0.015, "sik": 10.0})
		O.sahne().add_child(iz)
		iz.global_position = g + Vector3.UP * 0.03
		iz.rotation.y = randf() * TAU
		iz.scale = Vector3.ONE * 1.2 * vs
		O.surec(iz, 1.6, func(x: float):
			iz.set_instance_shader_parameter("yuru", clampf(x / 0.08, 0.0, 1.0) * 1.05)
			iz.set_instance_shader_parameter("guc", 1.0 - 0.6 * clampf(x / 0.5, 0.0, 1.0))
			iz.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 1.25, 0.0, 1.0)))
		O.YI.ekle(g, 1.6 * vs, O.YI.YANIK, 6.0)


## Dünyadaki iz: kafanın gerçek yolunu kaydeder, omurlar o yolun üstüne yay uzunluğuyla dizilir (köşe kesmez)
class Beden extends Node3D:
	const OR := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
	const OMUR := 12
	const ARA := 0.3
	const BOYUN := 0.42
	var cm: ShaderMaterial
	var v: Dictionary
	var prw: WeakRef
	var bas: Node3D
	var ttw: WeakRef
	var vs := 1.0
	var yol: Array = []       # en yeni başta (dünya)
	var omur: Array = []
	var damar: Array = []
	var kuyruk: MeshInstance3D
	var bitis := -1.0         # ısırıktan beri (sn); -1 uçuyor
	var cekme := 1.0          # kuyruk öne çekilirken 1 → 0
	var uzak := 0.0

	func kur(v_: Dictionary, pr: Node3D, bas_: Node3D, tt: Node3D, vs_: float, from: Vector3) -> void:
		v = v_
		prw = weakref(pr)
		bas = bas_
		ttw = weakref(tt) if tt else weakref(null)
		vs = vs_
		yol = [from]
		var M := OR.simsek("D", 1.5)
		for i in OMUR:
			var o := OR.mi(v, "govde", cm, {"kay": float(i) / OMUR})
			o.scale = Vector3.ONE * 0.001
			add_child(o)
			omur.append(o)
			if i % 2 == 1 and i < OMUR - 2:
				var d := OR.mi(v, "damar", M, {"titre": 0.02, "sik": 16.0 + i})
				d.scale = Vector3.ONE * 0.001
				add_child(d)
				damar.append([d, i, -1.0 if i % 4 == 1 else 1.0])
		kuyruk = OR.mi(v, "kuyruk", cm, {"kay": 1.0})
		kuyruk.scale = Vector3.ONE * 0.001
		add_child(kuyruk)

	## yolda geriye s metre: konum + teğet (başa doğru)
	func _yolda(s: float) -> Array:
		var kalan := s
		for i in range(yol.size() - 1):
			var a: Vector3 = yol[i]
			var b: Vector3 = yol[i + 1]
			var L := a.distance_to(b)
			if kalan <= L and L > 1e-4:
				return [a.lerp(b, kalan / L), (a - b) / L]
			kalan -= L
		var son: Vector3 = yol[yol.size() - 1]
		var t := Vector3.FORWARD
		if yol.size() > 1:
			t = ((yol[yol.size() - 2] as Vector3) - son).normalized()
		return [son, t]

	func _process(dt: float) -> void:
		var pr = prw.get_ref()
		if bitis < 0.0 and (pr == null or not is_instance_valid(pr) or not is_instance_valid(bas)):
			isir(yol[0])   # atan silindi / mermi çarpmadan söndü: beden yine kuyruktan söner
		var kp: Vector3 = bas.global_position if is_instance_valid(bas) else (yol[0] as Vector3)
		if bitis < 0.0 and pr != null and is_instance_valid(pr):
			# yeni yol noktası (başta); çok yakınsa yalnız baştakini güncelle
			if yol.is_empty() or kp.distance_to(yol[0]) > 0.06:
				yol.push_front(kp)
				if yol.size() > 400:
					yol.pop_back()
			else:
				yol[0] = kp
			uzak = OR.kamera_uzak(kp)
			_cene(pr, dt)
		elif bitis >= 0.0:
			bitis += dt
			cekme = maxf(0.0, 1.0 - bitis / 0.2)
			if bitis > 0.75:
				queue_free()
				return
		# omurlar: boyundan geriye yay uzunluğu (çekilirken aralık kısalır, kuyruk başa gelir)
		var son_s := 0.0
		for i in omur.size():
			var o: MeshInstance3D = omur[i]
			var s := (BOYUN + i * ARA) * vs * (0.15 + 0.85 * cekme)
			var r := _yolda(s)
			var oc := vs * (1.0 - 0.42 * float(i) / OMUR)
			var tg: Vector3 = r[1]
			if tg.length() < 0.01:
				tg = Vector3.FORWARD
			o.global_transform = Transform3D(Basis.looking_at(tg, Vector3.UP if absf(tg.y) < 0.98 else Vector3.RIGHT).scaled(Vector3.ONE * oc), r[0])
			son_s = s
		for e in damar:
			var d: MeshInstance3D = e[0]
			var o2: MeshInstance3D = omur[e[1]]
			d.visible = uzak < 30.0
			d.global_transform = o2.global_transform * Transform3D(Basis.from_scale(Vector3(e[2], 1, 1)), Vector3.ZERO)
		var rk := _yolda(son_s + 0.2 * vs * (0.15 + 0.85 * cekme))
		var tk: Vector3 = rk[1]
		if tk.length() < 0.01:
			tk = Vector3.FORWARD
		kuyruk.global_transform = Transform3D(Basis.looking_at(tk, Vector3.UP if absf(tk.y) < 0.98 else Vector3.RIGHT).scaled(Vector3.ONE * vs * 0.6), rk[0])
		# sönüm: kuyruktan başa (ısırıktan sonra)
		if bitis >= 0.0:
			var x := clampf((bitis - 0.12) / 0.5, 0.0, 1.0)
			for i in omur.size():
				var u := 1.0 - float(i) / OMUR
				(omur[i] as MeshInstance3D).set_instance_shader_parameter("sonum", clampf(x * 1.6 - u * 0.6, 0.0, 1.0))
			kuyruk.set_instance_shader_parameter("sonum", clampf(x * 2.0, 0.0, 1.0))
			for e in damar:
				(e[0] as MeshInstance3D).set_instance_shader_parameter("sonum", clampf(x * 2.2, 0.0, 1.0))
			if is_instance_valid(bas):
				var g: Node3D = bas.get_node_or_null("g")
				if g:
					for ch in g.get_children():
						if ch is MeshInstance3D and not String(ch.name).begins_with("kiv"):
							(ch as MeshInstance3D).set_instance_shader_parameter("sonum", clampf((bitis - 0.3) / 0.4, 0.0, 1.0))

	## Çene: hedef 3.2 m içine girince son anda açılır (yalnız görünüş)
	func _cene(pr: Node3D, dt: float) -> void:
		var g: Node3D = bas.get_node_or_null("g")
		if g == null:
			return
		var cn: Node3D = g.get_node_or_null("cene")
		if cn == null:
			return
		var tt = ttw.get_ref()
		var ac := false
		if tt != null and is_instance_valid(tt):
			var h := float(tt.get("height")) if tt.get("height") != null else 1.8
			ac = pr.global_position.distance_to((tt as Node3D).global_position + Vector3.UP * h * 0.55) < 3.2 * vs
		var hedef := deg_to_rad(-38.0 if ac else -6.0)
		cn.rotation.x = move_toward(cn.rotation.x, hedef, dt * 9.0)

	## Isırık: kafa dünyada kalır, çene kapanır, iki sivri kıvılcım kapanır, gövde bir an açılır
	func isir(p: Vector3) -> void:
		if bitis >= 0.0:
			return
		bitis = 0.0
		if not is_instance_valid(bas):
			return
		var gt := bas.global_transform
		bas.reparent(self)
		bas.global_transform = gt
		var g: Node3D = bas.get_node_or_null("g")
		if g == null:
			return
		var cn: Node3D = g.get_node_or_null("cene")
		if cn == null:
			return
		var ku: Node3D = g.get_node_or_null("kiv_ust")
		var ka: Node3D = g.get_node_or_null("kiv_alt")
		ku.visible = true
		ka.visible = true
		var c0 := cn.rotation.x
		var tw := create_tween()
		tw.tween_method(func(x: float):
			var u := clampf(x / 0.06, 0.0, 1.0)
			u = u * u
			cn.rotation.x = lerpf(c0, 0.0, u)
			ku.rotation.x = deg_to_rad(65.0) * (1.0 - u)
			ka.rotation.x = deg_to_rad(-65.0) * (1.0 - u)
			for k in [ku, ka]:
				(k as MeshInstance3D).set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.12, 0.0, 1.0))
			var pa := 0.9 * (1.0 - clampf(x / 0.1, 0.0, 1.0))
			for o in omur:
				(o as MeshInstance3D).set_instance_shader_parameter("parla", pa * 0.5)
			(g.get_node("bas") as MeshInstance3D).set_instance_shader_parameter("parla", pa)
			(cn as MeshInstance3D).set_instance_shader_parameter("parla", pa), 0.0, 0.22, 0.22)
