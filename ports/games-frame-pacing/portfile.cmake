# Swappy, prebuilt by Google: the AAR on Google's Maven carries a prefab module swappy_static per
# ABI (api 21, ndk 23, c++_shared). Only arm64-v8a is installed, the one ABI the mobile build has.
# Built from the AAR rather than from gamesdk source because the AAR's static library already
# embeds the classes.dex of SwappyDisplayManager (_binary_classes_dex_start), which a source build
# would have to produce with javac and d8.

vcpkg_download_distfile(AAR
    URLS "https://dl.google.com/android/maven2/androidx/games/games-frame-pacing/${VERSION}/games-frame-pacing-${VERSION}.aar"
    FILENAME "games-frame-pacing-${VERSION}.aar"
    SHA512 87274cf310cfdb53a44982655017a7edfd638f722b0e2096ad30c8fcf0bdccefdb92d7afe30f6d27543115934515dcdedea826977a32ab00bfc55a53c136a7f7
)

set(AAR_DIR "${CURRENT_BUILDTREES_DIR}/aar")
file(REMOVE_RECURSE "${AAR_DIR}")
file(MAKE_DIRECTORY "${AAR_DIR}")
file(ARCHIVE_EXTRACT INPUT "${AAR}" DESTINATION "${AAR_DIR}")

set(MODULE "${AAR_DIR}/prefab/modules/swappy_static")
file(INSTALL "${MODULE}/include/" DESTINATION "${CURRENT_PACKAGES_DIR}/include")
file(INSTALL "${MODULE}/libs/android.arm64-v8a/libswappy_static.a" DESTINATION "${CURRENT_PACKAGES_DIR}/lib")
file(INSTALL "${MODULE}/libs/android.arm64-v8a/libswappy_static.a" DESTINATION "${CURRENT_PACKAGES_DIR}/debug/lib")

file(INSTALL "${CMAKE_CURRENT_LIST_DIR}/games-frame-pacingConfig.cmake" DESTINATION "${CURRENT_PACKAGES_DIR}/share/${PORT}")
file(INSTALL "${CMAKE_CURRENT_LIST_DIR}/usage" DESTINATION "${CURRENT_PACKAGES_DIR}/share/${PORT}")
# The library is linked statically into what ships, so the notice carries the licence's full text.
vcpkg_install_copyright(
    FILE_LIST "${CMAKE_CURRENT_LIST_DIR}/LICENSE"
    COMMENT "Android Game Development Kit, games-frame-pacing ${VERSION}: Apache License 2.0.
Source: https://android.googlesource.com/platform/frameworks/opt/gamesdk"
)
