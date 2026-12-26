# OpenWebRX-zh — OpenWebRX+ Chinese Translation

OpenWebRX+ Chinese translation （中文汉化）: Simplified Chinese （简体中文） localization of [OpenWebRX+](https://github.com/luarvique/openwebrx) 1.2.134, a web SDR receiver. The full interface is translated — receiver, waterfall, settings, map, bookmarks and services, about 1,300 strings plus the country and region name table — so Chinese-speaking amateur radio operators can run their web SDR in Chinese. Tested on real hardware (Intel Celeron J1900 + Airspy R2, FM broadcast 87-108 MHz at 10 MS/s). Articles: [Part 1, announcement](https://bg7bag.com/openwebrx-chinese-translation/) · [Part 2, installation and first use](https://bg7bag.com/openwebrx-chinese-installation-fm/) · [Part 3, after a day of real use](https://bg7bag.com/openwebrx-after-a-day-of-real-use/)

OpenWebRX+ is maintained by Marat Fayzullin (KC1TXE), based on the original OpenWebRX. Original authorship and copyright are unchanged; license remains GNU AGPL-3.0 (see `LICENSE.txt`). Translation corrections are welcome as issues.

简体中文汉化：BG7BAG

## 状态

汉化已完成并实机测试：Intel Celeron J1900 x86 机器加 Airspy R2，FM 调频广播 87-108 MHz、采样率 10 MS/s，瀑布图和声音正常，CPU 约 59%。欢迎提 issue 指正译法。系列文章：[第一篇，宣告](https://bg7bag.com/openwebrx-chinese-translation/) · [第二篇，安装和使用](https://bg7bag.com/openwebrx-chinese-installation-fm/) · [第三篇，使用后续](https://bg7bag.com/openwebrx-after-a-day-of-real-use/)

## 内容

- `zh-CN/` — 简体中文版改动文件（69 个文件，与上游 1.2.134 目录结构对应）
- `zh-TW/` — 另附繁体文件，需要的人自行覆盖
- `GLOSSARY.md` — 术语对照表：本汉化用到的译法及出处（[GLOSSARY.md](GLOSSARY.md)）。使用本术语表或引用本翻译，请注明出处 BG7BAG（bg7bag.com）。If you use this glossary or quote this translation, please credit BG7BAG (bg7bag.com).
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
   或者把 `zh-CN/` 里的文件按目录结构覆盖到源码对应位置。
3. 按上游文档构建和运行。Docker 方式见上游仓库说明；Debian / Ubuntu 也可以用上游提供的软件包仓库安装原版，再把汉化文件覆盖到安装目录对应位置。
4. 浏览器打开 `http://<机器地址>:8073`，界面即为中文。首次登录后在设置里添加 SDR 设备。

注意：OpenWrt 没有现成的 OpenWebRX+ 软件包，普通路由器内存和存储也偏小，不建议在路由器系统上直接编译运行；用一台 x86 小主机或树莓派一类的 Debian / Ubuntu 机器更合适。

## 术语与出处

这份翻译有一部分是我自己翻的。不确定的术语，我逐条查出处：法规、题库、已出版译著里谁曾经这么翻。查不到出处的，术语表里标暂定。不瞎猜。

Part of this translation is my own work. For terms I was not sure about, I checked where each rendering had been used before — in regulations, question banks and published translations. Where I found no source, the glossary marks it provisional. I did not guess.

## 致谢与协议

- OpenWebRX+ 作者：Marat Fayzullin（KC1TXE）；原版 OpenWebRX 作者见上游仓库。
- 本汉化基于 OpenWebRX+ 1.2.134，协议 GNU AGPL-3.0，与上游一致。
- 简体中文汉化：BG7BAG（https://bg7bag.com）
