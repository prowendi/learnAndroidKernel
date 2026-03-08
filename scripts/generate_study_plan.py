#!/usr/bin/env python3
from __future__ import annotations

from collections import Counter
import json
import re
import textwrap
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE_PATH = ROOT / "source" / "roadmap-source.txt"
JSON_PATH = ROOT / "study-plan.json"
DATA_JS_PATH = ROOT / "study-plan-data.js"
HTML_PATH = ROOT / "index.html"
README_PATH = ROOT / "README.md"
ASSETS_DIR = ROOT / "assets"
WEEKS_DIR = ROOT / "weeks"
PHASES_DIR = ROOT / "phases"
TEMPLATES_DIR = ROOT / "templates"
APP_JS_PATH = ASSETS_DIR / "app.js"
STYLES_PATH = ASSETS_DIR / "styles.css"


PHASE_TITLE_FIXES = {
    1: "Android 系统启动 & ART 基础",
    2: "Native 基础 & Hook 原理",
    3: "Frida / Xposed / Zygisk 深度",
    4: "改机 / 虚拟化 / 模拟环境识别",
    5: "Kernel / SELinux / 系统完整性",
    6: "蓝队检测设计 & 面试准备",
}

DAY_OVERRIDES = {
    2: {
        "title": "init 进程",
        "tasks": [
            "下载 / 浏览 AOSP 源码",
            "定位 system/core/init/main.cpp",
            "理解 init 是如何成为 PID 1 的",
            "阅读并理解 init.rc",
            "理解 service / action 语义",
        ],
    },
    66: {
        "title": "Method Hook 原理（上）",
        "tasks": [
            "理解 Java 方法的结构与调用机制",
            "分析 Xposed 的 Method Hook 实现",
            "理解方法替换原理",
            "理解参数与返回值处理",
            "跟读 XposedBridge 源码，理解 Hook 流程",
        ],
    },
    67: {
        "title": "Method Hook 原理（下）",
        "tasks": [
            "理解 ArtMethod 结构",
            "分析 Xposed 如何修改 ArtMethod 以实现 Hook",
            "对比不同 Android 版本下 ArtMethod 的差异",
        ],
    },
}

PHASE_FOCUS_HINTS = {
    1: [
        "建立 Android 启动链与可信边界的全景图",
        "把 init、Zygote、SystemServer、ART 放到同一条启动主线上理解",
        "形成第一版系统完整性分析框架",
    ],
    2: [
        "把 Hook 从工具使用升级为 Native 机制理解",
        "亲手完成 ELF、linker、inline hook 的最小闭环",
        "开始从检测与对抗视角审视 Hook 痕迹",
    ],
    3: [
        "比较 Frida、Xposed、Zygisk 三类注入框架的架构差异",
        "把注入点、Hook 粒度、检测点和蓝队对策放到同一张表里",
        "形成跨框架检测思维，而不是只盯单一工具",
    ],
    4: [
        "建立改机、虚拟化、模拟执行环境的分层分类体系",
        "理解为什么单点检测一定会被绕过",
        "开始构建多维环境一致性检测模型",
    ],
    5: [
        "补齐 Android Kernel、SELinux、AVB、dm-verity 这条完整防线",
        "理解 Magisk、KernelSU 等方案如何绕过完整性机制",
        "训练内核层事件分析与完整性监控设计能力",
    ],
    6: [
        "从技术执行者转向防御体系设计者",
        "把检测点、风险评分、灰度、误杀控制串成工程闭环",
        "同步完成面试表达、项目重构和个人技术手册输出",
    ],
}


def ref(title: str, url: str, ref_type: str, note: str) -> dict[str, str]:
    return {
        "title": title,
        "url": url,
        "type": ref_type,
        "note": note,
    }


