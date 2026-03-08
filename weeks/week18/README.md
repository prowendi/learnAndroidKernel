# Week 18 · SELinux 深度解析

## 范围
- 阶段：Phase 5 · Kernel / SELinux / 系统完整性
- 覆盖天数：Day 120 - Day 126
- 目录：`weeks/week18`

## 本周主线
- 理解 SELinux 的三种运行模式（Disabled, Permissive, Enforcing）
- 理解策略规则语法： allow, deny, auditallow, dontaudit / type, attribute, class, permission
- 理解策略编译工具（ checkpolicy , sepolicy-inject ）
- 分析 Android SELinux 策略文件位置： /system/etc/selinux / /vendor/etc/selinux
- 分析常见绕过方式： 修改启动参数（ androidboot.selinux=permissive ） / 替换策略文件（需 root 权限） / 内核漏洞利用（直接修改内核中的 SELinux 状态） / 研究 Magisk 如何在不破坏 dm-verity 的情况下绕过 SELinux
- 理解 AVC 日志的结构与含义

## 每日安排
- Day 120 · SELinux 基础概念 · 实验实现
- Day 121 · SELinux 策略语言 · 实验实现
- Day 122 · SELinux 策略编译与加载 · 实验实现
- Day 123 · SELinux 在 Android 中的实现 · 实验实现
- Day 124 · SELinux 绕过技术分析 · 源码分析
- Day 125 · SELinux 审计日志分析 · 实验实现
- Day 126 · Week 18 总结 · 复盘输出

## 动手与验证
- 实验：切换 SELinux 模式（ setenforce 0/1 ），观察对系统的影响
- 实验：编写一个简单的 .te 文件，允许一个测试应用访问某个设备节点
- 实验：编译自定义策略文件并加载到设备
- 为「SELinux 在 Android 中的实现」至少安排一次观察或验证动作，避免只停留在阅读。
- 为「SELinux 绕过技术分析」至少安排一次观察或验证动作，避免只停留在阅读。
- 学习使用 dmesg | grep avc 或 logcat | grep avc 查看 SELinux 拒绝日志

## 输出目标
- 把今天的结论沉淀为图、表、代码说明或结构化笔记。
- 输出 SELinux 策略分析与绕过技术笔记
- 绘制 SELinux 策略加载与执行流程图
- 输出 Week 18 总结笔记

## 验收重点
- 能串讲 Day 120-Day 126 的知识主线，并指出关键边界。
- 本周至少形成一项结构化输出：流程图、对比表、脚本、代码或系统笔记。
- 能把本周内容接回 Phase 5 的阶段目标，而不是孤立记忆知识点。
