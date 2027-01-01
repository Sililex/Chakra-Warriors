"""Godot açmadan önizleme: oyunun katon_alev.gdshader dosyasını aynen (GLSL'e çevirip) çalıştırır, Blender'dan çıkan kareleri çizer.
import onizle; onizle.cek(id, sahne, kareler, cikti) ; sahne(t) -> [(parça, parça süresi, konum, ölçek, yön açısı, seçenek)]"""
import os, sys, re, json
K = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
sys.path.insert(0, os.path.join(K, '_tmp', 'katon', 'pylib'))
import numpy as np, moderngl
from PIL import Image, ImageDraw, ImageFont
W, H = 800, 450; SS = 2
# oyunun AgX eğrisinden sonra ekranda çıkan renkler (renk.png ile ölçüldü)
from functools import lru_cache
_a = np.asarray(Image.open(os.path.join(K, '_tmp/katon/renk.png')).convert('RGB'), np.float32) / 255
_c = ((np.arange(64) + .5) * _a.shape[0] / 64).astype(int); LUT = _a[_c][:, _c].reshape(16, 16, 16, 3)   # [b][g][r]


def glsl(yol):
    s = open(yol, encoding='utf8').read()
    rm = re.search(r'render_mode(.*?);', s)[1]; isikli = 'unshaded' not in rm; s = s.replace('uniform sampler2D ekran : hint_screen_texture, repeat_disable, filter_linear;', 'uniform sampler2D ekran;').replace('textureLod(ekran, SCREEN_UV + b, 0.0).rgb', '(.27 * texture(ekran, SCREEN_UV + b).rgb / (1.02 - texture(ekran, SCREEN_UV + b).rgb))')
    s = re.sub(r'shader_type.*?;|render_mode.*?;', '', s); s = s.replace('instance uniform', 'uniform')
    s = re.sub(r'uniform (\w+) (\w+) *=[^;]*;', r'uniform \1 \2;', s)
    a, b = s.index('void vertex()'), s.index('void fragment()')
    bas, ver, fra = s[:a], s[a:b], s[b:]
    vs = '#version 330\n#define TIME ZAMAN\nuniform float ZAMAN; uniform mat4 M, VP;\n#define MODEL_MATRIX M\nin vec3 iv, inn; in vec4 iuv; in vec4 ic;\nvec3 VERTEX, NORMAL; vec2 UV, UV2; vec4 COLOR;\nout vec3 wn, wp; out vec4 fc;\n' + bas.replace('varying', 'out') + ver + '''
void main() { VERTEX = iv; NORMAL = inn; UV = iuv.xy; UV2 = iuv.zw; COLOR = ic; vertex(); vec4 w = M * vec4(VERTEX, 1.0); wp = w.xyz; wn = mat3(M) * NORMAL; fc = COLOR; gl_Position = VP * w; }'''
    fs = '#version 330\nuniform vec3 goz; uniform sampler3D lut;\nin vec3 wn, wp; in vec4 fc; out vec4 cikti;\nvec3 NORMAL, VIEW, ALBEDO, EMISSION; float ALPHA, ROUGHNESS; vec2 SCREEN_UV; vec4 COLOR;\n#define TIME ZAMAN\nuniform float ZAMAN;\n' + bas.replace('varying', 'in') + fra + '''
void main() { NORMAL = normalize(wn); VIEW = normalize(goz - wp); COLOR = fc; ALPHA = 1.0; EMISSION = vec3(0); SCREEN_UV = gl_FragCoord.xy / vec2(''' + '%d., %d.); fragment(); %s' % (W * SS, H * SS, 'ALBEDO = ALBEDO * (.30 + .55 * step(.1, dot(NORMAL, normalize(vec3(.3, 1., .2))))) + EMISSION;' if isikli else '') + '''
 vec3 k = clamp(log(max(ALBEDO, vec3(0.003)) / 0.003) / log(2000.0), 0.0, 1.0); cikti = vec4(texture(lut, k * 15.0 / 16.0 + 0.5 / 16.0).rgb, ALPHA); }'''
    return vs, fs, rm


