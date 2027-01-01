extends RefCounted
## DirectX 11 (Godot uyumluluk çizicisi) gölgelendirici uyarlayıcısı. Vulkan / DirectX 12'de hiç çağrılmaz (Game.sh kodu olduğu gibi geçirir).
## Bu çizici ALBEDO / EMISSION / gökyüzü rengini sRGB bekler ve kendisi doğrusala çevirir; source_color renkleri ve dokuları da
## çevrilmemiş verir. Oyunun gölgelendiricileri Forward+ düzeninde (her şey doğrusal) yazıldığı için olduğu gibi kullanılınca
## görüntü ~2,6 kat karanlık ve aşırı doygun çıkıyordu. Burada her gölgelendiriciye aynı üç ek yapılır:
## 1) source_color uniform / doku ve ekran dokusu okunduğu yerde doğrusala çevrilir
## 2) fragment() sonunda (ve her return'den önce) ALBEDO / EMISSION, sky() sonunda COLOR sRGB'ye çevrilir
## 3) gölgeli güneş bu çizicide ayrı katman olarak sRGB uzayında toplanır; light() sonucu, toplam doğrusal toplamla aynı çıkacak
##    biçimde düzeltilir (ortam ışığı ve pus kestirimi: g_dx_amb / g_dx_fog, Environment her kare ayarlar). Gölgeli ev lambası da öyle
##    toplanır; onu light_specular = LAMP_MARK ile tanır (Interiors.lamp)

const LAMP_MARK := 0.4375
const MARK := "// cw_dx11\n"
const LIB := """
vec3 cw_l3(vec3 c) { c = max(c, vec3(0.0)); return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878); }
vec4 cw_l4(vec4 c) { return vec4(cw_l3(c.rgb), c.a); }
vec3 cw_s3(vec3 c) { return max(1.055 * pow(max(c, vec3(0.0)), vec3(0.416666667)) - 0.055, vec3(0.0)); }
"""
const LIT_DECL := """global uniform vec4 g_dx_amb;
global uniform vec4 g_dx_fog;
varying vec3 cw_base;
varying float cw_fk;
"""
const LIT_FRAG := " cw_fk = %s; cw_base = mix(g_dx_fog.rgb, ALBEDO * g_dx_amb.rgb%s, cw_fk);"
const LIT_END := """
	if ((LIGHT_IS_DIRECTIONAL && g_dx_amb.a > 0.5) || (!LIGHT_IS_DIRECTIONAL && abs(SPECULAR_AMOUNT - 0.875) < 0.004)) {
		vec3 cw_s = max(DIFFUSE_LIGHT - cw_d0, vec3(0.0)) * ALBEDO * cw_fk;
		DIFFUSE_LIGHT = cw_d0 + cw_l3(cw_s3(cw_base + cw_s) - cw_s3(cw_base)) / max(ALBEDO * cw_fk, vec3(0.0005));
	}
"""

static var _cache := {}
static var _mx := Mutex.new()
static var _re := {}
static var _keep: Array[Shader] = []


static func _rx(p: String) -> RegEx:
	if not _re.has(p):
		_re[p] = RegEx.create_from_string(p)
	return _re[p]


## res://shaders altındaki bütün dosyalar bir kez uyarlanır; kaynak önbellekte kaldığı için sonraki load() uyarlanmışı verir.
static func fix_files() -> void:
	for f in ResourceLoader.list_directory("res://shaders"):
		if f.ends_with(".gdshader") and f != "outline_post.gdshader":   # bu dosya yalnız Forward+ (yüzey yönü dokusu)
			var s := load("res://shaders/" + f) as Shader
			if s:
				_keep.append(s)
				var c := fix(s.code)
				if c != s.code:
					s.code = c


static func fix(code: String) -> String:
	if code.contains(MARK):
		return code
	_mx.lock()
	var out: String
	if _cache.has(code):
		out = _cache[code]
	else:
		out = _fix(code)
		_cache[code] = out
	_mx.unlock()
	return out


