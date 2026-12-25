# games-frame-pacing::swappy_static -- Swappy's static library and its headers (<swappy/swappyVk.h>).
# It needs the NDK libraries android and log; Vulkan comes from the consumer (libvulkan).
get_filename_component(_GFP_PREFIX "${CMAKE_CURRENT_LIST_DIR}/../.." ABSOLUTE)
if(NOT TARGET games-frame-pacing::swappy_static)
    add_library(games-frame-pacing::swappy_static STATIC IMPORTED)
    set_target_properties(games-frame-pacing::swappy_static PROPERTIES
        IMPORTED_LOCATION "${_GFP_PREFIX}/lib/libswappy_static.a"
        INTERFACE_INCLUDE_DIRECTORIES "${_GFP_PREFIX}/include"
        INTERFACE_LINK_LIBRARIES "android;log")
endif()
unset(_GFP_PREFIX)
