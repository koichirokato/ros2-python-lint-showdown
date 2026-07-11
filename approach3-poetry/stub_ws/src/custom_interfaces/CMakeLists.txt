cmake_minimum_required(VERSION 3.8)
project(custom_interfaces)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
# Extension that generates type stubs (.pyi). Without it, only the plain
# Python message classes are generated.
find_package(rosidl_generator_mypy REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/RobotStatus.msg"
)

ament_package()
