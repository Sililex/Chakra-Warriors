"""Godot projesini Windows exe olarak dışa aktarır.
  python build.py test   -> Test\\ShinobiYolu_TEST.exe  (her değişiklikten sonra)
  python build.py main   -> Oyun\\ChakraWarriors.exe    ("güncelle" denince, sürüm artar)
"""
import os
import sys
import json
import shutil
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.join(ROOT, 'tools', 'Godot_v4.7.2-stable_win64_console.exe')
PROJ = os.path.join(ROOT, 'godot')
mode = sys.argv[1] if len(sys.argv) > 1 else 'test'
assert mode in ('test', 'main', 'arena', 'konoha')   # konoha: yeni Blender Konoha'yı gezme deneme exe'si (adı KONOHA içerir)
#   # arena: bire bir dövüş arenası deneme exe'si (adı ARENA içerince arena kipi açılır)
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'loop_guard.py')], check=True)   # süre harcamayan tekrarlı Tween yayın motorunu kilitler
if mode == 'main':   # İngilizcesi olmayan yazıyla yayın çıkmasın (Discord 2026-12-30: yarım çeviri)
    subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'i18n_extract.py'), '--denetle'], check=True)

ver_file = os.path.join(ROOT, 'VERSION')
version = open(ver_file).read().strip() if os.path.exists(ver_file) else '0.2.0'
if mode == 'main' and '--no-bump' not in sys.argv:
    a, b, c = map(int, version.split('.'))
    version = f'{a}.{b + 1}.0'
    open(ver_file, 'w').write(version)

build_json = os.path.join(PROJ, 'data', 'build.json')
import hashlib
def _world_key():
    # godot/scripts/world/village_bake.gd key() ile aynı: res:// yolu + dosya md5, sıralı; md5 hex'in ilk 12'si
    files = []
    dirs = ['scripts/world', 'data/world']
    sw = os.path.join(PROJ, 'scripts/world')
    dirs += ['scripts/world/' + sd for sd in os.listdir(sw) if os.path.isdir(os.path.join(sw, sd))]   # köy klasörleri (konoha_b, suna_b...)
    for d in dirs:
        for f in os.listdir(os.path.join(PROJ, d)):
            if f.endswith(('.gd', '.json', '.bin', '.png')):
                files.append('res://%s/%s' % (d, f))
    files += ['res://scripts/actors/character_model.gd', 'res://scripts/actors/outfit_parts.gd']
    files.sort()
    acc = ''.join(f + hashlib.md5(open(os.path.join(PROJ, f[6:]), 'rb').read()).hexdigest() for f in files)
    return hashlib.md5(acc.encode('utf-8')).hexdigest()[:12]
def _el_key():
    # elle yapılmış kıyafet önbelleği anahtarı: kıyafet kurulum kodunun içerik özeti. Sürüm numarasına bağlı değil:
    # kıyafet kodu değişmeyen güncellemelerde oyuncunun diskteki kıyafetleri korunur (eskiden her sürümde hepsi
    # oyun sırasında yeniden kuruluyordu -> her yerde takılma)
    d = os.path.join(PROJ, 'scripts', 'actors')
    files = sorted(f for f in os.listdir(d) if (f.startswith('set_el') or f.startswith('set_v2')) and f.endswith('.gd'))
    files += ['loft.gd', 'mb.gd']
    acc = ''.join(f + hashlib.md5(open(os.path.join(d, f), 'rb').read()).hexdigest() for f in files if os.path.exists(os.path.join(d, f)))
    return hashlib.md5(acc.encode('utf-8')).hexdigest()[:12]
def _pb_key():
    # yeni model (proto beden) saç / kıyafet disk önbelleği anahtarı: beden + saç kodunun içerik özeti
    d = os.path.join(PROJ, 'scripts', 'actors')
    acc = ''.join(hashlib.md5(open(os.path.join(d, f), 'rb').read()).hexdigest() for f in ['proto_body.gd', 'anime_hair.gd'])
    return hashlib.md5(acc.encode('utf-8')).hexdigest()[:12]
