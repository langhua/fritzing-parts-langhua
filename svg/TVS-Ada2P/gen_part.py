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

★ 料号：实物用 **`SMAJ5.0CA`**（双向，5 V 工作 / 击穿 ≈6.4–7.0 V / 400 W）；
  单向的 `SMAJ5.0A`、SOT-23 的 `PESD5V0S1BA` 也一样能焊（那时要看清 K/A 朝向）。
  **具体型号记在草图属性里**，件名只用家族名 `TVS` ✓（与 `CH213` 同一口径）。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "_adapters")))
import ada2p  # noqa: E402

SPEC = {
    "part_id": "TVS-Ada2P",
    "title": "TVS unidirectional on 2.54mm carrier",
    "label": "D",
    "date": "2026-12-14",
    "family": "diode",
    "silk": "TVS",
    "mark": "T",
    "mpn": "SMAJ5.0CA",
    "tags": ["diode", "tvs", "esd", "transient", "protection", "clamp", "bidirectional",
             "SMAJ5.0CA", "SMAJ5.0A", "PESD5V0", "carrier", "2.54mm"],
    "description": (
        "Bidirectional TVS for ESD / transient clamping, soldered on a 2-pin 2.54 mm carrier "
        "(5.08 x 7.62 mm). Example part: SMAJ5.0CA (5 V standoff, ~6.4-7.0 V breakdown, 400 W).\\n"
        "Pins 1 and 2 are interchangeable (bidirectional). The two carrier holes are exactly "
        "100 mil apart, so the part plugs straight between two adjacent breadboard holes "
        "(e.g. across the two power rails, or between a signal and GND).\\n"
        "Reverse leakage is nA-level, so it does not load weak-field measurements."),
    "schematic": ada2p.schematic_tvs,
}

if __name__ == "__main__":
    ada2p.build(HERE, SPEC)
