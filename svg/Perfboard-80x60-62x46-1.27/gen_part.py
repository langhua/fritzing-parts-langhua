# -*- coding: utf-8 -*-
"""洞洞板 **80×60 mm、孔距 1.27 mm**（62 列 × 46 行）—— 用户 2026-12-16 新买的那两片 ✓

实物（商品页写的 ✓）：「6X8CM 双面 1.27 间距喷锡洞洞板｜孔数 46X62｜孔径 0.65MM｜
孔距 1.27MM｜板厚 1.6MM｜FR-4｜优质绿油喷锡」+ 产品图（**没有丝印**、四角 4 个安装孔）。

几何规则见 `svg/_perfboards/perfboard.py`（同一套模板，只报参数）：
· 孔距 `pitch=50`（50 mil = 1.27 mm ✓ 1 单位 = 1 mil）
· 孔 ⌀0.65 mm ⇒ `hole_r=13`（0.33 mm）；焊盘环外 ⌀1.0 mm ⇒ `ring_r=20`（0.51 mm）
  ⇒ 环宽 (20−13)=7 单位，相邻环间距 50−2×20 = 10 单位（0.25 mm）—— 照实物那样不连锡 ✓
· **绿油 + 喷锡**：`board_color` 绿、`copper_color` 锡色（不是老六款那种蓝板金盘 ✓）
· `pads=0`（短边没有那排矩形焊盘）、`silk=False`（实物没有丝印）
· 安装孔 ⌀3.0 mm（`mount_r=59`）、孔心距板边 3.5 mm（`mount_xy=138`）—— 照片上量的；
  `drop_mount=True`：被安装孔压到的那些孔**连连接器一起删**（照片上四角本来就是空的 ✓）
  ⚠ 安装孔的直径 / 位置是照商品图估的，量准了改这两个数重跑即可 ✓
· 名字尾巴 `-1.27`：与 2.54 mm 那六款（`Perfboard-80x60-27x22` 等）区分开 ✓
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "_perfboards")))
import perfboard  # noqa: E402

if __name__ == "__main__":
    perfboard.build(HERE, "80x60", 62, 46, 0,
                    date="2026-12-16",
                    pitch=50, ring_r=20, hole_r=13,
                    mount_r=59, mount_xy=138, drop_mount=True,
                    silk=False,
                    board_color="#1a7a4c", copper_color="#c6cace",
                    suffix="-1.27",
                    cut_holes=False)
