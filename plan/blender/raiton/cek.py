"""Önizleme (Godot açılmaz): paketteki raiton_ark.gdshader aynen GLSL'e çevrilir, Blender'dan çıkan kareler ve pozlanmış beden çizilir.
python cek.py <id>|hepsi [film|serit] -> _tmp/raiton_yeni/kare/<id>_{on,yan,uc}.png, film/<id>.mp4   (OYUNDA DENENMEDİ etiketi basılır)"""
import os, sys, re, json, subprocess, math
H_ = os.path.dirname(os.path.abspath(__file__)); K = os.path.abspath(H_ + '/../../..'); sys.path[:0] = [H_, K + '/_tmp/katon/pylib']
import numpy as np, moderngl
from PIL import Image, ImageDraw, ImageFont
TMP = K + '/_tmp/raiton_yeni'; PAK = TMP + '/paket'; W, H = 960, 540
VERI = json.load(open(PAK + '/data/raiton_madde.json', encoding='utf8'))
for d in ('kare', 'film'): os.makedirs(TMP + '/' + d, exist_ok=True)


def glsl(yol):
    s = open(yol, encoding='utf8').read(); s = re.sub(r'shader_type.*?;|render_mode.*?;', '', s).replace('instance uniform', 'uniform'); s = re.sub(r'uniform (\w+) (\w+) *=[^;]*;', r'uniform \1 \2;', s)
    a, b = s.index('void vertex()'), s.index('void fragment()'); bas, ver, fra = s[:a], s[a:b], s[b:].replace('FRONT_FACING', 'gl_FrontFacing')
    vs = '#version 330\nuniform float ZAMAN; uniform mat4 M, VP;\n#define TIME ZAMAN\nin vec3 iv; in vec2 iuv; in vec4 ic; vec3 VERTEX; vec2 UV; vec4 COLOR; out vec2 fu; out vec4 fc;\n' + bas + ver + 'void main(){ VERTEX=iv; UV=iuv; COLOR=ic; vertex(); fu=UV; fc=COLOR; gl_Position=VP*(M*vec4(VERTEX,1.0)); }'
    fs = '#version 330\nuniform float ZAMAN; uniform sampler3D lut;\n#define TIME ZAMAN\nin vec2 fu; in vec4 fc; out vec4 cikti; vec3 ALBEDO; vec2 UV; vec4 COLOR;\n' + bas + fra + 'void main(){ UV=fu; COLOR=fc; fragment(); vec3 k=clamp(log(max(ALBEDO,vec3(.003))/.003)/log(2000.),0.,1.); cikti=vec4(texture(lut,k*15./16.+.5/16.).rgb,1.); }'
    return vs, fs


ISIK = '''uniform vec4 isik[4]; uniform vec3 irenk;
float par(vec3 w, vec3 N, float duz){ float m=0.; for(int i=0;i<4;i++){ vec3 l=isik[i].xyz-w; float r=length(l); if(duz>.5){ vec2 q=l.xz; float h=length(q)+.28*sin(q.x*3.7+isik[i].w*9.)*sin(q.y*4.3+1.1)+.20*sin(q.x*8.3-q.y*6.1)+.12*sin(q.y*15.+q.x*4.); m+=isik[i].w*.40*(h<.55?1.:h<1.05?.5:0.); } else m+=isik[i].w*step(.15,dot(N,l/r))/(1.+r*r*.45); } return floor(min(m,1.2)*4.+.5)/4.; }'''
BV = '#version 330\nin vec3 iv, inn, ic; uniform mat4 M, VP; uniform float kon; out vec3 n,w,c; void main(){ vec4 q=M*vec4(iv+inn*kon,1); w=q.xyz; n=mat3(M)*inn; c=ic; gl_Position=VP*q; }'
BF = '#version 330\nin vec3 n,w,c; out vec4 o; uniform float kon; ' + ISIK + ' void main(){ if(kon>0.){ if(gl_FrontFacing) discard; o=vec4(.05,.05,.10,1); return; } vec3 N=normalize(n); float g=step(.12,dot(N,normalize(vec3(.45,.8,.35)))); vec3 k=pow(c,vec3(1./1.0))*mix(vec3(.50,.52,.68),vec3(1.),g); k=mix(k,min(vec3(1.),k*.6+irenk*.55),clamp(par(w,N,0.),0.,1.)*.8); o=vec4(k,1); }'
ZV = '#version 330\nin vec2 p; uniform mat4 VP; out vec3 w; void main(){ w=vec3(p.x*90.,0.,p.y*90.); gl_Position=VP*vec4(w,1); }'
ZF = '''#version 330
in vec3 w; out vec4 o; uniform sampler2D gol[8]; ''' + ISIK + ''' uniform vec4 izk[6]; uniform vec4 izo[6]; uniform int izn; uniform sampler2D iza0,iza1,iza2, izb0,izb1,izb2; uniform vec4 golge[4];
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){ float g=n(w.xz*.45)*.65+n(w.xz*1.7)*.35; vec3 c=g>.56?vec3(.50,.44,.31):g>.40?vec3(.42,.42,.27):vec3(.33,.40,.24); if(n(w.xz*7.)>.80) c*=.86;
 for(int i=0;i<4;i++){ vec2 d=(w.xz-golge[i].xy)*vec2(1.,1.25); if(length(d)<golge[i].z) c*=.62; }
 for(int i=0;i<izn;i++){ vec2 d=w.xz-izk[i].xy; float a=izo[i].x; vec2 q=vec2(d.x*cos(a)-d.y*sin(a), d.x*sin(a)+d.y*cos(a))/izk[i].zw+.5; if(all(greaterThan(q,vec2(0)))&&all(lessThan(q,vec2(1)))){ vec4 A=i==0?texture(iza0,q):i==1?texture(iza1,q):texture(iza2,q); vec3 B=i==0?texture(izb0,q).rgb:i==1?texture(izb1,q).rgb:texture(izb2,q).rgb; if(A.a>.5&&izo[i].z>.02){ c=A.rgb; if(max(B.r,max(B.g,B.b))>.3&&izo[i].y>.02) c=mix(c,B,floor(izo[i].y*4.+.9)/4.); } } }
 float p=par(w,vec3(0,1,0),1.); c=mix(c,min(vec3(1.),c*.75+irenk*.5),clamp(p,0.,1.)*.75); float r=length(w); c=mix(c,vec3(.55,.63,.74),smoothstep(28.,85.,r)); o=vec4(c,1); }'''


