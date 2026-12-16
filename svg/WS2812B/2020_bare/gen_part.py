# -*- coding: utf-8 -*-
"""WS2812B-**2020 裸片**（直接焊在洞洞板上；几何规则在 `../_bare.py` ✓）

引脚（照 `../2020` 那件的 pcb 焊盘 ✓）：
    connector0 = DO  (右上)    connector1 = GND (左上)
    connector2 = DI  (左下)    connector3 = VDD (右下)
尺寸：本体 2.0×2.0 mm；焊盘 0.7×0.7 mm；焊盘中心距 **1.10 × 1.83 mm**（照 `../2020` 的 pcb
焊盘：横向 2.40−1.30 = 1.10、纵向 2.265−0.435 = 1.83 ✓）。
4 个连接点在 **2.54×2.54 mm 的四个角**（= 洞洞板孔心）⇒ 拖上去 4 只脚各落一个孔 ✓
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _bare import Bare                                                 # noqa: E402

Bare(model="2020", src_id="WS2812B_2020_1",
     body_mm=2.0, pad_mm=0.7, pitch_mm=(1.10, 1.83),
     pins={0: ("DO", 1, -1), 1: ("GND", -1, -1),
           2: ("DI", -1, 1), 3: ("VDD", 1, 1)}).write()
