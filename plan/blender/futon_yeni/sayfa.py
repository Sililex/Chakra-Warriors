"""python sayfa.py <id> : kareleri tek sayfada toplar (serit / yakin / poz) + video"""
import sys, os, glob, subprocess
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hava import CIK
kid = sys.argv[1]; R = os.path.join(CIK, 'render', kid)
def sayfa(k, sut, cik, g=None):
    f = sorted(glob.glob(os.path.join(R, k)))
    if not f: return
    I = [Image.open(x) for x in f]; w, h = I[0].size
    if g: h = h * g // w; w = g
    s = Image.new('RGB', (w * sut, h * ((len(I) + sut - 1) // sut)))
    for i, x in enumerate(I): s.paste(x.resize((w, h), Image.LANCZOS), (i % sut * w, i // sut * h))
    s.save(cik, quality=90); print(cik, s.size)
for b in sorted({os.path.basename(x).split('_')[1] for x in glob.glob(os.path.join(R, 'serit_*'))}): sayfa('serit_%s_*' % b, 4, os.path.join(CIK, 'sayfa_%s_%s.jpg' % (kid, b)), 480)
sayfa('yakin_*', 3, os.path.join(CIK, 'sayfa_%s_yakin.jpg' % kid)); sayfa('poz_*', 10, os.path.join(CIK, 'sayfa_%s_poz.jpg' % kid), 200)
if glob.glob(os.path.join(R, 'v_*.jpg')) and '-v' in sys.argv: subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-threads', '2', '-framerate', '30', '-i', os.path.join(R, 'v_%04d.jpg'), '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', os.path.join(CIK, 'video_%s.mp4' % kid)]); print('video')
