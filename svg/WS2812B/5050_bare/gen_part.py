# -*- coding: utf-8 -*-
"""WS2812B-**5050 裸片**（直接焊在洞洞板上；几何规则在 `../_bare.py` ✓）

引脚（照 `../5050` 那件的 pcb 焊盘 ✓）：
    connector3 = VDD (左上)    connector0 = DO  (右上)
    connector2 = DI  (左下)    connector1 = GND (右下)
尺寸：本体 5.0×5.0 mm；焊盘 1.5×1.0 mm；焊盘中心距 4.90 × 3.20 mm。
4 个连接点在 **2.54×2.54 mm 的四个角**（= 洞洞板孔心）⇒ 拖上去 4 只脚各落一个孔 ✓
★ 对齐算过（用户 2026-12-16 问 ✓）：焊盘离孔心只有 **0.09 mm（横）/ 0.33 mm（纵）**，
  而焊盘 1.5×1.0 比孔口大得多 ⇒ 上锡就通 ✓（比 2020 还好焊）。
⚠ 本体 5×5 mm 会把那 4 颗孔**盖住**（实物就是这样，从铜面那侧焊 ✓）⇒
  画布里本体也盖在锡点/锡桥上面 —— 连接点仍在那 4 颗孔心 ✓ Fritzing 照样连通 ✓。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _bare import Bare                                                 # noqa: E402

Bare(model="5050", src_id="WS2812B_5050_1",
     body_mm=5.0, pad_mm=(1.5, 1.0), pitch_mm=(4.90, 3.20),
     pins={0: ("DO", 1, -1), 1: ("GND", 1, 1),
           2: ("DI", -1, 1), 3: ("VDD", -1, -1)},
     canvas=260.0).write()
