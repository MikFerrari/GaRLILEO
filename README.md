
<p align="center">

  <h1 align="center"> <b><em>GaRLILEO</em></b> : Gravity-aligned Radar-Leg-Inertial Enhanced Odometry
 </h1>

  <p align="center">
    <a href="https://github.com/ChiyunNoh/GaRLILEO.git"><img src="https://img.shields.io/badge/-C++-blue?logo=cplusplus" /></a>
    <a href="https://github.com/ChiyunNoh/GaRLILEO.git"><img src="https://img.shields.io/badge/Linux-FCC624?logo=linux&logoColor=black" /></a>
    <a href="https://github.com/ChiyunNoh/GaRLILEO.git"><img src="https://img.shields.io/badge/ROS2-Humble-blue" /></a>
    <a href="https://github.com/ChiyunNoh/GaRLILEO.git"><img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License: MIT" /></a>
    </a>
  </p>

  <h3 align="center"><a href="https://arxiv.org/abs/2511.13216">Arxiv</a> | <a href="https://garlileo.github.io/GaRLILEO/">Project</a> | <a href="https://www.youtube.com/watch?v=SgGc2kqXyaA">Video</a> | <a href="https://garlileo.github.io/GaRLILEO/">Dataset</a></h3>
  <div align="center"></div>
</p>
  <p align="center">
    <a href="https://chiyunnoh.github.io/"><strong>Chiyun Noh<sup>1*</sup></strong></a>
    ·
    <a href="https://sangwoojung98.github.io"><strong>Sangwoo Jung<sup>1*</sup></strong></a>
    ·
    <a href="https://hanjun815.github.io/"><strong>Hanjun Kim<sup>1</sup></strong></a>
    ·
    <a href="https://jeffreyyh.github.io/"><strong>Yafei Hu<sup>2</sup></strong></a>
    ·
    <a href="https://scholar.google.com/citations?user=69iQSpoAAAAJ&hl=en"><strong>Laura Herlant<sup>2</sup></strong></a>
    ·
    <a href="https://ayoungk.github.io/"><strong>Ayoung Kim<sup>1†</sup></strong></a>
    <br/>
    <small><sup>1</sup>Robust Perception and Mobile Robotics Lab (RPM)</small> &emsp;&emsp;
    <small><sup>2</sup>Robotics and AI Institute (RAI)</small>
    <span class="eql-cntrb"><small><br><sup>*</sup>Indicates Equal Contribution</small></span>
  </p>

<p align="center">
  <img src="fig/GaRLILEO_teaser.png" width="700" />
</p>

This repository contains the code for <b>GaRLILEO: Gravity-aligned Radar-Leg-Inertial Enhanced Odometry</b>. 

<!-- TABLE OF CONTENTS -->
<details open="open" style='padding: 10px; border-radius:5px 30px 30px 5px; border-style: solid; border-width: 1px;'>
  <summary>Table of Contents</summary>
  <ol>
    <li>
      <a href="#abstract">Abstract</a>
    </li>
    <li>
      <a href="#dataset">Dataset</a>
    </li>
    <li>
      <a href="#quick-start">Quick Start</a>
    </li>
    <li>
      <a href="#docker">Docker</a>
    </li>
    <li>
      <a href="#acknowledgments">Acknowledgements</a>
    </li>
    <li>
      <a href="#citation">Citation</a>
    </li>
    <li>
      <a href="#contact">Contact</a>
    </li>
  </ol>
</details>

## Update
[19/11/2025]: Full code of GaRLILEO released.

[30/04/2026]: GaRLILEO is accepted to IJRR. 

## Abstract

<details>
  <summary>click to expand</summary>
Deployment of legged robots for navigating challenging terrains (eg. stairs, slopes, and unstructured environments) has gained increasing preference over wheel-based platforms. In such scenarios, accurate odometry estimation is a preliminary requirement for stable locomotion, localization, and mapping. Traditional proprioceptive approaches, which rely on leg kinematics sensor modalities and inertial sensing, suffer from irrepressible vertical drift caused by frequent contact impacts, foot slippage, and vibrations, particularly affected by inaccurate roll and pitch estimation. Existing methods incorporate exteroceptive sensors such as LiDAR or cameras. Further enhancement has been introduced by leveraging gravity vector estimation to add additional observations on roll and pitch, thereby increasing the accuracy of vertical pose estimation. However, these approaches tend to degrade in feature-sparse or repetitive scenes and are prone to errors from double-integrated IMU acceleration. To address these challenges, we propose <b><em>GaRLILEO</em></b>, a novel gravity-aligned continuous-time radar-leg-inertial odometry framework. GaRLILEO decouples velocity from the IMU by building a continuous-time ego-velocity spline from SoC radar Doppler and leg kinematics information, enabling seamless sensor fusion which mitigates odometry distortion. In addition, GaRLILEO can reliably capture accurate gravity vectors leveraging a novel soft S2-constrained gravity factor, improving vertical pose accuracy without relying on LiDAR or cameras. Evaluated on a self-collected real-world dataset with diverse indoor-outdoor trajectories, GaRLILEO demonstrates state-of-the-art accuracy, particularly in vertical odometry estimation on stairs and slopes. We open-source both our dataset and algorithm to foster further research in legged robot odometry and SLAM.
</details>

