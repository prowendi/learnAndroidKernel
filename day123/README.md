# Day 123 · SELinux 在 Android 中的实现

## 定位
- 阶段：Phase 5 · Kernel / SELinux / 系统完整性
- 周次：Week 18 · SELinux 深度解析
- 学习类型：实验实现
- 目录：`day123`

## 今日目标
- 分析 Android SELinux 策略文件位置： /system/etc/selinux / /vendor/etc/selinux
- 理解 neverallow 规则的作用
- 阅读 AOSP 中 SELinux 策略的编译脚本

## 核心问题
- SELinux 在 Android 中的实现 的最小实验闭环是什么？
- 如何证明实验结果来自目标机制而不是偶然现象？
- 换 Android 版本、设备或架构后，最容易失效的点在哪里？

## PDF 原始任务
- 分析 Android SELinux 策略文件位置： /system/etc/selinux / /vendor/etc/selinux
- 理解 neverallow 规则的作用
- 阅读 AOSP 中 SELinux 策略的编译脚本

## 学习思路
- 先把「SELinux 在 Android 中的实现」拆成最小闭环：输入、关键操作、可观察结果。
- 编码前先写验证标准，明确你要看日志、内存、文件、调用栈还是返回值。
- 实验过程中只改一个变量，记录成功路径、失败现象和版本差异。
- 最后把代码、命令、日志和结论一起归档，避免日后只能记住结果忘记过程。

## 详细大纲
### 1. 学习视角
- 把「SELinux 在 Android 中的实现」放回 Week 18 的主线中看，先抓它的位置。
- 结合 Phase 5 的目标，优先记录边界、攻击面、检测点和版本差异。
- 今天的学习必须留下证据链：源码入口、命令输出、实验日志、结构图或对比表。

### 2. 资料抓手
- 分析 Android SELinux 策略文件位置： /system/etc/selinux / /vendor/etc/selinux
- 理解 neverallow 规则的作用
- 阅读 AOSP 中 SELinux 策略的编译脚本

### 3. 动手验证
- 为「SELinux 在 Android 中的实现」至少安排一次观察或验证动作，避免只停留在阅读。

### 4. 输出沉淀
- 把今天的结论沉淀为图、表、代码说明或结构化笔记。

## 时间分配建议
- 20 分钟：回顾前置知识，写下实验目标和成功标准。
- 90 分钟：编码、调试、跑样例，记录关键日志和异常分支。
- 40 分钟：分析实验现象，定位版本差异和失败原因。
- 30 分钟：补 README，保存代码、命令和截图。

## 验收标准
- 能在 5-10 分钟内用自己的话讲清楚「SELinux 在 Android 中的实现」的核心原理。
- 今天至少留下一个可复用成果：图、表、代码、脚本、流程说明或结构化笔记。
- 能明确指出今天涉及的关键文件、命令、对象、攻击面或检测锚点。
- 实验结果有可验证证据，如日志、输出、截图、命令结果或运行记录。

## 完整学习内容
### 1. 学习重点
- 先用 5 分钟回答「SELinux 在 Android 中的实现 在 Phase 5 / Week 18 主线中的位置是什么」。
- 重点盯可信边界、策略加载点、完整性校验链和可被绕过的薄弱环节。
- 实验不是为了跑通就结束，而是要回答：攻击者改动了什么、蓝队能观察到什么、哪些证据最稳定。
- 今天优先啃透参考资料前两项：Android SELinux、Implement SELinux。

### 2. 开始前准备
- 先新建今日笔记页，固定使用「位置 / 原理 / 证据 / 检测点 / 问题清单」五栏模板。
- 快速浏览今日目标、核心问题和 PDF 原始任务，先圈出 3 个今天必须讲清的点：SELinux 在 Android 中的实现、实验实现、本周主题。
- 实验前先写成功标准，准备 adb / logcat / 样例代码 / 命令记录，且一次只改一个变量。
- 把参考资料中的前 2-3 个链接提前打开，建议按「Android SELinux」 -> 「Implement SELinux」 的顺序推进。

