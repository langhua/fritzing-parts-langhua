# -*- coding: utf-8 -*-
"""生成 README 用的**元件预览拼图**（`docs/preview/*.svg`）。

为什么要有这个脚本：README 要把「元件长什么样」直接画在正文里（AGENTS §9 图文并茂），
而**图的权威内容 = 各部件自己的 icon svg**（`svg/<部件>/svg.icon.*_icon.svg`）——
所以图不手绘、不复制几何，一律从这里重新生成：改了某个 icon，重跑本脚本即可。

两个不显然的实现取舍（踩过的问题，别改回去）：

1. **用嵌套 `<svg … viewBox=…>` 当格子，不写 transform 数学**：
   源 icon 的坐标系五花八门（`-1.5 -2.5 3.0 5.0` mm、`0 0 300 400` 老 px、
   `0 0 87.87 80.79` Inkscape 单位…），逐个人工算平移+缩放必然算错；
   嵌套 `<svg>` 自带独立视口，`preserveAspectRatio="xMidYMid meet"` 就是"等比装进格子"。
2. **id / CSS 必须加前缀**：所有 icon 拼进**一个** SVG 文档后，`id` 与 `<style>` 选择器
   是**文档级**的 —— 两个 icon 都用 `id="rect8"`、或某个 icon 的 `<style>` 里写了
   `.st0{…}`，就会互相串（颜色/裁剪张冠李戴）。所以：`id="x"` → `id="p3_x"`
   （连带 `url(#x)` / `href="#x"`），`<style>` 的每条选择器前面加 `#p3 `（限定在自己那格）。

用法：
    python tools/make_preview.py            # 生成 docs/preview/*.svg 并打印清单
    python tools/make_preview.py --list     # 只看清单（不写文件）
"""
import re
import sys
import math
import pathlib
import xml.etree.ElementTree as ET

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parent.parent   # 仓库根
SVG_DIR = ROOT / "svg"
OUT_DIR = ROOT / "docs" / "preview"

# ---- 版面（单位 = mm；拼图自身是 1 用户单位 1mm，屏幕上按 96dpi 换算）----
MARGIN, HEADER, FOOTER = 8.0, 17.0, 12.0
CELL_W, CELL_H = 34.0, 34.0
BOX_H = 22.0                      # 格子里的 icon 方框高（宽 = CELL_W - 2*PAD）
PAD = 2.0
FN_TITLE, FN_NAME, FN_SIZE, FN_NOTE = 5.0, 2.6, 2.2, 2.2
INK, GREY = "#202020", "#6b6b6b"
FONT = "DroidSans, Arial, Helvetica, sans-serif"

