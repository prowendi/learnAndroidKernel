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

## 完整学习内容
### 1. 学习重点
- 先用 5 分钟回答「AVB（Android Verified Boot）2.0 在 Phase 5 / Week 19 主线中的位置是什么」。
- 重点盯启动边界：bootloader -> kernel -> init -> zygote -> system_server，每一层都要记启动入口、权限边界和可观测日志。
- 读源码时持续补一句：这个节点被篡改后，蓝队最先能从哪里发现异常。
- 今天优先啃透参考资料前两项：Android Bootloader Overview、Android Boot Flow。

### 2. 开始前准备
- 先新建今日笔记页，固定使用「位置 / 原理 / 证据 / 检测点 / 问题清单」五栏模板。
- 快速浏览今日目标、核心问题和 PDF 原始任务，先圈出 3 个今天必须讲清的点：AVB（Android Verified Boot）2.0、源码分析、本周主题。
- 提前打开源码浏览器或本地代码库，准备好全文检索、调用链记录和路径回跳工具。
- 把参考资料中的前 2-3 个链接提前打开，建议按「Android Bootloader Overview」 -> 「Android Boot Flow」 的顺序推进。

### 3. 执行步骤
#### 1. 建立调用链坐标
- 先写下「AVB（Android Verified Boot）2.0」位于哪一层、入口文件可能在哪里、和前后一天内容如何相连。
- AVB（Android Verified Boot）2.0 的关键调用链、核心对象或入口文件是什么？
- 画一版非常粗的调用链草图，只要能标出入口、关键对象和跨层边界即可。

#### 2. 锁定入口并精读主线
- 理解 AVB 2.0 的启动验证链（boot → vbmeta → system/vendor）
- 按参考资料顺序推进：Android Bootloader Overview -> Android Boot Flow -> Optimize boot times。
- 只抓入口函数、关键状态变化、关键对象和可观测日志，不做无效泛读。

#### 3. 做最小验证
- 为「AVB（Android Verified Boot）2.0」至少安排一次观察或验证动作，避免只停留在阅读。
- 边读边记下可被 hook、篡改或绕过的位置，以及蓝队可记录的检测锚点。
- 如果遇到版本差异，直接记录差异点，不要试图一次性补全所有版本。

#### 4. 转成蓝队视角
- 写出这条链里最值得监控的 2-3 个节点，并解释为什么它们稳定。
- 补一句：攻击者如果要绕过，最可能修改哪一层、修改后的代价是什么。
- 把源码路径、关键类/函数、对象关系整理成一页结构化笔记。

#### 5. 输出闭环
- 把今天的结论沉淀为图、表、代码说明或结构化笔记。
- 输出物中必须明确写出：原理主线、攻击面、检测锚点、版本差异或实验结论。
- 最后用 5-10 分钟脱稿复述一遍，检查自己是不是真的能讲出来。

### 4. 常见误区
- 不要只摘抄名词和结论，必须留下源码路径、命令输出、图表或实验日志中的至少一种证据。
- 不要一上来就横向扩展太多资料，先把今天主线吃透，再补周边知识。
- 不要把源码分析做成全文漫游，主线之外的分支只做标记，不要深挖。
- 不要只记函数名，必须记住它们之间的调用顺序和状态变化。

### 5. 今日交付物
- 至少产出一份结构化记录，且必须包含：今日主题、核心原理、证据链、检测点、未解决问题。
- 目录里至少保留一个可以复用的成果：图、表、脚本、代码片段、实验截图或问答草稿。
- 输出一页调用链笔记，标出入口文件、关键类/函数、跨层边界和可疑篡改点。

## 阶段产出对齐
- 绘制 Magisk 绕过系统完整性的完整路径图
- Android Kernel 安全机制分析笔记
- SELinux 策略深度解析与绕过技术文档
- 系统完整性监控 PoC 代码
- 内核安全事件分析模拟报告

## 参考资料
1. [Android Bootloader Overview](https://source.android.com/docs/core/architecture/bootloader) · 官方文档 · 先看设备引导阶段的职责边界，再把内核和 userspace 接起来。
1. [Android Boot Flow](https://source.android.com/docs/security/features/verifiedboot/boot-flow) · 官方文档 · 理解 bootloader、kernel、init 与 verified boot 的先后关系。
1. [Optimize boot times](https://source.android.com/docs/core/perf/boot-times) · 官方文档 · 适合补系统启动阶段的时序、日志观测点和性能瓶颈。
1. [AVB Overview](https://source.android.com/docs/security/features/verifiedboot/avb) · 官方文档 · 理解 vbmeta、rollback index 与分区校验链。
1. [dm-verity](https://source.android.com/security/verifiedboot/dm-verity.html) · 官方文档 · 用于理解 block 级完整性校验与 device-mapper 机制。
1. [Boot image header](https://source.android.com/docs/core/architecture/bootloader/boot-image-header) · 官方文档 · 适合补 boot image 结构和启动镜像差异。

## 明日衔接
- 明天进入 Day 129 · 启动完整性攻击面分析，今天的笔记至少保留关键图、命令、问题清单与结论。
