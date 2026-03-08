# Phase 2 · Native 基础 & Hook 原理

## 范围
- 周次：Week 5-8
- 覆盖天数：Day 29 - Day 56
- 目录：`phases/phase02`

## 阶段目标
- 从"会用 Frida"升级为"理解 Hook 本质"
- 掌握 ELF 文件结构与 so 加载流程
- 理解并手写 inline hook（ARM64）
- 熟悉 ptrace、maps、auxv 等调试与内存信息
- 对比 Frida inline hook 实现，理解其原理与检测点
- 把 Hook 从工具使用升级为 Native 机制理解
- 亲手完成 ELF、linker、inline hook 的最小闭环
- 开始从检测与对抗视角审视 Hook 痕迹

## 周结构
- Week 5 · ELF 文件结构与 so 加载 · Day 29-35
- Week 6 · Hook 技术原理（上） · Day 36-42
- Week 7 · Hook 技术原理（下）与调试接口 · Day 43-49
- Week 8 · 整合输出与面试准备 · Day 50-56

## 阶段实践重点
- 使用 readelf -h 查看一个 so 文件的头部信息
- 使用 readelf -l 和 readelf -S 分析 so 文件
- 使用 readelf -r 查看重定位信息
- 记录动态符号表（.dynsym）与字符串表（.dynstr）的作用
- 为「so 加载流程（linker）」至少安排一次观察或验证动作，避免只停留在阅读。
- 编写一个简单的 C 程序，使用 mmap 加载 so
- 为「Hook 技术分类」至少安排一次观察或验证动作，避免只停留在阅读。
- 编写简单的 ARM64 汇编程序（可在线模拟器运行）

## 阶段产出
- 一篇完整笔记： "Android 上所有 Hook 技术的分类与优劣"✨
- 手写的 inline hook 代码（ARM64）
- ELF 解析与 maps 解析代码示例
- hook 技术对比表
- 所有周总结笔记归档
- 把今天的结论沉淀为图、表、代码说明或结构化笔记。
- 记录动态符号表（.dynsym）与字符串表（.dynstr）的作用
- 绘制 so 加载流程图
- 输出 Week 5 总结笔记
- 输出 inline hook 实现代码与注释

## 阶段验收
- 能完整复述 Phase 2 的核心链路、攻击面和检测思路。
- 阶段关键图表、代码、脚本和长文笔记已经沉淀并可复用。
- 能把阶段内容转换成面试表达、设计说明或个人技术手册素材。
