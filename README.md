# vcpkg-registry

CCP Games' public vcpkg registry for developing its [Carbon engine](https://www.ccpgames.com/carbon)

This registry is intended to be used in addition to the [official Microsoft vcpkg registry](https://github.com/microsoft/vcpkg).

## Contributing to this registry
- Place your contributions in a branch
- Either follow the [Steps 3 and 4 as mentioned in the documentation](https://learn.microsoft.com/en-us/vcpkg/produce/publish-to-a-git-registry)
- Or use the provided `update_ports.py` utility to achieve the same result, e.g.: `python tools/update_ports.py`.
  - The utility expects that `VCPKG_ROOT` [has been set up correctly](https://learn.microsoft.com/en-us/vcpkg/get_started/get-started-packaging?pivots=shell-bash#2---configure-the-vcpkg_root-environment-variable).
- Open a PR from your branch onto main.

## Custom toolchains and triplets

This registry provides a set of custom vcpkg triplets and toolchains. These are to ensure that all Carbon components are
compiled correctly for supported target platforms, and build configurations.

One thing that may seem odd about the custom toolchains is that they are split in two files, one suffixed with `-carbon` 
and the other with `-triplet`. This split is done to avoid unnecessarily including vcpkg's very own platform-specific
toolchain files when building a component as a top-level project. At the time of this writing, such an include would be
unproblematic, but it does introduce a possible failure point that can strike at inopportune moments.

In order to make use of the triplet files inside `triplets/`, the environment variable `PATH_TO_VCPKG_ROOT` must be 
defined as the absolute path to the root of a valid VCPKG installation.

This is needed because [recent changes in the vcpkg-tool](https://github.com/microsoft/vcpkg-tool/pull/1931) removed the ability to access the VCPKG_ROOT environment variable from inside the VCPKG build environment, while `VCPKG_LOAD_VCVARS_ENV` is set to `ON`.

Carbon components should contain vcpkg as a submodule, and set `PATH_TO_VCPKG_ROOT` in CMakePresets.json:
```json
  "configurePresets": [
    {
      "toolchainFile": "${sourceDir}/vendor/github.com/microsoft/vcpkg/scripts/buildsystems/vcpkg.cmake",
      ...
      "environment": {
        "PATH_TO_VCPKG_ROOT": "${sourceDir}/vendor/github.com/microsoft/vcpkg"
      }
    },
```

## The prebuilt CPython for Android

CPython cannot be cross-compiled for Android on Windows. A Windows host unpacks a build of the `python3` port instead,
from a release of this repository. The workflow `.github/workflows/build-android-python.yml` makes that release on
Linux. It is needed again when `ports/python3`, `ports/zlib`, the triplet `arm64-android-release`, the NDK or the vcpkg
baseline changes:

- If the NDK or the vcpkg baseline changes, change the versions at the top of the workflow. A PR that touches the
  workflow builds CPython, but releases nothing.
- Push a tag `python-<version of the port>-android-<number>` on the merged commit, with a number that is not used yet.
  The workflow builds the ports of that commit and drafts a release.
- Check the draft and publish it. Its `cpython.json` has the release, the SHA-512 of the archive and what the archive
  was made from. The app that unpacks the archive takes this file as it is.

Never replace the files of a published release. Use the next number instead.

The app does not compare its NDK with the one that built the archive, because nothing in the archive links
`libc++_shared.so`. If a C++ library that links it is ever added, both have to be the same version, and the app has to
compare them.
