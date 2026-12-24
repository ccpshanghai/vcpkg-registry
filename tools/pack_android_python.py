#!/usr/bin/env python
"""Check the CPython that .github/workflows/build-android-python.yml built, and pack it for a release

    python tools/pack_android_python.py <work> <output> <name>

<work> holds the vcpkg manifest in manifest/ and what vcpkg installed in installed/. Needs ANDROID_NDK_HOME
and NDK_VERSION. Writes <name>.tar.gz, <name>.json, <name>-licenses.txt and the release's notes.md to <output>.
"""
import hashlib
import json
import os
import re
import struct
import subprocess
import sys
import tarfile
from pathlib import Path

TRIPLET = 'arm64-android-release'
MODULES = Path(__file__).with_name('android_python_modules.txt')

NOTES = """\
CPython {python} for Android arm64, API level {android_api}: the `python3` port of this repository, built for \
`{triplet}`. For Windows hosts, which cannot cross-compile it.

| Made with | |
| --- | --- |
| NDK | `{ndk}` |
{baselines}

SHA-512 of `{archive}`:

```
{sha512}
```
"""


def check_modules(dynload):
    """The port builds without a module whose library or header it did not find, so compare with a list."""
    found = {p.name.split('.')[0] for p in dynload.glob('*.so')}
    wanted = {line for line in MODULES.read_text().splitlines() if line and not line.startswith('#')}
    if found != wanted:
        sys.exit('error: missing modules: %s; not in %s: %s'
                 % (sorted(wanted - found), MODULES.name, sorted(found - wanted)))


def check_openssl(dynload):
    """_ssl and _hashlib have to link the shared OpenSSL, so that a process has one copy."""
    readelf = next(Path(os.environ['ANDROID_NDK_HOME']).glob('toolchains/llvm/prebuilt/*/bin/llvm-readelf*'))
    for module in ('_ssl', '_hashlib'):
        library = next(dynload.glob(module + '.*so'))
        needed = subprocess.run([readelf, '--needed-libs', library], check=True, capture_output=True, text=True)
        if 'libcrypto' not in needed.stdout:
            sys.exit('error: %s does not link the shared libcrypto' % module)


def android_note(library):
    """The API level and the NDK build number that the linker recorded in the library."""
    data = library.read_bytes()
    header = data.rfind(struct.pack('<III', 8, 132, 1), 0, data.find(b'Android\0') + 1)
    if header < 0:
        sys.exit('error: %s has no Android note' % library)
    api, _, build = struct.unpack_from('<I64s64s', data, header + 20)
    return api, build.rstrip(b'\0').decode()


def installed_versions(installed):
    """Every Android package that vcpkg installed, with its version."""
    records = [installed / 'vcpkg/status', *sorted((installed / 'vcpkg/updates').glob('*'))]
    versions = {}
    for block in re.split(r'\n\s*\n', '\n\n'.join(p.read_text() for p in records if p.is_file())):
        fields = dict(re.findall(r'^([\w-]+): (.*)$', block, re.M))
        if fields.get('Architecture') == TRIPLET and 'Version' in fields:
            port = fields.get('Port-Version')
            versions[fields['Package']] = fields['Version'] + ('#' + port if port else '')
    return versions


def package_files(installed):
    """The files of the python3 package, without the two that vcpkg writes itself for every package: it stops
    when a port brings them along."""
    listing, = installed.glob('vcpkg/info/python3_*_%s.list' % TRIPLET)
    own = {'share/python3/vcpkg_abi_info.txt', 'share/python3/vcpkg.spdx.json'}
    names = [line.split('/', 1)[1] for line in listing.read_text().splitlines()]
    names = sorted(n for n in names if n and not n.endswith('/') and n not in own)
    links = [n for n in names if (installed / TRIPLET / n).is_symlink()]
    if links or len({n.lower() for n in names}) != len(names):
        sys.exit('error: Windows cannot unpack symlinks (%s) or names that differ only by case' % links)
    return names


def main(work, output, name):
    installed = work / 'installed'
    package = installed / TRIPLET
    libpython, = package.glob('lib/libpython3.*.so')
    dynload, = package.glob('lib/python3.*/lib-dynload')
    check_modules(dynload)
    check_openssl(dynload)
    api, build = android_note(libpython)
    ndk = os.environ['NDK_VERSION']
    if ndk.split('.')[-1] != build:
        sys.exit('error: CPython was built with NDK build %s, not %s' % (build, ndk))

    def anonymous(entry):
        entry.uid = entry.gid = entry.mtime = 0
        entry.uname = entry.gname = ''
        return entry

    names = package_files(installed)
    output.mkdir(parents=True, exist_ok=True)
    archive = output / (name + '.tar.gz')
    with tarfile.open(archive, 'w:gz') as tar:
        for n in names:
            tar.add(package / n, n, filter=anonymous)

    libraries = installed_versions(installed)
    python = libraries.pop('python3')
    # Most of the libraries are linked into the modules, and their licenses ask for the notice.
    (output / (name + '-licenses.txt')).write_bytes(b'\n'.join(
        b'==== %s\n\n%s' % (port.encode(), (package / 'share' / port / 'copyright').read_bytes())
        for port in sorted(libraries)))

    configuration = json.loads((work / 'manifest/vcpkg-configuration.json').read_text())
    registries = [configuration['default-registry'], *configuration['registries']]
    record = {
        'archive': archive.name,
        'sha512': hashlib.sha512(archive.read_bytes()).hexdigest(),
        'files': len(names),
        'python': python,
        'triplet': TRIPLET,
        'android_api': api,
        'ndk': ndk,
        'baselines': {r['repository']: r['baseline'] for r in registries},
        'libraries': libraries,
    }
    text = json.dumps(record, indent=2) + '\n'
    (output / (name + '.json')).write_text(text)
    baselines = '\n'.join('| %s | `%s` |' % item for item in record['baselines'].items())
    (output / 'notes.md').write_text(NOTES.format(**{**record, 'baselines': baselines}))
    print(text)


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