# ---- 各张图的内容：表名 -> (标题, 列数, [(svg 子目录, 显示名), …]) ----
SHEETS = {
    "chips": ("芯片与接口 IC", 5, [
        ("CH340C", "CH340C"), ("CH340E", "CH340E"), ("CH340K", "CH340K"),
        ("CH340N", "CH340N"), ("CH340X", "CH340X"),
        ("CH32V203C8T6", "CH32V203C8T6"),
        ("CH32V203F8U6", "CH32V203F8U6"),
        ("CH32V002J4M6", "CH32V002J4M6"), ("CH32V003J4M6", "CH32V003J4M6"),
        ("CH32V002F4U6", "CH32V002F4U6"), ("CH32V003F4U6", "CH32V003F4U6"),
        ("CH32V002D4U6", "CH32V002D4U6"),
        ("CH32V006F8U7", "CH32V006F8U7"), ("CH32V006F8P7", "CH32V006F8P7"),
        ("CH347F", "CH347F"), ("CH347T", "CH347T"),
        # ★ 2026-12-14：`CH213K` / `MAX40200` **挪去「分立器件」箱的二极管小节** ✓
        #   （用户："CH213K 在二极管分类里没有" ⇒ 它们本质是**理想二极管**，不是普通电源 IC）
        ("PC817_SOP4", "PC817_SOP4"), ("TS3A44159PWR", "TS3A44159PWR"),
        ("CD74HC4067", "CD74HC4067"), ("W25Q16JV", "W25Q16JV"), ("AT24C02", "AT24C02"),
        ("ATECC608B", "ATECC608B"),
        ("SAM8108", "SAM8108"), ("TM1637", "TM1637"), ("TM1638", "TM1638"),
        ("IP101GR", "IP101GR"), ("H1102NLT", "H1102NLT"), ("EC190708", "EC190708"),
        # ★ 2027-01-02 加：散热盘（QFN 中心盘 / 改叫 HS_U1 的那件）—— 有 icon、有原理图符号
        ("ThermalPad-QFN20", "ThermalPad-QFN20"),
    ]),
    "power": ("电源 / 充电 / 保护 / 电池", 5, [
        ("BQ25570", "BQ25570"),
            # ★ 2026-12-18：**PPTC 0.5A 0603**（两根排针跨焊那种，配电板每路限流 ✓）
            ("PPTC-0.5A-0603", "PPTC-0.5A-0603"),
        ("ETA3425S2F", "ETA3425S2F"), ("RT6150AGQW", "RT6150AGQW"),
        ("RT6150AGQW_rev_1", "RT6150AGQW rev.1"),
        ("RT9013", "RT9013"), ("RT9193", "RT9193"),
        ("SM5701", "SM5701"), ("SY8089", "SY8089"),
        ("TPS63051RMWR", "TPS63051RMWR"), ("TPS631000DRLR", "TPS631000DRLR"),
        ("TP4056", "TP4056"), ("TP4057", "TP4057"), ("ME4054", "ME4054"),
        ("SM5206", "SM5206"), ("CN3165", "CN3165"),
        ("XC6206P332MR", "XC6206P332MR"), ("LD1117", "LD1117"),
        ("DW01A", "DW01A"), ("DW03", "DW03"), ("DW06D", "DW06D"),
        ("Li300mAh", "Li300mAh"), ("Li300mAh-1.25", "Li300mAh-1.25"),
        ("Li300mAh-1.25-SMD", "Li300mAh-1.25-SMD"),
    ]),
    "modules": ("模块 / 开发板 / 显示 / 指示", 4, [
        ("ESP-12F", "ESP-12F"), ("ESP32-S3-WROOM-1", "ESP32-S3-WROOM-1"),
        ("ESP32-S3-DevKitC-1", "ESP32-S3-DevKitC-1"),
        ("esp8266-ch340-ssd1306", "ESP8266+CH340+SSD1306"),
        ("TX-AH-R900PNR", "TX-AH-R900PNR"), ("TXW8301", "TXW8301"),
        # 不收 `TX-AH-R900PNR_rev_1`（icon 与正版逐字节相同，摆两遍是噪声）、
        # 也不收 `T-Halow-RJ45`（那是 T-Halow-RJ45 仓的参考件，不属本库交付物）。
        ("NFC-Coil", "NFC Coil"),
        # 2027-01-02 加：**同族变体**（大空心 / 紧绕）—— 先前只建了件、没进分组表
        #   ⇒ 件只躺在 MINE 箱（用户 2027-01-02：「我没有找到 MSK12C02」查出来的同一处毛病）
        ("NFC-Coil-6T-I10p6", "NFC Coil (big bore)"),
        ("NFC-Coil-6T-I14p7", "NFC Coil (tight 14.7)"),
        ("WS2812B/5050", "WS2812B-5050"),
        ("WS2812B/2020", "WS2812B-2020"), ("WS2812B/1010", "WS2812B-1010"),
        # 2026-12-16 加：**裸片版**（没有转接板；直接焊在洞洞板 4 个孔上 ✓ 用户提）
        ("WS2812B/2020_bare", "WS2812B-2020-bare"),
        # 1010 的裸片只做 **1.27 mm 孔距版**（配 1.27 mm 洞洞板 ✓ 用户 2026-12-16 定：
        #   2.54 mm 那版不要了 ✗）
        ("WS2812B/1010_bare_127", "WS2812B-1010-bare-1.27"),
        ("WS2812B/5050_bare", "WS2812B-5050-bare"),
        ("WS2812B/5050_4x4", "WS2812B-5050-4x4"),
        ("TFTSPI1.9in", "TFTSPI1.9in"), ("UART1.9inIPS", "UART1.9inIPS"),
        ("3Pin-LED", "3Pin-LED"),
        # 2026-10-18 加：**调试器 / 烧录器**（载板只能走 SWD ⇒ 面包板视图里要画出它 ✓）
        ("WCH-LinkE", "WCH-LinkE"),
        # 2026-12-16 加：**竖插版**（实物是 2×5 卧式排针 ⇒ 插面包板时板子竖着、一半进孔一半落中缝 ✓）
        ("WCH-LinkE-V", "WCH-LinkE-V"),
        # 2026-12-08 加：**逻辑分析仪**（台架要用它抓 `PC6` 的 WS2812 遥测 ✓）
        ("nanoDLA", "nanoDLA"),
        # 2026-12-16 加：**中缝竖插版**（实物是 USB 棒 ⇒ 插面包板时棒子竖着、一排进孔一排落中缝 ✓）
        ("nanoDLA-V", "nanoDLA-V"),
        # 2026-12-27 加：INA226 蓝色电流/电压监控模块（21.20×19.08 mm；R100 / R010 两个分流规格）
        ("INA226-R100", "INA226-R100"), ("INA226-R050", "INA226-R050"),
        ("INA226-R010", "INA226-R010"),
        # 两个从 fritzing-parts 导入的旧件没收录（icon 视图复用 breadboard），
        # 与 FPC05-2H10PX 同一原因：`lm393-a3144-hall-3pin/`、`SYB-118/` 里都没有独立 icon 文件。
    ]),
    "conn": ("连接器 / 开关 / 按键", 5, [
        ("TypeC16Pin", "TypeC16Pin"), ("USB-B01", "USB-B01"),
        # ★ 2026-12-25 加：**Type-C 4P 转接板**（母座已焊 ＋ 4 个 2.54 mm 过孔，丝印 VCC D- D+ GND）
        #   1010 灯珠电流测试台架的 USB 供电口（用户 2026-12-25 商品页图；见 pixel README §9j）✓
        ("TypeC-4P-Adapter", "TypeC-4P-Adapter"),
        # FPC05-2H10PX 没收录：它的 iconView 直接复用 breadboard svg（`image=` 指 breadboard/
        # 且 `<layer layerId="icon"/>`），本脚本只认独立 icon 文件，不替它拆组。
        ("FPC-05F-12P-H15", "FPC-05F-12P-H15"),
        ("RJ45-8P8C", "RJ45-8P8C"), ("RJ45-8P8C_rev_1", "RJ45-8P8C rev.1"),
        ("SMA-PJ1.7-L9.5", "SMA-PJ1.7-L9.5"),
        ("MX-1.25-3P-V", "MX-1.25-3P-V"),
        ("PH-2.0-3P-V", "PH-2.0-3P-V"),
        ("SH-1.0-3P-V", "SH-1.0-3P-V"),
        # ★ 2026-12-21 加：**SH1.0 3P 双头端子线**（台架 `J3` ↔ 节点 `N_J1` 那三根线做成一个「线」零件 ✓；
        #   与 `SH-1.0-3P-V` 配套：插头 19×9.5 正好塞进它的卡座；4 视图齐 ✓）
        ("SH1.0-3P-cable", "SH1.0-3P-cable"),
        # ★ 2027-01-01 加：同一条线的三个变体 —— 短（Δ 4 格×22 格）／左下→右上（母版上下镜像）／
        #   接触点都在上下外侧（A 的接触点在插头上方）
        ("SH1.0-3P-cable-S", "SH1.0-3P-cable-S"), ("SH1.0-3P-cable-BLTR", "SH1.0-3P-cable-BLTR"),
        ("SH1.0-3P-cable-OUT", "SH1.0-3P-cable-OUT"),
        # ★ 2027-01-01 补齐 2 长度 × 2 方向 × 3 接触方向 = 12 颗（母版 + 上面 3 颗 + 下面 8 颗）
        ("SH1.0-3P-cable-IN", "SH1.0-3P-cable-IN"),
        ("SH1.0-3P-cable-S-OUT", "SH1.0-3P-cable-S-OUT"),
        ("SH1.0-3P-cable-S-IN", "SH1.0-3P-cable-S-IN"),
        ("SH1.0-3P-cable-BLTR-OUT", "SH1.0-3P-cable-BLTR-OUT"),
        ("SH1.0-3P-cable-BLTR-IN", "SH1.0-3P-cable-BLTR-IN"),
        ("SH1.0-3P-cable-S-BLTR", "SH1.0-3P-cable-S-BLTR"),
        ("SH1.0-3P-cable-S-BLTR-OUT", "SH1.0-3P-cable-S-BLTR-OUT"),
        ("SH1.0-3P-cable-S-BLTR-IN", "SH1.0-3P-cable-S-BLTR-IN"),
        # ★ 2027-01-01 加：同样 12 颗的**示意版**（`-NC` = no contacts，没有电连接点 ⇒ 不占孔 / 不接网）
        ("SH1.0-3P-cable-NC", "SH1.0-3P-cable-NC"),
        ("SH1.0-3P-cable-S-NC", "SH1.0-3P-cable-S-NC"),
        ("SH1.0-3P-cable-BLTR-NC", "SH1.0-3P-cable-BLTR-NC"),
        ("SH1.0-3P-cable-OUT-NC", "SH1.0-3P-cable-OUT-NC"),
        ("SH1.0-3P-cable-IN-NC", "SH1.0-3P-cable-IN-NC"),
        ("SH1.0-3P-cable-S-OUT-NC", "SH1.0-3P-cable-S-OUT-NC"),
        ("SH1.0-3P-cable-S-IN-NC", "SH1.0-3P-cable-S-IN-NC"),
        ("SH1.0-3P-cable-BLTR-OUT-NC", "SH1.0-3P-cable-BLTR-OUT-NC"),
        ("SH1.0-3P-cable-BLTR-IN-NC", "SH1.0-3P-cable-BLTR-IN-NC"),
        ("SH1.0-3P-cable-S-BLTR-NC", "SH1.0-3P-cable-S-BLTR-NC"),
        ("SH1.0-3P-cable-S-BLTR-OUT-NC", "SH1.0-3P-cable-S-BLTR-OUT-NC"),
        ("SH1.0-3P-cable-S-BLTR-IN-NC", "SH1.0-3P-cable-S-BLTR-IN-NC"),
        # ★ 2026-10-13 新增 1×N 公排针 ✓（2.54mm ✓，**1x2…1x10 九档** ✓）—— 载板
        #   `orpah-client-demo` 的 J1(4)/J2(6)/J4(7) 要用 ✓
        #   几何出处 = Fritzing 核心库的 3 脚 0.1in 公排针（`svg/core/pcb/Dagu_DGServo_9g_header_male_pcb.svg` ✓）
        #   ＋ 本库 `svg/PH-2.0-3P-V` 的单位/线宽/字号口径 ✓（详见各 `gen_part.py` 文件头 ✓）
        #   ★ 母版 = `svg/PinHeader-1x4/gen_part.py` ✓（其余档位与它只差 3 行：脚数/件名 ✓）
        ("PinHeader-1x2", "PinHeader-1x2"),
        ("PinHeader-1x3", "PinHeader-1x3"),
        ("PinHeader-1x4", "PinHeader-1x4"),
        ("PinHeader-1x5", "PinHeader-1x5"),
        ("PinHeader-1x6", "PinHeader-1x6"),
        ("PinHeader-1x7", "PinHeader-1x7"),
        ("PinHeader-1x8", "PinHeader-1x8"),
        ("PinHeader-1x9", "PinHeader-1x9"),
        ("PinHeader-1x10", "PinHeader-1x10"),
 ("MX-1.25-2P-H", "MX-1.25-2P-H"),
 # ★ 2026-11-27 新增 SOT-23 → 2.54mm 转接小板 ✓（7.5×10mm ✓ 丝印 2 3 1 ✓）
 #   用户台架要拿它把 BAT54S 插到面包板上 ✓（裸 SOT-23 插不进面包板 ✗）
 ("SOT23-Adapter-7510", "SOT23-Adapter-7510"),
 # ★ 2026-12-09 新增 SOT23-10 → 2.54mm 转接小板 ✓（10.16×12.7mm，两列过孔 7.62mm ✓）
 #   台架拿它当 `C4`（250 pF 谐振电容）的**载体** ✓：`0603` 焊在 `5`/`6` 两个过孔之间 ✓
 ("SOT23-10-Adapter", "SOT23-10-Adapter"),
 # ★ 2026-12-18 加：**KF301 5.08mm 2P 螺钉接线端子**（配电板 5V 输入端子 ✓）
 ("KF301-5.08-2P", "KF301-5.08-2P"),
 # ★ 2026-12-09 新增两个"板 ＋ 芯片"**整体件**（见 data-acquisition §10.24）——
 #   ★★ 2026-12-14 用户定：这类整体件**按功能归位**（"电容的归入电容"）⇒ 挪去 `passive` ✓
        ("DPDT7x7-6P", "DPDT7x7-6P"), ("SK-12D02VG3", "SK-12D02VG3"),
        ("DSIC01LS-P", "DSIC01LS-P"), ("TS-D014", "TS-D014"),
        ("SMT-SW-PTS-820", "SMT-SW-PTS-820"),
        # ★★ 2027-01-02 用户：「我没有找到 MSK12C02」—— 它 2026-12-28 就建了件、也进了 sketch，
        #    却**从没写进分组表** ⇒ 元件箱里没有它、只能靠搜索 ✗ ⇒ 补进来（拨动开关那一节）
        ("MSK12C02", "MSK12C02"),
        ("NetLabel-Pad", "NetLabel-Pad"),
        ("PB86-A0/black", "PB86-A0-BLACK"), ("PB86-A0/blue", "PB86-A0-BLUE"),
        ("PB86-A0/gray", "PB86-A0-GRAY"), ("PB86-A0/green", "PB86-A0-GREEN"),
        ("PB86-A0/red", "PB86-A0-RED"), ("PB86-A0/yellow", "PB86-A0-YELLOW"),
    ]),
    "passive": ("无源件（电阻 / 电容 / 晶振 / 电感）", 5, [
        ("Resistor-01005", "R 01005"), ("Resistor-0201", "R 0201"),
        ("Resistor-0402", "R 0402"), ("Resistor-0603", "R 0603"),
        ("Resistor-0805", "R 0805"), ("Resistor-1206", "R 1206"),
        ("Resistor-1210", "R 1210"), ("Resistor-1812", "R 1812"),
        ("Resistor-2010", "R 2010"), ("Resistor-2512", "R 2512"),
        # ★ 2026-10-01 新增本库**第一套电容** ✓（默认 100nF / 25V / X7R / ±10% ✓；
        #   焊盘 = 同封装电阻 land pattern ✓，见 `svg/Capacitor-0402/gen_part.py` 的出处注释 ✓）
        #   ★ 2026-10-10 恢复 **0603** ✓（像素板 R1/C1 要用；Fritzing 自带 0603 那颗的 land
        #   pattern 太肥 ✗ ⇒ 本库自己出一颗紧凑的 ✓，型号写 `[SMD] 0603` ✓）
        ("Capacitor-0402", "C 0402"), ("Capacitor-0603", "C 0603"),
        # ★★ 2026-12-14 用户定："电容的归入电容" ✓ —— 两件**电容转接板整体件**从
        #   「连接器 / 开关 / 按键」挪来（板 ＋ 已焊 0603，面包板可插 ✓）
        #   · `Cap-Adapter-SOT23-10`        = 254 pF（160 ∥ 100）
        #   · `Cap-Adapter-SOT23-10-190pF`  = 190 pF（160 ∥ 30），几何逐字节相同 ⇒ 互换不挪位 ✓
        ("Cap-Adapter-SOT23-10", "Cap-Adapter-SOT23-10"),
        ("Cap-Adapter-SOT23-10-190pF", "Cap-Adapter-SOT23-10-190pF"),
        # ★ 2026-10-13 新增本库**第一套超容（法拉电容）** ✓ —— 凯美 C 型 5.5V ✓；
        #   数据出处 = 厂商《产品规格书》 p1 型号 / p3 容量 / p4 尺寸 ✓，见
        #   `svg/Supercap-0.47F/gen_part.py` 的文件头（每个数字都能指回去 ✓）。
        ("Supercap-0.47F", "Supercap 0.47F"), ("Supercap-1.5F", "Supercap 1.5F"),
        ("Crystal-3215", "Crystal-3215"), ("Crystal-3225", "Crystal-3225"),
        ("molding_power_inductors/SHC0420", "SHC0420"),
        ("molding_power_inductors/SHC0520", "SHC0520"),
        ("molding_power_inductors/SHC0630", "SHC0630"),
        ("molding_power_inductors/SHC1040", "SHC1040"),
        ("molding_power_inductors/SHC1250", "SHC1250"),
        ("molding_power_inductors/SHC1265", "SHC1265"),
    ]),
    "discrete": ("分立器件（二极管 / LED / MOS / 排阻）", 5, [
        ("SOD-123", "SOD-123"), ("SOD-123FL", "SOD-123FL"),
        ("SOD-323", "SOD-323"), ("SOD-523", "SOD-523"),
        ("BZT52C5V6", "BZT52C5V6"), ("BZT52B5V1", "BZT52B5V1"),
        ("BAT54", "BAT54"), ("BAT54S", "BAT54S"), ("SS34", "SS34"),
        ("BAS70BRW", "BAS70BRW"), ("BAS70DW-04", "BAS70DW-04"),
        # ★ 2026-10-15 新增本库**第一颗发光二极管** ✓（0603 SMD ✓）——
        #   起因 = `orpah-client-demo` 载板原理图要用一颗 LED 作指示灯 ✓，而 Fritzing 自带
        #   那颗的**原理图符号**把两个端子画在引脚线中点、且接线点不显式 ⇒ 自动布线会把
        #   线端吸到中点（详见 `svg/LED-0603/gen_part.py` 文件头 ✓）；
        #   **icon / breadboard / pcb 三张沿用 Fritzing core 的 SparkFun 原图** ✓
        #   （`svg/_assets/led0603_core_*.svg` + `LICENSE-led0603_core.txt` ✓，照 §4 ✓），
        #   **原理图符号本库自绘**（两端子显式落在引脚线外端 ✓）。
        ("LED-0603", "LED 0603"),
        # ★ 2026-12-14：**理想二极管**（用户："CH213K 在二极管分类里没有"）✓
        #   `CH213K` = 沁恒 3 脚理想二极管（SOT23-3，面包板视图本身就是 2.54 mm 插件 ✓）
        #   `MAX40200` = Maxim 理想二极管 / ORing 控制器（SOT23-5）
        # ★ 2026-12-14：件名改成通用的 **`CH213`**（用户："改成 CH213 吧，通用些"）
        ("CH213", "CH213"), ("MAX40200", "MAX40200"),
        # ★★ 2026-12-14 用户定：**"板 ＋ 芯片"整体件按功能归位** ✓
        #   （"BAT54 的几个，应该归入二极管"）—— 从「连接器 / 开关 / 按键」挪来 ✓
        #   几何/连接器与裸件一一对应，只是焊死在 7.5×10 转接板上（面包板可插 ✓）
        ("BAT54S-Ada7510", "BAT54S-Ada7510"),
        ("BAT54-Ada7510", "BAT54-Ada7510"),
        ("BAT54C-Ada7510", "BAT54C-Ada7510"),
        # ★ 2026-12-14：**ESD / 瞬态**用的小件（用户："把 ESD 那几件也画进台架图"）✓
        #   2 个孔、间距**正好 100 mil** ⇒ 直接跨 Y/Z 两条导轨、或跨 `J1` 的 5V/GND 两列 ✓
        ("TVS-Ada2P", "TVS (2.54mm)"),
        # ★ 2026-12-15：**TI 4 路 ESD 阵列**（用户："先做到元件库里，可以没有面包板视图，
        #   只在原理图和 PCB 中使用"）✓ —— USON-10 插不进面包板 ⇒ 台架仍用 `TVS-Ada2P`
        #   ★ 同日用户定："已经有了 TVS，把 PESD5V0S1BA 删了" ⇒ 裸 SOD-323 那一颗不进库 ✓
        ("TPD4E05U06", "TPD4E05U06"),
        ("8205HA", "8205HA"), ("8205S", "8205S"), ("YC164", "YC164"),
        # ★★ 2026-12-14 用户定："转接小板里的 P-MOS，应该归入 MOSFET" ✓
        #   （从「连接器 / 开关 / 按键」挪来；原理图沿用 Fritzing 核心件的 P-MOS 符号）
        ("PMOS-Ada7510", "PMOS-Ada7510"),
    ]),
    "breadboards": ("面包板 / 万能板", 4, [
        ("SYB-118", "SYB-118"),
        # ★ 2026-12-18 加：**迷你面包板 170 点**（T 节点小板的载体 ✓）
        ("SYB-170", "SYB-170"),
        ("Perfboard-80x20-27x6", "Perfboard 80x20"),
        ("Perfboard-70x30-23x10", "Perfboard 70x30"),
        ("Perfboard-60x40-19x14", "Perfboard 60x40"),
        ("Perfboard-70x50-23x18", "Perfboard 70x50"),
        ("Perfboard-80x60-27x22", "Perfboard 80x60"),
        ("Perfboard-90x70-30x25", "Perfboard 90x70"),
        # 2026-12-16 加：**1.27 mm 孔距**那款（绿油喷锡、没丝印、四角安装孔 ✓ 用户新买的）
        ("Perfboard-80x60-62x46-1.27", "Perfboard 80x60 1.27mm"),
    ]),
}

