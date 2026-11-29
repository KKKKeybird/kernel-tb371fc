# TB371FC R8 整合维护与兼容修复

适用于联想小新 Pad Pro 12.7 2023（TB371FC，骁龙 870）本项目的 HyperOS 3 R8。需要 BakaSU / KernelSU。首次更新内核前，请确认能通过 USB 进入 Fastboot。

## 安装和更新

1. 在平板的「电池保护」里选择 **正常充满**。
2. 在 BakaSU 订阅中更新「TB371FC R8 整合维护与兼容修复」，或从 GitHub Release 下载整合模块 ZIP 后在 BakaSU 里直接覆盖安装。
3. 看安装结束时的提示，再决定要不要手动重启。

   | 安装提示 | 接下来怎么做 |
   | --- | --- |
   | `Automatic v5 kernel update queued` | 保持网络连接，等待自动下载、写入和重启。看到自动重启前，先不要自己重启。 |
   | `Verified v5 boot detected` | 内核已是 v5。安装完成后手动重启一次，使新版模块生效。 |

## 重启后确认

系统进入桌面后，打开 BakaSU，在模块卡片点 **执行** 一次。标题应显示已安装的模块版本。看到 `integrated=ready`，表示整合服务已就绪。

正式 PPS 起泵和 JEITA 修复由 v5 内核提供，插上支持 PPS（APDO）的充电器即可按设备条件协商。无需手动开启 PPS 实验。实际充电功率由充电器、电量、温度和保护策略决定。

**日常查状态只点一次。** 如果操作页显示 `已准备 rollback`，说明模块找到了旧 boot 备份。五分钟内再次点「执行」会确认回退内核。

## 更新失败怎么查

- **没有自动重启。** 先确认安装提示。设备已是 v5 时，手动重启即可。若已排队更新但一直没重启，请在反馈中附上 `/data/adb/tb371fc-integrated/kernel-auto/status` 与 `/data/adb/tb371fc-integrated/kernel-auto/status.log`。
- **重启后状态仍为空或显示 `degraded`。** 请附上 BakaSU 的安装结果、重启后「执行」页面，以及能读取到的 `/data/adb/tb371fc-integrated.log`。
- **确认自动更新失败，且设备仍在旧内核上。** 解决网络或错误提示后，可在操作页发起手动安装。只有看到 `已准备 install` 时才在五分钟内点第二次，确认写入。若提示 boot 哈希不在白名单，请提交反馈，保留当前 boot。
