"""Godot açmadan önizleme: shader/efsane_kati.gdshader'ı GLSL'e çevirip aynen çalıştırır; insan = Blender'da çıkarılmış pozlu ağ (npz/insan_<klip>.npz).
SAHNE (oyundaki bileşim): fn(t) -> dict(parca=[(kid, ad, t_parça, konum, dönüş3x3, ölçek)], insan=[(klip, kare, konum, yön_derece, renk)])"""
import os, sys, re, json, subprocess
K = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); TMP = K + '/_tmp/efsane_yeni'
sys.path.insert(0, K + '/_tmp/katon/pylib')
import numpy as np, moderngl
from PIL import Image, ImageDraw, ImageFont
_a = np.asarray(Image.open(K + '/_tmp/katon/renk.png').convert('RGB'), np.float32) / 255; _c = ((np.arange(64) + .5) * _a.shape[0] / 64).astype(int); LUT = _a[_c][:, _c].reshape(16, 16, 16, 3)
W, H, SS_ = 960, 540, 2


def glsl(yol):
    s = open(yol, encoding='utf8').read(); s = re.sub(r'shader_type.*?;|render_mode.*?;', '', s); s = s.replace('global uniform', 'uniform').replace('instance uniform', 'uniform'); s = re.sub(r'uniform (\w+) (\w+) *=[^;]*;', r'uniform \1 \2;', s)
    a, b = s.index('void vertex()'), s.index('void fragment()'); bas, ver, fra = s[:a], s[a:b], s[b:]
    vs = '#version 330\nuniform mat4 M, VP;\n#define MODEL_MATRIX M\nin vec3 iv, inn; in vec4 iuv; in vec4 ic;\nvec3 VERTEX, NORMAL; vec2 UV, UV2; vec4 COLOR; out vec4 fc;\n' + bas.replace('varying', 'out') + ver + 'void main(){ VERTEX=iv; NORMAL=inn; UV=iuv.xy; UV2=iuv.zw; COLOR=ic; vertex(); fc=COLOR; gl_Position=VP*M*vec4(VERTEX,1.); }'
    fs = '#version 330\nuniform sampler3D lut;\nin vec4 fc; out vec4 cikti; vec3 ALBEDO; vec4 COLOR;\n' + bas.replace('varying', 'in') + fra + 'void main(){ COLOR=fc; fragment(); vec3 k=clamp(log(max(ALBEDO,vec3(.003))/.003)/log(2000.),0.,1.); cikti=vec4(texture(lut,k*15./16.+.5/16.).rgb,1.); }'
    return vs, fs


ZV = '#version 330\nin vec2 p; out vec2 uv; void main(){ uv=p; gl_Position=vec4(p,.9999,1.); }'
ZF = '''#version 330
in vec2 uv; out vec4 o; uniform mat4 IVP; uniform vec3 goz; uniform vec4 golge[4];
void main(){ vec4 a=IVP*vec4(uv,1,1); vec3 d=normalize(a.xyz/a.w-goz); vec3 c=mix(vec3(.62,.70,.76),vec3(.42,.55,.68),step(.10,d.y)); c=mix(c,vec3(.34,.47,.62),step(.26,d.y));
 float az=atan(d.x,-d.z); float dag=.05+.03*abs(fract(az*2.1)-.5)*2.+.018*abs(fract(az*5.7)-.5)*2.; if(d.y<dag) c=vec3(.40,.50,.50);
 if(d.y<0.){ float t=-goz.y/d.y; vec3 w=goz+d*t; vec2 g=floor(w.xz); float k=mod(g.x+g.y,2.); c=mix(vec3(.47,.52,.36),vec3(.50,.55,.385),k); for(int i=0;i<4;i++){ vec2 q=w.xz-golge[i].xy; if(length(q*vec2(1.,1.25))<golge[i].z) c*=.72; } c=mix(c,vec3(.52,.60,.58),1.-exp(-t*.012)); }
 o=vec4(c,1); }'''