UNIT_MM = {"mm": 1.0, "cm": 10.0, "in": 25.4}
PX_PER = {"": 1.0, "px": 1.0, "mm": 96 / 25.4, "cm": 960 / 25.4, "in": 96.0, "pt": 96 / 72}
ATTR_RE = re.compile(r'([\w:.-]+)\s*=\s*"([^"]*)"')
ROOT_RE = re.compile(r"<svg\b([^>]*)>", re.S)
NUM_RE = re.compile(r"([\d.]+)\s*([a-z]*)")


def find_icon(part_dir):
    """该部件目录里的 icon svg（`*_byHand.svg` 是草稿，永不采用）。"""
    hits = [p for p in part_dir.glob("svg.icon.*_icon.svg") if "byHand" not in p.name]
    if len(hits) != 1:
        raise MissingIcon(f"{part_dir.name}: icon 文件数 = {len(hits)}")
    return hits[0]


class MissingIcon(RuntimeError):
    pass


def precheck():
    """先汇总**所有**缺件/重名，一次报清楚（不要改一个跑一次才发现下一个）。"""
    problems = []
    for name, (_, _, items) in SHEETS.items():
        for sub, label in items:
            d = SVG_DIR / sub
            if not d.is_dir():
                problems.append(f"{name}/{label}: 目录不存在 {sub}")
                continue
            n = len([p for p in d.glob("svg.icon.*_icon.svg") if "byHand" not in p.name])
            if n != 1:
                problems.append(f"{name}/{label}: {sub} 里 icon 文件 {n} 个")
    return problems


