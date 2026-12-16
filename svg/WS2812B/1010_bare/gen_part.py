# -*- coding: utf-8 -*-
"""WS2812B-**1010 裸片**（直接焊在洞洞板上；几何规则在 `../_bare.py` ✓）

引脚（照 `../1010` 那件的 pcb 焊盘 ✓）：
    connector0 = DO  (左上)    connector3 = VDD (右上)
    connector1 = GND (左下)    connector2 = DI  (右下)
尺寸：本体 1.0×1.0 mm；焊盘 0.45×0.45 mm；焊盘中心距 0.85 × 0.85 mm
（焊盘会探出本体 ~0.15 mm ⇒ 1.30 mm 的焊盘阵，照数据手册 ✓）。
4 个连接点在 **2.54×2.54 mm 的四个角**（= 洞洞板孔心）⇒ 拖上去 4 只脚各落一个孔 ✓
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _bare import Bare                                                 # noqa: E402

Bare(model="1010", src_id="WS2812B_1010_1",
     body_mm=1.0, pad_mm=0.45, pitch_mm=(0.85, 0.85),
     pins={0: ("DO", -1, -1), 3: ("VDD", 1, -1),
           1: ("GND", -1, 1), 2: ("DI", 1, 1)}).write()
