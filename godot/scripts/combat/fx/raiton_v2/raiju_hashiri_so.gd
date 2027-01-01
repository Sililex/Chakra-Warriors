extends RefCounted
## Raijū Hashiri no Jutsu: Sō v2 (Raiton rehberi kart 048): iki yandan kapanan mavi tazı çifti. Palet D (canlı form).
## Oynanış eskisiyle birebir (raiton_g14.raiju_hashiri_so, Mangekyō tarzı): menzil 34, nişan (14 m yedek), meşguliyet 0.8, "cast";
## 0.3 sn'de "cast_out" + iki mermi: yön ±0.75 rad, çıkış yer + 0.9 (1.2 m önde), hız 26, ömür 2.2, hasar 0.5 (vuruş 6, ağır,
## sersemletme 0.9), güdüm 5.5, yarıçap 0.7; isabette ıslak zemin şoku 1.3 + sarsıntı 0.57. Her tazı kendi mermisi (biri diğerini söndürmez).
## Görsel: plan/blender/raiton/v2/raiju_hashiri_so.py → data/fx_raiju_hashiri_so.bin.
## Hazırlık: iki el arasındaki ortak odak iki burun çizgisine ayrılır. Koşu: uzun burunlu, göğsü önde tazı; dörtnal her kare,
## virajda iç omuz düşer, kuyruk dış tarafta denge kurar. Isırık: çene kendi yönünden kapanır, ağız boşluğu kısa yanar.

const ID := "raiju_hashiri_so"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")

const TAZI_SH := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.086, 0.337, 0.643);
uniform vec3 c1 : source_color = vec3(0.251, 0.788, 0.937);
uniform vec3 c2 : source_color = vec3(0.839, 1.0, 1.0);
instance uniform float sonum = 0.0;
instance uniform float parla = 0.0;
instance uniform float evre = 0.0;
varying vec4 vc;
float h1(float n) { uint krm_h = floatBitsToUint(n) * 1597334677u; krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
void vertex() {
	vc = COLOR;
	float a = floor(TIME * 18.0 + evre);
	VERTEX += NORMAL * (h1(a + floor(vc.r * 7.0) * 3.1 + vc.b * 5.0) - 0.5) * 0.014;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float r = h1(floor(UV.x * 10.0) * 13.0 + floor(UV.y * 8.0) * 7.0 + evre);
	float d = r - sonum * 1.05;
	float aw = max(fwidth(d), 1e-4);
	{ hd_k *= (hd_ken((d) - (-aw))); }
	ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
	
	float f = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float w = clamp(fwidth(f) * 0.75, 1e-4, 0.1);
	vec3 col = mix(c1, c0, smoothstep(0.64 - w, 0.64 + w, f));
	float wg = clamp(fwidth(vc.g) * 0.75, 1e-4, 0.1);
	float sirt = smoothstep(0.8 - wg, 0.8 + wg, vc.g) * (1.0 - smoothstep(0.58 - w, 0.58 + w, f));
	// koşu akımı: gövde boyunca öne kayan kısa açık bant
	float dal = fract(vc.r * 1.3 + TIME * 3.4 + evre * 0.1);
	float dw = max(fwidth(dal), 1e-3);
	float ak = (1.0 - smoothstep(0.08 - dw, 0.08 + dw, dal)) * smoothstep(0.4 - wg, 0.4 + wg, vc.g) * (1.0 - smoothstep(0.6 - w, 0.6 + w, f));
	col = mix(col, c2 * 1.5, clamp(sirt + ak, 0.0, 1.0));
	ALBEDO = mix(col, c2 * 1.6, parla);

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""
static var _tm: ShaderMaterial


static func tazi_mat() -> ShaderMaterial:
	if _tm == null:
		var sh := Shader.new()
		sh.code = Game.sh(TAZI_SH)
		_tm = ShaderMaterial.new()
		_tm.shader = sh
		var r: Array = O.AILE["D"]
		for k in 3:
			_tm.set_shader_parameter("c%d" % k, Color(r[k]))
	return _tm


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tgn = Jutsu._tg(c, t, 34.0)
	var aim = MsArts._aim_fn(c, tgn, 14.0)
	var d: Vector3 = MsArts._turn(c, aim.call())
	pj.busy(c, 0.8)
	MsArts._anim(c, "cast", 1.2)
	var vs := sqrt(maxf(1.0, VFX.yog))
	_odak(pj, v, c, d, vs)
	Sfx.play("chidori", c.global_position, 1.2)
	var hb := {"c": c, "tg": tgn}
	MsArts._later(0.3, func():
		var cc = hb["c"]
		if not MsArts._alive(cc):
			return
		var tg2 = hb["tg"] if is_instance_valid(hb["tg"]) else null
		MsArts._anim(cc, "cast_out", 1.4)
		for sgn in [-1.0, 1.0]:   # önce yana açılır, sonra hedefe kıvrılır
			var tz := Tazi.new()
			tz.kur(v, tazi_mat(), vs, sgn)
			var dir: Vector3 = d.rotated(Vector3.UP, sgn * 0.75)
			var from: Vector3 = Jutsu._ground(cc.global_position + dir * 1.2) + Vector3.UP * 0.9
			var pr = pj.shot(cc, from, dir, 26.0, tz, MsArts._inf(cc, ID, 0.5, {"knock": 6.0, "kind": "heavy", "element": "raiton", "stun": 0.9}), tg2, false, 2.2)
			var th := {"tz": tz}
			pr.on_hit = func(p: Vector3, h) -> void:
				if is_instance_valid(th["tz"]):
					th["tz"].isir(p)
				RaitonLib.wet_shock(p, 1.3)
				pj.shake(0.57)
				Sfx.play("bite", p, 1.2, 0.8)
				Sfx.play("zap", p, 1.1, 0.7)
			pr.homing_turn = 5.5
			pr.radius = 0.7)


## Hazırlık: iki avucun ortasında ortak odak, iki burun çizgisine ayrılır (0.32 sn), el nereye giderse oraya
static func _odak(pj, v: Dictionary, c: Node3D, d: Vector3, vs: float) -> void:
	var o := O.mi(v, "odak", O.simsek("D", 1.8), {"titre": 0.01, "sik": 24.0, "yuru": 0.0})
	O.sahne().add_child(o)
	var cw: WeakRef = weakref(c)
	O.surec(o, 0.34, func(x: float):
		var cx = cw.get_ref()
		if cx == null or not is_instance_valid(cx):
			o.visible = false
			return
		var p: Vector3 = (pj.live_hand(cx, true) + pj.live_hand(cx, false)) * 0.5
		var f: Vector3 = cx.face_dir() if cx.has_method("face_dir") else d
		o.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP).scaled(Vector3.ONE * vs * (0.6 + 0.6 * x / 0.34)), p)
		o.set_instance_shader_parameter("yuru", clampf(x / 0.2, 0.0, 1.0) * 1.05)
		o.set_instance_shader_parameter("sonum", clampf((x - 0.26) / 0.08, 0.0, 1.0)))


