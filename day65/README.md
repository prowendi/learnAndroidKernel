# Day 65 · Xposed 的 Zygote 注入点

## 定位
- 阶段：Phase 3 · Frida / Xposed / Zygisk 深度
- 周次：Week 10 · Xposed / LSPosed 深度解析
- 学习类型：图谱整理
- 目录：`day65`

## 今日目标
- 阅读 Xposed 源码，定位 Zygote 注入相关代码
- 理解 Xposed 如何修改 app_process 以加载 Xposed 模块
- 绘制 Xposed 在 Zygote 启动过程中的注入时机图

## 核心问题
- Xposed 的 Zygote 注入点 最适合用哪种表达结构呈现：流程图、对比表、思维导图还是架构图？
- 图中哪些节点必须体现攻击面、检测点和版本差异？
- 这张图能否支持你后续脱稿复述？

## PDF 原始任务
- 阅读 Xposed 源码，定位 Zygote 注入相关代码
- 理解 Xposed 如何修改 app_process 以加载 Xposed 模块
- 绘制 Xposed 在 Zygote 启动过程中的注入时机图

## 学习思路
- 先列节点，再列关系，最后才画图；不要一上来就追求好看。
- 统一图例、边界、颜色含义，让同一张图能承载攻击面、检测面和输出顺序。
- 把今天的图谱做成可复述工具，而不是只做展示材料。
- 图画完后再用它讲一遍，确认信息密度和顺序都能支撑口头输出。

## 详细大纲
### 1. 学习视角
- 把「Xposed 的 Zygote 注入点」放回 Week 10 的主线中看，先抓它的位置。
- 结合 Phase 3 的目标，优先记录边界、攻击面、检测点和版本差异。
- 今天的学习必须留下证据链：源码入口、命令输出、实验日志、结构图或对比表。

### 2. 资料抓手
- 阅读 Xposed 源码，定位 Zygote 注入相关代码
- 理解 Xposed 如何修改 app_process 以加载 Xposed 模块

### 3. 动手验证
- 绘制 Xposed 在 Zygote 启动过程中的注入时机图

### 4. 输出沉淀
- 绘制 Xposed 在 Zygote 启动过程中的注入时机图

## 时间分配建议
- 25 分钟：列清图中节点、边界、版本差异和图例规则。
- 70 分钟：完成流程图、时序图、对比表或思维导图主体。
- 35 分钟：检查图是否支持脱稿复述与后续复用。
- 30 分钟：补图注、结论和下一步问题清单。

## 验收标准
- 能在 5-10 分钟内用自己的话讲清楚「Xposed 的 Zygote 注入点」的核心原理。
- 今天至少留下一个可复用成果：图、表、代码、脚本、流程说明或结构化笔记。
- 能明确指出今天涉及的关键文件、命令、对象、攻击面或检测锚点。

## 完整学习内容
### 1. 学习重点
- 先用 5 分钟回答「Xposed 的 Zygote 注入点 在 Phase 3 / Week 10 主线中的位置是什么」。
- 重点盯启动边界：bootloader -> kernel -> init -> zygote -> system_server，每一层都要记启动入口、权限边界和可观测日志。
- 画图时把攻击面、检测点、版本差异三类信息同时放进去，不做只适合展示的空图。
- 今天优先啃透参考资料前两项：Android Bootloader Overview、Android Boot Flow。

### 2. 开始前准备
- 先新建今日笔记页，固定使用「位置 / 原理 / 证据 / 检测点 / 问题清单」五栏模板。
- 快速浏览今日目标、核心问题和 PDF 原始任务，先圈出 3 个今天必须讲清的点：Xposed 的 Zygote 注入点、图谱整理、本周主题。
- 开始画图前先决定图类型、图例和受众，避免一边画一边改结构。
- 把参考资料中的前 2-3 个链接提前打开，建议按「Android Bootloader Overview」 -> 「Android Boot Flow」 的顺序推进。