ZV = '''#version 330
in vec2 p; out vec2 uv; void main() { uv = p; gl_Position = vec4(p, 0.9999, 1.0); }'''
ZF = '''#version 330
in vec2 uv; out vec4 o; uniform mat4 IVP; uniform vec3 goz; uniform vec4 isik[4];
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){ vec4 a=IVP*vec4(uv,1,1); vec3 d=normalize(a.xyz/a.w-goz); vec3 c;
 float y=d.y; c=mix(vec3(.34,.40,.55),vec3(.10,.15,.30),smoothstep(0.,.55,y)); c=mix(c,vec3(.55,.46,.46),exp(-abs(y)*9.)*.6);
 float az=atan(d.x,d.z); float dag=.07+.07*n(vec2(az*3.,1.))+.035*n(vec2(az*9.,4.)); if(y<dag) c=mix(vec3(.17,.22,.33),c,.25);
 float dag2=.02+.06*n(vec2(az*5.+9.,2.))+.03*n(vec2(az*26.,7.)); if(y<dag2) c=vec3(.10,.15,.18);
 if(y<0.){ float t=-goz.y/d.y; vec3 w=goz+d*t; float g=n(w.xz*.35)*.6+n(w.xz*1.6)*.4; c=mix(vec3(.13,.17,.11),vec3(.22,.19,.13),smoothstep(.30,.72,g)); c*=.88+.2*smoothstep(.45,.6,n(w.xz*5.));
  for(int i=0;i<4;i++){ float r=length(w-isik[i].xyz); c+=vec3(1.,.42,.10)*isik[i].w*c*1.7/(1.+r*r*.06); }
  c=mix(c,vec3(.16,.2,.25),1.-exp(-t*.008)); }
 o=vec4(c,1);}'''
NV = '''#version 330
in vec3 iv, inn; uniform mat4 M, VP; out vec3 n, w; void main(){ vec4 q=M*vec4(iv,1); w=q.xyz; n=mat3(M)*inn; gl_Position=VP*q; }'''
NF = '''#version 330
in vec3 n, w; out vec4 o; uniform vec4 isik[4]; uniform vec3 renk; void main(){ vec3 N=normalize(n); vec3 c=renk*(.55+.45*step(.1,dot(N,normalize(vec3(.3,1,.2)))));
 for(int i=0;i<4;i++){ vec3 l=isik[i].xyz-w; float r=length(l); c+=vec3(1.,.5,.15)*isik[i].w*step(.25,dot(N,l/r))*.6/(1.+r*r*.04); } o=vec4(c,1); }'''
HV = '''#version 330
in vec2 p; uniform mat4 VP; uniform vec4 m; uniform vec3 sag, ust; out vec2 uv; void main(){ uv=p; gl_Position=VP*vec4(m.xyz+(sag*p.x+ust*p.y)*m.w,1); }'''
HF = '''#version 330
in vec2 uv; uniform float guc; uniform vec3 renk; out vec4 o; void main(){ float k=max(0.,1.-length(uv)); o=vec4(renk*k*k*guc,1); }'''


def bak(goz, hed, fov=50, en=W / H):
    f = np.array(hed, float) - goz; f /= np.linalg.norm(f); s = np.cross(f, [0, 1, 0]); s /= np.linalg.norm(s); u = np.cross(s, f)
    V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = s, u, -f; V[:3, 3] = -V[:3, :3] @ np.array(goz, float)
    n, z = .1, 400.; t = 1 / np.tan(np.radians(fov) / 2); P = np.zeros((4, 4)); P[0, 0], P[1, 1], P[2, 2], P[2, 3], P[3, 2] = t / en, t, (z + n) / (n - z), 2 * z * n / (n - z), -1
    return P @ V, s, u


