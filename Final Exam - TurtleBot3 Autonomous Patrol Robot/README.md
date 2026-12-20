# EAS SRO - ROBOT PATROLI OTONOM TURTLEBOT3
## Cara Menjalankan:
*Environment* pengujian: **Ubuntu 20.04 LTS (WSL2)**, **ROS 1 Noetic**, **TurtleBot3 Burger**, *world* **Gazebo `turtlebot3_house`**.
### 1. Persiapan *Workspace* dan *Environment*
```bash
source /opt/ros/noetic/setup.bash
source ~/catkin_ws/devel/setup.bash   # disesuaikan dengan lokasi workspace
export TURTLEBOT3_MODEL=burger
```
### 2. Verifikasi Pohon TF dan Grafik *Node*
```bash
rosrun tf view_frames                  # menghasilkan frames.pdf
rqt_graph
```
### 3. Pemetaan SLAM (`gmapping`)
  * Terminal 1: Simulasi Gazebo
    ```bash
    export TURTLEBOT3_MODEL=burger
    roslaunch turtlebot3_gazebo turtlebot3_house.launch
    ```
  * Terminal 2: SLAM `gmapping`
    ```bash
    export TURTLEBOT3_MODEL=burger
    roslaunch turtlebot3_slam turtlebot3_slam.launch slam_methods:=gmapping
    ```
  * Terminal 3: Perekaman `rosbag`
    ```bash
    export TURTLEBOT3_MODEL=burger
    rosbag record -O docs_stage3/mapping.bag /scan /odom /tf /tf_static
    ```
  * Terminal 4: Teleop Manual
    ```bash
    export TURTLEBOT3_MODEL=burger
    rosrun turtlebot3_teleop turtlebot3_teleop_key
    ```
  * Simpan peta hasil *mapping*
    ```bash
    rosrun map_server map_saver -f maps/map
    ```
### 4. Menjalankan Misi Navigasi Otonom
  * Terminal 1: Simulasi Gazebo
    ```bash
    export TURTLEBOT3_MODEL=burger
    roslaunch turtlebot3_gazebo turtlebot3_house.launch
    ```
  * Terminal 2: Perekaman rosbag misi (`mission.bag`)
    ```bash
    mkdir -p docs_stage4
    rosbag record -O docs_stage4/mission.bag /odom /amcl_pose /scan /cmd_vel /tf /tf_static
    ```
  * Terminal 3: *Launch* navigasi dan misi
    ```bash
    export TURTLEBOT3_MODEL=burger
    roslaunch eas_5022241088 patrol_mission.launch
    ```
  * Terminal 4: Kontrol mode misi via *service*
    ```bash
    rosservice call /set_patrol_mode "mode: 'PATROL'"
    ```
## Link Google Drive:
[mapping.bag dan mission.bag](https://drive.google.com/drive/folders/12F_ZxI5uszL2bly7uBThZiKG6B445i56?usp=drive_link)
