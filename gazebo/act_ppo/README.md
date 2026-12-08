# SO-101 ACT-PPO

训练代码来自 [so101-manipulation 的整合提交](https://github.com/Jason-Zhang-Pro/so101-manipulation/tree/055c2524686e27d84156d5d59b2579cdcfbc1374)。导入时保留原文件内容和相对路径。Python 训练目录和 Gazebo 的 ROS 工作空间位于同一项目下。

| 路径 | 内容 |
| --- | --- |
| `src/so101_capstone/` | ACT-PPO、Residual PPO、环境接口、奖励和评估 |
| `config/` | S0–S5 阶段配置、奖励、随机化和图像增强 |
| `configs/runtime_profiles.json` | 上游两套运行配置的接口清单 |
| `scripts/` | 上游训练、评估和仿真检查入口 |
| `tests/`、`codex_workspace/` | 上游回归测试和诊断工具 |
| `docs/` | PPO 训练记录、阶段定义和评估说明 |
| `output_simulation/` | 本机 PPO 运行日志与 checkpoint 的位置 |

[Fortress 仿真移植参考](https://github.com/Jason-Zhang-Pro/so101-manipulation/tree/055c2524686e27d84156d5d59b2579cdcfbc1374/ros2_ws)包含原分支 ROS 包、碰撞网格和旧 ACT 有界动作实现。本机 ROS 2 Jazzy 仿真源码在 [gazebo/src](../src/so101_gazebo)。

## 在本机接入

运行入口仍是上游版本。接入时需要把 Humble/旧 ROS 工作空间路径接到本机 `gazebo/install/setup.bash`，并将 Gazebo 启动、确定性步进和双指接触接口对齐。Python 训练沿用同级 LeRobot 工作空间的 `.envs/so101`。当前直接 PPO 入口引用旧版 `lerobot.constants` 和分支自带的 ACT 有界动作实现，这些接口需要适配 LeRobot 0.7.0。已有 ACT 模型可通过明确的 checkpoint 路径传入。

基础检查只涉及动作、仿真步长、接触状态和阶段奖励。从本目录运行：

```bash
/usr/bin/python3 -B -m pytest -q -p no:cacheprovider \
  tests/unit/test_policy_action.py tests/unit/test_simulation_step.py \
  tests/unit/test_contact_state.py tests/unit/test_training_stages.py \
  tests/unit/test_later_stage_training.py
```

上游训练入口及历史默认参数见 [S0–S5 训练说明](docs/act_ppo_s0_s5_training.md)。本地接入的首个运行验证是单世界 S0 和一次 PPO 更新。
