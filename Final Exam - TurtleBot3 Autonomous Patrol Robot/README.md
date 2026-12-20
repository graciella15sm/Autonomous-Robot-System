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
[*File* pohon TF (PDF)](./frames.pdf)
[*Screenshot rqt_graph* (PNG)](./rqt_graph.png)
### 3. Pemetaan SLAM (`gmapping`)
  * Terminal 1: Simulasi Gazebo
    ```bash
    export TURTLEBOT3_MODEL=burger
    roslaunch turtlebot3_gazebo turtlebot3_house.launch
    ```
    <img width="959" height="562" alt="3e (terminal1) - ulang tahap 3 - running world gazebo_1" src="https://github.com/user-attachments/assets/f2e0167b-0935-4733-971b-21b29c137305" />
    <img width="959" height="563" alt="3e (terminal1) - ulang tahap 3 - running world gazebo_3" src="https://github.com/user-attachments/assets/1934d6ec-2afb-4d18-bc17-b6908d60d339" />
    
  * Terminal 2: SLAM `gmapping`
    ```bash
    export TURTLEBOT3_MODEL=burger
    roslaunch turtlebot3_slam turtlebot3_slam.launch slam_methods:=gmapping
    ```
    <img width="959" height="561" alt="3e (terminal2) - ulang tahap 3 - running gmapping_1" src="https://github.com/user-attachments/assets/a65266f5-3ae4-476b-896b-c3ca18f85acb" />
    <img width="959" height="559" alt="3e (terminal2) - ulang tahap 3 - running gmapping_2" src="https://github.com/user-attachments/assets/96ffcfc2-ceaa-446a-8aaf-2056df27307c" />
    <img width="959" height="560" alt="3e (terminal2) - ulang tahap 3 - running gmapping_3" src="https://github.com/user-attachments/assets/acb60e44-f6ae-4a56-ac06-ca83f1c59fc1" />

  * Terminal 3: Perekaman `rosbag`
    ```bash
    export TURTLEBOT3_MODEL=burger
    rosbag record -O docs_stage3/mapping.bag /scan /odom /tf /tf_static
    ```
    <img width="959" height="561" alt="update tampilan terakhir tab 3" src="https://github.com/user-attachments/assets/008a7da0-6920-49d7-84f3-ab4a944e6911" />

  * Terminal 4: Teleop Manual
    ```bash
    export TURTLEBOT3_MODEL=burger
    rosrun turtlebot3_teleop turtlebot3_teleop_key
    ```
    <img width="959" height="562" alt="3e (terminal4) - ulang tahap 3 - drive turtlebot with teleop_1" src="https://github.com/user-attachments/assets/ce2b31d6-3151-4ae2-9706-216790be62f8" />
    <img width="959" height="225" alt="3e (terminal4) - ulang tahap 3 - drive turtlebot with teleop_2" src="https://github.com/user-attachments/assets/20c7cf6c-0553-4eac-b139-2ae030168266" />
    <img width="959" height="565" alt="3e (terminal4) - ulang tahap 3 - drive turtlebot with teleop_3" src="https://github.com/user-attachments/assets/1fa11cc1-e235-4d1c-a1fd-56504b7d103a" />
    <img width="1919" height="1120" alt="update tampilan terakhir tab 4" src="https://github.com/user-attachments/assets/9ee87fc8-da14-4f90-b8a1-6179da463ccc" />

  * Simpan peta hasil *mapping*
    ```bash
    rosrun map_server map_saver -f maps/map
    ```
    <img width="959" height="563" alt="3e (terminal4) - ulang tahap 3 - drive turtlebot with teleop_6" src="https://github.com/user-attachments/assets/47898748-43c7-4f53-8e5b-808b2639d289" />

### 4. Menjalankan Misi Navigasi Otonom
Pastikan parameter waypoint pada `config/patrol_points.yaml` (`waypoints`) telah selaras dengan pembacaan parameter di `scripts/mission_manager.py` (`~waypoints`). Lalu atur *initial pose* di RViz sebelum mengirim perintah mode.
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
