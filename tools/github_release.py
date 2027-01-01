## GitHub release: python tools/github_release.py "notlar"
## VERSION'daki sürümle release açar; Oyun/ klasörünü bloklu paket olarak yükler (tools/make_pack.py; launcher yalnız değişen blokları indirir).
## Kimlik: git credential / Git Credential Manager.
import subprocess, json, urllib.request, urllib.error, sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_pack

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
out = subprocess.run(['git', 'credential', 'fill'], input='protocol=https\nhost=github.com\n\n', capture_output=True, text=True).stdout
tok = dict(l.split('=', 1) for l in out.splitlines() if '=' in l).get('password')
if not tok:
    sys.exit('GitHub kimliği yok (önce bir kez git push ile giriş yap)')
H = {'Authorization': 'token ' + tok, 'Accept': 'application/vnd.github+json'}
repo = 'Sokucushindo/Chakra-Warriors'
tag = 'v' + open('VERSION').read().strip()
notes = sys.argv[1] if len(sys.argv) > 1 else ''
ln = os.path.join('launcher', 'bin', 'ChakraWarriorsLauncher.exe')
subprocess.run([sys.executable, os.path.join('tools', 'build_launcher.py')], check=True)
cik = os.path.join('_tmp', 'yayin')
os.makedirs(cik, exist_ok=True)
for f in os.listdir(cik):   # önceki yayından / yarım kalan denemeden kalan paket
    if f.startswith('ChakraWarriors_v'):
        os.remove(os.path.join(cik, f))
oku = open(os.path.join('tools', 'oku_beni.txt'), encoding='utf-8').read().replace('{v}', tag[1:])
files = make_pack.yap(make_pack.oyun_dosyalari('Oyun') + [(ln, 'ChakraWarriorsLauncher.exe')], cik, tag) + [make_pack.kopru(cik, tag, ln, oku)]
body = {'tag_name': tag, 'target_commitish': 'main', 'name': 'Chakra Warriors ' + tag, 'draft': True,   # dosyaların hepsi yüklenince yayınlanır
        'body': notes + '\n\n**The game only works through the launcher.** Download: ChakraWarriorsLauncher.exe. Put it in its own folder and run it: it installs the game and keeps it updated. '
                'The .cwp and .cwm files are the game data the launcher reads.'}


def api(url, data, method):
    req = urllib.request.Request(url, data=None if data is None else json.dumps(data).encode(), headers=H, method=method)
    t = urllib.request.urlopen(req, timeout=60).read()
    return json.loads(t) if t else {}


try:
    r = api('https://api.github.com/repos/%s/releases' % repo, body, 'POST')
except urllib.error.HTTPError as e:
    sys.exit('release hata %s %s' % (e.code, e.read()[:300]))
# launcher ayrıca: yeni oyuncu yalnız bu küçük exe'yi indirir, oyunu o kurar ve günceller (tools/build_launcher.py)
for f in files + [ln]:
    up = r['upload_url'].split('{')[0] + '?name=' + os.path.basename(f)
    # curl -T ile akışla (2026-12-14: read() 1.4 GB'ı belleğe alıp bellek darlığında öldü, urllib akışı sonda 408 aldı)
    cp = subprocess.run(['curl', '-sS', '-X', 'POST', '-T', f, '-H', 'Authorization: token ' + tok, '-H', 'Content-Type: application/octet-stream', up],
                        capture_output=True, text=True)
    try:
        a = json.loads(cp.stdout or '{}')
    except ValueError:
        a = {}
    if a.get('state') != 'uploaded' or a.get('size') != os.path.getsize(f):
        api(r['url'], None, 'DELETE')   # yarım taslak kalmasın; oyuncular hiç görmedi
        sys.exit('yükleme hata %s %s %s' % (f, cp.stdout[:300], cp.stderr[-300:]))
    print('OK', os.path.basename(f), a['size'], flush=True)
r = api(r['url'], {'draft': False, 'make_latest': 'true'}, 'PATCH')
for f in files:
    os.remove(f)
print('YAYINDA', r['html_url'])