IV = '#version 330\nin vec3 iv, inn, icr; uniform mat4 M, VP; uniform float dis; out vec3 n, cr; void main(){ vec4 q=M*vec4(iv+inn*dis,1.); n=mat3(M)*inn; cr=icr; gl_Position=VP*q; }'
IF = '#version 330\nin vec3 n, cr; out vec4 o; uniform float dis; uniform vec3 boya; void main(){ if(dis>0.){ o=vec4(.05,.05,.08,1); return; } vec3 c=cr*boya; float d=dot(normalize(n),normalize(vec3(.42,.78,.46))); o=vec4(c*(d<.18?.66:1.),1); }'


def bak(goz, hed, fov):
    f = np.array(hed, float) - goz; f /= np.linalg.norm(f); s = np.cross(f, [0, 1, 0]); s /= np.linalg.norm(s); u = np.cross(s, f); V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = s, u, -f; V[:3, 3] = -V[:3, :3] @ np.array(goz, float)
    n, z = .05, 400.; t = 1 / np.tan(np.radians(fov) / 2); P = np.zeros((4, 4)); P[0, 0], P[1, 1], P[2, 2], P[2, 3], P[3, 2] = t / (W / H), t, (z + n) / (n - z), 2 * z * n / (n - z), -1; return P @ V


yR = lambda d: np.array([[np.cos(np.radians(d)), 0, np.sin(np.radians(d))], [0, 1, 0], [-np.sin(np.radians(d)), 0, np.cos(np.radians(d))]])
def bakR(yon, ust=(0, 1, 0)):
    """Godot look_at: yerel -Z yon'e"""
    z = -np.array(yon, float); z /= np.linalg.norm(z); x = np.cross(ust, z); x /= np.linalg.norm(x); return np.stack([x, np.cross(z, x), z], 1)


