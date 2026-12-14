# -*- coding: utf-8 -*-
r"""Generate **`PMOS-Ada7510`** —— `SOT23-Adapter-7510` 转接小板 ＋ 板上已焊一颗 **P 沟道 MOS**。

★★ 2026-12-14 用户定 ✓：**不自己画 MOS 符号**，改成沿用 **Fritzing 核心件**的 P 沟道 MOS 原理图
（`SparkFun-DiscreteSemi-MOSFET-PCHANNEL-SMD` 的 schematic 视图，逐字节拷贝 ＋ 出处/许可见
`svg/_assets/LICENSE-pmos_pchannel_core.txt` ✓）；**只把面包板/PCB 视图换**成台架实际用的
「SOT-23 ＋ 7.5×10 转接小板」外形 ✓ —— 于是这个件**通用**（任何 SOT-23 P 沟道 MOS 都能用）。

```
     ┌──────────┐
     │ ▮ SOT-23 ▮ │     ← 面包板：绿转接板 ＋ 黑本体 ＋ 三个过孔（丝印左→右 1 3 2 ✓）
     │   PMOS    │
     └──────────┘
        ●1   ●3   ●2        ← G / D / S（SOT-23 标准：脚 1=G、2=S、3=D ✓）
```

★ 连接器 id 与核心件**同号同义** ✓：`connector0` = **G**、`connector1` = **S**、`connector2` = **D**
  ⇒ 换上这个件时，网表里的 `G/S/D` 语义不变 ✓
★ 典型用法（像素板电源入口防倒灌）：`S` = 电源进线、`D` = 板内 5V、`G` → 100 kΩ → GND
  ⇒ 压降 `Rds(on) × I` < 5 mV、体二极管方向 D→S 天然挡住"板 → 电源" ✓
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "_adapters")))
import ada7510  # noqa: E402

_ASSET = os.path.abspath(os.path.join(HERE, "..", "_assets", "pmos_pchannel_core_schematic.svg"))


def schematic_core():
    """Fritzing 核心件的 P 沟道 MOS 原理图（内容逐字节沿用；**行尾统一成 LF** 以符合本库 G4 口径 ✓）

    见 `svg/_assets/LICENSE-pmos_pchannel_core.txt`。
    """
    with io.open(_ASSET, encoding="utf-8") as f:      # newline=None ⇒ 统一成 "\n" ✓
        return f.read()


SPEC = {
    "part_id": "PMOS-Ada7510",
    "title": "P-MOSFET on Adapter 7.5x10",
    "label": "Q",
    "date": "2026-12-14",
    "family": "mosfet",
    "silk": "PMOS",
    "mark": "Q",
    "conn_name": {"connector0": "G", "connector1": "S", "connector2": "D"},
    "tags": ["mosfet", "P-channel", "PMOS", "SOT-23", "adapter",
             "ideal diode", "reverse blocking"],
    "description": (
        "Generic P-channel MOSFET (SOT-23) soldered on a SOT-23 to 2.54 mm breakout "
        "carrier (7.5 x 10 mm). Pin order on the board, left to right: 1-3-2; "
        "pin 1 = G, pin 3 = D, pin 2 = S.\\n"
        "Schematic symbol taken verbatim from the Fritzing core part "
        "SparkFun-DiscreteSemi-MOSFET-PCHANNEL-SMD (CC-BY-SA 3.0); breadboard and "
        "PCB views are drawn for this carrier.\\n"
        "Typical use: ideal diode / reverse-current blocking on a 5 V input "
        "(S = supply, D = load, G to GND through 100 k)."),
    "schematic": schematic_core,
}

if __name__ == "__main__":
    ada7510.build(HERE, SPEC)