json.dump({'build': mode, 'version': version, 'world': _world_key(), 'el': _el_key(), 'pb': _pb_key()}, open(build_json, 'w'))

# Başlangıç köylerini pakete hazır koy: oyuncunun ilk açılışı ~20 sn kısalır (village_bake.gd try_load res://data/bake yedeği).
# Önbellek bu dünya anahtarıyla yoksa oyun bir kez gizli masaüstünde kurulup köyler pişirilir (tests/test_bake_villages.gd).
import shutil, re
_wk = _world_key()
_bdir = os.path.join(ROOT, '_tmp', 'bake_dev')
_pk = os.path.join(PROJ, 'data', 'bake')
shutil.rmtree(_pk, ignore_errors=True)
os.makedirs(_pk, exist_ok=True)
if mode not in ('test', 'konoha'):
    # BÜTÜN köyler pakete pişmiş girer (kullanıcı: boyut önemli değil, oyun sırasında köy kurulumu takılması olmasın)
    _vids = [v['id'] for v in json.load(open(os.path.join(PROJ, 'data', 'world', 'world.json'), encoding='utf8'))['villages']]
    # planlı (yeni) köyler pişirilmez, kendi planından kurulur: bu adım onlar için ~10 dk ve 10 GB bellek harcayıp 0 MB koyuyordu
    _gm = open(os.path.join(PROJ, 'scripts', 'core', 'game.gd'), encoding='utf8').read()
    _kurulu = json.loads(re.search(r'const KURULU := (\[[^\]]*\])', _gm).group(1))
    _vids = [v for v in _vids if v not in _kurulu]
    # build.json'da dünya anahtarı varken oyun kendi kayıt klasörüne (user://bake) pişirir; geliştirme koşusu _tmp/bake_dev'e
    _pj = open(os.path.join(PROJ, 'project.godot'), encoding='utf8').read()
    _cu = re.search(r'custom_user_dir_name="([^"]+)"', _pj)   # oyunun kayıt klasörü (project.godot'ta sabit; yeniden adlandırmada değişir)
    _ud = os.path.join(os.environ.get('APPDATA', ''), *(_cu.group(1).split('/') if _cu else ['Godot', 'app_userdata', 'ChakraWarriors']), 'bake')
    def _find(vid):
        for d in (_bdir, _ud):
            c = [os.path.join(d, '%s_%s.%s' % (vid, _wk, e)) for e in ('scn', 'dat')]
            if all(os.path.exists(p) for p in c):
                return c
        return None
    if not all(_find(v) for v in _vids):
        print('Köy önbelleği eksik, pişiriliyor (~10 dk)...')
        _env = dict(os.environ)
        _env.pop('BAKE_ANY', None)
        subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'hd.py'), '2400', os.path.join(ROOT, '_tmp', 'bake_run.txt'), '--log-file',
                        os.path.join(ROOT, '_tmp', 'test_godot.log'), '--path', PROJ, '--resolution', '1280x720', '--',
                        '--test=res://tests/test_bake_villages.gd'], cwd=PROJ, env=_env)
    _mb = 0
    for v in _vids:
        c = _find(v)
        if c:
            for p in c:
                shutil.copy(p, _pk)
                _mb += os.path.getsize(p)
        else:
            print('UYARI: %s önbelleği pişirilemedi, pakete konmadı' % v)
    print('Köy önbelleği pakete konuyor: %s, %d MB' % (', '.join(_vids), _mb // 1048576))

# Elle yapılmış kıyafetler pakete pişmiş girer (2026-12-02 kullanıcı: "boyut önemli değil, performans"): oyunda set kurulumu
# (set başına 200-750 ms donma) hiç olmaz. Kıyafet kodu değişmediyse (_el_key aynı) eski pişirim kullanılır.
_elk = _el_key() + _pb_key()   # yeni model (saç + kıyafet) pişirimi de aynı koşuda: beden / saç kodu değişince de yenilenir
_eld = os.path.join(PROJ, 'data', 'el')
_elstamp = os.path.join(_eld, 'key.txt')
if not (os.path.exists(_elstamp) and open(_elstamp).read().strip() == _elk):
    print('Kıyafetler pişiriliyor (~5-10 dk)...')
    _pj2 = open(os.path.join(PROJ, 'project.godot'), encoding='utf8').read()
    _cu2 = re.search(r'custom_user_dir_name="([^"]+)"', _pj2)
    _src = os.path.join(os.environ.get('APPDATA', ''), *(_cu2.group(1).split('/') if _cu2 else ['Godot', 'app_userdata', 'ChakraWarriors']), 'outfits_prebake')
    _psrc = os.path.join(os.path.dirname(_src), 'pb_prebake')
    shutil.rmtree(_src, ignore_errors=True)
    shutil.rmtree(_psrc, ignore_errors=True)
    _env2 = dict(os.environ)
    _env2['EL_PREBAKE'] = '1'
    # parça parça (her açılış 200 kurulum, bellek her açılışta sıfırlanır; tek açılış 10 GB'a çıkıp derlemeyi öldürüyordu)
    for _try in range(20):
        if os.path.exists(os.path.join(_src, 'done.txt')):
            break
        subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'hd.py'), '900', os.path.join(ROOT, '_tmp', 'el_prebake.txt'), '--log-file',
                        os.path.join(ROOT, '_tmp', 'el_prebake.log'), '--path', PROJ, '--resolution', '1280x720', '--',
                        '--test=res://tests/el_prebake.gd'], cwd=PROJ, env=_env2)
        print('  pişirme: %s' % (open(os.path.join(_src, 'progress.txt')).read() if os.path.exists(os.path.join(_src, 'progress.txt')) else '?'), flush=True)
    if not os.path.exists(os.path.join(_src, 'done.txt')):
        print('UYARI: kıyafet / saç pişirmesi bitmedi, eksik kalanlar oyunda ilk görüşte kurulur')
    shutil.rmtree(_eld, ignore_errors=True)
    os.makedirs(_eld, exist_ok=True)
    _n = 0
    for f in (os.listdir(_src) if os.path.isdir(_src) else []):
        if f.endswith('.res'):
            shutil.copy(os.path.join(_src, f), _eld)
            _n += 1
    _pbd = os.path.join(PROJ, 'data', 'pbhair')
    shutil.rmtree(_pbd, ignore_errors=True)
    os.makedirs(_pbd, exist_ok=True)
    _np = 0
    for f in (os.listdir(_psrc) if os.path.isdir(_psrc) else []):
        if f.endswith('.res'):
            shutil.copy(os.path.join(_psrc, f), _pbd)
            _np += 1
    if _n > 0 and os.path.exists(os.path.join(_src, 'done.txt')):
        open(_elstamp, 'w').write(_elk)
    print('Kıyafet pişirimi pakete: %d set, yeni model saç / kıyafet %d dosya' % (_n, _np))