## Tazı: mermi kökünün çocuğu (yer + 0.9 m); yönü mermi hızından (yatay), dörtnal / viraj eğimi / kuyruk her kare
class Tazi extends Node3D:
	const OR := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
	var g: Node3D
	var bas: Node3D
	var cene: Node3D
	var bacak: Array = []    # [düğüm, evre, genlik]
	var kuyruk: Node3D
	var sgn := 1.0
	var faz := 0.0
	var yon := Vector3.ZERO
	var egim := 0.0
	var bitis := -1.0
	var parcalar: Array = []

	func kur(v: Dictionary, m: ShaderMaterial, vs: float, sgn_: float) -> void:
		sgn = sgn_
		g = Node3D.new()
		g.scale = Vector3.ONE * vs * 1.1
		g.position = Vector3(0, -0.9, 0)
		add_child(g)
		var gv := OR.mi(v, "govde", m)
		g.add_child(gv)
		parcalar.append(gv)
		var dm := OR.mi(v, "damar", OR.simsek("D", 1.6), {"titre": 0.02, "sik": 18.0})
		g.add_child(dm)
		parcalar.append(dm)
		bas = Node3D.new()
		bas.position = Vector3(0, 0.78, -0.5)
		g.add_child(bas)
		var bm := OR.mi(v, "bas", m)
		bas.add_child(bm)
		parcalar.append(bm)
		cene = Node3D.new()
		cene.position = Vector3(0, 0.2, -0.36)
		cene.rotation.x = -0.12
		bas.add_child(cene)
		var cm := OR.mi(v, "cene", m)
		cene.add_child(cm)
		parcalar.append(cm)
		for e in [["bacak_on", Vector3(0.12, 0.62, -0.38), 0.0], ["bacak_on", Vector3(-0.12, 0.62, -0.38), 0.35],
				["bacak_arka", Vector3(0.12, 0.64, 0.45), PI], ["bacak_arka", Vector3(-0.12, 0.64, 0.45), PI + 0.35]]:
			var p := Node3D.new()
			p.position = e[1]
			g.add_child(p)
			var lm := OR.mi(v, e[0], m)
			p.add_child(lm)
			parcalar.append(lm)
			bacak.append([p, e[2], 0.62 if e[0] == "bacak_on" else 0.55])
		kuyruk = Node3D.new()
		kuyruk.position = Vector3(0, 0.68, 0.58)
		g.add_child(kuyruk)
		var km := OR.mi(v, "kuyruk", m)
		kuyruk.add_child(km)
		parcalar.append(km)
		OR.isik(g, 1.2, 4.0, Color(0.45, 0.8, 1.0))

	func _process(dt: float) -> void:
		if bitis >= 0.0:
			bitis += dt
			var x := clampf((bitis - 0.12) / 0.3, 0.0, 1.0)
			for pc in parcalar:
				(pc as MeshInstance3D).set_instance_shader_parameter("sonum", x)
				(pc as MeshInstance3D).set_instance_shader_parameter("parla", 0.8 * maxf(0.0, 1.0 - bitis / 0.1))
			if bitis > 0.45:
				queue_free()
			return
		var pr := get_parent() as Node3D
		if pr == null:
			return
		var vel: Vector3 = pr.get("vel") if pr.get("vel") != null else Vector3.ZERO
		var flat := Vector3(vel.x, 0, vel.z)
		if flat.length() > 0.5:
			flat = flat.normalized()
			var don := 0.0
			if yon != Vector3.ZERO:
				don = yon.signed_angle_to(flat, Vector3.UP) / maxf(dt, 1e-3)
			yon = flat
			egim = lerpf(egim, clampf(don * 0.09, -0.4, 0.4), minf(1.0, dt * 10.0))
		if yon == Vector3.ZERO:
			return
		# yön: mermi kendi bakışını hıza göre kurar; tazı yalnız yatay yönü alır (yukarı / aşağı eğilmez), virajın içine yatar
		global_basis = Basis.looking_at(yon, Vector3.UP).rotated(yon, -egim)
		faz += dt * TAU * 3.3
		g.position.y = -0.9 + 0.045 * sin(faz * 2.0)
		g.rotation.x = 0.06 * sin(faz + 0.6)
		for b in bacak:
			(b[0] as Node3D).rotation.x = float(b[2]) * sin(faz + float(b[1]))
		bas.rotation.x = 0.08 * sin(faz * 2.0 + 1.0)
		kuyruk.rotation.y = lerpf(kuyruk.rotation.y, -sgn * 0.3 + egim * 0.8, minf(1.0, dt * 6.0))
		kuyruk.rotation.x = 0.18 * sin(faz - 1.2)
		cene.rotation.x = -0.12 - 0.15 * maxf(0.0, sin(faz * 0.5))

	## Isırık: dünyada kalır, çene kendi yönünden kapanır, ağız önünde kısa parlama, söner
	func isir(p: Vector3) -> void:
		if bitis >= 0.0:
			return
		bitis = 0.0
		var gt := global_transform
		reparent(OR.sahne())
		global_transform = gt
		cene.rotation.x = -0.7
		var tw := create_tween()
		tw.tween_property(cene, "rotation:x", -0.05, 0.06)
		var v := OR.yukle("raiju_hashiri_so")
		var ir := OR.mi(v, "isir", OR.simsek("D", 2.0), {"titre": 0.03, "sik": 30.0, "yuru": 0.0})
		OR.sahne().add_child(ir)
		ir.global_position = p
		ir.rotation.y = randf() * TAU
		OR.surec(ir, 0.22, func(x: float):
			ir.set_instance_shader_parameter("yuru", clampf(x / 0.04, 0.0, 1.0) * 1.05)
			ir.set_instance_shader_parameter("sonum", clampf((x - 0.06) / 0.16, 0.0, 1.0)))