static func _fix(code: String) -> String:
	var src := _expand(code, 0)
	src = _strip_comments(src)
	var tm := _rx("shader_type\\s+(\\w+)\\s*;").search(src)
	if tm == null or not tm.get_string(1) in ["spatial", "sky"]:
		return code
	var sky := tm.get_string(1) == "sky"
	var rm := _rx("render_mode\\s+([^;]*);").search(src)
	var modes := rm.get_string(1) if rm else ""
	# renk girdileri
	var vecs := {}
	var samps := {}
	for m in _rx("uniform\\s+(?:lowp\\s+|mediump\\s+|highp\\s+)?(vec3|vec4|sampler2D|sampler2DArray|samplerCube)\\s+(\\w+)\\s*(?:\\[[^\\]]*\\])?\\s*:\\s*([^;=]*)").search_all(src):
		var hints := m.get_string(3)
		if not (hints.contains("source_color") or hints.contains("hint_screen_texture")):
			continue
		if m.get_string(1).begins_with("vec"):
			vecs[m.get_string(2)] = "cw_l3" if m.get_string(1) == "vec3" else "cw_l4"
		else:
			samps[m.get_string(2)] = true
	# parçala: uniform bildirimleri aynen, işlevler kendi içinde
	var out := ""
	var p := 0
	var has_light := false
	var lit := not sky and not modes.contains("unshaded") and src.contains("LIGHT_IS_DIRECTIONAL") and src.contains("DIFFUSE_LIGHT")
	var frx := _rx("\\b(void|float|int|uint|bool|vec2|vec3|vec4|ivec2|ivec3|ivec4|mat2|mat3|mat4)\\s+(\\w+)\\s*\\(([^;{}]*)\\)\\s*\\{")
	var first := -1
	while true:
		var fm := frx.search(src, p)
		if fm == null:
			break
		var e := _match(src, fm.get_end() - 1, "{", "}")
		if e < 0:
			break
		out += _top(src.substr(p, fm.get_start() - p), vecs, samps)
		if first < 0:
			first = out.length()
		var fn := fm.get_string(2)
		var body := _body(src.substr(fm.get_end(), e - fm.get_end()), fm.get_string(3), vecs, samps)
		if fn == "fragment" and not sky:
			body = _outputs(body, _encode(src, modes, lit))
		elif fn == "sky":
			body = _outputs(body, " COLOR = cw_s3(COLOR);")
		elif fn == "light" and lit:
			has_light = true
			body = "\n\tvec3 cw_d0 = DIFFUSE_LIGHT;" + _outputs(body, LIT_END)
		out += src.substr(fm.get_start(), fm.get_end() - fm.get_start()) + body + "}"
		p = e + 1
	if first < 0:
		return code
	out += _top(src.substr(p), vecs, samps)
	var tail := out.substr(first)
	out = out.substr(0, first)
	# yardımcılar: shader_type / render_mode'dan hemen sonra (makrolar da kullanabilsin)
	var at := tm.get_end()
	var rm2 := _rx("render_mode\\s+([^;]*);").search(out)
	if rm2:
		at = maxi(at, rm2.get_end())
	return MARK + out.substr(0, at) + "\n" + (LIT_DECL if lit else "") + LIB + out.substr(at) + tail


## fragment() çıkışında yapılacaklar
static func _encode(src: String, modes: String, lit: bool) -> String:
	var em := src.contains("EMISSION")
	var s := ""
	if lit:
		s += LIT_FRAG % ["1.0" if modes.contains("fog_disabled") else "exp(-length(VERTEX) * g_dx_fog.a)", " + EMISSION" if em else ""]
	# toplamalı karışım (blend_add) sRGB uzayında yapılıyor: çevrilmiş değer eklenince parlaklık patlar; eğimin ~1 olduğu
	# orta tonlarda doğrusal değerin kendisi doğru artışı verir, karanlık zemin için küçük bir pay eklenir
	var conv := "mix(%s, cw_s3(%s), 0.25)" if modes.contains("blend_add") else "cw_s3(%s)"
	for v in (["ALBEDO", "EMISSION"] if em else ["ALBEDO"]):
		if src.contains(v):
			s += " %s = %s;" % [v, conv % ([v, v] if modes.contains("blend_add") else [v])]
	return s