### 3. 执行步骤
#### 1. 定义实验闭环
- 先写实验目标：今天想通过「SELinux 在 Android 中的实现」证明什么现象或机制。
- SELinux 在 Android 中的实现 的最小实验闭环是什么？
- 明确成功标准：你要观察日志、内存、文件、调用栈、返回值还是界面现象。

#### 2. 搭建环境并控制变量
- 为「SELinux 在 Android 中的实现」至少安排一次观察或验证动作，避免只停留在阅读。
- 记录设备、系统版本、架构、root 状态和关键配置，避免实验结果无法复现。
- 一次只改一个变量，失败时优先保留原始日志，不要边跑边清空证据。

#### 3. 跑实验并留证据
- 运行实验时同步记录命令、输入和关键输出。
- 至少保存一份截图、日志、控制台输出或代码 diff，证明结果真实存在。
- 如果结果和预期不一致，先解释偏差，再决定是否继续追更深的问题。

#### 4. 分析结果并抽象检测点
- 把成功现象和失败现象都写出来，分别解释原因。
- 总结实验对应的攻击面、检测面和版本风险，不要只写『实验成功』。
- 补一句：如果把今天的实验做成蓝队能力，线上最难的稳定性问题是什么。

#### 5. 输出闭环
- 把今天的结论沉淀为图、表、代码说明或结构化笔记。
- 输出物中必须明确写出：原理主线、攻击面、检测锚点、版本差异或实验结论。
- 最后用 5-10 分钟脱稿复述一遍，检查自己是不是真的能讲出来。

### 4. 常见误区
- 不要只摘抄名词和结论，必须留下源码路径、命令输出、图表或实验日志中的至少一种证据。
- 不要一上来就横向扩展太多资料，先把今天主线吃透，再补周边知识。
- 不要同时修改多个变量，否则实验现象无法归因。
- 实验失败也要归档，失败路径往往比成功路径更接近真实对抗场景。
- 不要只记攻击技巧，必须同时写出蓝队可落地的观测点、误报风险和稳定性边界。

### 5. 今日交付物
- 至少产出一份结构化记录，且必须包含：今日主题、核心原理、证据链、检测点、未解决问题。
- 目录里至少保留一个可以复用的成果：图、表、脚本、代码片段、实验截图或问答草稿。
- 输出最小实验说明，写清环境、步骤、命令、日志、结果和失败情况。

## 阶段产出对齐
- 绘制 Magisk 绕过系统完整性的完整路径图
- Android Kernel 安全机制分析笔记
- SELinux 策略深度解析与绕过技术文档
- 系统完整性监控 PoC 代码
- 内核安全事件分析模拟报告

## 参考资料
1. [Android SELinux](https://source.android.com/docs/security/features/selinux) · 官方文档 · 先建立 domain、type、allow、neverallow 的整体认知。
1. [Implement SELinux](https://source.android.com/docs/security/features/selinux/implement) · 官方文档 · 适合看 Android 工程里策略如何组织和加载。
1. [Validate SELinux](https://source.android.com/docs/security/features/selinux/validate) · 官方文档 · 配合 audit 日志与策略验证一起看。
1. [Kernel Security Documentation](https://docs.kernel.org/security/index.html) · 官方文档 · 从 Linux 内核安全能力总览切入。
1. [Kernel Self-Protection](https://docs.kernel.org/security/self-protection.html) · 官方文档 · 理解现代内核保护机制和攻击面对抗。
1. [Linux Security Module Userspace API](https://docs.kernel.org/userspace-api/lsm.html) · 官方文档 · 看 LSM 抽象层与 Android SELinux 的连接点。

## 明日衔接
- 明天进入 Day 124 · SELinux 绕过技术分析，今天的笔记至少保留关键图、命令、问题清单与结论。
