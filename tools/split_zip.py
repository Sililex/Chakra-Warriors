"""GitHub Release'te tek dosya sınırı 2 GiB: zip bunu aşarsa .zip.001, .002... parçalarına bölünür (launcher sırayla indirip birleştirir).
Eski launcher parçaları bilmez, yalnız ChakraWarriors_*.zip arar: ona küçük köprü zip'i verilir (yeni launcher + full_download_needed.txt);
kurunca kendini yeniler, yeni launcher işareti görüp parçaları indirir. github_release.py çağırır."""
import os, zipfile

LIMIT = 1900 * 1048576   # bunu aşan zip bölünür
PART = 1024 * 1048576


def pack(zipn, launcher, limit=LIMIT, part=PART):
    """Yüklenecek dosyalar. Parçalı pakette köprü zip'i de listededir."""
    size = os.path.getsize(zipn)
    if size <= limit:
        return [zipn]
    out = []
    with open(zipn, 'rb') as f:
        k = 0
        while f.tell() < size:
            k += 1
            pn = '%s.%03d' % (zipn, k)
            left = part
            with open(pn, 'wb') as o:
                while left > 0:
                    b = f.read(min(left, 8 << 20))
                    if not b:
                        break
                    o.write(b)
                    left -= len(b)
            out.append(pn)
    assert sum(map(os.path.getsize, out)) == size
    bridge = zipn[:-4] + '_launcher.zip'
    with zipfile.ZipFile(bridge, 'w', zipfile.ZIP_DEFLATED) as z:
        z.write(launcher, 'ChakraWarriors/ChakraWarriorsLauncher.exe')
        z.writestr('ChakraWarriors/full_download_needed.txt', 'The launcher downloads the full game.\r\n')
    return out + [bridge]
