# -*- coding: utf-8 -*-
r"""Generate **`BAT54C-Ada7510`** —— `SOT23-Adapter-7510` 转接小板 ＋ 板上已焊一颗 `BAT54C`。

★ 为什么需要它（2026-12-14 ✓，见 `AuroraTessellation-NFC/hardware/pixel/README.md` §七十一.7）：
  像素板要给 **`RC`** 和 **`BR+`** 各加一只"钳位到 5 V + Vf"的肖特基：
  · `BAT54`（单管）只有一个二极管 ⇒ 一颗只能钳一个点 ✗
  · `BAT54S` 是**串联**两只（A1→K1=A2→K2）⇒ 接不出"共阴" ✗
  · **`BAT54C` = 双管共阴**（1=A1、2=A2、3=K）⇒ **一颗同时钳两个节点** ✓
  ⇒ 台架图里 `D4` 从 `BAT54-Ada7510` 换成这一件，`pad2`（原来的 n.c.）就变成第二个阳极 ✓

```
     ┌──────┐
     │ ▮ BAT54C ▮ │      ← SOT-23 本体（黑，丝印 KL3）＋ 三条腿焊在 3 个 SMD 焊盘上
     │   KL3    │
     └──────┘
        ●1   ●3   ●2        ← 连接器：1 = A1、3 = K（共阴）、2 = A2 ✓
```

★ 连接器编号沿用本系列口径（`connector0/1/2` = 丝印 `1`/`2`/`3`）✓ ⇒ **换件时落点不动** ✓
  （`BAT54-Ada7510` 的 pad2 是 n.c.，这里变成 A2 —— 孔位完全相同 ✓）。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "_adapters")))
import ada7510  # noqa: E402

SPEC = {
    "part_id": "BAT54C-Ada7510",
    "title": "BAT54C on Adapter 7.5x10",
    "label": "D",
    "date": "2026-12-14",
    "family": "diode",
    "silk": "KL3",
    "mark": "C",
    "tags": ["diode", "schottky", "dual", "common cathode", "BAT54C", "KL3",
             "adapter", "SOT-23", "clamp"],
    "description": (
        "BAT54C (dual common-cathode Schottky, SOT-23, marking KL3) soldered on a "
        "SOT-23 to 2.54 mm breakout carrier (7.5 x 10 mm). Pin order on the board, "
        "left to right: 1-3-2; pin 1 = A1, pin 3 = K (common cathode), pin 2 = A2.\\n"
        "Use it to clamp two nodes to the same rail with one package "
        "(e.g. RC and BR+ to 5 V)."),
    "schematic": ada7510.schematic_dual_diode,
}

if __name__ == "__main__":
    ada7510.build(HERE, SPEC)
