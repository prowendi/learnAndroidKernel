# Week 6 · Hook 技术原理（上）

## 范围
- 阶段：Phase 2 · Native 基础 & Hook 原理
- 覆盖天数：Day 36 - Day 42
- 目录：`weeks/week06`

## 本周主线
- 理解 Hook 的几种方式： Inline Hook / PLT/GOT Hook / Symbol Hook / Trampoline Hook
- 理解寄存器用途（x0-x30, sp, lr, pc）
- 理解 Inline Hook 的实现步骤： 备份原指令 / 写入跳转指令（如：ldr + br） / 执行跳转后恢复现场
- 编写一个简单的 C 函数（目标函数）
- 围绕「手写 inline hook（2）」做最小可复现实验，留下脚本、日志或截图证据。
- 理解 PLT（过程链接表）与 GOT（全局偏移表）的作用

## 每日安排
- Day 36 · Hook 技术分类 · 概念学习
- Day 37 · ARM64 汇编基础 · 表达与输出
- Day 38 · Inline Hook 原理 · 源码分析
- Day 39 · 手写 inline hook（1） · 实验实现
- Day 40 · 手写 inline hook（2） · 实验实现
- Day 41 · PLT/GOT Hook 原理 · 图谱整理
- Day 42 · Week 6 总结 · 复盘输出

## 动手与验证
- 为「Hook 技术分类」至少安排一次观察或验证动作，避免只停留在阅读。
- 编写简单的 ARM64 汇编程序（可在线模拟器运行）
- 理解 Inline Hook 的实现步骤： 备份原指令 / 写入跳转指令（如：ldr + br） / 执行跳转后恢复现场
- 阅读一篇开源的 inline hook 实现（如：Substrate、Dobby）
- 编写一个简单的 C 函数（目标函数）
- 编写 hook 函数，打印调用日志

## 输出目标
- 把今天的结论沉淀为图、表、代码说明或结构化笔记。
- 输出 inline hook 实现代码与注释
- 绘制 inline hook 与 PLT/GOT hook 对比图
- 输出 Week 6 总结笔记

## 验收重点
- 能串讲 Day 36-Day 42 的知识主线，并指出关键边界。
- 本周至少形成一项结构化输出：流程图、对比表、脚本、代码或系统笔记。
- 能把本周内容接回 Phase 2 的阶段目标，而不是孤立记忆知识点。
