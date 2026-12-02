cmake_minimum_required(VERSION 3.8)
project(garlileo VERSION 0.1.0 LANGUAGES C CXX)

#######################################################################
# Build flags
#######################################################################
add_compile_options(-Wall -Wextra -Wno-unused-function -O3 -march=native)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

#######################################################################
# Dependencies (aligned with package.xml and docker/Dockerfile)
#######################################################################
find_package(ament_cmake     REQUIRED)
find_package(rclcpp          REQUIRED)
find_package(sensor_msgs     REQUIRED)
find_package(std_msgs        REQUIRED)
find_package(geometry_msgs   REQUIRED)
find_package(nav_msgs        REQUIRED)
find_package(pcl_ros         REQUIRED)
find_package(pcl_conversions REQUIRED)
find_package(rosbag2_cpp     REQUIRED)
find_package(rosbag2_storage REQUIRED)
find_package(spot_msgs       REQUIRED)

find_package(Eigen3          REQUIRED)
find_package(Ceres           REQUIRED)
find_package(cereal          REQUIRED)
find_package(PCL             REQUIRED)
find_package(yaml-cpp        REQUIRED)
# Resolve system fmt before spdlog so system spdlog (/usr) does not pull an incompatible fmt
# (e.g. fmt v12 from another sourced workspace on CMAKE_PREFIX_PATH).
find_package(fmt QUIET NO_CMAKE_ENVIRONMENT_PATH NO_CMAKE_PATH)
if(NOT fmt_FOUND)
  find_package(fmt REQUIRED)
endif()
find_package(spdlog          REQUIRED)
find_package(magic_enum      REQUIRED)

# PCL <-> Qhull alias (Ubuntu 22.04/24.04 libqhull-dev ships Qhull::qhull_r)
if(NOT TARGET QHULL::QHULL)
  find_library(QHULL_LIB qhull_r REQUIRED)
  add_library(QHULL::QHULL SHARED IMPORTED)
  set_target_properties(QHULL::QHULL PROPERTIES IMPORTED_LOCATION ${QHULL_LIB})
endif()

# Local third-party CMake packages built via ./build_thirdparty.sh
set(THIRDPARTY_ROOT ${CMAKE_CURRENT_SOURCE_DIR}/thirdparty)
set(tiny-viewer_DIR ${THIRDPARTY_ROOT}/ctraj/thirdparty/tiny-viewer-install/lib/cmake/tiny-viewer)
find_package(tiny-viewer REQUIRED)

set(ctraj_DIR ${THIRDPARTY_ROOT}/ctraj-install/lib/cmake/ctraj)
find_package(ctraj REQUIRED)
link_directories(${THIRDPARTY_ROOT}/ctraj-install/lib)
link_directories(${THIRDPARTY_ROOT}/ctraj/thirdparty/tiny-viewer-install/lib)

# Disable PCL pre-compile for custom point types
add_definitions(-DPCL_NO_PRECOMPILE)

#######################################################################
# Source files
#######################################################################
file(GLOB_RECURSE SRC_CORE   CONFIGURE_DEPENDS src/core/*.cpp)
file(GLOB_RECURSE SRC_CONFIG CONFIGURE_DEPENDS src/config/*.cpp)
file(GLOB_RECURSE SRC_SENSOR CONFIGURE_DEPENDS src/sensor/*.cpp)
file(GLOB_RECURSE SRC_VIEW   CONFIGURE_DEPENDS src/view/*.cpp)
set(ALL_SRC ${SRC_CORE} ${SRC_CONFIG} ${SRC_SENSOR} ${SRC_VIEW})

#######################################################################
# Core library
#######################################################################
add_library(garlileo_core SHARED ${ALL_SRC})

set(PROJECT_INCLUDE_DIR ${CMAKE_CURRENT_SOURCE_DIR}/include)

target_include_directories(garlileo_core PUBLIC
  $<BUILD_INTERFACE:${PROJECT_INCLUDE_DIR}>
  $<INSTALL_INTERFACE:include>)
if(EXISTS /usr/local/include/magic_enum)
  target_include_directories(garlileo_core PUBLIC /usr/local/include/magic_enum)
endif()

ament_target_dependencies(garlileo_core PUBLIC
  rclcpp
  sensor_msgs
  std_msgs
  geometry_msgs
  nav_msgs
  pcl_ros
  pcl_conversions
  rosbag2_cpp
  rosbag2_storage
  spot_msgs)

target_link_libraries(garlileo_core PUBLIC
  Eigen3::Eigen
  Ceres::ceres
  yaml-cpp
  spdlog::spdlog
  fmt::fmt
  magic_enum::magic_enum
  ctraj)

#######################################################################
# Executables
#######################################################################
add_executable(garlileo_node_exe exe/main.cpp)

ament_target_dependencies(garlileo_node_exe
  rclcpp
  sensor_msgs
  std_msgs
  geometry_msgs
  nav_msgs
  rosbag2_cpp
  rosbag2_storage
  spot_msgs)

target_link_libraries(garlileo_node_exe
  garlileo_core
  spdlog::spdlog
  fmt::fmt
  ctraj)

#######################################################################
# Installation
#######################################################################
install(
  DIRECTORY ${THIRDPARTY_ROOT}/ctraj-install/lib/
            ${THIRDPARTY_ROOT}/ctraj/thirdparty/tiny-viewer-install/lib/
  DESTINATION lib
)
install(TARGETS
  garlileo_core garlileo_node_exe
  ARCHIVE DESTINATION lib
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION lib/${PROJECT_NAME})

install(DIRECTORY launch/
        DESTINATION share/${PROJECT_NAME}/launch
        FILES_MATCHING PATTERN "*.launch.py" PATTERN "*.launch.xml")

set(DATA_DIRS config dataset)
if(EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/param)
  list(APPEND DATA_DIRS param)
endif()

install(DIRECTORY ${DATA_DIRS}
        DESTINATION share/${PROJECT_NAME})

set_target_properties(garlileo_node_exe PROPERTIES
  INSTALL_RPATH "\$ORIGIN/../:\$ORIGIN/../../ctraj-install/lib")

ament_package()