REFERENCE_BUNDLES = {
    "boot_chain": [
        ref(
            "Android Bootloader Overview",
            "https://source.android.com/docs/core/architecture/bootloader",
            "官方文档",
            "先看设备引导阶段的职责边界，再把内核和 userspace 接起来。",
        ),
        ref(
            "Android Boot Flow",
            "https://source.android.com/docs/security/features/verifiedboot/boot-flow",
            "官方文档",
            "理解 bootloader、kernel、init 与 verified boot 的先后关系。",
        ),
        ref(
            "Optimize boot times",
            "https://source.android.com/docs/core/perf/boot-times",
            "官方文档",
            "适合补系统启动阶段的时序、日志观测点和性能瓶颈。",
        ),
    ],
    "init": [
        ref(
            "Android init README",
            "https://android.googlesource.com/platform/system/core/+/master/init/README.md",
            "源码说明",
            "先读 init 语言、service、action、trigger，再进源码。",
        ),
        ref(
            "init main.cpp",
            "https://android.googlesource.com/platform/system/core/+/master/init/main.cpp",
            "源码入口",
            "从 PID 1 的入口定位 init 启动主线。",
        ),
        ref(
            "init.cpp",
            "https://android.googlesource.com/platform/system/core/+/master/init/init.cpp",
            "源码入口",
            "重点看 early init、属性服务初始化和主循环。",
        ),
        ref(
            "service.cpp",
            "https://android.googlesource.com/platform/system/core/+/master/init/service.cpp",
            "源码入口",
            "查看 service 生命周期、拉起逻辑和重启策略。",
        ),
    ],
    "zygote": [
        ref(
            "app_main.cpp",
            "https://android.googlesource.com/platform/frameworks/base/+/master/cmds/app_process/app_main.cpp",
            "源码入口",
            "从 app_process 进入 Zygote 启动链。",
        ),
        ref(
            "ZygoteInit.java",
            "https://android.googlesource.com/platform/frameworks/base/+/master/core/java/com/android/internal/os/ZygoteInit.java",
            "源码入口",
            "沿着 preload、fork、socket 初始化理解 Zygote 主流程。",
        ),
        ref(
            "Zygote.java",
            "https://android.googlesource.com/platform/frameworks/base/+/master/core/java/com/android/internal/os/Zygote.java",
            "源码入口",
            "补 fork、specialize 和参数校验细节。",
        ),
    ],
    "system_server": [
        ref(
            "SystemServer.java",
            "https://android.googlesource.com/platform/frameworks/base/+/master/services/java/com/android/server/SystemServer.java",
            "源码入口",
            "查看系统核心服务的启动顺序与依赖。",
        ),
        ref(
            "Android Boot Flow",
            "https://source.android.com/docs/security/features/verifiedboot/boot-flow",
            "官方文档",
            "帮助把 SystemServer 放回启动链全景中理解。",
        ),
    ],
    "verified_boot": [
        ref(
            "AVB Overview",
            "https://source.android.com/docs/security/features/verifiedboot/avb",
            "官方文档",
            "理解 vbmeta、rollback index 与分区校验链。",
        ),
        ref(
            "Android Boot Flow",
            "https://source.android.com/docs/security/features/verifiedboot/boot-flow",
            "官方文档",
            "配合启动链理解 Verified Boot 的参与节点。",
        ),
        ref(
            "dm-verity",
            "https://source.android.com/security/verifiedboot/dm-verity.html",
            "官方文档",
            "用于理解 block 级完整性校验与 device-mapper 机制。",
        ),
        ref(
            "Boot image header",
            "https://source.android.com/docs/core/architecture/bootloader/boot-image-header",
            "官方文档",
            "适合补 boot image 结构和启动镜像差异。",
        ),
    ],
    "binder": [
        ref(
            "Binder Overview",
            "https://source.android.com/docs/core/architecture/ipc/binder-overview",
            "官方文档",
            "先理解 Binder 的角色、对象模型和调用关系。",
        ),
        ref(
            "Binder IPC Overview",
            "https://source.android.com/docs/core/architecture/hidl/binder-ipc",
            "官方文档",
            "帮助串起 framework、native 与 driver 的边界。",
        ),
        ref(
            "Binder Threading",
            "https://source.android.com/docs/core/architecture/ipc/binder-threading",
            "官方文档",
            "重点看线程模型、同步语义和阻塞风险。",
        ),
        ref(
            "Stable AIDL",
            "https://source.android.com/docs/core/architecture/aidl/stable-aidl",
            "官方文档",
            "读 Binder 时顺手补接口演进与兼容性视角。",
        ),
    ],
    "selinux": [
        ref(
            "Android SELinux",
            "https://source.android.com/docs/security/features/selinux",
            "官方文档",
            "先建立 domain、type、allow、neverallow 的整体认知。",
        ),
        ref(
            "Implement SELinux",
            "https://source.android.com/docs/security/features/selinux/implement",
            "官方文档",
            "适合看 Android 工程里策略如何组织和加载。",
        ),
        ref(
            "Validate SELinux",
            "https://source.android.com/docs/security/features/selinux/validate",
            "官方文档",
            "配合 audit 日志与策略验证一起看。",
        ),
    ],
    "art": [
        ref(
            "ART Runtime Overview",
            "https://source.android.com/docs/core/runtime",
            "官方文档",
            "建立 ART 模块、执行模式和运行时职责的全局认知。",
        ),
        ref(
            "Configure ART",
            "https://source.android.com/docs/core/runtime/configure",
            "官方文档",
            "补 JIT、AOT、profile 与编译配置的工程视角。",
        ),
        ref(
            "ART Module",
            "https://source.android.com/docs/core/ota/modular-system/art",
            "官方文档",
            "帮助理解 ART 独立模块化后的演进和部署边界。",
        ),
    ],
    "dex": [
        ref(
            "DEX Format",
            "https://source.android.com/docs/core/runtime/dex-format",
            "官方文档",
            "看 dex header、class_def、method_id 等核心结构。",
        ),
        ref(
            "Dalvik Bytecode",
            "https://source.android.com/docs/core/runtime/dalvik-bytecode",
            "官方文档",
            "适合理解指令级执行模型和 bytecode 语义。",
        ),
        ref(
            "Instruction Formats",
            "https://source.android.com/docs/core/runtime/instruction-formats",
            "官方文档",
            "用于补齐指令编码与反汇编阅读能力。",
        ),
    ],
    "jni": [
        ref(
            "JNI Tips",
            "https://developer.android.com/training/articles/perf-jni",
            "官方文档",
            "优先看 Java/Native 交界处的数据、线程和引用管理。",
        ),
        ref(
            "Verifying App Behavior on the Android Runtime",
            "https://developer.android.com/guide/practices/verifying-apps-art",
            "官方文档",
            "帮助把 JNI 与 ART 的验证与性能约束放到一起看。",
        ),
    ],
    "elf": [
        ref(
            "ELF gABI",
            "https://refspecs.linuxfoundation.org/elf/gabi4+/contents.html",
            "规范",
            "查 ELF 头、程序头、节头、重定位等基础定义。",
        ),
        ref(
            "dlopen(3)",
            "https://man7.org/linux/man-pages/man3/dlopen.3.html",
            "系统手册",
            "理解运行时装载共享对象的入口行为。",
        ),
        ref(
            "dlsym(3)",
            "https://man7.org/linux/man-pages/man3/dlsym.3.html",
            "系统手册",
            "用于理解符号查找、hook 点与导出函数解析。",
        ),
    ],
    "linker": [
        ref(
            "linker_main.cpp",
            "https://android.googlesource.com/platform/bionic/+/master/linker/linker_main.cpp",
            "源码入口",
            "从 bionic linker 入口看 so 装载与 relocation 主线。",
        ),
        ref(
            "linker_soinfo.cpp",
            "https://android.googlesource.com/platform/bionic/+/master/linker/linker_soinfo.cpp",
            "源码入口",
            "适合理解 soinfo、依赖关系和符号解析。",
        ),
        ref(
            "ELF gABI",
            "https://refspecs.linuxfoundation.org/elf/gabi4+/contents.html",
            "规范",
            "读 linker 时回查 ELF 结构与重定位定义。",
        ),
    ],
    "native_hook": [
        ref(
            "dlopen(3)",
            "https://man7.org/linux/man-pages/man3/dlopen.3.html",
            "系统手册",
            "看 hook 前提里的装载与符号解析流程。",
        ),
        ref(
            "dlsym(3)",
            "https://man7.org/linux/man-pages/man3/dlsym.3.html",
            "系统手册",
            "适合理解 symbol hook、PLT/GOT hook 的查找路径。",
        ),
        ref(
            "/proc/pid/maps",
            "https://man7.org/linux/man-pages/man5/proc_pid_maps.5.html",
            "系统手册",
            "配合 inline hook 与 so 装载观察内存布局。",
        ),
        ref(
            "Armv8-A Instruction Set Architecture",
            "https://developer.arm.com/-/media/Arm%20Developer%20Community/PDF/Learn%20the%20Architecture/Armv8-A%20Instruction%20Set%20Architecture.pdf?revision=ebf53406-04fd-4c67-a485-1b329febfb3e",
            "官方资料",
            "看 ARM64 指令、分支、寄存器与跳转改写的基础。",
        ),
    ],
    "ptrace": [
        ref(
            "ptrace(2)",
            "https://man7.org/linux/man-pages/man2/ptrace.2.html",
            "系统手册",
            "理解调试、附加、寄存器修改和进程观察能力。",
        ),
        ref(
            "/proc/pid/maps",
            "https://man7.org/linux/man-pages/man5/proc_pid_maps.5.html",
            "系统手册",
            "和 ptrace 一起观察进程地址空间与映射。",
        ),
    ],
    "proc_maps": [
        ref(
            "/proc/pid/maps",
            "https://man7.org/linux/man-pages/man5/proc_pid_maps.5.html",
            "系统手册",
            "观察内存映射、so 装载区间和匿名段。",
        ),
        ref(
            "/proc/pid/map_files",
            "https://man7.org/linux/man-pages/man5/proc_pid_map_files.5.html",
            "系统手册",
            "用于把映射区间反查到具体文件。",
        ),
        ref(
            "getauxval(3)",
            "https://man7.org/linux/man-pages/man3/getauxval.3.html",
            "系统手册",
            "适合补 auxv、平台能力和 ELF 辅助向量的读取。",
        ),
    ],
    "frida": [
        ref(
            "Frida for Android",
            "https://frida.re/docs/android/",
            "官方文档",
            "先看 Android 侧部署、注入和启动方式。",
        ),
        ref(
            "Frida JavaScript API",
            "https://frida.re/docs/javascript-api/",
            "官方文档",
            "读 hook、interceptor、memory API 时可随时回查。",
        ),
        ref(
            "frida-trace",
            "https://frida.re/docs/frida-trace/",
            "官方文档",
            "适合快速做函数级实验和观察。",
        ),
        ref(
            "Stalker",
            "https://frida.re/docs/stalker/",
            "官方文档",
            "用于动态执行流跟踪和热点路径分析。",
        ),
    ],
    "xposed": [
        ref(
            "Xposed API Reference",
            "https://api.xposed.info/reference/packages.html",
            "项目文档",
            "先把 Xposed 的公开 API 能力边界看清楚。",
        ),
        ref(
            "IXposedHookZygoteInit",
            "https://api.xposed.info/reference/de/robv/android/xposed/IXposedHookZygoteInit.html",
            "项目文档",
            "读 Zygote 注入时重点回看这个入口接口。",
        ),
        ref(
            "XposedBridge",
            "https://github.com/rovo89/XposedBridge",
            "项目源码",
            "适合对照 Method Hook 的桥接实现。",
        ),
    ],
    "lsposed": [
        ref(
            "LSPosed Wiki",
            "https://github.com/LSPosed/LSPosed/wiki",
            "项目文档",
            "先看 LSPosed 的架构、兼容性和模块能力。",
        ),
        ref(
            "LSPosed Repository",
            "https://github.com/LSPosed/LSPosed",
            "项目源码",
            "源码入口用来观察框架演进与兼容层。",
        ),
        ref(
            "LSPosed Native Hook",
            "https://github.com/LSPosed/LSPosed/wiki/Native-Hook",
            "项目文档",
            "补 native hook 扩展与检测面。",
        ),
        ref(
            "LSPlant",
            "https://github.com/LSPosed/LSPlant",
            "项目源码",
            "Method Hook 和 ArtMethod 分析时很有用。",
        ),
    ],
    "zygisk": [
        ref(
            "Magisk Guides",
            "https://topjohnwu.github.io/Magisk/guides.html",
            "项目文档",
            "先看 Magisk 模块体系、挂载与运行时机制。",
        ),
        ref(
            "Magisk Repository",
            "https://github.com/topjohnwu/Magisk",
            "项目源码",
            "适合追 Zygisk 在 Magisk 工程中的注入链。",
        ),
        ref(
            "Zygisk Module Sample",
            "https://github.com/topjohnwu/zygisk-module-sample",
            "示例项目",
            "模块开发日可直接对照最小可运行样例。",
        ),
    ],
    "riru": [
        ref(
            "Riru Repository",
            "https://github.com/RikkaApps/Riru",
            "项目源码",
            "用于比较 Zygisk 之前的 Zygote 注入路线。",
        ),
        ref(
            "LSPosed Wiki",
            "https://github.com/LSPosed/LSPosed/wiki",
            "项目文档",
            "可补 LSPosed/Riru 生态里的兼容思路。",
        ),
    ],
    "system_properties": [
        ref(
            "Add System Properties",
            "https://source.android.com/docs/core/architecture/configuration/add-system-properties",
            "官方文档",
            "理解系统属性的定义、作用域和访问路径。",
        ),
        ref(
            "Android init README",
            "https://android.googlesource.com/platform/system/core/+/master/init/README.md",
            "源码说明",
            "看 property service、属性触发器和 rc 关系。",
        ),
    ],
    "framework": [
        ref(
            "SystemServer.java",
            "https://android.googlesource.com/platform/frameworks/base/+/master/services/java/com/android/server/SystemServer.java",
            "源码入口",
            "框架服务、系统服务和 hook 点分析时常用入口。",
        ),
        ref(
            "Binder Overview",
            "https://source.android.com/docs/core/architecture/ipc/binder-overview",
            "官方文档",
            "理解 Framework Hook 与系统服务边界时很好用。",
        ),
    ],
    "hal": [
        ref(
            "Android HAL Overview",
            "https://source.android.com/docs/core/architecture/hal",
            "官方文档",
            "先把 framework、HAL、vendor 边界理清。",
        ),
        ref(
            "Sensors HAL 2.0",
            "https://source.android.com/docs/core/interaction/sensors/sensors-hal2",
            "官方文档",
            "传感器与改机识别场景里可重点参考。",
        ),
    ],
    "virtualization": [
        ref(
            "Android Virtualization",
            "https://source.android.com/docs/core/virtualization",
            "官方文档",
            "建立 Android 虚拟化与隔离能力的整体认知。",
        ),
        ref(
            "Microdroid",
            "https://source.android.com/docs/core/virtualization/microdroid",
            "官方文档",
            "看轻量虚拟机与 guest payload 模型。",
        ),
        ref(
            "Virtualization Security",
            "https://source.android.com/docs/core/virtualization/security",
            "官方文档",
            "适合切到蓝队视角看隔离与攻击面。",
        ),
    ],
    "emulator": [
        ref(
            "Android Emulator",
            "https://developer.android.com/studio/run/emulator",
            "官方文档",
            "理解官方模拟器能力边界与运行方式。",
        ),
        ref(
            "Managing AVDs",
            "https://developer.android.com/studio/run/managing-avds",
            "官方文档",
            "用于配置、管理和复现实验环境。",
        ),
        ref(
            "Emulator Command Line",
            "https://developer.android.com/studio/run/emulator-commandline",
            "官方文档",
            "适合自动化实验与参数级观察。",
        ),
    ],
    "unidbg": [
        ref(
            "unidbg",
            "https://github.com/zhkl0228/unidbg",
            "项目源码",
            "模拟执行环境分析时直接看仓库与示例代码。",
        ),
        ref(
            "Android Emulator",
            "https://developer.android.com/studio/run/emulator",
            "官方文档",
            "用于和真实模拟器能力做对比。",
        ),
    ],
    "integrity": [
        ref(
            "Play Integrity API Setup",
            "https://developer.android.com/google/play/integrity/setup",
            "官方文档",
            "从平台能力角度理解环境与完整性检测。",
        ),
        ref(
            "Play Integrity Native Setup",
            "https://developer.android.com/google/play/integrity/native-setup",
            "官方文档",
            "native 检测或 SDK 接入场景下优先看这个。",
        ),
        ref(
            "Play Integrity Remediation",
            "https://developer.android.com/google/play/integrity/remediation",
            "官方文档",
            "设计策略闭环、处置和回退时可参考。",
        ),
    ],
    "kernel": [
        ref(
            "Kernel Security Documentation",
            "https://docs.kernel.org/security/index.html",
            "官方文档",
            "从 Linux 内核安全能力总览切入。",
        ),
        ref(
            "Kernel Self-Protection",
            "https://docs.kernel.org/security/self-protection.html",
            "官方文档",
            "理解现代内核保护机制和攻击面对抗。",
        ),
        ref(
            "Linux Security Module Userspace API",
            "https://docs.kernel.org/userspace-api/lsm.html",
            "官方文档",
            "看 LSM 抽象层与 Android SELinux 的连接点。",
        ),
    ],
    "proc_sysfs": [
        ref(
            "proc Filesystem",
            "https://docs.kernel.org/6.12/filesystems/proc.html",
            "官方文档",
            "用于梳理 /proc 能暴露的进程与系统状态信息。",
        ),
        ref(
            "sysfs",
            "https://docs.kernel.org/filesystems/sysfs.html",
            "官方文档",
            "理解设备、驱动、kobject 的用户态暴露面。",
        ),
    ],
    "kernel_debug": [
        ref(
            "Kernel Debugging with GDB",
            "https://docs.kernel.org/6.1/dev-tools/gdb-kernel-debugging.html",
            "官方文档",
            "看内核调试的基本套路和符号准备方式。",
        ),
        ref(
            "Kprobes",
            "https://docs.kernel.org/6.7/trace/kprobes.html",
            "官方文档",
            "适合动态插桩、调试和事件观测。",
        ),
        ref(
            "Tracepoints",
            "https://docs.kernel.org/trace/tracepoints.html",
            "官方文档",
            "补齐 trace 视角下的可观测点设计。",
        ),
    ],
    "kernel_security": [
        ref(
            "Module Signing",
            "https://docs.kernel.org/admin-guide/module-signing.html",
            "官方文档",
            "理解模块签名、加载限制和完整性边界。",
        ),
        ref(
            "Kernel Security Documentation",
            "https://docs.kernel.org/security/index.html",
            "官方文档",
            "内核攻击面与保护机制总入口。",
        ),
    ],
    "research_virtualization": [
        ref(
            "Mascara: Integrity Protection of Android Applications in an Untrusted Environment",
            "https://arxiv.org/abs/2010.10639",
            "研究论文",
            "虚拟化与不可信执行环境分析时可作为学术对照。",
        ),
    ],
    "research_emulator": [
        ref(
            "Proteus: Virtual Device Reconstruction for Android Environment Fingerprinting and Anti-Debugging Circumvention",
            "https://seclab.bu.edu/papers/proteus-raid2018.pdf",
            "研究论文",
            "模拟器与环境指纹识别场景的经典论文。",
        ),
        ref(
            "Morpheus: Automatically Generating Heuristics to Detect Android Emulators",
            "https://sefcom.asu.edu/publications/morpheus-acsac2014.pdf",
            "研究论文",
            "适合补环境检测与对抗的研究视角。",
        ),
    ],
    "research_detection": [
        ref(
            "Andro-profiler",
            "https://arxiv.org/abs/1606.01403",
            "研究论文",
            "适合参考行为建模、特征抽取和检测体系设计。",
        ),
        ref(
            "Dexteroid",
            "https://arxiv.org/abs/1506.05217",
            "研究论文",
            "用于补静态/语义分析如何服务检测设计。",
        ),
    ],
}


PHASE_REFERENCE_KEYS = {
    1: ["boot_chain", "init", "zygote", "binder", "art"],
    2: ["elf", "linker", "native_hook"],
    3: ["frida", "xposed", "lsposed", "zygisk"],
    4: ["virtualization", "integrity", "research_virtualization", "research_emulator"],
    5: ["kernel", "selinux", "verified_boot", "proc_sysfs"],
    6: ["integrity", "research_detection", "research_emulator"],
}


def normalize_line(raw: str) -> str:
    line = raw.replace("\u00a0", " ")
    line = line.replace("‒", "-").replace("–", "-").replace("—", "-")
    line = line.replace("“", '"').replace("”", '"')
    line = re.sub(r"\s+", " ", line).strip()
    return line


