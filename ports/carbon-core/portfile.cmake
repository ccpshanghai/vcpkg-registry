vcpkg_from_git(
  OUT_SOURCE_PATH SOURCE_PATH
  URL https://github.com/ccpshanghai/core.git
  # mobile-exp (98fd278) plus upstream carbonengine/core 033d1d2, 80931e3, 021f35d, 0a27236:
  # CcpGetTickCount uses CLOCK_MONOTONIC on every POSIX platform, so blue's clock keeps
  # wall time on Android (it used clock(), process CPU time). prototype-destiny-ballpark.
  REF 309392ff1eae053fe852b99216a3381d5652a6ce
  HEAD_REF mobile-exp
)

vcpkg_check_features(OUT_FEATURE_OPTIONS FEATURE_OPTIONS
    FEATURES
      telemetry   WITH_TELEMETRY
      docs        BUILD_DOCUMENTATION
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
