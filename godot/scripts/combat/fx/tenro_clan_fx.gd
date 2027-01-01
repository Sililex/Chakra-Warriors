class_name TenroClanFX
extends RefCounted
## Tenrō klanı (Mui'nin klanı; Narutopedia "Fire Release: Heavenly Prison — imprisonment technique used by Mui's clan").
## Kaynak: refs/mui/*.json (Narutopedia), refs/kusa/Heavenly_Prison_Fire_Sword.png, Great_Fire_Heavenly_Prison.png (Naruto the Movie: Blood Prison).
##  · Kusakage-ryū Happa Shō: göz takip edemeyecek hızda açık el + yumruk + tekme dizisi; son darbe baskı noktasına -> bayılma (Mui, Naruto'yu böyle bayılttı)
##  · Tenrō Kaken: sağ elde büyük alev, kılıç biçimini alır; eti kolayca deler, saplanan alev alır. Süreli dönüşüm, çok uzun bekleme (filmde 2 kez)
##  · Katon: Gōka Tenrō: Tenrō'nun büyük hedeflerde de işleyen güçlü sürümü; damgalanırken bütün beden alev alır. Satori'yi bastırıp Muku'yu
##    insan hâline döndürdü -> karşıdakinin dönüşümünü / canavar pelerinini / lanetli mührünü bastırır (Sennin modu Tenrō'ya zaten direnir: dokunmaz)
## Ateş görselleri Katon'un kendi dili (KatonLib: alev dili, topak, Storm patlaması, yanık; kullanıcı 2026-12-01 "bizim ateşten farklı"); damga, iz, tüy, kutu kendi gölgelendiricileri. AI eşitliği: oyuncu ve NPC aynı işlev (yakın dövüş kancası Combat.hit_sphere).

static var _streak_mat: ShaderMaterial = null
static var _point_mat: ShaderMaterial = null

## Happa Shō hız izi: darbe yönünde kavisli, uçta incelen krem-beyaz iz (yumruğun / tekmenin geçtiği yay)
const STREAK := """
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
instance uniform float i_t = 0.0;
instance uniform float i_bend = 0.0;
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	vec2 p = UV;
	float y = p.y - 0.5 - i_bend * (p.x - 0.5) * (p.x - 0.5) * 1.6;   // yay
	float w = mix(0.03, 0.2, p.x);                                     // kuyruk ince, baş kalın
	float body = smoothstep(w, w * 0.25, abs(y));
	float head = smoothstep(0.0, 0.35, p.x) * (1.0 - hd_sm(0.92, 1.0, p.x));
	float sweep = smoothstep(i_t * 1.6 - 0.6, i_t * 1.6, p.x);        // iz baştan kuyruğa söner
	vec3 col = mix(vec3(0.95, 0.88, 0.72), vec3(1.0), smoothstep(w * 0.6, 0.0, abs(y)));
	ALBEDO = col;
	ALPHA = body * head * (1.0 - sweep) * (1.0 - smoothstep(0.7, 1.0, i_t)) * 0.85;
}
"""

## Baskı noktası: tek parlak nokta + dört kısa ışın (temas anı), hemen söner
const POINT := """
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
instance uniform float i_t = 0.0;
void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float rays = max(hd_sm(0.06, 0.0, abs(p.x)) * smoothstep(1.0, 0.0, abs(p.y)), hd_sm(0.06, 0.0, abs(p.y)) * smoothstep(1.0, 0.0, abs(p.x)));
	float core = smoothstep(0.25, 0.0, r);
	float a = max(core, rays * (1.0 - i_t)) * (1.0 - smoothstep(0.5, 1.0, i_t));
	ALBEDO = mix(vec3(0.7, 0.85, 1.0), vec3(1.0), core);
	ALPHA = a;
}
"""

static func _mats() -> void:
	if _streak_mat != null:
		return
	var mk := func(code: String) -> ShaderMaterial:
		var sh := Shader.new()
		sh.code = Game.sh(code)
		var m := ShaderMaterial.new()
		m.shader = sh
		return m
	_streak_mat = mk.call(STREAK)
	_point_mat = mk.call(POINT)


static func _quad(sz: Vector2, mat: Material) -> MeshInstance3D:
	var q := QuadMesh.new()
	q.size = sz
	q.material = mat
	var mi := MeshInstance3D.new()
	mi.mesh = q
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


static func _scene(c: Node) -> Node:
	return c.get_tree().current_scene