### 3. 执行步骤
#### 1. 先列节点与关系
- 先把「Xposed 的 Zygote 注入点」相关的对象、阶段、接口和边界列成清单，再决定画图。
- Xposed 的 Zygote 注入点 最适合用哪种表达结构呈现：流程图、对比表、思维导图还是架构图？
- 定义图例：什么表示攻击面，什么表示检测点，什么表示版本差异。

#### 2. 选对图的表达结构
- 流程主线用流程图，时序关系用时序图，能力对比用表格，分类层级用思维导图。
- 阅读 Xposed 源码，定位 Zygote 注入相关代码
- 不要一开始追求美观，先保证逻辑顺序和信息密度正确。

#### 3. 把蓝队信息画进去
- 绘制 Xposed 在 Zygote 启动过程中的注入时机图
- 同类节点统一颜色和命名，避免图做完后自己都不能快速复述。
- 如果存在版本差异，直接在节点旁边标注，不要藏在图外说明里。

#### 4. 用图复述并修正
- 拿图脱稿讲一遍，如果讲不顺，说明图的顺序或信息层级有问题。
- 确认这张图能服务后续面试、手册或检测设计，而不是只适合今天展示。
- 补图注：这张图解决什么问题、适合在哪个场景复用。

#### 5. 输出闭环
- 绘制 Xposed 在 Zygote 启动过程中的注入时机图
- 输出物中必须明确写出：原理主线、攻击面、检测锚点、版本差异或实验结论。
- 最后用 5-10 分钟脱稿复述一遍，检查自己是不是真的能讲出来。

### 4. 常见误区
- 不要只摘抄名词和结论，必须留下源码路径、命令输出、图表或实验日志中的至少一种证据。
- 不要一上来就横向扩展太多资料，先把今天主线吃透，再补周边知识。
- 不要先追求美观再追逻辑，图不支持复述就没有价值。

### 5. 今日交付物
- 至少产出一份结构化记录，且必须包含：今日主题、核心原理、证据链、检测点、未解决问题。
- 目录里至少保留一个可以复用的成果：图、表、脚本、代码片段、实验截图或问答草稿。
- 输出一张可复述的图或对比表，并附 3 句图注解释它解决的问题。

## 阶段产出对齐
- 对比表: 框 架 注 入 时 机 可 检 测 点 蓝 队 对 策
- 三大框架的架构分析笔记（Frida、Xposed/LSPosed、Zygisk/Riru）
- 综合检测脚本（可检测多种注入框架）
- 各框架检测点思维导图
- 所有周总结笔记归档

## 参考资料
1. [Android Bootloader Overview](https://source.android.com/docs/core/architecture/bootloader) · 官方文档 · 先看设备引导阶段的职责边界，再把内核和 userspace 接起来。
1. [Android Boot Flow](https://source.android.com/docs/security/features/verifiedboot/boot-flow) · 官方文档 · 理解 bootloader、kernel、init 与 verified boot 的先后关系。
1. [Optimize boot times](https://source.android.com/docs/core/perf/boot-times) · 官方文档 · 适合补系统启动阶段的时序、日志观测点和性能瓶颈。
1. [app_main.cpp](https://android.googlesource.com/platform/frameworks/base/+/master/cmds/app_process/app_main.cpp) · 源码入口 · 从 app_process 进入 Zygote 启动链。
1. [ZygoteInit.java](https://android.googlesource.com/platform/frameworks/base/+/master/core/java/com/android/internal/os/ZygoteInit.java) · 源码入口 · 沿着 preload、fork、socket 初始化理解 Zygote 主流程。
1. [Zygote.java](https://android.googlesource.com/platform/frameworks/base/+/master/core/java/com/android/internal/os/Zygote.java) · 源码入口 · 补 fork、specialize 和参数校验细节。

## 明日衔接
- 明天进入 Day 66 · Method Hook 原理（上），今天的笔记至少保留关键图、命令、问题清单与结论。
