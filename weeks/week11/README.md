# Week 11 · Zygisk / Riru 深度解析

## 范围
- 阶段：Phase 3 · Frida / Xposed / Zygisk 深度
- 覆盖天数：Day 71 - Day 77
- 目录：`weeks/week11`

## 本周主线
- 理解 Magisk 的基本原理（systemless root）
- 阅读 Zygisk 源码，理解其注入流程
- 理解 Zygisk 为什么更隐蔽（注入时机、方式）
- 理解 Riru 的工作原理（替换 libmemtrack）
- 编写一个简单的 Zygisk 模块
- 收集常见的 Zygisk/Riru 检测手段： 进程内存映射检测（zygisk、riru） / 系统属性检测（ro.dalvik.vm.native.bridge） / 模块文件检测

## 每日安排
- Day 71 · Magisk 与 Zygisk 关系 · 实验实现
- Day 72 · Zygisk 注入链分析（上） · 源码分析
- Day 73 · Zygisk 注入链分析（下） · 图谱整理
- Day 74 · Riru 架构与演进 · 图谱整理
- Day 75 · Zygisk 模块开发 · 实验实现
- Day 76 · Zygisk/Riru 检测点分析 · 实验实现
- Day 77 · Week 11 总结 · 复盘输出

## 动手与验证
- 为「Magisk 与 Zygisk 关系」至少安排一次观察或验证动作，避免只停留在阅读。
- 为「Zygisk 注入链分析（上）」至少安排一次观察或验证动作，避免只停留在阅读。
- 绘制 Zygisk 注入链与模块加载流程图
- 为「Riru 架构与演进」至少安排一次观察或验证动作，避免只停留在阅读。
- 编写一个简单的 Zygisk 模块
- 实现一个简单的功能（如：拦截某个系统调用）

## 输出目标
- 把今天的结论沉淀为图、表、代码说明或结构化笔记。
- 绘制 Zygisk 注入链与模块加载流程图
- 输出 Zygisk/Riru 架构与注入原理笔记
- 绘制 Zygisk 检测点思维导图
- 输出 Week 11 总结笔记

## 验收重点
- 能串讲 Day 71-Day 77 的知识主线，并指出关键边界。
- 本周至少形成一项结构化输出：流程图、对比表、脚本、代码或系统笔记。
- 能把本周内容接回 Phase 3 的阶段目标，而不是孤立记忆知识点。