def parse_source() -> list[dict]:
    lines = [normalize_line(line) for line in SOURCE_PATH.read_text(encoding="utf-8").splitlines()]
    phases: list[dict] = []
    current_phase = None
    current_week = None
    current_day = None
    collect_goals = False
    collect_deliverables = False

    phase_re = re.compile(r"^Phase\s+(\d+)（第\s*([0-9\-]+)\s*周）(.+)$")
    week_re = re.compile(r"^Week\s+(\d+)：(.+)$")
    day_re = re.compile(r"^Day\s+(\d+)：(.+)$")

    for line in lines:
        if not line:
            continue
        if line.startswith("--- PAGE "):
            continue
        if line in {"作者：[人生导师]", "使用方式：完成一项就在 [ ] 中打 x → [x]", "✨", "详细任务规划"}:
            continue
        if line.startswith("安卓底层改机分析蓝队"):
            continue
        if line.startswith("🎯"):
            collect_goals = True
            collect_deliverables = False
            continue
        if line.startswith("✅"):
            collect_goals = False
            collect_deliverables = True
            current_day = None
            continue

        phase_match = phase_re.match(line)
        if phase_match:
            number = int(phase_match.group(1))
            title = PHASE_TITLE_FIXES.get(number, phase_match.group(3).rstrip(" ·"))
            current_phase = {
                "number": number,
                "week_range": phase_match.group(2),
                "title": title,
                "goals": [],
                "deliverables": [],
                "weeks": [],
            }
            phases.append(current_phase)
            current_week = None
            current_day = None
            collect_goals = False
            collect_deliverables = False
            continue

        week_match = week_re.match(line)
        if week_match:
            current_week = {
                "number": int(week_match.group(1)),
                "title": week_match.group(2),
                "days": [],
            }
            current_phase["weeks"].append(current_week)
            current_day = None
            collect_goals = False
            collect_deliverables = False
            continue

        day_match = day_re.match(line)
        if day_match:
            current_day = {
                "number": int(day_match.group(1)),
                "title": day_match.group(2),
                "tasks": [],
            }
            current_week["days"].append(current_day)
            collect_goals = False
            collect_deliverables = False
            continue

        if line.startswith("后续行动建议：") or line.startswith("祝你求职顺利"):
            collect_goals = False
            collect_deliverables = False
            current_day = None
            continue

        if collect_goals and current_phase is not None:
            current_phase["goals"].append(line)
            continue

        if collect_deliverables and current_phase is not None:
            if line.startswith("后续行动建议") or line.startswith("祝你求职顺利"):
                continue
            current_phase["deliverables"].append(line)
            continue

        if current_day is not None:
            current_day["tasks"].append(line)

    return phases


def apply_manual_fixes(phases: list[dict]) -> None:
    day_index: dict[int, dict] = {}
    week_index: dict[int, dict] = {}

    for phase in phases:
        for week in phase["weeks"]:
            week_index[week["number"]] = week
            for day in week["days"]:
                day_index[day["number"]] = day

    for day_number, override in DAY_OVERRIDES.items():
        if day_number in day_index:
            day_index[day_number]["title"] = override["title"]
            day_index[day_number]["tasks"] = override["tasks"]
            continue

        if day_number == 67:
            week_index[10]["days"].append(
                {
                    "number": 67,
                    "title": override["title"],
                    "tasks": override["tasks"],
                }
            )

    for phase in phases:
        for week in phase["weeks"]:
            week["days"] = sorted(week["days"], key=lambda item: item["number"])


def collapse_grouped_items(items: list[str]) -> list[str]:
    leading_verbs = (
        "阅读",
        "理解",
        "分析",
        "编写",
        "使用",
        "输出",
        "绘制",
        "记录",
        "整理",
        "思考",
        "实验",
        "对比",
        "安装",
        "掌握",
        "建立",
        "区分",
        "切换",
        "设计",
        "模拟",
        "撰写",
        "定位",
        "跟读",
        "学习",
        "测试",
        "归档",
        "收集",
        "更新",
        "不看",
        "回答",
        "制作",
        "运行",
        "下载",
        "理解",
    )
    merged: list[str] = []
    index = 0

    while index < len(items):
        item = items[index]
        if item.endswith(("：", ":")):
            children = []
            look_ahead = index + 1
            while look_ahead < len(items):
                candidate = items[look_ahead]
                if candidate.endswith(("：", ":")) or candidate.startswith(leading_verbs):
                    break
                children.append(candidate)
                look_ahead += 1

            if children:
                merged.append(f"{item} {' / '.join(children)}")
                index = look_ahead
                continue

        merged.append(item)
        index += 1

    return merged


def collapse_label_items(items: list[str]) -> list[str]:
    merged: list[str] = []
    index = 0
    while index < len(items):
        item = items[index]
        if item.endswith(("：", ":")) and index + 1 < len(items):
            merged.append(f"{item} {items[index + 1]}")
            index += 2
            continue
        merged.append(item)
        index += 1
    return merged


def unique_keep_order(items: list[str]) -> list[str]:
    seen = set()
    result = []
    for item in items:
        normalized = item.strip()
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        result.append(normalized)
    return result


def top_counts(values: list[str], limit: int = 4) -> list[dict]:
    counter = Counter(values)
    return [{"label": label, "count": count} for label, count in counter.most_common(limit)]


def unique_reference_entries(items: list[dict[str, str]], limit: int = 6) -> list[dict[str, str]]:
    seen = set()
    result = []
    for item in items:
        url = item["url"].strip()
        if not url or url in seen:
            continue
        seen.add(url)
        result.append(item)
        if len(result) >= limit:
            break
    return result


def joined_day_text(day: dict) -> str:
    return f"{day['title']} {' '.join(day['tasks'])} {' '.join(day.get('tags', []))}"


def infer_reference_keys(day: dict) -> list[str]:
    joined = joined_day_text(day)
    keys: list[str] = []

    def add(*bundle_keys: str) -> None:
        for bundle_key in bundle_keys:
            if bundle_key not in keys:
                keys.append(bundle_key)

    if any(token in joined for token in ("启动", "Boot", "整体启动认知", "全流程整合")):
        add("boot_chain")
    if "init" in joined:
        add("init")
    if "Zygote" in joined:
        add("zygote")
    if "SystemServer" in joined:
        add("system_server", "zygote")
    if any(token in joined for token in ("AVB", "verity", "完整性")):
        add("verified_boot")
    if "Binder" in joined:
        add("binder")
    if "SELinux" in joined:
        add("selinux")
    if any(token in joined for token in ("ART", "解释器", "JIT", "AOT")):
        add("art")
    if any(token in joined for token in ("dex", "Dex", "oat", "vdex")):
        add("dex", "art")
    if "JNI" in joined:
        add("jni", "art")
    if "ELF" in joined:
        add("elf")
    if any(token in joined for token in ("linker", "so 加载", "动态链接", "重定位")):
        add("linker", "elf")
    if any(token in joined for token in ("Hook", "hook", "ARM64", "汇编", "Inline", "PLT/GOT", "Symbol Hook")):
        add("native_hook")
    if "ptrace" in joined:
        add("ptrace")
    if any(token in joined for token in ("maps", "auxv")):
        add("proc_maps")
    if "Frida" in joined:
        add("frida")
    if "Xposed" in joined:
        add("xposed")
    if "LSPosed" in joined:
        add("lsposed")
    if any(token in joined for token in ("Zygisk", "Magisk")):
        add("zygisk")
    if "Riru" in joined:
        add("riru")
    if any(token in joined for token in ("改机", "build.prop", "属性篡改")):
        add("system_properties")
    if any(token in joined for token in ("Framework Hook", "系统服务")):
        add("framework")
    if any(token in joined for token in ("HAL", "传感器")):
        add("hal")
    if any(token in joined for token in ("虚拟化", "云手机", "VMOS")):
        add("virtualization", "research_virtualization")
    if any(token in joined for token in ("模拟执行环境", "unidbg")):
        add("unidbg")
    if any(token in joined for token in ("模拟器", "行为一致性", "环境一致性", "PoC", "评分模型", "检测", "防护", "灰度", "误杀", "稳定性")):
        add("integrity")
    if any(token in joined for token in ("Kernel", "内核", "系统调用")):
        add("kernel")
    if any(token in joined for token in ("procfs", "sysfs")):
        add("proc_sysfs", "kernel")
    if any(token in joined for token in ("调试", "Kprobe", "kprobe", "trace")):
        add("kernel_debug")
    if any(token in joined for token in ("模块", "启动完整性攻击面", "绕过技术")) and day["phase_number"] == 5:
        add("kernel_security", "verified_boot")

    if day["phase_number"] == 4:
        add("research_emulator")
    if day["phase_number"] == 6:
        add("research_detection")

    add(*PHASE_REFERENCE_KEYS[day["phase_number"]])
    return keys


def build_references(day: dict) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    for key in infer_reference_keys(day):
        entries.extend(REFERENCE_BUNDLES.get(key, []))
    return unique_reference_entries(entries, limit=6)


def topic_watchpoint(day: dict) -> str:
    joined = joined_day_text(day)
    if any(token in joined for token in ("启动", "init", "Zygote", "SystemServer")):
        return "重点盯启动边界：bootloader -> kernel -> init -> zygote -> system_server，每一层都要记启动入口、权限边界和可观测日志。"
    if any(token in joined for token in ("ART", "dex", "JNI", "JIT", "AOT")):
        return "重点盯运行时边界：ClassLoader、DexFile、ArtMethod、JNI 交界和执行模式切换。"
    if any(token in joined for token in ("ELF", "linker", "Hook", "ARM64", "ptrace", "maps")):
        return "重点盯 native 视角的装载点、符号解析点、代码改写点和可见痕迹。"
    if any(token in joined for token in ("Frida", "Xposed", "LSPosed", "Zygisk", "Riru", "Magisk")):
        return "重点盯注入链、Hook 粒度、宿主进程、生命周期以及对抗检测的落点。"
    if any(token in joined for token in ("改机", "虚拟化", "VMOS", "云手机", "unidbg", "一致性")):
        return "重点盯环境一致性，不要只看单一指纹，至少从属性、硬件、行为和 Binder 交叉验证。"
    if any(token in joined for token in ("Kernel", "内核", "SELinux", "完整性", "AVB", "verity")):
        return "重点盯可信边界、策略加载点、完整性校验链和可被绕过的薄弱环节。"
    return "重点盯它在系统里的位置、关键对象、攻击面和蓝队可落地的检测锚点。"


def blue_team_watchpoint(day: dict) -> str:
    mode = day["mode"]
    if mode == "实验实现":
        return "实验不是为了跑通就结束，而是要回答：攻击者改动了什么、蓝队能观察到什么、哪些证据最稳定。"
    if mode == "源码分析":
        return "读源码时持续补一句：这个节点被篡改后，蓝队最先能从哪里发现异常。"
    if mode == "图谱整理":
        return "画图时把攻击面、检测点、版本差异三类信息同时放进去，不做只适合展示的空图。"
    if mode == "表达与输出":
        return "输出时优先复述已验证事实，把推测与结论明确分开，避免形成错误知识资产。"
    if mode == "复盘输出":
        return "复盘时要把『看过』和『能解释』分开，凡是解释不顺的点都要回到证据链。"
    return "今天的结论至少要同时回答原理、攻击面和检测面三个维度。"


def build_learning_focus(day: dict, references: list[dict[str, str]]) -> list[str]:
    focus = [
        f"先用 5 分钟回答「{day['title']} 在 Phase {day['phase_number']} / Week {day['week_number']} 主线中的位置是什么」。",
        topic_watchpoint(day),
        blue_team_watchpoint(day),
    ]
    if references:
        focus.append(f"今天优先啃透参考资料前两项：{references[0]['title']}" + (f"、{references[1]['title']}" if len(references) > 1 else "") + "。")
    return focus[:4]


def build_preflight(day: dict, references: list[dict[str, str]]) -> list[str]:
    prep = [
        "先新建今日笔记页，固定使用「位置 / 原理 / 证据 / 检测点 / 问题清单」五栏模板。",
        f"快速浏览今日目标、核心问题和 PDF 原始任务，先圈出 3 个今天必须讲清的点：{day['title']}、{day['mode']}、本周主题。",
    ]

    if day["mode"] == "源码分析":
        prep.append("提前打开源码浏览器或本地代码库，准备好全文检索、调用链记录和路径回跳工具。")
    elif day["mode"] == "实验实现":
        prep.append("实验前先写成功标准，准备 adb / logcat / 样例代码 / 命令记录，且一次只改一个变量。")
    elif day["mode"] == "图谱整理":
        prep.append("开始画图前先决定图类型、图例和受众，避免一边画一边改结构。")
    elif day["mode"] == "表达与输出":
        prep.append("先确定输出对象是自己复盘、面试官还是团队评审，再决定表达深度。")
    elif day["mode"] == "复盘输出":
        prep.append("先闭卷复述，不要一开始就翻资料；卡住的点再回到源码、文档或实验记录补证据。")
    else:
        prep.append("准备一个最轻量的验证动作，哪怕只是源码定位、命令观察或结构图草绘，也不要纯阅读结束。")

    if references:
        prep.append(f"把参考资料中的前 2-3 个链接提前打开，建议按「{references[0]['title']}」 -> " + (f"「{references[1]['title']}」" if len(references) > 1 else "源码/实验资料") + " 的顺序推进。")
    return prep[:4]


