# Day 128 · AVB（Android Verified Boot）2.0

## 定位
- 阶段：Phase 5 · Kernel / SELinux / 系统完整性
- 周次：Week 19 · 系统完整性机制深度分析
- 学习类型：源码分析
- 目录：`day128`

## 今日目标
- 理解 AVB 2.0 的启动验证链（boot → vbmeta → system/vendor）
- 掌握关键概念： 启动链（chain of trust） / 回滚保护（rollback protection） / 设备状态（LOCKED/UNLOCKED）
- 分析 vbmeta.img 的结构与作用

## 核心问题
- AVB（Android Verified Boot）2.0 的关键调用链、核心对象或入口文件是什么？
- 这条链路里哪几个节点最值得蓝队记录为检测锚点？
- 如果攻击者要绕过或篡改，最可能动哪一层？

## PDF 原始任务
- 理解 AVB 2.0 的启动验证链（boot → vbmeta → system/vendor）
- 掌握关键概念： 启动链（chain of trust） / 回滚保护（rollback protection） / 设备状态（LOCKED/UNLOCKED）
- 分析 vbmeta.img 的结构与作用

## 学习思路
- 先用 10-15 分钟画出「AVB（Android Verified Boot）2.0」的调用链草图，再开始读源码。
- 只抓入口函数、关键结构体、关键状态变化和跨层边界，不做无效泛读。
- 每读完一个链路节点，就补一个问题：这里能被改、被 hook、被检测吗？
- 把今天读到的源码入口、对象关系和风险点沉淀成一页结构化笔记。

## 详细大纲
### 1. 学习视角
- 把「AVB（Android Verified Boot）2.0」放回 Week 19 的主线中看，先抓它的位置。
- 结合 Phase 5 的目标，优先记录边界、攻击面、检测点和版本差异。
- 今天的学习必须留下证据链：源码入口、命令输出、实验日志、结构图或对比表。

### 2. 资料抓手
- 理解 AVB 2.0 的启动验证链（boot → vbmeta → system/vendor）
- 掌握关键概念： 启动链（chain of trust） / 回滚保护（rollback protection） / 设备状态（LOCKED/UNLOCKED）
- 分析 vbmeta.img 的结构与作用

### 3. 动手验证
- 为「AVB（Android Verified Boot）2.0」至少安排一次观察或验证动作，避免只停留在阅读。

### 4. 输出沉淀
- 把今天的结论沉淀为图、表、代码说明或结构化笔记。

## 时间分配建议
- 25 分钟：先画调用链草图，列出要抓的入口、对象和状态变化。
- 85 分钟：集中读源码或文档，只追主线，不横向发散。
- 35 分钟：把关键调用链、边界和检测点写成结构化笔记。
- 25 分钟：复述今天的原理，确认不是『看懂了其实没讲明白』。

## 验收标准
- 能在 5-10 分钟内用自己的话讲清楚「AVB（Android Verified Boot）2.0」的核心原理。
- 今天至少留下一个可复用成果：图、表、代码、脚本、流程说明或结构化笔记。
- 能明确指出今天涉及的关键文件、命令、对象、攻击面或检测锚点。

## 阶段产出对齐
- 绘制 Magisk 绕过系统完整性的完整路径图
- Android Kernel 安全机制分析笔记
- SELinux 策略深度解析与绕过技术文档
- 系统完整性监控 PoC 代码
- 内核安全事件分析模拟报告

## 明日衔接
- 明天进入 Day 129 · 启动完整性攻击面分析，今天的笔记至少保留关键图、命令、问题清单与结论。