def bak(goz, hed, fov=42):
    f = np.array(hed, float) - goz; f /= np.linalg.norm(f); s = np.cross(f, [0, 1, 0]); s /= np.linalg.norm(s); u = np.cross(s, f); V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = s, u, -f; V[:3, 3] = -V[:3, :3] @ np.array(goz, float)
    n, z = .08, 300.; t = 1 / math.tan(math.radians(fov) / 2); P = np.zeros((4, 4)); P[0, 0], P[1, 1], P[2, 2], P[2, 3], P[3, 2] = t * H / W, t, (z + n) / (n - z), 2 * z * n / (n - z), -1; return P @ V


m4 = lambda a: np.asarray(a, 'f4').T.tobytes()
def matris(pos, olc=1., yaw=0., R=None):
    M = np.eye(4); c, s = math.cos(yaw), math.sin(yaw); Q = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) if R is None else np.asarray(R); M[:3, :3] = Q * (np.array(olc) if np.ndim(olc) else olc); M[:3, 3] = pos; return M


class Cizer:
    def __init__(s):
        c = s.c = moderngl.create_standalone_context(); S = 2; s.SS = S; s.fb = c.framebuffer(c.renderbuffer((W * S, H * S), 3, samples=4), c.depth_renderbuffer((W * S, H * S), samples=4)); s.f2 = c.simple_framebuffer((W * S, H * S), 3)
        v, f = glsl(PAK + '/shaders/raiton/raiton_ark.gdshader'); s.fx = c.program(vertex_shader=v, fragment_shader=f); s.b = c.program(vertex_shader=BV, fragment_shader=BF); s.z = c.program(vertex_shader=ZV, fragment_shader=ZF)
        s.zq = c.vertex_array(s.z, [(c.buffer(np.array([-1, -1, -1, 1, 1, -1, 1, 1], 'f4').tobytes()), '2f', 'p')]); L = np.load(TMP + '/lut.npy'); s.lut = c.texture3d((16, 16, 16), 3, L.astype('f4').tobytes(), dtype='f4'); s.lut.repeat_x = s.lut.repeat_y = s.lut.repeat_z = False
        s.va = {}; s.n = {}; s.bd = {}; s.tx = {}

    def beden(s, ad):
        if ad not in s.bd:
            d = s.bd[ad] = dict(np.load(TMP + '/npz/b_%s.npz' % ad))
            if ad in KESIK:      # önizleme: klip bırakış + .35 sn'de biter, oyunun poz bırakışı (saniyede 10 ağırlık = .10 sn, doğrusal) taklit edilir
                b = s.beden('_bekle'); k0 = int(d['hit']) + 10; n = max(int(d['n']), k0 + 8)
                for q in ('p', 'el'):
                    w = np.clip((np.arange(k0 + 1, n + 1) - k0 - .5) / 3., 0, 1).astype('f4').reshape(-1, *[1] * (d[q].ndim - 1)); d[q] = np.concatenate([d[q][:k0 + 1], d[q][k0:k0 + 1] * (1 - w) + b[q][:1] * w])
                d['n'] = n
        return s.bd[ad]

    def bva(s, ad, st, k):
        q = ('b', ad, st, k)
        if q not in s.va:
            d = s.beden(ad); P = d[st][k]; I = d['i']; fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); N = np.zeros_like(P); [np.add.at(N, I[:, j], fn) for j in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
            s.va[q] = s.c.vertex_array(s.b, [(s.c.buffer(np.hstack([P, N, d['c']]).astype('f4').tobytes()), '3f 3f 3f', 'iv', 'inn', 'ic')], s.c.buffer(I.astype('i4').tobytes()))
        return s.va[q]

    def doku(s, y):
        if y not in s.tx: im = Image.open(y).convert('RGBA'); s.tx[y] = s.c.texture(im.size, 4, im.tobytes()); s.tx[y].build_mipmaps()
        return s.tx[y]

    def kare(s, S, t, kam, ham=False):
        c = s.c; o = S(t); s.fb.use(); c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.CULL_FACE); c.clear(.55, .63, .74); goz, hed = [np.array(x, float) for x in kam[:2]]; sr = o.get('sars', 0) * .16; ph = math.floor(t * 30); d = np.array([math.sin(ph * 2.4), math.cos(ph * 3.1), 0]) * sr
        VP = bak(goz + d, hed + d, kam[2] if len(kam) > 2 else 42); I = np.zeros((4, 4), 'f4')
        for i, (p, g) in enumerate(o.get('isik', [])[:4]): I[i] = (*p, g)
        rk = o.get('irenk', (.35, .65, 1.)); gl = np.zeros((4, 4), 'f4')
        for i, g in enumerate(o['govde'][:4]): gl[i] = (g[3][0], g[3][2], .42, 0)
        z = s.z; z['VP'].write(m4(VP)); z['isik'].write(I.tobytes()); z['irenk'].value = rk; z['golge'].write(gl.tobytes()); L = o.get('iz', [])[:3]; z['izn'].value = len(L); a = np.zeros((6, 4), 'f4'); b = np.zeros((6, 4), 'f4')
        for i, (kid, ad, pos, boy, yaw, kor, al) in enumerate(L):
            boy = boy if np.ndim(boy) else (boy, boy); a[i] = (pos[0], pos[2], boy[0], boy[1]); b[i] = (yaw, kor, al, 0); s.doku('%s/assets/fx_bl/raiton/%s_%s.png' % (PAK, kid, ad)).use(1 + i); s.doku('%s/assets/fx_bl/raiton/%s_%s_kor.png' % (PAK, kid, ad)).use(4 + i)
            z['iza%d' % i].value = 1 + i; z['izb%d' % i].value = 4 + i
        z['izk'].write(a.tobytes()); z['izo'].write(b.tobytes()); s.zq.render(moderngl.TRIANGLE_STRIP)
        s.b['VP'].write(m4(VP)); s.b['isik'].write(I.tobytes()); s.b['irenk'].value = rk
        for ad, st, k, pos, yaw, *Q in o['govde']:
            if (vm := s.bva(ad, st, k)) is None: continue
            s.b['M'].write(m4(matris(pos, 1., yaw, Q[0] if Q else None)))
            for kn in (0., .008): s.b['kon'].value = kn; vm.render()
        s.lut.use(0); s.fx['lut'].value = 0; s.fx['VP'].write(m4(VP))
        for kid, ad, tp, pos, olc, yaw, *ek in o.get('fx', []):
            v = VERI[kid][ad]; ek = ek[0] if ek else {}; S_ = v['sure']
            if tp < 0 or (not v['dongu'] and tp >= S_): continue
            u = tp % S_ if v['dongu'] else tp; f = max(i for i, q in enumerate(v['zaman']) if q <= u + 1e-6 or i == 0); q = (kid, ad, f)
            if kid not in s.n: s.n[kid] = np.load(TMP + '/npz/%s.npz' % kid)
            if q not in s.va: nm = '%s_%02d' % (ad, f); s.va[q] = c.vertex_array(s.fx, [(c.buffer(s.n[kid][nm + '/v'].tobytes()), '3f 2f 4f', 'iv', 'iuv', 'ic')], c.buffer(s.n[kid][nm + '/i'].tobytes()))
            Y = ek.get('yol'); D = dict(yirt=ek.get('yirt', 0.), tohum=ek.get('tohum', .3), ZAMAN=t + 3., boya=tuple(v['boya']), yol_n=0 if Y is None else 24, yol_boy=v.get('yol_boy', 1.), **{x: tuple(v[x]) for x in ('c_beyaz', 'c_sari', 'c_turuncu', 'c_kizil', 'c_kor')})
            if Y is not None and 'yol' in s.fx: s.fx['yol'].write(np.asarray(Y, 'f4').tobytes())
            s.fx['M'].write(m4(matris(pos, olc, yaw, ek.get('R'))))
            for x, y in D.items():
                if x in s.fx: s.fx[x].value = y
            s.va[q].render()
        c.copy_framebuffer(s.f2, s.fb); return Image.frombytes('RGB', (W * s.SS, H * s.SS), s.f2.read(components=3, alignment=1)).transpose(Image.FLIP_TOP_BOTTOM).resize((W * s.SS, H * s.SS) if ham else (W, H), Image.LANCZOS)