## Dataset
<p align="center">
  <img src="fig/GaRLILEO_system.png" width="859" />
</p>
The <b><em>GaRLILEO Dataset</em></b> contains diverse sequences captured by a legged robot equipped with a millimeter-wave radar, IMU, and leg kinematics sensors. It spans indoor and outdoor environments with various elevation profiles, loop trajectories, and motion dynamics. For more details, please refer to the <a href="https://garlileo.github.io/GaRLILEO/">Project Page</a>.

## Quick Start

### Dependencies
Tested on:
* Ubuntu 24.04 LTS + ROS 2 Jazzy (default in `docker/Dockerfile`) or Ubuntu 22.04 LTS + ROS 2 Humble
* Ceres 2.2.0, PCL >= 1.13, Eigen 3.4.0, cereal, yaml-cpp, spdlog, fmt, qhull, magic_enum
* Source-installed third-party libraries: **Sophus**, **Pangolin v0.9**, and the git submodules **ctraj** + **tiny-viewer** (built via `./build_thirdparty.sh`)

### 1. Set Workspace Paths & Clone Repositories (with Submodules)

Set your ROS 2 workspace and dependency underlay paths once upfront (all commands below use these variables):

```bash
export ROS_DISTRO=${ROS_DISTRO:-jazzy}
export GARLILEO_WS=~/garlileo_ws
export GARLILEO_DEPS_WS=~/garlileo_deps_ws

mkdir -p "${GARLILEO_WS}/src"
cd "${GARLILEO_WS}/src"
git clone --recursive https://github.com/ChiyunNoh/GaRLILEO.git
git clone https://github.com/SangwooJung98/SPOT_ego_Velocity.git
```

*(If you cloned `GaRLILEO` without `--recursive`, run `git submodule update --init --recursive` inside `${GARLILEO_WS}/src/GaRLILEO` before building.)*

### 2. Install ROS & System Dependencies

Install all ROS 2 and system packages declared in `package.xml` via `rosdep`, plus the OpenGL/Wayland headers needed by Pangolin:

```bash
cd "${GARLILEO_WS}"
rosdep update
rosdep install --from-paths src/GaRLILEO src/SPOT_ego_Velocity --ignore-src -r -y

sudo apt-get update && sudo apt-get install -y --no-install-recommends \
  libepoxy-dev libglew-dev libgl1-mesa-dev \
  libegl1-mesa-dev libwayland-dev libxkbcommon-dev wayland-protocols
```

Then import and build the non-rosdep CMake dependencies pinned in [`dependencies.repos`](dependencies.repos) (`magic_enum`, `Sophus`, `Pangolin v0.9`) in `${GARLILEO_DEPS_WS}` (which persists on a host volume across Docker container recreations):

```bash
mkdir -p "${GARLILEO_DEPS_WS}/src"
cd "${GARLILEO_DEPS_WS}"
vcs import src < "${GARLILEO_WS}/src/GaRLILEO/dependencies.repos"
colcon build --merge-install --cmake-args \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_POSITION_INDEPENDENT_CODE=ON \
  -DBUILD_TESTS=OFF -DBUILD_EXAMPLES=OFF \
  -DSOPHUS_USE_BASIC_LOGGING=ON -DBUILD_SOPHUS_TESTS=OFF -DBUILD_SOPHUS_EXAMPLES=OFF \
  -DMAGIC_ENUM_OPT_BUILD_TESTS=OFF -DMAGIC_ENUM_OPT_BUILD_EXAMPLES=OFF
```

### 3. Build Third-Party Submodules & ROS 2 Packages

Source the dependency underlay **before** running `./build_thirdparty.sh` so `ctraj` and `tiny-viewer` locate `magic_enum`, `Sophus`, and `Pangolin`:

```bash
source "/opt/ros/${ROS_DISTRO}/setup.bash"
source "${GARLILEO_DEPS_WS}/install/setup.bash"

cd "${GARLILEO_WS}/src/GaRLILEO"
chmod +x build_thirdparty.sh
./build_thirdparty.sh

cd "${GARLILEO_WS}"
colcon build --symlink-install --packages-up-to garlileo
source install/setup.bash
```

### 4. Configure Dataset Paths in YAML (No Launch-File Edits Needed)

Set both the input ROS 2 bag path and output directory directly in `dataset/<Sequence>/config.yaml` (`~` is expanded automatically):

```yaml
Configor:
  DataStream:
    BagPath: ~/datasets/GaRLILEO/<sequence_bag>
    StartTime: 0
    OutputPath: ~/garlileo_results
```

### 5. Launch

```bash
# SNU GaRLILEO dataset (reads BagPath / StartTime / OutputPath from dataset/GaRLILEO/config.yaml)
ros2 launch garlileo garlileo.launch.py

# RAI MoCap dataset (reads from dataset/mocap/config.yaml)
ros2 launch garlileo garlileo_mocap.launch.py

# Optional CLI overrides (without editing YAML)
ros2 launch garlileo garlileo.launch.py \
  config_path:=/path/to/custom_config.yaml \
  rosbag_path:=/path/to/another_bag \
  start_time:=5 \
  use_rviz:=false
```

### 6. Trajectory Evaluation (`evo`)

GaRLILEO exports estimated trajectories in TUM format to `<OutputPath>/garlileo_output/poses.txt` (see [`src/core/garlileo.cpp`](src/core/garlileo.cpp)). For `evo_ape` / `evo_rpe` scoring commands and a detailed explanation of **Umeyama alignment** (with code pointers), see [`docs/umeyama_alignment.md`](docs/umeyama_alignment.md).

## Docker

`docker/Dockerfile` and `docker/compose.yml` (CPU) + `docker/compose.gpu.yml` (NVIDIA GPU overlay) build a non-root container matched to your host `UID`/`GID` so bind-mounted files keep your local ownership (no `sudo` or `safe.directory` workarounds required).

```bash
export GARLILEO_WS=~/garlileo_ws
export DATASET_DIR=~/datasets/GaRLILEO

mkdir -p "${GARLILEO_WS}/src"
cd "${GARLILEO_WS}/src"
git clone --recursive https://github.com/ChiyunNoh/GaRLILEO.git
git clone https://github.com/SangwooJung98/SPOT_ego_Velocity.git
```

Set **BagPath** (e.g. `~/data/<sequence_bag>`) and **OutputPath** (e.g. `~/garlileo_ws/results`) in `dataset/{Sequence}/config.yaml`, then build and enter the container:

```bash
cd "${GARLILEO_WS}/src/GaRLILEO/docker"
# Defaults to ROS 2 Jazzy; set ROS_DISTRO=humble for Humble
bash ./build.sh

# CPU-only host (uses compose.yml):
bash ./run.sh
# NVIDIA GPU host (requires NVIDIA Container Toolkit; uses compose.yml + compose.gpu.yml):
bash ./run.sh --gpu
# Equivalent raw docker compose command for GPU:
#   docker compose -f compose.yml -f compose.gpu.yml up -d && docker compose -f compose.yml -f compose.gpu.yml exec garlileo bash

# Inside the container:
cd ~/garlileo_ws/src/GaRLILEO
./build_thirdparty.sh
cd ~/garlileo_ws
colcon build --symlink-install --packages-up-to garlileo
source install/setup.bash
ros2 launch garlileo garlileo.launch.py
```

## Acknowledgments
Special thanks to the members of the <b>Robotics and AI Institute (RAI)</b> for their support in conducting experiments and for many insightful discussions. 

Our code is based on <a href="https://github.com/Unsigned-Long/River.git">River</a>.


## Citation

```
@article{noh2025garlileo,
  title={GaRLILEO: Gravity-aligned radar-leg-inertial enhanced odometry},
  author={Noh, Chiyun and Jung, Sangwoo and Kim, Hanjun and Hu, Yafei and Herlant, Laura and Kim, Ayoung},
  journal={The International Journal of Robotics Research},
  pages={02783649261457941},
  year={2025},
  publisher={SAGE Publications Sage UK: London, England}
}
```

## Contact
If you have any questions, please contact:

- Chiyun Noh {[gch06208@snu.ac.kr]()}