name = {'test': 'ShinobiYolu_TEST', 'arena': 'ShinobiYolu_ARENA', 'konoha': 'ShinobiYolu_KONOHA'}.get(mode, 'ChakraWarriors')
out_dir = os.path.join(ROOT, {'test': 'Test', 'arena': 'Arena', 'konoha': 'KonohaTest'}.get(mode, 'Oyun'))
os.makedirs(out_dir, exist_ok=True)
for f in os.listdir(out_dir):  # eski (Python sürümü) exe'leri temizle
    if f.endswith('.exe') or f.endswith('.pck'):
        os.remove(os.path.join(out_dir, f))
exe = os.path.join(out_dir, name + '.exe')


def used_sketchfab():
    """Kodda kullanılan hayran modeli klasörleri (sf_models.gd + sf_props.gd içindeki "file": "...")."""
    import re
    used = set()
    for rel in ('scripts/actors/sf_models.gd', 'scripts/actors/sf_props.gd'):
        f = os.path.join(PROJ, rel)
        if os.path.exists(f):
            src = open(f, encoding='utf8').read()
            if 'const USE_FAN := false' in src:   # hayran silah/aksesuar modelleri kapalı: pakete girmesin
                continue
            used |= set(re.findall(r'"file":\s*"([^"]+)"', src))
    # yerler için doğrudan yolla yüklenen modeller (ör. Sonun Vadisi: res://assets/sketchfab/valley_of_end/...)
    f = os.path.join(PROJ, 'scripts/world/build_sites.gd')
    if os.path.exists(f):
        used |= set(re.findall(r'res://assets/sketchfab/([^/"]+)/', open(f, encoding='utf8').read()))
    return used