# ---------------------------------------------------------------- sahne yardımcıları
def yapan(C, ad, t, tut=0., pos=(0, 0, 0), yaw=0.):
    """t: el mühürleri bittikten sonraki süre; tut = basılı tutma süresi. -> (gövde satırı, bırakıştan bu yana, eller[R,L])"""
    d = C.beden(ad); pre = int(d['hit']) / 30.; h = int(d['hit'])
    if t < pre: st, k = 'p', min(int(t * 30 * (h - .1 if tut else h) / h), h - 1)
    elif t < pre + tut: st, k = 'tp', int((t - pre) * 30) % int(d['tn'])
    else: st, k = 'p', min(h + int((t - pre - tut) * 30), int(d['n']))
    e = d['tel' if st == 'tp' else 'el'][k]; c, s = math.cos(yaw), math.sin(yaw); e = e @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]).T + np.array(pos); return (ad, st, k, pos, yaw), t - pre - tut, e


def hedef(C, u, pos, yaw=math.pi):
    """u: çarpılmadan bu yana (<0: bekliyor)"""
    if u < 0: return ('_bekle', 'p', 0, pos, yaw)
    d = C.beden('_carpil'); return ('_carpil', 'p', min(3 + int(u * 30), int(d['n'])), pos, yaw)


F = lambda n: ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', n)
KESIK = ('raigeki', 'raikyu')


