vcpkg_from_git(
  OUT_SOURCE_PATH SOURCE_PATH
  URL https://github.com/ccpshanghai/blueexposure.git
  # ccpshanghai/blueexposure with upstream carbonengine/blueexposure v2.3.0 merged, plus the Invoke
  # hook (libblue_invoke, BlueInvoke.h, BlueInvokeName.h), interface typeinfo that one library owns
  # on Android and Apple platforms, and the MSVC 14.5x build.
  REF 86fd266b1ead90bcd0ab5fc25d68db6b2f5ef3a5
  HEAD_REF mobile-exp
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
vcpkg_copy_pdbs()