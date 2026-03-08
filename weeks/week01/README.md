# Week 1 · Android 启动流程（Boot Chain）

## 范围
- 阶段：Phase 1 · Android 系统启动 & ART 基础
- 覆盖天数：Day 1 - Day 7
- 目录：`weeks/week01`

## 本周主线
- 阅读 Android 启动流程官方概览文档
- 定位 system/core/init/main.cpp
- 定位 Zygote 启动入口
- 阅读 AVB（Android Verified Boot）文档
- 围绕「启动参数与实验」做最小可复现实验，留下脚本、日志或截图证据。
- 绘制启动链路： BootROM / Bootloader / Kernel / init / Zygote / SystemServer / 标记可信 / 不可信边界

## 每日安排
- Day 1 · 整体启动认知 · 概念学习
- Day 2 · init 进程 · 源码分析
- Day 3 · Zygote · 源码分析
- Day 4 · AVB / dm-verity · 源码分析
- Day 5 · 启动参数与实验 · 实验实现
- Day 6 · 启动链路图（第一次） · 图谱整理
- Day 7 · 周总结 · 复盘输出

## 动手与验证
- 记录每个阶段：运行环境 / 是否可篡改
- 为「init 进程」至少安排一次观察或验证动作，避免只停留在阅读。
- 为「Zygote」至少安排一次观察或验证动作，避免只停留在阅读。
- 为「AVB / dm-verity」至少安排一次观察或验证动作，避免只停留在阅读。
- 使用 emulator 或真机查看启动参数
- 绘制启动链路： BootROM / Bootloader / Kernel / init / Zygote / SystemServer / 标记可信 / 不可信边界

## 输出目标
- 记录每个阶段：运行环境 / 是否可篡改
- 把今天的结论沉淀为图、表、代码说明或结构化笔记。
- 绘制启动链路： BootROM / Bootloader / Kernel / init / Zygote / SystemServer / 标记可信 / 不可信边界
- 回答问题： 系统完整性在哪些阶段最容易被破坏？✨
- 输出 Week 1 总结笔记

## 验收重点
- 能串讲 Day 1-Day 7 的知识主线，并指出关键边界。
- 本周至少形成一项结构化输出：流程图、对比表、脚本、代码或系统笔记。
- 能把本周内容接回 Phase 1 的阶段目标，而不是孤立记忆知识点。
