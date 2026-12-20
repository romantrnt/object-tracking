*70  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# How old is too old to use?

[[Packet clocks]] uses full history. A finite replay window changes which packets can reach the present pose at all. A longer window may retain useful correction, allow a biased burst to displace the pose or increase service time enough to miss a display tick.

**Design before the test.** [Protocol](../lab/experiments/retention/design.md) · [initial diff](../lab/history/development/70a-design.patch) · [code and protocol checksums](../lab/history/development/70a-design.log). Keep the [[Square root ESKF]] update, sensor noise and individual source clocks. Use seed 6319, 32 paired draws, 10 ms ticks. Limit the accepted age to 20, 50, 80, 120, 200 or 280 ms. All allow the original optical packets. Compare the same twenty radio bursts with both optical paths working or both lost. Use the next thirty milliseconds to score [[Display prediction]].

**Alternative.** A filter can also run at a delayed fusion horizon and propagate a separate output to the present, as described in the [PX4 EKF2 documentation](https://docs.px4.io/main/en/advanced_config/tuning_the_ecl_ekf). This experiment restores the posterior immediately before a delayed sample and replays the retained input, closer to the documented [robot_localization lagged-data option](https://github.com/cra-ros-pkg/robot_localization/blob/ros2/doc/state_estimation_nodes.rst). No claim is made about the accuracy of either implementation in this room.

First check the inclusive boundary, over-age events, invalid epochs, duplicate packets, replay order and the bounded number of retained states. Then compare every emitted state and covariance with a full-history replay restricted to the same accepted packets. Timing and optional gating come after this numerical control. The main reproduction proceeds independently in [[69 A clean directory]].