def build_execution_steps(day: dict, references: list[dict[str, str]]) -> list[dict[str, list[str]]]:
    materials = day["outline"]["materials"][:3]
    practice = day["outline"]["practice"][:3]
    outputs = day["outline"]["output"][:3]
    reference_titles = [item["title"] for item in references[:3]]

    common_tail = {
        "title": "5. 输出闭环",
        "items": [
            outputs[0] if outputs else "把今天的结论沉淀成结构化笔记或图表。",
            "输出物中必须明确写出：原理主线、攻击面、检测锚点、版本差异或实验结论。",
            "最后用 5-10 分钟脱稿复述一遍，检查自己是不是真的能讲出来。",
        ],
    }

    if day["mode"] == "源码分析":
        return [
            {
                "title": "1. 建立调用链坐标",
                "items": [
                    f"先写下「{day['title']}」位于哪一层、入口文件可能在哪里、和前后一天内容如何相连。",
                    day["core_questions"][0],
                    "画一版非常粗的调用链草图，只要能标出入口、关键对象和跨层边界即可。",
                ],
            },
            {
                "title": "2. 锁定入口并精读主线",
                "items": [
                    materials[0] if materials else "优先从官方说明和源码入口开始，不要横向发散。",
                    f"按参考资料顺序推进：{' -> '.join(reference_titles) if reference_titles else '官方文档 -> 源码入口 -> 代码注释'}。",
                    "只抓入口函数、关键状态变化、关键对象和可观测日志，不做无效泛读。",
                ],
            },
            {
                "title": "3. 做最小验证",
                "items": [
                    practice[0] if practice else "至少做一次源码定位或日志验证，确认理解不是停留在文字层。",
                    "边读边记下可被 hook、篡改或绕过的位置，以及蓝队可记录的检测锚点。",
                    "如果遇到版本差异，直接记录差异点，不要试图一次性补全所有版本。",
                ],
            },
            {
                "title": "4. 转成蓝队视角",
                "items": [
                    "写出这条链里最值得监控的 2-3 个节点，并解释为什么它们稳定。",
                    "补一句：攻击者如果要绕过，最可能修改哪一层、修改后的代价是什么。",
                    "把源码路径、关键类/函数、对象关系整理成一页结构化笔记。",
                ],
            },
            common_tail,
        ]

    if day["mode"] == "实验实现":
        return [
            {
                "title": "1. 定义实验闭环",
                "items": [
                    f"先写实验目标：今天想通过「{day['title']}」证明什么现象或机制。",
                    day["core_questions"][0],
                    "明确成功标准：你要观察日志、内存、文件、调用栈、返回值还是界面现象。",
                ],
            },
            {
                "title": "2. 搭建环境并控制变量",
                "items": [
                    practice[0] if practice else "先准备最小实验环境和样例，不要上来就搭复杂工程。",
                    "记录设备、系统版本、架构、root 状态和关键配置，避免实验结果无法复现。",
                    "一次只改一个变量，失败时优先保留原始日志，不要边跑边清空证据。",
                ],
            },
            {
                "title": "3. 跑实验并留证据",
                "items": [
                    practice[1] if len(practice) > 1 else "运行实验时同步记录命令、输入和关键输出。",
                    "至少保存一份截图、日志、控制台输出或代码 diff，证明结果真实存在。",
                    "如果结果和预期不一致，先解释偏差，再决定是否继续追更深的问题。",
                ],
            },
            {
                "title": "4. 分析结果并抽象检测点",
                "items": [
                    "把成功现象和失败现象都写出来，分别解释原因。",
                    "总结实验对应的攻击面、检测面和版本风险，不要只写『实验成功』。",
                    "补一句：如果把今天的实验做成蓝队能力，线上最难的稳定性问题是什么。",
                ],
            },
            common_tail,
        ]

    if day["mode"] == "图谱整理":
        return [
            {
                "title": "1. 先列节点与关系",
                "items": [
                    f"先把「{day['title']}」相关的对象、阶段、接口和边界列成清单，再决定画图。",
                    day["core_questions"][0],
                    "定义图例：什么表示攻击面，什么表示检测点，什么表示版本差异。",
                ],
            },
            {
                "title": "2. 选对图的表达结构",
                "items": [
                    "流程主线用流程图，时序关系用时序图，能力对比用表格，分类层级用思维导图。",
                    materials[0] if materials else "回看本周资料和前几天笔记，避免图里出现脱节节点。",
                    "不要一开始追求美观，先保证逻辑顺序和信息密度正确。",
                ],
            },
            {
                "title": "3. 把蓝队信息画进去",
                "items": [
                    practice[0] if practice else "把关键攻击面、检测点和证据路径压进图里。",
                    "同类节点统一颜色和命名，避免图做完后自己都不能快速复述。",
                    "如果存在版本差异，直接在节点旁边标注，不要藏在图外说明里。",
                ],
            },
            {
                "title": "4. 用图复述并修正",
                "items": [
                    "拿图脱稿讲一遍，如果讲不顺，说明图的顺序或信息层级有问题。",
                    "确认这张图能服务后续面试、手册或检测设计，而不是只适合今天展示。",
                    "补图注：这张图解决什么问题、适合在哪个场景复用。",
                ],
            },
            common_tail,
        ]

    if day["mode"] == "表达与输出":
        return [
            {
                "title": "1. 先定义受众和目标",
                "items": [
                    "确定今天的输出是写给面试官、团队评审还是未来的自己。",
                    day["core_questions"][0],
                    "按『背景 -> 原理 -> 攻击面/检测点 -> 实验或案例 -> 结论』建立五段式骨架。",
                ],
            },
            {
                "title": "2. 回收前置素材",
                "items": [
                    outputs[0] if outputs else "先把前几天的图、表、代码和实验记录集中到一个位置。",
                    f"优先引用今天参考资料里的关键事实：{'、'.join(reference_titles) if reference_titles else '官方文档与源码'}。",
                    "对每个结论标注证据来源，避免写成无根据的经验判断。",
                ],
            },
            {
                "title": "3. 组装输出主线",
                "items": [
                    "先写结构，再填内容；不要一边写正文一边思考顺序。",
                    "每个段落只传达一个关键信息，并尽量附一个图、表、例子或数据。",
                    "如果是面试题准备，优先整理 3 分钟版和 10 分钟版两套答案。",
                ],
            },
            {
                "title": "4. 做一次模拟讲解",
                "items": [
                    "按最终读者视角通读或讲解一遍，删除无法支撑的推测。",
                    "检查术语是否准确，特别是系统层级、Hook 点和完整性机制的表述。",
                    "把最能体现你能力的 3 个结论高亮出来，方便后续简历和面试复用。",
                ],
            },
            common_tail,
        ]

    if day["mode"] == "复盘输出":
        return [
            {
                "title": "1. 先闭卷复述",
                "items": [
                    f"不看资料，先把「{day['title']}」涉及的主线、术语和结论讲一遍。",
                    day["core_questions"][0],
                    "把卡壳点单独列出来，后续只回查这些点，避免无效重读。",
                ],
            },
            {
                "title": "2. 回查证据链",
                "items": [
                    materials[0] if materials else "回看本周官方文档、源码路径和实验记录，优先补最关键的缺口。",
                    f"重点回查参考资料：{'、'.join(reference_titles) if reference_titles else '官方文档与源码入口'}。",
                    "确认每个重要结论都能找到对应的源码、日志、论文或实验支撑。",
                ],
            },
            {
                "title": "3. 做一轮聚合整理",
                "items": [
                    outputs[0] if outputs else "把本周最值得保留的图、表、代码和问答聚合成一份目录。",
                    "明确写出：本周最强理解、最薄弱理解、下一周需要补的前置知识。",
                    "删除重复笔记和低价值摘抄，只保留能复用的内容。",
                ],
            },
            {
                "title": "4. 转成可复用资产",
                "items": [
                    "把本周内容压成一页周总结、一张关键图和一组高频问答。",
                    "如果某个点还讲不明白，就不要写成『已掌握』，而是标注回炉。",
                    "给下一周留一个明确的衔接问题，保证学习链不断。",
                ],
            },
            common_tail,
        ]

    return [
        {
            "title": "1. 建立知识坐标",
            "items": [
                f"先写下「{day['title']}」位于系统哪一层、解决什么问题、和本周主线怎么连接。",
                day["core_questions"][0],
                "浏览今日任务后先圈定 3 个关键词，防止阅读时失焦。",
            ],
        },
        {
            "title": "2. 精读权威资料",
            "items": [
                materials[0] if materials else "先从官方文档或源码入口读起，再补辅助资料。",
                f"按顺序查看参考资料：{' -> '.join(reference_titles) if reference_titles else '官方文档 -> 源码/实验 -> 笔记'}。",
                "每读完一段，马上记下输入、输出、边界和关键对象。",
            ],
        },
        {
            "title": "3. 做一次验证动作",
            "items": [
                practice[0] if practice else "至少做一次源码定位、命令观察、日志分析或轻量实验。",
                "验证动作要留下证据，不接受『看懂了』但没有任何记录。",
                "如果发现和预期不一致，先记录现象，不急着给结论。",
            ],
        },
        {
            "title": "4. 切到蓝队视角",
            "items": [
                "写出今天内容里最值得记录的攻击面、检测点和版本差异。",
                "补一句：攻击者最可能绕过哪里，蓝队为什么还要选这个点做检测。",
                "把今天的知识放回阶段目标里，确认它服务哪一类能力建设。",
            ],
        },
        common_tail,
    ]


def build_pitfalls(day: dict) -> list[str]:
    pitfalls = [
        "不要只摘抄名词和结论，必须留下源码路径、命令输出、图表或实验日志中的至少一种证据。",
        "不要一上来就横向扩展太多资料，先把今天主线吃透，再补周边知识。",
    ]

    if day["mode"] == "源码分析":
        pitfalls.append("不要把源码分析做成全文漫游，主线之外的分支只做标记，不要深挖。")
        pitfalls.append("不要只记函数名，必须记住它们之间的调用顺序和状态变化。")
    elif day["mode"] == "实验实现":
        pitfalls.append("不要同时修改多个变量，否则实验现象无法归因。")
        pitfalls.append("实验失败也要归档，失败路径往往比成功路径更接近真实对抗场景。")
    elif day["mode"] == "图谱整理":
        pitfalls.append("不要先追求美观再追逻辑，图不支持复述就没有价值。")
    elif day["mode"] == "表达与输出":
        pitfalls.append("不要把未经验证的推测写成结论，输出物最终会成为你的长期知识资产。")
    elif day["mode"] == "复盘输出":
        pitfalls.append("不要一边翻资料一边假装复盘，先闭卷暴露薄弱点才有意义。")

    if any(tag in day["tags"] for tag in ("蓝队检测", "完整性", "SELinux")):
        pitfalls.append("不要只记攻击技巧，必须同时写出蓝队可落地的观测点、误报风险和稳定性边界。")

    return pitfalls[:5]


def build_deliverable_spec(day: dict) -> list[str]:
    base = [
        "至少产出一份结构化记录，且必须包含：今日主题、核心原理、证据链、检测点、未解决问题。",
        "目录里至少保留一个可以复用的成果：图、表、脚本、代码片段、实验截图或问答草稿。",
    ]

    if day["mode"] == "源码分析":
        base.append("输出一页调用链笔记，标出入口文件、关键类/函数、跨层边界和可疑篡改点。")
    elif day["mode"] == "实验实现":
        base.append("输出最小实验说明，写清环境、步骤、命令、日志、结果和失败情况。")
    elif day["mode"] == "图谱整理":
        base.append("输出一张可复述的图或对比表，并附 3 句图注解释它解决的问题。")
    elif day["mode"] == "表达与输出":
        base.append("输出一版可讲可写的成品，至少包含 3 分钟口述版或一页文档版。")
    elif day["mode"] == "复盘输出":
        base.append("输出一份复盘清单，明确『已掌握 / 待补证据 / 下阶段补课』三类状态。")
    else:
        base.append("输出一页概念说明，至少写清位置、边界、输入输出和蓝队视角下的重要性。")

    return base[:3]


def template_text(name: str) -> str:
    return (TEMPLATES_DIR / name).read_text(encoding="utf-8")


def render_index_template() -> str:
    return template_text("index.html").replace("{{INLINE_TAILWIND_THEME}}", template_text("styles.css"))