def fmt_mm(v):
    """30.9999 → `31`；63.39 → `63.39`（源文件里写着 long float，排出来太瑣碎）。"""
    return f"{v:.2f}".rstrip("0").rstrip(".")


def decl_size(attrs):
    """icon 文件**自己声明**的尺寸（mm）；没写单位就返回 None（不做猜测）。"""
    out = []
    for key in ("width", "height"):
        m = re.fullmatch(r"([\d.]+)\s*([a-z]*)", (attrs.get(key) or "").strip())
        if not m or m.group(2) not in UNIT_MM:
            return None
        out.append(float(m.group(1)) * UNIT_MM[m.group(2)])
    return out


def viewbox_of(attrs, icon_name):
    """格子视口用的 viewBox。

    少数从 fritzing-parts 导入的旧 icon 没写 viewBox（如 `SOD-123`）：按 SVG 规范，
    没有 viewBox 时用户单位就是 px（带单位则 96dpi 换算）—— 所以就按 width/height
    造一个 `0 0 w h`，与那些文件里坐标的写法一致。
    """
    if attrs.get("viewBox"):
        return attrs["viewBox"]
    nums = []
    for key in ("width", "height"):
        m = NUM_RE.fullmatch((attrs.get(key) or "").strip())
        if not m or m.group(2) not in PX_PER:
            raise MissingIcon(f"{icon_name}: 既没有 viewBox 也没有可用的 width/height")
        nums.append(float(m.group(1)) * PX_PER[m.group(2)])
    return f"0 0 {nums[0]:g} {nums[1]:g}"


