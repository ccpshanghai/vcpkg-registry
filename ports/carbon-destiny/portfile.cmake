vcpkg_from_git(
  OUT_SOURCE_PATH SOURCE_PATH
  URL git@github.com:carbonengine/destiny.git
  # 114e89f is main as of 2026-12-09, 37 commits past the v3.1.1 tag; the version stays 3.1.1
  # until upstream tags again.
  REF 114e89fa584f0e1a81eb0a679aabf41af8870072
  HEAD_REF main
  # Per-ball orbit planes for new-style orbits (Ballpark.SetOrbitPlane / ClearOrbitPlane /
  # GetOrbitPlane) and Ballpark.GetInterpolatedPosition, for the mobile prototype
  # prototype-destiny-ballpark. Downstream only: the planes are not in the state stream, and the
  # server does not know them.
  PATCHES
    orbit-plane.patch
)

vcpkg_cmake_configure(
  SOURCE_PATH ${SOURCE_PATH}
  OPTIONS
  -DBUILD_TESTING=OFF
  -DVCPKG_USE_HOST_TOOLS=ON
  -DVCPKG_HOST_TRIPLET=${HOST_TRIPLET}
  -DCMAKE_BUILD_TYPE=${CARBON_BUILD_TYPE}
)

vcpkg_cmake_install()

vcpkg_cmake_config_fixup()
set(BUILD_PATHS
        "${CURRENT_PACKAGES_DIR}/lib/*.pyd"
        "${CURRENT_PACKAGES_DIR}/debug/lib/*.pyd"
)
vcpkg_copy_pdbs(BUILD_PATHS ${BUILD_PATHS})
ccp_externalize_apple_debuginfo()