class Cizer:
    def __init__(s):
        c = s.c = moderngl.create_standalone_context(); v, f = glsl(os.path.dirname(os.path.abspath(__file__)) + '/shader/efsane_kati.gdshader'); s.p = c.program(vertex_shader=v, fragment_shader=f); s.z = c.program(vertex_shader=ZV, fragment_shader=ZF); s.i = c.program(vertex_shader=IV, fragment_shader=IF)
        s.zq = c.vertex_array(s.z, [(c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], 'f4').tobytes()), '2f', 'p')]); sz = (W * SS_, H * SS_); s.fb = c.framebuffer(c.renderbuffer(sz, 3, samples=4), c.depth_renderbuffer(sz, samples=4)); s.f2 = c.simple_framebuffer(sz, 3)
        s.lut = c.texture3d((16, 16, 16), 3, LUT.astype('f4').tobytes(), dtype='f4'); s.lut.repeat_x = s.lut.repeat_y = s.lut.repeat_z = False; s.va = {}; s.npz = {}; s.js = {}
    def ver(s, kid):
        if kid not in s.js: s.js[kid] = json.load(open('%s/npz/%s.json' % (TMP, kid))); s.npz[kid] = np.load('%s/npz/%s.npz' % (TMP, kid))
        return s.js[kid]
    def ins(s, klip):
        k = 'insan_' + klip
        if k not in s.npz: z = np.load('%s/npz/%s.npz' % (TMP, k)); s.npz[k] = {q: z[q] for q in z.files}
        return s.npz[k]
    def kare(s, sahne, t, kam):
        c = s.c; Q = sahne(t); goz, hed, fov = kam(t) if callable(kam) else kam; VP = bak(goz, hed, fov); m4 = lambda a: np.asarray(a, 'f4').T.tobytes(); s.fb.use(); s.fb.clear(0, 0, 0); c.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); s.z['IVP'].write(m4(np.linalg.inv(VP))); s.z['goz'].value = tuple(goz)
        g = np.zeros((4, 4), 'f4')
        for i, x in enumerate(Q.get('insan', [])[:4]): g[i] = (x[2][0], x[2][2], .42 * max(.3, 1 - x[2][1] * .25), 0)
        s.z['golge'].write(g.tobytes()); s.zq.render(moderngl.TRIANGLE_STRIP); c.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); s.i['VP'].write(m4(VP))
        for klip, f, yer, yon, rk in Q.get('insan', []):
            z = s.ins(klip); n = z['v'].shape[0]; f = int(np.clip(round(f), 0, n - 1)); k = (klip, f)
            if k not in s.va: s.va[k] = c.vertex_array(s.i, [(c.buffer(np.hstack([z['v'][f], z['n'][f], z['c']]).astype('f4').tobytes()), '3f 3f 3f', 'iv', 'inn', 'icr')], c.buffer(z['i'].astype('i4').tobytes()))
            M = np.eye(4); M[:3, :3] = yR(yon); M[:3, 3] = yer; s.i['M'].write(m4(M)); s.i['boya'].value = rk; s.i['dis'].value = 0.; c.cull_face = 'back'; s.va[k].render(); s.i['dis'].value = .011; c.cull_face = 'front'; s.va[k].render(); c.cull_face = 'back'
        s.lut.use(0); s.p['VP'].write(m4(VP))
        for kid, ad, tp, yer, R, olc in Q.get('parca', []):
            v = s.ver(kid)[ad]
            if tp < 0 or (not v['dongu'] and tp >= v['sure']): continue
            u = tp % v['sure'] if v['dongu'] else tp; f = max([i for i, x in enumerate(v['zaman']) if x <= u] or [0]); k = (kid, ad, f)
            if k not in s.va: z = s.npz[kid]; nm = '%s_%02d' % (ad, f); s.va[k] = c.vertex_array(s.p, [(c.buffer(z[nm + '/v'].tobytes()), '3f 3f 4f 4f', 'iv', 'inn', 'iuv', 'ic')], c.buffer(z[nm + '/i'].tobytes()))
            M = np.eye(4); M[:3, :3] = np.asarray(R) * olc; M[:3, 3] = yer; s.p['M'].write(m4(M))
            for a, d in dict(ara=max(0, u - v['zaman'][f]), yirt=0., isi=0., g_night=0., lut=0, ek=tuple(v['ek']), **{q: tuple(v[q]) for q in ('c_beyaz', 'c_sari', 'c_turuncu', 'c_kizil', 'c_kor')}).items():
                if a in s.p: s.p[a].value = d
            s.va[k].render()
        c.copy_framebuffer(s.f2, s.fb); return Image.frombytes('RGB', (W * SS_, H * SS_), s.f2.read(components=3, alignment=1)).transpose(Image.FLIP_TOP_BOTTOM).resize((W, H), Image.LANCZOS)


_C = None
def cizer():
    global _C; _C = _C or Cizer(); return _C
F = lambda n: ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', n)


def serit(ad, sahne, anlar, kameralar, cikti, olcek=.5):
    """satır = kamera, sütun = an"""
    C = cizer(); w, h = int(W * olcek), int(H * olcek); P = Image.new('RGB', (w * len(anlar), 40 + h * len(kameralar)), (20, 20, 24)); d = ImageDraw.Draw(P); d.text((10, 5), ad + '  ·  BLENDER önizleme, oyunda denenmedi', font=F(22), fill=(255, 210, 120))
    for j, (ka, km) in enumerate(kameralar):
        for i, t in enumerate(anlar):
            P.paste(C.kare(sahne, t, km).resize((w, h), Image.LANCZOS), (i * w, 40 + j * h)); d.text((i * w + 6, 40 + j * h + 4), '%s %.2f' % (ka, t), font=F(15), fill=(20, 20, 24))
    P.save(cikti, quality=92); return cikti


def video(sahne, sure, kam, cikti, fps=60, yavas=1):
    C = cizer(); p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', cikti], stdin=subprocess.PIPE)
    for i in range(int(sure * fps * yavas)): p.stdin.write(C.kare(sahne, i / fps / yavas, kam).tobytes())
    p.stdin.close(); p.wait(); return cikti
