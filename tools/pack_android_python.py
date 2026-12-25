#!/usr/bin/env python
# Copyright © 2026 CCP ehf.
"""Check the CPython that .github/workflows/build-android-python.yml built, and pack it for a release

Needs ANDROID_NDK_HOME and NDK_VERSION. Writes the archive, the licenses of its libraries, the release's notes.md, and
cpython.json, which the app that unpacks the archive takes as it is.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
from pathlib import Path

TRIPLET = 'arm64-android-release'
ARCHITECTURE = TRIPLET.split('-')[0]

# The modules that are not built. Android lacks what the first seven need, and the port leaves out the other four.
ABSENT = {'NIS', 'SPWD', '_CRYPT', '_DBM', '_GDBM', '_POSIXSHMEM', '_SCPROXY',
          'READLINE', '_CURSES', '_CURSES_PANEL', '_TKINTER'}

NOTES = """\
CPython {python} for Android {architecture}: the `python3` port of this repository, built for `{triplet}`. For Windows \
hosts, which cannot cross-compile it.

| Made with | |
| --- | --- |
| NDK | `{ndk}` |
{baselines}

SHA-512 of `{archive}`:

```
{sha512}
```
"""


def check_modules(package):
    """CPython builds without a module when configure does not find what it needs, and only records its state."""
    sysconfigdata, = package.glob('lib/python3.*/_sysconfigdata_*.py')
    states = dict(re.findall(r"'MODULE_(\w+)_STATE': '([^']+)'", sysconfigdata.read_text()))
    missing = sorted(name for name, state in states.items() if state != 'yes' and name not in ABSENT)
    if missing or not states:
        sys.exit(f'error: CPython was built without {missing or "a record of its modules"}')


def check_openssl(dynload):
    """_ssl and _hashlib have to link the shared OpenSSL, so that a process has one copy."""
    readelf = next(Path(os.environ['ANDROID_NDK_HOME']).glob('toolchains/llvm/prebuilt/*/bin/llvm-readelf*'))
    for module in ('_ssl', '_hashlib'):
        library = next(dynload.glob(f'{module}.*so'))
        needed = subprocess.run([readelf, '--needed-libs', library], check=True, capture_output=True, text=True)
        if 'libcrypto' not in needed.stdout:
            sys.exit(f'error: {module} does not link the shared libcrypto')


def package_files(package, listing):
    """The files of the python3 package, without the two that vcpkg writes itself for every package: it stops
    when a port brings them along."""
    own = {'share/python3/vcpkg_abi_info.txt', 'share/python3/vcpkg.spdx.json'}
    names = [line.split('/', 1)[1] for line in listing.read_text().splitlines()]
    names = sorted(n for n in names if n and not n.endswith('/') and n not in own)
    links = [n for n in names if (package / n).is_symlink()]
    if links or len({n.lower() for n in names}) != len(names):
        sys.exit(f'error: Windows cannot unpack symlinks ({links}) or names that differ only by case')
    return names


def main(work, output, release):
    package = work / 'installed' / TRIPLET
    dynload, = package.glob('lib/python3.*/lib-dynload')
    check_modules(package)
    check_openssl(dynload)

    listing, = work.glob(f'installed/vcpkg/info/python3_*_{TRIPLET}.list')
    output.mkdir(parents=True, exist_ok=True)
    archive = output / f'{release}-{ARCHITECTURE}.tar.gz'
    with tarfile.open(archive, 'w:gz') as tar:
        for n in package_files(package, listing):
            tar.add(package / n, n)

    # Most of the libraries are linked into the modules, and their licenses ask for the notice.
    (output / f'{release}-{ARCHITECTURE}-licenses.txt').write_bytes(b'\n'.join(
        b'==== %s\n\n%s' % (path.parent.name.encode(), path.read_bytes())
        for path in sorted(package.glob('share/*/copyright')) if path.parent.name != 'python3'))

    configuration = json.loads((work / 'manifest/vcpkg-configuration.json').read_text())
    default, (own,) = configuration['default-registry'], configuration['registries']
    ports = sorted(path.parent.name for path in package.glob('share/*/copyright'))
    made_from = {
        default['repository']: {
            'baseline': default['baseline'],
            'paths': [f'ports/{port}' for port in ports if port not in own['packages']]},
        own['repository']: {
            'baseline': own['baseline'],
            'paths': [f'ports/{port}' for port in ports if port in own['packages']] + [f'triplets/{TRIPLET}.cmake']}}
    sha512 = hashlib.sha512(archive.read_bytes()).hexdigest()
    pin = {ARCHITECTURE: {
        'release': release, 'sha512': sha512, 'ndk': os.environ['NDK_VERSION'], 'made_from': made_from}}
    (output / 'cpython.json').write_text(json.dumps(pin, indent=2) + '\n')

    notes = NOTES.format(
        python=listing.name.split('_')[1],
        architecture=ARCHITECTURE,
        triplet=TRIPLET,
        ndk=os.environ['NDK_VERSION'],
        baselines='\n'.join(f"| {repository} | `{made['baseline']}` |" for repository, made in made_from.items()),
        archive=archive.name,
        sha512=sha512)
    (output / 'notes.md').write_text(notes)
    print(notes)


if __name__ == '__main__':
    command_line = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    command_line.add_argument('work', type=Path, help='The folder with vcpkg\'s manifest/ and installed/')
    command_line.add_argument('output', type=Path, help='The folder to write to')
    command_line.add_argument('release', help='The name of the release')
    args = command_line.parse_args()
    main(args.work, args.output, args.release)
