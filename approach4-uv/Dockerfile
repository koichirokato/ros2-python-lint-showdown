# build context = repo root (see docker-compose.yml)

# ---- stage 1: contain everything that needs the ROS build environment here ----
FROM ros:jazzy-ros-base AS stubgen

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3-pip python3-colcon-common-extensions git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /ws/src
RUN git clone --depth 1 https://github.com/rospypi/rosidl_generator_mypy.git

COPY approach4-uv/stub_ws/src/custom_interfaces ./custom_interfaces
COPY shared/custom_interfaces/msg/RobotStatus.msg ./custom_interfaces/msg/RobotStatus.msg

WORKDIR /ws
RUN /bin/bash -c "source /opt/ros/jazzy/setup.bash && colcon build --packages-select rosidl_generator_mypy custom_interfaces"

# Where rosidl_generator_mypy actually installs the .pyi files depends on its
# implementation. Dump the list to the build log here (if the COPY --from
# path below is wrong, check this file).
RUN find /ws/install -iname "*.pyi" -exec ls -la {} \; | tee /ws/pyi_manifest.txt

# ---- stage 2: no ROS from here on, just plain Python + uv ----
FROM python:3.12-slim AS lintcheck

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

WORKDIR /app
COPY approach4-uv/pyproject.toml .
RUN uv sync

# Pull in the whole package generated in stage1 (including its .pyi files) as
# a stub package. Confirmed install path, same steps as approach3-poetry:
# /ws/install/custom_interfaces/lib/python3.12/site-packages/custom_interfaces
COPY --from=stubgen /ws/install/custom_interfaces/lib/python3.12/site-packages/custom_interfaces \
    ./stubs/custom_interfaces

COPY shared/sample_nodes ./sample_nodes

CMD ["sh", "-c", "\
    uv run ruff check sample_nodes; ruff_rc=$?; \
    echo; \
    uv run ty check sample_nodes; ty_rc=$?; \
    echo; echo \"--- ruff exit:$ruff_rc / ty exit:$ty_rc ---\"; \
    test $ruff_rc -eq 0 -a $ty_rc -eq 0 \
"]
