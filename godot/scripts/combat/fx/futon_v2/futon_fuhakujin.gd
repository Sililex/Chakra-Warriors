extends RefCounted
## Fūton: Fūhakujin v2 (Fūton rehberi kart 025, palet B). Oynanış eskisiyle birebir (futon_g8.futon_fuhakujin):
## menzil 9, yüz hedefe, meşguliyet 0.6, sağ ele kılıç (0.6 sn), 0.2 sn'de "slash_a" 1.6 + önde 7 m / 25° / 2.5 m yay vuruşu
## (hasar 1.3, savurma 8, kanama 3).
## Görsel: plan/blender/futon/v2/futon_fuhakujin.py → data/fx_futon_fuhakujin.bin. Kılıç GÖRÜNMEZ: yalnız kenarında ince kırılma
## (arkadaki görüntü bükülür, renk yok); savuruş izi kılıç ucunun gerçek konumlarından her karede üretilir (yine yalnız kırılma) ve
## ucun geçtiği yerden toz kopar. Yalnız gerçek isabette kılıcın tam boyu bir an ince ağız çizgisiyle belirir ve hedefte tek kesik kalır.

const ID := "futon_fuhakujin"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/yardim_f21.gd")
const BOY := 2.6

const KIR_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
uniform sampler2D ekran : hint_screen_texture, filter_linear_mipmap;
instance uniform float guc = 1.0;
instance uniform float yuru = 2.0;
instance uniform float sonum = 0.0;
varying vec4 vc;
void vertex() {
	vc = COLOR;
}
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