def strip_shell(inner):
    """去掉 Inkscape 壳：合并进一个文档后它们无用，还可能让 XML 不合法（前缀未声明）。

    注意 **元素** 也一样要清：Inkscape 的实时路径效果写在 `<defs>` 里的
    `<inkscape:path-effect …/>`（几何早已烘进 path，渲染器不用它）——
    只清属性不清元素，拼图就会 `unbound prefix` 整张炸掉（踩过）。
    """
    foreign = r"(?:inkscape|sodipodi):[\w.-]+"
    inner = re.sub(rf"<{foreign}\b[^>]*/>", "", inner)
    inner = re.sub(rf"<{foreign}\b[^>]*>.*?</{foreign}>", "", inner, flags=re.S)
    inner = re.sub(r"<metadata\b.*?</metadata>", "", inner, flags=re.S)
    inner = re.sub(r"<sodipodi:namedview\b[^>]*/>", "", inner, flags=re.S)
    inner = re.sub(r"<sodipodi:namedview\b.*?</sodipodi:namedview>", "", inner, flags=re.S)
    inner = re.sub(r'\s+(?:sodipodi|inkscape|xml|gorn):[\w.-]+="[^"]*"', "", inner)
    return inner.strip()


def namespace(inner, key):
    """`id` 与它的引用统一加前缀 —— 拼图是一个文档，id/CSS 是文档级的。"""
    for old in sorted(set(re.findall(r'\bid="([^"]+)"', inner))):
        new = f"{key}_{old}"
        inner = inner.replace(f'id="{old}"', f'id="{new}"')
        inner = inner.replace(f"url(#{old})", f"url(#{new})")
        inner = inner.replace(f'href="#{old}"', f'href="#{new}"')
    return inner


