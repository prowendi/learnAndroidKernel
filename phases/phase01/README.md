# Phase 1 · Android 系统启动 & ART 基础

## 范围
- 周次：Week 1-4
- 覆盖天数：Day 1 - Day 28
- 目录：`phases/phase01`

## 阶段目标
- 建立 Android 是操作系统而不是 App 的整体认知
- 理解 Android 启动链路及各阶段的可信边界
- 掌握 Android 进程模型（Zygote / UID / SELinux）
- 理解 ART 的 dex 加载、编译与 JNI 调用路径
- 建立 Android 启动链与可信边界的全景图
- 把 init、Zygote、SystemServer、ART 放到同一条启动主线上理解
- 形成第一版系统完整性分析框架
- 阅读 Android 启动流程官方概览文档

## 周结构
- Week 1 · Android 启动流程（Boot Chain） · Day 1-7
- Week 2 · Android 进程模型 & 安全 · Day 8-14
- Week 3 · ART Runtime 基础 · Day 15-21
- Week 4 · 整合 & 输出 · Day 22-28

## 阶段实践重点
- 记录每个阶段：运行环境 / 是否可篡改
- 为「init 进程」至少安排一次观察或验证动作，避免只停留在阅读。
- 为「Zygote」至少安排一次观察或验证动作，避免只停留在阅读。
- 为「AVB / dm-verity」至少安排一次观察或验证动作，避免只停留在阅读。
- 使用 emulator 或真机查看启动参数
- 绘制启动链路： BootROM / Bootloader / Kernel / init / Zygote / SystemServer / 标记可信 / 不可信边界
- 为「Zygote fork 机制」至少安排一次观察或验证动作，避免只停留在阅读。
- 为「UID / GID」至少安排一次观察或验证动作，避免只停留在阅读。

## 阶段产出
- Android 启动链路图（含可信边界）
- 一篇完整笔记： 系统完整性在哪些阶段最容易被破坏？✨
- 记录每个阶段：运行环境 / 是否可篡改
- 把今天的结论沉淀为图、表、代码说明或结构化笔记。
- 绘制启动链路： BootROM / Bootloader / Kernel / init / Zygote / SystemServer / 标记可信 / 不可信边界
- 回答问题： 系统完整性在哪些阶段最容易被破坏？✨
- 输出 Week 1 总结笔记
- 记录核心服务启动顺序
- 更新启动链路图（加入安全信息）
- 输出 Week 2 总结笔记

## 阶段验收
- 能完整复述 Phase 1 的核心链路、攻击面和检测思路。
- 阶段关键图表、代码、脚本和长文笔记已经沉淀并可复用。
- 能把阶段内容转换成面试表达、设计说明或个人技术手册素材。