# kullanılmayan Sketchfab modellerini paketten çıkar (assets/sketchfab ~1.4 GB)
presets = os.path.join(PROJ, 'export_presets.cfg')
presets_orig = open(presets, encoding='utf8', newline='').read()
sf_dir = os.path.join(PROJ, 'assets', 'sketchfab')
excl = ['tests/*']
if mode == 'konoha':   # gezme kipi tests/test_konoha_bl.gd içinde: yalnız o pakete girer
    excl = ['tests/%s' % f for f in sorted(os.listdir(os.path.join(PROJ, 'tests'))) if not f.startswith('test_konoha_bl.gd')]
if os.path.isdir(sf_dir):
    used = used_sketchfab()
    unused = sorted(d for d in os.listdir(sf_dir) if os.path.isdir(os.path.join(sf_dir, d)) and d not in used)
    excl += ['assets/sketchfab/%s/*' % d for d in unused]
    print(f'Sketchfab: {len(used & set(os.listdir(sf_dir)))} model pakette, {len(unused)} dışarıda')
# paket 4 GB'ı aştı (2026-12-16, Blender köyleri): Windows exe'ye gömülemiyor -> exe + ayrı .pck (aynı klasörde)
presets_orig2 = presets_orig.replace('binary_format/embed_pck=true', 'binary_format/embed_pck=false')
# KARTLI=1: gölgelendiriciler derlenmiş girsin diye dışa aktarma ekran kartıyla yapılır. VARSAYILAN DEĞİL (2026-12-23): bütün modeller karta
# yükleniyor, kart belleği %65'te doldu (VkResult -2) ve modeller boş kaydedilebiliyordu
_kartli = os.environ.get('KARTLI') == '1'
if not _kartli:
    pass
elif 'shader_baker/enabled' in presets_orig2:
    presets_orig2 = presets_orig2.replace('shader_baker/enabled=false', 'shader_baker/enabled=true')
else:
    presets_orig2 = presets_orig2.replace('[preset.0.options]\n', '[preset.0.options]\n\nshader_baker/enabled=true\n', 1).replace('[preset.0.options]\r\n', '[preset.0.options]\r\n\r\nshader_baker/enabled=true\r\n', 1)