def scope_style(inner, key):
    """icon 自带的 `<style>` 选择器限定在自己那格（否则会串到别的元件上）。"""
    def fix(m):
        rules = []
        for rule in m.group(2).split("}"):
            if not rule.strip():
                continue
            sel, _, body = rule.partition("{")
            sel = ",".join(f"#{key} {s.strip()}" for s in sel.split(",") if s.strip())
            rules.append(f"{sel}{{{body}}}")
        return m.group(1) + "".join(rules) + "</style>"
    return re.sub(r"(<style\b[^>]*>)(.*?)</style>", fix, inner, flags=re.S)


def build(name, title, cols, items, write=True):
    rows = math.ceil(len(items) / cols)
    sheet_w = MARGIN * 2 + cols * CELL_W
    sheet_h = MARGIN + HEADER + rows * CELL_H + FOOTER
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f"<!-- 由 tools/make_preview.py 生成（勿手改）：{title} -->",
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{sheet_w:.0f}mm" height="{sheet_h:.0f}mm" viewBox="0 0 {sheet_w:.0f} {sheet_h:.0f}">',
        f'  <rect x="0" y="0" width="{sheet_w:.0f}" height="{sheet_h:.0f}" fill="#ffffff"/>',
        f'  <text x="{MARGIN:.0f}" y="{MARGIN + 6:.0f}" font-family="{FONT}" font-size="{FN_TITLE}" '
        f'fill="{INK}">{title}</text>',
    ]
    for i, (sub, label) in enumerate(items):
        part_dir = SVG_DIR / sub
        icon = find_icon(part_dir)
        txt = icon.read_text(encoding="utf-8")
        m = ROOT_RE.search(txt)
        attrs = dict(ATTR_RE.findall(m.group(1)))
        vb = viewbox_of(attrs, icon.name)
        key = f"p{i}"
        inner = scope_style(namespace(strip_shell(txt[m.end():].rsplit("</svg>", 1)[0]), key), key)

        r, c = divmod(i, cols)
        bx = MARGIN + c * CELL_W + PAD
        by = MARGIN + HEADER + r * CELL_H + 1.5
        bw = CELL_W - 2 * PAD
        cx = bx + bw / 2
        out.append(f'  <svg id="{key}" x="{bx:.2f}" y="{by:.2f}" width="{bw:.2f}" '
                   f'height="{BOX_H:.2f}" viewBox="{vb}" '
                   f'preserveAspectRatio="xMidYMid meet">')
        out.append("    " + inner.replace("\n", "\n    "))
        out.append("  </svg>")
        out.append(f'  <text x="{cx:.2f}" y="{by + BOX_H + 4.6:.2f}" font-family="{FONT}" '
                   f'font-size="{FN_NAME}" fill="{INK}" text-anchor="middle">{label}</text>')
        size = decl_size(attrs)
        if size:
            out.append(f'  <text x="{cx:.2f}" y="{by + BOX_H + 7.8:.2f}" font-family="{FONT}" '
                       f'font-size="{FN_SIZE}" fill="{GREY}" text-anchor="middle">'
                       f'{fmt_mm(size[0])}×{fmt_mm(size[1])}mm</text>')
    note1 = "格内按各自比例缩放（不同格不同比例）；下方数字 = icon 文件自己声明的尺寸"
    note2 = "本库新做的元件按实物 1:1 画；早年从 fritzing-parts 导入的图标可能是视觉比例"
    for k, line in enumerate((note1, note2)):
        out.append(f'  <text x="{MARGIN:.0f}" y="{sheet_h - FOOTER + 3.5 + k * 4:.0f}" '
                   f'font-family="{FONT}" font-size="{FN_NOTE}" fill="{GREY}">{line}</text>')
    out.append("</svg>")
    text = "\n".join(out) + "\n"

    ET.fromstring(text)          # XML 合法性自检（前缀/id 没清干净会在这里当场炸）
    if write:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        (OUT_DIR / f"{name}.svg").write_text(text, encoding="utf-8", newline="\n")
    return text


