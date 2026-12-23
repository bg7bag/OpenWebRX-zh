# OpenWebRX-zh

Simplified and Traditional Chinese localisation of [OpenWebRX+](https://github.com/luarvique/openwebrx) 1.2.134, by BG7BAG. OpenWebRX+ is maintained by Marat Fayzullin (KC1TXE), based on the original OpenWebRX. Original authorship and copyright are unchanged; licence remains GNU AGPL-3.0 (see `LICENSE.txt`).

简体中文汉化：BG7BAG

## 状态

汉化已完成，正在实机测试中。测试完成前，界面文字可能还有调整，欢迎提 issue 指正译法。

## 内容

- `zh-CN/` — 简体中文版改动文件（69 个文件，与上游 1.2.134 目录结构对应）
- `zh-TW/` — 繁体中文版改动文件，由简体版按台湾用词转换，未经人工校对
- `openwebrx-zh-CN-1.2.134.patch` — 简体中文补丁，可直接打到上游 1.2.134 源码上

汉化范围：主界面、登录、设置、地图、书签、服务、功能等界面文字，约 1,300 条，另含国家和地区名称表。USB、LSB、FT8、DMR、CW、APRS 等业余无线电通用缩写保留英文。代码注释、日志、专有名词未译。

## 安装步骤（简体中文）

前提：一台能跑 Docker 的 x86 或 ARM Linux 机器（Debian / Ubuntu 均可），一台 SDR 接收机（如 Airspy 系列、SDRplay 系列）。

1. 拉取上游源码并切到 1.2.134：
   ```bash
   git clone https://github.com/luarvique/openwebrx.git
   cd openwebrx
   git checkout 1.2.134
   ```
2. 打汉化补丁（在本仓库下载 patch 文件后）：
   ```bash
   git apply openwebrx-zh-CN-1.2.134.patch
   ```
   或者把 `zh-CN/` 里的文件按目录结构覆盖到源码对应位置。繁体版同理，覆盖 `zh-TW/` 的文件。
3. 按上游文档构建和运行。Docker 方式见上游仓库说明；Debian / Ubuntu 也可以用上游提供的软件包仓库安装原版，再把汉化文件覆盖到安装目录对应位置。
4. 浏览器打开 `http://<机器地址>:8073`，界面即为中文。首次登录后在设置里添加 SDR 设备。

注意：OpenWrt 没有现成的 OpenWebRX+ 软件包，普通路由器内存和存储也偏小，不建议在路由器系统上直接编译运行；用一台 x86 小主机或树莓派一类的 Debian / Ubuntu 机器更合适。

## 致谢与协议

- OpenWebRX+ 作者：Marat Fayzullin（KC1TXE）；原版 OpenWebRX 作者见上游仓库。
- 本汉化基于 OpenWebRX+ 1.2.134，协议 GNU AGPL-3.0，与上游一致。
- 简体中文汉化：BG7BAG（https://bg7bag.com）
