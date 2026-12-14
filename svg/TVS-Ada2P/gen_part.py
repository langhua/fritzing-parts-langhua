# -*- coding: utf-8 -*-
r"""Generate **`TVS-Ada2P`** —— 2.54 mm 双孔小载板 ＋ 板上已焊一颗**单向 TVS**。

★ 为什么需要它（2026-12-14 ✓，见 `AuroraTessellation-NFC/hardware/pixel/README.md` §71.9）：
  台架（面包板）要做 ESD 加固，最省事的三处是：
  · `5V` 轨 ↔ `GND` 轨（Y/Z 两排**正好相邻 100 mil**）
  · `5V_IN`（`J1` 的 5 V 脚）↔ `GND`（`J1` 的地脚，相邻一列）
  · `SWIO`（MCU 的裸脚）↔ `GND`
  这三处全都是"**相邻两个孔**"（100 mil）⇒ 元件必须**只有两个孔、间距 100 mil** ✓
  （库里现有的 `*-Ada7510` 是三孔一排、`SS34` 是 400 mil ⇒ 都不合适 ✗）

```
      ┌───┐
      │TVS│        ← 载板 5.08 × 7.62 mm，绿底白丝印；本体在孔的**上方**（插进去正好落在两排孔之间）
      └───┘
       ●1 ●2       ← **双向** TVS ⇒ 脚 1 / 2 不分极性 ✓
```

★ **实物做法**（2026-12-14 ✓ 用户实拍）：**2 针 2.54 mm 排针**，把 SOD-323 焊在两根针的
  顶端（跨过去）。**面包板视图按实拍画**（黑塑料体 ＋ 两根针顶 ＋ 骑在上面的 SOD-323）✓，
  **PCB 视图画的是 SOD-323 本身的贴片焊盘**（0.7 × 0.7 mm、2.15 mm 间距，照抄库里 `SOD-323`）——
  上 PCB 时焊的是管子、不是排针 ✓。两种载体**孔距都是 100 mil、脚位一样** ⇒ 电气完全等价 ✓。
  用排针时**塑料体就压在面包板上**，
  跟旁边模块（如 `D7` 挨着的 `U1` 转接板）可能刚好贴住 —— 让它靠着就行，不影响电气 ✓
★ 料号（**按漏电选**，手册值见 `/AuroraTessellation-NFC/hardware/pixel/README.md` §9c）：
  · 5 V 轨：**`PESD5V0S1BA`**（SOD-323，双向，35 pF，5 nA typ / 100 nA max，130 W / 12 A）✓ 默认
  · 信号脚（`SWIO`）：**`TPD1E05U06`**（SOD-523，0.42 pF，0.01 nA typ / 10 nA max）
  ⚠ **`SMAJ5.0CA` 那一档不能用在这块板** ✗：漏电 max **1600 µA**（单向 5.0A 也有 800 µA）、
    结电容 ≈ 1–2 nF（手册只有 1 MHz 曲线）⇒ 吃掉无源感应的能量、还会把 1 MHz 的 SWIO 抹平
  **具体型号记在草图属性里**，件名只用家族名 `TVS` ✓（与 `CH213` 同一口径）。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "_adapters")))
import ada2p  # noqa: E402

SPEC = {
    "part_id": "TVS-Ada2P",
    "title": "ESD clamp diode on 2-pin 2.54mm header",
    "label": "D",
    "date": "2026-12-14",
    "family": "diode",
    "silk": "TVS",
    "mark": "T",
    "mpn": "PESD5V0S1BA",
    "tags": ["diode", "tvs", "esd", "transient", "protection", "clamp", "bidirectional",
             "PESD5V0S1BA", "TPD1E05U06", "PESD5V0", "header", "pin header", "2.54mm"],
    "description": (
        "ESD / transient clamp diode on a 2-pin 2.54 mm pin header (the SOD-323 is soldered "
        "across the top of the two pins - the real-world build). The two pins are exactly "
        "100 mil apart, so it plugs straight between two adjacent breadboard holes.\n"
        "Pick the part by LEAKAGE (datasheet values): PESD5V0S1BA (SOD-323, bidirectional, "
        "35 pF, 5 nA typ / 100 nA max, 130 W) for the 5 V rails; TPD1E05U06 (SOD-523, "
        "0.42 pF, 0.01 nA typ / 10 nA max) if you need a low-capacitance part on a signal "
        "pin such as SWIO.\n"
        "Do NOT use 400 W SMAJ-class parts here: IR max is 800 uA (uni) / 1600 uA (bi) and "
        "Cj is ~1-2 nF -> they eat weak-field sensing energy and smear a 1 MHz SWIO.\n"
        "Pins 1 and 2 are interchangeable for a bidirectional part.\n"
        "PCB view is the bare SOD-323 footprint (0.7 x 0.7 mm pads, 2.15 mm pitch); the pin "
        "header is only the breadboard carrier."),
    "schematic": ada2p.schematic_tvs,
}

if __name__ == "__main__":
    ada2p.build(HERE, SPEC)