void fragment() {
	float ke_k = 1.0;
	// görünmez bıçak: yalnız kenar şeridinde (UV.y uçları) arkadaki görüntü kayar; orta ve renk yok
	float m = 1.0 - abs(UV.y * 2.0 - 1.0);
	float d = min(yuru - vc.r, m - vc.r * 0.55 + 0.05);
	d = min(d, 1.0 - sonum * 1.3 - vc.r * 0.3);
	ke_k *= ke_ad(0.0, d); if (ke_k <= 0.004) { discard; }
	float kenar = 1.0 - smoothstep(0.0, 0.55, m);
	vec2 o = (NORMAL.xy * 0.018 + vec2(sin(UV.x * 38.0 - TIME * 22.0), cos(UV.x * 29.0 + TIME * 17.0)) * 0.004) * (0.25 + kenar) * guc;
	ALBEDO = textureLod(ekran, SCREEN_UV + o, 0.0).rgb;
	ALPHA = 1.0;
	ALPHA *= ke_k;
}
"""

static var _kir: ShaderMaterial = null


static func _kir_mat() -> ShaderMaterial:
	if _kir == null:
		var sh := Shader.new()
		sh.code = Game.sh(KIR_SH)
		_kir = ShaderMaterial.new()
		_kir.shader = sh
	return _kir


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 9.0)
	var d: Vector3 = pj._face(c, tt)
	pj.busy(c, 0.6)
	var ba = pj.bone_attach(c, "RightHand")
	var kn: Node3D = null
	if ba:
		kn = Node3D.new()
		kn.rotation_degrees = Vector3(0, 180, 0)   # Blender +Y (Godot -Z) → kemik ekinin +Z'si (silah ekseni)
		ba.add_child(kn)
		var kil := O.mi(v, "kilic", _kir_mat(), {"guc": 0.0, "yuru": 0.0})
		kil.name = "kil"
		kn.add_child(kil)
		var kb := Y.serit(v, "kabza", "B", {"akis": 10.0, "bosluk": 0.3, "yuru": 0.0})
		kn.add_child(kb)
		# parmaklar sapı kapatır: kabza akımı döner, kılıç kökten uca belirir (yalnız kırılma)
		var tik := Node3D.new()
		kn.add_child(tik)
		var kil_kutu := [kil]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		O.surec(tik, 0.6, func(x: float):
			var kil_can = VFX.canli(kil_kutu)
			kb.rotation.y += 0.25
			kb.set_instance_shader_parameter("yuru", 2.0 * clampf(x / 0.12, 0.0, 1.0))
			kb.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.25, 0.0, 1.0))
			if is_instance_valid(kil_can):
				kil_can.set_instance_shader_parameter("yuru", 2.0 * clampf((x - 0.05) / 0.15, 0.0, 1.0))
				kil_can.set_instance_shader_parameter("guc", 0.7 + 0.6 * clampf((x - 0.18) / 0.05, 0.0, 1.0) - 0.6 * clampf((x - 0.45) / 0.15, 0.0, 1.0)))
		pj.free_after(0.6, ba)
	Sfx.play("whoosh", c.global_position, 2.4, 0.3)   # kısa cam tınısı
	var tut := {"kn": kn}   # gecikmeli işler serbest kalmış düğümü yakalamasın (sözlükten okunur)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		pj.anim(c, "slash_a", 1.6)
		var k2 = tut["kn"]
		var kv: Node3D = k2 if k2 != null and is_instance_valid(k2) else null
		if kv:
			_iz(v, kv, c)
		var hs: Array = Combat.hit_zone(c, c.global_position, d, 7.0, 25.0, 2.5, pj.inf(c, ID, 1.3, {"knock": 8.0, "kind": "heavy", "element": "fuuton", "bleed": 3.0}))
		if not hs.is_empty():
			_belir(v, kv)
			for h in hs:
				if is_instance_valid(h):
					_kesik(v, h, d)
		Sfx.play("wind", c.global_position, 1.6, 0.6))


## Savuruş izi: kılıç kökü-ucu çiftleri her karede kaydedilir (son 0.12 sn), yalnız kırılma şeridi; ucun geçtiği yerden toz
static func _iz(v: Dictionary, kn: Node3D, c: Node3D) -> void:
	var im := ImmediateMesh.new()
	var mi := MeshInstance3D.new()
	mi.mesh = im
	mi.material_override = _kir_mat()
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.top_level = true
	O.sahne().add_child(mi)
	mi.global_transform = Transform3D.IDENTITY
	var kayit: Array = []   # [zaman, kök, uç]
	var yas := [0.0, 0.0]
	var tut := {"kn": kn, "c": c}   # kılıç eki 0.6 sn'de silinir: düğümler sözlükten okunur
	O.surec(mi, 0.42, func(x: float):
		yas[0] = x
		var k2 = tut["kn"]
		if x < 0.3 and k2 != null and is_instance_valid(k2):
			var gt: Transform3D = k2.global_transform
			kayit.append([x, gt * Vector3(0, 0, -0.5), gt * Vector3(0, 0, -BOY)])
			yas[1] += 1.0
			var uc: Vector3 = kayit[-1][2]
			if int(yas[1]) % 4 == 0:
				var g := FutonLib.floor_at(uc)
				if uc.y - g.y < 1.0:
					Y.toz(g + Vector3.UP * 0.1, 4, 0.2, Vector3.UP, 50.0, 1.0, 3.0, 0.7)
					var cc = tut["c"]
					O.YI.ekle(g, 1.0, O.YI.RUZGAR, 0.5, (uc - cc.global_position) if cc != null and is_instance_valid(cc) else Vector3.ZERO, 0.8)
				elif randf() < 0.5:
					Y.toz(uc, 2, 0.1, Vector3.UP * 0.3, 90.0, 0.5, 1.5, 0.5)   # kesilen havadaki ince toz
		while kayit.size() > 0 and x - float(kayit[0][0]) > 0.12:
			kayit.pop_front()
		im.clear_surfaces()
		if kayit.size() < 2:
			return
		im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
		var n := kayit.size()
		for i in n - 1:
			var a: Array = kayit[i]
			var b: Array = kayit[i + 1]
			var ra := clampf((x - float(a[0])) / 0.12, 0.0, 1.0)
			var rb := clampf((x - float(b[0])) / 0.12, 0.0, 1.0)
			var ua := float(i) / n
			var ub := float(i + 1) / n
			_k(im, a[1], Vector2(ua, 0.0), ra); _k(im, b[1], Vector2(ub, 0.0), rb); _k(im, b[2], Vector2(ub, 1.0), rb)
			_k(im, a[1], Vector2(ua, 0.0), ra); _k(im, b[2], Vector2(ub, 1.0), rb); _k(im, a[2], Vector2(ua, 1.0), ra)
		im.surface_end())
	mi.set_instance_shader_parameter("guc", 1.4)


static func _k(im: ImmediateMesh, p: Vector3, uv: Vector2, r: float) -> void:
	im.surface_set_color(Color(r, 0.0, 0.0, 1.0))
	im.surface_set_uv(uv)
	im.surface_set_normal(Vector3.UP)
	im.surface_add_vertex(p)


## Gerçek isabet: kılıcın tam boyu bir an ince ağız çizgisiyle belirir (0.05 sn), sonra yine görünmez
static func _belir(v: Dictionary, kn: Node3D) -> void:
	if kn == null or not is_instance_valid(kn):
		return
	var ag := Y.serit(v, "agiz", "B", {"akis": 3.0, "bosluk": 0.0})
	kn.add_child(ag)
	Y.oynat(ag, [ag], 0.02, 0.04, 0.1)


## Hedefte tek ince kesik (yalnız isabette)
static func _kesik(v: Dictionary, h: Node3D, d: Vector3) -> void:
	var boy := float(h.get("height")) if h.get("height") != null else 1.8
	var n := Node3D.new()
	O.sahne().add_child(n)
	var b := Y.taban(-d).rotated(d.normalized(), randf_range(-0.5, 0.5))
	n.global_transform = Transform3D(b, h.global_position + Vector3.UP * boy * 0.6 - d * 0.3)
	var m := Y.serit(v, "kesik", "B", {"akis": 6.0, "bosluk": 0.0})
	n.add_child(m)
	Y.oynat(n, [m], 0.03, 0.06, 0.16)
