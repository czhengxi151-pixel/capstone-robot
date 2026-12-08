# SO-101 Gazebo 工作空间

目标环境为 ROS 2 Jazzy 和 Gazebo Harmonic。当前 `src/so101_gazebo` 来自本机已有的 Jazzy 仿真包，提供桌面、方块、托盘和双相机基线。

## 构建与检查

在本工作空间根目录运行：

```bash
source /opt/ros/jazzy/setup.bash
colcon build --base-paths src --symlink-install
source install/setup.bash
ros2 launch so101_gazebo sim.launch.py --show-args
```

启动基线仿真时，从最后一行移除 `--show-args`。

## GitHub 场景

[迁移资料](https://github.com/Jason-Zhang-Pro/so101-manipulation/tree/5810b4510ea1f26864a5e47fc1142f988029ec33/simulation) 保留上游场景原件。适配后的场景位于 `src/so101_gazebo`，使用独立启动入口。

```bash
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 launch so101_gazebo grasp_world.launch.py
```

使用 `gui:=false` 可以不打开 Gazebo 窗口并继续生成相机图像。GitHub 场景的话题、控制器和模型差异见[仿真包说明](src/so101_gazebo/README.md#10-github-抓取场景)。