# Blender'da iyileştirilen kıyafet (data/el_bl) varsa pişmiş eskisi pakete girmez: oyun hep yenisini okuyor (SetEl.pisik), ikisi birden ~800 MB fazlalıktı
_blk = os.path.join(PROJ, 'data', 'el_bl')
_yeni = sorted(f for f in os.listdir(_blk) if f.endswith('.res')) if os.path.isdir(_blk) else []
excl += ['data/el/' + f for f in _yeni if os.path.exists(os.path.join(_eld, f))]
print('Kıyafet: %d Blender sürümü pakette, eskileri dışarıda' % len(_yeni))
# ön ayardaki liste 'tests/*, addons/*': baştaki tests/* yerine bizim liste konur, gerisi (addons) kalır
# exe özelliklerinde sürüm numarası (Zutuk0, 0.634); satır sonu dosyanınki
_nl = '\r\n' if '\r\n' in presets_orig2 else '\n'
presets_orig2 = presets_orig2.replace('application/company_name=', 'application/file_version="%s.0"%sapplication/product_version="%s.0"%sapplication/company_name=' % (version, _nl, version, _nl), 1)
assert 'exclude_filter="tests/*' in presets_orig2, 'export_presets.cfg dışarıda bırakma satırı değişmiş'
open(presets, 'w', encoding='utf8', newline='').write(presets_orig2.replace('exclude_filter="tests/*', 'exclude_filter="%s' % ', '.join(excl), 1))
# Godot çevirdiği malzemeleri (.tres -> .res) saklar ve yalnız .tres değişince yeniler: doku dosyası yokken çevrilen malzeme, doku sonradan
# gelse de pakete DOKUSUZ giriyordu (2026-12-31: 46 köy malzemesi). Saklanan çeviriler her derlemede baştan yapılır (~60 dosya).
shutil.rmtree(os.path.join(PROJ, '.godot', 'exported'), ignore_errors=True)
try:
    subprocess.run([GODOT, '--log-file', os.path.join(ROOT, '_tmp', 'test_godot.log'), '--headless', '--path', PROJ, '--import'], capture_output=True)
    if _kartli:
        _cik = os.path.join(ROOT, '_tmp', 'export_cikti.txt')
        subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'hd.py'), '2400', _cik, '--log-file', os.path.join(ROOT, '_tmp', 'test_godot.log'), '--path', PROJ, '--export-release', 'Windows', exe], cwd=PROJ)
        r = subprocess.CompletedProcess([], 0, open(_cik, encoding='utf8', errors='replace').read() if os.path.exists(_cik) else '', '')
        if "Can't create buffer" in r.stdout:
            sys.exit('EXPORT BASARISIZ: kart belleği doldu, paket bozuk olabilir (KARTLI olmadan derle)')
    else:
        r = subprocess.run([GODOT, '--log-file', os.path.join(ROOT, '_tmp', 'test_godot.log'), '--headless', '--path', PROJ, '--export-release', 'Windows', exe], capture_output=True, text=True)
finally:
    open(presets, 'w', encoding='utf8', newline='').write(presets_orig)
json.dump({'build': 'dev', 'version': version}, open(build_json, 'w'))
errors = [l for l in (r.stdout + r.stderr).splitlines() if 'ERROR' in l and 'leaked' not in l and 'still in use' not in l]
if not os.path.exists(exe):
    print('\n'.join(errors[-30:]))
    sys.exit('EXPORT BASARISIZ')
print(f'OK -> {exe}  (v{version}, {os.path.getsize(exe) // 1048576} MB)')
# FORK: models / data missing from the public source (tools/asset_pack.py) ship beside the exe. Only once the game mounts them.
_ap = os.path.join(ROOT, 'upstream_assets', 'upstream_assets.pck')
if 'asset_pack.gd' in open(os.path.join(PROJ, 'project.godot'), encoding='utf8').read():
    if not os.path.exists(_ap):
        sys.exit('upstream_assets.pck is missing, run: python tools/asset_pack.py <upstream version tag>')
    try:
        os.link(_ap, os.path.join(out_dir, 'upstream_assets.pck'))   # hard link: no second 4.5 GB on disk
    except OSError:
        shutil.copy2(_ap, out_dir)
    print('OK -> upstream_assets.pck')
if mode == 'main':   # beceri deneme exe'si: aynı oyun, adı SKILLTEST içerince menüsüz deneme modu açılır
    import shutil
    sk = os.path.join(ROOT, 'SkillTest')
    os.makedirs(sk, exist_ok=True)
    shutil.copy2(exe, os.path.join(sk, 'ShinobiYolu_SKILLTEST.exe'))
    if os.path.exists(exe[:-4] + '.pck'):
        shutil.copy2(exe[:-4] + '.pck', os.path.join(sk, 'ShinobiYolu_SKILLTEST.pck'))
    print('OK -> SkillTest\ShinobiYolu_SKILLTEST.exe')