def day_mode(title: str, tasks: list[str]) -> str:
    joined = f"{title} {' '.join(tasks)}"
    if any(key in joined for key in ["总结", "复盘", "自测", "完成", "归档", "定稿", "整理", "庆祝"]):
        return "复盘输出"
    if any(key in joined for key in ["面试", "答题", "模拟", "简历", "手册", "文档撰写"]):
        return "表达与输出"
    experiment_markers = ["实验", "编写", "手写", "模块开发", "PoC", "脚本", "评分引擎", "切换 SELinux 模式", "安装并配置"]
    if any(key in title for key in ["实验", "手写", "模块开发", "PoC"]) or any(
        task.startswith(("编写", "实验", "使用", "测试", "运行")) or any(marker in task for marker in experiment_markers)
        for task in tasks
    ):
        return "实验实现"
    if any(key in joined for key in ["图", "导图", "表", "架构", "全景图", "流程图"]):
        return "图谱整理"
    if any(key in title for key in ["认知", "总览", "概述", "基础", "关系", "分类"]):
        return "概念学习"
    if any(key in joined for key in ["源码", "定位", "跟读", "原理", "机制", "分析", "注入链", "加载", "检测点", "工作模式", "架构演进"]):
        return "源码分析"
    return "概念学习"


def build_tags(day: dict) -> list[str]:
    joined = f"{day['title']} {' '.join(day['tasks'])}"
    tags: list[str] = [day["mode"]]

    keyword_pairs = [
        ("系统启动", "启动"),
        ("ART", "ART"),
        ("Hook", "Hook"),
        ("Frida", "Frida"),
        ("Xposed", "Xposed"),
        ("Zygisk", "Zygisk"),
        ("改机", "改机"),
        ("虚拟化", "虚拟化"),
        ("Kernel", "Kernel"),
        ("SELinux", "SELinux"),
        ("完整性", "完整性"),
        ("蓝队检测", "检测"),
        ("源码", "源码"),
        ("实验", "实验"),
        ("文档输出", "文档"),
    ]
    for tag, key in keyword_pairs:
        if key in joined and tag not in tags:
            tags.append(tag)

    return tags[:5]


def pick_lines(tasks: list[str], verbs: tuple[str, ...], limit: int) -> list[str]:
    results = []
    seen = set()
    for line in tasks:
        if any(line.startswith(verb) or verb in line for verb in verbs):
            if line not in seen:
                results.append(line)
                seen.add(line)
        if len(results) >= limit:
            break
    return results


def build_objectives(day: dict) -> list[str]:
    tasks = day["tasks"]
    objectives = pick_lines(
        tasks,
        (
            "理解",
            "阅读",
            "掌握",
            "分析",
            "建立",
            "区分",
            "收集",
            "定位",
            "设计",
            "编写",
            "绘制",
            "输出",
            "复述",
        ),
        3,
    )

    if len(objectives) < 3:
        fallbacks = {
            "概念学习": f"把「{day['title']}」放进本周主线，先建立位置感，再追细节。",
            "源码分析": f"沿着关键调用链拆解「{day['title']}」的入口、关键对象和可观测点。",
            "实验实现": f"围绕「{day['title']}」做最小可复现实验，留下脚本、日志或截图证据。",
            "图谱整理": f"把今天的知识沉淀成图、表、时序或对比结构，方便后续复盘。",
            "表达与输出": f"把已学内容转成可讲、可写、可面试回答的输出物。",
            "复盘输出": f"脱离资料复述本周关键知识，并把漏洞理解和模糊点补齐。",
        }
        objectives.append(fallbacks[day["mode"]])

    return objectives[:3]


def build_core_questions(day: dict) -> list[str]:
    title = day["title"]
    mode = day["mode"]
    if mode == "实验实现":
        return [
            f"{title} 的最小实验闭环是什么？",
            "如何证明实验结果来自目标机制而不是偶然现象？",
            "换 Android 版本、设备或架构后，最容易失效的点在哪里？",
        ]
    if mode == "源码分析":
        return [
            f"{title} 的关键调用链、核心对象或入口文件是什么？",
            "这条链路里哪几个节点最值得蓝队记录为检测锚点？",
            "如果攻击者要绕过或篡改，最可能动哪一层？",
        ]
    if mode == "复盘输出":
        return [
            f"不看资料，能否完整复述 {title} 的核心知识点？",
            "今天沉淀的图、表、代码或问答是否足够支撑后续复用？",
            "还有哪些点只停留在名词层面，需要回到源码或实验补证据？",
        ]
    if mode == "表达与输出":
        return [
            "如果把今天的内容讲给面试官，逻辑顺序应该怎么排？",
            "哪些结论必须用图、表、案例或数据支撑，不能只停留在口头描述？",
            "怎样把今天的输出转成简历、博客或技术手册中的可复用素材？",
        ]
    if mode == "图谱整理":
        return [
            f"{title} 最适合用哪种表达结构呈现：流程图、对比表、思维导图还是架构图？",
            "图中哪些节点必须体现攻击面、检测点和版本差异？",
            "这张图能否支持你后续脱稿复述？",
        ]
    return [
        f"{title} 在本周主线里的位置是什么？",
        "它解决了什么问题，又依赖哪些前置知识？",
        "从蓝队视角看，今天最值得记住的攻击面、特征或边界是什么？",
    ]


def build_study_path(day: dict) -> list[str]:
    title = day["title"]
    mode = day["mode"]
    if mode == "实验实现":
        return [
            f"先把「{title}」拆成最小闭环：输入、关键操作、可观察结果。",
            "编码前先写验证标准，明确你要看日志、内存、文件、调用栈还是返回值。",
            "实验过程中只改一个变量，记录成功路径、失败现象和版本差异。",
            "最后把代码、命令、日志和结论一起归档，避免日后只能记住结果忘记过程。",
        ]
    if mode == "源码分析":
        return [
            f"先用 10-15 分钟画出「{title}」的调用链草图，再开始读源码。",
            "只抓入口函数、关键结构体、关键状态变化和跨层边界，不做无效泛读。",
            "每读完一个链路节点，就补一个问题：这里能被改、被 hook、被检测吗？",
            "把今天读到的源码入口、对象关系和风险点沉淀成一页结构化笔记。",
        ]
    if mode == "图谱整理":
        return [
            "先列节点，再列关系，最后才画图；不要一上来就追求好看。",
            "统一图例、边界、颜色含义，让同一张图能承载攻击面、检测面和输出顺序。",
            "把今天的图谱做成可复述工具，而不是只做展示材料。",
            "图画完后再用它讲一遍，确认信息密度和顺序都能支撑口头输出。",
        ]
    if mode == "表达与输出":
        return [
            "先确定听众视角：自己复盘、面试官、团队评审或技术博客读者。",
            "把内容压缩为『背景 -> 原理 -> 攻击面/检测点 -> 实践结果 -> 结论』五段结构。",
            "优先讲你真正验证过的事实，避免把未实验的推测包装成结论。",
            "输出完成后做一次脱稿复述，检查逻辑是否清楚、术语是否准确。",
        ]
    if mode == "复盘输出":
        return [
            "先合上资料复述主线，再带着卡壳点回查源码、文档或实验记录。",
            "优先补齐最关键的图、表、代码、问答，不做低价值排版。",
            "把本周最强结论和最薄弱理解同时写出来，形成下一周的补课清单。",
            "复盘的目标不是重复，而是把零散知识压成可迁移的结构。",
        ]
    return [
        f"先回答「{title} 在系统里的位置是什么」，避免一开始就陷进局部实现。",
        "再把今天的概念和关键对象拆开，记住边界、输入、输出和依赖关系。",
        "至少做一次验证动作：命令观察、源码定位、结构图绘制或案例分析。",
        "最后形成一份可复用输出，确保今天的内容能服务后续实验、检测和面试表达。",
    ]


def build_outline(day: dict) -> dict[str, list[str]]:
    tasks = day["tasks"]
    read_lines = pick_lines(tasks, ("阅读", "理解", "定位", "跟读", "学习", "掌握", "下载", "收集", "分析"), 5)
    practice_lines = pick_lines(tasks, ("使用", "编写", "实验", "绘制", "记录", "测试", "制作", "实现", "切换"), 5)
    output_lines = pick_lines(tasks, ("输出", "绘制", "记录", "整理", "撰写", "回答", "制作", "归档", "更新"), 5)

    if not read_lines:
        read_lines = [f"围绕「{day['title']}」补一轮官方文档、源码入口或权威资料。"]  # pragma: no cover
    if not practice_lines:
        practice_lines = [f"为「{day['title']}」至少安排一次观察或验证动作，避免只停留在阅读。"]  # pragma: no cover
    if not output_lines:
        output_lines = [f"把今天的结论沉淀为图、表、代码说明或结构化笔记。"]  # pragma: no cover

    mindset = [
        f"把「{day['title']}」放回 Week {day['week_number']} 的主线中看，先抓它的位置。",
        f"结合 Phase {day['phase_number']} 的目标，优先记录边界、攻击面、检测点和版本差异。",
        "今天的学习必须留下证据链：源码入口、命令输出、实验日志、结构图或对比表。",
    ]
    return {
        "mindset": mindset,
        "materials": read_lines,
        "practice": practice_lines,
        "output": output_lines,
    }


def build_time_plan(day: dict) -> list[str]:
    mode = day["mode"]
    if mode == "实验实现":
        return [
            "20 分钟：回顾前置知识，写下实验目标和成功标准。",
            "90 分钟：编码、调试、跑样例，记录关键日志和异常分支。",
            "40 分钟：分析实验现象，定位版本差异和失败原因。",
            "30 分钟：补 README，保存代码、命令和截图。",
        ]
    if mode == "源码分析":
        return [
            "25 分钟：先画调用链草图，列出要抓的入口、对象和状态变化。",
            "85 分钟：集中读源码或文档，只追主线，不横向发散。",
            "35 分钟：把关键调用链、边界和检测点写成结构化笔记。",
            "25 分钟：复述今天的原理，确认不是『看懂了其实没讲明白』。",
        ]
    if mode == "图谱整理":
        return [
            "25 分钟：列清图中节点、边界、版本差异和图例规则。",
            "70 分钟：完成流程图、时序图、对比表或思维导图主体。",
            "35 分钟：检查图是否支持脱稿复述与后续复用。",
            "30 分钟：补图注、结论和下一步问题清单。",
        ]
    if mode == "表达与输出":
        return [
            "25 分钟：明确输出对象和表达顺序。",
            "75 分钟：撰写文档、问答、手册、项目描述或系统设计答案。",
            "35 分钟：口头演练或自测，修正逻辑断点。",
            "25 分钟：把可复用内容同步回总笔记、简历或手册目录。",
        ]
    if mode == "复盘输出":
        return [
            "30 分钟：合上资料复述主线，标出卡壳点。",
            "60 分钟：回查源码、文档、实验记录，补缺口。",
            "40 分钟：整理本周最重要的图、表、代码和结论。",
            "30 分钟：写周结/阶段结与下阶段问题清单。",
        ]
    return [
        "25 分钟：带着问题回顾昨天内容，建立今天的知识坐标。",
        "80 分钟：阅读文档或源码，抓关键概念与边界。",
        "35 分钟：做一次验证动作，避免纯阅读学习。",
        "30 分钟：整理笔记、图表或问题清单，形成闭环。",
    ]


def build_acceptance(day: dict) -> list[str]:
    checks = [
        f"能在 5-10 分钟内用自己的话讲清楚「{day['title']}」的核心原理。",
        "今天至少留下一个可复用成果：图、表、代码、脚本、流程说明或结构化笔记。",
        "能明确指出今天涉及的关键文件、命令、对象、攻击面或检测锚点。",
    ]
    if day["mode"] == "实验实现":
        checks.append("实验结果有可验证证据，如日志、输出、截图、命令结果或运行记录。")
    if day["mode"] in {"复盘输出", "表达与输出"}:
        checks.append("输出物已经过一次脱稿复述或模拟讲解，而不是只停留在书面整理。")
    return checks