def main():
    problems = precheck()
    if problems:
        print("!! 有部件取不到 icon（先修这些再生成）：")
        for p in problems:
            print("   ", p)
        if "--force" not in sys.argv:
            raise SystemExit(1)
    write = "--list" not in sys.argv
    used, total = set(), 0
    print(f"{'图':12s} {'元件数':>4s} {'字节':>9s}  {'画布(mm)':>12s}")
    for name, (title, cols, items) in SHEETS.items():
        text = build(name, title, cols, items, write)
        for sub, _ in items:
            used.add((SVG_DIR / sub).resolve())
        total += len(items)
        rows = math.ceil(len(items) / cols)
        w = MARGIN * 2 + cols * CELL_W
        h = MARGIN + HEADER + rows * CELL_H + FOOTER
        print(f"{name:12s} {len(items):4d} {len(text.encode()):9d}  {w:.0f}×{h:.0f}")
    print(f"\n合计 {total} 个元件；输出目录 {OUT_DIR if write else '(--list：未写文件)'}")

    stray = []
    for p in sorted(SVG_DIR.rglob("svg.icon.*_icon.svg")):
        if "byHand" in p.name:
            continue
        if not any(parent == p.parent for parent in used):
            stray.append(str(p.relative_to(SVG_DIR)).replace("\\", "/"))
    if stray:
        print(f"\n未收录进任何预览图的 icon（{len(stray)} 个，属正常：变体/参考件/中间产物）：")
        for s in stray:
            print("   ", s)


if __name__ == "__main__":
    main()