# ================================================================== Kusakage-ryū Happa Shō
## KAYNAK (Blood Prison, _tmp/muiref f0Z9OgoaGa4 / nJQPIRF9TLY 0:10-0:20): Mui ayaklanmanın ortasında sakin; pelerini savrularak
## gelenlerin arasından kısa yan adımlarla süzülür, her birine tek bir hızlı açık avuç / yumruk / tekme; vurulan geriye uçar.
## Son darbe: dik açık avuç göğse ("Kusakage-ryū Happashō!") -> hedef uzağa savrulur, baskı noktası -> bayılma (Naruto'yu böyle bayılttı).
static func kusakage_happasho(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	_mats()
	var tt = pj.tg(c, t, 10.0)
	if tt == null or not pj.live(tt):
		if c is Player:
			Hud.msg(LazyFx.g("Lang").t("Happa Shō: vuracak kimse yok (yakın menzil)."), Color(1.0, 0.8, 0.5))
		return
	pj.busy(c, 1.4)
	var m: float = Jutsu._mult(c)
	# çevredeki diğer düşmanlar da (en çok 3): her birine yan adım + tek darbe, sonra asıl hedefe dönüş
	var others: Array = []
	for e in pj.enemies_near(c, c.global_position, 7.0):
		if e != tt and others.size() < 3:
			others.append(e)
	var seq: Array = others + [tt, tt, tt]
	var moves := ["jab", "kick", "cross", "hook", "kick", "cross"]
	for k in seq.size():
		var e: Node3D = seq[k]
		var last: bool = k == seq.size() - 1
		pj.after(0.05 + k * 0.17, func():
			if not pj.live(c) or not pj.live(e):
				return
			# yan adım: hedefin yanına (sağdan / soldan sırayla), gövde dönerek
			var to: Vector3 = e.global_position - c.global_position
			to.y = 0.0
			var side: Vector3 = to.normalized().cross(Vector3.UP) * (0.7 if k % 2 == 0 else -0.7)
			var stop: Vector3 = e.global_position - to.normalized() * 1.05 + side
			var tw := c.create_tween()
			tw.tween_property(c, "global_position", Vector3(stop.x, c.global_position.y, stop.z), 0.07)
			if c.has_method("face_to"):
				c.face_to(e.global_position)
			pj.anim(c, "push" if last else moves[k % moves.size()], 3.0 if not last else 2.0)
			var fw: Vector3 = to.normalized() if to.length() > 0.01 else Vector3.FORWARD
			var at: Vector3 = e.global_position + Vector3.UP * (1.3 if not moves[k % moves.size()] == "kick" or last else 0.8)
			_streak(c, at - fw * 0.3, fw, k)
			if last:
				var neck: Vector3 = e.global_position + Vector3.UP * 1.45
				var pt := _quad(Vector2(0.9, 0.9), _point_mat)
				_scene(c).add_child(pt)
				pt.global_position = neck - fw * 0.3
				var tw2 := pt.create_tween()
				tw2.tween_method(func(v: float): if is_instance_valid(pt): pt.set_instance_shader_parameter("i_t", v), 0.0, 1.0, 0.35)
				tw2.tween_callback(pt.queue_free)
				pj.hit(c, neck, 1.2, pj.inf(c, "kusakage_happasho", 0.6 * m, {"knock": 14.0, "launch": 3.5, "kind": "heavy", "hitstop": 0.1, "melee": true, "dir": fw}))
				var big: bool = float(e.get("size") if e.get("size") != null else 1.0) >= 2.0
				if pj.live(e):
					pj.st(e, "stun", 1.2 if big else 2.6)   # bayılma = sersem (oyunun işlediği durum)
					Combat.popup_text(e.global_position + Vector3.UP * 2.4, LazyFx.g("Lang").t("Baskı noktası!"), Color(0.8, 0.9, 1.0))
				Sfx.play("hit_heavy", neck, 1.0, 0.8)
				pj.shake(0.25)
			else:
				pj.hit(c, at, 1.2, pj.inf(c, "kusakage_happasho", 0.18 * m, {"knock": 9.0, "launch": 2.0, "kind": "heavy", "hitstop": 0.03, "melee": true, "dir": fw}))
				Sfx.play("punch", at, randf_range(1.0, 1.3), 0.6))


## Darbe izi: hedefe doğru, sırayla sağdan / soldan / aşağıdan gelen yaylar
static func _streak(c: Node3D, at: Vector3, fw: Vector3, k: int) -> void:
	var q := _quad(Vector2(1.7, 0.55), _streak_mat)
	_scene(c).add_child(q)
	var side: Vector3 = fw.cross(Vector3.UP).normalized()
	var roll: float = [0.0, 0.5, -0.9, 0.3, -0.4, 1.0, -0.2, 0.7, 0.0][k % 9]
	var xdir: Vector3 = fw
	var ydir: Vector3 = (Vector3.UP * cos(roll) + side * sin(roll)).normalized()
	var zdir: Vector3 = xdir.cross(ydir).normalized()
	q.global_transform = Transform3D(Basis(xdir, ydir, zdir), at - fw * 0.6)
	q.set_instance_shader_parameter("i_bend", [0.4, -0.5, 0.7, -0.3, 0.5, -0.7, 0.3, -0.4, 0.0][k % 9])
	var tw := q.create_tween()
	var q_k := [q]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	tw.tween_method(func(v: float): if is_instance_valid(VFX.canli(q_k)): VFX.canli(q_k).set_instance_shader_parameter("i_t", v), 0.0, 1.0, 0.22)
	tw.tween_callback(q.queue_free)


# ================================================================== Tenrō Kaken
## KAYNAK (Blood Prison, _tmp/muiref/hd_k.jpg): 1) sağ kol öne uzanır, avuç pençe gibi kıvrık; 2) avucun çevresinde mavi chakra yayları
## girdap gibi döner, avucun önünde iç içe büyüyen mavi halkalar; 3) halkalar avucun önünde iri, koyu turuncu, topak topak alev kütlesine
## döner ve kütle öne uzun bir alev bıçağına uzanır; 4) Mui atılıp bıçağı göğse saplar, alev sırttan fışkırır, beden baştan aşağı yanar;
## 5) yanan hedef bıçakla uzağa savrulur, alevler içinde düşer. Tek atışlık delip geçen saldırı (mod / kılıç süresi YOK).
static var _swirl_mat: ShaderMaterial = null
const SWIRL := """
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
instance uniform float i_t = 0.0;
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float a = atan(p.y, p.x);
	// girdap yayları (ilk yarı) -> iç içe genişleyen halkalar (ikinci yarı)
	float sw = hd_sm(0.06, 0.0, abs(fract((a / 6.2831) * 3.0 + r * 1.6 - TIME * 2.5) - 0.5) - 0.42) * smoothstep(1.0, 0.3, r) * smoothstep(0.05, 0.25, r);
	float ringk = clamp((i_t - 0.4) / 0.6, 0.0, 1.0);
	float rings = 0.0;
	for (int k = 0; k < 3; k++) {
		float rr = fract(ringk * 1.2 + float(k) * 0.33) * 0.95;
		rings += hd_sm(0.035, 0.0, abs(r - rr)) * (1.0 - rr);
	}
	float core = smoothstep(0.18, 0.0, r) * ringk;
	float a1 = mix(sw, rings + core, smoothstep(0.35, 0.55, i_t));
	ALBEDO = mix(vec3(0.25, 0.55, 1.0), vec3(0.85, 0.95, 1.0), clamp(rings + core, 0.0, 1.0));
	ALPHA = clamp(a1, 0.0, 1.0) * (1.0 - hd_sm(0.9, 1.0, i_t));
}
"""

static func tenro_kaken(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g10.gd").tenro_kaken(pj, c, t)


## Beden alevi (Katon dili): hedefin çevresinde dikey alev dilleri + bedenden kopan topaklar (dur sn); pal = Katon paleti
static func _body_burn(pj: PathJutsu, e: Node3D, pal: float, dur: float, scale := 1.0) -> void:
	var host: Node = e.get_tree().current_scene
	var hgt: float = float(e.get("height") if e.get("height") != null else 1.8)
	var R: float = maxf(0.5, float(e.get("radius") if e.get("radius") != null else 0.5) * 1.1) * scale
	for i in 8:
		var a := TAU * i / 8.0
		KatonLib.tongue(host, KatonLib.floor_at(e.global_position + Vector3(cos(a), 0, sin(a)) * R), hgt * randf_range(0.9, 1.3), maxf(0.45, R * 0.5), dur, Vector3.UP, Vector3.ZERO, pal, 3, 1.25)
	var e_kutu := [e]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(dur, 0.07, func(_i, _k):
		var e_can = VFX.canli(e_kutu)
		if not is_instance_valid(e_can):
			return
		for q in 2:
			var a := TAU * randf()
			KatonLib.fire_puff(host, e_can.global_position + Vector3(cos(a) * R * 0.6, randf_range(0.3, hgt), sin(a) * R * 0.6), 0.15 * R, 0.42 * R, 0.45, Vector3.UP * 2.8, pal, 1.2, 0.6), Callable())


# ================================================================== Katon: Gōka Tenrō
## KAYNAK (Blood Prison son dövüş, _tmp/muiref/hd_g.jpg 368-396 sn): KIZIL ATEŞ. Mui hedefe sıçrar (saçlar savrulur, bağırır),
## açık avucunu dik kaldırır, avuçta kızıl girdap patlar; avuç hedefin göğsüne basılır, temastan dışa kızıl ışın çizgileri fırlar,
## dev hedefin bütün gövdesi kızıl alev lekeleriyle kaplanır, ekran kızıla boğulur; canavar kızıl dikenli alevler içinde bastırılır.
static func katon_goka_tenro(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	_mats()
	var tt = pj.tg(c, t, 18.0)
	if tt == null or not pj.live(tt):
		if c is Player:
			Hud.msg(LazyFx.g("Lang").t("Gōka Tenrō: damgalanacak hedef yok."), Color(1.0, 0.7, 0.4))
		return
	pj.busy(c, 1.3)
	var host: Node = _scene(c)
	var CR: float = KatonLib.PAL_CRIMSON
	var tr: float = float(tt.get("radius") if tt.get("radius") != null else 0.5)
	var hgt: float = float(tt.get("height") if tt.get("height") != null else 1.8)
	# sıçrayış: hedefin göğüs hizasına (dev hedefte yukarı) yay çizerek
	var to: Vector3 = tt.global_position - c.global_position
	to.y = 0.0
	var fw: Vector3 = to.normalized() if to.length() > 0.01 else Vector3.FORWARD
	var land: Vector3 = tt.global_position - fw * (tr + 0.9)
	var p0: Vector3 = c.global_position
	var top: float = maxf(1.5, hgt * 0.45)
	if c.has_method("face_to"):
		c.face_to(tt.global_position)
	pj.anim(c, "jump", 1.4)
	var tw := c.create_tween()
	var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	tw.tween_method(func(v: float):
		var c_g: Node3D = VFX.canli(c_k)
		if is_instance_valid(c_g):
			c_g.global_position = p0.lerp(land, v) + Vector3.UP * (sin(v * PI) * top * 0.6 + v * maxf(0.0, hgt * 0.35 - 1.0)), 0.0, 1.0, 0.45).set_trans(Tween.TRANS_SINE)
	# avuçta kızıl girdap (yolda)
	var hand: Node3D = pj.bone_attach(c, "RightHand")
	preload("res://scripts/combat/fx/katon_g7.gd").goka_avuc(hand)
	pj.after(0.47, func():
		if not pj.live(tt) or not pj.live(c):
			return
		pj.anim(c, "push", 1.6)
		var chest: Vector3 = tt.global_position + Vector3.UP * hgt * 0.55
		preload("res://scripts/combat/fx/katon_g7.gd").goka_damga(pj, tt, chest, fw, tr, hgt)
		if c is Player or (Game.player != null and Game.player.global_position.distance_to(chest) < 25.0):
			_red_screen(c, 0.42, 0.6)
		Sfx.play("fire", chest, 0.55, 1.0)
		pj.shake(0.6)
		var m: float = Jutsu._mult(c) * Jutsu._elem_bonus(c, "katon")
		pj.hit(c, chest, tr + 1.4, pj.inf(c, "katon_goka_tenro", 1.0 * m, {"knock": 0.0, "launch": 0.0, "kind": "heavy", "burn": 3.0, "element": "katon"}))
		if pj.live(tt):
			var jh = tt.get("jin_host")
			suppress(tt)
			var who: Node3D = tt
			if jh != null and is_instance_valid(jh) and pj.live(jh):
				who = jh   # canavar formu dağıldı: damga geri dönen jinchūriki'ye
			if pj.live(who):
				LazyFx.g("TenroFX").brand(pj, c, who))


## Kaynak: ekran kızıla boğulur (Gōka Tenrō temas anı) — kısa yarı saydam kızıl katman
static func _red_screen(c: Node, a: float, dur: float) -> void:
	var cl := CanvasLayer.new()
	cl.layer = 5
	var cr := ColorRect.new()
	cr.color = Color(0.8, 0.04, 0.04, a)
	cr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cr.set_anchors_preset(Control.PRESET_FULL_RECT)
	cl.add_child(cr)
	c.get_tree().current_scene.add_child(cl)
	var tw := cr.create_tween()
	tw.tween_property(cr, "color:a", 0.0, dur).set_delay(0.12)
	tw.tween_callback(cl.queue_free)


## Bastırma (kanon: Gōka Tenrō Satori'yi bastırıp Muku'yu insan hâline döndürdü): canavar pelerini / tam dönüşüm, lanetli mühür söner.
## Oyuncu ve NPC aynı kural. Sennin modu dokunulmaz (Tenrō'ya zaten kısmen direnir).
static func suppress(tt: Node) -> void:
	var gone := false
	if tt is Player:
		var md = tt.combat.modes if tt.get("combat") != null else null
		if md != null and bool(md.get("beast")):
			md._end_beast()
			gone = true
		for b in ["juin1", "juin2"]:
			if Buffs.has(b):
				Buffs.remove(b)
				gone = true
	elif tt.get("jin_host") != null and is_instance_valid(tt.get("jin_host")):
		LazyFx.g("EnemyJin").form_broken(tt)   # düşman jinchūriki'nin tam dönüşümü: form dağılır, jinchūriki bitkin geri gelir
		gone = true
	else:
		var form = (tt.get_meta("jin_form") if tt.has_meta("jin_form") else null)
		if form != null and is_instance_valid(form):
			LazyFx.g("EnemyJin").form_broken(form)
			gone = true
		if int(tt.get_meta("jin_lvl", 0)) > 0:
			LazyFx.g("EnemyJin").clear_cloak(tt)
			tt.set_meta("jin_lvl", 0)
			tt.set_meta("jin_spent", true)
			gone = true
		var bf = tt.get("buffs")
		if bf is Dictionary:
			for b in ["juin1", "juin2", "beast"]:
				if (bf as Dictionary).has(b):
					(bf as Dictionary).erase(b)
					gone = true
	if gone and is_instance_valid(tt):
		Combat.popup_text((tt as Node3D).global_position + Vector3.UP * 2.6, LazyFx.g("Lang").t("Dönüşüm bastırıldı!"), Color(1.0, 0.55, 0.3))


# ================================================================== Kuchiyose: Sōtō Kaenken (Hōzuki Kalesi bekçi köpeği)
## Kanon (Narutopedia "Hōzuki Castle's Ninken"; Mui / Mujō / Benga): müdürden müdüre geçen çağrı. Dev ama çok hızlı, iki bağımsız baş,
## ağızlardan güçlü alev, kayayı yarıp geçer, kokudan iz sürer -> önce çağıranın Tenrō damgası vurduğu kaçağın peşine düşer.
const HOUND_DEF := {"name": "Hōzuki no Bannin", "model": "hozuki_hound", "h": 8.0, "hp": 1100.0, "role": "giant", "dmg": 45.0, "speed": 24.0,
	"lines": ["Kokusu burnumda. Zindandan kaçan olmaz.", "İki ağzım da aç!"]}

static func kuchiyose_sototo_kaenken(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g10.gd").sototo(pj, c, t)


# ================================================================== Tenrō Kai (damga çözme)
## Kanon (Benga; Narutopedia: "başkasının vurduğu Tenrō çözülebilir"): kendi bedenindeki ya da yanındaki dostundaki Tenrō damgasını, chakra
## mührünü ve mühür bağını çözer. Bantlar akkor olup kül gibi dağılır.
static func tenro_kai(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	_mats()
	pj.busy(c, 0.6)
	pj.anim(c, "cast_out", 1.4)
	var who: Array = []
	for f in c.get_tree().get_nodes_in_group("fighters"):
		if not pj.live(f) or f.global_position.distance_to(c.global_position) > 8.0:
			continue
		if f != c and Combat.hostile(c, f):
			continue
		var sealed: bool = f.has_meta("tenro") or (f.has_method("has_status") and (f.has_status("sealed") or f.has_status("bind")))
		if sealed:
			who.append(f)
	if who.is_empty():
		if c is Player:
			Hud.msg(LazyFx.g("Lang").t("Tenrō Kai: çözülecek bir mühür yok."), Color(1.0, 0.8, 0.5))
		return
	for f in who:
		var rc = (f.get_meta("tenro") if f.has_meta("tenro") else null)
		if rc is Dictionary and is_instance_valid(rc.get("node")):
			var hn: Node = rc["node"]
			for q in hn.get_children():
				if q is MeshInstance3D:
					q.set_instance_shader_parameter("i_glow", 1.0)
			c.get_tree().create_timer(0.35).timeout.connect(func():
				if is_instance_valid(hn):
					hn.queue_free())
		f.remove_meta("tenro")
		var st = f.get("statuses")
		if st is Dictionary:
			(st as Dictionary).erase("sealed")
			(st as Dictionary).erase("bind")
		# kül gibi dağılan mühür kırıntıları (yukarı)
		for k in 8:
			var e := _quad(Vector2(0.18, 0.18), _point_mat)
			_scene(c).add_child(e)
			var st0: Vector3 = f.global_position + Vector3(randf_range(-0.3, 0.3), randf_range(0.8, 1.6), randf_range(-0.3, 0.3))
			e.global_position = st0
			var tw := e.create_tween()
			tw.set_parallel(true)
			tw.tween_property(e, "global_position", st0 + Vector3(randf_range(-0.4, 0.4), randf_range(1.0, 1.8), randf_range(-0.4, 0.4)), 0.7)
			var e_k := [e]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
			tw.tween_method(func(v: float): if is_instance_valid(VFX.canli(e_k)): VFX.canli(e_k).set_instance_shader_parameter("i_t", v), 0.0, 1.0, 0.7)
			tw.chain().tween_callback(e.queue_free)
		Combat.popup_text(f.global_position + Vector3.UP * 2.3, LazyFx.g("Lang").t("Mühür çözüldü"), Color(1.0, 0.75, 0.45))
	Sfx.play("fire", c.global_position, 1.5, 0.4)


# ================================================================== Katon: Enben (ateş kırbacı)
## Kanon (Benga: "kırbaç gibi uzun bir ateş akıntısı yönetir"): elden çıkan esnek alev akıntısı önde geniş bir yay çizerek savrulur;
## yay boyunca herkesi yakar, tek hedefe dolanırsa onu kullanıcıya doğru çeker.
const WHIP_N := 16
const WHIP_LEN := 13.0

static func katon_enben(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g5.gd").enben(pj, c, t)


# ================================================================== Katon: Tenka (mühürle tutuşturma)
## Kanon (Benga: el mühürleriyle tutuşturma yaratır — Kokuri'nin şartlı tahliye belgesini yaktı): mermi yok; mühür biter bitmez hedefin
## bulunduğu yer alev alır: kaçılacak mermi yok. Küçük hasar, uzun yanık.
static func katon_tenka(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	_mats()
	var tt = pj.tg(c, t, 22.0)
	if tt == null or not pj.live(tt):
		if c is Player:
			Hud.msg(LazyFx.g("Lang").t("Tenka: tutuşturacak hedef yok."), Color(1.0, 0.8, 0.5))
		return
	pj.busy(c, 0.4)
	if c.has_method("face_to"):
		c.face_to(tt.global_position)
	var at: Vector3 = pj.gp(tt.global_position)
	var K8 = preload("res://scripts/combat/fx/katon_g8.gd")
	K8.tenka_nokta(_scene(c), tt.global_position + Vector3.UP * 1.0)
	pj.after(0.12, func():
		if not pj.live(tt):
			return
		K8.tenka_alev(_scene(c), at, tt)
		var m: float = Jutsu._mult(c) * Jutsu._elem_bonus(c, "katon")
		tt.take_hit(pj.inf(c, "katon_tenka", 0.35 * m, {"knock": 0.5, "kind": "light", "burn": 7.0}))
		Sfx.play("fire", at, 1.3, 0.8))


# ================================================================== Gokuraku no Hako (Box of Ultimate Bliss)
## Kanon (Narutopedia "Box of Ultimate Bliss", "Satori"; refs/mui/Box_of_Ultimate_Bliss.png, Satori.png): her yüzünde ağzı ardına kadar açık
## şeytan maskesi olan dev kömür karası kutu. Açmak muazzam chakra ister (Muku'nunki yetmedi; bir jinchūriki'nin chakrası açtı).
## Açılınca kutunun kuklası Satori çıkar: başsız, göğsünde kemik dişli ağız, kara tüylü kanatlar; düşmanları yakalayıp kutuya atar,
## kutuya atılanlar müttefik olur. Kimse kontrol etmezse çılgına döner ve her şeyi içine çeker. Kukla geri itilince ya da aracı (çağıran)
## ölünce kutu kapanır. Oyunda: jinchūriki ya da 2500+ azami chakra şart; kutu 14 sn açık; chakra bedeli sürer; chakra biterse çılgın.
const BOX_DUR := 14.0
const BOX_R := 15.0
const BOX_CHAKRA := 2500.0
const BOX_COL := Color(0.2, 0.19, 0.21)

static var _void_mat: ShaderMaterial = null
static var _feather_mat: ShaderMaterial = null

## Satori tüyü: kara, ortası koyu damarlı, uçları sivri tüy (UV.y boyuna)
const FEATHER_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float x = UV.x * 2.0 - 1.0;
	float y = UV.y;
	float w = sin(y * 3.14159) * 0.95;
	{ hd_k *= (hd_ken((w) - (abs(x)))); }
	float vane = hd_ken((fract((y + abs(x) * 0.35) * 14.0)) - (0.5));
	vec3 c = mix(vec3(0.08, 0.07, 0.1), vec3(0.18, 0.15, 0.22), vane * 0.6);
	c = mix(c, vec3(0.5, 0.45, 0.5), hd_sm(0.08, 0.0, abs(x)));
	ALBEDO = c;
	if (hd_k < 0.5) { discard; }
}
"""

## Ağızların içi: dönerek içe akan kara-mor boşluk
const VOID_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	{ hd_k *= (hd_ken((1.0) - (r))); }   // oval ağız (dudak halkasının içi)
	float a = atan(p.y, p.x) + TIME * 2.5 - r * 6.0;
	float arms = 0.5 + 0.5 * sin(a * 3.0);
	vec3 c = mix(vec3(0.02, 0.0, 0.04), vec3(0.32, 0.1, 0.42), arms * smoothstep(1.0, 0.2, r) * 0.7);
	ALBEDO = c;
	if (hd_k < 0.5) { discard; }
}
"""


static func _box_mesh() -> ArrayMesh:
	var b := MB.new()
	var S := 6.0
	b.add("box", Vector3(0, S * 0.5, 0), Vector3(S, S, S), BOX_COL)
	var relief := BOX_COL.lightened(0.12)
	for k in 4:
		var yaw := k * 90.0
		var bs := Basis(Vector3.UP, deg_to_rad(yaw))
		var f := func(v: Vector3) -> Vector3: return bs * v
		var z := -S * 0.5 - 0.05
		# kaş çıkıntısı yanlara kanat gibi açılır, göz çukurları, burun, ardına kadar açık oval ağız (içi ayrı: boşluk)
		b.add("box", f.call(Vector3(0, S * 0.74, z - 0.12)), Vector3(S * 0.72, S * 0.09, 0.3), relief, Vector3(0, yaw, 0))
		for sx in [-1.0, 1.0]:
			b.add("box", f.call(Vector3(sx * S * 0.3, S * 0.8, z - 0.1)), Vector3(S * 0.24, S * 0.07, 0.24), relief, Vector3(0, yaw, -18.0 * sx))
			b.add("sphere", f.call(Vector3(sx * S * 0.15, S * 0.66, z - 0.02)), Vector3(S * 0.14, S * 0.07, 0.12), BOX_COL.darkened(0.6), Vector3(0, yaw, 0), 10)
			b.add("box", f.call(Vector3(sx * S * 0.47, S * 0.5, z - 0.08)), Vector3(0.35, S * 0.9, 0.3), relief.darkened(0.05), Vector3(0, yaw, 0))   # kenar sütunu
			for j in 9:
				b.add("sphere", f.call(Vector3(sx * S * 0.47, S * 0.1 + j * S * 0.1, z - 0.26)), Vector3(0.28, 0.2, 0.18), relief.lightened(0.05), Vector3(0, yaw, 0), 6)   # boncuk
		b.add("sphere", f.call(Vector3(0, S * 0.58, z - 0.18)), Vector3(S * 0.1, S * 0.1, 0.35), relief, Vector3(0, yaw, 0), 10)   # burun
		b.add("torus", f.call(Vector3(0, S * 0.34, z - 0.1)), Vector3(S * 0.5, S * 0.42, 0.5), relief, Vector3(90, yaw, 0), 20)    # ağız dudağı
	return b.build(Props.toon())


static func _satori_mesh() -> ArrayMesh:
	var b := MB.new()
	var dk := Color(0.24, 0.21, 0.27)
	var bone := Color(0.93, 0.9, 0.82)
	var claw := Color(0.75, 0.6, 0.45)
	b.add("sphere", Vector3(0, 0, 0), Vector3(2.2, 2.4, 1.6), dk, Vector3.ZERO, 14)          # başsız gövde (tüylü)
	b.add("sphere", Vector3(0, 0.1, -0.7), Vector3(1.1, 0.55, 0.4), Color(0.05, 0.02, 0.04), Vector3.ZERO, 12)   # göğüsteki ağız
	for k in 6:
		var u := (k / 5.0) * 2.0 - 1.0
		b.add("cone", Vector3(u * 0.45, -0.05 - absf(u) * 0.08, -0.85), Vector3(0.12, 0.45 + (0.25 if absf(u) > 0.6 else 0.0), 0.12), bone, Vector3(180, 0, 0), 6)   # kemik dişler
	for sx in [-1.0, 1.0]:
		# kanat: omuzdan açılan uzun tüy yelpazesi
		for j in 7:
			var a := deg_to_rad(20.0 + j * 14.0)
			var L := 4.2 - j * 0.3
			b.add("box", Vector3(sx * (1.0 + cos(a) * L * 0.5), 0.8 + sin(a) * L * 0.5, 0.3), Vector3(L, 0.5, 0.06), dk.darkened(0.1 + j * 0.03), Vector3(0, 0, sx * rad_to_deg(a)))
		# sıska kollar ve kemiksi pençeler
		b.add("cyl", Vector3(sx * 0.9, -1.3, -0.2), Vector3(0.18, 1.8, 0.18), dk, Vector3(0, 0, sx * 12.0), 6)
		for f in 3:
			b.add("cone", Vector3(sx * (1.1 + f * 0.1), -2.35, -0.25 + f * 0.12), Vector3(0.08, 0.5, 0.08), claw, Vector3(180, 0, 0), 5)
		b.add("cyl", Vector3(sx * 0.4, -2.0, 0.2), Vector3(0.14, 1.6, 0.14), dk, Vector3.ZERO, 6)   # bacak
	b.add("cyl", Vector3(0, -1.0, 0.9), Vector3(0.08, 2.6, 0.08), dk, Vector3(40, 0, 0), 5)        # ince kuyruk
	return b.build(Props.toon())


static func gokuraku_no_hako(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	_mats()
	if _void_mat == null:
		var sh := Shader.new()
		sh.code = Game.sh(VOID_SH)
		_void_mat = ShaderMaterial.new()
		_void_mat.shader = sh
	var mc: float = float(c.get("max_chakra")) if c.get("max_chakra") != null else 0.0
	var jin: bool = (c is Player and String(Game.profile.get("jinchuriki", "")) != "") or (c.get("arch") is Dictionary and (c.arch as Dictionary).has("beast"))
	if not jin and mc < BOX_CHAKRA:
		if c is Player:
			Hud.msg(LazyFx.g("Lang").t("Kutuyu açmaya chakran yetmiyor: bir jinchūriki'nin chakrası ya da 2500 azami chakra gerekir."), Color(1.0, 0.6, 0.5))
		return
	pj.busy(c, 1.2)
	pj.anim(c, "cast_in", 1.0)
	var fw: Vector3 = pj.fwd(c, t)
	var at: Vector3 = pj.gp(c.global_position + fw * 11.0)
	var box := Node3D.new()
	_scene(c).add_child(box)
	box.global_position = at - Vector3.UP * 7.0
	box.look_at(box.global_position - fw, Vector3.UP)
	var bm := MeshInstance3D.new()
	bm.mesh = _box_mesh()
	box.add_child(bm)
	for k in 4:   # ağızların içi: dönen boşluk
		var q := _quad(Vector2(2.6, 2.2), _void_mat)
		box.add_child(q)
		var bs := Basis(Vector3.UP, deg_to_rad(k * 90.0))
		q.transform = Transform3D(bs, bs * Vector3(0, 2.04, -3.08))
	var col := StaticBody3D.new()   # kutu katı (üstüne çıkılır, içinden geçilmez)
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(6, 6, 6)
	cs.shape = bx
	cs.position = Vector3(0, 3, 0)
	col.add_child(cs)
	box.add_child(col)
	var sat := MeshInstance3D.new()
	sat.mesh = _satori_mesh()
	box.add_child(sat)
	sat.position = Vector3(0, 10.5, 0)
	sat.scale = Vector3.ONE * 0.01
	# yerden yükselir
	var tw := box.create_tween()
	tw.tween_property(box, "global_position", at, 0.9).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(sat, "scale", Vector3.ONE * 1.6, 0.5).set_trans(Tween.TRANS_BACK)
	pj.shake(1.0)
	Sfx.play("earth", at, 0.5, 1.0)
	if c is Player:
		Hud.banner(LazyFx.g("Lang").t("GOKURAKU NO HAKO"), LazyFx.g("Lang").t("Kutu açıldı. Satori düşmanları içine çekiyor; chakran tükenirse kutu çılgına döner!"), Color(0.75, 0.55, 0.95))
	var captured := {}
	var grab_t := [0.6]
	var tk := [0.0]
	var feather_t := [0.0]
	var close := func():
		if not is_instance_valid(box):
			return
		var tc := box.create_tween()
		tc.tween_property(sat, "scale", Vector3.ONE * 0.01, 0.3)
		tc.tween_property(box, "global_position", at - Vector3.UP * 7.0, 0.8).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tc.tween_callback(box.queue_free)
	pj.after(1.0, func():
		var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var box_kutu := [box]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(BOX_DUR, 0.1, func(_i, _k):
			var box_can = VFX.canli(box_kutu)
			var c_can: Node3D = VFX.canli(c_kutu)
			tk[0] += 0.1
			if not is_instance_valid(box_can):
				return
			if not pj.live(c_can):   # aracı öldü: kutu kapanır
				close.call()
				tk[0] = BOX_DUR + 1.0
				return
			if not bool(sat.get_meta("busy", false)):
				sat.position = sat.position.lerp(Vector3(0, 10.5 + sin(tk[0] * 3.0) * 0.6, 0), 0.2)
				sat.rotation.y += 0.05
			# bedel: kutu açık kaldıkça chakra emer; biterse çılgın (kimse kontrol etmiyor)
			if c_can.get("chakra") != null:
				c_can.chakra = maxf(0.0, float(c_can.chakra) - mc * 0.012)
			var berserk: bool = c_can.get("chakra") != null and float(c_can.chakra) <= 1.0
			var center: Vector3 = at + Vector3.UP * 2.0
			for f in c_can.get_tree().get_nodes_in_group("fighters"):
				if not pj.live(f) or f == box_can:
					continue
				var dv: Vector3 = center - f.global_position
				var d := dv.length()
				if d > BOX_R:
					continue
				var foe: bool = Combat.hostile(c_can, f)
				if not foe and not berserk:
					continue
				if f == c_can and not berserk:
					continue
				if f.get("size") != null and float(f.get("size")) >= 2.5:
					continue   # dev canavar çekilmez (kutu kendinden büyüğü yutamaz)
				# çekim: kutunun ağzına doğru
				var pull: Vector3 = dv.normalized() * lerpf(9.0, 3.0, d / BOX_R) * 0.1
				pull.y = 0.0
				f.global_position += pull
				var dh: float = Vector2(dv.x, dv.z).length()   # kutu katı: çekilen duvarın dibinde kalır (yarı genişlik 3 m + gövde)
				if dh < 4.4 and not captured.has(f):
					captured[f] = true
					_box_swallow(pj, c_can, f, foe and not berserk)
			# Satori'nin işi (kanon): düşmanı yakalayıp kutuya atmak — dalar, pençeyle kapar, kutunun ağzına bırakır
			grab_t[0] -= 0.1
			if grab_t[0] <= 0.0 and not bool(sat.get_meta("busy", false)):
				var prey: Node3D = null
				var pd := 24.0
				for e in pj.enemies_near(c_can, center, 24.0):
					if captured.has(e) or (e.get("size") != null and float(e.get("size")) >= 2.5):
						continue
					var dd2: float = e.global_position.distance_to(center)
					if dd2 < pd:
						pd = dd2
						prey = e
				if prey != null:
					grab_t[0] = 2.6
					captured[prey] = true
					_satori_grab(pj, c_can, box_can, sat, prey, at, berserk)
			# Satori'nin tüy atışı (kanon Feather Launching): en yakın düşmana tüy yağmuru
			feather_t[0] -= 0.1
			if feather_t[0] <= 0.0:
				feather_t[0] = 1.2
				var near: Node3D = null
				var bd := 30.0
				for e in pj.enemies_near(c_can, center, 30.0):
					var dd: float = e.global_position.distance_to(center)
					if dd < bd:
						bd = dd
						near = e
				if near != null:
					_feathers(pj, c_can, sat.global_position, near)
			, close))


## Satori dalışı: kutunun üstünden avına süzülür (0.45 sn), pençeler kapar, avı kaldırıp kutunun ağzına taşır (0.6 sn), bırakır (yutulur), yerine döner
static func _satori_grab(pj: PathJutsu, c: Node3D, box: Node3D, sat: Node3D, prey: Node3D, at: Vector3, berserk: bool) -> void:
	sat.set_meta("busy", true)
	var home: Vector3 = sat.position
	var tw := sat.create_tween()
	var prey_kutu := [prey]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var sat_kutu := [sat]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(v: float):
		var prey_can = VFX.canli(prey_kutu)
		var sat_can = VFX.canli(sat_kutu)
		if is_instance_valid(prey_can) and is_instance_valid(sat_can):
			sat_can.global_position = (box.global_transform * home).lerp(prey_can.global_position + Vector3.UP * 3.0, v), 0.0, 1.0, 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(func():
		if pj.live(prey):
			pj.st(prey, "bind", 1.2)
			Combat.popup_text(prey.global_position + Vector3.UP * 2.4, LazyFx.g("Lang").t("Satori yakaladı!"), Color(0.75, 0.55, 0.95)))
	var mouth: Vector3 = at + Vector3.UP * 2.0 + (box.global_transform.basis.z * -3.4)
	var from := [Vector3.ZERO]
	tw.tween_callback(func(): if is_instance_valid(prey): from[0] = prey.global_position)
	var prey_kutu2 := [prey]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var sat_kutu2 := [sat]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(v: float):
		var prey_can = VFX.canli(prey_kutu2)
		var sat_can = VFX.canli(sat_kutu2)
		if not is_instance_valid(prey_can) or not is_instance_valid(sat_can):
			return
		var p: Vector3 = (from[0] as Vector3).lerp(mouth, v) + Vector3.UP * sin(v * PI) * 4.0
		prey_can.global_position = p
		sat_can.global_position = p + Vector3.UP * 3.0, 0.0, 1.0, 0.6).set_trans(Tween.TRANS_SINE)
	tw.tween_callback(func():
		if pj.live(prey) and pj.live(c):
			_box_swallow(pj, c, prey, not berserk and Combat.hostile(c, prey)))
	tw.tween_property(sat, "position", home, 0.5)
	tw.tween_callback(func(): if is_instance_valid(sat): sat.set_meta("busy", false))


## Kutunun ağzına düşen: kısa süre yok olur (kutunun içinde), sonra çağıranın safında geri çıkar (kanon: kutuya atılan müttefik olur).
## Çılgın kutuda ya da dostsa: yalnız ağır hasar alıp tükürülür.
static func _box_swallow(pj: PathJutsu, c: Node3D, f: Node3D, convert: bool) -> void:
	var boss: bool = f is Boss or (f.get("arch") is Dictionary and (f.arch as Dictionary).has("boss"))
	f.take_hit(pj.inf(c, "gokuraku_no_hako", 1.2, {"knock": 0.0, "kind": "heavy"}))
	if not pj.live(f):
		return
	var keep: Vector3 = f.global_position
	var side := String(c.team)   # kutuyu açan bu arada ölse / silinse de içindeki onun safında çıkar
	f.visible = false
	pj.st(f, "stun", 2.2)
	Combat.popup_text(keep + Vector3.UP * 2.4, LazyFx.g("Lang").t("Kutuya çekildi!"), Color(0.75, 0.55, 0.95))
	pj.after(2.0, func():
		if not is_instance_valid(f):
			return
		f.visible = true
		if not pj.live(f):
			return
		if convert and not boss and f is Enemy and not f is Player:
			Combat.sway(f, side, 30.0, func(): pj.st(f, "stun", 2.0))
			Combat.popup_text(f.global_position + Vector3.UP * 2.6, LazyFx.g("Lang").t("Kutudan müttefik olarak çıktı"), Color(0.8, 0.6, 1.0)))


## Satori'nin tüyleri: hedefe doğru uçan kara tüyler; delip geçer
static func _feathers(pj: PathJutsu, c: Node3D, from: Vector3, tt: Node3D) -> void:
	if _feather_mat == null:
		var fsh := Shader.new()
		fsh.code = Game.sh(FEATHER_SH)
		_feather_mat = ShaderMaterial.new()
		_feather_mat.shader = fsh
	for k in 6:
		var q := _quad(Vector2(0.3, 1.2), _feather_mat)
		_scene(c).add_child(q)
		var to: Vector3 = tt.global_position + Vector3.UP + Vector3(randf_range(-1, 1), randf_range(-0.5, 0.5), randf_range(-1, 1))
		var p0: Vector3 = from + Vector3(randf_range(-2, 2), randf_range(-1, 1), randf_range(-2, 2))
		q.global_position = p0
		q.look_at(to, Vector3.UP)
		q.rotate_object_local(Vector3.RIGHT, PI * 0.5)
		var tw := q.create_tween()
		tw.tween_interval(k * 0.06)
		tw.tween_property(q, "global_position", to, 0.28)
		tw.tween_callback(func():
			if is_instance_valid(q):
				q.queue_free()
			if pj.live(tt) and pj.live(c):
				tt.take_hit(pj.inf(c, "gokuraku_no_hako", 0.12, {"knock": 1.0, "kind": "light", "pierce_guard": true})))
