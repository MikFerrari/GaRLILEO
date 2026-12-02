# GaRLILEO Docker image — aligned with package.xml and CMakeLists.txt
# Supports ROS 2 Jazzy (Ubuntu 24.04, default) or Humble (Ubuntu 22.04)
ARG ROS_DISTRO=jazzy
FROM ros:${ROS_DISTRO}-ros-base

ARG ROS_DISTRO=jazzy
ARG USERNAME=garlileo
ARG USER_UID=1000
ARG USER_GID=${USER_UID}
ARG CORE=8
ARG EXPERIMENTAL_ZENOH_RMW=FALSE

ENV DEBIAN_FRONTEND=noninteractive
ENV SHELL=/bin/bash
SHELL ["/bin/bash", "-c"]

# Create/remap non-root user matching host UID/GID so bind-mounted files keep host ownership
RUN if getent group "${USER_GID}" >/dev/null; then \
      groupmod -n "${USERNAME}" "$(getent group "${USER_GID}" | cut -d: -f1)"; \
    else \
      groupadd --gid "${USER_GID}" "${USERNAME}"; \
    fi \
    && if getent passwd "${USER_UID}" >/dev/null; then \
      usermod -l "${USERNAME}" -d "/home/${USERNAME}" -m "$(getent passwd "${USER_UID}" | cut -d: -f1)"; \
    else \
      useradd --uid "${USER_UID}" --gid "${USER_GID}" -m "${USERNAME}"; \
    fi

# 1. ROS 2 and system dependencies matching package.xml & CMakeLists.txt
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ca-certificates \
    cmake \
    curl \
    git \
    locales \
    ninja-build \
    pkg-config \
    python3-argcomplete \
    python3-colcon-common-extensions \
    python3-colcon-mixin \
    python3-pip \
    python3-rosdep \
    python3-yaml \
    sudo \
    wget \
    ros-dev-tools \
    ros-${ROS_DISTRO}-ament-cmake \
    ros-${ROS_DISTRO}-pcl-conversions \
    ros-${ROS_DISTRO}-pcl-ros \
    ros-${ROS_DISTRO}-rosbag2-cpp \
    ros-${ROS_DISTRO}-rosbag2-storage \
    ros-${ROS_DISTRO}-rviz2 \
    ros-${ROS_DISTRO}-rviz-default-plugins \
    $(if [ "${EXPERIMENTAL_ZENOH_RMW}" = "TRUE" ]; then echo "ros-${ROS_DISTRO}-rmw-zenoh-cpp"; fi) \
    libceres-dev \
    libcereal-dev \
    libeigen3-dev \
    libegl1-mesa-dev \
    libepoxy-dev \
    libflann-dev \
    libfmt-dev \
    libgl1-mesa-dev \
    libglew-dev \
    libgoogle-glog-dev \
    libgflags-dev \
    libpcl-dev \
    libqhull-dev \
    libspdlog-dev \
    libsuitesparse-dev \
    libwayland-dev \
    libxkbcommon-dev \
    libyaml-cpp-dev \
    pcl-tools \
    wayland-protocols \
    && echo "${USERNAME} ALL=(root) NOPASSWD:ALL" > "/etc/sudoers.d/${USERNAME}" \
    && chmod 0440 "/etc/sudoers.d/${USERNAME}" \
    && locale-gen en_US.UTF-8 \
    && update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8 \
    && rm -rf /var/lib/apt/lists/*

# 2. magic_enum (header-only)
RUN git clone --branch v0.9.7 --depth 1 https://github.com/Neargye/magic_enum.git /tmp/magic_enum \
    && cmake -S /tmp/magic_enum -B /tmp/magic_enum/build \
       -DMAGIC_ENUM_OPT_BUILD_TESTS=OFF \
       -DMAGIC_ENUM_OPT_BUILD_EXAMPLES=OFF \
    && cmake --install /tmp/magic_enum/build \
    && rm -rf /tmp/magic_enum

# 3. Sophus (header-only, required by thirdparty/ctraj & GaRLILEO)
RUN git clone --branch 1.24.6 --depth 1 https://github.com/strasdat/Sophus.git /tmp/Sophus \
    && cmake -S /tmp/Sophus -B /tmp/Sophus/build \
       -DSOPHUS_USE_BASIC_LOGGING=ON \
       -DBUILD_SOPHUS_TESTS=OFF \
       -DBUILD_SOPHUS_EXAMPLES=OFF \
    && cmake --install /tmp/Sophus/build \
    && rm -rf /tmp/Sophus

# 4. Pangolin v0.9 (required by thirdparty/ctraj/thirdparty/tiny-viewer)
RUN git clone --branch v0.9 --depth 1 https://github.com/stevenlovegrove/Pangolin.git /tmp/Pangolin \
    && cmake -S /tmp/Pangolin -B /tmp/Pangolin/build \
       -DBUILD_TESTS=OFF \
       -DBUILD_EXAMPLES=OFF \
       -DCMAKE_BUILD_TYPE=Release \
       -DCMAKE_INSTALL_PREFIX=/usr/local \
    && cmake --build /tmp/Pangolin/build -j${CORE} \
    && cmake --install /tmp/Pangolin/build \
    && ldconfig \
    && rm -rf /tmp/Pangolin

RUN mkdir -p "/home/${USERNAME}/garlileo_ws" "/home/${USERNAME}/data" \
    && chown -R "${USERNAME}:${USERNAME}" "/home/${USERNAME}" \
    && printf '%s\n' \
       "source /opt/ros/${ROS_DISTRO}/setup.bash" \
       "if [ -f \"/home/${USERNAME}/garlileo_ws/install/setup.bash\" ]; then" \
       "  source \"/home/${USERNAME}/garlileo_ws/install/setup.bash\"" \
       "fi" \
       >> "/home/${USERNAME}/.bashrc"

ENV NVIDIA_VISIBLE_DEVICES=all
ENV NVIDIA_DRIVER_CAPABILITIES=graphics,compute,utility

USER ${USERNAME}
WORKDIR /home/${USERNAME}/garlileo_ws
CMD ["/bin/bash"]
