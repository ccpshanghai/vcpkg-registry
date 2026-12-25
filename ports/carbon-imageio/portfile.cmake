vcpkg_from_git(
  OUT_SOURCE_PATH SOURCE_PATH
  # M3 = imageio is the seventh fork (spec §2.5): the ASTC/KTX2 work lives on
  # ccpshanghai/imageio. Pins point at the merged commit on the fork's mobile-exp rather than
  # a topic branch's tip -- a pin to a retired branch breaks the day the branch goes (the same
  # trap the trinity pin fix walked one level up). Landed bottom-up: fork -> port URL/REF
  # (here) -> registry PR -> trinity baseline bump.
  #
  # prototype-texture-conversion M2: ccpshanghai/imageio#6 squash-merged into mobile-exp
  # (uncompressed and 3D KTX2, R16F as VkFormat 76, OpenVDB optional, ASTC volumes, five
  # HostBitmap/TGA/build fixes).
  #
  # prototype-texture-conversion M3: ccpshanghai/imageio#7 squash-merged into mobile-exp
  # (KTX2 cube maps, ASTC HDR 4x4 and 6x6, R16_UNORM).
  #
  # prototype-space-helm-scene: ccpshanghai/imageio#8 squash-merged into mobile-exp
  # (KTX2 R32_SFLOAT, VkFormat 100, for the 32-bit float hangar traffic textures).
  URL git@github.com:ccpshanghai/imageio.git
  REF a33e66f1699c25e589eaa8c223622bbabc7dbf30
  HEAD_REF mobile-exp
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
