# Day 11 · SystemServer

## 定位
- 阶段：Phase 1 · Android 系统启动 & ART 基础
- 周次：Week 2 · Android 进程模型 & 安全
- 学习类型：概念学习
- 目录：`day11`

## 今日目标
- 理解 SystemServer 的特殊地位
- 阅读 SystemServer 启动流程
- 把「SystemServer」放进本周主线，先建立位置感，再追细节。

## 核心问题
- SystemServer 在本周主线里的位置是什么？
- 它解决了什么问题，又依赖哪些前置知识？
- 从蓝队视角看，今天最值得记住的攻击面、特征或边界是什么？

## PDF 原始任务
- 理解 SystemServer 的特殊地位
- 阅读 SystemServer 启动流程
- 记录核心服务启动顺序

## 学习思路
- 先回答「SystemServer 在系统里的位置是什么」，避免一开始就陷进局部实现。
- 再把今天的概念和关键对象拆开，记住边界、输入、输出和依赖关系。
- 至少做一次验证动作：命令观察、源码定位、结构图绘制或案例分析。
- 最后形成一份可复用输出，确保今天的内容能服务后续实验、检测和面试表达。

## 详细大纲
### 1. 学习视角
- 把「SystemServer」放回 Week 2 的主线中看，先抓它的位置。
- 结合 Phase 1 的目标，优先记录边界、攻击面、检测点和版本差异。
- 今天的学习必须留下证据链：源码入口、命令输出、实验日志、结构图或对比表。

### 2. 资料抓手
- 理解 SystemServer 的特殊地位
- 阅读 SystemServer 启动流程

### 3. 动手验证
- 记录核心服务启动顺序

### 4. 输出沉淀
- 记录核心服务启动顺序

## 时间分配建议
- 25 分钟：带着问题回顾昨天内容，建立今天的知识坐标。
- 80 分钟：阅读文档或源码，抓关键概念与边界。
- 35 分钟：做一次验证动作，避免纯阅读学习。
- 30 分钟：整理笔记、图表或问题清单，形成闭环。

## 验收标准
- 能在 5-10 分钟内用自己的话讲清楚「SystemServer」的核心原理。
- 今天至少留下一个可复用成果：图、表、代码、脚本、流程说明或结构化笔记。
- 能明确指出今天涉及的关键文件、命令、对象、攻击面或检测锚点。

## 完整学习内容
### 1. 学习重点
- 先用 5 分钟回答「SystemServer 在 Phase 1 / Week 2 主线中的位置是什么」。
- 重点盯启动边界：bootloader -> kernel -> init -> zygote -> system_server，每一层都要记启动入口、权限边界和可观测日志。
- 今天的结论至少要同时回答原理、攻击面和检测面三个维度。
- 今天优先啃透参考资料前两项：Android Bootloader Overview、Android Boot Flow。

### 2. 开始前准备
- 先新建今日笔记页，固定使用「位置 / 原理 / 证据 / 检测点 / 问题清单」五栏模板。
- 快速浏览今日目标、核心问题和 PDF 原始任务，先圈出 3 个今天必须讲清的点：SystemServer、概念学习、本周主题。
- 准备一个最轻量的验证动作，哪怕只是源码定位、命令观察或结构图草绘，也不要纯阅读结束。
- 把参考资料中的前 2-3 个链接提前打开，建议按「Android Bootloader Overview」 -> 「Android Boot Flow」 的顺序推进。

### 3. 执行步骤
#### 1. 建立知识坐标
- 先写下「SystemServer」位于系统哪一层、解决什么问题、和本周主线怎么连接。
- SystemServer 在本周主线里的位置是什么？
- 浏览今日任务后先圈定 3 个关键词，防止阅读时失焦。

#### 2. 精读权威资料
- 理解 SystemServer 的特殊地位
- 按顺序查看参考资料：Android Bootloader Overview -> Android Boot Flow -> Optimize boot times。
- 每读完一段，马上记下输入、输出、边界和关键对象。

#### 3. 做一次验证动作
- 记录核心服务启动顺序
- 验证动作要留下证据，不接受『看懂了』但没有任何记录。
- 如果发现和预期不一致，先记录现象，不急着给结论。

#### 4. 切到蓝队视角
- 写出今天内容里最值得记录的攻击面、检测点和版本差异。
- 补一句：攻击者最可能绕过哪里，蓝队为什么还要选这个点做检测。
- 把今天的知识放回阶段目标里，确认它服务哪一类能力建设。

#### 5. 输出闭环
- 记录核心服务启动顺序
- 输出物中必须明确写出：原理主线、攻击面、检测锚点、版本差异或实验结论。
- 最后用 5-10 分钟脱稿复述一遍，检查自己是不是真的能讲出来。

### 4. 常见误区
- 不要只摘抄名词和结论，必须留下源码路径、命令输出、图表或实验日志中的至少一种证据。
- 不要一上来就横向扩展太多资料，先把今天主线吃透，再补周边知识。

### 5. 今日交付物
- 至少产出一份结构化记录，且必须包含：今日主题、核心原理、证据链、检测点、未解决问题。
- 目录里至少保留一个可以复用的成果：图、表、脚本、代码片段、实验截图或问答草稿。
- 输出一页概念说明，至少写清位置、边界、输入输出和蓝队视角下的重要性。

## 阶段产出对齐
- Android 启动链路图（含可信边界）
- 一篇完整笔记： 系统完整性在哪些阶段最容易被破坏？✨

## 参考资料
1. [Android Bootloader Overview](https://source.android.com/docs/core/architecture/bootloader) · 官方文档 · 先看设备引导阶段的职责边界，再把内核和 userspace 接起来。
1. [Android Boot Flow](https://source.android.com/docs/security/features/verifiedboot/boot-flow) · 官方文档 · 理解 bootloader、kernel、init 与 verified boot 的先后关系。
1. [Optimize boot times](https://source.android.com/docs/core/perf/boot-times) · 官方文档 · 适合补系统启动阶段的时序、日志观测点和性能瓶颈。
1. [SystemServer.java](https://android.googlesource.com/platform/frameworks/base/+/master/services/java/com/android/server/SystemServer.java) · 源码入口 · 查看系统核心服务的启动顺序与依赖。
1. [app_main.cpp](https://android.googlesource.com/platform/frameworks/base/+/master/cmds/app_process/app_main.cpp) · 源码入口 · 从 app_process 进入 Zygote 启动链。
1. [ZygoteInit.java](https://android.googlesource.com/platform/frameworks/base/+/master/core/java/com/android/internal/os/ZygoteInit.java) · 源码入口 · 沿着 preload、fork、socket 初始化理解 Zygote 主流程。

## 明日衔接
- 明天进入 Day 12 · Binder IPC，今天的笔记至少保留关键图、命令、问题清单与结论。