def build_summary(phases: list[dict]) -> dict:
    days = []
    for phase in phases:
        phase["focus_hints"] = PHASE_FOCUS_HINTS[phase["number"]]
        phase["deliverables"] = collapse_label_items(phase["deliverables"])
        for week in phase["weeks"]:
            for day in week["days"]:
                day["tasks"] = collapse_grouped_items(day["tasks"])
                day["phase_number"] = phase["number"]
                day["phase_title"] = phase["title"]
                day["phase_goals"] = phase["goals"]
                day["phase_deliverables"] = phase["deliverables"]
                day["week_number"] = week["number"]
                day["week_title"] = week["title"]
                day["mode"] = day_mode(day["title"], day["tasks"])
                day["tags"] = build_tags(day)
                day["objectives"] = build_objectives(day)
                day["core_questions"] = build_core_questions(day)
                day["study_path"] = build_study_path(day)
                day["outline"] = build_outline(day)
                day["time_plan"] = build_time_plan(day)
                day["acceptance"] = build_acceptance(day)
                day["references"] = build_references(day)
                day["learning_focus"] = build_learning_focus(day, day["references"])
                day["preflight"] = build_preflight(day, day["references"])
                day["execution_steps"] = build_execution_steps(day, day["references"])
                day["pitfalls"] = build_pitfalls(day)
                day["deliverable_spec"] = build_deliverable_spec(day)
                day["folder"] = f"day{day['number']}"
                days.append(day)

    days.sort(key=lambda item: item["number"])
    for index, day in enumerate(days):
        next_day = days[index + 1] if index + 1 < len(days) else None
        day["next_step"] = (
            f"明天进入 Day {next_day['number']} · {next_day['title']}，今天的笔记至少保留关键图、命令、问题清单与结论。"
            if next_day
            else "今天是最后一天，把总手册、简历、图表、代码和阶段归档全部归口整理。"
        )

    if len(days) != 168:
        raise SystemExit(f"解析后的天数不正确，当前为 {len(days)} 天。")

    weeks = []
    for phase in phases:
        phase_days = []
        phase_modes = []
        phase_tags = []
        phase_outputs = []
        phase_focus = []
        phase_practice = []

        for week in phase["weeks"]:
            week_days = week["days"]
            week["phase_number"] = phase["number"]
            week["phase_title"] = phase["title"]
            week["folder"] = f"weeks/week{week['number']:02d}"
            week["start_day"] = week_days[0]["number"]
            week["end_day"] = week_days[-1]["number"]
            week["days_count"] = len(week_days)
            week["day_numbers"] = [day["number"] for day in week_days]
            week["day_links"] = [
                {
                    "number": day["number"],
                    "title": day["title"],
                    "folder": day["folder"],
                    "mode": day["mode"],
                }
                for day in week_days
            ]
            week["focus_points"] = unique_keep_order(
                [day["objectives"][0] for day in week_days if day["objectives"]]
                + [day["core_questions"][0] for day in week_days if day["core_questions"]]
            )[:6]
            week["practice_points"] = unique_keep_order(
                [item for day in week_days for item in day["outline"]["practice"]]
            )[:6]
            week["output_targets"] = unique_keep_order(
                [item for day in week_days for item in day["outline"]["output"]]
                + [task for day in week_days for task in day["tasks"] if any(task.startswith(prefix) for prefix in ("输出", "绘制", "制作", "撰写", "整理", "回答", "归档", "更新"))]
            )[:8]
            week["tag_highlights"] = unique_keep_order(
                [
                    tag
                    for day in week_days
                    for tag in day["tags"]
                    if tag not in {"概念学习", "源码分析", "实验实现", "图谱整理", "表达与输出", "复盘输出"}
                ]
            )[:6]
            week["mode_breakdown"] = top_counts([day["mode"] for day in week_days], 6)
            week["summary"] = f"Week {week['number']} 聚焦 {week['title']}，覆盖 Day {week['start_day']} 到 Day {week['end_day']}。"
            week["checkpoints"] = [
                f"能串讲 Day {week['start_day']}-Day {week['end_day']} 的知识主线，并指出关键边界。",
                "本周至少形成一项结构化输出：流程图、对比表、脚本、代码或系统笔记。",
                f"能把本周内容接回 Phase {phase['number']} 的阶段目标，而不是孤立记忆知识点。",
            ]

            weeks.append(week)
            phase_days.extend(week_days)
            phase_modes.extend(day["mode"] for day in week_days)
            phase_tags.extend(week["tag_highlights"])
            phase_outputs.extend(week["output_targets"])
            phase_focus.extend(week["focus_points"])
            phase_practice.extend(week["practice_points"])

        phase["folder"] = f"phases/phase{phase['number']:02d}"
        phase["start_day"] = phase_days[0]["number"]
        phase["end_day"] = phase_days[-1]["number"]
        phase["days_count"] = len(phase_days)
        phase["weeks_count"] = len(phase["weeks"])
        phase["week_numbers"] = [week["number"] for week in phase["weeks"]]
        phase["week_links"] = [
            {
                "number": week["number"],
                "title": week["title"],
                "folder": week["folder"],
                "start_day": week["start_day"],
                "end_day": week["end_day"],
            }
            for week in phase["weeks"]
        ]
        phase["summary_points"] = unique_keep_order(phase["goals"] + phase["focus_hints"] + phase_focus)[:8]
        phase["practice_points"] = unique_keep_order(phase_practice)[:8]
        phase["output_targets"] = unique_keep_order(phase["deliverables"] + phase_outputs)[:10]
        phase["tag_highlights"] = unique_keep_order(phase_tags)[:8]
        phase["mode_breakdown"] = top_counts(phase_modes, 6)
        phase["summary"] = f"Phase {phase['number']} 覆盖 Week {phase['week_range']}，从 Day {phase['start_day']} 到 Day {phase['end_day']}。"
        phase["checkpoints"] = [
            f"能完整复述 Phase {phase['number']} 的核心链路、攻击面和检测思路。",
            "阶段关键图表、代码、脚本和长文笔记已经沉淀并可复用。",
            "能把阶段内容转换成面试表达、设计说明或个人技术手册素材。",
        ]

    return {
        "meta": {
            "title": "安卓底层改机分析蓝队 · 168 天系统学习计划",
            "source_pdf": str(Path("/mnt/c/Users/Wendi/Desktop/安卓底层改机分析蓝队 · 半年系统学习路线.pdf")),
            "description": "基于原始 PDF 规划，扩展为可执行的 day1-day168、week1-week24、phase1-phase6 学习体系与本地 HTML 教学页。",
            "phases": len(phases),
            "weeks": len(weeks),
            "days": len(days),
            "recommended_daily_hours": "3-4 小时",
            "weekly_rhythm": "前 5 天学习与实验，第 6 天图谱/综合，第 7 天总结复盘",
            "storage_key": "android-blue-team-progress-v1",
        },
        "global_method": [
            "每天先回答位置，再回答原理，最后回答如何验证与如何检测。",
            "阅读和实验必须成对出现：没有验证动作的知识很难迁移到实战。",
            "所有阶段都要留下图、表、代码、问答四类产物，后期才能顺利转成手册和简历项目。",
            "每周至少做一次脱稿复述，及时发现『以为懂了』但其实表达不清的知识点。",
        ],
        "phases": phases,
        "weeks": weeks,
        "days": days,
    }


def render_day_readme(day: dict) -> str:
    def bullets(items: list[str]) -> str:
        return "\n".join(f"- {item}" for item in items)

    def execution_steps(items: list[dict[str, list[str]]]) -> str:
        blocks = []
        for item in items:
            blocks.append(f"#### {item['title']}")
            blocks.append(bullets(item["items"]))
            blocks.append("")
        return "\n".join(blocks).strip()

    def references(items: list[dict[str, str]]) -> str:
        return "\n".join(
            f"1. [{item['title']}]({item['url']}) · {item['type']} · {item['note']}"
            for item in items
        )

    return (
        f"# Day {day['number']} · {day['title']}\n\n"
        "## 定位\n"
        f"- 阶段：Phase {day['phase_number']} · {day['phase_title']}\n"
        f"- 周次：Week {day['week_number']} · {day['week_title']}\n"
        f"- 学习类型：{day['mode']}\n"
        f"- 目录：`{day['folder']}`\n\n"
        "## 今日目标\n"
        f"{bullets(day['objectives'])}\n\n"
        "## 核心问题\n"
        f"{bullets(day['core_questions'])}\n\n"
        "## PDF 原始任务\n"
        f"{bullets(day['tasks'])}\n\n"
        "## 学习思路\n"
        f"{bullets(day['study_path'])}\n\n"
        "## 详细大纲\n"
        "### 1. 学习视角\n"
        f"{bullets(day['outline']['mindset'])}\n\n"
        "### 2. 资料抓手\n"
        f"{bullets(day['outline']['materials'])}\n\n"
        "### 3. 动手验证\n"
        f"{bullets(day['outline']['practice'])}\n\n"
        "### 4. 输出沉淀\n"
        f"{bullets(day['outline']['output'])}\n\n"
        "## 时间分配建议\n"
        f"{bullets(day['time_plan'])}\n\n"
        "## 验收标准\n"
        f"{bullets(day['acceptance'])}\n\n"
        "## 完整学习内容\n"
        "### 1. 学习重点\n"
        f"{bullets(day['learning_focus'])}\n\n"
        "### 2. 开始前准备\n"
        f"{bullets(day['preflight'])}\n\n"
        "### 3. 执行步骤\n"
        f"{execution_steps(day['execution_steps'])}\n\n"
        "### 4. 常见误区\n"
        f"{bullets(day['pitfalls'])}\n\n"
        "### 5. 今日交付物\n"
        f"{bullets(day['deliverable_spec'])}\n\n"
        "## 阶段产出对齐\n"
        f"{bullets(day['phase_deliverables'][:5])}\n\n"
        "## 参考资料\n"
        f"{references(day['references'])}\n\n"
        "## 明日衔接\n"
        f"- {day['next_step']}\n"
    )


def render_week_readme(week: dict) -> str:
    def bullets(items: list[str]) -> str:
        return "\n".join(f"- {item}" for item in items)

    schedule = "\n".join(
        f"- Day {day['number']} · {day['title']} · {day['mode']}"
        for day in week["day_links"]
    )

    return (
        f"# Week {week['number']} · {week['title']}\n\n"
        "## 范围\n"
        f"- 阶段：Phase {week['phase_number']} · {week['phase_title']}\n"
        f"- 覆盖天数：Day {week['start_day']} - Day {week['end_day']}\n"
        f"- 目录：`{week['folder']}`\n\n"
        "## 本周主线\n"
        f"{bullets(week['focus_points'])}\n\n"
        "## 每日安排\n"
        f"{schedule}\n\n"
        "## 动手与验证\n"
        f"{bullets(week['practice_points'])}\n\n"
        "## 输出目标\n"
        f"{bullets(week['output_targets'])}\n\n"
        "## 验收重点\n"
        f"{bullets(week['checkpoints'])}\n"
    )


def render_phase_readme(phase: dict) -> str:
    def bullets(items: list[str]) -> str:
        return "\n".join(f"- {item}" for item in items)

    week_lines = "\n".join(
        f"- Week {week['number']} · {week['title']} · Day {week['start_day']}-{week['end_day']}"
        for week in phase["week_links"]
    )

    return (
        f"# Phase {phase['number']} · {phase['title']}\n\n"
        "## 范围\n"
        f"- 周次：Week {phase['week_range']}\n"
        f"- 覆盖天数：Day {phase['start_day']} - Day {phase['end_day']}\n"
        f"- 目录：`{phase['folder']}`\n\n"
        "## 阶段目标\n"
        f"{bullets(phase['summary_points'])}\n\n"
        "## 周结构\n"
        f"{week_lines}\n\n"
        "## 阶段实践重点\n"
        f"{bullets(phase['practice_points'])}\n\n"
        "## 阶段产出\n"
        f"{bullets(phase['output_targets'])}\n\n"
        "## 阶段验收\n"
        f"{bullets(phase['checkpoints'])}\n"
    )


def render_root_readme(data: dict) -> str:
    phase_lines = []
    for phase in data["phases"]:
        phase_lines.append(f"### Phase {phase['number']} · {phase['title']}")
        phase_lines.extend(f"- {item}" for item in phase["focus_hints"])
        phase_lines.extend(f"- 阶段产出：{item}" for item in phase["deliverables"][:3])
        phase_lines.append("")

    return (
        "# 安卓底层改机分析蓝队 · 168 天学习计划\n\n"
        "基于原始 PDF《安卓底层改机分析蓝队 · 半年系统学习路线》扩展生成，输出了按天、按周、按阶段三层学习目录，以及带本地 SQLite 进度与备注记录的 HTML 教学页。\n\n"
        "## 使用方式\n\n"
        "- 启动本地服务：运行 `python3 server.py`\n"
        f"- 浏览总览：打开 `http://127.0.0.1:8000/{HTML_PATH.name}`\n"
        "- 按天学习：进入 `day1` 到 `day168` 目录查看当天 `README.md`\n"
        "- 按周复盘：进入 `weeks/week01` 到 `weeks/week24` 查看周汇总\n"
        "- 按阶段复盘：进入 `phases/phase01` 到 `phases/phase06` 查看阶段汇总\n"
        "- 重新生成：运行 `python3 scripts/generate_study_plan.py`\n\n"
        "## 本地进度服务\n\n"
        "- 服务文件：`server.py`\n"
        "- 存储方式：SQLite，默认数据库文件位于 `~/.learnAndroidKernel/study-progress.sqlite3`\n"
        "- 服务能力：保存学习进度与每日 Markdown 备注\n"
        "- 访问方式：必须通过本地服务打开网页，不要直接使用 `file://` 打开 `index.html`\n\n"
        "## 推荐学习节奏\n\n"
        f"- 日学习时长：{data['meta']['recommended_daily_hours']}\n"
        f"- 周节奏：{data['meta']['weekly_rhythm']}\n"
        "- 固定闭环：位置 -> 原理 -> 验证 -> 输出\n"
        "- 固定产物：图、表、代码、问答\n\n"
        "## 总学习方法\n\n"
        f"{chr(10).join(f'- {item}' for item in data['global_method'])}\n\n"
        "## 阶段总览\n\n"
        f"{chr(10).join(phase_lines).strip()}\n"
    )


