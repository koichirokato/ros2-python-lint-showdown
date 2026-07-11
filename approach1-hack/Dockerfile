# build context = repo root (see docker-compose.yml)
FROM ros:jazzy-ros-base

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3-pip \
    python3-flake8 \
    python3-flake8-import-order \
    ros-jazzy-ament-flake8 \
    ros-jazzy-ament-mypy \
    python3-colcon-common-extensions \
    && rm -rf /var/lib/apt/lists/*

# flake8-functions is not available via rosdep/apt, so it's the one package
# installed by hand via pip here.
RUN pip3 install --no-cache-dir --break-system-packages flake8-functions flake8-pep585

WORKDIR /ws/src

# Copy the shared interface package and sample nodes into this approach's layout
COPY approach1-hack/src/custom_interfaces ./custom_interfaces
COPY shared/custom_interfaces/msg/RobotStatus.msg ./custom_interfaces/msg/RobotStatus.msg

COPY approach1-hack/src/my_lint_test ./my_lint_test
COPY shared/sample_nodes/*.py ./my_lint_test/my_lint_test/

WORKDIR /ws
RUN /bin/bash -c "source /opt/ros/jazzy/setup.bash && colcon build --packages-select custom_interfaces my_lint_test"

CMD ["/bin/bash", "-c", "source /opt/ros/jazzy/setup.bash && source install/setup.bash && colcon test --packages-select my_lint_test --event-handlers console_direct+ ; colcon test-result --verbose"]
