# build context = repo root (see docker-compose.yml)

# ---- stage 1: contain everything that needs the ROS build environment here ----
FROM ros:jazzy-ros-base AS stubgen

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3-pip python3-colcon-common-extensions git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /ws/src
RUN git clone --depth 1 https://github.com/rospypi/rosidl_generator_mypy.git

COPY approach3-poetry/stub_ws/src/custom_interfaces ./custom_interfaces
COPY shared/custom_interfaces/msg/RobotStatus.msg ./custom_interfaces/msg/RobotStatus.msg

WORKDIR /ws
RUN /bin/bash -c "source /opt/ros/jazzy/setup.bash && colcon build --packages-select rosidl_generator_mypy custom_interfaces"

# Where rosidl_generator_mypy actually installs the .pyi files depends on its
# implementation. Dump the list to the build log here (if the COPY --from
# path below is wrong, check this file).
RUN find /ws/install -iname "*.pyi" -exec ls -la {} \; | tee /ws/pyi_manifest.txt

# ---- stage 2: no ROS from here on, just plain Python + poetry ----
FROM python:3.12-slim AS lintcheck

RUN pip install --no-cache-dir poetry

WORKDIR /app
COPY approach3-poetry/pyproject.toml .
COPY approach3-poetry/mypy.ini .
COPY approach3-poetry/.flake8 .
RUN poetry install --no-root

# Pull in the whole package generated in stage1 (including its .pyi files) as
# a stub package. Confirmed install path via /ws/pyi_manifest.txt above:
# /ws/install/custom_interfaces/lib/python3.12/site-packages/custom_interfaces
# (plain site-packages, not "local" or dist-packages)
COPY --from=stubgen /ws/install/custom_interfaces/lib/python3.12/site-packages/custom_interfaces \
    ./stubs/custom_interfaces

COPY shared/sample_nodes ./sample_nodes

CMD ["sh", "-c", "\
    poetry run flake8 --config=.flake8 sample_nodes; flake8_rc=$?; \
    echo; \
    poetry run mypy --config-file=mypy.ini sample_nodes; mypy_rc=$?; \
    echo; echo \"--- flake8 exit:$flake8_rc / mypy exit:$mypy_rc ---\"; \
    test $flake8_rc -eq 0 -a $mypy_rc -eq 0 \
"]
