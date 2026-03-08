# Phase 3 · Frida / Xposed / Zygisk 深度

## 范围
- 周次：Week 9-12
- 覆盖天数：Day 57 - Day 84
- 目录：`phases/phase03`

## 阶段目标
- 理解 主流注入框架的架构差异
- 掌握 Frida 的注入流程与 trace 原理
- 理解 Xposed/LSPosed 的 Zygote 注入与 Method Hook
- 掌握 Zygisk/Riru 的 Magisk 注入链
- 能够从对抗视角分析各框架的检测点与对策
- 比较 Frida、Xposed、Zygisk 三类注入框架的架构差异
- 把注入点、Hook 粒度、检测点和蓝队对策放到同一张表里
- 形成跨框架检测思维，而不是只盯单一工具

## 周结构
- Week 9 · Frida 深度解析 · Day 57-63
- Week 10 · Xposed / LSPosed 深度解析 · Day 64-70
- Week 11 · Zygisk / Riru 深度解析 · Day 71-77
- Week 12 · 对抗视角综合分析与输出 · Day 78-84

## 阶段实践重点
- 为「Frida 架构总览」至少安排一次观察或验证动作，避免只停留在阅读。
- 为「frida-server 注入流程（上）」至少安排一次观察或验证动作，避免只停留在阅读。
- 绘制 frida-server 注入流程图
- 编写一个简单的 stalker 跟踪示例（跟踪函数调用）
- 分析 Frida 如何实现 JavaScript 与 Native 的交互
- 编写一个简单的插桩脚本，监控指定函数的调用
- 编写一个简单的 Xposed 模块（Hook 系统方法）
- 绘制 Xposed 在 Zygote 启动过程中的注入时机图

## 阶段产出
- 对比表: 框 架 注 入 时 机 可 检 测 点 蓝 队 对 策
- 三大框架的架构分析笔记（Frida、Xposed/LSPosed、Zygisk/Riru）
- 综合检测脚本（可检测多种注入框架）
- 各框架检测点思维导图
- 所有周总结笔记归档
- 把今天的结论沉淀为图、表、代码说明或结构化笔记。
- 绘制 frida-server 注入流程图
- 输出 Frida 架构与注入流程笔记
- 绘制 Frida 检测点思维导图
- 输出 Week 9 总结笔记

## 阶段验收
- 能完整复述 Phase 3 的核心链路、攻击面和检测思路。
- 阶段关键图表、代码、脚本和长文笔记已经沉淀并可复用。
- 能把阶段内容转换成面试表达、设计说明或个人技术手册素材。
