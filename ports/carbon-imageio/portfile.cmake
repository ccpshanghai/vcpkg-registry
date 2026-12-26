vcpkg_from_git(
  OUT_SOURCE_PATH SOURCE_PATH
  # The fork ccpshanghai/imageio, branch `carbon-bind`: carbonengine's imageio plus KTX2 (ASTC LDR
  # and HDR 4x4, 6x6 and 8x8, uncompressed formats, volumes, cube maps), OpenVDB as an option, and
  # fixes to HostBitmap, Result and the TGA reader. It is the fork's `mobile-exp` at a33e66f1 plus
  # ASTC HDR 8x8. Pin a commit on the branch, never a topic branch's tip, which goes away with it.
  URL git@github.com:ccpshanghai/imageio.git
  REF e1b1faf9e660c47a0312e24218bc5491d337784a
  HEAD_REF carbon-bind
)

# NanoVDB volume support is the `openvdb` feature: a default feature on the desktop triplets and
# off on Android and iOS, which do not carry VDB (vcpkg.json "default-features").
vcpkg_check_features(OUT_FEATURE_OPTIONS FEATURE_OPTIONS
  FEATURES
    openvdb IMAGEIO_OPENVDB
)

vcpkg_cmake_configure(
  SOURCE_PATH ${SOURCE_PATH}
  OPTIONS
  ${FEATURE_OPTIONS}
  -DBUILD_TESTING=OFF
  -DVCPKG_USE_HOST_TOOLS=ON
  -DVCPKG_HOST_TRIPLET=${HOST_TRIPLET}
  -DCMAKE_BUILD_TYPE=${CARBON_BUILD_TYPE}
)

vcpkg_cmake_install()

vcpkg_cmake_config_fixup()
vcpkg_copy_pdbs()
ccp_externalize_apple_debuginfo()
