# Week 9 · Frida 深度解析

## 范围
- 阶段：Phase 3 · Frida / Xposed / Zygisk 深度
- 覆盖天数：Day 57 - Day 63
- 目录：`weeks/week09`

## 本周主线
- 理解 Frida 的三大组件： frida-server（目标机） / frida-core（核心库） / frida-python（客户端）
- 阅读 Frida 官方文档，理解注入流程
- 跟读 frida-core 源码，定位注入相关代码
- 理解 gum-stalker 的作用与原理
- 理解 Interceptor、Memory、ApiResolver 等核心模块
- 收集常见的 Frida 检测手段： 端口检测（默认 27042） / 进程名检测（frida-server） / 内存特征检测（gum-js-loop） / 文件特征检测（ frida-agent.so ）

## 每日安排
- Day 57 · Frida 架构总览 · 表达与输出
- Day 58 · frida-server 注入流程（上） · 源码分析
- Day 59 · frida-server 注入流程（下） · 图谱整理
- Day 60 · gum-stalker 动态代码跟踪 · 实验实现
- Day 61 · Frida 插桩原理 · 实验实现
- Day 62 · Frida 检测点分析 · 实验实现
- Day 63 · Week 9 总结 · 复盘输出

## 动手与验证
- 为「Frida 架构总览」至少安排一次观察或验证动作，避免只停留在阅读。
- 为「frida-server 注入流程（上）」至少安排一次观察或验证动作，避免只停留在阅读。
- 绘制 frida-server 注入流程图
- 编写一个简单的 stalker 跟踪示例（跟踪函数调用）
- 分析 Frida 如何实现 JavaScript 与 Native 的交互
- 编写一个简单的插桩脚本，监控指定函数的调用

## 输出目标
- 把今天的结论沉淀为图、表、代码说明或结构化笔记。
- 绘制 frida-server 注入流程图
- 输出 Frida 架构与注入流程笔记
- 绘制 Frida 检测点思维导图
- 输出 Week 9 总结笔记

## 验收重点
- 能串讲 Day 57-Day 63 的知识主线，并指出关键边界。
- 本周至少形成一项结构化输出：流程图、对比表、脚本、代码或系统笔记。
- 能把本周内容接回 Phase 3 的阶段目标，而不是孤立记忆知识点。
