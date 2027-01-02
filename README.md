# fritzing-parts-langhua

Aurora Tessellation（极光镶嵌）项目使用的 Fritzing 自定义部件库。

> 本仓库最初是 `fritzing-parts` 的 fork：LM393-A3144-HALL-3Pins、PB86-A0 等用于 SandFlower 的部件仍保留。
[![checks](https://github.com/langhua/fritzing-parts-langhua/actions/workflows/checks.yml/badge.svg)](https://github.com/langhua/fritzing-parts-langhua/actions/workflows/checks.yml)

**一键闸门**：`py -3.13 tools\run_checks.py` —— 全仓查文本卫生 / README 数量一致 / **生成器可重生成（逐字节）** /
`.fzpz` 装箱一致，并对**本次改动到的元件**跑 `fzp_check` + `schem_check`（档位、例外清单与「它证明不了什么」
见 `AGENTS.md` §14）。CI 跑同一份（Linux / Windows / macOS 三栏）。★ 它**不能**替代人眼：零件在
Fritzing / Inkscape 里的观感与可插性，仍要你自己拖进去看 ✓。## 元件预览（图 = 各部件自己的 icon 视图，自动拼版）

下面几张图就是本库元件的**真实外观**（内容取自各部件 `svg.icon.*_icon.svg`，由
`tools/make_preview.py` 自动拼版 —— 改了某个 icon，重跑一次脚本这些图就跟着更新）。
每个格子按各自比例缩放到框内，格下的数字 = 该 icon 文件**自己声明**的尺寸。
共 195 个元件（含 `_rev_1` 等变体）；`FPC05-2H10PX`、`LM393-A3144-HALL-3PINS`
没收录 —— 这两个的 icon 视图直接复用面包板 svg，没有独立 icon 文件（原因写在脚本里）。
★ `SYB-118` 自 2026-10-05 起**有自己的 icon** ✓（面包板图**右端切片** ✓：竖排 "SYB-118" 丝印 ＋ 两个安装孔 ✓，**方形 44.92 × 44.92 mm** ✓ —— 用户定"icon 应该是方的，不是长方形的" ✓），生成器 `svg/SYB-118/gen_icon.py` ✓。

**芯片与接口 IC** —— MCU / USB-UART / 存储 / LED 驱动 / 网络

[![芯片与接口 IC：CH340C/E/K/N/X、CH32V203C8T6、CH32V006F8P7/F8U7、CH347F/T、W25Q16JV、TM1637/1638、ThermalPad-QFN20 散热盘 等](docs/preview/chips.svg)](docs/preview/chips.svg)

**电源 / 充电 / 保护 / 电池** —— 能量采集、DC-DC、LDO、充电 IC、锂电保护、电池

[![电源类：BQ25570（CJMCU-2557 模块）、ETA3425S2F、RT6150AGQW、RT9013/9193、TPS63051RMWR、TP4056/4057、ME4054、DW01A/03/06D、Li300mAh 等](docs/preview/power.svg)](docs/preview/power.svg)

**模块 / 开发板 / 显示 / 指示** —— WiFi、HaLow、NFC、WS2812B、TFT、霍尔、INA226 电流/电压模块

[![模块与开发板：ESP-12F、ESP32-S3-WROOM-1、ESP32-S3-DevKitC-1、TX-AH-R900PNR、TXW8301、NFC Coil（含 big bore / tight 14.7 两个变体）、**INA226-R100/R050/R010 电流/电压模块**、WS2812B、TFTSPI1.9in、**WCH-LinkE 调试器** 等](docs/preview/modules.svg)](docs/preview/modules.svg)

**连接器 / 开关 / 按键** —— Type-C、USB、FPC、RJ45、SMA、拨动开关、PB86-A0 六色

[![连接器与开关：TypeC16Pin、USB-B01、FPC-05F-12P-H15、RJ45-8P8C、SMA-PJ1.7-L9.5、MX-1.25-3P-V、MX-1.25-2P-H、PH-2.0-3P-V、SH-1.0-3P-V、1×2~1×10 公排针、DPDT7x7-6P、SK-12D02VG3、MSK12C02、PB86-A0 六色等](docs/preview/conn.svg)](docs/preview/conn.svg)

**无源件** —— SMD 电阻 10 种尺寸、**SMD 电容 0402/0603 ＋ 两块电容转接板（254 pF / 190 pF）**、**超容（法拉电容）0.47F/1.5F**、晶振、模压功率电感

[![无源件：Resistor-01005~2512、Capacitor-0402/0603、Cap-Adapter-SOT23-10 / -190pF、Supercap-0.47F/1.5F、Crystal-3215/3225、SHC0420~1265 模压电感](docs/preview/passive.svg)](docs/preview/passive.svg)

**分立器件** —— 肖特基 / TVS / **理想二极管**（含 BAT54 转接板）、**ESD 阵列 `TPD4E05U06`**、LED、MOS（含 P-MOS 转接板）、排阻

[![分立器件：SOD-123/323/523/123FL、BZT52C5V6、BZT52B5V1、BAT54S、SS34、BAS70BRW/DW-04、CH213、MAX40200、BAT54S/54/54C-Ada7510、TVS-Ada2P、TPD4E05U06、LED-0603、8205HA/8205S、PMOS-Ada7510、YC164](docs/preview/discrete.svg)](docs/preview/discrete.svg)

> 尺寸口径：图上的数字是 icon 文件里 `width`/`height` **写明的**值（本库新做的元件按实物 1:1 画）；
> 早年从 `fritzing-parts` 导入的旧件若只写无单位数字（那是视觉比例、不是实物尺寸），图上就**不标数字**。

**同一个分组也能变成 Fritzing 里的元件箱**（不用在界面上一个个点）：

```bash
python tools/make_fzb.py             # 写成 <用户目录>/Documents/Fritzing/bins/fzh_*.fzb
```

重启 Fritzing 后，元件面板里会多出这 7 个箱（标题与上面的图一致），**每个箱内部还按用途分了小节**
（如电源箱：DC-DC / LDO / 锂电充电 / 锂电保护 / 电池）。分组表只有一份
——`tools/make_preview.py` 的 `SHEETS`（箱内小节表在 `tools/make_fzb.py` 的 `SECTIONS`，
两者必须盖住同一批元件，脚本会自检）——所以「README 里的图」与「Fritzing 里的箱」永远同源。
箱文件写在 `<用户目录>/Documents/Fritzing/bins`（**Fritzing 只读那里** —— 路径写死在 `folderutils.cpp`，
没有配置项），同时镜像一份到本仓 `fzb/`（同 `fzpz/` 的惯例：那层放 `.fzpz`，这层放 `.fzb` + 箱图标 PNG；
Fritzing 不读它，整目录拷回 Fritzing 目录即可恢复）。箱里存的是**本机已装零件的引用**（不是零件本体）
—— 所以换机器要重跑一次脚本，镜像那份里的路径也只对本机有效。

### ★ 箱的**排列顺序**要另外拧（2026-12-14 加 ✓）

**顺序不来自文件名，也不来自 `.fzb` 内容** ✗ —— Fritzing 把顺序**存进了自己的设置**
（`QSettings` 的 `bins2\<序号>\{location,path,title}`；源码 `binmanager.cpp` 的
`restoreStateAndGeometry()`），认不出的新箱**一律接在最后** ✗ ⇒ 我们的箱永远在最下部、每次都要往下滚 ✗。

```bash
python tools/order_bins.py           # 只看会怎么改（dry-run）
python tools/order_bins.py --write    # 排成 Core → 我们 7 个箱 → 其余（先备份，幂等）
```
★ **跑之前必须关掉 Fritzing**（它退出时会再存一次顺序，覆盖改动 ✗ —— 脚本会检查并拒绝跑）。

## 已有部件

> 下表由 `fzpz/` 目录自动核对生成（199 个 `.fzpz`），全部部件源文件在 `svg/<部件>/` 下，生成脚本为 `gen_part.py` 等。

| 部件 | 说明 | 交付物 |
|---|---|---|
| 3Pin-LED | 3 脚直插 LED（3mm） | `fzpz/3Pin-LED.fzpz` |
| 8205HA | 20V N 沟道 MOSFET（SOT23-6） | `fzpz/8205HA.fzpz` |
| 8205S | 双 N 沟道 MOSFET（SOT23-6） | `fzpz/8205S.fzpz` || AT24C02 | I2C 串行 EEPROM（2Kbit，SOP-8，A0~A2/WP） | `fzpz/AT24C02.fzpz` |
| BAS70BRW | 4×70V 梃基二极管阵列（SOT-363 / SC-70-6，两个串联对、6 个节点全出；丝印 K75） | `fzpz/BAS70BRW.fzpz` |
| BAS70DW-04 | 4×70V 梃基二极管阵列（SOT-363 / SC-70-6，两个串联对、6 个节点全出；丝印 K74） | `fzpz/BAS70DW-04.fzpz` |
| BAT54 | SOT-23 **单**肖特基二极管（30 V / 200 mA；**1=A、3=K、2=n.c.**；丝印 **KL1**）。★ **裸 SOT-23 ⇒ 只能上 PCB**，面包板上请用 `BAT54S-Ada7510`（板＋芯片整体件）| `fzpz/BAT54.fzpz` |
| BAT54S | SOT-23 **双**肖特基二极管（串联对：1=A1、3=中节点、2=K2；丝印 KL4）。★ **裸 SOT-23 ⇒ 只能上 PCB**，面包板上请用 `BAT54S-Ada7510`（板＋芯片整体件）| `fzpz/BAT54S.fzpz` |
| BQ25570 | TI **bq25570** 能量采集 PMIC（VQFN-20 RGR 3.5×3.5mm、0.5mm 脚距：纳功耗 boost 充电器 + MPPT + 纳功耗 buck；裸露 **PowerPAD** 与两只 VSS、NC 9/17 同网并带 3×3 ⌀0.20 热过孔；**面包板 = CJMCU-2557 模块** 30×28.5mm，左缘 GND/V_EN/EN/V_OK、右缘三对端子 **TB1(INPUT±) / J1(BAT±) / TB2(OUTPUT±)** —— 端子孔按 **MX3.0 `2*1P` 插座**画，**孔距 3.00mm**、孔 **⌀1.02mm**） | `fzpz/BQ25570.fzpz` |
| BZT52C5V6 | **5.6V 稳压二极管（SOD-123，500 mW，±5%，丝印 W9）**；脚 `connector0`=**K（阴极/色环端）**、`connector1`=**A（阳极）**；**面包板 = 焊在 2 针 2.54 mm 排针上**（像 `TVS-Ada2P`：5.08 × 2.54 mm 黑塑体 + 针顶横焊 SOD-123，两针正好 **100 mil** ⇒ 直接跨相邻两孔）★ PCB 视图仍是裸 SOD-123 贴片焊盘，排针只是面包板载体；**原理图符号照 Fritzing 核心 `diode_zener.svg`**（空心三角 ＋ Z 形阴极条，2027-01-02）| `fzpz/BZT52C5V6.fzpz` |
| BZT52B5V1 | **5.1V 稳压二极管（SOD-123，350 mW，B 档 ±2%，丝印 2W8）**；脚 `connector0`=**K（阴极/色环端）**、`connector1`=**A（阳极）**；**面包板 = 焊在 2 针 2.54 mm 排针上**（同 `BZT52C5V6` / `TVS-Ada2P`：5.08 × 2.54 mm 黑塑体 + 针顶横焊 SOD-123，两针正好 **100 mil** ⇒ 直接跨相邻两孔）★ 台架 120 上 5.6V `BZT52C5V6` 实测没能阻止过压致 006 重启，这颗 5.1V 是下一颗候选；PCB 仍是裸 SOD-123 贴片焊盘；**原理图符号照 Fritzing 核心 `diode_zener.svg`**（空心三角 ＋ Z 形阴极条，2027-01-02）| `fzpz/BZT52B5V1.fzpz` |
| CH32V002D4U6 | CH32V002 主控（QingKe RISC-V MCU，QFN12，12 脚 + EPAD 散热焊盘） | `fzpz/CH32V002D4U6.fzpz` |
| CH32V002F4U6 | CH32V002 主控（QFN20，20 脚 + EPAD） | `fzpz/CH32V002F4U6.fzpz` |
| CH32V002J4M6 | CH32V002 主控（SOP8，8 脚） | `fzpz/CH32V002J4M6.fzpz` |
| CH32V003F4U6 | CH32V003 主控（QFN20，20 脚 + EPAD） | `fzpz/CH32V003F4U6.fzpz` |
| CH32V003J4M6 | CH32V003 主控（SOP8，8 脚） | `fzpz/CH32V003J4M6.fzpz` |
| CH32V006F8P7 | CH32V006 主控（**TSSOP20** 4.4×6.5mm / 0.65mm，20 脚无裸露焊盘；2.0–5.5V，12 位 ADC 8+2 路，62K flash / 8K SRAM）——**好焊**，替代 QFN20 的同款 | `fzpz/CH32V006F8P7.fzpz` |
| CH32V006F8U7 | CH32V006 主控（**QFN20** 3×3mm / 0.4mm，20 脚 + EPAD；**与 CH32V003F4U6 脚序完全相同**，2.0–5.5V，62K flash / 8K SRAM）——直接替 CH32V003F4U6 | `fzpz/CH32V006F8U7.fzpz` |
| CH32V203C8T6 | CH32V203C8T6 主控（QingKe RISC-V MCU，LQFP48，48 脚，与 STM32F103C8T6 兼容排布） | `fzpz/CH32V203C8T6.fzpz` |
| CH32V203F8U6 | CH32V203 主控（**QFN20** 3×3mm/0.4mm，**20 脚 + 裸露焊盘 pin0 = VSS**；64K flash/20K SRAM/17 GPIO；2×USART（PA9/PA10、PA2/PA3）+ **I2C2 在 PB10/PB11**；**无 NRST/BOOT0 引脚**（BOOT0 内部接 GND）⇒ 只能 SWD 烧录、复位靠断电；用于载板主控） | `fzpz/CH32V203F8U6.fzpz` |
| CH340C | USB 转串口芯片（SOP-16，TXW8301 模拟器 USB-UART 桥） | `fzpz/CH340C.fzpz` |
| CH340E | USB 转串口芯片（MSOP-10，内置时钟） | `fzpz/CH340E.fzpz` |
| CH340K | USB 转串口芯片（essop-10） | `fzpz/CH340K.fzpz` |
| CH340N | WCH USB 转串口（SOP-8，外围最简） | `fzpz/CH340N.fzpz` |
| CH340X | USB 转串口芯片（msop-10） | `fzpz/CH340X.fzpz` |
| CH347F | WCH USB 桥接（QFN28：USB ↔ JTAG/SPI/I2C/UART 等；EPAD 与 GND 同网 + 3×3 热过孔） | `fzpz/CH347F.fzpz` |
| CH347T | WCH USB 桥接（TSSOP20；板上有 IO 跳线配置区） | `fzpz/CH347T.fzpz` |
| CN3165 | 锂电充电管理 IC（DFN-8） | `fzpz/CN3165.fzpz` |
| DW01A / DW03 / DW06D | 单节锂电保护 IC（SOT23-5/6） | `fzpz/DW01A.fzpz`、`DW03.fzpz`、`DW06D.fzpz` |
| EC190708 | 按键开关机控制器（SOT23-6） | `fzpz/EC190708.fzpz` |
| ETA3425S2F | 1µA 静态电流 0.6A 同步降压 DC-DC（ETA3425，SOT23-5 型） | `fzpz/ETA3425S2F.fzpz` |
| ESP-12F | ESP8266 模块（16 脚） | `fzpz/ESP-12F.fzpz` |
| ESP32-S3-DevKitC-1 | ESP32-S3 开发板（63.5×28mm，44 脚） | `fzpz/ESP32-S3-DevKitC-1.fzpz` |
| ESP32-S3-WROOM-1 | ESP32-S3 WiFi+BLE 模块（18×25.5mm，40 焊盘） | `fzpz/ESP32-S3-WROOM-1.fzpz` |
| ESP8266-CH340-SSD1306 | ESP8266 + SSD1306 组合板 | `fzpz/ESP8266-CH340-SSD1306.fzpz` |
| FPC05-2H10PX | SMD FPC 连接器（10 脚 0.5mm） | `fzpz/FPC05-2H10PX.fzpz` |
| FPC-05F-12P-H15 | FFC/FPC 连接器 0.5mm/12P，翻盖式/前翻、下接，H1.5 | `fzpz/FPC-05F-12P-H15.fzpz` |
| H1102NLT | Pulse 网络隔离变压器（16 脚 SOIC；4/5/12/13 = NC） | `fzpz/H1102NLT.fzpz` |
| INA226-R100 | **INA226 电流/电压监控模块（蓝色，R100 = 0.1Ω 分流，21.20 × 19.08 mm）**；8 针 2.54 mm 排针，左→右丝印 **`IN+ IN- VBS ALE SCL SDA GND VCC`**（8 个圆形焊盘；实物 SCL 在 SDA 上方）；上方两安装孔 Ø3.25 mm + 中间可焊 IN+/IN- 大孔 Ø2.77 mm（正面丝印 IN+/IN-；面包板四孔透明挖空，中间两大孔为 connector8/9 与 IN+/IN- 排针同 bus；PCB 两侧为 nonconn 安装孔、中间为大铜环焊盘）；2512 分流丝印 **R100**；LSB≈25µA（满量程约 ±819mA）；I2C 0x40，VCC 3.3–5V；面包板/原理图/PCB/icon 四视图 | `fzpz/INA226-R100.fzpz` |
| INA226-R050 | **INA226 电流/电压监控模块（同板，R050 = 0.05Ω 分流）**；几何/脚序与 `INA226-R100` 完全一致，仅分流丝印/属性不同；LSB≈50µA（满量程约 ±1.64A），介于 R100 与 R010 之间 | `fzpz/INA226-R050.fzpz` |
| INA226-R010 | **INA226 电流/电压监控模块（同板，R010 = 0.01Ω 分流）**；几何/脚序与 `INA226-R100` 完全一致，仅分流丝印/属性不同；LSB≈250µA（满量程约 ±8.19A），适合大电流、但 mA 级分辨率较粗 | `fzpz/INA226-R010.fzpz` |
| KF301-5.08-2P | **5.08mm 2P 螺钉接线端子**（通孔；本体 10.16×7.6×11mm、脚距 5.08 = 2 格面包板网格；焊盘 孔 1.5 / 环 2.6）。配电板 5V 输入端子 | `fzpz/KF301-5.08-2P.fzpz` |
| LD1117 | 三端 LDO 稳压器（SOT-223，可调/固定） | `fzpz/LD1117.fzpz` |
| LED-0603 | 发光二极管（0603 SMD；icon/面包板/PCB 沿用 Fritzing core 的 SparkFun 原图，**原理图符号本库自绘、两端子显式**） | `fzpz/LED-0603.fzpz` |
| LM393-A3144-HALL-3PINS | LM393 + A3144 霍尔传感器模块（3 脚） | `fzpz/LM393-A3144-HALL-3PINS.fzpz` |
| Li300mAh | 3.7V 300mAh 锂聚合物电池（302050，XH2.54 座） | `fzpz/Li300mAh.fzpz` |
| Li300mAh-1.25 | 3.7V 300mAh 锂聚合物电池（302050，MX1.25 座） | `fzpz/Li300mAh-1.25.fzpz` |
| Li300mAh-1.25-SMD | 3.7V 300mAh 锂聚合物电池（302050，MX1.25 SMD 座） | `fzpz/Li300mAh-1.25-SMD.fzpz` |
| MAX40200 | 1A 超低压降理想二极管（SOT23-5） | `fzpz/MAX40200.fzpz` |
| ME4054 | 锂电充电驱动（20–500mA，SOT23-5） | `fzpz/ME4054.fzpz` |
| MX-1.25-3P-V | 1.25mm **3P 立贴母座**（板端 SMD 插座；icon = 厂商图纸俯视图 1:1 抄图后手工修，8.65×4.12mm；面包板 = 绿色转接板，3 个 2.54mm 排针） | `fzpz/MX-1.25-3P-V.fzpz` |
| MX-1.25-2P-H | 1.25mm **2P 卧贴母座**（板端卧式 SMD 插座；icon = 厂商图纸俯视图 1:1 抄图后手工修，7.52×5.17mm；面包板 = 绿色转接板，2 个 2.54mm 排针） | `fzpz/MX-1.25-2P-H.fzpz` |
| PH-2.0-3P-V | 2.0mm **3P 立贴母座**（板端 SMD 插座；icon = 厂商图纸俯视图 1:1 抄图后手工修，9.96×7.45mm；面包板 = 绿色转接板，3 个 2.54mm 排针） | `fzpz/PH-2.0-3P-V.fzpz` |
| SH-1.0-3P-V | 1.0mm **3P 立贴母座**（板端 SMD 插座；icon = 厂商图纸俯视图 1:1 抄图后手工修，5.43×4.00mm；面包板 = 绿色转接板，3 个 2.54mm 排针） | `fzpz/SH-1.0-3P-V.fzpz` |
| SH1.0-3P-cable | **SH1.0-3P 双头线缆**（两头各一个 3P 插头（19×9.5，正好塞进 `SH-1.0-3P-V` 的卡座）＋红/黑/黄三根线（线径 2.2）；fzp 里 3 条 `bus` 把 `1A↔1B`、`2A↔2B`、`3A↔3B` 连通 ⇒ 同一根线的两头；**三视图**（icon / breadboard / schematic；**没有 pcb** —— 线不会焊到板上，2026-12-21 用户定）：schematic = 两个 3 脚连接器符号 ＋ 三根线（照 `SH-1.0-3P-V` 的符号口径）；生成器 `svg/SH1.0-3P-cable/gen_part.py`（画面参数 = 顶部 `PARAMS`）；元件箱里**单独一个子分类**「线（端子线）」；6 个连接点**全在 2.54 mm（9 单位）格点上**且两头间距是整格（A (9,36)(18,36)(27,36) ｜ B (81,441)(90,441)(99,441)，Δ = 8 格 × 45 格）⇒ 从元件箱新拖一根出来两头都能吸到面包板孔（2026-12-21 修）；画布 103×444（2027-01-01 裁到最小） | `fzpz/SH1.0-3P-cable.fzpz` |
| SH1.0-3P-cable-S | **SH1.0-3P 双头线缆「短」规格**（2027-01-01 加；只有**长度**和母版不同：锚点 Δ = (36,198) = **4 格 × 22 格** ≈56 mm，母版 45 格的一半是 22.5 格 ⇒ 取 22 格才落格点；A 锚点不变 (9,36)(18,36)(27,36)、B (45,234)(54,234)(63,234) ⇒ 仍全在 2.54 mm 格点、Δ 也是整格；画布 67×237（2027-01-01 裁到最小）；生成器 `svg/SH1.0-3P-cable-S/gen_part.py`）| `fzpz/SH1.0-3P-cable-S.fzpz` |
| SH1.0-3P-cable-BLTR | **SH1.0-3P 双头线缆「左下→右上」方向**（2027-01-01 加；母版的**上下镜像**：`A` 在左下 (36.5,414.3)、`B` 在右上 (108.5,9.3) ⇒ 锚点 Δ = (72,**−405**)；锚点 A (9,441)(18,441)(27,441)、B (81,36)(90,36)(99,36) 仍全在格点；接触点仍是"每个插头中心往下 26.7"；画布同母版 103×444（2027-01-01 裁到最小））| `fzpz/SH1.0-3P-cable-BLTR.fzpz` |
| SH1.0-3P-cable-OUT | **SH1.0-3P 双头线缆「接触点都在上下外侧」型**（2027-01-01 加；母版 `A` 的接触点朝内/朝下 ⇒ 这型改成 **`A` 的接触点在插头**上方**、`B` 的仍在插头**下方**（两头都朝外）；插头 A 中心移到 (36.5,62.7)，**6 个锚点与母版逐个相同**（A (9,9)(18,9)(27,9) ｜ B (81,414)(90,414)(99,414)，Δ=(72,405)）⇒ 换件不用重摆孔位；画布同母版 103×417（2027-01-01 裁到最小））| `fzpz/SH1.0-3P-cable-OUT.fzpz` |
| SH1.0-3P-cable-IN | **同「都朝内」型**（2027-01-01 加；`-OUT` 的反面：两头接触点**对着彼此** —— A 的锚点在插头下方、B 的在插头**上方**；锚点与母版相同 ⇒ Δ=(72,405)，插头 B 中心下移到 (108.5,467.7)；画布 103×475（2027-01-01 裁到最小））| `fzpz/SH1.0-3P-cable-IN.fzpz` |
| SH1.0-3P-cable-S-OUT | **短 · 左上右下 · 都朝外**（锚点 Δ=(36,198)（同 `-S`），插头 A 中心 (36.5,62.7)；画布 67×210（2027-01-01 裁到最小））| `fzpz/SH1.0-3P-cable-S-OUT.fzpz` |
| SH1.0-3P-cable-S-IN | **短 · 左上右下 · 都朝内**（Δ=(36,198)，插头 B 中心 (72.5,260.7)；画布 67×268（2027-01-01 裁到最小））| `fzpz/SH1.0-3P-cable-S-IN.fzpz` |
| SH1.0-3P-cable-BLTR-OUT | **长 · 左下右上 · 都朝外**（锚点 Δ=(72,−405)（同 `-BLTR`），插头 B 中心 (108.5,62.7)；画布 103×417（2027-01-01 裁到最小））| `fzpz/SH1.0-3P-cable-BLTR-OUT.fzpz` |
| SH1.0-3P-cable-BLTR-IN | **长 · 左下右上 · 都朝内**（Δ=(72,−405)，插头 A 中心 (36.5,467.7)；画布 103×475（2027-01-01 裁到最小））| `fzpz/SH1.0-3P-cable-BLTR-IN.fzpz` |
| SH1.0-3P-cable-S-BLTR | **短 · 左下右上 · 同向**（母版的接触方向；锚点 A (9,234)(18,234)(27,234) ｜ B (45,36)(54,36)(63,36)，Δ=(36,−198)；画布 67×237（2027-01-01 裁到最小））| `fzpz/SH1.0-3P-cable-S-BLTR.fzpz` |
| SH1.0-3P-cable-S-BLTR-OUT | **短 · 左下右上 · 都朝外**（Δ=(36,−198)，插头 B 中心 (72.5,62.7)；画布 67×210（2027-01-01 裁到最小））| `fzpz/SH1.0-3P-cable-S-BLTR-OUT.fzpz` |
| SH1.0-3P-cable-S-BLTR-IN | **短 · 左下右上 · 都朝内**（Δ=(36,−198)，插头 A 中心 (36.5,260.7)；画布 67×268（2027-01-01 裁到最小））| `fzpz/SH1.0-3P-cable-S-BLTR-IN.fzpz` |
| SH1.0-3P-cable-NC | **长 · 左上右下 · 同向**·**示意版（无接触点）**（2027-01-01 加；图形 = `SH1.0-3P-cable` 一模一样，但 `.fzp` 里 `<connectors></connectors>` 空着 ＋ 没有 `<bus>`、svg 里没有 `connectorNpin` ⇒ Fritzing 不给它吸附／不占孔／不接网，`bb_precheck`·`audit_layout` 也不把它当"插了脚的件"；画布 96×420（带接触点版 103×444，锚点那两段空档也裁了）⚠ 原点与带接触点版**不同**，不能原地换件）| `fzpz/SH1.0-3P-cable-NC.fzpz` |
| SH1.0-3P-cable-S-NC | **短 · 左上右下 · 同向**·**示意版（无接触点）**（2027-01-01 加；图形 = `SH1.0-3P-cable-S` 一模一样，但 `.fzp` 里 `<connectors></connectors>` 空着 ＋ 没有 `<bus>`、svg 里没有 `connectorNpin` ⇒ Fritzing 不给它吸附／不占孔／不接网，`bb_precheck`·`audit_layout` 也不把它当"插了脚的件"；画布 60×213（带接触点版 67×237，锚点那两段空档也裁了）⚠ 原点与带接触点版**不同**，不能原地换件）| `fzpz/SH1.0-3P-cable-S-NC.fzpz` |
| SH1.0-3P-cable-BLTR-NC | **长 · 左下右上 · 同向**·**示意版（无接触点）**（2027-01-01 加；图形 = `SH1.0-3P-cable-BLTR` 一模一样，但 `.fzp` 里 `<connectors></connectors>` 空着 ＋ 没有 `<bus>`、svg 里没有 `connectorNpin` ⇒ Fritzing 不给它吸附／不占孔／不接网，`bb_precheck`·`audit_layout` 也不把它当"插了脚的件"；画布 96×420（带接触点版 103×444，锚点那两段空档也裁了）⚠ 原点与带接触点版**不同**，不能原地换件）| `fzpz/SH1.0-3P-cable-BLTR-NC.fzpz` |
| SH1.0-3P-cable-OUT-NC | **长 · 左上右下 · 都外**·**示意版（无接触点）**（2027-01-01 加；图形 = `SH1.0-3P-cable-OUT` 一模一样，但 `.fzp` 里 `<connectors></connectors>` 空着 ＋ 没有 `<bus>`、svg 里没有 `connectorNpin` ⇒ Fritzing 不给它吸附／不占孔／不接网，`bb_precheck`·`audit_layout` 也不把它当"插了脚的件"；画布 96×367（带接触点版 103×417，锚点那两段空档也裁了）⚠ 原点与带接触点版**不同**，不能原地换件）| `fzpz/SH1.0-3P-cable-OUT-NC.fzpz` |
| SH1.0-3P-cable-IN-NC | **长 · 左上右下 · 都内**·**示意版（无接触点）**（2027-01-01 加；图形 = `SH1.0-3P-cable-IN` 一模一样，但 `.fzp` 里 `<connectors></connectors>` 空着 ＋ 没有 `<bus>`、svg 里没有 `connectorNpin` ⇒ Fritzing 不给它吸附／不占孔／不接网，`bb_precheck`·`audit_layout` 也不把它当"插了脚的件"；画布 96×473（带接触点版 103×475，锚点那两段空档也裁了）⚠ 原点与带接触点版**不同**，不能原地换件）| `fzpz/SH1.0-3P-cable-IN-NC.fzpz` |
| SH1.0-3P-cable-S-OUT-NC | **短 · 左上右下 · 都外**·**示意版（无接触点）**（2027-01-01 加；图形 = `SH1.0-3P-cable-S-OUT` 一模一样，但 `.fzp` 里 `<connectors></connectors>` 空着 ＋ 没有 `<bus>`、svg 里没有 `connectorNpin` ⇒ Fritzing 不给它吸附／不占孔／不接网，`bb_precheck`·`audit_layout` 也不把它当"插了脚的件"；画布 60×160（带接触点版 67×210，锚点那两段空档也裁了）⚠ 原点与带接触点版**不同**，不能原地换件）| `fzpz/SH1.0-3P-cable-S-OUT-NC.fzpz` |
| SH1.0-3P-cable-S-IN-NC | **短 · 左上右下 · 都内**·**示意版（无接触点）**（2027-01-01 加；图形 = `SH1.0-3P-cable-S-IN` 一模一样，但 `.fzp` 里 `<connectors></connectors>` 空着 ＋ 没有 `<bus>`、svg 里没有 `connectorNpin` ⇒ Fritzing 不给它吸附／不占孔／不接网，`bb_precheck`·`audit_layout` 也不把它当"插了脚的件"；画布 60×266（带接触点版 67×268，锚点那两段空档也裁了）⚠ 原点与带接触点版**不同**，不能原地换件）| `fzpz/SH1.0-3P-cable-S-IN-NC.fzpz` |
| SH1.0-3P-cable-BLTR-OUT-NC | **长 · 左下右上 · 都外**·**示意版（无接触点）**（2027-01-01 加；图形 = `SH1.0-3P-cable-BLTR-OUT` 一模一样，但 `.fzp` 里 `<connectors></connectors>` 空着 ＋ 没有 `<bus>`、svg 里没有 `connectorNpin` ⇒ Fritzing 不给它吸附／不占孔／不接网，`bb_precheck`·`audit_layout` 也不把它当"插了脚的件"；画布 96×367（带接触点版 103×417，锚点那两段空档也裁了）⚠ 原点与带接触点版**不同**，不能原地换件）| `fzpz/SH1.0-3P-cable-BLTR-OUT-NC.fzpz` |
| SH1.0-3P-cable-BLTR-IN-NC | **长 · 左下右上 · 都内**·**示意版（无接触点）**（2027-01-01 加；图形 = `SH1.0-3P-cable-BLTR-IN` 一模一样，但 `.fzp` 里 `<connectors></connectors>` 空着 ＋ 没有 `<bus>`、svg 里没有 `connectorNpin` ⇒ Fritzing 不给它吸附／不占孔／不接网，`bb_precheck`·`audit_layout` 也不把它当"插了脚的件"；画布 96×473（带接触点版 103×475，锚点那两段空档也裁了）⚠ 原点与带接触点版**不同**，不能原地换件）| `fzpz/SH1.0-3P-cable-BLTR-IN-NC.fzpz` |
| SH1.0-3P-cable-S-BLTR-NC | **短 · 左下右上 · 同向**·**示意版（无接触点）**（2027-01-01 加；图形 = `SH1.0-3P-cable-S-BLTR` 一模一样，但 `.fzp` 里 `<connectors></connectors>` 空着 ＋ 没有 `<bus>`、svg 里没有 `connectorNpin` ⇒ Fritzing 不给它吸附／不占孔／不接网，`bb_precheck`·`audit_layout` 也不把它当"插了脚的件"；画布 60×213（带接触点版 67×237，锚点那两段空档也裁了）⚠ 原点与带接触点版**不同**，不能原地换件）| `fzpz/SH1.0-3P-cable-S-BLTR-NC.fzpz` |
| SH1.0-3P-cable-S-BLTR-OUT-NC | **短 · 左下右上 · 都外**·**示意版（无接触点）**（2027-01-01 加；图形 = `SH1.0-3P-cable-S-BLTR-OUT` 一模一样，但 `.fzp` 里 `<connectors></connectors>` 空着 ＋ 没有 `<bus>`、svg 里没有 `connectorNpin` ⇒ Fritzing 不给它吸附／不占孔／不接网，`bb_precheck`·`audit_layout` 也不把它当"插了脚的件"；画布 60×160（带接触点版 67×210，锚点那两段空档也裁了）⚠ 原点与带接触点版**不同**，不能原地换件）| `fzpz/SH1.0-3P-cable-S-BLTR-OUT-NC.fzpz` |
| SH1.0-3P-cable-S-BLTR-IN-NC | **短 · 左下右上 · 都内**·**示意版（无接触点）**（2027-01-01 加；图形 = `SH1.0-3P-cable-S-BLTR-IN` 一模一样，但 `.fzp` 里 `<connectors></connectors>` 空着 ＋ 没有 `<bus>`、svg 里没有 `connectorNpin` ⇒ Fritzing 不给它吸附／不占孔／不接网，`bb_precheck`·`audit_layout` 也不把它当"插了脚的件"；画布 60×266（带接触点版 67×268，锚点那两段空档也裁了）⚠ 原点与带接触点版**不同**，不能原地换件）| `fzpz/SH1.0-3P-cable-S-BLTR-IN-NC.fzpz` |

> **线缆矩阵补齐（2027-01-01）**：`SH1.0-3P-cable*` 共 **12 颗 = 2 长度（长 8 格×45 格 / 短 4 格×22 格）× 2 方向（左上右下 / 左下右上）× 3 接触方向（同向＝两头锚点都在插头下方；都内＝对着彼此；都外＝背对彼此）**。
> 命名＝母版 `SH1.0-3P-cable` 上叠后缀：`-S`（短）`-BLTR`（左下右上）`-IN` / `-OUT`（都内／都外）；后缀顺序 `-S-BlTR-IN`。
> 12 颗的 6 个锚点全部 ≡0 mod 9、两头 Δ 都是整格（`AGENTS §5c`）；同一 (长度, 方向) 的三种接触方向**锚点坐标完全相同**（换件不用重摆孔位）。
>
> **画布裁到最小（2027-01-01 用户定）**：用户报「线的 svg 范围太大，不好拖小板子接线」⇒ 12 颗的**面包板/icon 画布**全部改成「插头 ＋ 线 ＋ 6 个锚点」的**紧包围盒 ＋ 每边 2 单位余量**（设计坐标一行不改，只加一个 `OX, OY` 平移；★ `OX/OY` 必须 ≡0 mod 9 ⇒ 锚点仍全在 2.54 mm 格点、Δ 也不变）：长·同向/`-S`… = **103×444**（原 150×470）、长·`-OUT` = **103×417**（原 150×470）、长·`-IN` = **103×475**（原 150×524）、短 = **67×237**（原 114×263）/ 短·`-OUT` **67×210** / 短·`-IN` **67×268**（原 114×317）。⚠ 元件原点 = svg 左上角 ⇒ 草图里**已经摆过**这族件的，实例 `geometry` 要跟着 **+(18,0)**（`-IN`/`-OUT` 那几颗 **+(18,27)**）才原地不动；仓库里用到的两处（`pixel-main1node-breadboard.fzz`、`pixel-breadboard121_byHand.fzz`）已同步。
> **示意版 `-NC`（no contacts，2027-01-01 用户定）**：需要一根「画上去但不占孔、不接网」的线（台架图里虚挂着的那种）⇒ 把 12 颗的图形原样复制一份，去掉全部电连接点：`.fzp` 的 `<connectors>` 留空 ＋ 无 `<bus>`、三个视图的 svg 里都没有 `connectorNpin`／`connectorNterminal`；画布进一步裁成「插头 ＋ 线」的紧包围盒 ＋ 2 单位（长 **96×420 / 96×367 / 96×473**、短 **60×213 / 60×160 / 60×266**）。⚠ 元件原点 = svg 左上角 ⇒ **与带接触点版不同**（不能"原地换件"；也没有 2.54 mm 格点约束 —— 没有锚点要落格）。
>
> ⚠ 没有连接点 ⇒ Fritzing 不让接线，`bb_probe` / `audit_layout` 的网表检查也不看它（**纯示意**）。
| SOT23-Adapter-7510 | **SOT-23 → 2.54mm 转接小板**（7.5×10mm 绿板；一端 SOT-23 三焊盘、一端 3 个过孔；**面包板上三脚同一行、丝印左→右 `1 3 2`** ⇒ 不是 1-2-3 ✗；脚名 = 丝印编号 1/2/3） | `fzpz/SOT23-Adapter-7510.fzpz` |
| SOT23-10-Adapter | **SOT23-10 / MSOP-10 → 2.54mm 转接小板**（**10.16×12.7mm** 绿板；中间两列 **0.95mm** SMD 焊盘、两侧各 5 个 2.54mm 过孔；**两列过孔相距 7.62mm = 3×2.54** ⇒ 面包板上正好插进相隔 3 格的孔 ✓；丝印 **左列上→下 `1 2 3 4 5`、右列上→下 `10 9 8 7 6`**；台架拿它当 `C4` 载体） | `fzpz/SOT23-10-Adapter.fzpz` |
| Cap-Adapter-SOT23-10 | **254 pF 谐振电容板**（= `SOT23-10-Adapter` ＋ 板上已焊**三只** `0603`：`160+47+47`；**整体件**，面包板视图里是一块插得进面包板的板子 ✓；两端连接器 = 最下一排那两个过孔，相距 7.62mm；`VALUE` 常量在 `svg/Cap-Adapter-SOT23-10/gen_part.py`） | `fzpz/Cap-Adapter-SOT23-10.fzpz` |
| Cap-Adapter-SOT23-10-190pF | **190 pF 谐振电容板**（= `SOT23-10-Adapter` ＋ 板上已焊**两只** `0603`：`160∥30`，第 3 个焊位空着；与 254 pF 那件**几何/10 个连接器逐字节相同** ⇒ 可互换、落点不动 ✓；2026-12-10 台架实测定值 `L=0.695µH`＋`D3`≈10.3pF ⇒ `f0=13.48MHz`；`VALUE` 常量在 `svg/Cap-Adapter-SOT23-10-190pF/gen_part.py`） | `fzpz/Cap-Adapter-SOT23-10-190pF.fzpz` |
| BAT54S-Ada7510 | **BAT54S 钳位板**（= `SOT23-Adapter-7510` ＋ 板上已焊 `BAT54S`（SOT-23，丝印 `KL4`）；**整体件**；7.5×10mm；3 个连接器与 `BAT54S_SOT23_1` 同号同序：`connector0`=丝印 `1`=`A1`、`connector1`=丝印 `2`=`K2`、`connector2`=丝印 `3`=中点 `K1+A2`；三个视图照抄 `BAT54S` ✓） | `fzpz/BAT54S-Ada7510.fzpz` |
| BAT54-Ada7510 | **BAT54 二极管板**（= `SOT23-Adapter-7510` ＋ 板上已焊 `BAT54`（SOT-23，丝印 `KL1`）；**整体件**；7.5×10mm；3 个连接器与 `BAT54_SOT23_1` 同号同序：`connector0`=丝印 `1`=`A`、`connector1`=丝印 `2`=`NC`、`connector2`=丝印 `3`=`K`；三个视图照抄 `BAT54` ✓） | `fzpz/BAT54-Ada7510.fzpz` |
| BAT54C-Ada7510 | **BAT54C 双管共阴钳位板**（= `SOT23-Adapter-7510` ＋ 板上已焊 `BAT54C`（SOT-23，丝印 `KL3`）；**整体件**；7.5×10mm；孔位与 `BAT54-Ada7510` **逐字节相同** ⇒ 换件不挪位；`connector0`=丝印 `1`=`A1`、`connector1`=丝印 `2`=`A2`、`connector2`=丝印 `3`=`K`（共用阴极）✓ 一颗同时钳两个节点） | `fzpz/BAT54C-Ada7510.fzpz` |
| PMOS-Ada7510 | **P 沟道 MOS 转接板**（= SOT23-Adapter-7510 ＋ 板上已焊一颗 SOT-23 P-MOS；**整体件**；7.5×10mm；connector0=丝印 1=**G**、connector1=丝印 2=**S**、connector2=丝印 3=**D**，与 Fritzing 核心件 SparkFun-DiscreteSemi-MOSFET-PCHANNEL-SMD **同号同义** ✓）。原理图符号**逐字沿用 Fritzing 核心件**（CC-BY-SA 3.0，见 svg/_assets/LICENSE-pmos_pchannel_core.txt）；面包板/PCB 按转接板外形自绘 ✓。★ 典型用法：S=电源进线、D=板内 5V、G 经 100 kΩ 到 GND ⇒ 压降 <5 mV 的**防倒灌** | `fzpz/PMOS-Ada7510.fzpz` |
| CH213 | **理想二极管芯片**（沁恒 `CH213` 家族，SOT23-3；面包板视图**本身就是 2.54 mm 插件** —— SOT-23 本体 ＋ 三个过孔焊盘；原理图 = 理想二极管符号，脚 `1`=GND、`2`=VO−（阴极）、`3`=VI+（阳极））。官方：`2.2–5.5 V`、典型 10 mV 开启、**17 mV @200 mA**、`Rds(on)` 84 mΩ、**关断反向漏 0.01 µA**、静态 3 µA、过流/短路 6 µs 限流＋过温保护。★ 件名取**家族名 `CH213`**（2026-12-14 用户："改成 CH213 吧，通用些"）⇒ `CH213C/D/E/F/K` 都用这一件；具体某颗的型号自己记在草图上。★ 防倒灌就用这件 ✓ | `fzpz/CH213.fzpz` |
| PinHeader-1x2~1x10 | 2.54mm **1×N 公排针**（N = 2…10 共 9 档；直插；焊盘 φ2.0/孔 φ1.0，**1 脚 = 方环**；脚名 = `1`…`N`；几何出处 = Fritzing 核心库 3 脚 0.1in 公排针） | `fzpz/PinHeader-*.fzpz` |
| NetLabel-Pad | 网络标签式接口焊盘：原理图显示信号名、PCB 为大圆通孔焊盘（φ3mm/孔φ1.2mm，可插 2.54 排针） | `fzpz/NetLabel-Pad.fzpz` |
| ThermalPad-QFN20 | QFN20 的**散热盘底托**：1.65×1.65 mm 铜块 ＋ 3×3 个 Ø0.20 通孔热过孔（外径 Ø0.40、间距 0.50）。**放顶层、对准 QFN 的 EPAD** —— 芯片那面的 EPAD 焊盘在 QFN 件里，本件负责双面散热铜＋通孔（Fritzing 里同一个件做不到「引脚单面＋中心盘双面」，见 `svg/CH32V002F4U6/gen_part.py` 头注）。**原理图符号（2027-01-02 改）**：8×8 方盘 ＋ 3×3 过孔点 ＋ **向下的引脚**（`k=1`，脚位 `6,13`）；位号前缀 **`HS`**，实例写 **`HS_U1`**（=「前缀_归属元件号」，见 `docs/schem-drawing-rules.md` B6.4） | `fzpz/ThermalPad-QFN20.fzpz` |
| NFC Coil | 13.56MHz NFC 感应线圈（PCB 螺旋，20mm、6 匝，通孔）。**2027-01-02**：引出线改从**钻孔边**起画、铜线加 `stroke-linecap="round"`（`docs/pcb-rules.md` §9）| `fzpz/NFC-Coil.fzpz` |
| NFC Coil (big bore) | 13.56MHz NFC 感应线圈**大空心版**（2027-01-01）：同一圈 6 匝 / 0.2mm / `OUTER_R` 10.0，但 `INNER_R` 4.0→**5.3**（空心 ⌀10.6）、6 圈全部外推 ⇒ 感生电压（∝Σr²）估 **+16%**（不减匝就不掉电压），空心区 ⌀8.6→⌀11.3（线圈投影里唯一能打过孔/放通孔件的地方）；**两端焊盘 = 2.54 排针盘**（⌀2.0 / 孔 ⌀1.0，与 `NetLabel-Pad` 同规格）、**都落在同一张 2.54 网格上**：内盘 `(3.85, 0)`、外盘 `(11.47, −2.54)`（Δx=7.62、Δy=−2.54 各是 2.54 的整数倍；外盘**故意偏出螺旋那条射线一格** —— 同列两针在面包板上是**同一条 5 孔 bus**，会把线圈短路，见 `docs/pcb-rules.md` §8）；canvas 26×26（外盘伸到 r=12.47）、丝印圆在外盘那一侧留 ±8° 缺口。生成器复用 `svg/NFC-Coil/gen_part.py`（只覆盖几何常数）。**2027-01-02**：`SPIRAL_END_DEG` = 外盘极角（−12.49°）⇒ 外端引出线改**径向**（原来斜弦跟切线夹 30.8° 锐角）；引出线从**钻孔边**起画；铜线加 `stroke-linecap="round"`（见 `docs/pcb-rules.md` §9）| `fzpz/NFC-Coil-I10p6.fzpz` |
| NFC Coil (tight 14.7) | 13.56MHz NFC 感应线圈**紧绕版**（2027-01-02 晚）：6 匝 / 0.2mm 铜 / **匝间 0.2 mm（节距 0.4 mm）**；`OUTER_R` 9.75（不是 10.0）+ `INNER_R` 7.35 ⇒ **空心 ⌀14.7、外径 ⌀19.5**；两盘同 `NFC-Coil-6T-I10p6`（`(3.85,0)` / `(11.47,−2.54)`，2.54 网格、⌀2.0/孔⌀1.0）⇒ 板上**布线不用动**。★ 为什么不让外径留在 20（空心 ⌀15.2）：`check_coil_clear.py` 查出顶层 `LED_DIN` 那根线原来**钻在旧线圈最外两匝的缝里**（旧缝 0.583 ✓），缝收到 0.197 就**压在最外匝上** ✗，而让开它的走线要挪 BR+ 的过孔、无位可挪；故收外径 0.25 mm 换 0.25 mm 净距（其余同 `../NFC-Coil/gen_part.py`）| `fzpz/NFC-Coil-I14p7.fzpz` |
| PB86-A0 | PB86-A0 按键（黑/蓝/灰/绿/红/黄 6 色）。★ 2026-12-14：**红色那颗的 `moduleId` 改成干净的 `PB86-A0-RED`**（原来只有它是裸 `PB86-A0`，与文件名/标题都对不上 ⇒ Fritzing 里显示成 "PB86-A0" 而不是 "-RED"）；其余五色仍是导入时的 `PB86-A0-<COLOR>_<hash>_<n>`（可用 `tools/rename_moduleid.py --to …` 同样清掉） | `fzpz/PB86-A0-*.fzpz` |
| PC817_SOP4 | Sharp PC817 光耦（SMD） | `fzpz/PC817_SOP4.fzpz` |
| RJ45-8P8C | RJ45 网口（8P8C 直插，本体 11.63×27.00mm；面包板 = 绿色转接板） | `fzpz/RJ45-8P8C.fzpz` |
| RJ45-8P8C rev.1 | RJ45 网口修订版（模块本体改 11.63×22.00mm；moduleId=`RJ45-8P8C_rev_1`） | `fzpz/RJ45-8P8C_rev_1.fzpz` |
| RT6150AGQW | 电流模式降压-升压 DC/DC（WDFN-10L 3×3） | `fzpz/RT6150AGQW.fzpz` |
| RT6150AGQW rev.1 | 电流模式降压-升压 DC/DC（WDFN-10L 3×3，写实工业风修订版；moduleId=`RT6150AGQW_rev_1`，EP 散热焊盘独立编号 11） | `fzpz/RT6150AGQW_rev_1.fzpz` |
| RT9013 / RT9193 | 低压差 LDO（SOT-23-5） | `fzpz/RT9013.fzpz`、`RT9193.fzpz` |
| Resistor-01005~2512 | SMD 电阻（01005/0201/0402/0603/0805/1206/1210/1812/2010/2512；**全部五色环**，见 AGENTS §5） | `fzpz/Resistor-*.fzpz` |
| Capacitor-0402 | SMD 陶瓷电容 0402（默认属性 **100nF / 25V / X7R / ±10%**，值可在 Fritzing 里改；焊盘 = 同封装电阻的 land pattern；面包板 = Fritzing 自带电容的面包板） | `fzpz/Capacitor-0402.fzpz` |
| Capacitor-0603 | SMD 陶瓷电容 0603（同上默认属性；★ **焊盘/丝印 = 本库紧凑 land pattern**（0.65×0.80mm、脚距 1.45mm）✓ —— **不是** Fritzing 自带 0603 电容那颗肥盘（1.20×1.10）✗；像素板 R1/C1 用 ✓） | `fzpz/Capacitor-0603.fzpz` |
| Supercap-0.47F | 法拉电容（超容）**0.47F 5.5V** —— 凯美 C 型 **Φ13×6.5mm**、引线距离 **5mm**（型号 `SE-5R5-D474VYC3H`；默认属性 `capacitance` = **0.47F**，可在 Fritzing 里改；**有极性** ⇒ 原理图用 Fritzing 自带**极性**电容符号；尺寸出处 = 厂商《产品规格书》p4） | `fzpz/Supercap-0.47F.fzpz` |
| Supercap-1.5F | 法拉电容（超容）**1.5F 5.5V** —— 凯美 C 型 **Φ20.5×7mm**、引线距离 **6mm**（型号 `SE-5R5-D155VYC3G`；★ 6mm **不是** 2.54 的整数倍 ⇒ 插面包板需微掰引线） | `fzpz/Supercap-1.5F.fzpz` |
| SAM8108 | 开关机 IC（SOT23-6） | `fzpz/SAM8108.fzpz` |
| SHC0420~SHC1265 | 模压功率电感（0420/0520/0630/1040/1250/1265） | `fzpz/SHC*.fzpz` |
| SK-12D02VG3 | 滑动开关（SPDT，5 脚 = 3+2；本体 8.6×4.4×4.7mm；脚位从左到右 = **5 1 2 3 4**，2 = 公共端；**拨柄中深灰 `#8a8a8a` ＋ 深灰描边**（2027-01-01 用户定：原来 `#e8e8e8` 近白，在面包板白底上看不出拨杆）；拨柄画在本体**右半**（= 接 pin3 那一档）；**2027-01-02：4、5 脚（两只金属壳固定脚）同一条 `<bus id="SHELL">`** —— 实物是一片导电的金属壳，接一只即等于都接了 ✓） | `fzpz/SK-12D02VG3.fzpz` |
| MSK12C02 | **超薄贴片滑动开关（SPDT，7 焊盘 = 3 信号 + 4 壳脚；本体 8.0×2.85×1.4mm）**；引脚 1/2(公共)/3 间距 2.25+1.5+3.0mm，壳脚 4 共地（**2027-01-02：4 只壳脚各是一只 connector（`connector3..6`）＋ 同一条 `<bus id="SHELL">`；只有 `connector3` 带原理图/面包板视图**，接它一只即等于接了整片壳 ✓，另 3 只只在 PCB 上，靠 bus 继承同网）；2 个 Ø0.85 定位柱需板级 Ø0.9 孔；立创 C431540/C431541；面包板视图 = 4 针 2.54mm 转接板 | `fzpz/MSK12C02.fzpz` |
| SM5206 | 锂电充电驱动（esop8） | `fzpz/SM5206.fzpz` |
| SM5701 | DC-DC（0.9–6.5V 输入，3.3V 输出，SOT23-3） | `fzpz/SM5701.fzpz` |
| SMA-PJ1.7-L9.5 | SMA 天线母座连接器（直插，L9.5，SIG+GND×4；面包板=绿色转接板） | `fzpz/SMA-PJ1.7-L9.5.fzpz` |
| SS34 | 梃基整流二极管（DO-214AC / SMA） | `fzpz/SS34.fzpz` |
| SOD-123 / SOD-323 / SOD-523 | 肖特基整流二极管（1N5819，SMD） | `fzpz/SOD-*.fzpz` |
| SOD-123FL | 瞬态电压抑制 TVS 二极管（SMD） | `fzpz/SOD-123FL.fzpz` |
| TVS-Ada2P | **ESD 钳位管焊在 2 针 2.54 mm 排针上**（实物做法：SOD-323 横焊在两根针的顶端；**两针正好 100 mil** ⇒ 直接跨相邻两孔，如 Y/Z 导轨、`J1` 的 5 V/GND 两列）✓ 默认料号 **`PESD5V0S1BA`**（SOD-323、**双向** ⇒ 脚 `1`/`2` 不分极性；35 pF、5 nA typ、130 W；信号脚可换 `TPD1E05U06` 0.42 pF）★ **PCB 视图 = SOD-323 本身的贴片焊盘**（0.7×0.7 mm、2.15 mm 间距，与库里 `SOD-323` 同一套数）—— 排针只是面包板载体，上板焊的是管子 ✓ | `fzpz/TVS-Ada2P.fzpz` |
| TPD4E05U06 | **TI 4 路 ESD / TVS 阵列**（订购料号 `TPD4E05U06DQAR`，USON-10 / DQA 2.5×1.0 mm、0.5 mm 间距；VRWM 5.5 V、漏电 0.01 nA typ / **10 nA max @VIO 2.5 V**、Cj 0.5 pF typ、±12 kV 接触 / ±15 kV 空气、钳位 10 V @ 1 A TLP；立创 C138714）。脚：1=D1+ 2=D1‑ 3=GND 4=D2+ 5=D2‑ 6/7/9/10=NC（**只在 PCB 有焊盘**，可悬空、也可接地当直通布线）8=GND（3 / 8 是 0.4 mm 加宽焊盘）；"尽量靠近连接器放置"、**无需串阻**。★ **没有面包板视图**（USON-10 插不进面包板 ⇒ 台架用 `TVS-Ada2P`）✓ 只出原理图 + PCB | `fzpz/TPD4E05U06.fzpz` |
| SY8089 | Silergy 同步降压 DC-DC（SOT-23-5） | `fzpz/SY8089.fzpz` |
| SYB-118 | 面包板（690 孔；孔只在面包板视图里声明 ✓） | `fzpz/SYB-118.fzpz` |
| PPTC-0.5A-0603 | **自恢复保险丝（PPTC）0.5 A，0603 贴片**：Ihold 0.5 A、Itrip 1.0 A、Vmax 16 V；**面包板视图 = 两根排针（1 格 = 2.54 mm）跨着焊那颗 0603**（用户实际接法，**不用转接板** ✓）；0603 通用 land（0.90×0.95，中心距 1.60）；`svg/PPTC-0.5A-0603/` | `fzpz/PPTC-0.5A-0603.fzpz` |
| SYB-170 | **迷你面包板（170 点 = 17 列 × A–E ＋ 17 列 × F–J，无电源轨）**；孔名/网格刻意沿用 830 那套（`pin{列}{行}`、9 草图单位 = 2.54 mm）⇒ `bb_probe`/`bb_precheck` 不用改就能认。像素链 **T 节点小板**的载体 | `fzpz/SYB-170.fzpz` |
| Perfboard-60x40-19x14 | 万能板/洞洞板 60×40 mm（**双层**、19 列 × 14 行 @2.54 mm：底边 1..19、左侧 A..N；左右短边各 12 个 2×3 mm 圆角矩形焊盘；4 个 ⌀1.8 mm 安装孔；孔只在面包板视图里声明 ✓ —— 共 **290** 个连接器） | `fzpz/Perfboard-60x40-19x14.fzpz` |
| Perfboard-70x30-23x10 | 万能板/洞洞板 70×30 mm（**双层**、23 列 × 10 行 @2.54 mm：底边 1..23、左侧 A..J；左右短边各 8 个 2×3 mm 圆角矩形焊盘；4 个 ⌀1.8 mm 安装孔；孔只在面包板视图里声明 ✓ —— 共 **246** 个连接器） | `fzpz/Perfboard-70x30-23x10.fzpz` |
| Perfboard-70x50-23x18 | 万能板/洞洞板 70×50 mm（**双层**、23 列 × 18 行 @2.54 mm：底边 1..23、左侧 A..R；左右短边各 16 个 2×3 mm 圆角矩形焊盘；4 个 ⌀1.8 mm 安装孔；孔只在面包板视图里声明 ✓ —— 共 **446** 个连接器） | `fzpz/Perfboard-70x50-23x18.fzpz` |
| Perfboard-80x20-27x6 | 万能板/洞洞板 80×20 mm（**双层**、27 列 × 6 行 @2.54 mm：底边 1..27、左侧 A..F；左右短边各 4 个 2×3 mm 圆角矩形焊盘；4 个 ⌀1.8 mm 安装孔；孔只在面包板视图里声明 ✓ —— 共 **170** 个连接器） | `fzpz/Perfboard-80x20-27x6.fzpz` |
| Perfboard-80x60-27x22 | 万能板/洞洞板 80×60 mm（**双层**、27 列 × 22 行 @2.54 mm：底边 1..27、左侧 A..V；左右短边各 20 个 2×3 mm 圆角矩形焊盘；4 个 ⌀1.8 mm 安装孔；孔只在面包板视图里声明 ✓ —— 共 **634** 个连接器）。★ 六个规格共用一套几何规则，模板 = `svg/_perfboards/perfboard.py`（改规格只改各目录 `gen_part.py` 里的 `build(...)` 参数） | `fzpz/Perfboard-80x60-27x22.fzpz` |
| Perfboard-90x70-30x25 | 万能板/洞洞板 90×70 mm（**双层**、30 列 × 25 行 @2.54 mm：底边 1..30、左侧 A..Y；左右短边各 24 个 2×3 mm 圆角矩形焊盘；4 个 ⌀1.8 mm 安装孔；孔只在面包板视图里声明 ✓ —— 共 **798** 个连接器） | `fzpz/Perfboard-90x70-30x25.fzpz` |
| Perfboard-80x60-62x46-1.27 | 万能板/洞洞板 80×60 mm、**孔距 1.27 mm**（用户 2026-12-16 新买的那种「6X8CM 双面 1.27 间距喷锡洞洞板」✓）：**62 列 × 46 行**（行号 A..Z 之后接 AA..AT）、孔 ⌀0.65 mm、焊盘环 ⌀1.0 mm、**绿油 + 喷锡**（板 = 绿、焊盘 = 锡色）、**没有丝印**、短边**没有**那排矩形焊盘；四角 4 个 ⌀3.0 mm 安装孔（孔心距板边 3.5 mm，照商品图估的）＋四角靠边最近的 **4×4 孔格整个删掉**（`mount_block=4` —— 用户 2026-12-16 对实物数的：左上角缺 `1AT 2AT 3AT 4AT` + `1AS 1AR 1AQ` 那一片 ✓）⇒ 2852 − 4×16 = 共 **2788** 个连接器；**孔是真通孔**（even-odd 挖空，透明 ✓；孔多时按横带拆成 3 条 path，否则 Fritzing 会只挖前 ~2500 个孔 ✗）；同一套模板 `svg/_perfboards/perfboard.py`（孔距/环径/颜色/丝印 都可传参 ✓）；配它用的裸片 = `WS2812B-1010-bare-1.27` ✓ | `fzpz/Perfboard-80x60-62x46-1.27.fzpz` |
| T-Halow-RJ45 | 泰芯 HaLow + RJ45 参考板（T-Halow-RJ45 仓的参考件；不进本库预览图/元件箱） | `fzpz/T-Halow-RJ45.fzpz` |
| TFTSPI1.9in | 8 脚 1.9 寸 TFT LCD（SPI） | `fzpz/TFTSPI1.9in.fzpz` |
| TM1637 / TM1638 | LED 驱动控制 IC（带键盘扫描，sop20/sop28） | `fzpz/TM1637.fzpz`、`TM1638.fzpz` |
| TP4056 / TP4057 | 锂电充电 IC（sop8/SOT23-6） | `fzpz/TP4056.fzpz`、`TP4057.fzpz` |
| TPS63051RMWR | 降压-升压开关稳压（2.5×2.5mm，VQFN-HR-12） | `fzpz/TPS63051RMWR.fzpz` |
| TPS631000DRLR | 1.5A 高功率密度降压-升压（sot583） | `fzpz/TPS631000DRLR.fzpz` |
| TS-D014 | 卧式拨动开关 | `fzpz/TS-D014.fzpz` |
| TS3A44159PWR | 四路 SPDT / 双 DPDT 双向模拟开关（1.65–4.3V，TSSOP-16/PW） | `fzpz/TS3A44159PWR.fzpz` |
| TX-AH-R900PNR | 泰芯 802.11ah EVB 开发板（70×55mm：TXW8301 模组 + CON1/CON2/CON3/DEBUG-PORT + 左 microSD 卡板 + 右侧 USB-A；三排针同格可插面包板） | `fzpz/TX-AH-R900PNR.fzpz` |
| TX-AH-R900PNR rev.1 | 泰芯 802.11ah EVB 开发板修订版（38 脚；moduleId=`TX-AH-R900PNR_rev_1`） | `fzpz/TX-AH-R900PNR_rev_1.fzpz` |
| TXW8301 | 泰芯 802.11ah SoC（WiFi HaLow，QFN48，49 脚含 EPAD；面包板=绿色转接板，pin1 左下） | `fzpz/TXW8301.fzpz` |
| CD74HC4067 | 16 通道模拟多路选择器（TSSOP-24/PW，端子 C0~C15/SIG/S0~S3/EN/VCC/GND） | `fzpz/CD74HC4067.fzpz` |
| Crystal-3215 | 32.768KHz 石英晶振（3.2×1.5mm SMD，4 焊盘） | `fzpz/Crystal-3215.fzpz` |
| Crystal-3225 | 8MHz 石英晶振（3.2×2.5mm SMD，4 焊盘） | `fzpz/Crystal-3225.fzpz` |
| DSIC01LS-P | 直插拨码开关（SPST、2 脚；本体 4.06×6.20mm） | `fzpz/DSIC01LS-P.fzpz` |
| DPDT7x7-6P | 7.0×7.0 自锁按键开关（DPDT 双刀，6 脚：左右各 3 排针 2.0mm 针距，1 脚左下） | `fzpz/DPDT7x7-6P.fzpz` |
| TypeC16Pin | USB Type-C 连接器（16 脚） | `fzpz/TypeC16Pin.fzpz` |
| TypeC-4P-Adapter | **USB Type-C 母座 4P 转 2.54 排针 转接板**（板 **13.6 × 11.7 mm**、已焊 Type-C 母座、另一条长边 4 个 **2.54 mm 过孔**（Ø1.0 mm，**不配排针**，自己焊 1×4）；丝印左→右 `VCC D- D+ GND` ⇒ `connector0=VCC`／`1=D-`／`2=D+`／`3=GND`；**只当 5 V 电源口用**，D-/D+ 只是引出（不跑数据）；面包板图里 4 个金环离上沿 2 mm ⇒ 插上后板身朝孔排下方伸、上面剩空孔可插线；出处 = 用户 2026-12-25 YVZD 商品页图；4 视图齐） | `fzpz/TypeC-4P-Adapter.fzpz` |
| UART1.9inIPS | 1.9 寸 IPS TFT LCD（4 脚） | `fzpz/UART1.9inIPS.fzpz` |
| USB-B01 | USB-B 母座（直角直插） | `fzpz/USB-B01.fzpz` |
| ATECC608B | Microchip CryptoAuthentication 安全元件（I2C，SOIC-8；4 个功能脚 GND/SDA/SCL/VCC + 4 个 NC；面包板=绿色转接板，排针行距 7.62mm，pin1 左下） | `fzpz/ATECC608B.fzpz` |
| W25Q16JV | 16M-bit SPI NOR Flash（Winbond，SOIC-8 208-mil） | `fzpz/W25Q16JV.fzpz` |
| nanoDLA | **DreamSourceLab nanoDLA 逻辑分析仪**（8 通道、USB、24 MHz 上限；**2×5 过孔排针 / 2.54mm**：一排 `CH0 CH2 CH4 CH6 GND` **插进面包板**、另一排 `CH1 CH3 CH5 CH7 GND` 悬在中缝里；丝印**竖排 90°**、本体为竖着的 USB 棒；引脚 = 2026-12-08 用户实物丝印、尺寸 = **暂按 18×48mm**（未量，改了重跑 `gen_part.py` 即可）；**只做面包板 + icon，不带原理图 / PCB**（台面仪器、不焊到板上）） | `fzpz/nanoDLA.fzpz` |
| nanoDLA-V | 上面那颗的**中缝竖插版**（**同一个实物**，照实物重画：USB 棒竖着插，**一排进孔、另一排 2.54 mm 外落中缝**）：落孔排左→右 `GND CH6 CH4 CH2 CH0`（connector4…0）、中缝排 `GND CH7 CH5 CH3 CH1`（connector9…5，编号与 `nanoDLA` **同号**；**左右顺序 = 用户 2026-12-16 对着实物实测**，旧件画反了）；本体按用户 2026-12-16 照片实测 **53×24 mm**（外壳，不含 USB-A 头）；画法同 `WCH-LinkE-V`（落孔排在 `y=0`、中缝排在 `y=+2.54 mm`、本体朝下、USB-A 在最下端）；**只做面包板 + icon** | `fzpz/nanoDLA-V.fzpz` |
| WCH-LinkE | WCH 官方 **USB 调试器/烧录器（Type-C 版）**（板 42×16.5×1.6mm，**Type-C 座** + 按键 `IAP`/`MODE` + **2×5 卧式排针、2.54mm 脚距**；**上层** `RX/TX/GND/3V3/RST`、**下层** `CLK/DIO/GND/3V3/5V0`（`CLK`=SWCLK、`DIO`=SWDIO）；引脚 = 2026-10-18 用户实物口述、尺寸 = 用户卡尺实测；面包板图 = **用户手改版**（`byhand_export` 出 `byHand_tables.py` ✓）；**只做面包板 + icon，不带原理图 / PCB**（台面工具、不焊到板上）） | `fzpz/WCH-LinkE.fzpz` |
| WCH-LinkE-V | 上面那颗的**竖插版**（**同一个实物**，画的是它真正插在面包板上的姿态 —— 2×5 卧式排针上下叠着 ⇒ 板子竖着、**一排进孔、另一排落中缝**）：落孔排**左→右**`5V0 3V3 GND DIO CLK`、中缝排`RST 3V3 GND TX RX`（`connector` 编号与 `WCH-LinkE` **同号**）；引脚顺序 = 2026-12-16 用户实测；画法照 `nanoDLA`（板体朝下、Type-C 在最下端、丝印竖排）；**只做面包板 + icon** | `fzpz/WCH-LinkE-V.fzpz` |
| XC6206P332MR | 3.3V 低压差线性稳压器 LDO（Torex XC6206 系列，SOT-23-3，200mA；面包板=淘宝式转接板，排针 2/3/1=VOUT/VIN/GND） | `fzpz/XC6206P332MR.fzpz` |
| WS2812B-1010 | 1.0×1.0mm 可寻址 RGB LED（内置驱动，4 个底面焊盘、0.40mm 网格） | `fzpz/WS2812B-1010.fzpz` |
| WS2812B-1010-bare-1.27 | 上面那颗**1010 裸片**的 **1.27 mm 孔距版**（配 `Perfboard-80x60-62x46-1.27` 那两片 1.27 mm 洞洞板；2026-12-16 用户拿 2020 / 1010 试过板子后定「1010 更适合 1.27 mm 板」，**2.54 mm 那版不要了**）：芯片 1.0×1.0mm 画正中间、4 个焊盘（0.45mm、中心距 0.85×0.85mm），**4 个连接点改成 1.27×1.27mm 的四个角**（= 1.27 板的孔心）⇒ 焊盘离孔心只有 **0.21mm/轴**（斜 0.30mm），压在 ⌀1.0mm 铜环上 ⇒ 上锡就通 ✓；锡点/锡桥跟着孔距缩小（不然 4 颗锡点会糊成一团）；引脚与转接板版同号：0=DO 左上、3=VDD 右上、1=GND 左下、2=DI 右下；原理图/PCB 照抄转接板版 | `fzpz/WS2812B-1010-bare-1.27.fzpz` |
| WS2812B-2020 | 2.0×2.0mm 可寻址 RGB LED（内置驱动） | `fzpz/WS2812B-2020.fzpz` |
| WS2812B-2020-bare | 上面那颗的**裸片版**（**没有绿色转接板**；2026-12-16 用户提：2020 是直接焊在洞洞板上、再拖 3 根线来测的）：芯片 2.0×2.0mm 画正中间、4 个焊盘（0.7mm、中心距 1.10×1.83mm），**4 个连接点在 2.54×2.54mm 的四个角**（= 洞洞板孔心）＋ 锡桥（实物：焊盘离孔心 0.80mm、压在铜环上 ⇒ 上锡就通 ✓）；引脚同号：0=DO 右上、1=GND 左上、2=DI 左下、3=VDD 右下；几何规则集中在 `svg/WS2812B/_bare.py` | `fzpz/WS2812B-2020-bare.fzpz` |
| WS2812B-5050 | 5.0×5.0mm 可寻址 RGB LED（内置驱动） | `fzpz/WS2812B-5050.fzpz` |
| WS2812B-5050-bare | 上面那颗的**裸片版**（**没有绿色转接板**；2026-12-16 用户问「5050 也能这么用吗」⇒ 能 ✓）：本体 5.0×5.0mm、焊盘 **1.5×1.0mm**、中心距 4.90×3.20mm ⇒ 摆在 2×2 孔格（5.08×2.54）正中时焊盘离孔心只有 **0.09 / 0.33mm**（比 2020 的 0.80mm 还近）⇒ 上锡就通 ✓；4 个连接点仍在 2.54×2.54 的四个角（= 洞洞板孔心），⚠ 本体 5×5 会把那 4 颗孔**盖住**（实物如此，从铜面那侧焊）；引脚同号：3=VDD 左上、0=DO 右上、2=DI 左下、1=GND 右下 | `fzpz/WS2812B-5050-bare.fzpz` |
| WS2812B-5050-4x4 | 4×4 可寻址 RGB LED 矩阵模块（5050 灯珠，~30×30mm，排针 GND/5V/DIN/GND + 独立 DOUT） | `fzpz/WS2812B-5050-4x4.fzpz` |
| YC164 | 排阻（YC164，8 脚） | `fzpz/YC164.fzpz` |
| SMT-SW-PTS-820 | C&K **PTS820** 系列贴片轻触开关（**SPST 常开**、瞬时动作；本体 **3.9×2.9mm**、高 **H=2.0mm**、J 型端子、两端中心距 **4.15mm**；面包板=绿色转接板 7.62×11.43mm、两根 2.54mm 排针在下排内侧标 1/2） | `fzpz/SMT-SW-PTS-820.fzpz` |

另：`svg/NFC-Coil/coil_4x4_array.svg` 为 φ19mm 4×4 阵列铜层 SVG（非独立元件）。

## ★ 本地部署：四步装齐（本库件 ＋ 第三方件 ＋ 元件箱 ＋ 箱顺序）

换机器 / 重装 Fritzing 后，按这四步就能让「我的元件」和本仓一致 ✓：

```bat
py -3.13 tools\check_deploy.py --fix        :: ① 本库件（按 moduleId 落到正确路径，覆盖前自动备份）
py -3.13 tools\deploy_ext_parts.py          :: ② 第三方件（清单见 tools/ext_parts.py，先核 SHA-256 再装）
py -3.13 tools\make_fzb.py                  :: ③ 元件箱（分类小节与 README 的预览图同源）
py -3.13 tools\order_bins.py --write        :: ④ 箱顺序：Core → 本库 7 个箱 → 其余（⚠ 先关 Fritzing）
```

重启 Fritzing 生效 ✓。

### ① 本库件：`check_deploy.py`

按 `.fzp` 自己声明的 `moduleId` / `image=` 反推 Fritzing 的真实路径（`parts/user/<moduleId>.fzp`
＋ `parts/svg/user/<view>/<名>.svg`），**不假设**仓库文件名就是 MINE 里的文件名 ✓
（踩过的坑：照仓库名拷贝 ⇒ MINE 里多一份没人引用的残留、真正被引用的那份还是旧的 ✗）。

### ② 第三方件：`deploy_ext_parts.py`（2026-12-11 加）

开发中会用到的**第三方件**（如 `RFID-RC522-v3.fzpz`）零散分布在各家仓库里，本仓**只登记清单**
（`tools/ext_parts.py`：URL ＋ **SHA-256** ＋ **许可** ＋ 用途），**文件本体不入库** ✓ ——
`AGENTS.md` §8：不是我创建的素材入库即无授权传播 ✗。

★ 安装时会顺手做**图层归一化** ✓：第三方件的 svg 常常没有 Fritzing 的具名图层
（`<g id="breadboard">` 等），而 **Fritzing 导出 SVG 只画具名图层** ⇒ 不补的话导出的图里
**只剩针脚圈** ✗。脚本把 `breadboard` / `icon` / `schematic` 三个视图的内容包一层具名 `<g>`
（图形一个都不动 ✓；`pcb` 要 copper0/copper1 两层，硬包会放错层 ⇒ 跳过 ✓）。

```bat
py -3.13 tools\deploy_ext_parts.py --list          :: 看清单（不联网）
py -3.13 tools\deploy_ext_parts.py --check         :: 只核对 MINE 里是否已装且一致
py -3.13 tools\deploy_ext_parts.py --force         :: 已装也重装（先备份 ✓）
py -3.13 tools\deploy_ext_parts.py --pin           :: 下载并打印 SHA-256（往清单里补校验值用）
```

纪律（脚本会拦 ✓，不是靠自觉）：

| 规矩 | 行为 |
|---|---|
| 许可不明（空 / `?` / `unknown`）| **拒绝安装** ✗（AGENTS §4）|
| 清单里没有 `sha256` | **拒绝安装** ✗ |
| `sha256` 与下载到的文件不符 | **拒绝安装** ✗ 并打印两个值（上游换了文件 ⇒ 人工看一眼再改表 ✓，不静默跟着变）|
| 覆盖已有文件 | 先备份到 `Documents\Fritzing\_deploy_backup_<时间戳>\` ✓（不删 ✗）|
| 下载缓存 | `_extcache/`（已 gitignore ✓，装一次以后离线也能重装 ✓）|

当前清单：**`RFID-RC522-v3`**（miguelbalboa/rfid，**Unlicense**，台架 RC522 场源要用它的面包板视图）。
装好后**会进元件箱**（见下一步）：`modules` 箱末尾多一节「第三方件（tools/ext_parts.py）」✓
（第三方件**不进预览图** —— 本仓没有它们的 icon 源文件 ✗）。

### ③ 元件箱：`make_fzb.py`

把 README 里的分组变成 Fritzing 侧栏的箱（细节见上面「元件预览」一节）。
★ 第三方件**也进箱** ✓（`tools/make_fzb.py` 的 `EXT_SECTIONS`，名字要对得上 `ext_parts.py` 的 `id`；
没装就列在「未装」里并提示去跑 `deploy_ext_parts.py` ✓）。

## ★ 配套工具：PCB 版本差异视图（VS Code 扩展）

## ★ 配套工具：PCB 版本差异视图（VS Code 扩展）

改板子时最想知道的一句话是「**这一版跟上一版到底差在哪儿**」✓ —— 本库自带一套工具回答它：

- `tools/diff_revs.py` ⇒ **一张叠合差异图**（**色相 = 层**：顶层橙 ✓ / 底层蓝 ✓；
  **深浅 = 版**：浅 = 旧 ✓ / 深 = 新 ✓；丝印/板框/位号 = 中性灰 ✓）＋ **差异清单**
  （哪个脚挪了几毫米 ✓、每张网被分成几块铜 ✓、过孔 ✓）；
- `tools/render_revs.py` ⇒ 把每一版都渲成图 ⇒ 也能用 VS Code 原生「比较选中的文件」并排看 ✓；
- 配套 **VS Code 扩展**把「图」和「清单」合成**一个界面** ✓，而且**点清单里一条 ⇒ 图上高亮那处变化** ✓
  （旧位置空心圈 ✓ / 新位置实心圈 ✓ / 虚线 ＋ Δmm ✓ / 其余变淡 ✓）：

![差异视图示例](tools/vscode-diff/sample-diff.png)

**装**（一条命令装进你的 VS Code ✓，不用打包 `.vsix` ✓）：

```
tools\install_diff_ext.cmd          # 装完 Ctrl+Shift+P → Reload Window 即生效
```

**用**：资源管理器里**双击** `diff\diff-*.md` ✓，或命令面板 → `Pixel 差异: 比较两版` ✓
（要不要清单 ⇒ 给两个 `.fzz` ✓；含 **Fritzing 导出的 svg** 也能比 ✓，那种只出图 ✓）。

**一页一页翻着看** ✓：命令面板 → `Pixel 差异: 幻灯片` ⇒ 把所有差异按**版本号**串成一串 ✓，
`⟨上一条` / `下一条 ⟩` ✓、键盘 **←/→** ✓、**▶ 自动播放**（间隔可填 ✓、空格暂停 ✓），
**点清单一条照旧高亮** ✓。

**别的电路设计里也能用** ✓：扩展是**装一次全局**的 ✓（任何工作区都有这三个命令 ✓），
新项目一般只需两个设置（`pixelDiff.projectDir` / `pixelDiff.fzzPattern` ✓），认不准也能自动找 ✓
—— 怎么移植见 [`tools/vscode-diff/README.md`](tools/vscode-diff/README.md) ✓。

★ 工具细节、参数（`--dir` / `--pattern` / `--nets` ✓）、以及"坐标换算只有一份"等规矩，
见 [`tools/README.md`](tools/README.md) 的「VS Code 扩展」与「版本对比 / 长跑」两节 ✓。
卸载：`tools\install_diff_ext.cmd uninstall` ✓。

## 开发指南

做新部件（TS3A44159 等）前必读：[Fritzing 自定义部件开发指南](docs/part-dev-guide.md)

**好看的 icon 最后一手可以自己改**：抄厂商图纸 + 上色做出来的 icon，最后往往要在 Inkscape 里微调
（形状 / 颜色 / 该留白的地方）。改 `svg/<部件>/svg.icon.<部件>_icon_byHand.svg`（草稿，不入库），再跑

```bash
python tools/byhand_icon.py svg/MX-1.25-3P-V     # 手工版 → byHand_icon.py（纯数据，入库）
python svg/MX-1.25-3P-V/gen_part.py              # 生成器逐字采用你的版本
```

生成器**有手工版就用手工版**，所以重跑脚本不会再覆盖你的改动 ✓。

下面这**三个立贴母座**都是照这条路做出来的 —— 俯视图 1:1 抄自厂商图纸、上色，再在 Inkscape 里手工修
（米黄塑料本体 + 银色针脚/卡脚 + 银灰斜面）。**三张图同一比例**，所以画面上的大小 = 三者真实大小之比：

| [MX-1.25-3P-V](svg/MX-1.25-3P-V/svg.icon.MX-1.25-3P-V_icon.svg) | [PH-2.0-3P-V](svg/PH-2.0-3P-V/svg.icon.PH-2.0-3P-V_icon.svg) | [SH-1.0-3P-V](svg/SH-1.0-3P-V/svg.icon.SH-1.0-3P-V_icon.svg) |
|---|---|---|
| <a href="svg/MX-1.25-3P-V/svg.icon.MX-1.25-3P-V_icon.svg"><img src="svg/MX-1.25-3P-V/svg.icon.MX-1.25-3P-V_icon.svg" alt="MX-1.25-3P-V 的 icon（1.25mm 3P 立贴母座）" width="190"></a> | <a href="svg/PH-2.0-3P-V/svg.icon.PH-2.0-3P-V_icon.svg"><img src="svg/PH-2.0-3P-V/svg.icon.PH-2.0-3P-V_icon.svg" alt="PH-2.0-3P-V 的 icon（2.0mm 3P 立贴母座）" width="219"></a> | <a href="svg/SH-1.0-3P-V/svg.icon.SH-1.0-3P-V_icon.svg"><img src="svg/SH-1.0-3P-V/svg.icon.SH-1.0-3P-V_icon.svg" alt="SH-1.0-3P-V 的 icon（1.0mm 3P 立贴母座）" width="119"></a> |
| **1.25mm** 3P　icon 8.65×4.12mm | **2.0mm** 3P　icon 9.96×7.45mm | **1.0mm** 3P　icon 5.43×4.00mm |

> 这三个都是**完整四视图**元件（icon / 面包板 / 原理图 / PCB 都已入库）；它们的 **PCB 焊盘尺寸与位置不是按 icon 量的**，
> 而是照嘉立创（成熟库）同规格封装定的 land pattern（MX ← `MX1.25-8P`、PH ← `CONN-SMD-PH2.0-1X3PW`、
> SH ← `SH1.0-3P-L`），规则见 [`AGENTS.md`](AGENTS.md) §10 第 16 条（PCB 焊盘 / 丝印的硬规矩）。

工具细节、以及另一条路（手工版导出**结构化表** `byHand_tables.py`，适合"图形由元件拼出来"的模组类）
见 [`tools/README.md`](tools/README.md)。

## ★ 2026-10-10：`SH-1.0-3P-V` 的丝印**漏进铜层** ✗ ⇒ 已修 ✓

**现象** ✓（用户从 Fritzing 导出 Gerber 后，`tools/gerber_check.py` 实测）：`pixel-pcb-v83_copperBottom.gbl`
的底铜里多出 **14 段 Ø0.12 mm** 的细线 ✗，与旁边 J2 的 24 mil 走线只隔 **0.0906 mm = 3.57 mil**（< 5 mil 下限 ✗）
⇒ **整批 Gerber 判「不可送板」** ✗。

**根因** ✓：`SH-1.0-3P-V` 的 pcb svg 把 `<g id="silkscreen">` **嵌在** `<g id="copper1">` **内部** ✗
—— `.fzp` 的 `pcbView` **只声明图层**（`copper1` / `silkscreen` ✓）、**不声明"哪块图形属于哪层"** ✗，
归属是 Fritzing 读 SVG 时按**组的 id** 认的 ✓ ⇒ 嵌在铜组里 ⇒ 那 7 条丝印线**被当铜导出** ✗
（每个实例 7 条 × `J1`/`J2` 两实例 = **14 段** ✓）。对照件 = `WS2812B-1010` ✓：它的
`<g id="silkscreen">` 与 `<g id="copper1">` 是**兄弟**（平级 ✓）⇒ 没这问题 ✓。

**改了什么** ✓（只改**层级** ✗，几何 / id / 线宽 / transform **一字未动** ✓）：

| 文件 | 改动 |
|---|---|
| `svg/SH-1.0-3P-V/gen_part.py` | `pcb_svg()`：丝印组**移出**铜组 ⇒ 与 `copper1` 平级（并写进函数注释与仓规 ✓） |
| `svg/SH-1.0-3P-V/svg.pcb.SH-1.0-3P-V_pcb.svg` | 重跑生成器后的产物（`silkscreen` 从 `copper1` 里挪到 `<svg>` 根下 ✓） |
| `fzpz/SH-1.0-3P-V.fzpz` | 同上（重打包 ✓）；★ 面包板 / 原理图 / icon 三个视图**逐字节未变** ✓（生成器可复现 ✓） |
| `tools/silk_nest_check.py`（新） | 「丝印组嵌在**任何组**里」的**扫描器 ＋ 硬闸门** ✓：判据只有一句（**丝印组必须是铜组的兄弟** ✓ ⇒ 实现口径 = **直接挂在 `<svg>` 下** ✓）；**无白名单** ✗（`KNOWN` 台账 2026-10-10 第二轮已**清空** ✓、`--baseline` 已删 ✗）⇒ 全库任何零件违例都**报错** ✗；已进 `tools/tests/run_all.py` ✓ |

**前后 XML**（`svg.pcb.SH-1.0-3P-V_pcb.svg`，只贴形状部分 ✓）：

```diff
   <rect id="connector2pad" connectorname="3" x="0.750" y="2.384" width="0.50" height="1.20" .../>
-  <g id="silkscreen">
-   <line x1="-2.667" y1="2.600" x2="-1.480" y2="2.600" ... stroke-width="0.12" .../>
-   …（共 7 条）…
-  </g>
+ </g>
+ <g id="silkscreen">
+  <line x1="-2.667" y1="2.600" x2="-1.480" y2="2.600" ... stroke-width="0.12" .../>
+  …（共 7 条）…
  </g>
 </svg>
```

**复验** ✓（两路 ✓）：① 库仓 `tools/tests/run_all.py` ⇒ **exit 0** ✓；
② `tools/silk_nest_check.py` ⇒ 本件已不在名单里 ✓、台账外**新**的 **0** 个 ✓；
③ 项目仓里重新导出/复验后，底铜最小铜↔铜间距 **0.0906 mm（3.57 mil）→ 0.1414 mm（5.57 mil）** ⚠
（仍在嘉立创可做区内 ✓）、孤立铜岛 **8 → 0** ✓、
`gerber_check` 判 **「可送板」（exit 0）** ✓ —— 数据与操作步骤见
`AuroraTessellation-NFC/hardware/pixel/README.md` §五十三 ✓。

> ⚠ **遗留**（本轮**未处理** ✗，等用户点头 ✓）：上面那 7 件同样是老写法 ✗。它们的丝印线**也会**
> 被当铜导出 ✗，只是那几块板/那些位置凑巧没踩到 5 mil 下限 ✓ —— 要用时先跑
> `py -3.13 tools\silk_nest_check.py` 看有没有新的 ✓，改动方式与本件**同一处、同一种** ✓。
> ⇒ **2026-10-10 第二轮已把这 7 件全部修好 ✓、台账已清空 ✓**，见下一节 ✓。
> ⚠ **另一条**：本件的丝印线宽 0.12 mm **< 嘉立创丝印下限 0.15 mm** ⚠ ⇒ 可能印不清（`silkBottom`
> 有 0.12 mm 真丝印线的 ⚠ 提示 ✓）—— 那是**另一个问题** ✗，本轮不动 ✓。

## ★ 2026-10-10（第二轮）：另有 **7 件**同一老写法 ⇒ **全部修好** ✓ ＋ 台账**清空** ⇒ **硬闸门** ✓

上一节修 `SH-1.0-3P-V` 时盘点出**另有 7 件**同病（`<g id="silkscreen">` 嵌在 `<g id="copper1">` 里 ✗）：

| 件 | 丝印组嵌在 | 丝印组里的图元 | 铜组里**别的**非铜组 ✗ |
|---|---|---|---|
| `Crystal-3215` | `copper1` | **1** 个 `<rect>`（本体框） | 无（只有丝印这一处 ✓） |
| `Crystal-3225` | `copper1` | **1** 个 `<rect>` | 无 ✓ |
| `FPC-05F-12P-H15` | `copper1` | **1** 个 `<path>`（本体轮廓，挖了 3 个缺口） | 无 ✓ |
| `MX-1.25-2P-H` | `copper1` | **7** 条 `<line>` | 无 ✓ |
| `MX-1.25-3P-V` | `copper1` | **5** 条 `<line>` | 无 ✓ |
| `PH-2.0-3P-V` | `copper1` | **9** 条 `<line>` | 无 ✓ |
| `USB-B01` | `copper1` | **6** 条 `<path>` | 无 ✓ |

**改法** ✓（与 `SH-1.0-3P-V` **完全同一套** ✓）：改**生成器**（✗ 不是只改产物 ✗）——
`svg/<件>/gen_part.py` 的 `pcb_svg()` 里把 `<g id="silkscreen">` **移出**铜组、放到与
`<g id="copper1">` **平级** ✓。★ **只挪层级** ✗：id / 几何 / 坐标 / 线宽 / `transform` / **组内顺序**
**一字未改** ✓（机器证据见下 ✓）。7 件的铜组里**没有**别的非铜组（`outline` / `breadboard` 之类 ✗）
—— 逐个查过 ✓，**只有 `silkscreen` 这一处 ✗**（上表 ✓）。

**自证** ✓（三路 ✓）：
1. **其它视图逐字节未变** ✓：`sha256` 对比 ⇒ 7 件的 `svg.icon.*` / `svg.breadboard.*` /
   `svg.schematic.*` ＋ `part.*.fzp`（＋ `byHand_icon.py` / `icon_art.py` ✓）
   **哈希与改前完全一致** ✓（只有 `svg.pcb.*` 与 `fzpz/*.fzpz` 变 ✓）；
2. **pcb svg 的 diff 只有"层级挪动"** ✓：去所有缩进空白后，把新文件里的丝印块**搬回老位置**
   ⇒ 与老文件**逐字复现** ✓（`_scratch/verify_silk.py` ✓ —— 叶子图元逐字相同 ✓、元素属性多重集相同 ✓、
   丝印的父元素 = `svg` ✓）；`fzpz` 逐条目比 ⇒ 每个 zip **只有 `svg.pcb.*.svg` 那一条变** ✓
   （`_scratch/verify_fzpz.py` ✓）；
3. **闸门复跑** ✓：`py -X utf8 tools\silk_nest_check.py` ⇒ **违例 0** ✓（这 7 件已不在名单里 ✓）。

**前后 XML**（`Crystal-3215` ✓）：

```diff
   <rect id="connector1pad" x="0.75" y="-0.90" width="1.00" height="1.80" fill="#F7BD13" stroke="none"/>
-  <g id="silkscreen">
-   <rect x="-1.90" y="-1.05" width="3.80" height="2.10" fill="none" stroke="#f0f0f0" stroke-width="0.08"/>
-  </g>
+ </g>
+ <g id="silkscreen">
+  <rect x="-1.90" y="-1.05" width="3.80" height="2.10" fill="none" stroke="#f0f0f0" stroke-width="0.08"/>
  </g>
 </svg>
```

（`FPC-05F-12P-H15` 同形 ✓：`<g id="silkscreen">` 连同它唯一的 `<path>` 从 `copper1` 里挪到平级 ✓。）

**改前/改后对照图** ✓（本地、未入库 ✓ —— `_scratch/silk_demo/` ✓）：
`MX-1.25-3P-V_silk_move.png`、`USB-B01_silk_move.png`、`FPC-05F-12P-H15_silk_move.png`
⇒ 一眼可见"**上排铜层少掉那几条红线** ✓、**下排丝印层多出那几条线** ✓"（红 = 改前被当铜导出的 0.12 mm 丝印线 ✗）（`_scratch/silk_demo.py` ✓）。

**硬闸门** ✓：`tools/silk_nest_check.py` 的 `KNOWN` 台账**清空** ✓、`--baseline` 也**删掉** ✗
⇒ 从此**任何**零件"丝印不是铜的兄弟"都**报错** ✗（✗ 不留白名单 ✗）；实现口径 = 判据的等价硬写法
（丝印组必须**直接挂在 `<svg>` 下** ✓ ⇒ 嵌进**任何**组都报 ✓）；并新增
`tools/tests/silk_nest_selftest.py` ✓（合成局 5 例 ＋ 自闭合防假阳性 2 例 ＋ **全库 235 个 pcb 视图违例 0** ✓）
⇒ `py -X utf8 tools\tests\run_all.py` **exit 0** ✓（7 个测试脚本 ✓）。

**反例自测** ✓（证明闸门真能抓**新**病 ✓）：临时造一份"丝印嵌回 `copper1`"的
`svg.pcb.*.svg` ＋ 一份 `.fzpz` ✓ ⇒ `silk_nest_check.py` **exit 1** ✓ 且点名
`丝印的父组 = copper1` ✓；造完**已删掉** ✓（`_scratch/bad_silk/` 不存在了 ✓）。

> ⚠ **项目仓影响** ✗（**只报告** ✓，**未改任何 `.fzz`** ✗）：`hardware/pixel/` 下 **1617 个 `.fzz`**
> **一个都没内嵌这 7 件** ✓（按 zip 条目名**精确 ＋ 子串**两路查 ✓，含 `hardware/prototype/`、
> `hardware/subboard_4x4/`、`_work/v83cmp/` ✓）⇒ **本轮无需更新任何 `.fzz`** ✓。
> 对照：上一轮的 `SH-1.0-3P-V` 被 **1615 个 `.fzz`** 内嵌 —— 其中**交付件 `pixel-pcb-v84.fzz` 已是新写法 ✓**
> （上一轮同步过 ✓），其余是历史快照（`v8 … v83` ✓ **仍是老写法** ✗，要复算/重导才需要同步 ⚠ ✓）。