def render_styles() -> str:
    return """
:root {
  --bg: #f5efe4;
  --panel: rgba(255, 253, 248, 0.88);
  --panel-strong: #fffdfa;
  --ink: #1b2a34;
  --muted: #586a72;
  --line: rgba(27, 42, 52, 0.12);
  --accent: #0f766e;
  --accent-soft: rgba(15, 118, 110, 0.12);
  --accent-strong: #b45309;
  --accent-strong-soft: rgba(180, 83, 9, 0.12);
  --shadow: 0 24px 60px rgba(29, 45, 54, 0.10);
  --radius-xl: 28px;
  --radius-lg: 20px;
  --radius-md: 14px;
  --max-width: 1440px;
}

* {
  box-sizing: border-box;
}

html {
  scroll-behavior: smooth;
}

body {
  margin: 0;
  color: var(--ink);
  font-family: "Avenir Next", "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", sans-serif;
  background:
    radial-gradient(circle at top left, rgba(15, 118, 110, 0.18), transparent 30%),
    radial-gradient(circle at top right, rgba(180, 83, 9, 0.12), transparent 26%),
    linear-gradient(180deg, #f9f3e8 0%, #f5efe4 50%, #f2ecdf 100%);
  min-height: 100vh;
}

body::before {
  content: "";
  position: fixed;
  inset: 0;
  pointer-events: none;
  background-image:
    linear-gradient(rgba(27, 42, 52, 0.04) 1px, transparent 1px),
    linear-gradient(90deg, rgba(27, 42, 52, 0.04) 1px, transparent 1px);
  background-size: 28px 28px;
  mask-image: linear-gradient(180deg, rgba(0, 0, 0, 0.28), transparent 70%);
}

a {
  color: inherit;
}

.shell {
  width: min(var(--max-width), calc(100vw - 32px));
  margin: 0 auto;
  padding: 24px 0 56px;
}

.hero,
.controls,
.content {
  position: relative;
  z-index: 1;
}

.hero {
  display: grid;
  grid-template-columns: 1.3fr 0.9fr;
  gap: 20px;
  margin-bottom: 20px;
}

.hero-main,
.hero-side,
.controls,
.day-list,
.day-detail {
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow);
  backdrop-filter: blur(12px);
}

.hero-main {
  padding: 28px;
}

.eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.72);
  color: var(--muted);
  border: 1px solid rgba(27, 42, 52, 0.10);
  font-size: 13px;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.eyebrow::before {
  content: "";
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--accent);
}

h1 {
  margin: 18px 0 12px;
  font-size: clamp(32px, 5vw, 56px);
  line-height: 1.02;
  letter-spacing: -0.04em;
}

.hero-copy {
  max-width: 760px;
  margin: 0 0 22px;
  color: var(--muted);
  font-size: 17px;
  line-height: 1.7;
}

.method-grid,
.stat-grid,
.phase-strip {
  display: grid;
  gap: 14px;
}

.method-grid {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.method-card,
.stat-card,
.phase-card,
.detail-card,
.mini-card {
  background: var(--panel-strong);
  border: 1px solid rgba(27, 42, 52, 0.08);
  border-radius: var(--radius-lg);
}

.method-card {
  padding: 16px 18px;
}

.method-card strong {
  display: block;
  margin-bottom: 8px;
  font-size: 15px;
}

.method-card p {
  margin: 0;
  color: var(--muted);
  line-height: 1.6;
  font-size: 14px;
}

.hero-side {
  padding: 24px;
}

.stat-grid {
  grid-template-columns: repeat(2, minmax(0, 1fr));
  margin-bottom: 16px;
}

.stat-card {
  padding: 18px;
}

.stat-card .label {
  display: block;
  color: var(--muted);
  font-size: 13px;
  margin-bottom: 8px;
}

.stat-card .value {
  display: block;
  font-size: 32px;
  font-weight: 700;
  letter-spacing: -0.04em;
}

.phase-strip {
  grid-template-columns: 1fr;
}

.phase-card {
  padding: 16px 18px;
  cursor: pointer;
  transition: transform 180ms ease, border-color 180ms ease, box-shadow 180ms ease;
}

.phase-card:hover,
.phase-card.is-active {
  transform: translateY(-2px);
  border-color: rgba(15, 118, 110, 0.35);
  box-shadow: 0 12px 30px rgba(15, 118, 110, 0.12);
}

.phase-card .phase-index {
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--muted);
}

.phase-card h3 {
  margin: 8px 0 6px;
  font-size: 18px;
}

.phase-card p {
  margin: 0;
  color: var(--muted);
  font-size: 14px;
  line-height: 1.6;
}

.controls {
  display: grid;
  grid-template-columns: 1.2fr 0.9fr 0.8fr;
  gap: 16px;
  padding: 18px 20px;
  margin-bottom: 20px;
}

.control-group label {
  display: block;
  margin-bottom: 8px;
  font-size: 13px;
  color: var(--muted);
}

.search-input,
.week-select {
  width: 100%;
  border: 1px solid rgba(27, 42, 52, 0.12);
  background: rgba(255, 255, 255, 0.88);
  border-radius: 14px;
  padding: 14px 16px;
  font: inherit;
  color: var(--ink);
  outline: none;
}

.search-input:focus,
.week-select:focus,
.phase-chip:focus-visible,
.day-button:focus-visible,
.phase-card:focus-visible {
  outline: 2px solid rgba(15, 118, 110, 0.25);
  outline-offset: 2px;
}

.phase-filters {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.phase-chip {
  border: 1px solid rgba(27, 42, 52, 0.12);
  background: rgba(255, 255, 255, 0.84);
  color: var(--ink);
  border-radius: 999px;
  padding: 10px 14px;
  cursor: pointer;
  font: inherit;
  transition: all 160ms ease;
}

.phase-chip.is-active {
  background: var(--accent);
  color: #f4faf9;
  border-color: var(--accent);
}

.content {
  display: grid;
  grid-template-columns: minmax(320px, 380px) minmax(0, 1fr);
  gap: 20px;
  background: transparent;
  border: none;
  box-shadow: none;
}

.day-list,
.day-detail {
  padding: 20px;
}

.panel-heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 16px;
}

.panel-heading h2 {
  margin: 0;
  font-size: 20px;
  letter-spacing: -0.03em;
}

.panel-heading p {
  margin: 6px 0 0;
  color: var(--muted);
  font-size: 14px;
}

.results-count {
  min-width: 62px;
  padding: 10px 12px;
  text-align: center;
  border-radius: 14px;
  background: var(--accent-soft);
  color: var(--accent);
  font-weight: 700;
}

.day-scroll {
  display: grid;
  gap: 10px;
  max-height: calc(100vh - 280px);
  overflow: auto;
  padding-right: 4px;
}

.day-button {
  width: 100%;
  text-align: left;
  border: 1px solid rgba(27, 42, 52, 0.08);
  background: var(--panel-strong);
  border-radius: 18px;
  padding: 14px 15px;
  cursor: pointer;
  transition: transform 160ms ease, border-color 160ms ease, box-shadow 160ms ease;
}

.day-button:hover,
.day-button.is-active {
  transform: translateY(-1px);
  border-color: rgba(15, 118, 110, 0.28);
  box-shadow: 0 12px 24px rgba(15, 118, 110, 0.10);
}

.day-button .day-top {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: center;
  margin-bottom: 10px;
}

.day-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 58px;
  padding: 8px 10px;
  border-radius: 999px;
  background: var(--accent-soft);
  color: var(--accent);
  font-weight: 700;
}

.day-button h3 {
  margin: 0 0 8px;
  font-size: 17px;
}

.day-meta,
.chip-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.day-meta span,
.chip {
  padding: 6px 10px;
  border-radius: 999px;
  background: rgba(27, 42, 52, 0.06);
  color: var(--muted);
  font-size: 12px;
}

.chip.is-accent {
  background: var(--accent-soft);
  color: var(--accent);
}

.chip.is-warm {
  background: var(--accent-strong-soft);
  color: var(--accent-strong);
}

.day-detail {
  display: grid;
  gap: 16px;
  align-content: start;
}

.detail-header {
  display: grid;
  grid-template-columns: 1.1fr 0.9fr;
  gap: 16px;
}

.detail-card {
  padding: 20px;
}

.detail-card h3,
.detail-card h4 {
  margin: 0 0 12px;
  font-size: 18px;
}

.detail-card p {
  margin: 0;
  color: var(--muted);
  line-height: 1.7;
}

.detail-card ul,
.detail-card ol {
  margin: 0;
  padding-left: 18px;
  color: var(--muted);
  line-height: 1.75;
}

.detail-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}

.detail-card.full {
  grid-column: 1 / -1;
}

.detail-header .title-line {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 14px;
}

.detail-header .day-large {
  font-size: 14px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--muted);
}

.detail-header h2 {
  margin: 0 0 12px;
  font-size: clamp(28px, 4vw, 42px);
  line-height: 1.06;
  letter-spacing: -0.05em;
}

.detail-header .summary {
  color: var(--muted);
  line-height: 1.75;
  font-size: 15px;
}

.detail-header .quick-facts {
  display: grid;
  gap: 10px;
}

.quick-fact {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  padding: 12px 14px;
  border-radius: 16px;
  background: rgba(27, 42, 52, 0.04);
}

.quick-fact span {
  color: var(--muted);
}

.quick-fact strong {
  text-align: right;
  font-size: 14px;
}

.outline-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.mini-card {
  padding: 16px;
}

.mini-card h4 {
  font-size: 15px;
}

.empty-state {
  padding: 20px;
  border-radius: 20px;
  background: var(--panel-strong);
  border: 1px dashed rgba(27, 42, 52, 0.18);
  color: var(--muted);
  line-height: 1.7;
}

.footer-note {
  margin-top: 14px;
  color: var(--muted);
  font-size: 13px;
}

@media (max-width: 1120px) {
  .hero,
  .controls,
  .content,
  .detail-header,
  .detail-grid,
  .outline-grid,
  .method-grid {
    grid-template-columns: 1fr;
  }

  .day-scroll {
    max-height: none;
  }
}

@media (max-width: 720px) {
  .shell {
    width: min(100vw, calc(100vw - 20px));
    padding-top: 12px;
  }

  .hero-main,
  .hero-side,
  .controls,
  .day-list,
  .day-detail {
    padding: 18px;
    border-radius: 22px;
  }

  h1 {
    font-size: 34px;
  }
}

@media (prefers-reduced-motion: reduce) {
  html {
    scroll-behavior: auto;
  }

  *,
  *::before,
  *::after {
    transition: none !important;
    animation: none !important;
  }
}
""".strip() + "\n"


