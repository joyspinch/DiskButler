"""Package only the runtime files after building the three desktop targets, with unified integrity & signing checks."""
import argparse
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import plistlib
import shutil
import sys
import tarfile
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SDK_DIR = Path(os.environ.get('ZAN_SDK', str(ROOT.parent / 'zan-lang')))
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(SDK_DIR / 'scripts'))

from verify_compliance import LEGAL_DOCS, ensure_compliant  # noqa: E402
import zan_release_pipeline as pipeline  # noqa: E402

OUT = ROOT / 'build/desktop'
EXE = OUT / 'win-x64/DiskButler.exe'
WIN = OUT / 'DiskButler-win-x64.zip'
LINUX = OUT / 'DiskButler-linux-x64.tar.gz'
MAC = OUT / 'DiskButler-macos-arm64.tar.gz'


def archive(path, files):
    files['README.md'] = ROOT / 'README.md'
    for doc_name in LEGAL_DOCS:
        files[doc_name] = ROOT / doc_name
    with tarfile.open(path, 'w:gz', compresslevel=9) as tar:
        for name, source in sorted(files.items()):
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


def package(codesign='-', notarize=False, notary_profile='', win_cert_pfx='', win_cert_thumbprint=''):
    ensure_compliant(ROOT, quiet=True)
    win_rep = pipeline.verify_pe_bundle_integrity(EXE, expected_arch='win-x64')
    if win_cert_pfx or win_cert_thumbprint or os.environ.get('ZAN_WIN_CERT_PFX') or os.environ.get('ZAN_WIN_CERT_THUMBPRINT'):
        pipeline.sign_windows_authenticode(EXE.parent, pfx_path=win_cert_pfx, thumbprint=win_cert_thumbprint)

    with zipfile.ZipFile(WIN, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for pe_item in sorted(EXE.parent.glob('*')):
            if pe_item.is_file() and pe_item.suffix.lower() in ('.exe', '.dll'):
                z.write(pe_item, pe_item.name)
        for doc_name in LEGAL_DOCS:
            z.write(ROOT / doc_name, doc_name)
    with zipfile.ZipFile(WIN) as z:
        if z.read(EXE.name) != EXE.read_bytes():
            raise ValueError(EXE)

    archive(LINUX, {name: OUT / 'linux-x64' / name for name in (
        'DiskButler', 'DiskButler.png', 'fonts/DiskButlerSansSC-Regular.ttf', 'fonts/OFL.txt')})

    plist = dict(CFBundleName='DiskButler', CFBundleExecutable='DiskButler',
                 CFBundleIdentifier='app.diskbutler.desktop', CFBundlePackageType='APPL',
                 CFBundleIconFile='DiskButler.icns', NSHighResolutionCapable=True,
                 CFBundleVersion='1.5', CFBundleShortVersionString='1.5')

    with tempfile.TemporaryDirectory(prefix='diskbutler_mac_') as td:
        app_dir = Path(td) / 'DiskButler.app'
        (app_dir / 'Contents/MacOS').mkdir(parents=True)
        (app_dir / 'Contents/Resources').mkdir(parents=True)
        shutil.copy2(OUT / 'macos-arm64/DiskButler', app_dir / 'Contents/MacOS/DiskButler')
        os.chmod(app_dir / 'Contents/MacOS/DiskButler', 0o755)
        shutil.copy2(OUT / 'macos-arm64/DiskButler.icns', app_dir / 'Contents/Resources/DiskButler.icns')
        for doc_name in LEGAL_DOCS:
            shutil.copy2(ROOT / doc_name, app_dir / 'Contents/Resources' / doc_name)
        ensure_compliant(ROOT, stage_dir=app_dir, require_staged_legal=True, quiet=True)
        (app_dir / 'Contents/PkgInfo').write_bytes(b'APPL????')
        (app_dir / 'Contents/Info.plist').write_bytes(plistlib.dumps(plist))

        mac_rep = pipeline.verify_macho_bundle_integrity(app_dir, expected_arch='macos-arm64')
        mac_sign = {'verified': False, 'mode': 'unsigned'}
        if codesign and codesign != 'none' and sys.platform == 'darwin':
            mac_sign = pipeline.sign_and_notarize_macos(
                app_dir, identity=codesign, notarize=notarize, notary_profile=notary_profile
            )

        mac_files = {}
        for p in sorted(app_dir.rglob('*')):
            if p.is_file():
                rel = 'DiskButler.app/' + p.relative_to(app_dir).as_posix()
                mac_files[rel] = p.read_bytes()
        archive(MAC, mac_files)

    (OUT / 'release-manifest.json').write_text(
        json.dumps({'win': win_rep, 'mac': mac_rep, 'macSigning': mac_sign}, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )

    sums = []
    for file in [EXE, WIN, LINUX, MAC]:
        print(file.name, file.stat().st_size)
        sums.append(hashlib.sha256(file.read_bytes()).hexdigest() + '  ' + file.relative_to(OUT).as_posix() + '\n')
    (OUT / 'SHA256SUMS.txt').write_bytes(''.join(sums).encode())


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--codesign', default=os.environ.get('ZAN_CODESIGN_IDENTITY', '-'))
    ap.add_argument('--notarize', action='store_true')
    ap.add_argument('--notary-profile', default='')
    ap.add_argument('--win-cert-pfx', default='')
    ap.add_argument('--win-cert-thumbprint', default='')
    ap.add_argument('--check-compliance', action='store_true', help='Run compliance gate only')
    ns = ap.parse_args()
    if ns.check_compliance:
        ensure_compliant(ROOT)
        raise SystemExit(0)
    package(
        codesign=ns.codesign,
        notarize=ns.notarize,
        notary_profile=ns.notary_profile,
        win_cert_pfx=ns.win_cert_pfx,
        win_cert_thumbprint=ns.win_cert_thumbprint,
    )
