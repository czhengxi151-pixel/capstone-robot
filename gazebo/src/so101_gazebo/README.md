# SO-101 Gazebo 入门仿真包

目标平台

- Ubuntu 24.04
- ROS 2 Jazzy
- Gazebo Harmonic（gz-sim 8）

本包包含已校准的 SO-101 几何模型、六个采用位置控制的关节、一个腕部 RGB 相机、一个固定 RGB 相机，以及一个用于方块抓放的最小仿真场景。

## 1. 安装依赖

```bash
sudo apt update
sudo apt install -y \
  ros-jazzy-ros-gz \
  ros-jazzy-gz-ros2-control \
  ros-jazzy-ros2-control \
  ros-jazzy-ros2-controllers \
  ros-jazzy-xacro \
  ros-jazzy-robot-state-publisher \
  ros-jazzy-rqt-image-view
```

## 2. 创建并构建工作空间

解压下载的压缩包，将 `so101_gazebo` 目录复制到工作空间的 `src` 目录中，然后安装依赖并构建。

```bash
mkdir -p ~/so101_gazebo_ws/src
cp -r ~/Downloads/so101_gazebo ~/so101_gazebo_ws/src/

source /opt/ros/jazzy/setup.bash
cd ~/so101_gazebo_ws
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

如果希望此后打开 Bash 终端时自动加载该工作空间，可以将加载命令加入 `~/.bashrc`。

```bash
grep -qxF 'source ~/so101_gazebo_ws/install/setup.bash' ~/.bashrc || \
  echo 'source ~/so101_gazebo_ws/install/setup.bash' >> ~/.bashrc
```

## 3. 启动仿真

```bash
source /opt/ros/jazzy/setup.bash
source ~/so101_gazebo_ws/install/setup.bash
ros2 launch so101_gazebo sim.launch.py
```

Gazebo 启动后会立即运行仿真。在启动它的终端中按 `Ctrl+C` 可以停止仿真。

## 4. 检查控制器

打开另一个终端，加载环境后查看控制器和关节状态。

```bash
source /opt/ros/jazzy/setup.bash
source ~/so101_gazebo_ws/install/setup.bash
ros2 control list_controllers
ros2 topic echo /joint_states --once
```

以下两个控制器应处于激活状态。

```text
joint_state_broadcaster
joint_trajectory_controller
```

## 5. 发送一条测试轨迹

确保可以随时使用 Gazebo 的急停或暂停按钮。下面的命令使用幅度较小的关节目标角度，动作持续三秒。

```bash
ros2 topic pub --once /joint_trajectory_controller/joint_trajectory \
  trajectory_msgs/msg/JointTrajectory \
  "{joint_names: [shoulder_pan, shoulder_lift, elbow_flex, wrist_flex, wrist_roll, gripper], \
  points: [{positions: [0.15, 0.15, -0.20, 0.10, 0.10, 0.30], time_from_start: {sec: 3}}]}"
```

## 6. 检查相机话题

```bash
ros2 topic list | grep '/sim/'
ros2 topic hz /sim/fixed/image
ros2 topic hz /sim/handeye/image
```

运行以下命令打开图像查看器。

```bash
ros2 run rqt_image_view rqt_image_view
```

在查看器里选择 `/sim/fixed/image` 或 `/sim/handeye/image`。

## 7. 调整模型参数

### 固定相机位姿

在 `worlds/cube_pick_place.sdf` 中编辑固定相机的模型位姿。

```xml
<model name="fixed_camera">
  <pose>0.72 -0.72 0.72 0 0.55 2.35</pose>
```

### 手眼相机位姿

在 `urdf/so101_sim.urdf.xacro` 中编辑手眼相机固定关节的原点。

```xml
<joint name="handeye_camera_joint" type="fixed">
  <origin xyz="-0.01 0.03 -0.045" rpy="0 1.5708 0"/>
```

修改后重新构建并加载工作空间。

```bash
cd ~/so101_gazebo_ws
colcon build --symlink-install
source install/setup.bash
```

## 8. 初版的主要限制

1. 当前相机位姿是初始估计值，需根据实际安装位置和朝向调整。
2. 当前碰撞几何也使用了随包提供的高精度 STL。初步验证可以使用这些网格，大规模 PPO 训练的计算开销会偏高。模型验证后，可以用长方体、圆柱体或简化网格替换机械臂的碰撞网格。
3. 蓝色托盘只用于标示基线场景中的目标区域，场景中尚未建模完整篮子。
4. 本包暂未包含 LeRobot 仿真适配器和数据录制器。先在 Gazebo 里验证关节控制、相机图像、夹爪接触及回合重置。
5. 要实现稳定提起方块，还需调整夹爪的接触与摩擦参数。

## 9. 建议的验证顺序

1. 确认机械臂正常生成，出现后能保持稳定。
2. 确认两个控制器都处于激活状态。
3. 发送测试轨迹，确认六个关节都沿预期方向运动。
4. 确认两个相机话题都以约 30 Hz 发布图像。
5. 对照实际安装位置和朝向调整相机位姿。
6. 调整夹爪的碰撞几何和摩擦参数，验证能否提起方块。
7. 添加回合重置、场景随机化和 LeRobot 数据录制功能。

## 10. GitHub 抓取场景

完成工作空间构建并加载环境后，执行以下命令启动适配后的 GitHub 场景。

```bash
ros2 launch so101_gazebo grasp_world.launch.py
```

无界面运行时可以传入 `gui:=false`。原有的 `sim.launch.py` 仍用于启动带托盘的本机基线场景。

- `worlds/grasp_world.sdf` 保留 GitHub 场景的桌面、方块和固定相机，由场景直接加载 `grasp_robot.sdf`。
- `urdf/grasp_robot.urdf.xacro` 提供 ROS 2 的关节描述和 TF。机器人基座位置从场景中读取。为避免本机碰撞网格穿入桌面，基座抬高 3 毫米，启动时的腕部俯仰关节 `wrist_flex` 设为 0.85 rad。
- `config/grasp_controllers.yaml` 启用 `joint_state_broadcaster` 和 `forward_position_controller`。六关节位置指令通过 `/forward_position_controller/commands` 接收。
- `config/grasp_bridge.yaml` 将时钟、RGB 图像、相机内参、分割图和接触数据桥接到 ROS 2。两路 RGB 图像分别是 `/top_camera/image_raw` 和 `/gripper_camera/image_raw`。接触数据使用 `/so101/table_contacts` 和 `/so101/cube_contacts`。
- 场景使用本机已有的 13 个同名 SO-101 STL，它们与本机上游模型副本一致。GitHub 快照中缺失的腕部相机支架网格暂时省略。腕部相机保留原场景的安装位姿和机身几何，质量采用本机 Jazzy 模型的近似值。