class Cizer:
    def __init__(s):
        c = s.c = moderngl.create_standalone_context(); s.prg = {}; s.et = c.texture((W * SS, H * SS), 3, alignment=1); s.ef = c.framebuffer(s.et)
        s.z = c.program(vertex_shader=ZV, fragment_shader=ZF); s.n = c.program(vertex_shader=NV, fragment_shader=NF); s.h = c.program(vertex_shader=HV, fragment_shader=HF)
        q = c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], 'f4').tobytes()); s.zq = c.vertex_array(s.z, [(q, '2f', 'p')]); s.hq = c.vertex_array(s.h, [(q, '2f', 'p')])
        s.fb = c.framebuffer(c.renderbuffer((W * SS, H * SS), 3, samples=4), c.depth_renderbuffer((W * SS, H * SS), samples=4)); s.fb2 = c.simple_framebuffer((W * SS, H * SS), 3)
        s.lut = c.texture3d((16, 16, 16), 3, LUT.astype('f4').tobytes(), dtype='f4'); s.lut.filter = (moderngl.LINEAR, moderngl.LINEAR); s.lut.repeat_x = s.lut.repeat_y = s.lut.repeat_z = False
        s.nin = s.ninja(); s.va = {}

    def prog(s, madde):
        if madde not in s.prg:
            v, f, rm = glsl(os.path.join(K, 'godot/shaders/katon/katon_%s.gdshader' % madde)); s.prg[madde] = (s.c.program(vertex_shader=v, fragment_shader=f), rm)
        return s.prg[madde]

    def ninja(s):
        # nefes duruşundaki koyu siluet (kapsüllerden; yalnız ölçek için)
        def kap(a, b, r0, r1, n=10, m=7):
            a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); x = np.cross(d, [.3, .2, .9]); x /= np.linalg.norm(x); y = np.cross(d, x); v = []; t = []
            R = [(a - d * r0 * np.cos(q), r0 * np.sin(q)) for q in np.linspace(0, np.pi / 2, m)] + [(b + d * r1 * np.sin(q), r1 * np.cos(q)) for q in np.linspace(0, np.pi / 2, m)]
            for o, r in R: v += [np.r_[o + (x * np.cos(k) + y * np.sin(k)) * r, (x * np.cos(k) + y * np.sin(k))] for k in np.linspace(0, 2 * np.pi, n, False)]
            for i in range(len(R) - 1):
                for k in range(n): p, q = i * n + k, i * n + (k + 1) % n; t += [p, q, q + n, p, q + n, p + n]
            return np.array(v, 'f4'), np.array(t, 'i4')
        g = [((0, .92, .02), (0, 1.36, -.06), .15, .19), ((0, 1.55, -.12), (0, 1.62, -.13), .115, .12), ((-.1, .9, 0), (-.17, .5, -.22), .1, .075), ((-.17, .5, -.22), (-.18, .08, -.12), .075, .055), ((.1, .9, .03), (.2, .48, .12), .1, .075), ((.2, .48, .12), (.24, .07, .38), .075, .055),
             ((-.2, 1.36, -.05), (-.3, 1.16, -.22), .062, .05), ((-.3, 1.16, -.22), (-.07, 1.45, -.27), .05, .045), ((.2, 1.36, -.02), (.42, 1.14, .16), .062, .05), ((.42, 1.14, .16), (.5, .9, .32), .05, .04)]
        V, T, o = [], [], 0
        for q in g: v, t = kap(*q); V.append(v); T.append(t + o); o += len(v)
        V = np.vstack(V); return s.c.vertex_array(s.n, [(s.c.buffer(V.tobytes()), '3f 3f', 'iv', 'inn')], s.c.buffer(np.hstack(T).tobytes()))

    def al(s, kid, ad, madde):
        k = (kid, ad, madde); pr = s.prog(madde)[0]
        if k not in s.va:
            if not hasattr(s, 'npz'): s.npz = {}
            if kid not in s.npz: s.npz[kid] = np.load(os.path.join(K, '_tmp/katon/npz', kid + '.npz'))
            z = s.npz[kid]; s.va[k] = s.c.vertex_array(pr, [(s.c.buffer(z[ad + '/v'].tobytes()), *[('3f 3f 4f 4f', 'iv', 'inn', 'iuv', 'ic'), ('3f 12x 16x 4f', 'iv', 'ic')][0 if 'inn' in pr and 'iuv' in pr else 1])], s.c.buffer(z[ad + '/i'].tobytes()))
        return s.va[k]

    def kare(s, kid, veri, sahne, t, kam, hedef=None):
        c = s.c; s.fb.use(); c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND | moderngl.CULL_FACE); c.clear(0, 0, 0)
        VP, sag, ust = bak(*kam); goz = np.array(kam[0], float); L = sahne(t); m4 = lambda a: np.asarray(a, 'f4').T.tobytes()
        isik = np.zeros((4, 4), 'f4')
        for i, o in enumerate([o for o in L if o[0][0] != '@' and o[5].get('isik', 1) > 0][:4]): isik[i] = (*(np.array(o[2]) + [0, .5 * float(np.min(o[3])), 0]), o[5].get('isik', 1.))
        s.z['IVP'].write(m4(np.linalg.inv(VP))); s.z['goz'].value = tuple(goz); s.z['isik'].write(isik.tobytes()); c.depth_mask = False if hasattr(c, 'depth_mask') else None; s.zq.render(moderngl.TRIANGLE_STRIP); s.fb.depth_mask = True; c.clear(depth=1) if 0 else None
        c.disable(moderngl.DEPTH_TEST); s.zq.render(moderngl.TRIANGLE_STRIP); c.enable(moderngl.DEPTH_TEST); s.fb.depth_mask = True
        s.n['VP'].write(m4(VP)); s.n['isik'].write(isik.tobytes())
        for p, yon, rk in [((0, 0, 0), 0, (.13, .16, .30))] + ([(hedef, np.pi, (.30, .22, .16))] if hedef is not None else []):
            M = np.eye(4); M[0, 0] = M[2, 2] = np.cos(yon); M[0, 2] = np.sin(yon); M[2, 0] = -np.sin(yon); M[:3, 3] = p; s.n['M'].write(m4(M)); s.n['renk'].value = rk; s.nin.render()
        for ad, tp, pos, olc, yon, op in [o for o in L if o[0][0] == '#']:                  # katı parça: op['R'], op['renk']
            if kid not in getattr(s, 'npz', {}): s.npz = getattr(s, 'npz', {}); s.npz[kid] = np.load(os.path.join(K, '_tmp/katon/npz', kid + '.npz'))
            if (kid, ad) not in s.va: s.va[kid, ad] = c.vertex_array(s.n, [(c.buffer(s.npz[kid][ad].tobytes()), '3f 3f', 'iv', 'inn')])
            M = np.eye(4); M[:3, :3] = np.asarray(op.get('R', np.eye(3))) * (np.array(olc) if np.ndim(olc) else olc); M[:3, 3] = pos; s.n['M'].write(m4(M)); s.n['renk'].value = op.get('renk', (.3, .34, .4)); s.va[kid, ad].render()
        for ad, tp, pos, olc, yon, op in [o for o in L if o[0][0] == '@']:                  # köşe rengi kendinde olan pozlanmış model: '@dosya:anahtar'
            d, kk = ad[1:].split(':')
            if ad not in s.va:
                if not hasattr(s, 'mdl'): s.mdl = {}; s.nk = c.program(vertex_shader=NV.replace('in vec3 iv, inn;', 'in vec3 iv, inn, icr; out vec3 cr;').replace('main(){', 'main(){ cr=icr;'), fragment_shader=NF.replace('in vec3 n, w;', 'in vec3 n, w, cr;').replace('c=renk*', 'c=cr*.95*').replace('uniform vec3 renk;', ''))
                if d not in s.mdl: s.mdl[d] = np.load(os.path.join(K, '_tmp/katon/npz', d + '.npz'))
                s.va[ad] = c.vertex_array(s.nk, [(c.buffer(s.mdl[d][kk].tobytes()), '3f 3f 3f', 'iv', 'inn', 'icr')])
            M = np.eye(4); M[:3, :3] = np.asarray(op.get('R', np.eye(3))) * olc; M[:3, 3] = pos; s.nk['VP'].write(m4(VP)); s.nk['isik'].write(isik.tobytes()); s.nk['M'].write(m4(M)); s.va[ad].render()
        L = [o for o in L if o[0][0] not in '#@']
        c.enable(moderngl.CULL_FACE); s.lut.use(0)
        L.sort(key=lambda o: 'blend_' in s.prog(veri[o[0]].get('madde', 'alev'))[1])                              # önce örtücü, sonra saydam
        for ad, tp, pos, olc, yon, op in L:
            v = veri[ad]; md = v.get('madde', 'alev'); pr, rm = s.prog(md); say = 'blend_' in rm; S = v['sure']; n = v['kare']
            if tp < 0 or (not v['dongu'] and tp >= S): continue
            u = tp % S if v['dongu'] else tp
            f = max([i for i in range(n) if v['zaman'][i] <= u] or [0])
            M = np.eye(4); R = np.array([[np.cos(yon), 0, np.sin(yon)], [0, 1, 0], [-np.sin(yon), 0, np.cos(yon)]])
            if 'R' in op: R = np.asarray(op['R'])
            M[:3, :3] = R * (np.array(olc) if np.ndim(olc) else olc); M[:3, 3] = pos
            V = dict(ara=max(0, u - v['zaman'][f]), isi=op.get('isi', v.get('isi', 0)), yirt=op.get('yirt', 0 if v['dongu'] else float(np.clip((u / S - v.get('yirt_bas', .74)) / (1 - v.get('yirt_bas', .74)), 0, 1)) ** 1.5), tohum=op.get('tohum', .3), dil_boy=v['dil_boy'], akis=v.get('akis', 0), ZAMAN=t + 3.)
            for a, d in (('eksen', (0, 0, 1)), ('sik', (3.4, 1.15, 3.4, .8)), ('yat', (0, .25, 1.25, 0)), ('c_beyaz', (4.1, 3.1, .35)), ('c_sari', (1.9, .86, .01)), ('c_turuncu', (1.32, .30, .006)), ('c_kizil', (.85, .105, .012)), ('c_kor', (.3, .034, .018)), ('boya', (1.25, .75, .48, .30))): V[a] = tuple(v.get(a, d))
            if 'ekran' in pr: c.copy_framebuffer(s.fb2, s.fb); s.et.write(s.fb2.read(components=3, alignment=1)); s.fb.use(); s.et.use(1); pr['ekran'].value = 1; s.lut.use(0)
            c.enable(moderngl.BLEND) if say else c.disable(moderngl.BLEND); c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA; s.fb.depth_mask = not say
            c.disable(moderngl.CULL_FACE) if 'cull_disabled' in rm else c.enable(moderngl.CULL_FACE)
            pr['M'].write(m4(M)); pr['VP'].write(m4(VP)); V['goz'] = tuple(goz); pr['lut'].value = 0; V['ek'] = tuple(v.get('ek', (0, 0, 0, 0)))
            Y = op.get('yol'); V['yol_n'] = 0 if Y is None else 24
            if Y is not None and 'yol' in pr: pr['yol'].write(np.asarray(Y, 'f4')[:24].tobytes()); V['yol_boy'] = float(v['yol_boy'])
            for a, d in V.items():
                if a in pr: pr[a].value = d
            va = s.al(kid, '%s_%02d' % (ad, f), md)
            for k in range(v['katman'] + 1):
                if 'katman' in pr: pr['katman'].value = k / max(1, v['katman'])
                va.render()
        c.disable(moderngl.CULL_FACE); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; s.fb.depth_mask = False
        s.h['VP'].write(m4(VP)); s.h['sag'].value = tuple(sag); s.h['ust'].value = tuple(ust)
        for ad, tp, pos, olc, yon, op in L:
            if op.get('hale', 0) > 0 and 0 <= tp and (veri[ad]['dongu'] or tp < veri[ad]['sure']):
                s.h['m'].value = (*op.get('hale_yer', pos), op['hale']); s.h['guc'].value = op.get('hale_guc', .35); s.h['renk'].value = op.get('hale_renk', (1., .38, .08)); s.hq.render(moderngl.TRIANGLE_STRIP)
        s.fb.depth_mask = True; c.disable(moderngl.BLEND); c.copy_framebuffer(s.fb2, s.fb)
        return Image.frombytes('RGB', (W * SS, H * SS), s.fb2.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM).resize((W, H), Image.LANCZOS)