## Çıkış kodunu işlev sonuna ve her "return;" önüne koyar
static func _outputs(body: String, tail: String) -> String:
	var b := _rx("\\breturn\\s*;").sub(body, "{" + tail.replace("\\", "\\\\").replace("$", "$$") + " return; }", true)
	return b + "\n\t" + tail + "\n"


## İşlevlerin dışında kalan metin: uniform / varying bildirimleri değişmez, yalnız #define gövdeleri uyarlanır
static func _top(t: String, vecs: Dictionary, samps: Dictionary) -> String:
	if not t.contains("#define"):
		return t
	var lines := t.split("\n")
	for i in lines.size():
		if lines[i].strip_edges().begins_with("#define"):
			lines[i] = _wrap(lines[i], vecs, samps)
	return "\n".join(lines)


static func _body(b: String, params: String, vecs: Dictionary, samps: Dictionary) -> String:
	var v2 := {}
	for k in vecs:   # aynı adlı yerel değişken / parametre uniform'u gölgeler
		if _rx("\\b(?:float|int|vec2|vec3|vec4|bool)\\s+%s\\b" % k).search(params + ";" + b) == null:
			v2[k] = vecs[k]
	return _wrap(b, v2, samps)


static func _wrap(b: String, vecs: Dictionary, samps: Dictionary) -> String:
	if not samps.is_empty():
		var rx := _rx("\\b(?:texture|textureLod|textureGrad|textureProj|textureProjLod|texelFetch)\\s*\\(\\s*(\\w+)\\s*,")
		var ms := rx.search_all(b)
		ms.reverse()   # sondan başa: iç içe çağrılarda konumlar kaymaz
		for m in ms:
			if not samps.has(m.get_string(1)):
				continue
			var o := b.find("(", m.get_start())
			var e := _match(b, o, "(", ")")
			if e > 0:
				b = b.substr(0, m.get_start()) + "cw_l4(" + b.substr(m.get_start(), e + 1 - m.get_start()) + ")" + b.substr(e + 1)
	for k in vecs:
		if b.contains(k):
			b = _rx("(?<![\\w.])(%s(?:\\s*\\[[^\\]]*\\])?)(?!\\w)" % k).sub(b, vecs[k] + "($1)", true)
	return b


static func _match(s: String, at: int, op: String, cl: String) -> int:
	var d := 0
	var o := op.unicode_at(0)
	var c := cl.unicode_at(0)
	for i in range(at, s.length()):
		var ch := s.unicode_at(i)
		if ch == o:
			d += 1
		elif ch == c:
			d -= 1
			if d == 0:
				return i
	return -1


static func _strip_comments(s: String) -> String:
	s = s.replace("\r", "")
	s = _rx("(?s)/\\*.*?\\*/").sub(s, " ", true)
	return _rx("//[^\\n]*").sub(s, "", true)


static func _expand(s: String, depth: int) -> String:
	if depth > 4 or not s.contains("#include"):
		return s
	s = _strip_comments_keep_paths(s)
	var ms := _rx("(?m)^[ \\t]*#include\\s+\"([^\"]+)\"").search_all(s)
	ms.reverse()
	for m in ms:
		var inc := load(m.get_string(1)) as ShaderInclude
		if inc:
			s = s.substr(0, m.get_start()) + _expand(inc.code, depth + 1) + s.substr(m.get_end())
	return s


## Satır yorumlarını atar ama "res://" yolunu korur
static func _strip_comments_keep_paths(s: String) -> String:
	return _rx("(?<!:)//[^\\n]*").sub(s.replace("\r", ""), "", true)
