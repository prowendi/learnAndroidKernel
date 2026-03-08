# Week 10 · Xposed / LSPosed 深度解析

## 范围
- 阶段：Phase 3 · Frida / Xposed / Zygisk 深度
- 覆盖天数：Day 64 - Day 70
- 目录：`weeks/week10`

## 本周主线
- 理解 Xposed 的工作原理： Zygote 注入 / Method Hook 机制
- 阅读 Xposed 源码，定位 Zygote 注入相关代码
- 理解 Java 方法的结构与调用机制
- 理解 ArtMethod 结构
- 理解 LSPosed 与 Xposed 的关系与差异
- 收集常见的 Xposed 检测手段： 类加载器检测（XposedBridge） / 方法栈检测（调用栈分析） / 文件系统检测（xposed.prop）

## 每日安排
- Day 64 · Xposed 框架总览 · 表达与输出
- Day 65 · Xposed 的 Zygote 注入点 · 图谱整理
- Day 66 · Method Hook 原理（上） · 源码分析
- Day 67 · Method Hook 原理（下） · 源码分析
- Day 68 · LSPosed 架构演进 · 图谱整理
- Day 69 · Xposed/LSPosed 检测点分析 · 实验实现
- Day 70 · Week 10 总结 · 复盘输出

## 动手与验证
- 编写一个简单的 Xposed 模块（Hook 系统方法）
- 绘制 Xposed 在 Zygote 启动过程中的注入时机图
- 分析 Xposed 的 Method Hook 实现
- 分析 Xposed 如何修改 ArtMethod 以实现 Hook
- 为「LSPosed 架构演进」至少安排一次观察或验证动作，避免只停留在阅读。
- 编写一个简单的 Xposed 检测脚本

## 输出目标
- 把今天的结论沉淀为图、表、代码说明或结构化笔记。
- 绘制 Xposed 在 Zygote 启动过程中的注入时机图
- 输出 Xposed/LSPosed 架构与 Hook 原理笔记
- 绘制 Xposed 检测点思维导图
- 输出 Week 10 总结笔记

## 验收重点
- 能串讲 Day 64-Day 70 的知识主线，并指出关键边界。
- 本周至少形成一项结构化输出：流程图、对比表、脚本、代码或系统笔记。
- 能把本周内容接回 Phase 3 的阶段目标，而不是孤立记忆知识点。
