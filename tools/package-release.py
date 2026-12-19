"""Package only the runtime files after building the three desktop targets."""
import hashlib
from io import BytesIO
from pathlib import Path
import plistlib
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build/desktop'
EXE = OUT / 'win-x64/DiskButler.exe'
WIN = OUT / 'DiskButler-win-x64.zip'
LINUX = OUT / 'DiskButler-linux-x64.tar.gz'
MAC = OUT / 'DiskButler-macos-arm64.tar.gz'


def archive(path, files):
    files['README.md'] = ROOT / 'README.md'
    with tarfile.open(path, 'w:gz', compresslevel=9) as tar:
        for name, source in files.items():
            data = source if isinstance(source, bytes) else source.read_bytes()
            info = tarfile.TarInfo('DiskButler/' + name)
            info.size = len(data)
            info.mode = 0o755 if Path(name).name == 'DiskButler' else 0o644
            tar.addfile(info, BytesIO(data))
    with tarfile.open(path, 'r:gz') as tar:
        for name, source in files.items():
            entry = tar.getmember('DiskButler/' + name)
            if Path(name).name == 'DiskButler' and entry.mode != 0o755:
                raise ValueError(name)
            expected = source if isinstance(source, bytes) else source.read_bytes()
            if tar.extractfile(entry).read() != expected:
                raise ValueError(name)


def package():
    with zipfile.ZipFile(WIN, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.write(EXE, EXE.name)
    with zipfile.ZipFile(WIN) as z:
        if z.read(EXE.name) != EXE.read_bytes():
            raise ValueError(EXE)
    archive(LINUX, {name: OUT/'linux-x64'/name for name in (
        'DiskButler', 'DiskButler.png', 'fonts/DiskButlerSansSC-Regular.ttf', 'fonts/OFL.txt')})
    plist = dict(CFBundleName='DiskButler', CFBundleExecutable='DiskButler',
                 CFBundleIdentifier='app.diskbutler.desktop', CFBundlePackageType='APPL',
                 CFBundleIconFile='DiskButler.icns', NSHighResolutionCapable=True,
                 CFBundleVersion='1.5', CFBundleShortVersionString='1.5')
    archive(MAC, {'DiskButler.app/Contents/MacOS/DiskButler': OUT/'macos-arm64/DiskButler',
                  'DiskButler.app/Contents/Resources/DiskButler.icns': OUT/'macos-arm64/DiskButler.icns',
                  'DiskButler.app/Contents/Info.plist': plistlib.dumps(plist)})
    sums = []
    for file in [EXE, WIN, LINUX, MAC]:
        print(file.name, file.stat().st_size)
        sums.append(hashlib.sha256(file.read_bytes()).hexdigest()+'  '+file.relative_to(OUT).as_posix()+'\n')
    (OUT / 'SHA256SUMS.txt').write_bytes(''.join(sums).encode())


if __name__ == '__main__':
    package()