def serit(C, kid, D):
    for ad, km in D['kam'].items():
        g = [(C.kare(D['sahne'](C), t, km(t) if callable(km) else km), t) for t in D['anlar']]; st = 3; r = -(-len(g) // st); w, h = W * 2 // 3, H * 2 // 3; P = Image.new('RGB', (w * st, 40 + h * r), (18, 20, 34)); d = ImageDraw.Draw(P)
        d.text((10, 5), '%s | %s | BLENDER, oyunda denenmedi' % (D['ad'], ad), font=F(22), fill=(150, 220, 255))
        for i, (m, t) in enumerate(g): x, y = i % st * w, 40 + i // st * h; P.paste(m.resize((w, h), Image.LANCZOS), (x, y)); d.text((x + 6, y + 2), '%.2f' % (t - D.get('t0', 0)), font=F(18), fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
        P.save('%s/kare/%s_%s.png' % (TMP, kid, ad))


def film(C, kid, D, fps=30):
    y = '%s/film/%s.mp4' % (TMP, kid); p = subprocess.Popen(['ffmpeg', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', y], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL); S = D['sahne'](C)
    for ad, km in list(D['kam'].items()):
        for i in range(int(D['son'] * fps)):
            t = i / fps; m = C.kare(S, t, km(t) if callable(km) else km); d = ImageDraw.Draw(m); d.text((10, 6), '%s  (Blender, oyunda denenmedi)' % D['ad'], font=F(18), fill=(255, 255, 255), stroke_width=2, stroke_fill=(10, 12, 30)); p.stdin.write(m.tobytes())
    p.stdin.close(); p.wait(); print('film', y, os.path.getsize(y) // 1024, 'KB')


def buyuk(C, kid, D):
    """büyük tek kareler (1920x1080)"""
    global W, H
    for i, (ad, t) in enumerate(D.get('buyuk', [])):
        km = D['kam'][ad]; o = C.kare(D['sahne'](C), t, km(t) if callable(km) else km, True); d = ImageDraw.Draw(o); d.text((16, 10), '%s  %.2f sn  (BLENDER, oyunda denenmedi)' % (D['ad'], t - D['t0']), font=F(30), fill=(255, 255, 255), stroke_width=3, stroke_fill=(10, 12, 30)); o.save('%s/buyuk/%s_%d.png' % (TMP, kid, i + 1))


if __name__ == '__main__':
    import sahneler as SH
    C = Cizer(); a = sys.argv[1:]; ids = [k[2:] for k in dir(SH) if k.startswith('s_')] if a[0] == 'hepsi' else a[0].split(',')
    for kid in ids:
        D = getattr(SH, 's_' + kid)(); a[1:] == ['film'] or serit(C, kid, D); a[1:] == ['film'] or buyuk(C, kid, D); a[1:] == ['serit'] or film(C, kid, D); print('tamam', kid, flush=True)
