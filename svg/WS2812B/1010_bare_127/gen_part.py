# -*- coding: utf-8 -*-
"""WS2812B-**1010 裸片 · 1.27 mm 孔距版**（配 `Perfboard-80x60-62x46-1.27` 那两片板）✓

★ 为什么单独出一版（2026-12-16 用户定）：拿 2020 / 1010 在 1.27 mm 板上试过，
  觉得 **1010 更适合 1.27 mm 洞洞板** ⇒ 把 4 个连接点从 2.54 方阵改成 **1.27 × 1.27 mm**：
  1010 焊盘 0.45 mm、中心距 0.85 mm ⇒ 焊盘离孔心只有 (1.27−0.85)/2 = **0.21 mm/轴**
  （斜 0.30 mm），压在 1.27 板那颗 ⌀1.0 mm 的铜环上 ⇒ 上锡就通 ✓

其余与 `../1010_bare/gen_part.py` 完全一样（同一颗芯片、同一套引脚编号 ✓）：
    本体 1.0×1.0 mm；焊盘 0.45×0.45 mm；焊盘中心距 0.85 × 0.85 mm
    connector0 = DO (左上)   connector3 = VDD (右上)
    connector1 = GND (左下)  connector2 = DI  (右下)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _bare import Bare                                                 # noqa: E402

Bare(model="1010", src_id="WS2812B_1010_1",
     body_mm=1.0, pad_mm=0.45, pitch_mm=(0.85, 0.85),
     pins={0: ("DO", -1, -1), 3: ("VDD", 1, -1),
           1: ("GND", -1, 1), 2: ("DI", 1, 1)},
     pin_pitch_mm=1.27, variant="_127",
     name_tail="-1.27", title_tail=" 1.27 mm").write()
