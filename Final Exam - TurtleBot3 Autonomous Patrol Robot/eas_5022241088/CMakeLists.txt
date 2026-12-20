cmake_minimum_required(VERSION 3.0.2)
project(eas_5022241088)

find_package(catkin REQUIRED COMPONENTS
  actionlib
  actionlib_msgs
  geometry_msgs
  message_generation
  move_base_msgs
  nav_msgs
  rospy
  sensor_msgs
  std_msgs
  tf
)

add_message_files(
  FILES
  ObstacleStatus.msg
)

add_service_files(
  FILES
  SetPatrolMode.srv
)

generate_messages(
  DEPENDENCIES
  std_msgs
  geometry_msgs
  actionlib_msgs
  move_base_msgs
)

catkin_package(
  CATKIN_DEPENDS actionlib actionlib_msgs geometry_msgs message_runtime move_base_msgs nav_msgs rospy sensor_msgs std_msgs tf
)

catkin_install_python(PROGRAMS
  scripts/mission_manager.py
  scripts/safety_monitor.py
  scripts/mission_recorder.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