def render_app_js() -> str:
    return """
const plan = window.STUDY_PLAN;

const state = {
  search: "",
  phase: "all",
  week: "all",
  activeDay: 1,
};

const els = {
  phaseStrip: document.querySelector("[data-phase-strip]"),
  phaseFilters: document.querySelector("[data-phase-filters]"),
  weekSelect: document.querySelector("[data-week-select]"),
  searchInput: document.querySelector("[data-search-input]"),
  resultCount: document.querySelector("[data-result-count]"),
  dayList: document.querySelector("[data-day-list]"),
  dayDetail: document.querySelector("[data-day-detail]"),
  statDays: document.querySelector("[data-stat-days]"),
  statWeeks: document.querySelector("[data-stat-weeks]"),
  statPhases: document.querySelector("[data-stat-phases]"),
  statHours: document.querySelector("[data-stat-hours]"),
};

function escapeHtml(value) {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function renderStats() {
  els.statDays.textContent = plan.meta.days;
  els.statWeeks.textContent = plan.meta.weeks;
  els.statPhases.textContent = plan.meta.phases;
  els.statHours.textContent = plan.meta.recommended_daily_hours;
}

function renderPhaseStrip() {
  els.phaseStrip.innerHTML = plan.phases
    .map((phase) => `
      <button class="phase-card ${String(state.phase) === String(phase.number) ? "is-active" : ""}" data-phase-card="${phase.number}">
        <div class="phase-index">Phase ${phase.number}</div>
        <h3>${escapeHtml(phase.title)}</h3>
        <p>${escapeHtml(phase.focus_hints[0])}</p>
      </button>
    `)
    .join("");

  els.phaseStrip.querySelectorAll("[data-phase-card]").forEach((button) => {
    button.addEventListener("click", () => {
      state.phase = button.dataset.phaseCard;
      state.week = "all";
      renderWeekOptions();
      ensureActiveVisible();
      render();
    });
  });
}

function renderPhaseFilters() {
  const items = [{ number: "all", title: "全部阶段" }, ...plan.phases];
  els.phaseFilters.innerHTML = items
    .map((phase) => `
      <button class="phase-chip ${String(state.phase) === String(phase.number) ? "is-active" : ""}" data-phase-filter="${phase.number}">
        ${phase.number === "all" ? "全部阶段" : `Phase ${phase.number}`}
      </button>
    `)
    .join("");

  els.phaseFilters.querySelectorAll("[data-phase-filter]").forEach((button) => {
    button.addEventListener("click", () => {
      state.phase = button.dataset.phaseFilter;
      state.week = "all";
      renderWeekOptions();
      ensureActiveVisible();
      render();
    });
  });
}

function renderWeekOptions() {
  const weeks = plan.phases
    .filter((phase) => state.phase === "all" || String(phase.number) === String(state.phase))
    .flatMap((phase) => phase.weeks);

  const options = ['<option value="all">全部周次</option>']
    .concat(
      weeks.map((week) => `<option value="${week.number}" ${String(state.week) === String(week.number) ? "selected" : ""}>Week ${week.number} · ${escapeHtml(week.title)}</option>`)
    )
    .join("");

  els.weekSelect.innerHTML = options;
}

function matchesDay(day) {
  const searchPool = [
    day.title,
    day.week_title,
    day.phase_title,
    ...day.tags,
    ...day.tasks,
    ...day.core_questions,
  ]
    .join(" ")
    .toLowerCase();

  const matchesSearch = !state.search || searchPool.includes(state.search.toLowerCase());
  const matchesPhase = state.phase === "all" || String(day.phase_number) === String(state.phase);
  const matchesWeek = state.week === "all" || String(day.week_number) === String(state.week);
  return matchesSearch && matchesPhase && matchesWeek;
}

function filteredDays() {
  return plan.days.filter(matchesDay);
}

function ensureActiveVisible() {
  const days = filteredDays();
  if (!days.some((day) => day.number === state.activeDay)) {
    state.activeDay = days.length ? days[0].number : plan.days[0].number;
  }
}

function renderDayList(days) {
  els.resultCount.textContent = `${days.length} 天`;
  if (!days.length) {
    els.dayList.innerHTML = `<div class="empty-state">没有匹配的结果。可以尝试减少关键词，或者切回“全部阶段 / 全部周次”。</div>`;
    return;
  }

  els.dayList.innerHTML = days
    .map((day) => `
      <button class="day-button ${day.number === state.activeDay ? "is-active" : ""}" data-day-button="${day.number}">
        <div class="day-top">
          <span class="day-badge">Day ${day.number}</span>
          <span class="chip ${day.mode === "实验实现" ? "is-accent" : "is-warm"}">${escapeHtml(day.mode)}</span>
        </div>
        <h3>${escapeHtml(day.title)}</h3>
        <div class="day-meta">
          <span>Phase ${day.phase_number}</span>
          <span>Week ${day.week_number}</span>
          <span>${escapeHtml(day.week_title)}</span>
        </div>
      </button>
    `)
    .join("");

  els.dayList.querySelectorAll("[data-day-button]").forEach((button) => {
    button.addEventListener("click", () => {
      state.activeDay = Number(button.dataset.dayButton);
      render();
    });
  });
}

function renderList(items) {
  return `<ul>${items.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>`;
}

function renderDayDetail(day) {
  if (!day) {
    els.dayDetail.innerHTML = `<div class="empty-state">当前没有可展示的学习日。</div>`;
    return;
  }

  els.dayDetail.innerHTML = `
    <section class="detail-header">
      <article class="detail-card">
        <div class="title-line">
          <span class="day-large">Day ${day.number}</span>
          <div class="chip-row">
            ${day.tags.map((tag) => `<span class="chip ${tag === day.mode ? "is-accent" : ""}">${escapeHtml(tag)}</span>`).join("")}
          </div>
        </div>
        <h2>${escapeHtml(day.title)}</h2>
        <p class="summary">这一天属于 Phase ${day.phase_number} · ${escapeHtml(day.phase_title)} / Week ${day.week_number} · ${escapeHtml(day.week_title)}。建议先抓系统位置，再抓原理链路，最后做验证和输出。</p>
      </article>
      <aside class="detail-card">
        <div class="quick-facts">
          <div class="quick-fact"><span>目录</span><strong>${escapeHtml(day.folder)}</strong></div>
          <div class="quick-fact"><span>学习类型</span><strong>${escapeHtml(day.mode)}</strong></div>
          <div class="quick-fact"><span>阶段核心</span><strong>${escapeHtml(day.phase_goals[0] || day.phase_title)}</strong></div>
          <div class="quick-fact"><span>明日衔接</span><strong>${escapeHtml(day.next_step)}</strong></div>
        </div>
      </aside>
    </section>

    <section class="detail-grid">
      <article class="detail-card">
        <h3>今日目标</h3>
        ${renderList(day.objectives)}
      </article>
      <article class="detail-card">
        <h3>核心问题</h3>
        ${renderList(day.core_questions)}
      </article>
      <article class="detail-card full">
        <h3>PDF 原始任务</h3>
        ${renderList(day.tasks)}
      </article>
      <article class="detail-card full">
        <h3>学习思路</h3>
        <ol>${day.study_path.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ol>
      </article>
      <article class="detail-card full">
        <h3>详细大纲</h3>
        <div class="outline-grid">
          <section class="mini-card">
            <h4>学习视角</h4>
            ${renderList(day.outline.mindset)}
          </section>
          <section class="mini-card">
            <h4>资料抓手</h4>
            ${renderList(day.outline.materials)}
          </section>
          <section class="mini-card">
            <h4>动手验证</h4>
            ${renderList(day.outline.practice)}
          </section>
          <section class="mini-card">
            <h4>输出沉淀</h4>
            ${renderList(day.outline.output)}
          </section>
        </div>
      </article>
      <article class="detail-card">
        <h3>时间分配建议</h3>
        ${renderList(day.time_plan)}
      </article>
      <article class="detail-card">
        <h3>验收标准</h3>
        ${renderList(day.acceptance)}
      </article>
      <article class="detail-card">
        <h3>阶段终局产出</h3>
        ${renderList(day.phase_deliverables)}
      </article>
      <article class="detail-card">
        <h3>目录与文件</h3>
        <p>每天都生成了对应的学习目录。想看 Markdown 版本可以直接进入 <strong>${escapeHtml(day.folder)}</strong>。</p>
        <p class="footer-note"><a href="./${escapeHtml(day.folder)}/README.md">打开 ${escapeHtml(day.folder)}/README.md</a></p>
      </article>
    </section>
  `;
}

function render() {
  const days = filteredDays();
  ensureActiveVisible();
  renderPhaseStrip();
  renderPhaseFilters();
  renderDayList(days);
  renderDayDetail(plan.days.find((day) => day.number === state.activeDay));
}

els.searchInput.addEventListener("input", (event) => {
  state.search = event.target.value.trim();
  ensureActiveVisible();
  render();
});

els.weekSelect.addEventListener("change", (event) => {
  state.week = event.target.value;
  ensureActiveVisible();
  render();
});

renderStats();
renderWeekOptions();
render();
""".strip() + "\n"


def render_html() -> str:
    return """<!DOCTYPE html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Android 蓝队 168 天学习计划</title>
    <link rel="stylesheet" href="./assets/styles.css" />
  </head>
  <body>
    <main class="shell">
      <section class="hero">
        <article class="hero-main">
          <div class="eyebrow">Android Blue Team Roadmap</div>
          <h1>168 天，从系统底层走到蓝队检测设计</h1>
          <p class="hero-copy">
            这份页面基于原始 PDF 路线扩展而成，不只保留 Phase / Week / Day 的框架，还补上了每天的学习思路、详细大纲、输出要求和验收标准，方便你按日执行、按周复盘、按阶段产出。
          </p>
          <div class="method-grid">
            <article class="method-card">
              <strong>固定闭环</strong>
              <p>每天都按“位置 -> 原理 -> 验证 -> 输出”的顺序推进，避免只读不练、只练不沉淀。</p>
            </article>
            <article class="method-card">
              <strong>产物优先</strong>
              <p>所有阶段都要求留下图、表、代码、问答四类成果，为后续手册、简历和面试铺路。</p>
            </article>
            <article class="method-card">
              <strong>蓝队视角</strong>
              <p>不是只学攻击路径，还要持续追问检测锚点、绕过面和工程化防御策略。</p>
            </article>
            <article class="method-card">
              <strong>可直接执行</strong>
              <p>左侧按天筛选，右侧看详细内容；对应目录里还有 `day1` 到 `day168` 的 Markdown 文件。</p>
            </article>
          </div>
        </article>
        <aside class="hero-side">
          <div class="stat-grid">
            <article class="stat-card">
              <span class="label">学习天数</span>
              <span class="value" data-stat-days></span>
            </article>
            <article class="stat-card">
              <span class="label">周数</span>
              <span class="value" data-stat-weeks></span>
            </article>
            <article class="stat-card">
              <span class="label">阶段</span>
              <span class="value" data-stat-phases></span>
            </article>
            <article class="stat-card">
              <span class="label">建议投入</span>
              <span class="value" data-stat-hours></span>
            </article>
          </div>
          <div class="phase-strip" data-phase-strip></div>
        </aside>
      </section>

      <section class="controls">
        <div class="control-group">
          <label for="search">关键词检索</label>
          <input id="search" class="search-input" data-search-input type="search" placeholder="例如：Zygote、Hook、SELinux、改机、评分模型" />
        </div>
        <div class="control-group">
          <label>按阶段筛选</label>
          <div class="phase-filters" data-phase-filters></div>
        </div>
        <div class="control-group">
          <label for="week">按周筛选</label>
          <select id="week" class="week-select" data-week-select></select>
        </div>
      </section>

      <section class="content">
        <aside class="day-list">
          <div class="panel-heading">
            <div>
              <h2>按天推进</h2>
              <p>筛选后点击任意一天，查看当天详细学习设计。</p>
            </div>
            <div class="results-count" data-result-count></div>
          </div>
          <div class="day-scroll" data-day-list></div>
        </aside>

        <section class="day-detail" data-day-detail></section>
      </section>
    </main>
    <script src="./study-plan-data.js"></script>
    <script src="./assets/app.js"></script>
  </body>
</html>
"""


def write_outputs(data: dict) -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    WEEKS_DIR.mkdir(parents=True, exist_ok=True)
    PHASES_DIR.mkdir(parents=True, exist_ok=True)

    JSON_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    DATA_JS_PATH.write_text(
        "window.STUDY_PLAN = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )
    STYLES_PATH.write_text(template_text("styles.css"), encoding="utf-8")
    APP_JS_PATH.write_text(template_text("app.js"), encoding="utf-8")
    HTML_PATH.write_text(render_index_template(), encoding="utf-8")
    README_PATH.write_text(render_root_readme(data), encoding="utf-8")

    for day in data["days"]:
        folder = ROOT / day["folder"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "README.md").write_text(render_day_readme(day), encoding="utf-8")

    for week in data["weeks"]:
        folder = ROOT / week["folder"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "README.md").write_text(render_week_readme(week), encoding="utf-8")

    for phase in data["phases"]:
        folder = ROOT / phase["folder"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "README.md").write_text(render_phase_readme(phase), encoding="utf-8")


def main() -> None:
    phases = parse_source()
    apply_manual_fixes(phases)
    data = build_summary(phases)
    write_outputs(data)
    print(
        f"Generated {len(data['days'])} day folders, {len(data['weeks'])} week summaries, "
        f"{len(data['phases'])} phase summaries, and the HTML study console."
    )


if __name__ == "__main__":
    main()