_C = None
def sayfa(kid, ad, sahne, anlar, kam, cikti, hedef=None, notlar=(), sutun=3, kaynak=None):
    """anlar: [t] ya da [(t, kamera)] ; kaynak: anime karesi yolu (ilk göze konur)"""
    global _C; _C = _C or Cizer(); veri = json.load(open(os.path.join(K, 'godot/data/katon_alev.json'), encoding='utf8'))[kid]
    F = lambda n: ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', n); g = []
    if kaynak:
        m = Image.open(os.path.join(K, kaynak)).convert('RGB'); k = min(W / m.width, H / m.height); m = m.resize((int(m.width * k), int(m.height * k)), Image.LANCZOS); b = Image.new('RGB', (W, H)); b.paste(m, ((W - m.width) // 2, (H - m.height) // 2)); g.append((b, 'REFERANS (anime)'))
    for a in anlar:
        t, km = a if isinstance(a, tuple) else (a, kam); g.append((_C.kare(kid, veri, sahne, t, km, hedef), 'BLENDER  %.2f sn' % t))
    r = (len(g) + sutun - 1) // sutun; B = 66 + 30 * len(notlar); P = Image.new('RGB', (W * sutun, B + r * H), (24, 20, 18)); d = ImageDraw.Draw(P)
    d.text((16, 10), '%s  -  BLENDER, oyunda denenmedi' % ad, font=F(34), fill=(255, 170, 60))
    for i, n in enumerate(notlar): d.text((18, 58 + 30 * i), n, font=F(21), fill=(235, 225, 210))
    for i, (m, e) in enumerate(g):
        x, y = i % sutun * W, B + i // sutun * H; P.paste(m, (x, y)); d.rectangle((x, y, x + 14 + F(20).getlength(e), y + 30), fill=(24, 20, 18)); d.text((x + 7, y + 1), e, font=F(20), fill=(255, 220, 150))
    os.makedirs(os.path.dirname(cikti), exist_ok=True); P.save(cikti); k = P.copy(); k.thumbnail((1600, 1600)); k.save(os.path.join(K, '_tmp/katon/son.png')); return cikti
