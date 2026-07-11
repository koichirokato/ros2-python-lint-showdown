# build context = repo root (see docker-compose.yml)
FROM ros:jazzy-ros-base

# Deliberately add no flake8 plugins, no pip, no mypy config (the "do nothing"
# baseline). Whatever gets installed is entirely up to package.xml's
# test_depend, resolved via rosdep install.
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3-colcon-common-extensions \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /ws/src

# Copy the shared interface package and sample nodes into this approach's layout
COPY approach0-default/src/custom_interfaces ./custom_interfaces
COPY shared/custom_interfaces/msg/RobotStatus.msg ./custom_interfaces/msg/RobotStatus.msg

COPY approach0-default/src/my_lint_test ./my_lint_test
COPY shared/sample_nodes/*.py ./my_lint_test/my_lint_test/

WORKDIR /ws
RUN rosdep update && rosdep install --from-paths src --ignore-src -r -y
RUN /bin/bash -c "source /opt/ros/jazzy/setup.bash && colcon build --packages-select custom_interfaces my_lint_test"

CMD ["/bin/bash", "-c", "source /opt/ros/jazzy/setup.bash && source install/setup.bash && colcon test --packages-select my_lint_test --event-handlers console_direct+ ; colcon test-result --verbose"]
