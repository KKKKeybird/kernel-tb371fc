# 1.4.7

- 修正 NT36532 唤醒就绪判定和诊断模式异常退出。连续 12 帧 SPI 读取或校验失败会尝试重载固件，自动重载间隔至少 30 秒。
- `/proc/nvt_touch_diagnostics` 提供固定大小的状态和累计计数，可用 root 读取。新增的恢复摘要每分钟最多输出 3 条。
- 实机验证了正常启动、息屏唤醒、手指和笔尖输入。原故障未复现，自动坏帧恢复分支尚未实机验证。
- 保留 1.4.6 的 ramoops 崩溃留痕。已刷同一测试 boot 的设备只需安装模块并普通重启。

## 安装

1. 在「电池保护」选择 **正常充满**，通过 BakaSU 订阅更新。
2. 显示 `Automatic v5 touch recovery boot update queued` 时保持联网并等待自动重启。显示 `Verified v5 touch recovery boot detected` 时手动普通重启。

[完整安装与排查指南](https://github.com/KKKKeybird/kernel-tb371fc/blob/main/project-materials/modules/tb371fc_integrated/README.md)

# 1.4.6

- 修复内核崩溃留痕。沿用 v5 内核和 ramdisk，将 ramoops 迁到实测可跨暖复位保留的 2 MiB，并启用暖复位。
- TB371FC R8 实机在测试期间关闭 Qualcomm 下载模式，受控 panic 后经暖复位读回 `dmesg-ramoops-0` 和 `console-ramoops-0`，包括 panic 原因和调用栈。完全断电、固件直接复位等情形仍可能清除 RAM。发布版保留设备原有的下载模式和 panic 超时策略。
- 保留 1.4.5 的软重启修复。更新器校验目标内存范围、备份活动槽 boot，再校验写入结果。

## 安装与验收

1. 在「电池保护」选择 **正常充满**，用 BakaSU 订阅更新整合模块。
2. 显示 `Automatic v5 ramoops boot update queued` 时保持联网并等待自动重启。显示 `Verified v5 ramoops boot detected` 时，手动选择普通「重启」。首次更新期间请勿软重启。
3. 进入桌面后，模块的「执行」页应显示 **1.4.6** 和 `integrated=ready`。查状态只点一次，避免再次点击确认回退。
4. 遇到内核 panic 并自动重启后，可通过 root 读取 `/sys/fs/pstore/`，优先留存 `dmesg-ramoops-*` 和 `console-ramoops-*`。

[完整安装与排查指南](https://github.com/KKKKeybird/kernel-tb371fc/blob/main/project-materials/modules/tb371fc_integrated/README.md)

# 1.4.5

- 修复 BakaSU 软重启时，系统 APK 覆盖可能干扰包管理器扫描，导致商店版小米相册等应用消失的问题。补丁仅挂载在 Zygote 的命名空间，包管理器仍扫描原厂 APK。
- TB371FC R8 实机验证了 BakaSU 软重启。小米相册 4.3.1.22 保留原 APK 路径，重启前后 376 个应用包名一致，整合服务重新达到 `ready`。其他框架重启入口未实测。
- 此版用于防止再次丢失。此前已经被清理的应用需重新安装。

## 安装与验收

1. 在「电池保护」选择 **正常充满**，再用 BakaSU 订阅更新或覆盖安装整合模块。
2. **首次使用普通「重启」，别选「软重启」。** 安装提示 `Automatic v5 kernel update queued` 时保持联网，等待自动完整重启。显示 `Verified v5 boot detected` 时手动完整重启一次。
3. 进入桌面后，在 BakaSU 模块卡片点「执行」一次，确认显示 **1.4.5** 和 `integrated=ready`。如果出现 `已准备 rollback`，不要再次点击，除非确实要回退内核。

[完整安装与排查指南](https://github.com/KKKKeybird/kernel-tb371fc/blob/main/project-materials/modules/tb371fc_integrated/README.md)

# 1.4.4

- 移除早期 PPS 温度实验的手动入口与试验载荷，升级时仍可回退旧版遗留的临时挂载。
- 保留 v5 内核的正式充电修复。操作页从模块读取实际版本号。

## 安装与验收

1. 适用于本项目 TB371FC HyperOS 3 R8。先把「电池保护」切到 **正常充满**，然后在 BakaSU 更新或覆盖安装整合模块。
2. 安装提示 `Automatic v5 kernel update queued` 时，保持联网并等待自动重启；提示 `Verified v5 boot detected` 时，安装后手动重启一次。
3. 回到桌面后，在模块卡片点 **执行** 一次。确认标题为 **1.4.4**，且出现 `integrated=ready`。正式 PPS 修复随 v5 内核生效，无需启用额外实验。

**日常查看只点一次。** 如果显示 `已准备 rollback`，五分钟内再次点击会回退内核。

如果已排队但未自动重启，反馈时请附上 `/data/adb/tb371fc-integrated/kernel-auto/status.log`。如果重启后状态仍为空，附上安装结果和「执行」页面。遇到其他提示可查看完整说明。

[完整安装与排查指南](https://github.com/KKKKeybird/kernel-tb371fc/blob/main/project-materials/modules/tb371fc_integrated/README.md)

# 1.4.3

- 关闭打开 Droidspaces 时自动创建或重建 ROM 预装 ArchNiri 的行为。保留已有容器、Droidspaces 手动导入和 WPS 的按需初始化。
- 保留 v1.4.2 的 WPS 日志清理与轮转，以及原有 v5 内核更新流程。

# 1.4.2

- WPS 后端启动前对现有 CUPS 日志做一次清理，包括历史轮转文件，并启用每个日志文件约 1 MiB 的大小轮转。
- WPS 根文件系统重新初始化后会再次执行清理并恢复轮转设置。沿用 1.4.1 的 v5 内核和其他组件。

# 1.4.1

- 集成 v5 内核：修复 JEITA 将温度范围误用于表索引、混用 PPS 和 QC3 协议字段的问题。
- 保留 v4 的温度、FV/FCC、BMS 和停充请求回读修复，以及 1.3 的其他功能。
- 自动更新沿用整合包流程，支持原 R8 #24/#25、测试 v3 和已发布 v4，v5 直接跳过。
