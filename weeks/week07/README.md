# Week 7 · Hook 技术原理（下）与调试接口

## 范围
- 阶段：Phase 2 · Native 基础 & Hook 原理
- 覆盖天数：Day 43 - Day 49
- 目录：`weeks/week07`

## 本周主线
- 理解符号表与动态符号表
- 理解 ptrace 的作用与使用场景
- 理解 /proc/self/maps 的结构与含义
- 下载 Frida 源码，定位 gum-arm64-backend
- 理解常见的 hook 检测手段： 代码段完整性校验 / 内存页权限检测 / 跳转指令模式识别
- 围绕「实验：综合 hook 项目」做最小可复现实验，留下脚本、日志或截图证据。

## 每日安排
- Day 43 · Symbol Hook 原理 · 实验实现
- Day 44 · ptrace 基础 · 实验实现
- Day 45 · maps 与 auxv 分析 · 实验实现
- Day 46 · Frida inline hook 源码分析 · 实验实现
- Day 47 · Hook 检测与对抗 · 实验实现
- Day 48 · 实验：综合 hook 项目 · 实验实现
- Day 49 · Week 7 总结 · 复盘输出

## 动手与验证
- 理解通过修改符号表实现 hook 的方式
- 使用 dlopen 、 dlsym 进行符号解析实验
- 理解 ptrace 的作用与使用场景
- 编写一个简单的 ptrace 程序，附加到进程并读取寄存器
- 编写程序解析 maps，打印内存映射信息
- 阅读其 inline hook 实现逻辑

## 输出目标
- 把今天的结论沉淀为图、表、代码说明或结构化笔记。
- 输出 hook 检测与对抗总结笔记
- 输出 Frida inline hook 源码分析笔记
- 输出 Week 7 总结笔记

## 验收重点
- 能串讲 Day 43-Day 49 的知识主线，并指出关键边界。
- 本周至少形成一项结构化输出：流程图、对比表、脚本、代码或系统笔记。
- 能把本周内容接回 Phase 2 的阶段目标，而不是孤立记忆知识点。
